from xrig import *
import sys
car=sys.argv[1] if len(sys.argv)>1 else 'mustang'
x=VR(900,900); x.enter(); x.J("await HX.press('intro','Start exploring')")
def shot(n,p=None,f=None):
    if p: x.J(f"HX.look({p if isinstance(p,str) else list(p)},{list(f) if f else 'null'})")
    x.shot(f'm_{n}.jpg')
x.J(f"GBG.vr.app.act('mechanic','{car}')"); print('open',x.until("GBG.vr.app.mode.mech?.app",sec=60)); time.sleep(1); x.secs(1.6); shot('rise'); x.secs(5.5); x.ck('engine is on the bench',"GBG.vr.app.mode.mech.where==='bench'")
shot('bench',"HX.v(0,0,0).setFromMatrixPosition(GBG.vr.app.mode.mech.app.E.group.matrixWorld).add(HX.v(0,.1,0))"); print(x.J("const X=GBG.vr.app;return [X.draws,X.tris,X.log]"))
x.J("window.B=GBG.vr.app.mode.mech;window.EP=(n,i=-1)=>B.app.E.at(n,i).applyMatrix4(B.app.E.group.matrixWorld);const p=HX.v(0,0,0).setFromMatrixPosition(B.app.E.group.matrixWorld);await HX.aim('right',p.clone().add(HX.v(.05,.25,0)))"); x.J("for(let i=0;i<40;i++){__tick(13.89,1);await new Promise(r=>setTimeout(r,12))}"); print('hover',x.J("return B.app.S.hover&&[B.app.S.hover.mesh,B.app.S.hover.id]")); x.ck('pointing names a part',"!!B.app.S.hover?.id")
x.J("HX.trig('right',1);__tick(13.89,4);HX.trig('right',0);__tick(13.89,4);for(let i=0;i<20;i++){__tick(13.89,1);await new Promise(r=>setTimeout(r,15))}"); x.ck('selecting opens its card',"!!B.app.S.sel"); shot('select')
x.J("await HX.press('mech','Section')"); x.J("await new Promise(r=>setTimeout(r,400))"); x.secs(.6); x.ck('section opens',"B.app.W.sec?.type==='cyl'"); shot('section')
print(x.J("return [...B.main.hits()].map(h=>h.o.l||'~'+h.o.slide?.l).join(' | ')"))
x.J("await HX.press('mech','Exploded')"); x.secs(.3); x.J("await HX.press('mech','Take it apart')"); x.secs(3.4); x.ck('engine comes apart',"B.app.S.ex>.95"); shot('explode'); x.J("await HX.press('engine','Restore assembly')"); x.secs(3.2); x.ck('restore assembly puts it back',"B.app.S.ex<.02")
x.J("await HX.press('mech','Flow')"); x.J("await new Promise(r=>setTimeout(r,300))"); x.secs(1); shot('flow'); x.ck('air flow on',"B.app.W.flows.has('air')")
x.J("await HX.press('mech','Run')"); x.until(f"GBG.ign.E.{car}.fired",sec=40); x.secs(2); x.ck('engine runs from the same simulation',f"GBG.ign.E.{car}.fired&&B.app.clock.rpm>400"); shot('run')
x.J("await HX.press('mech','Lessons')"); x.J("await new Promise(r=>setTimeout(r,300))"); x.secs(.3); shot('lessons'); print(x.J("return [...B.main.hits()].map(h=>h.o.l).join(' | ')"))
x.J("const h=B.main.hits().filter(h=>h.o.v?.[0]==='lesson')[0];await HX.press('mech',h.o.l)"); x.J("await new Promise(r=>setTimeout(r,300))"); x.secs(.6); x.ck('lesson speaks beside the engine',"B.talk.shown&&!!B.app.S.lesson"); shot('lesson')
x.J("await HX.press('say','Next')"); x.secs(.4); x.ck('lesson steps on',"B.app.S.step===1")
x.J("await HX.press('mech','Quiz')"); x.J("await new Promise(r=>setTimeout(r,300))"); x.secs(.3); x.J("await HX.press('mech','Beginner')"); x.J("await new Promise(r=>setTimeout(r,300))"); x.secs(.4); x.ck('quiz starts',"!!B.app.S.quiz"); shot('quiz')
# pull a part out and give it back
x.J("await HX.press('mech','Inspect')"); x.J("await new Promise(r=>setTimeout(r,300))"); x.secs(.5); n="'oilpan'"
x.J(f"HX.look(EP({n}));await HX.aim('right',EP({n}));for(let i=0;i<40;i++){{__tick(13.89,1);await new Promise(r=>setTimeout(r,12))}}"); print('hover',x.J("return B.app.S.hover&&[B.app.S.hover.mesh,B.app.S.hover.id]"))
x.J("HX.grip('right',1);__tick(13.89,6);const r=GBG.vr.app.I.H.right.ray;HX.put('right',r.o.clone().add(HX.v(.15,.25,0)),r.d.clone().add(HX.v(0,.45,0)));__tick(13.89,60)"); x.ck('a part comes out in the hand',"B.out.length===1&&B.out[0].holders.length===1"); shot('pull'); x.J("HX.grip('right',0);__tick(13.89,6)"); x.ck('it stays where it is let go',"B.out.length===1&&!B.out[0].back")
x.J("await HX.press('mech','Return this part')"); x.secs(1.2); x.ck('and returns to its place',"B.out.length===0")
# back into the car, x-ray
x.J("await HX.press('mech','X-ray')"); x.J("await new Promise(r=>setTimeout(r,300))"); x.secs(5.5); x.until("B.app.CAR",sec=30); x.secs(1); x.ck('engine returns to the car',"B.where==='car'"); x.ck('drivetrain shows in the car',"B.app.CAR.group.visible&&B.app.W.xray"); x.J(f"GBG.vr.app.move.stand(3.2,{'5.6' if car=='mustang' else '-5.6'},{'.55' if car=='mustang' else '2.6'});__dev.quaternion.set(0,0,0,1);__tick(13.89,2);B.arrange();__tick(13.89,2)"); shot('xray',(0,.5,2.35 if car=='mustang' else -2.35)); print(x.J("const X=GBG.vr.app;return [X.draws,X.tris,X.log]"))
x.J("GBG.vr.app.act('mechOut')"); x.secs(1); x.ck('back to the garage',"!GBG.vr.app.mode.mech&&GBG.vr.app.mode.cars.mustang.root.visible&&!document.querySelector('.gm.on')")
print(x.J("return GBG.vr.app.log")); x.done()
