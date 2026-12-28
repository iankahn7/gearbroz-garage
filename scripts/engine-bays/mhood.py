"""which triangles of the Mustang's paint mesh are the hood"""
from mdat import *
import json
from matplotlib.path import Path
L=np.load('mus_raw.npy'); R=L[~np.isnan(L).any(1)]            # half shut line, z>=0, front centre -> rear corner
pl=np.concatenate([R[:,[0,2]],[(.600,.786),(.600,0)]]); POLY=np.concatenate([pl,(pl*[1,-1])[::-1][1:]])
P=T('rUMPF.004_CarPaint2_0'); c=P.mean(1); fn=np.cross(P[:,1]-P[:,0],P[:,2]-P[:,0]); ar=np.linalg.norm(fn,axis=1); fn/=ar[:,None]+1e-15
SN=D['rUMPF.004_CarPaint2_0']['N'].mean(1); fn=np.where(((fn*SN).sum(1)<0)[:,None],-fn,fn)   # outward normals
from scipy.spatial import cKDTree
def edge_d(p):  # signed distance to the outline, + inside
    path=Path(POLY); q=np.repeat(POLY[:-1],1,0); a=POLY; b=np.roll(POLY,-1,0); d=np.full(len(p),9.); nn=np.zeros((len(p),2))
    for s,e in zip(a,b):
        t=np.clip(((p-s)@(e-s))/((e-s)@(e-s)+1e-12),0,1); w=p-(s+(e-s)*t[:,None]); r=np.linalg.norm(w,axis=1); k=r<d; d[k]=r[k]
    return np.where(path.contains_points(p),d,-d)
reg=(c[:,0]>.55)&(c[:,1]>.70)&(c[:,0]<2.30); idx=np.where(reg)[0]; pc=c[idx][:,[0,2]]; sd=edge_d(pc)
# top skin height
up=fn[idx][:,1]>.35; kd=cKDTree(pc[up]); top=np.array([c[idx][up][j,1].max() for j in kd.query(pc,k=3)[1]])
def outward(p): # direction pointing out of the outline
    e=1e-3; gx=(edge_d(p+[e,0])-edge_d(p-[e,0])); gz=(edge_d(p+[0,e])-edge_d(p-[0,e])); g=-np.stack([gx,gz],1); return g/(np.linalg.norm(g,axis=1)[:,None]+1e-12)
ow=outward(pc); dot=(fn[idx][:,[0,2]]*ow).sum(1); y=c[idx][:,1]; rear=(pc[:,0]<.86)&(np.abs(pc[:,1])<.775)
hood=np.zeros(len(P),bool)
near=np.abs(sd)<.012
sel=(sd>.0)&(y>top-.017)&~near                    # clear of the slit
sel|=near&(((fn[idx][:,1]>.45)&(sd>0))|((fn[idx][:,1]<=.45)&(dot>.2)&(y>top-.030)))
sel|=rear&(y>.95)&(pc[:,0]>.62)
hood[idx]=sel
# tidy: neighbouring triangles across nearly flat edges belong together
key=np.round(P*2e4).astype(np.int64).reshape(-1,3); _,vid=np.unique(key,axis=0,return_inverse=True); vid=vid.reshape(-1,3)
from collections import defaultdict
E=defaultdict(list)
for t in idx:
    a,b,d_=vid[t]
    for u,v in((a,b),(b,d_),(d_,a)):
        if u!=v: E[(min(u,v),max(u,v))].append(t)
for it in range(12):
    vote=defaultdict(float); ch=0
    for (u,v),ts in E.items():
        if len(ts)<2: continue
        for i in ts:
            for j in ts:
                if i<j:
                    k=abs(fn[i]@fn[j])
                    if ar[i]<1e-9 or ar[j]<1e-9 or k>.90:
                        w=np.linalg.norm(P[i][0]-P[i][1])*0+min(1.,max(ar[i],ar[j])*1e4+.1)
                        vote[i]+=w*(1 if hood[j] else -1); vote[j]+=w*(1 if hood[i] else -1)
    for t,w in vote.items():
        if abs(w)<1e-9: continue
        n=w>0
        if n!=hood[t] and abs(w)>(.3 if hood[t] else .05): 
            # never let the vote cross the shut line in open skin
            if n and edge_d(c[t][None,[0,2]])[0]<-.004: continue
            hood[t]=n; ch+=1
    if not ch: break
# stragglers: islands of either label with hardly any area
def islands(mask):
    par={t:t for t in idx if mask[t]}
    def f(x):
        while par[x]!=x: par[x]=par[par[x]]; x=par[x]
        return x
    for ts in E.values():
        q=[t for t in ts if t in par]
        for a in q[1:]: par[f(a)]=f(q[0])
    g=defaultdict(list)
    for t in par: g[f(t)].append(t)
    return sorted(g.values(),key=len)
for g_ in islands(hood)[:-1]:
    if ar[g_].sum()/2<.01: hood[g_]=False
b=~hood
for g_ in islands(b)[:-1]:
    if edge_d(c[g_][:,[0,2]]).min()>.0 and (c[g_][:,1]>.74).all() and ar[g_].sum()/2<.05: hood[g_]=True
sdv=edge_d(P[idx].reshape(-1,3)[:,[0,2]]).reshape(-1,3); out_=(sdv.min(1)<-.0070)|(edge_d(pc)<-.0022); hood[idx[out_&(np.abs(c[idx][:,2])>.70)]]=False   # beyond the shut line it is fender
for g_ in islands(hood)[:-1]: hood[g_]=False
print('iters',it,'hood islands',[len(q) for q in islands(hood)[-4:]])
if __name__=='__main__':
    print('hood tris',hood.sum(), P[hood].reshape(-1,3).min(0).round(4),P[hood].reshape(-1,3).max(0).round(4))
    np.save('mhood_mask.npy',hood); np.savez('mhood.npz',T=P[hood],N=D['rUMPF.004_CarPaint2_0']['N'][hood])
    import sys; sys.path.insert(0,'/home/claude/mus'); import rast,cv2
    O=[P[~hood]]; Cc=[np.tile((.05,.25,.75),((~hood).sum(),1))]
    for k in D:
        if k=='rUMPF.004_CarPaint2_0': continue
        t=T(k); O.append(t); Cc.append(np.tile((.35,.35,.35) if 'Cube.002' not in k and 'Plane.014' not in k else (.8,.2,.1),(len(t),1)))
    TT=np.concatenate(O); CC=np.concatenate(Cc); rast.tint(0) if hasattr(rast,'tint') else 0
    ims=[rast.render(TT,CC,e,t,f,900,620)[0] for e,t,f in(((3.6,2.2,-1.2),(1.5,.75,0),34),((1.0,1.6,.2),(.68,.97,.82),22),((2.6,1.15,.9),(2.1,.75,.6),18))]
    H=P[hood]; ims+= [rast.render(H,np.tile((.05,.25,.75),(len(H),1)),e,t,f,900,620)[0] for e,t,f in(((3.6,2.2,-1.2),(1.5,.85,0),34),((2.9,.2,.9),(1.7,.85,.2),34),((1.0,1.6,.2),(.68,.97,.82),22))]
    rast.grid(ims,3,'t/mh.jpg')
