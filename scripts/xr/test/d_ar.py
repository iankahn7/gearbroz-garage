from xrig import *
def begin(car='mustang',yaw=.55,px=.35,pz=-3.05,w=900,h=900,q='&stereo2=0',live=True):
    x=VR(w,h,q=q); x.enter('ar',pos=(0,1.65,0)); x.J("window.A=GBG.vr.app.mode"); x.J("await HX.press('ar','My car is parked and off')"); x.secs(.2); x.J(f"await HX.press('ar','{'My Mustang GT' if car=='mustang' else 'Andre’s BRZ'}')"); x.until("A.replica&&A.stage==='rough'",sec=60)
    x.J("window.__carSrc=(()=>{const L=[],r=GBG.CARS."+car+";const B=new GBG.THREE.Matrix4();r.updateWorldMatrix(true,true);B.copy(r.matrixWorld).invert();const sc=(id=>id==='mustang'?[[1,1,.9265],-.0175]:[[1,1,.9807],0])('"+car+"'),C=new GBG.THREE.Matrix4().compose(new GBG.THREE.Vector3(0,sc[1],0),new GBG.THREE.Quaternion(),new GBG.THREE.Vector3(...sc[0]));r.traverse(o=>{if(o.isMesh&&o.userData.xr&&o.userData.set==='shut'){o.__m=new GBG.THREE.Matrix4().multiplyMatrices(B,o.matrixWorld).premultiply(C);L.push(o)}});return L})()"); x.pg.evaluate(open('/home/claude/xr/real.js').read()); x.J(f"REAL.make('{car}',{yaw},{px},{pz},0,.004)")
    if live:
        x.J("A.T.pose.copy(REAL.m);A.T.set('"+car+"',REAL.m.clone(),{word:'Test',rms:.006,sd:.02});A.go('confirm');__tick(13.89,3);HX.look([.35,.7,-3]);__tick(13.89,60)"); x.J("await HX.press('ar','Yes, it matches')"); x.until("A.bench&&A.stage==='live'",sec=60)
    return x
