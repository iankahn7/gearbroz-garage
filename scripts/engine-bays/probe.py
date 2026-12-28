"""what is at this pixel? python3 probe.py m|b "eye>target@fov" px,py [px,py…] (1280x720)"""
import sys,json,numpy as np; c=sys.argv[1]
from bay import *; from rays import Rays; import view
if c=='m': import mhoodin as H
else: import bhoodin as H
nn=list(PAL)+['paint','window','bottle','decal']
z=np.load(f'out/{c}-bake.npz',allow_pickle=True); T=z['T']; F=z['F']; nd=z['nd']; m=json.load(open(f'out/{c}-meta.json')); bT,_,_=view.body(c)
P=T.copy(); import os; AN=float(os.environ.get('AN',H.OPEN)); P[nd==1]=H.rot(T[nd==1],AN); k=nd[F[:,0]]!=2; S=np.concatenate([P[F[k]],bT,H.rot(H.HOOD.reshape(-1,3),AN).reshape(-1,3,3)]); fi=np.where(k)[0]; R=Rays(S)
e,t=sys.argv[2].split('>'); t,f=t.split('@'); e=np.array([float(v) for v in e.split(',')]); t=np.array([float(v) for v in t.split(',')]); d=nrm(t-e); r=nrm(np.cross(d,[0,1,0])); u=np.cross(r,d); h=np.tan(np.radians(float(f))/2)
for a in sys.argv[3:]:
    x,y=[float(v) for v in a.split(',')]; q=nrm(d+r*((x-640)/360*h)+u*((360-y)/360*h)); o=e.copy(); out=[]
    for i in range(7):
        g=R.hit(o[None],q[None],True)
        if g['geomID'][0]<0: break
        p=o+q*g['tfar'][0]; n=int(g['primID'][0]); out.append(f"{('skin' if n>=len(fi)+len(bT) else 'body #%d'%(n-len(fi))) if n>=len(fi) else ['bay','hood','rod'][nd[F[fi[n],0]]]+':'+nn[z['pal'][F[fi[n],0]]]+':'+m['parts'][z['pid'][F[fi[n],0]]]} {p.round(3).tolist()}"); o=p+q*1e-4
    print(a,'\n   '+'\n   '.join(out))
