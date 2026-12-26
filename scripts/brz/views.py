# picks a close-up viewpoint for every cabin control by measuring how much of it can really be seen, then stores it in cabin.json
import json,sys; from q import ask
JS=r"""
(()=>{const G=GBG,T=G.THREE,X=G.brz.explorer,car=G.brz.car,P=X.picker; const V=(...a)=>new T.Vector3(...a), out={}, ids=%s; const cam=new T.PerspectiveCamera(38,1.5,.02,20), E=V(-.30,1.068,-.366); const old=X.mode;
for(const id of ids){ const f=X.frame_(id); if(!f){out[id]=null;continue;} X.sync(); const c=V().setFromMatrixPosition(f.m), Q=new T.Matrix4().extractRotation(f.m), N=V(0,0,1).applyMatrix4(Q), Xa=V(1,0,0).applyMatrix4(Q), Ya=V(0,1,0).applyMatrix4(Q); let back=id==='roof.vanityL'||id==='roof.vanityR'; c.addScaledVector(N,f.d*.4); const s=Math.max(f.w,f.h*1.5); let best=null;
 for(const dist of [clampf(s*3.6,.19,.60),clampf(s*2.8,.15,.48),clampf(s*5,.26,.72)]) for(const te of [.25,.5,.75,1]) for(const sx of [0,-.35,.35]) for(const sy of [0,.35,-.25]){ const e=E.clone().sub(c).normalize(); const d=N.clone().lerp(e,te).addScaledVector(Xa,sx).addScaledVector(Ya,sy).normalize(); const p=c.clone().addScaledVector(d,dist); const low=/slide|pedal/.test(id); if(p.x<-1.02||p.x>(low?.56:.40)||p.y<(low?.30:.40)||p.y>1.165||Math.abs(p.z)>.655) continue; if(p.y>1.10&&p.x>.12) continue;
  cam.fov=36; cam.position.copy(p); cam.up.set(0,1,0); cam.lookAt(c); cam.updateMatrixWorld(); cam.updateProjectionMatrix(); const h=P.census(cam,72,48,{mode:'seat'}).hits[id]; if(!h) continue; const facing=Math.max(.05,d.dot(N)), vis=h.px; const sz=Math.max(h.x1-h.x0,(h.y1-h.y0)*1.5)/72; const exp=(f.w*f.h*(f.disc?.785:1)*facing)/(dist*dist*Math.pow(2*Math.tan(18*Math.PI/180),2)*1.5)*72*48; const frac=Math.min(1,vis/Math.max(1,exp)); const cx=Math.abs(h.x/72-.5)+Math.abs(h.y/48-.5); const score=frac*2+facing*.7-Math.abs(sz-.24)*1.2-cx*.6+e.dot(d)*.45-(sx||sy?.05:0); if(!best||score>best.score) best={score,frac,facing,sz,p:p.toArray(),c:c.toArray()}; }
 out[id]=best&&{v:[...best.p.map(v=>+v.toFixed(3)),...best.c.map(v=>+v.toFixed(3)),36],frac:+best.frac.toFixed(2),sz:+best.sz.toFixed(2),facing:+best.facing.toFixed(2)}; }
 return out; function clampf(v,a,b){return Math.min(b,Math.max(a,v))} })()
"""
C=json.load(open('/home/claude/brz/cabin.json')); ask(dict(js='GBG.brz.car.settle();1')); ids=[c['id'] for c in C['controls']]+['rear.L','rear.R']
hid=[i for i in ids if i.split('.')[0]=='console' and i.split('.')[1] in('cup1','cup2','aux','usb1','usb2')]; gl=['glovebox.outlet','glovebox.tpms']; van=['roof.vanityL','roof.vanityR']
norm=[i for i in ids if i not in hid+gl+van]; res={}
def st(js,n=40): r=ask(dict(ev=[['js',js],['step',50,n]]),600); assert 'error' not in r,r
def go(L):
    for k in range(0,len(L),12):
        r=ask(dict(js=JS%json.dumps(L[k:k+12])),900); assert 'error' not in r,r; res.update(r['r'])
st("GBG.brz.explorer.closeCard();1",2); go(norm)
st("GBG.brz.car.do('openFor',['lid','L']);1"); go(hid); st("GBG.brz.car.do('lid','L');GBG.brz.car.do('lid','R');GBG.brz.car.do('openFor',['glove']);1"); go(gl); st("GBG.brz.car.do('glove');GBG.brz.car.do('vanity','L');GBG.brz.car.do('vanity','R');1"); go(van); st("GBG.brz.car.do('visor','L');GBG.brz.car.do('visor','R');1")
bad=[(i,r and (r['frac'],r['facing'],r['sz'])) for i,r in res.items() if not r or r['frac']<.6]; print(len(res),'views; weak:',bad)
res['bsd.L']=dict(v=[-.30,1.068,-.366,.215,.955,-.885,15]); res['bsd.R']=dict(v=[-.30,1.068,.10,.215,.955,.885,15])
OVERRIDE={'seatL.height': [0.06, 0.6, -0.645, -0.03, 0.33, -0.628, 42], 'seatL.slide': [0.28, 0.44, -0.5, 0.162, 0.277, -0.366, 42], 'seatR.slide': [0.28, 0.44, 0.5, 0.162, 0.277, 0.366, 42]}   # tight spots between seat, door and floor, chosen by hand
res.update({k:dict(v=x) for k,x in OVERRIDE.items()})
json.dump({i:r['v'] for i,r in res.items() if r},open('/home/claude/brz/views.json','w'))
