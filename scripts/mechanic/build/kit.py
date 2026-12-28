"""Solid modelling kit on manifold3d. Millimetres, engine space: x forward, y up, z passenger side. Every part is one closed solid."""
import numpy as np, math, ctypes, os, subprocess, json
from manifold3d import Manifold as M, CrossSection as CS, Error, Mesh, Mesh64, OpType
from math import sin,cos,tan,pi,radians as rad,hypot
V=lambda *a: np.array(a,float); nrm=lambda v: np.asarray(v,float)/(np.linalg.norm(v)+1e-12)
def U(*a):
    L=[q for q in (a[0] if len(a)==1 and isinstance(a[0],(list,tuple)) else a) if q is not None and not q.is_empty()]; return M.batch_boolean(L,OpType.Add) if L else M()
def frame(o,z,x=None):
    z=nrm(z); x=nrm(x) if x is not None else nrm(np.cross((0,1,0) if abs(z[1])<.9 else (1,0,0),z)); x=nrm(x-z*np.dot(x,z)); y=np.cross(z,x); return np.column_stack([x,y,z,np.asarray(o,float)])
def put(m,F): return m.transform(F)
def cyl(p0,p1,r,r2=None,n=40):
    p0,p1=np.asarray(p0,float),np.asarray(p1,float); h=np.linalg.norm(p1-p0); return put(M.cylinder(h,r,r if r2 is None else r2,n),frame(p0,p1-p0))
def ring(p0,p1,ro,ri,n=40): d=nrm(np.asarray(p1,float)-np.asarray(p0,float))*.5; return cyl(p0,p1,ro,None,n)-cyl(np.asarray(p0)-d,np.asarray(p1)+d,ri,None,n)
def box(lo,hi): lo,hi=np.asarray(lo,float),np.asarray(hi,float); lo,hi=np.minimum(lo,hi),np.maximum(lo,hi); return M.cube(tuple(hi-lo)).translate(tuple(lo))
def cbox(lo,hi,c):
    """box with chamfered edges"""
    lo,hi=np.asarray(lo,float),np.asarray(hi,float); P=[]
    for a in(0,1,2):
        for s in np.ndindex(2,2,2):
            q=[hi[i] if s[i] else lo[i] for i in range(3)]; 
            for i in range(3):
                if i!=a: q[i]+= -c if s[i] else c
            P.append(q)
    return M.hull_points(P)
def poly(pts,h0,h1,axis='x'):
    """polygon extruded along x: pts are (y,z)"""
    p=np.asarray(pts,float); a=(p[:,0]*np.roll(p[:,1],-1)-np.roll(p[:,0],-1)*p[:,1]).sum(); p=p if a>0 else p[::-1]; m=CS([p.tolist()]).extrude(h1-h0); return m.transform(np.array([[0,0,1,h0],[1,0,0,0],[0,1,0,0]],float))
def lathe(prof,o,ax,n=48):
    """prof: (r,h) closed outline, revolved about ax through o"""
    p=np.asarray(prof,float); a=(p[:,0]*np.roll(p[:,1],-1)-np.roll(p[:,0],-1)*p[:,1]).sum(); p=p if a>0 else p[::-1]; return put(CS([p.tolist()]).revolve(n),frame(o,ax))
def spline(P,n):
    P=np.asarray(P,float); d=np.r_[0,np.cumsum(np.maximum(np.linalg.norm(np.diff(P,axis=0),axis=1)**.5,1e-6))]; Q=np.vstack([2*P[0]-P[1],P,2*P[-1]-P[-2]]); D=np.r_[-d[1],d,2*d[-1]-d[-2]]; out=[]
    for t in np.linspace(0,d[-1],n):
        i=min(max(np.searchsorted(D,t,'right')-1,1),len(P)-1); t0,t1,t2,t3=D[i-1:i+3]; p0,p1,p2,p3=Q[i-1:i+3]
        A1=(t1-t)/(t1-t0)*p0+(t-t0)/(t1-t0)*p1; A2=(t2-t)/(t2-t1)*p1+(t-t1)/(t2-t1)*p2; A3=(t3-t)/(t3-t2)*p2+(t-t2)/(t3-t2)*p3; B1=(t2-t)/(t2-t0)*A1+(t-t0)/(t2-t0)*A2; B2=(t3-t)/(t3-t1)*A2+(t-t1)/(t3-t1)*A3; out.append((t2-t)/(t2-t1)*B1+(t-t1)/(t2-t1)*B2)
    return np.array(out)
def sweep(P,r,n=20,sq=None,cap=True):
    """solid tube along points with radius r (number or list); sq=(a,b) list gives elliptic sections"""
    P=np.asarray(P,float); m=len(P); r=np.full(m,r,float) if np.isscalar(r) else np.interp(np.linspace(0,1,m),np.linspace(0,1,len(r)),r); T=np.gradient(P,axis=0); T/=np.linalg.norm(T,axis=1)[:,None]; u=np.cross(T[0],(1,0,0)); u=u if np.linalg.norm(u)>.2 else np.cross(T[0],(0,1,0)); u=nrm(u); a=np.linspace(0,2*pi,n,endpoint=False); Vv=[]
    for i in range(m):
        u=nrm(u-T[i]*np.dot(u,T[i])); w=np.cross(T[i],u); k=(1,1) if sq is None else sq; Vv.append(P[i]+r[i]*(np.outer(np.cos(a)*k[0],u)+np.outer(np.sin(a)*k[1],w)))
    Vv=np.vstack(Vv+[P[:1],P[-1:]]); F=[]
    for i in range(m-1):
        for j in range(n): q=(j+1)%n; F+= [(i*n+j,i*n+q,(i+1)*n+q),(i*n+j,(i+1)*n+q,(i+1)*n+j)]
    c0,c1=m*n,m*n+1
    for j in range(n): q=(j+1)%n; F+=[(c0,q,j),(c1,(m-1)*n+j,(m-1)*n+q)]
    F=np.array(F,np.uint32); t=Vv[F]; vol=np.einsum('ij,ij->',t[:,0],np.cross(t[:,1],t[:,2])); F=F if vol>0 else F[:,::-1]
    s=M(Mesh(vert_properties=Vv.astype(np.float32),tri_verts=F)); assert s.status()==Error.NoError,s.status(); return s
def pipe(P,ro,t,n=20):
    P=np.asarray(P,float); a=nrm(P[0]-P[1]); b=nrm(P[-1]-P[-2]); Q=np.vstack([P[0]+a,P,P[-1]+b]); ri=(np.asarray(ro,float)-t) if not np.isscalar(ro) else ro-t; return sweep(P,ro,n)-sweep(Q,ri,n)
def helix(p0,p1,R,r,turns,n=9,seg=16):
    p0,p1=np.asarray(p0,float),np.asarray(p1,float); F=frame(p0,p1-p0); h=np.linalg.norm(p1-p0)-2*r; k=int(turns*seg); t=np.linspace(0,1,k+1); a=t*turns*2*pi; e=.55/turns; z=r+h*np.interp(t,[0,e,1-e,1],[0,.03,.97,1]); L=np.stack([R*np.cos(a),R*np.sin(a),z],1); return sweep(L@F[:,:3].T+F[:,3],r,n)
def gear(z,mod_r,add,ded,h0,h1,bore,phase=0,n=4):
    """simple sprocket: rounded teeth, extruded along x around the x axis"""
    a=[];
    for i in range(z):
        for k,rr in((-.36,mod_r-ded),(-.16,mod_r+add*.55),(0,mod_r+add),(.16,mod_r+add*.55),(.36,mod_r-ded)): t=2*pi*(i+k)/z+phase; a.append((rr*cos(t),-rr*sin(t)))
    g=poly(a,h0,h1); return g-cyl((h0-1,0,0),(h1+1,0,0),bore)
def at(m,y,z): return m.translate((0,float(y),float(z)))
def bolt(p,d,r,L,hr=None,hh=None):
    p=np.asarray(p,float); d=nrm(d); hr=hr or r*1.55; hh=hh or r*1.2; return U(cyl(p+d*.0,p-d*L,r,None,16),cyl(p,p+d*hh,hr,None,6),cyl(p,p+d*1.4,hr*1.25,None,20))
# ---- belts and chains: tangent path round circles. each: (y,z,r,turn) turn=+1 runs clockwise seen from the front, -1 the other way
def loop(C,step=2.):
    """closed path in the y-z plane. clockwise seen from the front = +y toward -z"""
    C=[(np.array((c[0],-c[1]),float),c[2],c[3]) for c in C]; n=len(C); T=[]     # plane (a=y,b=-z): clockwise from front is counter-clockwise here (y -> -z)
    for i in range(n):
        (p,r,s),(q,R,t)=C[i],C[(i+1)%n]; d=q-p; D=np.linalg.norm(d); d/=D; k=(s*r-t*R)/D; h=math.sqrt(max(0,1-k*k)); m=np.array((d[0]*k+d[1]*h,d[1]*k-d[0]*h)); T.append((p+m*r*s,q+m*R*t))
    P=[]; info=[]
    for i in range(n):
        p,r,s=C[i]; a0=math.atan2(*(T[i-1][1]-p)[::-1]); a1=math.atan2(*(T[i][0]-p)[::-1]); w=(a1-a0)*s%(2*pi); k=max(2,int(w*r/step)); info.append(w)
        for j in range(k+1): a=a0+s*w*j/k; P.append(p+r*np.array((cos(a),sin(a))))
        A,B=T[i]; k=max(1,int(np.linalg.norm(B-A)/step)); P+= [A+(B-A)*j/k for j in range(1,k)]
    P=np.array(P); L=np.linalg.norm(np.diff(np.vstack([P,P[:1]]),axis=0),axis=1).sum(); return np.column_stack([P[:,0],-P[:,1]]),L,info
# ---- normals with a crease angle, in C
SRC=r'''
#include <math.h>
#include <stdlib.h>
void norms(int nv,int nf,const double*V,const int*F,double cosc,float*N){double*fn=malloc(nf*24),*w=malloc(nf*24);int*st=calloc(nv+1,4),*ls=malloc(nf*12);
for(int f=0;f<nf;f++){const double*a=V+3*F[3*f],*b=V+3*F[3*f+1],*c=V+3*F[3*f+2];double u[3],v[3],n[3];for(int k=0;k<3;k++){u[k]=b[k]-a[k];v[k]=c[k]-a[k];}n[0]=u[1]*v[2]-u[2]*v[1];n[1]=u[2]*v[0]-u[0]*v[2];n[2]=u[0]*v[1]-u[1]*v[0];double l=sqrt(n[0]*n[0]+n[1]*n[1]+n[2]*n[2])+1e-30;for(int k=0;k<3;k++)fn[3*f+k]=n[k]/l;
for(int c0=0;c0<3;c0++){const double*p=V+3*F[3*f+c0],*q=V+3*F[3*f+(c0+1)%3],*r=V+3*F[3*f+(c0+2)%3];double A[3],B[3],la=0,lb=0,d=0;for(int k=0;k<3;k++){A[k]=q[k]-p[k];B[k]=r[k]-p[k];la+=A[k]*A[k];lb+=B[k]*B[k];d+=A[k]*B[k];}d/=sqrt(la*lb)+1e-30;d=d>1?1:d<-1?-1:d;w[3*f+c0]=acos(d)*(l>1e-7?1:0)+1e-9;st[F[3*f+c0]+1]++;}}
for(int i=0;i<nv;i++)st[i+1]+=st[i];int*p=malloc(nv*4+4);for(int i=0;i<nv;i++)p[i]=st[i];for(int i=0;i<3*nf;i++)ls[p[F[i]]++]=i;
for(int i=0;i<3*nf;i++){int v=F[i],f=i/3;double n[3]={0,0,0};for(int j=st[v];j<st[v+1];j++){int g=ls[j]/3;double d=fn[3*f]*fn[3*g]+fn[3*f+1]*fn[3*g+1]+fn[3*f+2]*fn[3*g+2];if(d>cosc)for(int k=0;k<3;k++)n[k]+=fn[3*g+k]*w[ls[j]];}double l=sqrt(n[0]*n[0]+n[1]*n[1]+n[2]*n[2])+1e-30;for(int k=0;k<3;k++)N[3*i+k]=n[k]/l;}
free(fn);free(w);free(st);free(ls);free(p);}'''
if not os.path.exists('/home/claude/mech/libn.so'): open('/tmp/n.c','w').write(SRC); subprocess.check_call('gcc -O3 -march=native -shared -fPIC -o /home/claude/mech/libn.so /tmp/n.c -lm',shell=True)
_l=ctypes.CDLL('/home/claude/mech/libn.so')
def tris(m,crease=38):
    q=m.to_mesh64() if hasattr(m,'to_mesh64') else m.to_mesh(); P=np.ascontiguousarray(q.vert_properties[:,:3],np.float64); F=np.ascontiguousarray(q.tri_verts,np.int32); N=np.zeros((len(F)*3,3),np.float32); _l.norms(len(P),len(F),P.ctypes.data_as(ctypes.c_void_p),F.ctypes.data_as(ctypes.c_void_p),ctypes.c_double(cos(rad(crease))),N.ctypes.data_as(ctypes.c_void_p)); T=P[F.ravel()].astype(np.float32)
    K=np.column_stack([F.ravel(),np.round(N*200).astype(np.int32)]); _,ix,inv=np.unique(K,axis=0,return_index=True,return_inverse=True); return T[ix],N[ix],inv.reshape(-1,3).astype(np.uint32)
def write_glb(path,parts):
    """parts: list of (name, V, N, F)"""
    J=dict(asset=dict(version='2.0'),scene=0,scenes=[dict(nodes=[])],nodes=[],meshes=[],accessors=[],bufferViews=[],materials=[dict(name='m')]); B=b''
    def add(a,t,target):
        nonlocal B; b=a.tobytes(); J['bufferViews'].append(dict(buffer=0,byteOffset=len(B),byteLength=len(b),target=target)); B+=b+b'\0'*(-len(b)%4); c={np.dtype('float32'):5126,np.dtype('uint32'):5125}[a.dtype]; e=dict(bufferView=len(J['bufferViews'])-1,componentType=c,count=len(a) if t!='SCALAR' else a.size,type=t)
        if target==34962 and t=='VEC3': e['min']=[float(x) for x in a.min(0)]; e['max']=[float(x) for x in a.max(0)]
        J['accessors'].append(e); return len(J['accessors'])-1
    for n,Vv,N,F in parts: p=add(Vv.astype(np.float32),'VEC3',34962); q=add(N.astype(np.float32),'VEC3',34962); i=add(F.astype(np.uint32).ravel(),'SCALAR',34963); J['meshes'].append(dict(name=n,primitives=[dict(attributes=dict(POSITION=p,NORMAL=q),indices=i,material=0)])); J['nodes'].append(dict(name=n,mesh=len(J['meshes'])-1)); J['scenes'][0]['nodes'].append(len(J['nodes'])-1)
    J['buffers']=[dict(byteLength=len(B))]; j=json.dumps(J,separators=(',',':')).encode(); j+=b' '*(-len(j)%4); open(path,'wb').write(b'glTF'+(2).to_bytes(4,'little')+(28+len(j)+len(B)).to_bytes(4,'little')+len(j).to_bytes(4,'little')+b'JSON'+j+len(B).to_bytes(4,'little')+b'BIN\0'+B)
