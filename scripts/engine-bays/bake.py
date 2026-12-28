"""python3 bake.py m|b  -> out/<car>-bay-raw.glb : light solved per vertex with the hood open, then written with palette and component ids"""
import sys,time,json,struct,importlib,numpy as np
import bay; from bay import *; from rays import Rays
car=sys.argv[1]; NR=int(sys.argv[2]) if len(sys.argv)>2 else 160; t0=time.time()
if car=='m': import mbay as B, mhoodin as H
else: import bbay as B, bhoodin as H
B.build(); H.build(); import view; bT,bN,bC=view.body(car); HD=H.rot(H.HOOD,H.OPEN)
# ---- pose for the light: hood up, rod standing
def quat(a,b):
    a,b=nrm(a),nrm(b); v=np.cross(a,b); c=a@b; K=A([[0,-v[2],v[1]],[v[2],0,-v[0]],[-v[1],v[0],0]]); return np.eye(3)+K+K@K/(1+c)
a=rad(H.OPEN); RH=A([[cos(a),-sin(a),0],[sin(a),cos(a),0],[0,0,1]]); RR=quat(H.STOW,H.rod_pose()); PIV={k:A(v,dtype=float) if 0 else np.array(v,float) for k,v in H.NODES.items()}
def pose(T,N,node):
    T=T.copy(); N=N.copy()
    for k,R in(('hood',RH),('rod',RR)):
        m=node==k; T[m]=(T[m]-PIV[k])@R.T+PIV[k]; N[m]=N[m]@R.T
    return T,N
for o in OB:   # orientation is voted in the open pose
    k=o['node']
    if k!='bay': R=RH if k=='hood' else RR; o['T']=(o['T']-PIV[k])@R.T+PIV[k]; o['N']=o['N']@R.T
save=dict(HINT)
for k,v in list(HINT.items()):
    if any(o['name']==k and o['node']=='hood' for o in OB) and not isinstance(v,str): HINT[k]=tuple(RH@V(v))
orient(np.concatenate([bT,HD]),True)
for o in OB:
    k=o['node']
    if k!='bay': R=RH if k=='hood' else RR; o['T']=(o['T']-PIV[k])@R+PIV[k]; o['N']=o['N']@R
LR=json.load(open(f'out/{car}-labels.json'))
for o in OB:
    if 'key' in o: r=LR[o['key']]; o['UV']=o['UV']*[r[2]-r[0],r[3]-r[1]]+[r[0],r[1]]; o['UV']=np.stack([o['UV'][...,0],1-o['UV'][...,1]],-1)
G=gather(.030); n=len(G['T']); print('triangles after subdivision',n,round(time.time()-t0,1))
names=list(PAL)+list(SPECIAL); pal=np.array([names.index(m) for m in G['mat']]); pids=sorted(set(G['pid'])); pid=np.array([pids.index(p) for p in G['pid']]); nodes=['bay','hood','rod']; nd=np.array([nodes.index(k) for k in G['node']])
P=G['T'].reshape(-1,3); N=G['N'].reshape(-1,3); U=G['UV'].reshape(-1,2); key=np.concatenate([np.round(P*2e4),np.round(N*60),np.repeat(np.stack([pal,pid,nd],1),3,0),np.round(U*4096)*(np.repeat(np.isin(G['mat'],('decal',)),3)[:,None])],1).astype(np.int64)
_,first,inv=np.unique(key,axis=0,return_index=True,return_inverse=True); inv=inv.ravel(); VP=P[first]; VN=N[first]; VU=U[first]; Vpal=np.repeat(pal,3)[first]; Vpid=np.repeat(pid,3)[first]; Vnd=np.repeat(nd,3)[first]; F=inv.reshape(-1,3); nv=len(VP); print('vertices',nv)
# ---- light
Tp,Np=pose(VP,VN,np.array(nodes)[Vnd]); clear=np.isin(np.array(names)[Vpal],('window','ghost','decal')); solid=~np.isin(G['mat'],('window','decal','ghost')); FS=F[solid]; Tsc=np.concatenate([Tp[FS],bT,HD]); R=Rays(Tsc); ns=len(FS)
alb=np.zeros((len(names),3)); 
for i,m in enumerate(names): alb[i]=(PAL[m][:3] if m in PAL else B.PAINT if m=='paint' else (.5,.48,.40))
met=np.array([PAL[m][4] if m in PAL else 0 for m in names]); alb=np.minimum(alb*(1-.35*met[:,None]),.8)
fa=np.concatenate([alb[Vpal[FS[:,0]]],(np.clip(bC/.9,0,1)**(1/.62)),np.tile(B.PAINT,(len(HD),1))]); fn=np.cross(Tsc[:,1]-Tsc[:,0],Tsc[:,2]-Tsc[:,0]); fn/=np.linalg.norm(fn,axis=1)[:,None]+1e-18
def sky(p,d):
    """showroom ceiling: a soft field with the long light frame above the car, dark floor"""
    y=d[:,1]; b=np.where(y>0,.42+.30*y,.42*np.exp(y*7)*.75+.05); t=(5.4-p[:,1])/np.maximum(y,1e-4); hx=p[:,0]+d[:,0]*t; hz=p[:,2]+d[:,2]*t; k=(y>0)&(np.abs(hx)<6.6)&(np.abs(hz)<4.2); b=b+np.where(k,1.15,0); return b
g_=(1+5**.5)/2; i=np.arange(NR)+.5; ph=2*np.pi*i/g_; r=np.sqrt(i/NR); D0=np.stack([r*np.cos(ph),r*np.sin(ph),np.sqrt(1-r*r)],1); rng=np.random.default_rng(3)
nn=Np; s=np.where(nn[:,2:3]>=0,1.,-1.); aa=-1/(s+nn[:,2:3]); bb=nn[:,0:1]*nn[:,1:2]*aa; t1=np.concatenate([1+s*nn[:,0:1]**2*aa,s*bb,-s*nn[:,0:1]],1); t2=np.concatenate([bb,s+nn[:,1:2]**2*aa,-nn[:,1:2]],1); th=rng.random(nv)*2*np.pi; ct,st=np.cos(th)[:,None],np.sin(th)[:,None]; t1,t2=t1*ct+t2*st,t2*ct-t1*st
S0=np.zeros(nv); hits=np.full((NR,nv),-1,np.int32); back=np.zeros(nv); O=(Tp+Np*5e-4).astype(np.float32)
# directions with zero contribution are still traced for the bounce
for j,d in enumerate(D0):
    w=(t1*d[0]+t2*d[1]+Np*d[2]).astype(np.float32); q=R.hit(O,w,True); id_=q['geomID'] ; pr=q['primID']; m=id_>=0; hits[j,m]=pr[m]; S0[~m]+=sky(O[~m],w[~m]); bk=np.zeros(nv,bool); bk[m]=((fn[pr[m]]*w[m]).sum(1)>0)&(pr[m]<ns); back+=bk
S0/=NR; ref=sky(np.tile((1.5,.9,0.),(4000,1)),np.stack([(lambda a_,r_:r_*np.cos(a_))(np.arange(4000)*2.399,np.sqrt((np.arange(4000)+.5)/4000)),np.sqrt(1-(np.arange(4000)+.5)/4000),(lambda a_,r_:r_*np.sin(a_))(np.arange(4000)*2.399,np.sqrt((np.arange(4000)+.5)/4000))],1)).mean(); S0/=ref; back/=NR; print('rays',NR*nv/1e6,'M',round(time.time()-t0,1),'open-sky reference',round(ref,3))
E=np.repeat(S0[:,None],3,1); up=np.clip(fn[ns:,1]*.5+.5,0,1)[:,None]*.75
for it in range(3):
    ft=np.concatenate([E[FS].mean(1),np.repeat(up,3,1)])*fa; add=np.zeros((nv,3)); 
    for j in range(NR): h_=hits[j]; m=h_>=0; add[m]+=ft[h_[m]]
    E=np.repeat(S0[:,None],3,1)+add/NR
bad=back>.45; print('buried vertices',int(bad.sum()))
ed=np.unique(np.sort(np.concatenate([F[:,[0,1]],F[:,[1,2]],F[:,[2,0]]]),1),axis=0); w8=(~bad).astype(float)
for it in range(14):
    s_=np.zeros((nv,3)); c_=np.zeros(nv)
    for p,q in((0,1),(1,0)): np.add.at(s_,ed[:,p],E[ed[:,q]]*w8[ed[:,q],None]); np.add.at(c_,ed[:,p],w8[ed[:,q]])
    ok=c_>0; av=s_/np.maximum(c_,1e-9)[:,None]
    if it<3: E=np.where((ok&~bad)[:,None],.5*E+.5*av,E)
    new=bad&ok&(w8==0); E[new]=av[new]; w8[new]=1
    if it>=3 and not new.any(): break
print('light p5/p50/p95',np.percentile(E.mean(1),(5,50,95)).round(3),round(time.time()-t0,1))
kill=(back>.80)[F].all(1)&~np.isin(G['mat'],('decal','window')); print('hidden inside other parts, dropped',int(kill.sum())); keep=~kill; F=F[keep]; pal=pal[keep]; nd=nd[keep]
# ---- write one GLB, one mesh per node and material family
fam=lambda m:m if m in('paint','decal','window','bottle') else 'bay'; famv=np.array([fam(m) for m in names]); FF=famv[pal]; js=dict(asset=dict(version='2.0'),scene=0,scenes=[dict(nodes=[0,1,2])],nodes=[],meshes=[],materials=[],accessors=[],bufferViews=[],buffers=[]); blob=bytearray(); mats={}
def acc(a,ty,ct,norm=False,target=34962):
    global blob
    while len(blob)%4: blob+=b'\0'
    o=len(blob); blob+=a.tobytes(); js['bufferViews'].append(dict(buffer=0,byteOffset=o,byteLength=a.nbytes,target=target)); d=dict(bufferView=len(js['bufferViews'])-1,componentType=ct,count=len(a) if a.ndim>1 or target==34963 else len(a),type=ty)
    if norm: d['normalized']=True
    if ty=='VEC3' and ct==5126 and target==34962: d['min']=a.min(0).tolist(); d['max']=a.max(0).tolist()
    js['accessors'].append(d); return len(js['accessors'])-1
Ec=np.clip(np.sqrt(np.clip(E/2.,0,1)),0,1); T3=Tp
for k,nm in enumerate(nodes):
    pr_=[]
    for f_ in('bay','paint','bottle','window','decal'):
        m=(nd==k)&(FF==f_)
        if not m.any(): continue
        ids,iv=np.unique(F[m],return_inverse=True); iv=iv.reshape(-1,3).astype(np.uint32); at=dict(POSITION=acc((VP[ids]-PIV[nm]).astype(np.float32),'VEC3',5126),NORMAL=acc((VN[ids]/ (np.linalg.norm(VN[ids],axis=1)[:,None]+1e-12)).astype(np.float32),'VEC3',5126),COLOR_0=acc(np.concatenate([Ec[ids],np.ones((len(ids),1))],1).astype(np.float32),'VEC4',5126),_PP=acc(np.stack([Vpal[ids],Vpid[ids],0*ids,0*ids],1).astype(np.uint8),'VEC4',5121))
        if f_=='decal': at['TEXCOORD_0']=acc(VU[ids].astype(np.float32),'VEC2',5126)
        if f_ not in mats: mats[f_]=len(js['materials']); js['materials'].append(dict(name='bay_'+f_))
        pr_.append(dict(attributes=at,indices=acc(iv.ravel(),'SCALAR',5125,target=34963),material=mats[f_])); print('  ',nm,f_,int(m.sum()),'tris',len(ids),'verts')
    js['meshes'].append(dict(name='b_'+nm,primitives=pr_)); js['nodes'].append(dict(name='b_'+nm,mesh=len(js['meshes'])-1,translation=PIV[nm].tolist()))
while len(blob)%4: blob+=b'\0'
js['buffers']=[dict(byteLength=len(blob))]; jb=json.dumps(js).encode(); jb+=b' '*(-len(jb)%4); open(f'out/{car}-raw.glb','wb').write(struct.pack('<III',0x46546C67,2,12+8+len(jb)+8+len(blob))+struct.pack('<II',len(jb),0x4E4F534A)+jb+struct.pack('<II',len(blob),0x004E4942)+bytes(blob))
L,q=H.rod_len(); pose_=H.rod_pose(); meta=dict(palette=[[round(float(x),5) for x in PAL[k]] for k in PAL],names=list(PAL),parts=pids,hinge=[float(v) for v in H.HINGE],open=H.OPEN,rod=dict(p=[float(v) for v in H.ROD0],stow=[float(v) for v in nrm(H.STOW)],up=[float(v) for v in pose_],len=L))
# where each component sits, for cameras and markers
ctr={}
for i_,p in enumerate(pids):
    if p: m=Vpid==i_; lo,hi=VP[m].min(0),VP[m].max(0); ctr[p]=[[round(float(x),4) for x in lo],[round(float(x),4) for x in hi]]
meta['box']=ctr; meta['palette']=[p[:8] for p in meta['palette']]; json.dump(meta,open(f'out/{car}-meta.json','w'),separators=(',',':')); np.savez(f'out/{car}-bake.npz',T=VP,F=F,E=E,N=VN,pal=Vpal,nd=Vnd,pid=Vpid,U=VU); print('done',round(time.time()-t0,1))
