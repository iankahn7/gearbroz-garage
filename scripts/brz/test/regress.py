"""Ten full loops, car switching, the Mustang, MECH MODE, keyboard-only use, reduced motion and memory. regress.py out.json"""
import sys,json; from q import ask
import flowlib as F
from flowlib import *
F.R.clear(); out=sys.argv[1]
def mem(): return js("(()=>{const i=GBG.renderer.info.memory;let n=0;GBG.scene.traverse(()=>n++);return [i.geometries,i.textures,document.querySelectorAll('.gx-root').length,GBG.brz.explorer?GBG.brz.explorer.handlers:0,n,GBG.renderer.info.programs.length]})()")
def hold(selr,ms):
    p=js(f"(()=>{{const b=document.querySelector({json.dumps(selr)});b.scrollIntoView({{block:'center'}});const r=b.getBoundingClientRect();return [r.x+r.width/2,r.y+r.height/2]}})()"); ev(['move',*p],['down'],['wait',40]); 
    for _ in range(int(ms/200)): ev(['step',50,4],['wait',36])
    ev(['up'],['wait',30]); step(2)
js("document.querySelector('#tSpin').classList.remove('on');GBG.controls.autoRotate=false;GBG.brz.explorer.leave();GBG.brz.car.settle();GBG.brz.explorer.arrive();1"); far='-1.35,1.45,-4.6'
try:
    if '-k' not in sys.argv:
        M=[]; good=[]; view(far,'-.05,.72,-.35'); js("GBG.renderer.render(GBG.scene,GBG.camera);1"); pr=cam()
        for k in range(10):
            p=partpx('ext.handleL'); press(*p); step(40); d=js('GBG.brz.car.D.L.ang'); p=partpx('go.seatL'); press(*p); a=wait_mode('seat'); js("GBG.brz.explorer.goto('mode.track',true);1"); ev(['wait',60]); step(40); hold('.gx-card [data-i="0"]',1200); t=S('track'); ev(['shot','/tmp/loop.png','gl']); hold('.gx-card [data-i="0"]',1200); t2=S('track'); ev(['key','Escape']); step(30); sel('#gxExit'); b=wait_mode('orbit'); step(30); ev(['shot','/tmp/loop.png','gl']); good.append(bool(d>1.1 and a and t and not t2 and b and near(cam(),pr,1e-3) and js('GBG.brz.car.D.L.ang')==0)); M.append(mem())
        ok('ten loops: handle, seat, hold TRACK, back to Normal, out, same outside view',all(good),good); ok('nothing piles up over ten loops (geometries, textures, UI, handlers, objects, shaders)',M[1]==M[-1] or all(abs(a-b)<=2 for a,b in zip(M[2],M[-1])),f'loop 2 {M[1]}, loop 10 {M[-1]}')
        # ---- mustang
        js("GBG.select('mustang');1"); step(110); m=js("(()=>{const c=GBG.CARS.mustang.userData.cabin;return {vis:GBG.CARS.mustang.visible,cabin:!!c,brz:GBG.CARS.brz.visible,cls:document.body.className}})()"); ok('Mustang comes back with its own cabin',m['vis'] and m['cabin'] and not m['brz'] and 'gx' not in m['cls'],m)
        a=js("GBG.cabin.materials.get('dial').emissiveIntensity"); sel('#tLights'); step(4); b=js("GBG.cabin.materials.get('dial').emissiveIntensity"); sel('#tLights'); step(4); ok('Mustang gauges still follow the Lights button',a==0 and b>0,[a,b]); c0=js('GBG.camera.position.toArray()'); W,H=js('[innerWidth,innerHeight]'); ev(['move',W*.5,H*.45],['down'],['move',W*.4,H*.45],['move',W*.3,H*.45],['up']); step(20); ok('orbiting the Mustang works and nothing opens',js('GBG.camera.position.toArray()')!=c0 and not js("document.querySelector('.gx-card.on')")); ev(['click',W*.5,H*.42],['wait',30]); step(4); ok('pressing the Mustang opens no BRZ card',not js("document.querySelector('.gx-card.on')")); js("document.querySelector('#panel').classList.remove('open');1")
        ev(['key','ArrowRight'],['wait',50]); step(110); ok('arrow keys still switch cars outside',js('GBG.getMode()')=='brz'); ev(['key','ArrowRight'],['wait',50]); step(110); st=js("({m:GBG.getMode(),a:GBG.CARS.mustang.visible,b:GBG.CARS.brz.visible,cls:document.body.className})"); ok('Both shows both cars without the BRZ controls',st['m']=='both' and st['a'] and st['b'] and 'gx' not in st['cls'],st); js("GBG.select('brz');1"); step(110); st0=js('GBG.brz.explorer.mode+GBG.brz.explorer.live')
        # ---- lights button outside
        sel('#tLights'); step(6); l=js("(()=>{const M=GBG.CARS.brz.children[0].userData.materials;return [M.gb_lamp.emissiveIntensity,M.gb_tail.emissiveIntensity]})()"); sel('#tLights'); step(6); l2=js("(()=>{const M=GBG.CARS.brz.children[0].userData.materials;return [M.gb_lamp.emissiveIntensity,M.gb_tail.emissiveIntensity]})()"); ok('Lights button still works on the BRZ',l[0]>=5 and l[1]>=5 and l2[0]<.1,[l,l2])
    # ---- keyboard only
    view(far,'-.05,.72,-.35'); js("document.querySelector('#gxSit').focus();1"); ev(['key','Enter'],['wait',30]); wait_mode('seat'); step(4); js("document.querySelector('.gx-keys button[tabindex=\"0\"]').focus();1"); ev(['key','ArrowRight']); ev(['key','ArrowRight']); step(30); f=js("document.activeElement.dataset.id"); hi=js('GBG.brz.cab.uniforms.uHk.value'); ev(['key','Enter'],['wait',80]); step(40); o=js('GBG.brz.explorer.ui.open'); foc=js("document.activeElement.className"); ok('keyboard: sit, step through controls, highlight, open a card with focus in it',f and o==f and hi>.5 and 'gx-card' in foc,[f,o,foc]); ev(['key','Tab']); t1=js("document.activeElement.innerText||document.activeElement.className"); ev(['key','Escape']); step(30); ok('  Escape closes the card and returns focus to the control',js('GBG.brz.explorer.ui.open') is None and js("document.activeElement.dataset.id")==f,js("document.activeElement.outerHTML").replace('"','')[:80])
    js("GBG.brz.explorer.goto('mode.track',true,document.querySelector('.gx-keys button'));1"); ev(['wait',60]); step(40); js("document.querySelector('.gx-card [data-i=\"0\"]').focus();1"); ev(['kdown','Enter'],['wait',30]); 
    for _ in range(7): ev(['step',50,4],['wait',36])
    ev(['kup','Enter']); step(3); ok('  holding Enter works TRACK',S('track')); ev(['key','Escape']); step(30); y=js('GBG.brz.explorer.rig.yaw'); js("document.activeElement.blur();1"); ev(['key','ArrowLeft'],['key','ArrowLeft']); step(3); ok('  arrow keys look around and do not switch cars',js('GBG.brz.explorer.rig.yaw')<y-.05 and js('GBG.getMode()')=='brz'); nm=js("[...document.querySelectorAll('.gx-root button')].filter(b=>!(b.innerText.trim()||b.getAttribute('aria-label')||b.textContent.trim())).length"); ok('  every button has a name',nm==0,nm); ev(['key','Escape']); wait_mode('orbit'); ok('  Escape at the top level gets out of the car',mode()=='orbit')
    # ---- reduced motion
    js("GBG.brz.explorer.calm(true);1"); view(far,'-.05,.72,-.35'); pr=cam(); sel('#gxSit'); step(2); ev(['wait',320]); step(4); a=mode(); js("GBG.brz.explorer.exit();1"); ev(['wait',320]); step(4); ok('reduced motion: a short fade replaces every camera move',a=='seat' and mode()=='orbit' and near(cam(),pr,1e-3),a); js("GBG.brz.explorer.calm(false);1"); step(40)
    # ---- MECH MODE from an open door
    js("GBG.brz.car.setDoor('L',true);GBG.brz.car.do('trunk');1"); step(40); ev(['js',"document.querySelector('#mechBtn').click();1"],['wait',2500]); 
    for _ in range(30): step(20); ev(['wait',60])
    m=js("({robot:document.querySelector('#mechBtn').classList.contains('robot'),door:GBG.brz.car.D.L.ang,live:GBG.brz.explorer.live,on:document.body.classList.contains('gx-on')})"); ok('MECH MODE: doors and trunk shut first, explore controls stand down',m['robot'] and m['door']==0 and not m['live'] and not m['on'],m); ev(['shot','t/mech.png']); ev(['js',"document.querySelector('#mechBtn').click();1"],['wait',300])
    for _ in range(40): step(20); ev(['wait',60])
    m=js("({robot:document.querySelector('#mechBtn').classList.contains('robot'),live:GBG.brz.explorer.live,on:document.body.classList.contains('gx-on'),cab:GBG.brz.cab.group.parent===GBG.CARS.brz})"); ok('MECH MODE: back to a car that can be explored',not m['robot'] and m['live'] and m['on'] and m['cab'],m); view(far,'-.05,.72,-.35'); p=partpx('ext.handleL'); press(*p); step(40); ok('  its door still opens after transforming',js('GBG.brz.car.D.L.ang')>1.1); ev(['shot','t/aftermech.png']); js("GBG.brz.car.setDoor('L',false);1"); step(40)
    # ---- letting go of memory
    a=mem(); js("GBG.select('mustang');1"); step(60); step(80,1000); b=mem(); un=js('GBG.brz.cab===null'); js("GBG.select('brz');1"); step(60); 
    for _ in range(40):
        if js('!!GBG.brz.cab'): break
        ev(['wait',500]); step(2)
    step(20); view(far,'-.05,.72,-.35'); sel('#gxSit'); s=wait_mode('seat'); ok('cabin memory is released a minute after leaving and loads again on return',un and b[0]<a[0] and s,f'geometries {a[0]} to {b[0]}, textures {a[1]} to {b[1]}'); js("GBG.brz.explorer.exit();1"); wait_mode('orbit')
except Exception as e: import traceback; print(traceback.format_exc()); ok('run finished',False,traceback.format_exc()[:900])
json.dump(F.R,open(out,'w'),indent=1); print(sum(r['ok'] for r in F.R),'of',len(F.R),'passed')
