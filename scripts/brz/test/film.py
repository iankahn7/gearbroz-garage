# films the real page frame by frame: python3 film.py outdir. 1280x720, 24 fps, real clicks and holds, one screenshot per frame
import asyncio,re,os,sys,math
NM="/home/claude/garage/node_modules/three/"; BASE="http://127.0.0.1:8788"; OUT=sys.argv[1]; os.makedirs(OUT,exist_ok=True); FPS=20; DRY=os.environ.get('DRY')
async def route(r):
    u=r.request.url; m=re.match(r"https://cdn.jsdelivr.net/npm/three@[^/]+/(.*)",u)
    if m: return await r.fulfill(path=NM+m.group(1),content_type="application/javascript")
    return await (r.continue_() if u.startswith(BASE) else r.abort())
from playwright.async_api import async_playwright
async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch(args=['--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist']); pg=await b.new_page(viewport={'width':1280,'height':720}); await pg.route('**/*',route); await pg.goto(BASE+'/garage-capture?internal=1&car=brz')
        await pg.wait_for_function("!document.getElementById('loader') && window.GBG",timeout=300000); await pg.evaluate("window.__manual=true"); await pg.evaluate("__q.step(3200,1);GBG.select('brz');__q.gtao.enabled=false;GBG.controls.autoRotate=false;document.querySelector('#tSpin').classList.remove('on')")
        for _ in range(8): await pg.evaluate("__q.step(100,5)")
        await pg.wait_for_function("GBG.brz&&GBG.brz.cab",timeout=240000); await pg.evaluate("__q.step(50,20)")
        await pg.evaluate("(()=>{const d=document.createElement('div');d.id='tapdot';d.style.cssText='position:fixed;z-index:99;width:44px;height:44px;margin:-22px 0 0 -22px;border-radius:50%;border:2px solid #fff;background:rgba(255,255,255,.22);opacity:0;pointer-events:none;left:0;top:0';document.body.append(d);window.__dot=(x,y,o)=>{d.style.left=x+'px';d.style.top=y+'px';d.style.opacity=o}})()")
        n=0; dot=[0,0,0]
        async def frame(k=1):
            nonlocal n
            for _ in range(k):
                if n>=int(os.environ.get('LIMIT','99999')): print('frames',n,flush=True); os._exit(0)
                if dot[2]>0: dot[2]=max(0,dot[2]-.12)
                await pg.evaluate(f"__dot({dot[0]},{dot[1]},{dot[2]});__q.step({1000/FPS},1,{'false' if DRY else 'true'})"); n+=1; await (asyncio.sleep(.002) if DRY else pg.screenshot(path=f'{OUT}/{n-1:04d}.jpg',type='jpeg',quality=90))
                if n%48==0: print(n,flush=True)
        async def tap(x,y): dot[:]=[x,y,1.3]; await pg.evaluate(f"__dot({x},{y},1)"); await pg.mouse.move(x,y); await pg.mouse.down(); await pg.mouse.up(); await pg.wait_for_timeout(60)
        async def part(i): return await pg.evaluate("(i)=>{const X=GBG.brz.explorer;X.sync();GBG.camera.updateMatrixWorld();const c=X.picker.census(GBG.camera,640,360,{mode:X.mode}),e=c.hits[i];let b=null,bd=1e9;for(let y=e.y0;y<=e.y1;y++)for(let x=e.x0;x<=e.x1;x++)if(c.idAt(x,y)===i){const d=Math.hypot(x-e.x,y-e.y);if(d<bd){bd=d;b=[x*2+1,y*2+1]}}return b}",i)
        async def box(s): return await pg.evaluate("(s)=>{const e=document.querySelector(s);e.scrollIntoView({block:'nearest'});const r=e.getBoundingClientRect();return [r.x+r.width/2,r.y+r.height/2]}",s)
        async def idle(limit): 
            for _ in range(limit):
                await frame()
                if not await pg.evaluate("GBG.brz.explorer.flying||GBG.brz.explorer.moving"): return
        async def orbit(a,b,sec,h=(1.35,1.35),r=(6.6,6.6)):
            N=int(sec*FPS)
            for i in range(N):
                u=i/(N-1); u=u*u*(3-2*u); q=math.radians(a+(b-a)*u); R=r[0]+(r[1]-r[0])*u; y=h[0]+(h[1]-h[0])*u; await pg.evaluate(f"GBG.camera.position.set({R*math.cos(q)},{y},{R*math.sin(q)});GBG.controls.target.set(-.1,.58,0);GBG.controls.update()"); await frame()
        await orbit(-38,-148,3.6,(1.1,1.0),(6.8,5.9)); await tap(*await part('ext.tipL')); await frame(3); await idle(90); await frame(34); await tap(*await box('.gx-card .gx-x')); await frame(2); await idle(90)
        await orbit(-148,-106,1.5,(1.0,1.45),(5.9,5.2)); await tap(*await part('ext.handleL')); await frame(34); await tap(*await part('go.seatL')); await frame(3); await idle(170); await frame(10)
        await tap(*await box('#gxViews')); await frame(7); await tap(*await box('.gx-views button[data-v="3"]')); await frame(2); await idle(60); await frame(3); await tap(*await part('mode.track')); await frame(16)
        x,y=await box('.gx-card [data-i="0"]'); dot[:]=[x,y,0]; await pg.mouse.move(x,y); await pg.mouse.down(); await pg.wait_for_timeout(40)
        for _ in range(25): await pg.evaluate(f"__dot({x},{y},.9)"); await pg.evaluate(f"__q.step({1000/FPS},1,{'false' if DRY else 'true'})"); await pg.wait_for_timeout(30); n+=1; await (asyncio.sleep(0) if DRY else pg.screenshot(path=f'{OUT}/{n-1:04d}.jpg',type='jpeg',quality=90))
        await pg.mouse.up(); await frame(8); await pg.evaluate("__dot(0,0,0)"); await tap(*await box('.gx-card .gx-x')); await frame(2); await idle(60)
        await tap(*await box('#gxViews')); await frame(8); await tap(*await box('.gx-views button[data-v="0"]')); await frame(2); await idle(60); await frame(44)
        await tap(*await box('#gxExit')); await frame(3); await idle(220); await frame(30); print('frames',n)
asyncio.run(main())
