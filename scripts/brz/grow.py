import numpy as np
from collections import defaultdict,deque
Z=np.load('src.npz',allow_pickle=True); P,f,mi,g,names=Z['P'],Z['f'],Z['mi'],Z['g'],[str(x) for x in Z['names']]; lab=np.load('lab.npy'); T=P[f]; SN=np.load('srcn.npy')
FN=np.cross(T[:,1]-T[:,0],T[:,2]-T[:,0]); FA=np.linalg.norm(FN,axis=1); FN/=FA[:,None]+1e-15; FC=T.mean(1)
def adj(ix):
    e=defaultdict(list)
    for t in ix:
        a,b,c=g[t]
        for u,v in((a,b),(b,c),(c,a)): e[(u,v) if u<v else (v,u)].append(t)
    A=defaultdict(list)
    for ts in e.values():
        for i in ts:
            for j in ts:
                if i!=j: A[i].append(j)
    return A
def grow(ix,seed,ang,A=None,ok=lambda t:True):
    """flood across edges flatter than ang; seed: point (nearest face)"""
    ix=np.asarray(ix); A=A or adj(ix); s=ix[np.argmin(((FC[ix]-np.array(seed))**2).sum(1))]; c=np.cos(np.radians(ang)); seen={s}; q=deque([s])
    while q:
        t=q.popleft()
        for u in A[t]:
            if u in seen or not ok(u): continue
            if abs(FN[t]@FN[u])>=c or FA[u]<1e-9: seen.add(u); q.append(u)
    return np.array(sorted(seen))
