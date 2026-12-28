"""does anything touch while the hood moves? python3 clear.py m|b"""
import sys,numpy as np; c=sys.argv[1]
from bay import *; from rays import Rays; import view
if c=='m': import mhoodin as H
else: import bhoodin as H
z=np.load(f'out/{c}-bake.npz',allow_pickle=True); T=z['T']; F=z['F']; nd=z['nd']; names=['bay','hood','rod']; bT,_,_=view.body(c)
if c=='m':  # the visible car keeps its placeholder firewall hidden while the bay is shown
    pass
stat=np.concatenate([T[F[nd[F[:,0]]==0]],bT]); R=Rays(stat); hv=np.unique(np.round(np.concatenate([T[nd==1],H.HOOD.reshape(-1,3)]),4),axis=0)
def rotp(p,a): return H.rot(p,a)
print('static tris',len(stat),'hood points',len(hv)); worst=[]
for a in list(np.arange(0,6,.5))+list(np.arange(6,H.OPEN+2.6,2.)):
    p=rotp(hv,a); y=R.down(p[:,[0,2]]); d=p[:,1]-y; bad=(d<-.0015)&(d>-.25); w=np.where(bad)[0]
    # ignore the hinge arm at its own knuckle
    w=w[np.hypot(p[w,0]-H.HINGE[0],p[w,1]-H.HINGE[1])>.045]
    if len(w): i=w[np.argmin(d[w])]; worst.append((round(float(a),1),len(w),round(float(d[i])*1000,1),hv[i].round(3).tolist()))
import collections
if len(sys.argv)>2:
    p=H.rot(hv,float(sys.argv[2])); d=p[:,1]-R.down(p[:,[0,2]]); b=(d<-.0015)&(d>-.25)&(np.hypot(p[:,0]-H.HINGE[0],p[:,1]-H.HINGE[1])>.045); cc=collections.Counter(map(tuple,np.round(hv[b]*[12,0,12]).astype(int)[:,[0,2]])); print([((k[0]/12).__round__(2),(k[1]/12).__round__(2),n,round(float(d[b][(np.round(hv[b]*[12,0,12]).astype(int)[:,[0,2]]==k).all(1)].min())*1000,1)) for k,n in cc.most_common(14)])
print('touching:',len(worst)); [print('  ',q) for q in worst[:16]]
# prop rod: tip path against the hood held slightly high, then seated
L,q=H.rod_len(); up=H.rod_pose(); st=nrm(H.STOW); w=np.arccos(st@up); over=2.1 if c=='m' else 2.3; bow=np.array([.42 if c=='m' else .40,0,0]); inner=Rays(np.concatenate([H.rot(T[F[nd[F[:,0]]==1]],H.OPEN+over)])); mn=[]
for k in np.linspace(0,1,41):
    d=(st*np.sin((1-k)*w)+up*np.sin(k*w))/np.sin(w)+bow*np.sin(np.pi*k); d/=np.linalg.norm(d); o=H.ROD0+d*.02; r=inner.hit(o[None],d[None],True); t=r['tfar'][0] if r['geomID'][0]>=0 else 9; mn.append((round(float(k),2),round(float(t+.02-L)*1000,1)))
print('rod tip to hood, mm (positive = clear):',min(m[1] for m in mn),mn[::5]); 
sr=Rays(stat); hit=[]
for k in np.linspace(0,1,41):
    d=(st*np.sin((1-k)*w)+up*np.sin(k*w))/np.sin(w)+bow*np.sin(np.pi*k); d/=np.linalg.norm(d); r=sr.hit((H.ROD0+d*.05)[None],d[None],True)
    if r['geomID'][0]>=0 and r['tfar'][0]<L-.08: hit.append((round(float(k),2),round(float(r['tfar'][0]),3)))
print('rod crosses the bay at',hit[:8])
