import pickle,numpy as np
from collections import Counter,defaultdict
D=pickle.load(open('car.pkl','rb'))
def loop(d,ix):
    e=Counter();pos={};g=d['g'][ix];T=d['T'][ix]
    for tr,t in zip(g,T):
        for k in range(3): pos[tr[k]]=t[k]
        for a,b in((0,1),(1,2),(2,0)): e[tuple(sorted((tr[a],tr[b])))]+=1
    nb=defaultdict(list)
    for(u,v),c in e.items():
        if c==1: nb[u].append(v);nb[v].append(u)
    out=[];seen=set()
    for s in nb:
        if s in seen: continue
        L=[s];seen.add(s);c=s
        while 1:
            n=[w for w in nb[c] if w not in seen]
            if not n: break
            c=n[0];seen.add(c);L.append(c)
        out.append(np.array([pos[i] for i in L]))
    return out
d=D['rUMPF.001_WindowGlass_0']
for k,n in((5,'ws'),(4,'side'),(2,'qtr'),(0,'rear')):
    for L in loop(d,d['lab']==k):
        if n in('ws','rear'): L=L[L[:,2]>-.01]
        print(n,len(L)); print(L.round(3).tolist()[::max(1,len(L)//26)])
d=D['rUMPF.009_Plastik_0']; ix=d['lab']==3; T=d['T'][ix]; c=T.mean(1)
b=c[(c[:,1]<1.05)]; o=np.argsort(b[:,0]); print('trim low', [(round(float(q[0]),2),round(float(q[1]),4)) for q in b[o][::9]])
