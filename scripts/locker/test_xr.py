"""The Locker in VR, in Meta's emulator runtime. Needs the site on 127.0.0.1:8002.   IWER=.../iwer.min.js python3 scripts/locker/test_xr.py"""
import os, sys
IW=open(os.environ['IWER']).read()  # node_modules/iwer/build/iwer.min.js
CL="""(()=>{const n=performance.now.bind(performance),raf=window.requestAnimationFrame.bind(window),caf=window.cancelAnimationFrame.bind(window);window.__vt=null;window.__hold=false;performance.now=()=>window.__vt==null?n():window.__vt;
let q=[],id=1e6;window.requestAnimationFrame=f=>{if(!window.__hold)return raf(t=>window.__hold?q.push([++id,f]):f(performance.now()));q.push([++id,f]);return id};window.cancelAnimationFrame=i=>{const k=q.findIndex(e=>e[0]===i);if(k>=0)q.splice(k,1);else caf(i)};
window.__tick=(ms=13.89,k=1)=>{if(window.__vt==null)window.__vt=n();for(let i=0;i<k;i++){window.__vt+=ms;const c=q;q=[];for(const[,f]of c)try{f(window.__vt)}catch(e){console.error('raf '+(e.stack||e))}}return q.length};})();"""
from playwright.sync_api import sync_playwright
p=sync_playwright().start(); b=p.chromium.launch(args=['--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist']); pg=b.new_page(viewport=dict(width=900,height=900)); pg.set_default_timeout(200000); er=[]
pg.on('pageerror',lambda e:er.append(str(e)[:400])); pg.on('console',lambda m:m.type in('error','warning') and 'ReadPixels' not in m.text and 'parallel_sh' not in m.text and er.append(m.text[:400]))
pg.add_init_script(CL+IW+";(()=>{const I=window.IWER;const d=new I.XRDevice(I.metaQuest3S||I.metaQuest3);d.installRuntime({forceInstall:true});d.stereoEnabled=false;d.fovy=1.45;d.position.set(0,1.68,0);window.__dev=d;})();")
pg.goto('http://127.0.0.1:8002/garage?internal=1',wait_until='commit'); pg.wait_for_function("window.GBG&&GBG.locker&&GBG.mus&&GBG.ign&&GBG.vr&&!GBG.busy()"); pg.evaluate("GBG.locker.ready.then(()=>window.__rk=1)"); pg.wait_for_function("window.__rk")
J=lambda c: pg.evaluate('async()=>{'+c+'}'); R=[]
def ck(n,c):
    try: v=J('return '+c)
    except Exception as e: v='ERR '+str(e)[:200]
    R.append(v is True); print('PASS' if v is True else 'FAIL',n,'' if v is True else v,flush=True)
J("__hold=true;await new Promise(r=>setTimeout(r,100));const R=GBG.renderer,r=R.render.bind(R);window.__nodraw=true;const cr=GBG.composer.render.bind(GBG.composer);GBG.composer.render=(...a)=>window.__nodraw?0:cr(...a);R.render=(a,b)=>{if(window.__nodraw&&a===GBG.scene){a.updateMatrixWorld();return}return r(a,b)};__tick(20,5)")
print(J("return [document.querySelector('#xrBar').innerText,!!navigator.xr,await navigator.xr?.isSessionSupported('immersive-vr'),isSecureContext]"),er); J("document.querySelector('#xrBar [data-k=vr]').click();await new Promise(r=>setTimeout(r,1500))")
for _ in range(900):
    if J("__tick(50,1);await new Promise(r=>setTimeout(r,60));return !!(GBG.vr.app&&GBG.vr.app.mode&&GBG.vr.app.I.targets.some(t=>t.id==='locker.jeans'))"): break
print('entered',er); pg.evaluate(open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'../xr/test/hx.js')).read())
def secs(t): J(f"for(let i=0;i<{int(t*72)};i++)__tick(13.89,1);await new Promise(r=>setTimeout(r,20))")
def shot(n):
    import base64; d=J("window.__nodraw=false;__tick(13.89,1);const u=GBG.renderer.domElement.toDataURL('image/png');window.__nodraw=true;return u"); open('/tmp/x_'+n+'.png','wb').write(base64.b64decode(d.split(',')[1]))
secs(.5); J("try{await HX.press('intro','Start exploring')}catch(e){console.warn(e.message)}")
ck('rack moved clear of the cars',"GBG.locker.group.position.z===-5.7&&GBG.locker.group.visible")
J("GBG.vr.app.move.stand(.6,-5.0);__tick(13.89,3);HX.look(HX.at('locker.jeans'))"); secs(.3); shot('rack'); J("window.H0=GBG.vr.app.rig.position.clone()")
J("await HX.click('right',HX.at('locker.jeans'))")
for _ in range(200):
    if J("__tick(13.89,1);await new Promise(r=>setTimeout(r,80));return !GBG.locker.S.lite.group.visible"): break
secs(6); ck('trigger brings the jeans out',"!GBG.locker.S.lite.group.visible&&GBG.locker.S.rack.hanger.position.z>.5"); shot('out')
J("""window.S=GBG.locker.S;window.CL=null;const m=new GBG.THREE.Matrix4();window.W=(id)=>{const x=window.CL.x;return HX.v(x[id*3],x[id*3+1],x[id*3+2]).applyMatrix4(S.rack.group.matrixWorld)}""")
J("window.CL=GBG.vr.app.mode.locker?.stage?.cloth||null"); print('cloth',J("return !!window.CL"))
if J("return !!window.CL"):
    J("window.a=S.P.id(0,S.P.R-2,5);window.b=S.P.id(1,S.P.R-2,5);window.A0=W(a);window.B0=W(b);const from=GBG.vr.app.head.p.clone().add(HX.v(0,-.35,0));window.F=from;await HX.aim('right',A0,from);__tick(13.89,8);HX.trig('right',1);__tick(13.89,3)")
    ck('trigger on the cuff grabs it',"!!CL.grab"); J("for(let i=1;i<=50;i++){await HX.aim('right',A0.clone().add(HX.v(0,.24*i/50,0)),F);__tick(13.89,1)}__tick(13.89,20)"); print(J("return [W(a).y-A0.y,W(b).distanceTo(B0)]")); ck('cuff follows the ray up',"W(a).y-A0.y>.14&&W(b).distanceTo(B0)<.05"); shot('lift')
    J("HX.trig('right',0);__tick(13.89,3)"); ck('letting go releases it',"!CL.grab"); secs(3); ck('it hangs again',"Math.abs(W(a).y-A0.y)<.03")
    J("await HX.click('right',HX.at('locker.hanger'))"); secs(4); ck('a press on the hanger turns it round',"Math.abs(Math.abs(CL.hanger.yaw)-Math.PI)<.01"); shot('back')
    J("const p=W(a);window.A1=p;HX.tip('right',p,HX.v(-1,0,-.3));__tick(13.89,6);HX.grip('right',1);__tick(13.89,3)"); ck('grip by hand grabs it',"!!CL.grab"); J("HX.grip('right',0);__tick(13.89,3)")
    ck('the head was never moved',"GBG.vr.app.rig.position.distanceTo(H0)<1e-6")
print('draws',J("return [GBG.vr.app.draws,GBG.vr.app.tris]"),'log',J("return GBG.vr.app.log"))
J("window.K=GBG.vr.app;K.act('exit');await new Promise(r=>setTimeout(r,600));__tick(13.89,5);await new Promise(r=>setTimeout(r,300));__tick(13.89,3)")
ck('leaving puts the rack back',"!GBG.takeover&&!GBG.vr.app&&GBG.locker.group.position.z===-4.65&&GBG.locker.S.lite.group.visible&&!GBG.vr.busy")
print(sum(R),'of',len(R),er); b.close(); p.stop()
