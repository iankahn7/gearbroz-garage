# picks a close-up viewpoint for every cabin control by measuring how much of it can really be seen, then stores it in cabin.json
import json,sys; from q import ask
JS=r"""
(()=>{const G=GBG,T=G.THREE,X=G.mus.explorer,car=G.mus.car,P=X.picker; const V=(...a)=>new T.Vector3(...a), out={}, ids=%s; const cam=new T.PerspectiveCamera(38,1.5,.02,20), E=V(-.265,1.14,-.385); const old=X.mode;
for(const id of ids){ const f=X.frame_(id); if(!f){out[id]=null;continue;} X.sync(); const c=V().setFromMatrixPosition(f.m), Q=new T.Matrix4().extractRotation(f.m), N=V(0,0,1).applyMatrix4(Q), Xa=V(1,0,0).applyMatrix4(Q), Ya=V(0,1,0).applyMatrix4(Q); let back=id==='roof.vanityL'||id==='roof.vanityR'; c.addScaledVector(N,f.d*.4); const s=Math.max(f.w,f.h*1.5); let best=null;
 for(const dist of [clampf(s*3.6,.19,.60),clampf(s*2.8,.15,.48),clampf(s*5,.26,.72)]) for(const te of [.25,.5,.75,1]) for(const sx of [0,-.35,.35]) for(const sy of [0,.35,-.25]){ const e=E.clone().sub(c).normalize(); const d=N.clone().lerp(e,te).addScaledVector(Xa,sx).addScaledVector(Ya,sy).normalize(); const p=c.clone().addScaledVector(d,dist); const low=/slide|pedal/.test(id); if(p.x<-1.02||p.x>(low?.56:.40)||p.y<(low?.30:.40)||p.y>1.21||Math.abs(p.z)>.655) continue; if(p.y>1.13&&p.x>.10) continue;
  cam.fov=36; cam.position.copy(p); cam.up.set(0,1,0); cam.lookAt(c); cam.updateMatrixWorld(); cam.updateProjectionMatrix(); const h=P.census(cam,72,48,{mode:'seat'}).hits[id]; if(!h) continue; const facing=Math.max(.05,d.dot(N)), vis=h.px; const sz=Math.max(h.x1-h.x0,(h.y1-h.y0)*1.5)/72; const exp=(f.w*f.h*(f.disc?.785:1)*facing)/(dist*dist*Math.pow(2*Math.tan(18*Math.PI/180),2)*1.5)*72*48; const frac=Math.min(1,vis/Math.max(1,exp)); const cx=Math.abs(h.x/72-.5)+Math.abs(h.y/48-.5); const score=frac*2+facing*.7-Math.abs(sz-.24)*1.2-cx*.6+e.dot(d)*.45-(sx||sy?.05:0); if(!best||score>best.score) best={score,frac,facing,sz,p:p.toArray(),c:c.toArray()}; }
 out[id]=best&&{v:[...best.p.map(v=>+v.toFixed(3)),...best.c.map(v=>+v.toFixed(3)),36],frac:+best.frac.toFixed(2),sz:+best.sz.toFixed(2),facing:+best.facing.toFixed(2)}; }
 return out; function clampf(v,a,b){return Math.min(b,Math.max(a,v))} })()
"""
C=json.load(open('/home/claude/mus/cabin.json')); ask(dict(js='GBG.mus.car.settle();1')); ids=[c['id'] for c in C['controls']]+['rear.L','rear.R']
hid=['bin.usb','bin.outlet']; gl=[]; van=['roof.vanityL','roof.vanityR']
norm=[i for i in ids if i not in hid+gl+van]; res={}
def st(js,n=40): r=ask(dict(ev=[['js',js],['step',50,n]]),600); assert 'error' not in r,r
def go(L):
    for k in range(0,len(L),12):
        r=ask(dict(js=JS%json.dumps(L[k:k+12])),900); assert 'error' not in r,r; res.update(r['r'])
st("GBG.mus.explorer.closeCard();1",2); go(norm)
st("GBG.mus.car.do('openFor',['armrest']);1"); go(hid); st("GBG.mus.car.do('armrest');GBG.mus.car.do('vanity','L');GBG.mus.car.do('vanity','R');1"); go(van); st("GBG.mus.car.do('visor','L');GBG.mus.car.do('visor','R');1")
bad=[(i,r and (r['frac'],r['facing'],r['sz'])) for i,r in res.items() if not r or r['frac']<.6]; print(len(res),'views; weak:',bad)
OVERRIDE={'wiper.arm':[.289,1.085,.065,.402,.872,-.255,18],'wiper.ring':[.291,.95,-.09,.398,.874,-.234,34],'dash.sensor':[-.016,1.175,.27,.70,.973,.10,13],'console.usb':[.15,.90,-.12,.355,.588,-.057,20],'console.outlet':[.15,.90,.12,.351,.588,.057,20],'doorL.sill':[.05,1.0,-.86,-.02,.297,-.812,44],'doorR.sill':[.05,1.0,.86,-.02,.297,.812,44]}
for q,z in(('L',-1),('R',1)): OVERRIDE.update({f'seat{q}.slide':[.16,.52,z*1.12,.142,.355,z*.66,30],f'seat{q}.recline':[-.06,.58,z*1.16,-.09,.402,z*.66,34]})
for q,z in(('L',-1),('R',1)): OVERRIDE.update({'roof.visor'+q:[-.27,1.10,z*.16,-.05,1.31,z*.33,58],'roof.vanity'+q:[-.245,1.13,z*.34,.03,1.24,z*.32,50],'roof.map'+q:[-.36,1.12,z*.05,-.047,1.331,z*.04,24]})
OVERRIDE['roof.glasses']=[-.42,1.12,0,-.111,1.337,0,30]
OVERRIDE['climate.ac']=[0.298, 0.757, 0.052, 0.388, 0.655, 0.028, 34]
OVERRIDE['climate.auto']=[0.293, 0.748, 0.052, 0.382, 0.643, 0.028, 34]
OVERRIDE['seatL.lumbar']=[.10,.50,-1.02,.08,.348,-.66,24]
OVERRIDE['paddle.minus']=[.294,.984,-.479,.39,.892,-.507,34]; OVERRIDE['paddle.plus']=[.286,.982,-.234,.39,.892,-.262,34]
res.update({k:dict(v=x) for k,x in OVERRIDE.items()})
json.dump({i:r['v'] for i,r in res.items() if r},open('/home/claude/mus/views.json','w'))
