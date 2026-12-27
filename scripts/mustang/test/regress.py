"""Ten full loops, the BRZ, Both, Lights, keyboard only, reduced motion, MECH MODE on both cars, memory. regress.py out.json"""
import sys,json,traceback; import flowlib as F; from flowlib import *
F.R.clear(); C='GBG.mus.car.'; X='GBG.mus.explorer.'; far='-1.0,1.45,-5.2'; tgt='.05,.72,-.35'; U=".gx-root:not(.gx-off) "
def mem(): return js("(()=>{const i=GBG.renderer.info.memory;let n=0;GBG.scene.traverse(()=>n++);return [i.geometries,i.textures,document.querySelectorAll('.gx-root').length,GBG.mus.explorer.handlers,n,GBG.renderer.info.programs.length]})()")
js(f"document.querySelector('#tSpin').classList.remove('on');GBG.controls.autoRotate=false;{X}leave();{C}settle();{X}arrive();1"); step(5)
def tapp(i): p=partpx(i); assert p,i; press(*p); step(1)
def loops():
    M=[]; good=[]; view(far,tgt); js("GBG.renderer.render(GBG.scene,GBG.camera);1"); pr=cam()
    for k in range(10):
        tapp('ext.handleL'); step(50); d=js(C+'D.L.ang'); tapp('go.seatL'); a=wait_mode('seat'); js(X+"goto('start',true);1"); ev(['wait',60]); step(40); sel('.gx-card [data-i="0"]'); step(110); r=S('ign'); ev(['shot','/tmp/loop.png','gl']); js(C+"do('stop');1"); ev(['key','Escape']); step(30); sel('#gxExit'); b=wait_mode('orbit'); step(50); ev(['shot','/tmp/loop.png','gl']); good.append(bool(d>1 and a and r=='run' and b and near(cam(),pr,1e-3) and js(C+'D.L.ang')==0)); M.append(mem())
    ok('ten loops: handle, seat, engine start and stop, out, same outside view',all(good),good); ok('nothing piles up over ten loops (geometries, textures, UI, handlers, objects, shaders)',all(abs(a-b)<=2 for a,b in zip(M[2],M[-1])),f'{M[1]} {M[-1]}')
def others():
    js(C+"do('hazard');1"); js("GBG.select('brz');1"); step(120)
    for _ in range(60):
        if js('!!(GBG.brz&&GBG.brz.cab)'): break
        ev(['wait',500]); step(2)
    n=js("document.querySelectorAll('.gx-root:not(.gx-off)').length"); st=js("({c:document.body.className,sit:document.querySelector('.gx-root:not(.gx-off) #gxSit').innerText,hz:GBG.mus.car.S.hazard})"); ok('BRZ arrives with its own controls only',n==1 and 'gx-on' in st['c'] and not st['hz'],[n,st]); js("GBG.controls.autoRotate=false;1")
    view('-1.35,1.45,-4.6','-.05,.72,-.35'); sel('#gxSit'); 
    for _ in range(30):
        step(10)
        if js("GBG.brz.explorer.mode")=='seat': break
    step(20); js("GBG.brz.explorer.goto('mode.track',true);1"); ev(['wait',60]); step(40); a=js("GBG.brz.explorer.ui.open"); js("GBG.brz.explorer.closeCard(true);GBG.brz.explorer.exit();1"); step(260); ok('BRZ: sit, open a card, get out',a=='mode.track' and js("GBG.brz.explorer.mode")=='orbit',a)
    js("GBG.select('both');1"); step(120); q=js("({m:GBG.getMode(),a:GBG.CARS.mustang.visible,b:GBG.CARS.brz.visible,c:document.body.className})"); ok('Both shows both cars without either car’s controls',q['m']=='both' and q['a'] and q['b'] and 'gx' not in q['c'],q); js("GBG.select('mustang');1"); step(120); n=js("document.querySelectorAll('.gx-root:not(.gx-off)').length"); ok('Mustang comes back with its own controls only',n==1 and 'gx-on' in js('document.body.className') and js("document.querySelector('.gx-root:not(.gx-off) #gxHands')!==null"),n); js("GBG.controls.autoRotate=false;1"); step(5)
    g=lambda: js("(()=>{const M=GBG.CARS.mustang.children[0].userData.materials,o={};for(const k of Object.keys(M))if(/lamp|tail|head/.test(k)&&M[k].emissiveIntensity!==undefined)o[k]=+M[k].emissiveIntensity.toFixed(2);return o})()"); a=g(); sel('#tLights'); step(8); b=g(); sel('#tLights'); step(8); c=g(); ok('Lights button still works on the Mustang',a!=b and a==c,[a,b])
    js("document.querySelector('#panel').classList.remove('open');1"); ev(['key','ArrowRight'],['wait',50]); step(120); ok('arrow keys still switch cars outside',js('GBG.getMode()')!='mustang'); js("GBG.select('mustang');1"); step(120); js("GBG.controls.autoRotate=false;1")
def keys():
    view(far,tgt); js(f"document.querySelector('{U}#gxSit').focus();1"); ev(['key','Enter'],['wait',30]); wait_mode('seat'); step(6); js(f"document.querySelector('{U}.gx-keys button[tabindex=\"0\"]').focus();1"); ev(['key','ArrowRight']); ev(['key','ArrowRight']); step(30); f=js("document.activeElement.dataset.id"); ev(['key','Enter'],['wait',80]); step(40); o=js(X+'ui.open'); ok('keyboard: sit, step through controls, open a card with focus in it',f and o==f and 'gx-card' in js('document.activeElement.className'),[f,o]); ev(['key','Escape']); step(30); ok('  Escape closes the card and returns focus',js(X+'ui.open') is None and js("document.activeElement.dataset.id")==f)
    js("document.activeElement.blur();1"); y=js(X+'rig.yaw'); ev(['key','ArrowLeft'],['key','ArrowLeft']); step(3); ok('  arrow keys look around and do not switch cars',js(X+'rig.yaw')<y-.05 and js('GBG.getMode()')=='mustang'); nm=js("[...document.querySelectorAll('.gx-root button')].filter(b=>!(b.innerText.trim()||b.getAttribute('aria-label')||b.textContent.trim())).length"); ok('  every button has a name',nm==0,nm); ev(['key','Escape']); wait_mode('orbit'); ok('  Escape at the top level gets out of the car',mode()=='orbit'); step(40)
def calm():
    js(X+"calm(true);1"); view(far,tgt); pr=cam(); sel('#gxSit'); step(2); ev(['wait',320]); step(4); a=mode(); js(X+"exit();1"); ev(['wait',320]); step(4); ok('reduced motion: a short fade replaces every camera move',a=='seat' and mode()=='orbit' and near(cam(),pr,1e-3),a); js(X+"calm(false);1"); step(40)
def mech():
    for car,A in(('mustang','mus'),('brz','brz')):
        js(f"GBG.select('{car}');1"); step(130); js(f"GBG.controls.autoRotate=false;GBG.{A}.car.setDoor('L',true);1"); step(50); ev(['js',"document.querySelector('#mechBtn').click();1"],['wait',2500])
        for _ in range(34): step(20); ev(['wait',60])
        m=js(f"({{robot:document.querySelector('#mechBtn').classList.contains('robot'),door:GBG.{A}.car.D.L.ang,live:GBG.{A}.explorer.live}})"); ok(f'MECH MODE {car}: door shuts, car becomes the robot',m['robot'] and m['door']==0 and not m['live'],m); ev(['shot',f'/home/claude/mus/t/mech_{car}.png']); ev(['js',"document.querySelector('#mechBtn').click();1"],['wait',300])
        for _ in range(44): step(20); ev(['wait',60])
        m=js(f"({{robot:document.querySelector('#mechBtn').classList.contains('robot'),live:GBG.{A}.explorer.live,cab:!!GBG.{A}.cab}})"); js(f"GBG.{A}.car.setDoor('L',true);1"); step(50); ok(f'MECH MODE {car}: back to a car whose door opens',not m['robot'] and m['live'] and m['cab'] and js(f"GBG.{A}.car.D.L.ang")>1,m); ev(['shot',f'/home/claude/mus/t/after_{car}.png']); js(f"GBG.{A}.car.setDoor('L',false);1"); step(50)
    js("GBG.select('mustang');1"); step(120); js("GBG.controls.autoRotate=false;1")
def memory():
    js("GBG.select('brz');1"); step(120)
    for _ in range(60):
        if js('!!GBG.brz.cab'): break
        ev(['wait',500]); step(2)
    a=mem(); js("GBG.select('mustang');1"); step(60); step(80,1000); b=mem(); un=js('GBG.brz.cab===null'); js("GBG.controls.autoRotate=false;1"); view(far,tgt); ok('BRZ cabin memory is released a minute after leaving, without disturbing the Mustang',un and b[0]<a[0] and 'gx-on' in js('document.body.className'),f'geometries {a[0]} to {b[0]}'); sel('#gxSit'); s=wait_mode('seat'); step(20,1000); ok('  and it does not interrupt someone sitting in the Mustang',s and mode()=='seat' and 'gx-in' in js('document.body.className')); js(X+"exit();1"); wait_mode('orbit'); step(40)
for w in (sys.argv[2].split(',') if len(sys.argv)>2 else ['loops','others','keys','calm','mech','memory']):
    try: globals()[w]()
    except Exception: ok(w+' (stopped early)',False,traceback.format_exc()[-400:])
json.dump(F.R,open(sys.argv[1],'w'),indent=1); print(sum(r['ok'] for r in F.R),'of',len(F.R),'passed')
