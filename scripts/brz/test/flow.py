"""End-to-end checks with real browser input where a visitor would use it. flow.py mouse|touch out.json"""
import sys,json,math,time; from q import ask
kind,out=sys.argv[1],sys.argv[2]; T=kind=='touch'; R=[]
def ev(*a):
    r=ask(dict(ev=list(a)),900)
    if 'error' in r: raise RuntimeError(r['error'][:400])
    return r['ev']
js=lambda s: ev(['js',s])[0]
step=lambda n,ms=50: ev(['step',ms,n])
def ok(name,cond,note=''): R.append(dict(test=name,ok=bool(cond),note=str(note)[:260])); print('PASS' if cond else 'FAIL',name,str(note)[:200],flush=True)
press=lambda x,y: ev(['tap',x,y] if T else ['click',x,y],['wait',40])
def sel(s):
    p=js(f"(()=>{{const b=([...document.querySelectorAll({json.dumps(s)})].find(e=>!e.closest('.gx-off'))||null);if(!b)return null;b.scrollIntoView?.({{block:'nearest'}});const r=b.getBoundingClientRect(),x=r.x+r.width/2,y=r.y+r.height/2,e=document.elementFromPoint(x,y);return e&&(b.contains(e)||e.contains(b))?[x,y]:['blocked',e?.className,r.x,r.y,r.width]}})()"); 
    if not p or p[0]=='blocked': raise RuntimeError(f'{s} not pressable {p}')
    press(*p)
S=lambda k: js('GBG.brz.car.S.'+k); mode=lambda: js('GBG.brz.explorer.mode')
def wait_mode(m,n=260):
    for _ in range(n//10):
        step(10)
        if mode()==m and not js('GBG.brz.explorer.flying||GBG.brz.explorer.moving'): return True
    return False
cam=lambda: js('[...GBG.camera.position.toArray(),...GBG.controls.target.toArray(),GBG.camera.fov,GBG.camera.near,GBG.controls.minDistance,GBG.controls.maxDistance]')
def view(p,t): js(f"(()=>{{GBG.controls.autoRotate=false;GBG.camera.position.set({p});GBG.controls.target.set({t});GBG.controls.update();return 1}})()"); step(6)
def partpx(i): return js(f"(()=>{{const X=GBG.brz.explorer,W=innerWidth,H=innerHeight;X.sync();GBG.camera.updateMatrixWorld();const c=X.picker.census(GBG.camera,W>>1,H>>1,{{mode:X.mode}}),e=c.hits['{i}'];if(!e)return null;let b=null,bd=1e9;for(let y=e.y0;y<=e.y1;y++)for(let x=e.x0;x<=e.x1;x++)if(c.idAt(x,y)==='{i}'&&document.elementFromPoint(x*2+1,y*2+1)===GBG.renderer.domElement){{const d=Math.hypot(x-e.x,y-e.y);if(d<bd){{bd=d;b=[x*2+1,y*2+1]}}}}return b}})()")
near=lambda a,b,e=1e-3: max(abs(x-y) for x,y in zip(a,b))<e
js("document.querySelector('#tSpin').classList.remove('on');GBG.controls.autoRotate=false;GBG.brz.explorer.leave();GBG.brz.car.settle();GBG.brz.explorer.arrive();1"); far='-1.35,1.45,-6.6' if T else '-1.35,1.45,-4.6'
try:
    # ---- doors
    view(far,'-.05,.72,-.35'); p=partpx('ext.handleL'); press(*p); step(1); seq=[]
    for _ in range(40): step(1); seq.append(js("(()=>{const d=GBG.brz.car.D.L;return [+d.pull.toFixed(2),d.latched,+d.idx.toFixed(2),+d.ang.toFixed(3)]})()"))
    un=next(i for i,q in enumerate(seq) if not q[1]); idx=next(i for i,q in enumerate(seq) if q[2]>.7); mv=next(i for i,q in enumerate(seq) if q[3]>0); ok('driver handle: pull, unlatch, glass drops, then door swings',seq[0][0]>0 and un<=idx<=mv,f'frames unlatch {un}, glass {idx}, swing {mv}, final {seq[-1]}')
    q0=js("(()=>{const X=GBG.THREE,b=GBG.brz.bsd,o=[];for(const n of ['door_L','glass_L','handle_L']){const v=new X.Vector3();GBG.CARS.brz.children[0].getObjectByName(n).getWorldPosition(v);o.push(v.toArray())}const v=new X.Vector3();GBG.brz.cab.nodes.sw_winL.getWorldPosition(v);o.push(v.toArray());return o})()"); ok('switch panel, glass and handle move with the driver door',q0[3][2]<-1.0 and q0[2][2]<-1.2,[[round(x,2) for x in a] for a in q0])
    ok('courtesy light on with the door open (DOOR)',js('GBG.brz.car.courtesy')[0]>.9,js('GBG.brz.car.courtesy'))
    p=partpx('ext.handleL'); press(*p); seq=[]
    for _ in range(50): step(1); seq.append(js("(()=>{const d=GBG.brz.car.D.L;return [d.latched,+d.idx.toFixed(2),+d.ang.toFixed(3)]})()"))
    la=next(i for i,q in enumerate(seq) if q[0]); re=next(i for i,q in enumerate(seq) if q[1]<.5); ok('closing: latches before the glass goes back up',seq[-1][2]==0 and re>=la,f'latched frame {la}, glass up frame {re}'); a=js('GBG.brz.car.courtesy')[0]; step(230); ok('courtesy light lingers, then fades after closing',a>.9 and js('GBG.brz.car.courtesy')[0]==0,a)
    view(far.replace('-4.6','4.6').replace('-6.6','6.6'),'-.05,.72,.35'); p=partpx('ext.handleR'); press(*p); step(45); ok('passenger handle opens the passenger door',js('GBG.brz.car.D.R.ang')>1.1,js('GBG.brz.car.D.R.ang')); p=partpx('ext.handleR'); press(*p); step(45); ok('passenger door closes',js('GBG.brz.car.D.R.ang')==0)
    js("GBG.brz.car.do('dome','off');GBG.brz.car.setDoor('L',true);1"); step(40); a=js('GBG.brz.car.courtesy'); js("GBG.brz.car.do('map','R');1"); step(20); b=js('GBG.brz.car.courtesy'); js("GBG.brz.car.do('map','R');GBG.brz.car.do('dome','on');1"); step(20); c=js('GBG.brz.car.courtesy'); js("GBG.brz.car.setDoor('L',false);GBG.brz.car.do('dome','door');1"); step(60); d=js('GBG.brz.car.courtesy'); js("GBG.brz.car.do('press');GBG.brz.car.do('press');1"); step(50); e=js('GBG.brz.car.courtesy'); ok('overhead switch: OFF stays dark, one map light alone, ON both, ignition ends the fade',a==[0,0] and b[0]==0 and b[1]>.9 and min(c)>.9 and d[0]>.9 and e==[0,0],[a,b,c,d,e])
    js("GBG.brz.car.settle();GBG.brz.car.do('window',['L',.5]);1"); step(60); w=js("GBG.brz.car.D.L.glass.position.y"); js("GBG.brz.car.setDoor('L',true);1"); step(45); w2=js("GBG.brz.car.D.L.glass.position.y"); js("GBG.brz.car.setDoor('L',false);1"); step(60); w3=js("GBG.brz.car.D.L.glass.position.y"); ok('a half-open window keeps its position through opening and closing',abs(w-w2)<1e-6 and abs(w-w3)<1e-6,[w,w2,w3]); js("GBG.brz.car.settle();1")
    # ---- way in from the passenger side
    view(far.replace('-4.6','4.6').replace('-6.6','6.6'),'-.05,.72,.35'); step(8); t=js("document.querySelector('#gxSit').innerText"); ok('passenger side offers the driver’s door',"driver" in t.lower() and 'go' in t.lower(),t); sel('#gxSit'); path=[]
    for _ in range(80): step(2); path.append(js('GBG.camera.position.toArray()'))
    step(20); inside=[p for p in path if abs(p[0])<2.13 and abs(p[2])<.9 and p[1]<1.3]; ok('camera goes around the car and opens the driver’s door',not inside and js('GBG.camera.position.z')<-2 and S('door.L') and mode()=='orbit',f'points inside the body {len(inside)}')
    pr=cam(); p=partpx('go.seatL'); ok('the driver’s seat can be pressed through the open door',bool(p),p); press(*p); path=[]
    for _ in range(90): step(2); path.append(js('GBG.camera.position.toArray()')+[js('GBG.brz.car.D.L.ang')]);
    ok('entry ends seated at eye height behind the wheel',mode()=='seat' and near(js('GBG.camera.position.toArray()'),[-.30,1.068,-.366],.01),js('GBG.camera.position.toArray()')); thr=[p for p in path if -.95<p[2]<-.60]; ok('passes through the doorway under the roof with the door open',thr and max(p[1] for p in thr)<1.13 and min(p[3] for p in thr)>.85,f'height {max(p[1] for p in thr):.2f} m, door {min(p[3] for p in thr):.2f} rad'); step(30); ok('driver’s door closes behind you',js('GBG.brz.car.D.L.ang')==0)
    # ---- looking around
    W,H=js('[innerWidth,innerHeight]'); y0=js('GBG.brz.explorer.rig.yaw'); m=[W*.5,H*.35]
    if T: ev(['touch','touchStart',[m]],['touch','touchMove',[[m[0]-60,m[1]+10]]],['touch','touchMove',[[m[0]-120,m[1]+20]]],['touch','touchEnd',[]])
    else: ev(['move',*m],['down'],['move',m[0]-100,m[1]+10],['move',m[0]-200,m[1]+20],['up'])
    step(20); y1=js('GBG.brz.explorer.rig.yaw'); ok('dragging looks around and opens nothing',abs(y1-y0)>.15 and js('GBG.brz.explorer.ui.open') is None,f'yaw {y0:.2f} to {y1:.2f}')
    f0=js('GBG.brz.explorer.rig.fov'); 
    if T: ev(['touch','touchStart',[[W*.4,H*.4],[W*.6,H*.5]]],['touch','touchMove',[[W*.3,H*.35],[W*.7,H*.55]]],['touch','touchMove',[[W*.2,H*.3],[W*.8,H*.6]]],['touch','touchEnd',[]])
    else: ev(['wheel',-300])
    step(4); f1=js('GBG.brz.explorer.rig.fov'); ok('wheel or pinch zooms in',f1<f0-2,f'{f0:.0f} to {f1:.0f} degrees'); sel('#gxRec'); step(40); ok('Recenter returns to the resting view',near(js('[GBG.brz.explorer.rig.yaw,GBG.brz.explorer.rig.pitch]'),[0,-.28 if T else -.17],.01),js('[GBG.brz.explorer.rig.yaw,GBG.brz.explorer.rig.pitch,GBG.brz.explorer.rig.fov]'))
    n=js('GBG.brz.cfg.views.length'); vs=[]
    for i in range(n): sel('#gxViews'); sel(f'.gx-views button[data-v="{i}"]'); step(40); e=js('GBG.brz.explorer.rig.eye.toArray()'); vs.append(max(abs(a-b) for a,b in zip(e,js(f'(()=>{{const v=GBG.brz.cfg.views[{i}];return innerHeight>innerWidth&&v.pt||v.p}})()')))<.01)
    ok(f'{n} quick views each arrive',all(vs),vs); ev(['key','Escape']); step(40); ok('Escape steps back from a close-up first',mode()=='seat' and near(js('GBG.brz.explorer.rig.eye.toArray()'),[-.30,1.068,-.366],.01))
    # ---- find a control
    for q,want in (('foggy windshield','climate.defrost'),('pair phone','st.pair'),('heated seats','heat'),('odometer','trip'),('usb','console.usb')):
        sel('#gxFind'); ev(['wait',420],['type',q],['wait',60]); first=js("document.querySelector('.gx-find .ls button').dataset.id"); all_=js("[...document.querySelectorAll('.gx-find .ls button')].slice(0,4).map(b=>b.dataset.id)"); sel('.gx-find .ls button'); ev(['wait',420]); step(60); vis=js(f"(()=>{{const r=GBG.brz.explorer.rect('{first}');return r&&[r.x0,r.y0,r.x1,r.y1]}})()"); sh=js("GBG.brz.explorer.ui.sheet().h"); cx,cy=(vis[0]+vis[2])/2,(vis[1]+vis[3])/2; ok(f'Find “{q}”',any(a.startswith(want) for a in all_[:2]) and js('GBG.brz.explorer.ui.open')==first and 0<cx<W and 0<cy<H-sh and js("GBG.brz.cab.uniforms.uHk.value")>.5,f'{all_} at {cx:.0f},{cy:.0f}'); ev(['key','Escape']); step(40)
    # ---- the full TRACK story with real holds
    def hold(selr,ms):
        p=js(f"__q&&(()=>{{const b=document.querySelector({json.dumps(selr)});b.scrollIntoView({{block:'center'}});const r=b.getBoundingClientRect();return [r.x+r.width/2,r.y+r.height/2]}})()"); ev(['touch','touchStart',[p]] if T else ['move',*p],*([] if T else [['down']]),['wait',40]); 
        for _ in range(int(ms/200)): ev(['step',50,4],['wait',36])
        ev(['touch','touchEnd',[]] if T else ['up'],['wait',30]); step(2)
    js("GBG.brz.explorer.goto('mode.track',true);1"); ev(['wait',60]); step(40); hold('.gx-card [data-i="0"]',600); a=S('track'); hold('.gx-card [data-i="0"]',1200); b=S('track'); sel('.gx-card [data-alt="0"]'); c=S('track'); ok('TRACK needs a full second; the accessible button does the same and returns to Normal',(not a) and b and not c,[a,b,c]); ev(['key','Escape']); step(30)
    # ---- hazards outlive the visit
    js("GBG.brz.explorer.goto('hazard',true);1"); ev(['wait',60]); step(40); sel('.gx-card [data-i="0"]'); tm=[]
    for _ in range(40): step(1); tm.append(js("(()=>{const M=GBG.CARS.brz.children[0].userData.materials,c=GBG.brz.car;return [c.blink,M.gb_turnL.emissiveIntensity>0,M.gb_turnR.emissiveIntensity>0,c.lampOn('turnL'),c.lampOn('turnR')]})()"))
    ok('hazards: both dash arrows and all outside signals flash in step',any(t[0] for t in tm) and any(not t[0] for t in tm) and sum(len(set(t))>1 for t in tm)<=2,f'{sum(t[0] for t in tm)} of {len(tm)} frames lit'); ev(['key','Escape']); step(30); sel('#gxExit'); wait_mode('orbit'); ok('Exit restores the exact outside camera and controls',near(cam(),pr,1e-3),[round(x,3) for x in cam()]); tm=[]
    for _ in range(30): step(1); tm.append(js("GBG.CARS.brz.children[0].userData.materials.gb_turnL.emissiveIntensity>0"))
    ok('hazards still flashing outside after getting out',any(tm) and not all(tm)); ok('door shut after getting out',js('GBG.brz.car.D.L.ang')==0 or (step(40) and False) or js('GBG.brz.car.D.L.ang')==0); js("GBG.brz.car.do('hazard');1"); step(2); ok('hazards switch off outside too',not js("GBG.CARS.brz.children[0].userData.materials.gb_turnL.emissiveIntensity>0"))
    # ---- interruptions
    js("GBG.brz.car.settle();1"); step(3); pr=cam(); 
    for _ in range(4): 
        try: sel('#gxSit')
        except RuntimeError: pass
    step(18); m1=mode(); ev(['key','Escape']); wait_mode('orbit'); step(40); ok('repeated clicks and Escape halfway in: back outside, door shut',m1=='fly' and mode()=='orbit' and near(cam(),pr,1e-3) and js('GBG.brz.car.D.L.ang')==0 and not js('GBG.camHold'),m1)
    for when,label in((14,'walking up'),(50,'in the doorway')):
        view(far,'-.05,.72,-.35'); sel('#gxSit'); step(when); z=js('GBG.camera.position.z'); js("GBG.select('mustang');1"); step(90); st=js("({m:GBG.getMode(),hold:!!GBG.camHold,cls:document.body.className.split(' ').filter(c=>c&&!c.startsWith('ig-')).join(' '),cv:GBG.CARS.brz.visible,cam:GBG.camera.position.toArray(),near:GBG.camera.near,min:GBG.controls.minDistance,en:GBG.controls.enabled,gt:GBG.quality.gtao.enabled,refl:GBG.refl.visible,snd:GBG.brz.snd.active})"); want=js('GBG.cams().single[0]'); ok(f'switching cars while {label}: clean Mustang view',st['m']=='mustang' and not st['hold'] and st['cls'] in('','gx-on') and not st['cv'] and near(st['cam'],want,.05) and st['near']==.1 and st['min']==3.4 and st['en'],st); js("GBG.select('brz');1"); step(120); ok(f'  BRZ comes back closed and off',js("GBG.brz.car.D.L.ang")==0 and S('ign')=='off' and mode()=='orbit')
    view(far,'-.05,.72,-.35'); sel('#gxSit'); wait_mode('seat'); js("GBG.brz.car.do('startSeq');GBG.brz.car.do('hazard');1"); step(20); js("GBG.select('mustang');1"); step(100); ok('switching cars during a preview leaves nothing running',not js('GBG.brz.car.busy()') and S('hazard') is False and S('ign')=='off' and js('GBG.brz.snd.active')==0 and js("document.body.className.split(' ').filter(c=>c&&!c.startsWith('ig-')).join(' ')") in('','gx-on'),js('JSON.stringify([GBG.brz.car.S.ign,GBG.brz.car.S.hazard,document.body.className])')); js("GBG.select('brz');1"); step(120)
    # ---- outside parts
    view(far,'-.05,.72,-.35'); pr=cam()
    for i,vp,vt in(('ext.splitter','5.4,1.0,-3.4','.6,.5,0'),('ext.skirtL','.6,1.3,-6.2','0,.5,0'),('ext.skirtR','.6,1.3,6.2','0,.5,0'),('ext.diffuser','-5.6,1.0,-1.6','-.6,.5,0'),('ext.duckbill','-5.4,1.7,-2.4','-.6,.7,0'),('ext.tipL','-5.0,.9,-2.2','-1.2,.4,0'),('ext.tipR','-5.0,.9,2.2','-1.2,.4,0')):
        if T: a=[float(x) for x in vp.split(',')]; b=[float(x) for x in vt.split(',')]; vp=','.join(str(b[k]+(a[k]-b[k])*1.35) for k in range(3))
        view(vp,vt); pr=cam(); p=partpx(i); 
        if not p: ok('press '+i,False,'not visible'); continue
        press(*p); step(1); o=js('GBG.brz.explorer.ui.open'); wait_mode('close'); r=js(f"(()=>{{const r=GBG.brz.explorer.rect('{i}');return [(r.x0+r.x1)/2,(r.y0+r.y1)/2]}})()"); q=js("(()=>{const b=document.querySelector('.gx-card').getBoundingClientRect();return [b.x,b.y,b.x+b.width,b.y+b.height]})()"); clear=not(q[0]<r[0]<q[2] and q[1]<r[1]<q[3]); 
        if i=='ext.tipL': sel('.gx-card [data-i="0"]'); step(70); mk=js("[...document.querySelectorAll('.gx-mark')].some(e=>e.classList.contains('on'))"); ok('exhaust card shows where the axle-back joins',mk and mode()=='close')
        sel('.gx-card .gx-x'); wait_mode('orbit'); ok(f'press {i}, close-up, back to the same orbit',o==i and clear and near(cam(),pr,1e-3),f'{o} card clear of part {clear}')
except Exception as e: import traceback; ok('run finished',False,traceback.format_exc()[-400:])
json.dump(R,open(out,'w'),indent=1); print(sum(r['ok'] for r in R),'of',len(R),'passed')
