# keeps one garage page open; snippets come from /tmp/brz/req/*.json. Input goes through real browser mouse and touch events.
import asyncio, re, base64, json, os, sys, glob
NM="/home/claude/garage/node_modules/three/"; BASE="http://127.0.0.1:8788"; ROOT=os.environ.get('Q','/tmp/brz')
W,H=int(sys.argv[1]) if len(sys.argv)>1 else 1280, int(sys.argv[2]) if len(sys.argv)>2 else 720; TOUCH=len(sys.argv)>3 and sys.argv[3]=='touch'
async def route(r):
    u=r.request.url; m=re.match(r"https://cdn.jsdelivr.net/npm/three@[^/]+/(.*)",u)
    if m: return await r.fulfill(path=NM+m.group(1), content_type="application/javascript")
    if u.startswith(BASE): return await r.continue_()
    return await r.abort()
from playwright.async_api import async_playwright
async def main():
    os.makedirs(ROOT+'/req',exist_ok=True); os.makedirs(ROOT+'/res',exist_ok=True)
    async with async_playwright() as p:
        b=await p.chromium.launch(args=['--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist'])
        ctx=await b.new_context(viewport={'width':W,'height':H},has_touch=TOUCH,is_mobile=TOUCH,device_scale_factor=1); pg=None; logs=[]; cdp=None
        async def load():
            nonlocal pg,cdp
            if pg: await pg.close()
            logs.clear(); pg=await ctx.new_page(); pg.on('pageerror',lambda e: logs.append('ERR '+str(e)[:600])); pg.on('console',lambda m: m.type in('error','warning') and logs.append(m.text[:400]))
            await pg.route('**/*',route); await pg.goto(BASE+'/garage-capture?internal=1&car=brz'); await pg.wait_for_function("!document.getElementById('loader') && window.GBG",timeout=300000); await pg.evaluate("window.__manual=true"); await pg.evaluate("__q.step(3200,1); GBG.select('brz'); GBG.controls.autoRotate=false; __q.step(100,30)")
            
            try: await pg.wait_for_function("window.GBG.brz && GBG.brz.cab",timeout=90000)
            except Exception: print('NO CABIN',logs,flush=True)
            await pg.evaluate("__q.step(50,20)"); cdp=await ctx.new_cdp_session(pg)
        async def ev(a):
            k=a[0]
            if k=='js': return await pg.evaluate(a[1])
            if k=='step':
                n=a[2]
                while n>0: await pg.evaluate(f"__q.step({a[1]},{min(n,8)})"); n-=8   # give promises a turn, as real frames do
                return None
            if k=='click': await pg.mouse.move(a[1],a[2]); await pg.mouse.down(); await pg.mouse.up()
            if k=='move': await pg.mouse.move(a[1],a[2])
            if k=='down': await pg.mouse.down()
            if k=='up': await pg.mouse.up()
            if k=='wheel': await pg.mouse.wheel(0,a[1])
            if k=='tap': await pg.touchscreen.tap(a[1],a[2])
            if k=='key': await pg.keyboard.press(a[1])
            if k=='kdown': await pg.keyboard.down(a[1])
            if k=='kup': await pg.keyboard.up(a[1])
            if k=='type': await pg.keyboard.type(a[1])
            if k=='sel': await pg.click(a[1])
            if k=='tsel': await pg.tap(a[1])
            if k=='touch': await cdp.send('Input.dispatchTouchEvent',dict(type=a[1],touchPoints=[dict(x=q[0],y=q[1],id=i) for i,q in enumerate(a[2])]))
            if k=='wait': await pg.wait_for_timeout(a[1])
            if k=='shot':
                u=await pg.evaluate("()=>{__q.step(1,1,true); return GBG.renderer.domElement.toDataURL('image/png')}") if len(a)>2 and a[2]=='gl' else None
                if u: open(a[1],'wb').write(base64.b64decode(u.split(',')[1]))
                else: await pg.evaluate("()=>__q.step(1,1,true)"); await pg.screenshot(path=a[1])
        try: await load()
        except Exception as e: print('LOAD',str(e)[:500],logs,flush=True)
        print('ready',logs[:6],flush=True)
        while True:
            for f in sorted(glob.glob(ROOT+'/req/*.json')):
                try: q=json.load(open(f)); os.remove(f)
                except Exception: await asyncio.sleep(.1); continue
                out={}
                try:
                    if q.get('reload'): await load()
                    if q.get('js'): out['r']=await pg.evaluate(q['js'])
                    if q.get('ev'): out['ev']=[await ev(a) for a in q['ev']]
                    for s in q.get('shots',[]):
                        u=await pg.evaluate("""(s)=>{const G=GBG,c=G.camera; if(s.pre) (0,eval)(s.pre); c.near=s.near||.1; c.position.set(...s.p); G.controls.target.set(...s.t); c.fov=s.fov||28; c.up.set(0,1,0); c.updateProjectionMatrix(); c.lookAt(...s.t); c.updateMatrixWorld(); __q.composer.render(); const u=G.renderer.domElement.toDataURL('image/png'); if(s.post) (0,eval)(s.post); return u}""",s)
                        open(s['o'],'wb').write(base64.b64decode(u.split(',')[1]))
                except Exception as e: out['error']=str(e)[:1200]
                out['logs']=logs[-10:]; json.dump(out,open(ROOT+'/res/'+os.path.basename(f)+'.tmp','w')); os.rename(ROOT+'/res/'+os.path.basename(f)+'.tmp',ROOT+'/res/'+os.path.basename(f))
            await asyncio.sleep(.006)
asyncio.run(main())
