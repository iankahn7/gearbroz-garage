# temporary needle bench: renders a head-on view of each dial, measures the lit needle's angle, compares it with the printed scale
from q import ask; import numpy as np,cv2,json,math
m=json.load(open('cabin.json')); cal=m['cal']; N=m['needles']; os_=[]
def cam(k,d=.30): p=np.array(N[k]['pivot']); a=np.array(N[k]['axis']); return list(p+a*d),list(p)
T=[('needle_tach','tach','rpm',[0,2000,4000,6000,8000],250),('needle_speed','speed','mph',[0,40,80,120,160],5),('needle_coolant','coolant','coolant',[0.0001,.5,1],.25),('needle_fuel','fuel','fuel',[0.0001,.5,1],.25)]
hide="(()=>{const c=GBG.CARS.mustang;c.traverse(o=>{if(o.isMesh)o.__v=o.visible;});c.traverse(o=>{if(o.isMesh&&(!o.userData.cabin||!(/^needle/.test(o.parent.name)||o.material.name==='cabin_dial'))) o.visible=false});GBG.cabin.set(%s)})()"
show="(()=>{GBG.CARS.mustang.traverse(o=>{if(o.isMesh&&'__v' in o)o.visible=o.__v});GBG.cabin.set({power:false,rpm:0,mph:0,coolant:0,fuel:0})})()"
S=[];meta=[]
for nd,d,key,vals,minor in T:
    p,t=cam(nd)
    for v in vals: o=f'bench/{d}_{v}.png'; S.append(dict(p=p,t=t,fov=22,near=.01,o=o,pre=hide%json.dumps({'power':True,key:v}),post=show)); meta.append((nd,d,v,minor,o))
import os; os.makedirs('bench',exist_ok=True); ask(dict(shots=S,js="1"),1200)
for nd,d,v,minor,o in meta:
    im=cv2.imread(o).astype(int); H,W=im.shape[:2]; b,g,r=im[...,0],im[...,1],im[...,2]; M=(r>120)&(r-b>70)&(r-g>30); y,x=np.nonzero(M); x=x-W/2+.5; y=H/2-.5-y; keep=np.hypot(x,y)<H*.49
    if d in('tach','speed'): keep&=np.hypot(x,y)>H*.10
    x,y=x[keep],y[keep]
    # camera up is world up: rotate into the dial frame
    c=cal[d]; want=c['a0']+(c['a1']-c['a0'])*(v-c['v0'])/(c['v1']-c['v0']); 
    # drop the other (small) needle: keep points within 25 deg of expectation
    a=np.degrees(np.arctan2(x,y)); dd=(a-want+180)%360-180; k=abs(dd)<25; got=want+np.average(dd[k],weights=np.hypot(x,y)[k]) if k.sum()>20 else float('nan'); half=abs((c['a1']-c['a0'])*minor/(c['v1']-c['v0']))/2
    print(f'{d:8}{v:>8} printed {want:8.2f}  needle {got:8.2f}  err {got-want:+.2f} deg  half-minor {half:.2f}  {"PASS" if abs(got-want)<=half else "FAIL"}')
