import sys,time,re,base64,os,json; sys.path.insert(0,'/home/claude/mm'); import cv2,numpy as np
from shot import serve; from playwright.sync_api import sync_playwright
NM='/home/claude/garage/node_modules/three/'; IW='/home/claude/xr/iw/'; EX='/tmp/iw/node_modules/'
def route(r):
    u=r.request.url; m=re.match(r'https://cdn.jsdelivr.net/npm/three@[^/]+/(.*)',u)
    if m: return r.fulfill(path=NM+m.group(1),content_type='application/javascript')
    if u.startswith('http://dev.local/_iw/'): return r.fulfill(path=IW+u.split('/_iw/')[1].split('?')[0],content_type='application/javascript')
    m=re.match(r'https://cdn.jsdelivr.net/npm/(meshoptimizer)@[^/]+/(.*)',u)
    if m: return r.fulfill(path=EX+m.group(1)+'/'+m.group(2),content_type='application/javascript')
    m=re.match(r'https://cdn.jsdelivr.net/npm/@webxr-input-profiles/assets@[^/]+/dist/profiles/(.*)',u)
    if m and os.path.isfile('/tmp/iw/wip/package/dist/profiles/'+m.group(1)): return r.fulfill(path='/tmp/iw/wip/package/dist/profiles/'+m.group(1),content_type='application/json' if u.endswith('json') else 'model/gltf-binary')
    return serve(r) if u.startswith('http://dev.local/') else r.abort()
class XR:
    def __init__(s,w=900,h=900,q='',vp=None,mobile=False,cars=True):
        import mkx; s.p=sync_playwright().start(); s.b=s.p.chromium.launch(headless=False,args=['--use-gl=angle','--use-angle=gl','--ignore-gpu-blocklist','--in-process-gpu','--no-sandbox','--autoplay-policy=no-user-gesture-required']); s.er=[]
        s.cx=s.b.new_context(viewport=vp or dict(width=w,height=h),**(dict(is_mobile=True,has_touch=True,device_scale_factor=2) if mobile else {})); s.pg=s.cx.new_page(); s.pg.set_default_timeout(240000); s.pg.add_init_script("crypto.randomUUID??=()=>'10000000-1000-4000-8000-100000000000'.replace(/[018]/g,c=>(+c^crypto.getRandomValues(new Uint8Array(1))[0]&15>>+c/4).toString(16))")
        s.pg.on('pageerror',lambda e:s.er.append('ERR '+str(e)[:600])); s.pg.on('console',lambda m:s.er.append(m.type+': '+m.text[:500]) if m.type in('error','warning') and not re.search('GPU stall|ERR_FAILED|WebGL-0x',m.text) else None)
        s.pg.route('**/*',route); s.pg.goto('http://dev.local/garage-xrlab.html?internal=1'+q); s.pg.wait_for_function("!document.getElementById('loader')&&window.GBG&&GBG.mus&&GBG.ign",timeout=240000)
    def J(s,c): return s.pg.evaluate('async()=>{'+c+'}')
    def hold(s): s.J("__hold=true;await new Promise(r=>setTimeout(r,60))")
    def tick(s,sec=.0139,dt=1/72): return s.J(f"__tick({dt*1000},{max(1,int(round(sec/dt)))})")
    def soak(s,sec,dt=.05,wait=20):   # step time while leaving room for downloads
        for _ in range(int(round(sec/.2))): s.J(f"__tick({dt*1000},{int(round(.2/dt))});await new Promise(r=>setTimeout(r,{wait}))")
    def until(s,cond,sec=60,dt=.05):
        for _ in range(int(sec/.1)):
            if s.J("__tick(50,1);await new Promise(r=>setTimeout(r,50));return !!("+cond+")"): return True
        return False
    def shot(s,path=None):
        d=s.J("window.__nodraw=false;__tick(13.89,1);window.__nodraw=true;return GBG.renderer.domElement.toDataURL('image/jpeg',.92)"); im=cv2.imdecode(np.frombuffer(base64.b64decode(d.split(',')[1]),np.uint8),1)
        if path: cv2.imwrite(path,im)
        return im
    def close(s): print('errors:',len(s.er)); [print('  ',e[:400]) for e in s.er[:14]]; s.b.close(); s.p.stop()
class VR(XR):
    def enter(s,kind='vr',pos=(0,1.68,0)):
        s.hold(); s.tick(.3); s.J("await new Promise(r=>setTimeout(r,300));__tick(20,3)"); s.J(f"__dev.position.set({pos[0]},{pos[1]},{pos[2]});document.querySelector('#xrBar [data-k={kind}]').click();await new Promise(r=>setTimeout(r,1200))")
        ok=s.until("GBG.vr.app&&GBG.vr.app.mode",sec=120); assert ok,s.er; s.pg.evaluate(open('/home/claude/xr/hx.js').read()); s.J("const R=GBG.renderer,r=R.render.bind(R);window.__nodraw=true;R.render=(a,b)=>{if(window.__nodraw&&a===GBG.scene){a.updateMatrixWorld();return}return r(a,b)}"); s.tick(.2)
    def ck(s,name,cond,extra=''):
        v=s.J('try{return '+cond+'}catch(e){return "ERR "+e.message}'); ok=v is True; s.res=getattr(s,'res',[]); s.res.append((name,ok)); print(('PASS ' if ok else 'FAIL ')+name,'' if ok else v, extra); return ok
    def secs(s,t): s.J(f"for(let i=0;i<{int(t*20)};i++){{__tick(50,1)}}await new Promise(r=>setTimeout(r,30))")
    def done(s): r=getattr(s,'res',[]); print(f'{sum(k for _,k in r)}/{len(r)} passed'); s.close()
def sheet(names,path,cols=3,w=620):
    L=[cv2.resize(cv2.imread(n),None,fx=w/cv2.imread(n).shape[1],fy=w/cv2.imread(n).shape[1],interpolation=cv2.INTER_AREA) for n in names]
    while len(L)%cols: L.append(L[0]*0)
    cv2.imwrite(path,np.vstack([np.hstack(L[i:i+cols]) for i in range(0,len(L),cols)]),[1,90])
