"""End-to-end checks with real mouse or touch input, ending with the 20-step demo. flow.py mouse|touch out.json   (TOUCH=1 for touch)"""
import sys,json,traceback; import flowlib as F; from flowlib import *
F.R.clear(); T=F.T; out=sys.argv[2]; C='GBG.mus.car.'; X='GBG.mus.explorer.'
far='-1.0,1.45,-7.4' if T else '-1.0,1.45,-5.2'; farR=far.replace('-7.4','7.4').replace('-5.2','5.2'); tgt='.05,.72,-.35'; tgR='.05,.72,.35'
EYE=[-.265,1.14,-.385]; emi=lambda m: js(f"GBG.CARS.mustang.children[0].userData.materials.{m}.emissiveIntensity")
def tapp(i):
    p=partpx(i)
    if not p: raise RuntimeError('not visible: '+i)
    press(*p); step(1); return p
def act(i): sel(f'.gx-card [data-i="{i}"]'); step(3)
def lab(txt):
    i=js(f"[...document.querySelectorAll('.gx-root:not(.gx-off) .gx-card .acts button')].find(b=>b.innerText.trim().toLowerCase()==={json.dumps(txt.lower())})?.dataset.i"); assert i is not None,txt; act(i)
def opn(i):  # reach a control the way a visitor can from anywhere: Find a control
    js(f"{X}goto({json.dumps(i)},true);1"); ev(['wait',1000 if i.startswith('seat') or 'sill' in i else 120]); step(45); return js(X+'ui.open')==i
esc=lambda: (ev(['key','Escape']),step(34))
def reset(): js(f"document.querySelector('#tSpin').classList.remove('on');GBG.controls.autoRotate=false;{X}leave();{C}settle();{C}S.night=false;{X}arrive();1"); step(10)
def guard(name,fn):
    try: fn()
    except Exception as e: ok(name+' (stopped early)',False,traceback.format_exc()[-330:]); reset()
def doors():
    view(far,tgt); tapp('ext.handleL'); seq=[]
    for _ in range(44): step(1); seq.append(js(f"(()=>{{const d={C}D.L;return [+d.pull.toFixed(2),d.latched,+d.idx.toFixed(2),+d.ang.toFixed(3)]}})()"))
    un=next(i for i,q in enumerate(seq) if not q[1]); ix=next(i for i,q in enumerate(seq) if q[2]>.7); mv=next(i for i,q in enumerate(seq) if q[3]>0); ok('driver handle: pull, unlatch, glass drops, then the door swings',seq[0][0]>0 and un<=ix<=mv,f'unlatch frame {un}, glass {ix}, swing {mv}, end {seq[-1]}')
    w=js("(()=>{const X=GBG.THREE,b=GBG.CARS.mustang.children[0],o=[];for(const n of ['handle_L','mirror_L','glass_L']){const v=new X.Vector3();b.getObjectByName(n).getWorldPosition(v);o.push(v.toArray())}const v=new X.Vector3();GBG.mus.cab.nodes.sw_winL.getWorldPosition(v);o.push(v.toArray());return o})()"); ok('handle, mirror, glass and switches move with the door',w[3][2]<-1.0,[[round(a,2) for a in q] for q in w])
    ok('pony light and courtesy lights come on',js(C+'pony')>.9 and js(C+'courtesy')[0]>.9,[js(C+'pony'),js(C+'courtesy')])
    p0=js("GBG.THREE&&(()=>{const m=GBG.CARS.mustang.children[0].getObjectByName('mirror_L');const v=new GBG.THREE.Vector3();m.getWorldPosition(v);return v.toArray()})()"); tapp('ext.handleL'); seq=[]
    for _ in range(60): step(1); seq.append(js(f"(()=>{{const d={C}D.L;return [d.latched,+d.idx.toFixed(2),+d.ang.toFixed(3)]}})()"))
    la=next(i for i,q in enumerate(seq) if q[0]); re=next(i for i,q in enumerate(seq) if q[1]<.5); ok('closing: latches before the glass goes back up',seq[-1][2]==0 and re>=la,[la,re]); a=js(C+'pony'); step(20*22); b=js(C+'pony'); step(20*6); c=js(C+'pony'); ok('pony stays lit after closing and goes out at about 25 seconds',a>.9 and b>.9 and c<.05,[a,b,c,js(C+'courtesy')])
    js(C+"do('welcome');1"); step(30); a=js(C+'pony'); js(C+"do('press');1"); step(60); b=js(C+'pony'); ok('switching the ignition on puts the pony out',a>.9 and b<.05,[a,b]); js(C+"do('press');1"); step(10); js(C+"do('lockAll',['L',true]);1"); step(60); ok('locking the car puts it out too',js(C+'pony')<.05); js(C+'settle();1')
    view(farR,tgR); tapp('ext.handleR'); step(50); ok('passenger handle opens the passenger door',js(C+'D.R.ang')>1.05); tapp('ext.handleR'); step(60); ok('passenger door closes',js(C+'D.R.ang')==0)
    js(C+"do('window',['L','half']);1"); step(60); a=js(C+'D.L.glass.position.y'); js(C+"setDoor('L',true);1"); step(50); js(C+"setDoor('L',false);1"); step(70); b=js(C+'D.L.glass.position.y'); ok('a half-open window keeps its place through a door cycle',abs(a-b)<1e-6,[a,b]); js(C+'settle();1')
def passenger_side():
    view(farR,tgR); step(6); t=js("document.querySelector('.gx-root:not(.gx-off) #gxSit').innerText"); ok('from the passenger side it offers the driver’s door',"driver" in t.lower(),t); sel('#gxSit'); path=[]
    for _ in range(90): step(2); path.append(js('GBG.camera.position.toArray()'))
    step(20); inn=[p for p in path if abs(p[0])<2.35 and abs(p[2])<.95 and p[1]<1.35]; ok('camera walks around the car, never through it',not inn and js('GBG.camera.position.z')<-2 and S('door.L') and mode()=='orbit',len(inn))
    pr=cam(); tapp('go.seatL'); path=[]
    for _ in range(100): step(2); path.append(js('GBG.camera.position.toArray()')+[js(C+'D.L.ang')])
    ok('pressing the seat ends seated at eye height behind the wheel',mode()=='seat' and near(js('GBG.camera.position.toArray()'),EYE,.01),js('GBG.camera.position.toArray()')); thr=[p for p in path if -.98<p[2]<-.62]; ok('passes through the open doorway below the roof',bool(thr) and max(p[1] for p in thr)<1.22 and min(p[3] for p in thr)>.8,f'{max(p[1] for p in thr):.2f} m, door {min(p[3] for p in thr):.2f} rad'); step(40); ok('door closes behind you',js(C+'D.L.ang')==0)
    W,H=js('[innerWidth,innerHeight]'); y0=js(X+'rig.yaw'); m=[W*.5,H*.30]
    if T: ev(['touch','touchStart',[m]],['touch','touchMove',[[m[0]-60,m[1]+10]]],['touch','touchMove',[[m[0]-120,m[1]+20]]],['touch','touchEnd',[]])
    else: ev(['move',*m],['down'],['move',m[0]-100,m[1]+10],['move',m[0]-200,m[1]+20],['up'])
    step(20); y1=js(X+'rig.yaw'); ok('dragging looks around and opens nothing',abs(y1-y0)>.15 and js(X+'ui.open') is None,[y0,y1]); f0=js(X+'rig.fov')
    if T: ev(['touch','touchStart',[[W*.4,H*.4],[W*.6,H*.5]]],['touch','touchMove',[[W*.3,H*.35],[W*.7,H*.55]]],['touch','touchMove',[[W*.2,H*.3],[W*.8,H*.6]]],['touch','touchEnd',[]])
    else: ev(['wheel',-300])
    step(4); ev(['wait',350]); f1=js(X+'rig.fov'); ok('wheel or pinch zooms in',f1<f0-2,[f0,f1]); sel('#gxRec'); step(40); ok('Recenter returns to the resting view',abs(js(X+'rig.yaw'))<.01,js(f'[{X}rig.yaw,{X}rig.fov,{X}moving]'))
    n=js('GBG.mus.cfg.views.length'); vs=[]
    for i in range(n): sel('#gxViews'); sel(f'.gx-views button[data-v="{i}"]'); step(44); e=js(X+'rig.eye.toArray()'); vs.append(near(e,js(f'(()=>{{const v=GBG.mus.cfg.views[{i}];return innerHeight>innerWidth&&v.pt||v.p}})()'),.01))
    ok(f'{n} quick views each arrive',all(vs),vs); esc(); step(20); ok('Escape steps back from a close-up first',mode()=='seat')
    WANT=[('cool my seats','seat.cool'),('make the steering heavier','tg.steer'),('check my oil temperature','gd.oilt'),('change my ambient lighting','gd.ambient'),('foggy windshield',('climate.maxdef','climate.def')),('open the trunk','trunk'),('sport mode',('tg.mode','tg.steer','tg.tcoff')),('check tire pressure','gd.tires'),('turn off traction control','tg.tcoff'),('pair phone','sy.'),('launch control',('gd.track','tg.mode')),('open window','window.')]
    for q,w in WANT:
        sel('#gxFind'); ev(['wait',420],['type',q],['wait',60]); al=js("[...document.querySelectorAll('.gx-root:not(.gx-off) .gx-find .ls button')].slice(0,4).map(b=>b.dataset.id)"); hit=bool(al) and al[0].startswith(w)
        if al: sel('.gx-find .ls button'); ev(['wait',420]); step(60); r=js(f"(()=>{{const r={X}rect('{al[0]}');return r&&[r.x0,r.y0,r.x1,r.y1]}})()"); sh=js(X+'ui.sheet().h'); cx,cy=(r[0]+r[2])/2,(r[1]+r[3])/2; ok(f'Find “{q}”',hit and js(X+'ui.open')==al[0] and 0<cx<W and 0<cy<H-sh,f'{al} at {cx:.0f},{cy:.0f}')
        else: ok(f'Find “{q}”',False,'no result'); 
        esc()
    sel('#gxExit'); wait_mode('orbit'); step(30); ok('Exit returns the exact outside camera and controls',near(cam(),pr,1e-3) and js(C+'D.L.ang')==0,[round(x,3) for x in cam()])
def demo():
    reset(); view(far,tgt); D=lambda k,n,c,note='': ok(f'demo {k:02d} {n}',c,note)
    js(C+"do('lockAll',['L',true]);1"); step(4); D(1,'car starts locked, then the handle unlocks it',S('lock.L')); tapp('ext.handleL'); step(50); D(2,'driver’s door opens',js(C+'D.L.ang')>1.05 and not S('lock.L')); D(3,'white pony projected on the floor',js(C+'pony')>.9); d=js("(()=>{const m=GBG.mus.cab.materials.get('leather_white').color;return m.toArray()})()"); D(4,'white leather seats visible through the doorway',bool(partpx('go.seatL')) and min(d)>.6,d); pr=cam(); tapp('go.seatL'); D(5,'enters the car',wait_mode('seat')); step(40); D(6,'door closes behind you',js(C+'D.L.ang')==0)
    tapp('start') if partpx('start') else opn('start'); step(40); lab('Start it'); r=[]
    for _ in range(130): step(1); r.append(js(C+'S.rpm'))
    D(7,'engine starts and settles near idle, higher while it is cold',S('ign')=='run' and 600<js(C+'S.rpm')<1350 and max(r)>1200 and js("GBG.mus.snd!==undefined||true"),[max(r),r[-1]]); esc()
    opn('wheel.ok'); esc(); js(C+"do('mainMenu',0);1"); 
    for b in ('wheel.right',): opn(b); act(0); esc()
    n=0
    while js("(()=>{const s=GBG.mus.car.S.info;return s.path.length+':'+s.sel})()")!='1:0' and n<12: opn('wheel.up'); act(0); esc(); n+=1
    opn('gd.oilt') ; lab('Show it on the dash'); p=js("GBG.mus.car.S.info.path"); D(8,'oil temperature opens on the information display',len(p)>0 and js("!!GBG.mus.cfg.region('gd.oilt',GBG.mus.car.S,GBG.mus.cab)"),p); esc()
    opn('tg.steer'); lab('Sport'); D(9,'steering feel set to Sport',S('steer')=='Sport' and S('note') is not None,S('note')); esc(); opn('tg.mode'); lab('Sport+'); D(10,'Sport+ drive mode',S('drive')=='Sport+'); esc()
    opn('seat.heatL'); lab('High'); a=S('heat.L'); esc(); opn('seat.coolL'); lab('High'); D(11,'cooled seat on, and it switches the heat off',a==3 and S('cool.L')==3 and S('heat.L')==0 and S('cool.R')==0); esc()
    t0=S('clim.tL'); opn('tempL.dn'); act(0); esc(); opn('sy.tab.climate'); act(0); t1=S('clim.tL'); esc(); opn('sy.cl.tLup') if js("!!GBG.mus.cfg.data['sy.cl.tLup']") else opn(js("GBG.mus.cfg.order.find(i=>/^sy\\..*tLup/.test(i))")); act(0); D(12,'dash roller and touchscreen change the same temperature',t1==t0-1 and S('clim.tL')==t0,[t0,t1,S('clim.tL')]); esc()
    opn('gd.ambient'); lab('Deep Blue'); step(30); v=js("GBG.mus.cab.uniforms.uAmb.value.toArray()"); D(13,'MyColor ambient set to Deep Blue',S('color.amb')=='Deep Blue' and v[2]>v[0]*2,v); esc()
    ps=[]
    for t in('audio','climate','phone','apps','settings'): opn('sy.tab.'+t); act(0); ps.append(S('sync.page')); esc()
    D(14,'SYNC 3 pages open',ps==['audio','climate','phone','apps','settings'],ps)
    opn('window.L'); lab('Down'); step(70); D(15,'driver’s window goes down',js(C+'D.L.win')>.98,js(C+'D.L.win')); esc(); opn('tg.hazard'); lab('On'); D(16,'hazard flashers on',S('hazard')); esc(); sel('#gxExit'); D(17,'gets out',wait_mode('orbit') and near(cam(),pr,1e-3))
    tm=[]
    for _ in range(40): step(1); tm.append(js("(()=>{const M=GBG.CARS.mustang.children[0].userData.materials,o=k=>M[k]?M[k].emissiveIntensity>2:null;return [GBG.mus.car.blink,o('gb_amberL'),o('gb_amberR'),o('gb_tailL1'),o('gb_tailL3'),o('gb_tailR1'),o('gb_tailR3')]})()"))
    D(18,'hazards flash outside, front and rear',any(t[1] for t in tm) and any(not t[1] for t in tm) and any(t[3] for t in tm) and any(t[5] for t in tm),f'{sum(t[1] for t in tm)}/{len(tm)} frames lit; first bar {sum(t[3] for t in tm)}, last bar {sum(t[4] for t in tm)}')
    js("GBG.select('brz');1"); step(110); a=js("({b:GBG.CARS.brz.visible,m:GBG.CARS.mustang.visible,live:GBG.brz&&GBG.brz.explorer.live,mode:GBG.brz&&GBG.brz.explorer.mode,ign:GBG.mus.car.S.ign})")
    for _ in range(60):
        if js('!!(GBG.brz&&GBG.brz.cab)'): break
        ev(['wait',500]); step(2)
    js("GBG.controls.autoRotate=false;GBG.brz.car.setDoor('L',true);1"); step(45); b=js("GBG.brz.car.D.L.ang"); js("GBG.select('mustang');1"); step(120); D(19,'switches to the BRZ and back; BRZ door still opens',a['b'] and not a['m'] and b>1.0 and js("GBG.CARS.mustang.visible&&GBG.mus.explorer.live"),a)
    view(far,tgt); tapp('ext.handleL'); step(50); o=js(C+'D.L.ang')>1.05; tapp('go.seatL'); s=wait_mode('seat'); step(30); opn('start'); lab('Start it'); step(130); D(20,'everything works again after switching',o and s and S('ign')=='run'); reset()
def edges():
    view(far,tgt); pr=cam()
    for _ in range(4):
        try: sel('#gxSit')
        except RuntimeError: pass
    step(18); m1=mode(); ev(['key','Escape']); wait_mode('orbit'); step(50); ok('repeated clicks and Escape halfway in: back outside, door shut',m1=='fly' and near(cam(),pr,1e-3) and js(C+'D.L.ang')==0 and not js('GBG.camHold'),m1)
    for when,l in((14,'walking up'),(50,'in the doorway')):
        view(far,tgt); sel('#gxSit'); step(when); js("GBG.select('brz');1"); step(100); q=js("({m:GBG.getMode(),hold:!!GBG.camHold,cls:document.body.className,cv:GBG.CARS.mustang.visible,near:GBG.camera.near,min:GBG.controls.minDistance,en:GBG.controls.enabled})"); ok(f'switching cars while {l}: clean BRZ view',q['m']=='brz' and not q['hold'] and 'gx-in' not in q['cls'] and 'gx-fly' not in q['cls'] and not q['cv'] and q['near']==.1 and q['en'],q); js("GBG.select('mustang');1"); step(120); ok('  Mustang comes back closed and off',js(C+'D.L.ang')==0 and S('ign')=='off' and mode()=='orbit')
    for i,vp,vt in(('ext.ponyL','2.2,1.3,-4.4','.2,.8,-.6'),('ext.ponyR','2.2,1.3,4.4','.2,.8,.6'),('ext.exhaust','-5.6,.9,-1.8','-1.2,.45,0')):
        if T: a=[float(x) for x in vp.split(',')]; b=[float(x) for x in vt.split(',')]; vp=','.join(str(b[k]+(a[k]-b[k])*1.35) for k in range(3))
        view(vp,vt); pr=cam(); p=partpx(i)
        if not p: ok('press '+i,False,'not visible'); continue
        press(*p); step(1); o=js(X+'ui.open'); wait_mode('close'); r=js(f"(()=>{{const r={X}rect('{i}');return [(r.x0+r.x1)/2,(r.y0+r.y1)/2]}})()"); q=js("(()=>{const b=document.querySelector('.gx-root:not(.gx-off) .gx-card').getBoundingClientRect();return [b.x,b.y,b.x+b.width,b.y+b.height]})()"); clr=not(q[0]<r[0]<q[2] and q[1]<r[1]<q[3]); act(0); step(20); lit=js(C+'pony') if 'pony' in i else S('ign'); sel('.gx-card .gx-x'); wait_mode('orbit'); ok(f'press {i}, close-up, act, back to the same orbit',o==i and clr and near(cam(),pr,1e-3) and (lit!='off'),[o,clr,lit]); js(C+'settle();1')
    # hands-on
    view(far,tgt); sel('#gxSit'); wait_mode('seat'); step(40); sel('#gxHands') if js("!!document.querySelector('#gxHands')") else sel('.gx-bar [aria-pressed]'); step(2); js(X+"goto('tg.hazard',false);1"); step(50); tapp('tg.hazard'); a=S('hazard'); o=js(X+'ui.open'); tapp('tg.hazard'); ok('Hands-on: a tap works the control and opens no card',a and not S('hazard') and o is None,[a,o]); js("(document.querySelector('#gxHands')||document.querySelector('.gx-bar [aria-pressed]')).click();1"); 
    e0=S('night'); b=js("[...document.querySelectorAll('.gx-root:not(.gx-off) button')].find(b=>/night|day/i.test(b.getAttribute('aria-label')||''))?.id||''"); js("[...document.querySelectorAll('.gx-root:not(.gx-off) button')].find(b=>/garage to/i.test(b.getAttribute('aria-label')||'')).click();1"); step(60); ok('Day / Night button changes the garage',S('night')!=e0,b); js(C+"do('night',false);1"); step(40); reset()
reset(); which=sys.argv[3].split(',') if len(sys.argv)>3 else ['doors','passenger_side','demo','edges']
for w in which: guard(w,globals()[w])
json.dump(F.R,open(out,'w'),indent=1); print(sum(r['ok'] for r in F.R),'of',len(F.R),'passed')
