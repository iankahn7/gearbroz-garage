"""Modelling kit for the engine bays. Pure numpy: every part becomes triangles with its own split normals, a palette colour, a moving node and a component id.
Car space throughout: +x forward, +y up, +z passenger side, metres."""
import sys; sys.path.insert(0,'/home/claude/mus')
import numpy as np, math, lib, triangle
from lib import V,nrm,spline,Fr,rrect,rpoly,ccw,pi,sin,cos,tan,rad,sqrt,A
from shapely.geometry import Polygon, LineString, Point, MultiPolygon
from shapely.ops import unary_union
import shapely
# ---- palette: linear colour, roughness, metalness, grain strength, grain scale (tiles per metre), clearcoat-like gloss
PAL={ 'ptex':(.021,.021,.022,.56,0,.85,16), 'psatin':(.019,.019,.020,.42,0,.35,24), 'psmooth':(.018,.018,.020,.30,0,.10,30), 'pgloss':(.010,.010,.011,.14,0,0,1), 'pgrey':(.075,.077,.080,.55,0,.6,24), 'pdark':(.010,.010,.011,.66,0,1.1,18),
 'rubber':(.017,.017,.018,.66,0,.45,40), 'rubhose':(.022,.022,.023,.56,0,.35,46), 'loom':(.014,.014,.015,.62,0,.5,60), 'tape':(.012,.012,.013,.80,0,1.,70), 'foam':(.013,.013,.014,.98,0,1.,40),
 'cast':(.42,.42,.43,.50,1,.75,30), 'alu':(.62,.63,.64,.34,1,.25,30), 'alubright':(.76,.77,.78,.22,1,.05,30), 'zinc':(.60,.59,.56,.36,1,.2,40), 'steel':(.70,.70,.71,.18,1,0,1), 'iron':(.12,.115,.11,.55,.8,.8,20), 'blackmet':(.022,.022,.024,.42,.3,.4,30), 'brass':(.62,.47,.20,.35,1,.1,30),
 'yellow':(.83,.52,.02,.42,0,.1,30), 'yprint':(.78,.62,.05,.5,0,0,1), 'blue':(.015,.10,.62,.42,0,.15,30), 'white':(.60,.58,.52,.42,0,.12,30), 'grey':(.30,.31,.32,.5,0,.3,30), 'red':(.52,.018,.014,.40,0,.15,30), 'orange':(.80,.24,.02,.5,0,.1,30), 'green':(.05,.30,.10,.5,0,.1,30),
 'liner':(.024,.023,.024,.94,0,2.0,11,4.4), 'pleat':(.23,.050,.042,.92,0,1.2,30,1.5), 'mesh':(.30,.30,.31,.45,.9,0,1), 'core':(.10,.10,.105,.55,.8,.6,60), 'coolant':(.62,.20,.03,.25,0,0,1), 'void':(.004,.004,.0045,1,0,0,1), 'label':(.72,.72,.70,.55,0,0,1), 'glassy':(.02,.02,.022,.05,0,0,1), 'emblem':(.66,.67,.69,.24,1,.05,30) }
SPECIAL=('paint','decal','window','bottle','ghost')     # drawn with their own materials
OB=[]; _ctx=dict(node='bay',pid='')
class part:
    """with part(id, node): objects made inside belong to that component / moving node"""
    def __init__(s,pid=None,node=None): s.k={k:v for k,v in(('pid',pid),('node',node)) if v is not None}
    def __enter__(s): s.o=dict(_ctx); _ctx.update(s.k)
    def __exit__(s,*a): _ctx.clear(); _ctx.update(s.o)
def tri_ngon(P):
    """triangulate a flat polygon (may be concave), refusing extra points on its border"""
    P=np.asarray(P,float); n=len(P)
    if n==3: return P,[(0,1,2)]
    c=P.mean(0); nn=np.zeros(3)
    for i in range(n): nn+=np.cross(P[i]-c,P[(i+1)%n]-c)
    L=np.linalg.norm(nn)
    if L<1e-14: return P,[]
    nn/=L; u=nrm(np.cross(nn,(0,1,0) if abs(nn[1])<.9 else (1,0,0))); w=np.cross(nn,u); q=np.stack([(P-c)@u,(P-c)@w],1); s=1/ (np.abs(q).max()+1e-12)
    try:
        r=triangle.triangulate(dict(vertices=q*s,segments=[(i,(i+1)%n) for i in range(n)]),'pYYQ'); F=r['triangles']; v=r['vertices']
        if len(v)!=n: raise ValueError
    except Exception:
        F=[(0,i,i+1) for i in range(1,n-1)]
    out=[]
    for t in F:
        a,b,d=q[t[0]],q[t[1]],q[t[2]]; out.append(tuple(t) if (b[0]-a[0])*(d[1]-a[1])-(b[1]-a[1])*(d[0]-a[0])>0 else (t[0],t[2],t[1]))
    return P,out
def split_normals(Vt,F,smooth,weighted):
    F=np.asarray(F); T=Vt[F]; fn=np.cross(T[:,1]-T[:,0],T[:,2]-T[:,0]); ar=np.linalg.norm(fn,axis=1); un=fn/(ar[:,None]+1e-18); m=len(F)
    if smooth is None or smooth<=0: return np.repeat(un[:,None],3,1)
    ang=np.zeros((m,3))
    for k in range(3):
        a=T[:,(k+1)%3]-T[:,k]; b=T[:,(k+2)%3]-T[:,k]; ang[:,k]=np.arccos(np.clip((a*b).sum(1)/(np.linalg.norm(a,axis=1)*np.linalg.norm(b,axis=1)+1e-18),-1,1))
    w=ang*(ar[:,None] if weighted else np.sqrt(ar)[:,None]*0+1); w=np.maximum(w,1e-12); vi=F.ravel(); fi=np.repeat(np.arange(m),3); wt=w.ravel(); o=np.argsort(vi,kind='stable'); vi_,fi_,wt_=vi[o],fi[o],wt[o]; st=np.concatenate([[0],np.where(np.diff(vi_))[0]+1,[len(vi_)]]); cnt=np.diff(st); out=np.zeros((m*3,3)); c=math.cos(rad(smooth))
    # corners grouped by valence, so each group is one dense batch
    for k in np.unique(cnt):
        g=np.where(cnt==k)[0]; ix=st[g][:,None]+np.arange(k); f=fi_[ix]; n=un[f]; W=wt_[ix]; dot=np.einsum('aik,ajk->aij',n,n); M=(dot>c)*W[:,None,:]; s=np.einsum('aij,ajk->aik',M,n); out[o[ix].ravel()]=s.reshape(-1,3)
    out/=np.linalg.norm(out,axis=1)[:,None]+1e-18; return out.reshape(m,3,3)
def mesh(name,verts,faces,mats,uv=None,fmat=None,smooth=40,weighted=False):
    if isinstance(mats,str): mats=[mats]
    Vt=np.asarray(verts,float).reshape(-1,3); F=[]; fm=[]
    for i,f in enumerate(faces):
        m=0 if fmat is None else fmat[i]
        if len(f)==3: F.append(tuple(f)); fm.append(m)
        elif len(f)==4:
            a,b,c,d=f; k=np.linalg.norm(Vt[a]-Vt[c])<=np.linalg.norm(Vt[b]-Vt[d]); F+=[(a,b,c),(a,c,d)] if k else [(a,b,d),(b,c,d)]; fm+=[m,m]
        else: _,t=tri_ngon(Vt[list(f)]); F+=[(f[a],f[b],f[c]) for a,b,c in t]; fm+=[m]*len(t)
    F=np.asarray(F,np.int64).reshape(-1,3); T=Vt[F]; ok=np.linalg.norm(np.cross(T[:,1]-T[:,0],T[:,2]-T[:,0]),axis=1)>1e-13; F=F[ok]; fm=np.asarray(fm)[ok]
    N=split_normals(Vt,F,smooth if smooth is not None else 180,weighted); UV=np.zeros((len(F),3,2)) if uv is None else np.asarray(uv,float).reshape(-1,2)[F]
    o=dict(name=name,T=Vt[F],N=N,UV=UV,mat=np.array([mats[k] for k in fm]),node=_ctx['node'],pid=_ctx['pid']); OB.append(o); return o
lib.mesh=mesh; lib.OBJ=OB
from lib import grid,plate,box,lathe,tube
# ---------------------------------------------------------------- outline helpers
def poly(o): 
    p=Polygon(np.asarray(o)[:,:2]); return p if p.is_valid else p.buffer(0)
def ring(p,step=None):
    p=max(p.geoms,key=lambda g:g.area) if isinstance(p,MultiPolygon) else p; c=np.array(p.exterior.coords)[:-1]; return ccw(c)
def off(o,d,q=4): return ring(poly(o).buffer(d,quad_segs=q))          # + grows, - shrinks
def band(path,w,q=3,flat=False): return ring(LineString(np.asarray(path)[:,:2]).buffer(w/2,quad_segs=q,cap_style='flat' if flat else 'round'))
def dens(o,step):
    o=np.asarray(o,float); out=[]
    for a,b in zip(o,np.roll(o,-1,0)): k=max(1,int(math.ceil(np.linalg.norm(b-a)/step))); out+=[a+(b-a)*i/k for i in range(k)]
    return A(out)
def sd_in(pts,o):
    """distance inside the outline (negative outside)"""
    o=np.asarray(o,float); a=o; e=np.roll(o,-1,0)-o; L=(e*e).sum(1)+1e-18; d=np.full(len(pts),1e9)
    for s,ee,l in zip(a,e,L): t=np.clip(((pts-s)@ee)/l,0,1); d=np.minimum(d,np.linalg.norm(pts-s-ee*t[:,None],axis=1))
    ins=shapely.contains_xy(Polygon(o),pts[:,0],pts[:,1]); return np.where(ins,d,-d)
def relief(name,fr,outline,mat,feats=(),holes=(),hf=None,h=0,skirt=.010,bev=.003,area=None,smooth=62,warp=None,sidemat=None,hdepth=None,seg=2,step=None,lines=()):
    """a moulded panel: outline with a rounded edge and a skirt, raised/sunken features with sloped walls, holes, and an optional height field.
    feats: (loop, dz, slope[, mat])  — the region inside loop is lifted by dz over the slope width"""
    out=ccw(outline); step=step or .03; out=dens(out,step); top=off(out,-bev) if bev>0 else out; P=[];S=[]
    def add(l,st=step):
        l=dens(l,st); b=len(P); P.extend(l.tolist()); S.extend([(b+i,b+(i+1)%len(l)) for i in range(len(l))]); return l
    # the edge rings must match point for point, so the inner loop is generated by moving along vertex normals
    out=ccw(out); top=lib.inset(out,bev) if bev>0 else out; b=len(P); P.extend(top.tolist()); n=len(top); S.extend([(i,(i+1)%n) for i in range(n)])
    H=[]; HL=[]
    for hh in holes: l=ccw(dens(hh,step)); b=len(P); P.extend(l.tolist()); S.extend([(b+i,b+(i+1)%len(l)) for i in range(len(l))]); q=Polygon(l).representative_point(); H.append((q.x,q.y)); HL.append((b,len(l)))
    fl=[]
    for f in feats:
        lo,dz,w=f[:3]; o=ccw(lo); i_=None
        o=ring(poly(o).intersection(poly(top).buffer(-2e-5))) if not poly(top).buffer(-1e-5).contains(poly(o)) else o
        add(o)
        if w>0:
            ip=poly(o).buffer(-w,join_style='mitre')
            for g in (ip.geoms if isinstance(ip,MultiPolygon) else [ip]):
                if g.area>1e-8: add(np.array(g.exterior.coords)[:-1])
        fl.append((o,dz,max(w,1e-6),f[3] if len(f)>3 else None))
    tp=poly(top).buffer(-1e-4)
    for hh in holes: tp=tp.difference(poly(hh).buffer(1e-4))
    for ln in lines:      # extra creases for a height field with folds
        g=LineString(ln).intersection(tp)
        for q in (g.geoms if hasattr(g,'geoms') else [g]):
            if q.length<1e-3: continue
            c=np.array(q.segmentize(step).coords); b=len(P); P.extend(c.tolist()); S.extend([(b+i,b+i+1) for i in range(len(c)-1)])
    P=A(P); P=np.round(P,7); u,inv=np.unique(P,axis=0,return_inverse=True); inv=inv.ravel(); S=A([(inv[a],inv[b]) for a,b in S if inv[a]!=inv[b]]); S=np.unique(np.sort(S,1),axis=0); sc=1/np.abs(u-u.mean(0)).max(); c0=u.mean(0)
    d=dict(vertices=(u-c0)*sc,segments=S)
    if H: d['holes']=(A(H)-c0)*sc
    ar=area or (step*step*.6); r=triangle.triangulate(d,f'pYq22a{ar*sc*sc:.7f}Q'); v=r['vertices']/sc+c0; F=r['triangles']
    z=np.full(len(v),float(h))
    for lo,dz,w,m in fl: z+=dz*np.clip(sd_in(v,lo)/w,0,1)
    if hf: z=z+hf(v[:,0],v[:,1])
    a,b,c=v[F[:,0]],v[F[:,1]],v[F[:,2]]; cr=(b[:,0]-a[:,0])*(c[:,1]-a[:,1])-(b[:,1]-a[:,1])*(c[:,0]-a[:,0]); F=np.where((cr<0)[:,None],F[:,[0,2,1]],F)
    fm=np.zeros(len(F),int); mats=[mat]; cen=v[F].mean(1)
    for lo,dz,w,m in fl:
        if m: mats.append(m); fm[sd_in(cen,lo)>0]=len(mats)-1
    Vv=[np.column_stack([v,z])]; Ff=[tuple(t) for t in F]; fm=list(fm); base=len(v)
    from scipy.spatial import cKDTree
    kd=cKDTree(v)
    def edge(loop,rings,m):   # rings: list of (outline points, dz) hanging from the loop's own heights
        nonlocal base
        _,id0=kd.query(loop); z0=z[id0]; prev=list(id0); k=len(loop)
        for (q,dz) in rings:
            Vv.append(np.column_stack([q,z0+dz])); cur=list(range(base,base+k)); base+=k
            for i in range(k): j=(i+1)%k; Ff.append((prev[i],cur[i],cur[j],prev[j])); fm.append(m)
            prev=cur
    sm=0
    if sidemat: mats.append(sidemat); sm=len(mats)-1
    R_=[]
    if bev>0:
        for k in range(1,seg+1): a_=pi/2*k/seg; R_.append((lib.inset(out,bev*(1-sin(a_))),-bev*(1-cos(a_))))
    if skirt: R_.append((out,-max(skirt,bev)))
    if R_: edge(top,R_,sm)
    for (b_,k) in HL:
        l=P[b_:b_+k]; hb=min(.0015,bev or .0015); hd=hdepth or skirt
        edge(l[::-1],[(lib.inset(l,-0)[::-1]*0+lib.inset(l,hb)[::-1],-hb),(lib.inset(l,hb)[::-1],-hd)],0)
    Vv=np.concatenate(Vv); W=fr.p(Vv[:,0],Vv[:,1],Vv[:,2]) if fr is not None else Vv
    if warp is not None: W=warp(W)
    return mesh(name,W,Ff,mats,None,fm,smooth,True)
# ---------------------------------------------------------------- hardware
UP=V(0,1,0); FWD=V(1,0,0); PAS=V(0,0,1)
def flat(x,y,z,rot=0):
    """frame lying flat, looking down from the front of the car: local X = driver side (screen right), local Y = rearward, N up"""
    f=Fr(V(x,y,z),V(0,0,-1),V(-1,0,0)); return f.at(0,0,0,rz=rot) if rot else f
def facing(o,n,up=UP):
    n=nrm(n); X=np.cross(up,n); X=nrm(X) if np.linalg.norm(X)>1e-3 else V(0,0,-1); return Fr(o,X,np.cross(n,X))
def hexo(r,k=6,a0=0): return A([(r*cos(a0+2*pi*i/k),r*sin(a0+2*pi*i/k)) for i in range(k)])
def bolt(fr,r=.006,h=.005,mat='zinc',washer=True,hexs=6):
    if washer: lathe('wsh',fr,[(r*.4,.0016),(r*1.38,.0016),(r*1.5,.0008),(r*1.5,0)],mat,16)
    f=fr.at(0,0,.0016 if washer else 0); plate('hx',f,hexo(r*1.12),h,mat,r*.16,1)
def torx(fr,r=.0055,mat='steel'): lathe('tx',fr,[(0,.0012),(r*.42,.0012),(r*.50,.0034),(r*.78,.0032),(r,.0018),(r*1.05,0)],mat,18)
def stud(fr,r=.005,l=.022,mat='zinc'):
    lathe('st',fr,[(0,l),(r*.5,l),(r*.62,l-.001),(r*.62,.004)],mat,10); plate('nut',fr,hexo(r*1.25),.0065,mat,r*.18,1); lathe('nf',fr,[(r*1.1,.0014),(r*1.75,.0012),(r*1.8,0)],mat,16)
def clip(fr,r=.010,mat='pdark'): lathe('clip',fr,[(0,.0018),(r*.34,.0018),(r*.40,.0009),(r*.62,.0009),(r*.70,.0026),(r*.92,.0022),(r,.0006),(r,0)],mat,22)
def band_clamp(c,ax,r,w=.011,mat='steel',screw=None,t=.0008):
    f=facing(c,ax); lathe('bnd',f,[(r,-w/2),(r+t,-w/2+.0004),(r+t*.8,-w*.18),(r+t*.8,w*.18),(r+t,w/2-.0004),(r,w/2)],mat,40)
    a=screw if screw is not None else pi/2; p=f.p((r+.005)*cos(a),(r+.005)*sin(a),0); out=nrm(f.p(cos(a),sin(a),0)-f.o); tg=np.cross(nrm(ax),out); g=Fr(p-out*.005,tg,nrm(ax)); g=g if g.N@out>0 else Fr(p-out*.005,-tg,nrm(ax))
    box('hs',g,.013,w*.95,.0085,mat,.001,.002); e=Fr(p+tg*.0065,out,nrm(ax)); lathe('hw',Fr(p+tg*.0065,out,nrm(np.cross(tg,out))),[(0,.0065),(.0036,.0065),(.0042,.0055),(.0042,0)],mat,8)
def spring_clamp(c,ax,r,w=.010,mat='zinc',a=pi/2):
    f=facing(c,ax); lathe('sb',f,[(r,-w/2),(r+.0011,-w/2),(r+.0011,w/2),(r,w/2)],mat,36)
    for s in(-1,1):
        q=a+s*.16; o=nrm(f.p(cos(q),sin(q),0)-f.o); g=Fr(f.o+o*(r+.006),nrm(ax),o); box('ear',Fr(f.o+o*(r+.006)+np.cross(nrm(ax),o)*-.0006,nrm(ax),o),w*.7,.012,.0012,mat,.0003,.002,back=True)
def hose(name,pts,r,mat='rubhose',n=12,k=8,**kw):
    pts=A(pts); m=max(6,(len(pts)-1)*k); return tube(name,spline(pts,m+1),r,mat,n,**kw)
def corr(name,pts,r,mat='loom',pitch=.0050,depth=.10,n=9):
    """corrugated conduit"""
    P=spline(A(pts),80); L=np.concatenate([[0],np.cumsum(np.linalg.norm(np.diff(P,axis=0),axis=1))]); m=int(L[-1]/pitch)*2+1; s=np.linspace(0,L[-1],m); Q=np.stack([np.interp(s,L,P[:,i]) for i in range(3)],1); return tube(name,Q,np.where(np.arange(m)%2==0,r,r*(1-depth)),mat,n,smooth=30)
def conn(fr,w=.024,h=.018,l=.034,mat='pdark',tab=True,wires=0,wmat=('grey','white','red','green')):
    """electrical connector: N is the direction it plugs in"""
    b=Fr(fr.o,fr.X,fr.Y); plate('cn',b,rrect(w,h,.003,3),l*.62,mat,.0012,1); plate('cc',b.at(0,0,l*.62),rrect(w*1.12,h*1.12,.003,3),l*.38,mat,.0012,1)
    if tab: box('ct',b.at(0,h*.5+.001,l*.30),w*.36,.003,l*.42,mat,.0006,.001)
    for i in range(wires): x=(i-(wires-1)/2)*w*.7/max(1,wires-1); p=b.p(x,0,l*.99); hose('w',[p,p+b.N*.018+b.Y*.002*(i%2),p+b.N*.040-UP*.010+b.X*x*.4],.0011,wmat[i%len(wmat)],5,5)
def emb(path,w,dz=.0012,s=.0006): return (band(path,w),dz,s)
# ---------------------------------------------------------------- lettering: outlines from a real font, extruded or printed
def text_loops(txt,size,font='/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf',sx=1.,track=0.):
    from matplotlib.textpath import TextPath
    from matplotlib.font_manager import FontProperties
    fp=FontProperties(fname=font); out=[]; x=0
    for ch in txt:
        if ch==' ': x+=30*sx+track*100; continue
        tp=TextPath((0,0),ch,size=100,prop=fp); pl=[p for p in tp.to_polygons(closed_only=True) if len(p)>3]; adv=TextPath((0,0),ch+'|',size=100,prop=fp).get_extents().x1-TextPath((0,0),'|',size=100,prop=fp).get_extents().x1
        for p in pl: out.append((p[:-1]*[sx,1]+[x,0]))
        x+=adv*sx+track*100
    k=size/72.; out=[o*k/1. for o in out]; al=np.concatenate(out) if out else np.zeros((1,2)); c=(al.min(0)+al.max(0))/2; return [o-c for o in out]
def text(name,fr,txt,size,h,mat,sx=1.,track=0.,font='/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf'):
    """raised lettering; counters are handled as holes"""
    L=text_loops(txt,size,font,sx,track); ps=[Polygon(l).buffer(0) for l in L]; ps=[p for p in ps if p.area>0]; ps.sort(key=lambda p:-p.area); used=[False]*len(ps)
    for i,p in enumerate(ps):
        if used[i]: continue
        ho=[]
        for j in range(i+1,len(ps)):
            if not used[j] and p.contains(ps[j].representative_point()): ho.append(ps[j]); used[j]=True
        out=ring(p.simplify(size*.004)); hs=[ring(q.simplify(size*.004)) for q in ho]
        relief(name,fr,out,mat,(),hs,None,h,h,min(h*.3,.0003) if h>.0006 else 0,area=1,smooth=30,seg=1,step=1)
# ---------------------------------------------------------------- assemble, subdivide for the light bake, solve light, write
def gather(maxedge=.032,only=None):
    G={}
    for o in OB:
        if only and o['node'] not in only: continue
        G.setdefault('T',[]).append(o['T']); G.setdefault('N',[]).append(o['N']); G.setdefault('UV',[]).append(o['UV']); G.setdefault('mat',[]).append(o['mat']); m=len(o['T']); G.setdefault('node',[]).append(np.full(m,o['node'],object)); G.setdefault('pid',[]).append(np.full(m,o['pid'],object))
    G={k:np.concatenate(v) for k,v in G.items()}
    for it in range(6):    # split long edges the same way on both sides, so no cracks open up
        T=G['T']; e=np.stack([np.linalg.norm(T[:,(k+1)%3]-T[:,k],axis=1) for k in range(3)],1); lim=maxedge if maxedge else 9
        s=np.round(e,6)>lim; n=s.sum(1)
        if not n.any(): break
        keep={k:v[n==0] for k,v in G.items()}; out=[keep]
        for cnt in(1,2,3):
            ix=np.where(n==cnt)[0]
            if not len(ix): continue
            sub={k:v[ix] for k,v in G.items()}; ss=s[ix]
            # rotate so the split pattern is canonical
            roll=np.argmax(ss,1) if cnt==1 else np.array([next(r for r in range(3) if ss[i][r] and ss[i][(r+1)%3]) for i in range(len(ix))]) if cnt==2 else np.zeros(len(ix),int)
            idx=(roll[:,None]+np.arange(3))%3; R=lambda a:np.take_along_axis(a,idx[:,:,None],1)
            def mk(a):
                a=R(a); a0,a1,a2=a[:,0],a[:,1],a[:,2]; m01,m12,m20=(a0+a1)/2,(a1+a2)/2,(a2+a0)/2
                q={1:[(a0,m01,a2),(m01,a1,a2)],2:[(m01,a1,m12),(a0,m01,m12),(a0,m12,a2)],3:[(a0,m01,m20),(m01,a1,m12),(m20,m12,a2),(m01,m12,m20)]}[cnt]; return np.concatenate([np.stack(t,1) for t in q])
            c={'T':mk(sub['T']),'N':mk(sub['N']),'UV':mk(sub['UV'])}; k_=len(c['T'])//len(ix)
            for kk in('mat','node','pid'): c[kk]=np.tile(sub[kk],k_)
            out.append(c)
        G={k:np.concatenate([o[k] for o in out]) for k in G}
    G['N']/=np.linalg.norm(G['N'],axis=2)[:,:,None]+1e-12; return G
HINT={}      # name -> direction its faces should look, or 'in'/'out'
def drape(n0,h,ref=0.):
    """let small parts made since index n0 follow a surface height"""
    for o in OB[n0:]: o['T']=o['T'].copy(); o['T'][...,1]+=h(-o['T'][...,2],-o['T'][...,0])-ref
def orient(extra=None,verbose=False,n=12):
    for o in list(OB):   # a part with broken or empty geometry is reported, never shipped
        ok=np.isfinite(o['T']).all((1,2))&np.isfinite(o['N']).all((1,2))
        if not ok.all(): print('bad geometry in',o['name'],int((~ok).sum())); [o.__setitem__(k,o[k][ok]) for k in('T','N','UV','mat')]
        if not len(o['T']): OB.remove(o) if False else OB.pop(next(i for i,q in enumerate(OB) if q is o))
    """turn every part so its faces point at open space: shoot short bundles from both sides of each part and keep the freer one"""
    from rays import Rays
    T=np.concatenate([o['T'] for o in OB]); own=np.concatenate([np.full(len(o['T']),i) for i,o in enumerate(OB)]); S=T if extra is None else np.concatenate([T,extra]); R=Rays(S); rng=np.random.default_rng(1)
    fn=np.cross(T[:,1]-T[:,0],T[:,2]-T[:,0]); ar=np.linalg.norm(fn,axis=1); fn/=ar[:,None]+1e-18; pick=[]
    st=np.concatenate([[0],np.cumsum([len(o['T']) for o in OB])])
    for i in range(len(OB)): m=st[i+1]-st[i]; k=min(m,40); p=ar[st[i]:st[i+1]]; pick.append(st[i]+rng.choice(m,k,replace=False,p=p/p.sum()) if (p>0).sum()>=k else st[i]+np.arange(m))
    pick=np.concatenate(pick); c=T[pick].mean(1); f=fn[pick]; sc=np.zeros((len(pick),2))
    for s,j in((1,0),(-1,1)):
        for q in range(n):
            d=rng.normal(size=(len(pick),3)); d/=np.linalg.norm(d,axis=1)[:,None]; d=d+f*s*1.02; d/=np.linalg.norm(d,axis=1)[:,None]+1e-12
            r=R.hit(c+f*s*2e-4,d,True); t=np.where(r['geomID']>=0,r['tfar'],3.); sc[:,j]+=np.minimum(t,.6)**.5
    fl=0
    for i,o in enumerate(OB):
        t=o['T']; c0=t.reshape(-1,3).mean(0); vv=np.einsum('ij,ij->i',t[:,0]-c0,np.cross(t[:,1]-c0,t[:,2]-c0)); vs=vv.sum(); q=abs(vs)/(np.abs(vv).sum()+1e-18); h=HINT.get(o['name'])
        if h is not None:
            fnm=np.cross(t[:,1]-t[:,0],t[:,2]-t[:,0]); bad=((fnm@V(h)).sum()<0) if not isinstance(h,str) else (vs<0)==(h=='out')
        elif q>.55: bad=vs<0
        else: bad=None
        if bad is not None:
            if bad: o['T']=o['T'][:,::-1]; o['N']=-o['N'][:,::-1]; o['UV']=o['UV'][:,::-1]; fl+=1
            continue
        m=own[pick]==i; w=ar[pick][m]; a,b=(sc[m]*w[:,None]).sum(0)
        if b>a*1.02:
            o['T']=o['T'][:,::-1]; o['N']=-o['N'][:,::-1]; o['UV']=o['UV'][:,::-1]; fl+=1
    if verbose: print('turned',fl,'of',len(OB))
