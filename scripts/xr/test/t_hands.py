from xrig import *
import sys; sys.path.insert(0,'/home/claude/xr')
x=VR(900,900); x.enter(); x.J("__dev.primaryInputMode='hand';__tick(13.89,6)")
def shot(n,p=None,f=None):
    if p: x.J(f"HX.look({p if isinstance(p,str) else list(p)},{list(f) if f else 'null'})")
    x.secs(.2); x.shot(f'h_{n}.jpg')
x.ck('both hands tracked, no controllers',"['left','right'].every(s=>GBG.vr.app.I.H[s].tracked&&GBG.vr.app.I.H[s].kind==='hand'&&GBG.vr.app.I.H[s].jointsOk)"); x.secs(.3); shot('intro')
x.J("await HX.press('intro','Start exploring')"); x.ck('pinch presses a panel button',"!HX.panel('intro').shown")
x.J("HX.look([.1,1,1.3],[1.2,1.65,.1])"); x.J("await HX.click('left',HX.at('mustang.handleL'))"); x.secs(1.6); x.ck('pointing and pinching opens the door',"GBG.mus.car.doorOpen('L')>.95"); shot('door')
# palm toward the face brings up the strip
x.J("""const T=GBG.THREE,X=GBG.vr.app;HX.look([.1,1.3,1.3]);const hp=X.head.p.clone(),p=hp.clone().addScaledVector(X.head.f,.42).add(HX.v(0,-.18,0));const n=hp.clone().sub(p).normalize();
const up=n.clone().negate(),fw=new T.Vector3(1,0,0).applyQuaternion(X.head.q||new T.Quaternion()).cross(n).normalize(),rt=new T.Vector3().crossVectors(up,fw.clone().negate()).normalize(),z=new T.Vector3().crossVectors(rt,up);
const q=new T.Quaternion().setFromRotationMatrix(new T.Matrix4().makeBasis(rt,up,z)).premultiply(X.rig.quaternion.clone().invert()),r=p.clone().applyMatrix4(X.rig.matrixWorld.clone().invert());const h=__dev.hands.left;h.position.set(r.x,r.y,r.z);h.quaternion.set(q.x,q.y,q.z,q.w);__tick(13.89,3);const L=X.I.H.left;window.DOT=hp.clone().sub(L.wrist.p).normalize().dot(L.palmN)"""); print('palm dot',x.J("return DOT"))
if x.J("return DOT<.7"):
    # turn the hand until the palm normal faces the head
    x.J("const T=GBG.THREE,X=GBG.vr.app,h=__dev.hands.left;for(let i=0;i<3;i++){const L=X.I.H.left,w=X.head.p.clone().sub(L.wrist.p).normalize(),q=new T.Quaternion().setFromUnitVectors(L.palmN.clone(),w),c=new T.Quaternion(h.quaternion.x,h.quaternion.y,h.quaternion.z,h.quaternion.w),r=X.rig.quaternion.clone();const n=r.clone().invert().multiply(q).multiply(r).multiply(c);h.quaternion.set(n.x,n.y,n.z,n.w);__tick(13.89,3)}")
x.secs(.6); x.ck('turning the palm to the face shows the strip',"HX.panel('wrist').shown"); shot('palm')
x.J("GBG.vr.app.act('menu');__tick(13.89,6)"); x.J("await HX.poke('menu','Mustang GT')"); x.secs(.2); shot('menu'); print(x.J("return HX.panel('menu').hits().map(h=>h.o.l||h.o.slide?.l)"))
# poke with a fingertip
b=x.J("return HX.panel('menu').hits().map(h=>h.o.l).find(l=>/BRZ/.test(l||''))"); x.J(f"window.__pk=0;await HX.poke('menu','{b}')"); x.ck('a fingertip presses a button',"GBG.vr.app.mode.cur==='brz'"); x.J("GBG.vr.app.act('menuOff')")
# teleport with a pinch on the floor
x.J("GBG.vr.app.move.stand(5.35,0);__dev.quaternion.set(0,0,0,1);__tick(13.89,2);window.P0=GBG.vr.app.head.p.clone();const F=GBG.vr.app.head.p.clone().add(HX.v(-1.3,0,0));F.y=0;HX.look(F);await HX.aim('right',F);__tick(13.89,8);HX.trig('right',1);__tick(13.89,14);const h=GBG.vr.app.I.H.right;window.W=[F.toArray(),h.hit.toArray(),h.floor,h.panel?.id,h.hover?.id,h.ray.o.toArray(),h.ray.d.toArray(),h.hold?.id]"); print(x.J('return W')); shot('floor'); x.J("HX.trig('right',0)"); x.secs(.7); x.ck('pinch at the floor moves you there',"GBG.vr.app.head.p.distanceTo(P0)>.6")
# workbench: pull a part by hand
x.J("GBG.vr.app.act('mechanic','mustang')"); x.until("GBG.vr.app.mode.mech?.app",sec=60); x.secs(7.5); x.J("window.B=GBG.vr.app.mode.mech;B.app.mode('explode');__tick(13.89,2)"); x.secs(.5); x.J("await HX.press('mech','Take it apart')"); x.secs(3.4); shot('explode',"HX.v(0,0,0).setFromMatrixPosition(B.app.E.group.matrixWorld)"); x.ck('hands work on the workbench',"B.app.S.ex>.95")
x.J("__dev.primaryInputMode='controller';__tick(13.89,8)"); x.ck('switching back to controllers works mid-session',"GBG.vr.app.I.H.right.kind==='controller'&&GBG.vr.app.I.H.right.tracked"); x.J("__dev.primaryInputMode='hand';__tick(13.89,8)")
print('log',x.J("return GBG.vr.app.log")); x.J("GBG.vr.app.act('exit');await new Promise(r=>setTimeout(r,300));window.__hold=false;await new Promise(r=>setTimeout(r,600));window.__hold=true;__tick(20,3)"); x.ck('clean exit',"!GBG.renderer.xr.isPresenting&&!GBG.takeover")
# AR with hands
x.J("document.querySelector('#xrBar [data-k=ar]').click();await new Promise(r=>setTimeout(r,1000))"); x.until("GBG.vr.app&&GBG.vr.app.mode",sec=60); x.pg.evaluate(open('/home/claude/xr/hx.js').read()); x.J("window.A=GBG.vr.app.mode;__tick(13.89,3)"); x.secs(1.2); x.J("await HX.press('ar','My car is parked and off')"); x.secs(.6); x.J("await HX.press('ar','Preview BRZ')"); x.until("A.replica&&A.stage==='rough'",sec=60); x.secs(.6); x.ck('AR opens and places with hands',"A.stage==='rough'"); shot('arrough'); x.J("await HX.press('ar','Show the engine')"); x.until("A.stage==='live'&&A.bench",sec=60); x.until("A.bench.app.CAR",sec=30); x.secs(1); x.ck('preview without a car present',"A.stage==='live'&&A.bench.app.W.xray"); shot('arlive',"HX.v(.6,.6,0).applyMatrix4(A.veh.matrixWorld)")
print('log',x.J("return GBG.vr.app.log")); x.done(); sheet([f'h_{n}.jpg' for n in 'intro door palm menu floor explode arrough arlive'.split()],'/tmp/s1.jpg',3,680)
