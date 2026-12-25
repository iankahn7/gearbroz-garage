# Modelling toolkit. Everything is written in CAR space: x forward, y up, z right (passenger side), metres.
import bpy, math, numpy as np
from math import pi, sin, cos, tan, radians as rad, sqrt
PSX=1; OBJ=[]          # every finished object
MATS={}
A=np.array
def V(*a): return np.array(a[0] if len(a)==1 else a,float)
def nrm(v): v=V(v); return v/ (np.linalg.norm(v)+1e-12)
def material(name,rgb,metal=0,rough=.5):
    m=bpy.data.materials.new(name); m.use_nodes=True; b=m.node_tree.nodes['Principled BSDF']
    b.inputs['Base Color'].default_value=(*rgb,1); b.inputs['Metallic'].default_value=metal; b.inputs['Roughness'].default_value=rough; MATS[name]=m; return m
TILE={}         # material -> metres per texture tile
def to_b(P): P=np.asarray(P,float); return np.stack([P[...,0],-P[...,2],P[...,1]],-1)
def mesh(name,verts,faces,mats,uv=None,fmat=None,smooth=40,weighted=False):
    """verts (n,3) car space; faces list; mats name or list; uv per-vertex (n,2) in metres, or None for box projection"""
    if isinstance(mats,str): mats=[mats]
    me=bpy.data.meshes.new(name); vb=to_b(verts); me.from_pydata([tuple(v) for v in vb],[],[tuple(int(i) for i in f) for f in faces])
    for m in mats: me.materials.append(MATS[m])
    if fmat is not None: me.polygons.foreach_set('material_index',np.asarray(fmat,np.int32))
    me.polygons.foreach_set('use_smooth',np.ones(len(me.polygons),bool))
    if smooth is not None and smooth<180: me.set_sharp_from_angle(angle=rad(smooth))
    uvl=me.uv_layers.new(name='UVMap'); co=np.asarray(verts,float); data=np.zeros((len(me.loops),2))
    for p in me.polygons:
        t=TILE.get(mats[p.material_index],1.0)
        if uv is not None:
            for li in p.loop_indices: data[li]=np.asarray(uv[me.loops[li].vertex_index])/t
        else:
            n=p.normal; n=(abs(n.x),abs(n.z),abs(n.y)); k=int(np.argmax(n)); a,b=[(2,1),(2,0),(0,1)][k]
            for li in p.loop_indices: v=co[me.loops[li].vertex_index]; data[li]=(v[a]/t,v[b]/t)
    uvl.data.foreach_set('uv',data.ravel()); me.validate(); me.update()
    o=bpy.data.objects.new(name,me); bpy.context.collection.objects.link(o)
    if weighted: w=o.modifiers.new('w','WEIGHTED_NORMAL'); w.keep_sharp=True; w.weight=60
    OBJ.append(o); return o
def flip(faces): return [tuple(reversed(f)) for f in faces]
def grid_faces(nu,nv,cu=False,cv=False):
    F=[]
    for i in range(nu if cu else nu-1):
        for j in range(nv if cv else nv-1): F.append((i*nv+j,((i+1)%nu)*nv+j,((i+1)%nu)*nv+(j+1)%nv,i*nv+(j+1)%nv))
    return F
def grid(name,P,mat,cu=False,cv=False,rev=False,uv=None,fm=None,smooth=50,weighted=False):
    P=np.asarray(P,float); nu,nv=P.shape[:2]; F=grid_faces(nu,nv,cu,cv)
    if uv is None:
        du=np.concatenate([[0],np.cumsum(np.linalg.norm(np.diff(P,axis=0),axis=2).mean(1))]); dv=np.concatenate([[0],np.cumsum(np.linalg.norm(np.diff(P,axis=1),axis=2).mean(0))])
        uv=np.stack(np.meshgrid(dv,du),-1)
    fmat=None
    if fm is not None: fmat=[fm(i,j) for i in range(nu if cu else nu-1) for j in range(nv if cv else nv-1)]
    return mesh(name,P.reshape(-1,3),flip(F) if rev else F,mat,uv.reshape(-1,2),fmat,smooth,weighted)
def spline(P,n=None,ts=None,closed=False):
    """centripetal-ish Catmull-Rom through points; sample at n even params or at ts (0..len-1)"""
    P=np.asarray(P,float); N=len(P)
    if ts is None: ts=np.linspace(0,N if closed else N-1,n,endpoint=not closed)
    out=[]
    for t in ts:
        i=int(min(math.floor(t),(N if closed else N-1)-1)); u=t-i
        g=(lambda k:P[k%N]) if closed else (lambda k:P[max(0,min(N-1,k))])
        p0,p1,p2,p3=g(i-1),g(i),g(i+1),g(i+2)
        if not closed and i==0: p0=2*p1-p2
        if not closed and i==N-2: p3=2*p2-p1
        out.append(.5*((2*p1)+(-p0+p2)*u+(2*p0-5*p1+4*p2-p3)*u*u+(-p0+3*p1-3*p2+p3)*u**3))
    return A(out)
def lerpk(x,xs,ys): # smooth monotone interpolation through keys (pchip-like via smoothstep blend of linear slopes)
    from scipy.interpolate import PchipInterpolator
    return PchipInterpolator(xs,ys)(x)
class Fr:  # local frame: X right, Y up, N toward the viewer
    def __init__(s,o,X,Y): s.o=V(o); s.X=nrm(X); s.N=nrm(np.cross(s.X,V(Y))); s.Y=np.cross(s.N,s.X)
    def p(s,x,y,n=0): return s.o+s.X*np.asarray(x)[...,None]+s.Y*np.asarray(y)[...,None]+s.N*np.asarray(n)[...,None]
    def at(s,x,y,n=0,rx=0,ry=0,rz=0):
        X,Y,N=s.X,s.Y,s.N
        def rot(v,a,t): return v*cos(t)+np.cross(a,v)*sin(t)
        for a,t in((X,rx),(Y,ry),(N,rz)):
            if t: X,Y,N=[rot(v,a,t) for v in(X,Y,N)]
        return Fr(s.p(x,y,n),X,Y)
def rrect(w,h,r,seg=5,cx=0,cy=0):
    r=min(r,w/2-1e-6,h/2-1e-6); P=[]
    for (sx,sy,a0) in((1,1,0),(-1,1,90),(-1,-1,180),(1,-1,270)):
        for k in range(seg+1): a=rad(a0+90*k/seg); P.append((cx+sx*(w/2-r)+r*cos(a),cy+sy*(h/2-r)+r*sin(a)))
    return A(P)
def rpoly(pts,r,seg=5):
    pts=A(pts); n=len(pts); r=[r]*n if np.isscalar(r) else r; out=[]
    for i in range(n):
        p,a,b=pts[i],nrm(pts[i-1]-pts[i]),nrm(pts[(i+1)%n]-pts[i]); ang=math.acos(np.clip(a@b,-1,1)); ri=r[i]
        if ri<=1e-6 or ang>pi-.02: out.append(p); continue
        d=min(ri/tan(ang/2),.49*np.linalg.norm(pts[i-1]-p),.49*np.linalg.norm(pts[(i+1)%n]-p)); ri=d*tan(ang/2)
        c=p+nrm(a+b)*ri/sin(ang/2); s,e=p+a*d-c,p+b*d-c; a0,a1=math.atan2(s[1],s[0]),math.atan2(e[1],e[0]); da=(a1-a0+pi)%(2*pi)-pi
        for k in range(seg+1): t=a0+da*k/seg; out.append(c+ri*A((cos(t),sin(t))))
    return A(out)
def ccw(o): o=A(o); x,y=o.T; return o if (x*np.roll(y,-1)-np.roll(x,-1)*y).sum()>0 else o[::-1]
def inset(o,d):
    o=ccw(o); n=len(o); e=np.roll(o,-1,0)-o; L=np.linalg.norm(e,axis=1); keep=L>1e-7; e/=np.maximum(L,1e-9)[:,None]; m=np.stack([-e[:,1],e[:,0]],1)
    a=np.roll(m,1,0); b=m; s=a+b; k=(s*s).sum(1); return o+s*(2*d/np.maximum(k,.6))[:,None]
def plate(name,fr,outline,h,mat,bev=.001,seg=2,back=False,hole=None,dome=0,sidemat=None,base=0):
    """extruded outline standing h above the frame plane, with rounded top edge; optional single hole (outline)"""
    o=ccw(outline); n=len(o); bev=min(bev,h*.95 if h>0 else bev); rings=[(o,base),(o,h-bev)]
    for k in range(1,seg+1): a=pi/2*k/seg; rings.append((inset(o,bev*(1-cos(a))),h-bev+bev*sin(a)))
    V_=[]; F=[]; fm=[]
    for r,z in rings: V_+=list(fr.p(r[:,0],r[:,1],np.full(n,z)))
    for k in range(len(rings)-1):
        for i in range(n): j=(i+1)%n; F.append((k*n+i,k*n+j,(k+1)*n+j,(k+1)*n+i)); fm.append(1 if sidemat and k==0 else 0)
    top=[(len(rings)-1)*n+i for i in range(n)]
    if hole is None:
        if dome:
            c=len(V_); cen=rings[-1][0].mean(0); K=4; last=top
            for q in range(1,K): 
                s=1-q/K; r=cen+(rings[-1][0]-cen)*s; st=len(V_); V_+=list(fr.p(r[:,0],r[:,1],np.full(n,h+dome*(1-s*s))))
                for i in range(n): j=(i+1)%n; F.append((last[i],last[j],st+j,st+i)); fm.append(0)
                last=[st+i for i in range(n)]
            c=len(V_); V_.append(fr.p(cen[0],cen[1],h+dome))
            for i in range(n): F.append((last[i],last[(i+1)%n],c)); fm.append(0)
        else: F.append(tuple(top)); fm.append(0)
    else:
        hh=ccw(hole); m=len(hh); st=len(V_)
        hr=[(inset(hh,-bev),h)]+[(inset(hh,-bev*(1-sin(pi/2*k/seg))),h-bev*(1-cos(pi/2*k/seg))) for k in range(1,seg+1)]+[(hh,base)]
        for r,z in hr: V_+=list(fr.p(r[:,0],r[:,1],np.full(m,z)))
        for k in range(len(hr)-1):
            for i in range(m): j=(i+1)%m; F.append((st+k*m+i,st+k*m+j,st+(k+1)*m+j,st+(k+1)*m+i)); fm.append(0)
        # stitch top ring to hole ring
        from mathutils.geometry import tessellate_polygon
        from mathutils import Vector
        a=rings[-1][0]; b=hr[0][0][::-1]; tri=tessellate_polygon([[Vector((*p,0)) for p in a],[Vector((*p,0)) for p in b]]); ids=top+[st+m-1-i for i in range(m)]
        al=np.concatenate([a,b])
        for t in tri:
            q=al[list(t)]; u1,u2=q[1]-q[0],q[2]-q[0]; s=u1[0]*u2[1]-u1[1]*u2[0]; t=t if s>0 else t[::-1]; F.append(tuple(ids[i] for i in t)); fm.append(0)
    if back: F.append(tuple(reversed(range(n)))); fm.append(0)
    return mesh(name,A(V_),F,[mat,sidemat] if sidemat else mat,None,fm,40,True)
def box(name,fr,w,h,d,mat,bev=.002,r=.003,seg=2,back=False,**k): return plate(name,fr,rrect(w,h,r,4),d,mat,bev,seg,back,**k)
def lathe(name,fr,prof,mat,n=40,smooth=35,fm=None,a0=0,a1=2*pi,flat=False):
    prof=A(prof).astype(float); full=abs(a1-a0-2*pi)<1e-6; th=np.linspace(a0,a1,n,endpoint=not full)
    P=A([[fr.p(r*cos(t),r*sin(t),z) for r,z in prof] for t in th])
    for k,nb in((0,1),(-1,-2)):   # close the pole with one flat face instead of a pinched fan
        if prof[k,0]<1e-7 and full: q=prof[nb,0]*.12; ring=[fr.p(q*cos(t),q*sin(t),prof[k,1]) for t in th]; P[:,k]=A(ring); f_=tuple(range(n)); mesh(name+'_pole',ring,[f_],mat,[(q*cos(t),q*sin(t)) for t in th],None,180)
    if flat: return grid(name,P,mat,cu=full,smooth=smooth,uv=A([[(r*cos(t),r*sin(t)) for r,z in prof] for t in th]))
    return grid(name,P,mat,cu=full,smooth=smooth,fm=(lambda i,j:fm[j]) if fm else None)
def tube(name,path,r,mat,n=10,closed=False,up=(0,1,0),sect=None,caps=True,smooth=50,twist=None):
    P=A(path); N=len(P); T=np.gradient(P,axis=0) if not closed else np.roll(P,-1,0)-np.roll(P,1,0); T/=np.linalg.norm(T,axis=1)[:,None]+1e-12
    R=np.full(N,r) if np.isscalar(r) else A(r); out=[]; prev=None
    for i in range(N):
        t=T[i]; u=V(up) if prev is None else prev; s=nrm(np.cross(t,u)); u=np.cross(s,t); prev=u if not closed else None
        if closed: s=nrm(np.cross(t,V(up))); u=np.cross(s,t)
        if sect is None: q=[(cos(a),sin(a)) for a in np.linspace(0,2*pi,n,endpoint=False)]
        else: q=sect(i/(N if closed else N-1)) if callable(sect) else sect
        out.append([P[i]+(s*a+u*b)*R[i] for a,b in q])
    out=A(out); o=grid(name,out,mat,cu=closed,cv=True,smooth=smooth,rev=True)
    if caps and not closed:
        for k,rv in((0,False),(-1,True)): m=out.shape[1]; mesh(name+'c',out[k],[tuple(range(m)) if rv else tuple(reversed(range(m)))],mat,smooth=40)
    return o
def ribbon(name,P,Nm,w,mat,uvw=None,lift=.0004):
    """flat strip along polyline P with surface normals Nm (for stitching / webbing). uv: u along length in tiles, v across"""
    P,Nm=A(P),A(Nm); T=np.gradient(P,axis=0); S=np.cross(Nm,T); S/=np.linalg.norm(S,axis=1)[:,None]+1e-12; L=np.concatenate([[0],np.cumsum(np.linalg.norm(np.diff(P,axis=0),axis=1))])
    Q=np.stack([P-S*w/2+Nm*lift,P+S*w/2+Nm*lift],1); t=TILE.get(mat,1); uv=np.stack([np.stack([L,L],1),np.stack([np.zeros(len(L)),np.full(len(L),t)],1)],-1)
    return grid(name,Q,mat,uv=uv,smooth=180,rev=False)
def normals_of(P):
    du=np.gradient(P,axis=0); dv=np.gradient(P,axis=1); n=np.cross(du,dv); return n/(np.linalg.norm(n,axis=2)[...,None]+1e-12)
