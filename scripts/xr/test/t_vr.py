from xrig import *
x=VR(900,900); x.enter(); S=[]
def shot(n,p=None,f=None):
    if p: x.J(f"HX.look({list(p)},{list(f) if f else 'null'})")
    im=x.shot(f's_{n}.jpg'); S.append((n,im))
x.ck('session is presenting',"GBG.renderer.xr.isPresenting===true"); x.ck('both controllers tracked',"GBG.vr.app.I.H.left.tracked&&GBG.vr.app.I.H.right.tracked")
x.J("await HX.press('intro','Start exploring')"); x.ck('intro closes from a ray press',"!HX.panel('intro').shown")
# doors by ray
x.J("HX.look([.1,1,1.3],[1.2,1.65,.1])"); x.J("await HX.click('left',HX.at('mustang.handleL'))"); x.secs(1.6); x.ck('driver door opens from the ray',"GBG.mus.car.doorOpen('L')>.95"); shot('door',(.3,.8,1.6),(.9,1.62,-.2))
# hood
x.J("HX.look([1.6,1,2.35],[3.3,1.65,1.2]);await HX.click('right',HX.at('mustang.hood'))"); x.secs(3); x.ck('hood opens',"GBG.mus.explorer.hood.isOpen"); shot('hood',(1.5,.95,2.35),(3.0,1.68,1.7)); x.ck('bay labels show',"GBG.vr.app.LB.list.length===4")
x.J("await HX.click('right',HX.at('mustang.bay.intake'))"); x.ck('bay part opens a card',"HX.panel('card').shown&&GBG.vr.app.mode.cars.mustang.hood.mats.U.uHi.value>=0"); x.secs(.3); shot('baycard',(1.9,1.1,2.1),(3.0,1.68,1.7))
# seat
x.J("await HX.press('card','×')"); x.J("HX.look([.1,1,1.3],[.4,1.65,.2]);await HX.click('right',HX.at('mustang.seatL'))"); x.secs(1); x.ck('seated in the driver seat',"GBG.vr.app.move.seat?.id==='mustang'&&GBG.vr.app.move.seat.q==='L'"); x.ck('head sits at the measured eye point',"(()=>{const c=GBG.vr.app.mode.cars.mustang,e=HX.v(c.cfg.eye).applyMatrix4(c.root.matrixWorld);return e.distanceTo(GBG.vr.app.head.p)<.01})()"); x.J("await new Promise(r=>setTimeout(r,1000))"); x.secs(3); x.ck('door shut and hood shut behind you',"GBG.mus.car.doorsShut()&&!GBG.mus.explorer.hood.wanted")
x.J("__dev.quaternion.set(0,0,0,1);HX.look(HX.at('mustang:start').add(HX.v(.2,.25,-.15)))"); shot('seat')
print(x.J("const X=GBG.vr.app;return [X.draws,X.tris]"))
x.J("HX.tip('right',HX.at('mustang:start').add(HX.v(-.05,.02,0)),HX.v(1,-.3,0));__tick(13.89,8)"); x.J("HX.tip('right',HX.at('mustang:start'),HX.v(1,-.3,0));__tick(13.89,10)"); x.ck('fingertip finds the start button',"GBG.vr.app.I.H.right.hover?.cid==='start'"); x.J("HX.trig('right',1);__tick(13.89,4);HX.trig('right',0);__tick(13.89,4)"); x.secs(7); x.ck('engine starts from the button',"GBG.ign.E.mustang.fired"); x.ck('card for the button is open',"HX.panel('card').shown")
x.J("HX.stick('right',0,-1)"); x.secs(1.2); x.ck('stick revs from the seat',"GBG.ign.E.mustang.rpm>1500"); x.J("HX.stick('right',0,0)"); x.secs(.4); shot('running')
# menu + step out
x.J("HX.btn('left','x-button',1);__tick(13.89,3);HX.btn('left','x-button',0);__tick(13.89,3)"); x.ck('X button opens the menu',"HX.panel('menu').shown"); shot('menu'); x.J("const P=HX.panel('menu');HX.look(HX.v(0,0,0).setFromMatrixPosition(P.node.matrixWorld));__tick(13.89,2)"); shot('menu2'); x.J("await HX.press('menu','Step out')"); x.secs(1.2); x.ck('stepped out onto the floor',"!GBG.vr.app.move.seat&&Math.abs(GBG.vr.app.rig.position.y)<1e-6")
x.ck('engine still runs outside',"GBG.ign.E.mustang.fired")
x.J("HX.look([-3.0,.5,2.35],[-4.4,1.6,3.6])"); x.secs(4); shot('puffs'); x.ck('winter exhaust is drawn',"GBG.vr.app.world.children.some(o=>o.geometry?.isInstancedBufferGeometry&&o.geometry.instanceCount>4)")
# trunk, pull a handle by hand, teleport, turning
x.J("GBG.vr.app.mode.actions.pick('mustang');GBG.vr.app.mode.actions.engine()"); x.secs(1.5); x.ck('menu stops the engine',"!GBG.ign.E.mustang.alive")
x.J("GBG.vr.app.move.stand(-3.6,-2.35);__dev.quaternion.set(0,0,0,1);HX.look([-1.9,.9,-2.35]);await HX.click('right',HX.at('brz.trunk').add(HX.v(-.12,-.13,.3)))"); x.secs(1.6); x.ck('BRZ trunk opens',"GBG.brz.car.S.trunk"); shot('trunk'); x.J("HX.panel('card').shown&&GBG.vr.app.mode.actions.shutCard();await HX.click('right',HX.at('brz.trunk').add(HX.v(-.12,-.13,.3)))"); x.secs(1.4); x.ck('and closes',"!GBG.brz.car.S.trunk")
x.J("GBG.vr.app.move.stand(-.2,-3.9);HX.look(HX.at('brz.handleL'));const p=HX.at('brz.handleL');HX.tip('right',p,HX.v(0,0,1));__tick(13.89,8);HX.grip('right',1);__tick(13.89,3);for(let i=1;i<=14;i++){HX.tip('right',p.clone().add(HX.v(-.01*i,0,-.035*i)),HX.v(0,0,1));__tick(13.89,3)}"); x.ck('handle pulled by hand swings the door',"GBG.brz.car.D.L.ang>.25"); x.J("HX.grip('right',0);__tick(13.89,3)"); x.secs(1.5); x.ck('door carries on open after letting go',"GBG.brz.car.doorOpen('L')>.95"); shot('pull')
x.J("GBG.vr.app.move.stand(5.35,0);__dev.quaternion.set(0,0,0,1);HX.put('right',HX.v(5.1,1.2,-.2),HX.v(-1,-.15,.1));__tick(13.89,2);window.P0=GBG.vr.app.head.p.clone();window.L0=GBG.vr.app.head.lp.x;HX.stick('right',0,-1);__tick(13.89,8)"); shot('arc'); x.J("HX.stick('right',0,0)"); x.secs(.6); x.ck('teleport moves the floor, not the head tracking',"GBG.vr.app.head.p.distanceTo(P0)>1&&Math.abs(GBG.vr.app.head.lp.x-L0)<.001&&Math.abs(GBG.vr.app.rig.position.y)<1e-6")
x.J("window.Y0=GBG.vr.app.rig.rotation.y;window.P1=GBG.vr.app.head.p.clone();HX.stick('right',1,0);__tick(13.89,20);HX.stick('right',0,0);__tick(13.89,4)"); x.ck('snap turn is one 30 degree step about the head',"Math.abs(Math.abs(GBG.vr.app.rig.rotation.y-Y0)-Math.PI/6)<1e-3&&GBG.vr.app.head.p.distanceTo(P1)<1e-3")
x.J("GBG.vr.app.act('menu');GBG.vr.app.act('page','settings');__tick(13.89,3)"); shot('settings'); x.J("await HX.press('menu','Smooth');await HX.press('menu','Glide')"); x.ck('settings are kept',"JSON.parse(localStorage.getItem('gb-xr')).turn==='smooth'&&JSON.parse(localStorage.getItem('gb-xr')).move==='glide'"); x.J("GBG.vr.app.act('menuOff');window.P2=GBG.vr.app.head.p.clone();HX.stick('left',0,-1);__tick(13.89,40);HX.stick('left',0,0);__tick(13.89,3)"); x.ck('gliding moves smoothly',"(()=>{const d=GBG.vr.app.head.p.distanceTo(P2);return d>.5&&d<1.4})()"); x.J("GBG.vr.app.set.turn='snap';GBG.vr.app.set.move='teleport';GBG.vr.app.save()")
# grab a panel and move it
x.J("GBG.vr.app.act('menu');__tick(13.89,3);const P=HX.panel('menu');window.Q0=P.node.position.clone();const g=HX.v([0,-P.height/2-.022,0]).applyMatrix4(P.node.matrixWorld);await HX.aim('right',g);__tick(13.89,4);HX.trig('right',1);__tick(13.89,3);const f=GBG.vr.app.I.H.right.ray.o.clone();await HX.aim('right',g.clone().add(HX.v(0,.35,.2)),f);__tick(13.89,4);HX.trig('right',0);__tick(13.89,3)"); x.ck('panels can be grabbed and moved',"HX.panel('menu').node.position.distanceTo(Q0)>.2"); x.J("GBG.vr.app.act('menuOff')")
# other sessions states
x.J("GBG.vr.app.act('diag');__tick(13.89,3)"); shot('diag'); print(x.J("return GBG.vr.app.diag.facts()"))
x.ck('no errors were logged',"GBG.vr.app.log.length===0"); x.J("window.K=GBG.vr.app;K.act('exit');await new Promise(r=>setTimeout(r,400));window.__hold=false;await new Promise(r=>setTimeout(r,2500))")
x.ck('leaving puts the page back',"!GBG.renderer.xr.isPresenting&&!GBG.takeover&&!GBG.vr.app&&GBG.CARS.mustang.scale.z===1&&GBG.CARS.mustang.position.z===0&&!GBG.CARS.brz.visible&&GBG.refl.visible")
x.pg.screenshot(path='s_after.jpg',type='jpeg',quality=88)
print(x.J("return K.log")); x.done()
