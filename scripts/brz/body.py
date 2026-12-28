"""Andre's BRZ exterior: takes the CC BY source mesh apart into working panels and adds the fitted parts.
car space: +x forward, +y up, +z right (passenger). Driver is -z. Metres."""
import bpy, sys, json
bpy.ops.wm.read_factory_settings(use_empty=True)
from lib import *
import lib
from grow import P as SP, f as SF, mi, g, names, lab, T, SN, FN, FA, FC, adj, grow
from mathutils import Vector
from mathutils.bvhtree import BVHTree
M=material
for n,c,m_,r in [('gb_paint',(.80,.81,.82),.1,.25),('gb_glass',(.02,.03,.04),0,.05),('gb_windshield',(.02,.03,.04),0,.05),('gb_tire',(.02,.02,.02),0,.9),('gb_rim',(.09,.095,.10),.8,.3),('gb_caliper',(.3,.31,.33),.6,.45),('gb_disc',(.55,.55,.57),.9,.4),('gb_trim',(.012,.012,.013),.1,.4),('gb_light_grey',(.03,.03,.033),0,.8),('gb_metal',(.6,.61,.63),1,.2),
  ('gb_lamp',(.7,.72,.75),.9,.12),('gb_drl',(.8,.82,.85),.1,.3),('gb_lampdark',(.02,.02,.022),.2,.35),('gb_lens',(.9,.92,.95),0,.02),('gb_taillight',(.35,0,.01),.1,.1),('gb_taildark',(.03,.01,.012),.2,.2),('gb_amber',(.8,.18,.01),0,.25),('gb_turnL',(.8,.35,.05),.2,.2),('gb_turnR',(.8,.35,.05),.2,.2),('gb_tail',(.5,0,.01),0,.2),('gb_smoke',(.1,.1,.11),0,.05),('gb_badge',(.02,.09,.35),.3,.2),('gb_reverse',(.7,.7,.7),0,.2),('gb_brake',(.45,0,.01),0,.2),
  ('gb_carbon',(.02,.02,.022),0,.3),('gb_steel',(.62,.61,.59),1,.22),('gb_tip',(.7,.7,.7),1,.1),('gb_jamb',(.78,.79,.80),.1,.35),('gb_seal',(.010,.010,.011),0,.85),('gb_plate',(.55,.56,.57),1,.35),('gb_mirror',(.8,.82,.85),1,.02),('gb_under',(.018,.018,.02),0,.85),('gb_lining',(.02,.02,.022),0,.95)]: M(n,c,m_,r)
lib.TILE.update(gb_carbon=.024)
NODES={}; CUR=[None]
def node(name,pivot=None,parent=None):
    e=bpy.data.objects.new(name,None); bpy.context.collection.objects.link(e)
    if pivot is not None: e.location=(pivot[0],-pivot[2],pivot[1])
    if parent: e.parent=NODES[parent]; e.matrix_parent_inverse=NODES[parent].matrix_world.inverted() if False else __import__('mathutils').Matrix.Identity(4); pp=PIV.get(parent); e.location=(pivot[0]-pp[0],-(pivot[2]-pp[2]),pivot[1]-pp[1])
    NODES[name]=e; PIV[name]=pivot if pivot is not None else (0,0,0); return e
PIV={}
OWN={}      # object -> node
def own(n0,nd):
    for o in OBJ[n0:]: OWN[o]=nd
def src(ix,mat,nd,rev=False):
    """copy source triangles, keeping the author's normals"""
    ix=np.asarray(ix)
    if len(ix)==0: return
    v=T[ix].reshape(-1,3); n=SN[ix].reshape(-1,3); q=np.round(np.concatenate([v*1e5,n*200],1)).astype(np.int64); _,i,inv=np.unique(q,axis=0,return_index=True,return_inverse=True); inv=inv.ravel().reshape(-1,3); ok=(inv[:,0]!=inv[:,1])&(inv[:,1]!=inv[:,2])&(inv[:,0]!=inv[:,2]); inv=inv[ok]
    me=bpy.data.meshes.new('src'); vb=to_b(v[i]); me.from_pydata(vb.tolist(),[],inv.tolist()); me.materials.append(MATS[mat]); me.polygons.foreach_set('use_smooth',np.ones(len(me.polygons),bool)); nb=to_b(n[i]); nb/=np.linalg.norm(nb,axis=1)[:,None]+1e-9; me.normals_split_custom_set_from_vertices(nb.tolist())
    uvl=me.uv_layers.new(name='UVMap'); co=v[i]; t=lib.TILE.get(mat,1.); li=np.zeros(len(me.loops),np.int64); me.loops.foreach_get('vertex_index',li); fn=np.repeat(np.abs(FN[ix][ok]),3,0); k=fn.argmax(1); a=np.array([2,2,0])[k]; b=np.array([1,0,1])[k]; uvl.data.foreach_set('uv',np.stack([co[li,a]/t,co[li,b]/t],1).ravel())
    o=bpy.data.objects.new(mat,me); bpy.context.collection.objects.link(o); OBJ.append(o); OWN[o]=nd; return o
C=lambda k:np.where(lab==k)[0]
nl=lab.max()+1; order=np.argsort(lab,kind='stable'); st=np.searchsorted(lab[order],np.arange(nl+1)); BB=[]; CM=[]
for k in range(nl): ix=order[st[k]:st[k+1]]; t=T[ix].reshape(-1,3); BB.append((t.min(0),t.max(0))); CM.append(names[mi[ix[0]]])
def near(c,mats): ix=np.where(np.isin(mi,[names.index(x) for x in mats]))[0]; return lab[ix[np.argmin(((FC[ix]-np.array(c))**2).sum(1))]]
used=np.zeros(nl,bool)
def take(k): used[k]=True; return C(k)
bvh=lambda ix:BVHTree.FromPolygons([Vector(p) for p in T[ix].reshape(-1,3)],[(3*i,3*i+1,3*i+2) for i in range(len(ix))])
def hit(t,o,d,dist=3):
    h=t.ray_cast(Vector(o),Vector(d),dist); return None if h[0] is None else V(h[0])
for n in('body',): node(n)
# ------------------------------------------------------------------ doors
HX,HZ=.627,.812; DOOR={}
belt={}
def beltline(sg):
    p=(-.3,1.05,.70*sg); 
    if sg>0: pane=take(near(p,['gb_glass'])); sur=take(near((-.75,1.0,.72),['gb_glass'])); q=grow(sur,(-.75,1.0,.72),12)
    else: sur=take(near(p,['gb_glass'])); A_=adj(sur); pane=grow(sur,(-.2,1.0,-.71),12,A_); q=grow(sur,(-.75,1.0,-.70),12,A_)
    rest=np.setdiff1d(sur,np.concatenate([pane,q])); return pane,q,rest
def loops(ix):
    from collections import Counter,defaultdict
    e=Counter()
    for a,b,c in g[ix]:
        for u,v in((a,b),(b,c),(c,a)): e[(min(u,v),max(u,v))]+=1
    pos={}
    for t,tr in zip(ix,g[ix]):
        for k in range(3): pos[tr[k]]=T[t][k]
    nb=defaultdict(list)
    for (u,v),c in e.items():
        if c==1: nb[u].append(v); nb[v].append(u)
    out=[]; seen=set()
    for s in list(nb):
        if s in seen: continue
        L=[s]; seen.add(s); cur=s
        while True:
            nx=[w for w in nb[cur] if w not in seen]
            if not nx: break
            cur=nx[0]; seen.add(cur); L.append(cur)
        out.append(A([pos[i] for i in L]))
    return sorted(out,key=len)[::-1]
def resample(L,n,closed=True):
    L=A(L); Q=np.concatenate([L,L[:1]]) if closed else L; s=np.concatenate([[0],np.cumsum(np.linalg.norm(np.diff(Q,axis=0),axis=1))]); u=np.linspace(0,s[-1],n,endpoint=not closed); return np.stack([np.interp(u,s,Q[:,k]) for k in range(3)],1)
LOOP={}
for sg,S in((1,'R'),(-1,'L')):
    nd='door_'+S; node(nd,(HX,.50,sg*HZ)); 
    skin=take(near((0,.6,.86*sg),['gb_paint'])); src(skin,'gb_paint',nd)
    pane,qg,rest=beltline(sg); node('glass_'+S,(0,1.0,sg*.70),nd); src(pane,'gb_glass','glass_'+S); src(qg,'gb_glass','body')
    gx=T[pane].reshape(-1,3); lo=lambda x:float(np.interp(x,(-.63,-.30,.0,.25,.45,.66),(.9135,.9075,.9000,.8935,.8885,.884)))
    dr=(FC[rest][:,1]<np.array([lo(x) for x in FC[rest][:,0]])+.010)&(FC[rest][:,0]>-.642); src(rest[dr],'gb_trim',nd); src(rest[~dr],'gb_trim','body')
    # sail glass, divider, belt strip, mirror, handle
    k=near((.35,.92,.73*sg),['gb_glass']); src(take(k),'gb_glass',nd); k=near((.25,1.0,.71*sg),['gb_glass']); src(take(k),'gb_trim',nd)
    for k in range(nl):
        if used[k]: continue
        a,b=BB[k]; c=(a+b)/2
        if c[2]*sg<0: continue
        z0=min(abs(a[2]),abs(b[2])); m=CM[k]
        if .05<c[0]<.42 and c[1]>.80 and c[1]<1.03 and max(abs(a[2]),abs(b[2]))>.80 and z0>.68: # mirror
            n_=len(C(k)); src(take(k),{'gb_paint':'gb_paint','gb_light_grey':'gb_mirror'}.get(m,'gb_trim'),nd); continue
        if -.60<c[0]<-.30 and .70<c[1]<.80 and z0>.82: DOOR.setdefault(S,[]).append(k)
    hb=A([BB[k] for k in DOOR[S]]); fr_x=hb[:,1,0].max(); node('handle_'+S,(fr_x,.735,sg*.868),nd)
    for k in DOOR[S]: src(take(k),'gb_paint' if CM[k]=='gb_paint' else 'gb_trim','handle_'+S)
    L=loops(skin)[0]; LOOP[S]=resample(L,170); print(nd,'skin loop',len(L),LOOP[S].min(0).round(3),LOOP[S].max(0).round(3),'handle comps',len(DOOR[S]))
def side_loop(S,sg):
    """door outline in side view, ordered; returns pts, outward normals (x,y)"""
    L=LOOP[S]; q=L[:,:2]; ar=(q[:,0]*np.roll(q[:,1],-1)-np.roll(q[:,0],-1)*q[:,1]).sum()
    if ar<0: L=L[::-1]; q=L[:,:2]
    # smooth and measure
    t=np.roll(q,-2,0)-np.roll(q,2,0); t/=np.linalg.norm(t,axis=1)[:,None]+1e-9; n=np.stack([t[:,1],-t[:,0]],1)
    for _ in range(3): n=(np.roll(n,1,0)+n*2+np.roll(n,-1,0))/4
    n/=np.linalg.norm(n,axis=1)[:,None]; return L,n
def ring_sweep(name,L,n,prof,mat,sg,sel=None,rev=False,smooth=35):
    """prof: list of (outward offset, inward depth), each scalar or per-point array"""
    N=len(L); rows=[]
    for off,dep in prof:
        off=np.broadcast_to(off,(N,)); dep=np.broadcast_to(dep,(N,)); rows.append(np.stack([L[:,0]+n[:,0]*off,L[:,1]+n[:,1]*off,L[:,2]-sg*dep],1))
    P=A(rows); 
    if sel is not None: # open run
        i=np.where(sel)[0]; brk=np.where(np.diff(i)>1)[0]; i=np.concatenate([i[brk[0]+1:],i[:brk[0]+1]]) if len(brk) else i; P=P[:,i]; return grid(name,P,mat,rev=rev,smooth=smooth)
    return grid(name,P,mat,cv=True,rev=rev,smooth=smooth)
for sg,S in((1,'R'),(-1,'L')):
    L,n=side_loop(S,sg); nd='door_'+S; top=n[:,1]>.80; S1=lambda a,b,x:(lambda t:t*t*(3-2*t))(np.clip((np.asarray(x,float)-a)/(b-a),0,1))
    front=S1(.45,.85,n[:,0])*S1(.845,.775,L[:,1]); low=~(top&(L[:,1]>.86))
    zin=np.maximum(np.abs(L[:,2]),.0)   # skin z per point
    d2=lambda z:np.maximum(.012,zin-z)
    # door shell edge: hem, step, edge wall, inner flange up to the trim panel
    n0=len(OBJ); rv=sg>0
    ring_sweep('hem',L,n,[(0,0),(-.0008,.0016),(-.0030,.0022),(-.0032,.0110)],'gb_paint',sg,rev=rv,smooth=60)
    ring_sweep('edge',L,n,[(-.0032,.0110),(-.0180,.0125),(-.0200,.0150),(-.0215,d2(.800)),(-.0250,d2(.795)),(-.0330,d2(.788)),(-.0360,d2(.782)),(-.0375,d2(.744)),(-.055,d2(.740)),(-.11,d2(.744))],'gb_jamb',sg,sel=low,rev=rv,smooth=40)
    ring_sweep('dseal',L,n,[(-.0285+.0035*cos(a),d2(.7905)-.0035-.0035*sin(a)) for a in np.linspace(0,2*pi,9)],'gb_seal',sg,sel=low,rev=rv,smooth=80)
    # latch plate on the rear edge, hinges and check strap at the front
    i=np.argmin((L[:,1]-.60)**2+(L[:,0]+.66)**2); e=L[i]+V(-n[i][0]*.0212,-n[i][1]*.0212,0)*1.0; N_=V(n[i][0],n[i][1],0); f=Fr(V(e[0],e[1],sg*.827),V(0,0,1),nrm(np.cross(N_,V(0,0,1)))); f=f if f.N@N_>0 else Fr(f.o,V(0,0,-1),f.Y)
    box('latch',f,.052,.086,.0022,'gb_plate',.0008,.008); box('latch_s',f.at(-.004*sg*f.X[2]*0,0,.0022),.034,.013,.0006,'gb_seal',.0001,.003); 
    for q in((.017,.030),(-.017,.030),(0,-.032)): lathe('scr',f.at(q[0],q[1],.0022),[(0,.0018),(.0035,.0016),(.0048,.0004)],'gb_plate',12)
    own(n0,nd)
    # ---- body side: jamb with a pocket at the front where the skin tucks behind the fender
    n0=len(OBJ); rvj=not rv
    def pr(o,z): return (o,d2(z))
    ring_sweep('jamb',L,n,[(.0042,.0005),(.0046,.0040),(.0046+.040*front,.0050+.004*front),(.0050+.046*front,.012+.010*front),(-.0090*(1-front)+.050*front,.0195+.02*front),(-.0100*(1-front)+.050*front,d2(.803)-.004),(-.0100,d2(.796)),(-.0140,d2(.786)),(-.0150,d2(.752)),(-.0210,d2(.745)),(-.0220,d2(.712))],'gb_jamb',sg,sel=low,rev=rvj,smooth=40)
    ring_sweep('jseal',L,n,[(-.0215+.0060*cos(a),d2(.7415)-.0065*sin(a)) for a in np.linspace(0,2*pi,10)],'gb_seal',sg,sel=low,rev=rvj,smooth=80)
    # striker
    e=L[i]+V(n[i][0],n[i][1],0)*-.0100; f=Fr(V(e[0],e[1],sg*.827),V(0,0,1),nrm(np.cross(-N_,V(0,0,1)))); f=f if f.N@N_<0 else Fr(f.o,V(0,0,-1),f.Y); box('stk',f,.040,.060,.003,'gb_plate',.001,.006); c_=spline([f.p(.0,.014,.002),f.p(.0,.014,.018),f.p(.0,.008,.024),f.p(.0,-.008,.024),f.p(.0,-.014,.018),f.p(.0,-.014,.002)],20); tube('stk_u',c_,.0042,'gb_plate',10)
    # hinges: body leaf fixed, knuckle on the axis
    for y in(.375,.700):
        ax=V(HX,y,sg*HZ); lathe('hk',Fr(ax-V(0,.030,0),V(1,0,0),V(0,0,-1)),[(0,0),(.0088,0),(.0088,.060),(0,.060)],'gb_jamb',16); box('hl',Fr(ax+V(.030,0,-sg*.004),V(0,0,1),V(0,1,0)),.030,.052,.004,'gb_jamb',.001,.004,back=True); box('hl2',Fr(ax+V(.012,0,-sg*.006),V(1,0,0),V(0,1,0)),.040,.050,.004,'gb_jamb',.001,.004,back=True)
    own(n0,'body'); n0=len(OBJ)
    for y in(.375,.700): ax=V(HX,y,sg*HZ); box('hd',Fr(ax+V(-.022,0,-sg*.010),V(1,0,0),V(0,1,0)),.044,.046,.005,'gb_jamb',.001,.004,back=True)
    tube('check',[V(HX-.06,.535,sg*.780),V(HX+.030,.535,sg*.785)],.006,'gb_plate',8)
    own(n0,nd)
# ------------------------------------------------------------------ boot lid
lidc=take(near((-1.85,.98,0),['gb_paint'])); Al=adj(lidc); ra=grow(lidc,(-1.75,.99,0),22,Al)
hx=[]  # side seam of the lid (x,|z|), read off the forward panel, continued aft
v=T[ra].reshape(-1,3); print('lid fwd',v.min(0),v.max(0))
def inlid(c): 
    x,y,z=c; zz=abs(z); lim=float(np.interp(x,(-2.05,-1.86,-1.77,-1.70,-1.64,-1.56,-1.50),(.60,.606,.607,.606,.602,.590,.560))); gl=-1.491-.0*zz
    fx=-1.493 if zz>.5 else -1.3; return zz<lim and x<fx and y>.84
lid=A([t for t in lidc if inlid(FC[t])]); rest=np.setdiff1d(lidc,lid)
node('trunk',(-1.500,.985,0)); src(lid,'gb_paint','trunk'); src(rest,'gb_paint','body')
LIDT=bvh(lid)
for k in range(nl):
    if used[k]: continue
    a,b=BB[k]; c=(a+b)/2
    if b[0]<-1.88 and a[0]<-1.98 and a[1]>.645 and abs(c[2])<.40 and b[1]<1 and max(abs(a[2]),abs(b[2]))<.48:
        m=CM[k]; n_=len(C(k)); 
        mat={'gb_paint':'gb_paint','gb_trim':'gb_trim','gb_metal':'gb_metal','gb_taillight':'gb_brake','gb_lamp':'gb_metal','gb_light_grey':'gb_light_grey'}[m]
        if m in('gb_paint','gb_lamp') and .75<c[1]<.83 and b[2]-a[2]<.13: mat='gb_badge' if m=='gb_paint' else 'gb_metal'
        if c[1]>.93 and m=='gb_lamp': mat='gb_trim'
        src(take(k),mat,'trunk')
n0=len(OBJ); zs=np.linspace(-.40,.40,9); grid('lid_liner',A([[V(-1.60,.945,z),V(-1.80,.925,z),V(-1.965+.9*z*z,.90,z),V(-1.955+.9*z*z,.70,z)] for z in zs]),'gb_under',smooth=40); own(n0,'trunk')
n0=len(OBJ); grid('bay',A([[V(-1.52,.93,z),V(-1.54,.62,z),V(-1.84,.60,z),V(-1.86,.66,z)] for z in np.linspace(-.40,.40,6)]),'gb_under',smooth=30); own(n0,'body')
# ------------------------------------------------------------------ rear lower, underside, exhaust
drop=[near(c,['gb_trim']) for c in((-2.05,.26,.17),(-2.05,.26,-.17),(-2.02,.26,.31),(-2.02,.26,-.31),(-1.95,.30,.448),(-1.95,.30,-.448),(-1.9,.29,.392),(-1.9,.29,-.392),(-1.75,.24,.37),(-1.75,.24,-.37),(-1.67,.23,0),(-1.29,.17,.36),(-1.29,.17,-.36))]
for k in set(drop): used[k]=True
for k in range(nl):
    if not used[k] and CM[k]=='gb_trim' and BB[k][0][0]>-1.34 and BB[k][1][0]<-1.24 and BB[k][1][1]<.24: used[k]=True
dfc=take(near((-2.0,.45,.7),['gb_trim'])) if False else take(near((-2.12,.38,.25),['gb_trim'])); node('diffuser')
und=take(near((0,.17,.3),['gb_trim'])); c=FC[und]; cut=(c[:,0]<-1.35)&(np.abs(c[:,2])<.72)&(np.abs(FN[und][:,1])>.8)&(c[:,1]<.45)|((c[:,0]<-1.7)&(c[:,1]<.40)&(np.abs(c[:,2])<.60)); src(und[~cut],'gb_under','body')
src(dfc,'gb_carbon','diffuser')
BUMP0=bvh(np.where((lab==near((2.0,.45,.7),['gb_paint'])))[0])
# ------------------------------------------------------------------ lamps and everything else
def bybb(a,b,tol=.012):
    er=[(np.abs(np.concatenate([BB[k][0]-a,BB[k][1]-b])).max(),k) for k in range(nl) if not used[k]]; e_,k=min(er)
    if e_>tol: print('no comp',a,b); return None
    return k
for sg in(1,-1):
    q=lambda a,b:(V(a[0],a[1],a[2] if sg<0 else -b[2]),V(b[0],b[1],b[2] if sg<0 else -a[2]))
    for a,b,m in(((1.527,.569,-.766),(1.946,.762,-.44),'gb_lens'),((1.523,.568,-.766),(1.948,.762,-.437),'gb_lampdark'),((1.532,.67,-.755),(1.81,.752,-.518),'gb_drl'),((1.563,.584,-.749),(1.917,.724,-.47),'gb_lampdark'),((1.592,.622,-.707),(1.69,.699,-.587),'gb_lampdark'),((1.68,.612,-.582),(1.783,.663,-.493),'gb_lampdark'),((1.66,.57,-.721),(1.88,.652,-.469),'gb_drl'),((1.695,.579,-.721),(1.915,.636,-.469),'gb_drl'),((1.798,.623,-.512),(1.885,.677,-.462),'turn'),((-1.989,.733,-.711),(-1.722,.87,-.414),'gb_lampdark'),((-1.963,.741,-.703),(-1.768,.865,-.441),'gb_tail'),((-1.958,.743,-.699),(-1.768,.862,-.445),'gb_tail'),((-1.957,.751,-.639),(-1.842,.807,-.44),'gb_lampdark'),((-1.956,.755,-.637),(-1.848,.804,-.444),'gb_brake'),((-1.951,.782,-.614),(-1.844,.847,-.43),'gb_smoke'),((-1.95,.783,-.614),(-1.777,.847,-.431),'gb_lampdark'),((-1.858,.778,-.679),(-1.791,.851,-.608),'gb_brake'),((-1.854,.778,-.68),(-1.777,.851,-.605),'gb_lampdark'),((-1.779,.789,-.746),(-1.64,.864,-.711),'gb_tail'),((-1.78,.795,-.748),(-1.64,.864,-.709),'gb_lampdark'),((1.543,.381,-.866),(1.634,.534,-.848),'gb_trim'),((1.545,.382,-.865),(1.633,.532,-.849),'gb_amber')):
        k=bybb(*q(a,b)); 
        if k is not None:
            if a[0]==1.543 or a[0]==1.545:
                take(k)
                if a[0]==1.545: # amber side marker, laid onto the bumper skin beside the arch
                    n0=len(OBJ)
                    for y0,y1 in((.384,.455),(.459,.530)):
                        P=[[None]*9 for _ in range(9)]
                        for i in range(9):
                            for j in range(9):
                                y=y0+(y1-y0)*i/8; xe=next((x_ for x_ in np.arange(1.53,1.62,.002) if (lambda q:q is not None and abs(q[2])>.845)(hit(BUMP0,V(x_,y,sg*1.2),V(0,0,-sg),.8))),1.56)+.007; x=xe+(.070-.020*((y-.384)/.146))*j/8; h=hit(BUMP0,V(x,y,sg*1.2),V(0,0,-sg),.8); P[i][j]=(h if h is not None else V(x,y,sg*.862))+V(0,0,sg*(.0032 if 0<i<8 and 0<j<8 else -.0010))
                        grid('marker',A(P),'gb_amber',rev=sg<0,smooth=60)
                    own(n0,'body')
                continue
            m={'turn':'gb_turnR' if sg>0 else 'gb_turnL'}.get(m,m); o=src(take(k),m,'body')
            if False:
                h=hit(BUMP0,V(1.588,.457,sg*1.2),V(0,0,-sg),.8); dz=(abs(h[2])+(.0035 if a[0]==1.545 else .0015)-max(abs(BB[k][0][2]),abs(BB[k][1][2]))); print('marker',dz); vv=o.data.vertices
                for q_ in vv: q_.co.y-=sg*dz
for o in [o for o in OBJ if o.name.startswith('gb_amber') or OWN.get(o)=='body']:
    pass
print('tail lamp pieces'); 
SKIP=0; KEEPGREY=[]
# the hood opens on its real hinge line at the rear corners (engine bay: /home/claude/eng)
node('hood',(.700,.866,0)); src(take(near((1.4,.86,0),['gb_paint'])),'gb_paint','hood')
for k in range(nl):      # arch liners that cut into the tyre shoulder in the source are eased back to clear it
    if used[k] or CM[k] not in('gb_trim','gb_light_grey'): continue
    for ax in(1.3125,-1.2625):
        ix=C(k); t=T[ix]; dx,dy=t[...,0]-ax,t[...,1]-.3145; r=np.hypot(dx,dy); w=(r<.356)&(r>.25)&(np.abs(t[...,2])>.55)
        if w.any() and r.max()<.60 and r.min()>.28: f=np.where(w,.356/np.maximum(r,1e-6),1.); t=t.copy(); t[...,0]=ax+dx*f; t[...,1]=.3145+dy*f; T[ix]=t; print('liner eased',CM[k],len(ix),round(float(r.min()),3))
for k in range(nl):
    if used[k]: continue
    a,b=BB[k]; c=(a+b)/2; m=CM[k]; n_=st[k+1]-st[k]; used[k]=True
    if m not in('gb_paint','gb_glass') and abs(c[2])>.55 and min(abs(c[0]-1.3125),abs(c[0]+1.2625))<.36:   # stray slivers of the tyre shoulder carry other materials in the source
        ax=1.3125 if c[0]>0 else -1.2625; r_=np.hypot(T[C(k)][:,:,0]-ax,T[C(k)][:,:,1]-.3145)
        if r_.max()<.352 and r_.min()>.262: src(C(k),'gb_tire','body'); print('tyre sliver',m,n_); continue
    if m in('gb_light_grey','gb_lamp'):
        if c[0]>1.45 and c[1]>.55: src(C(k),'gb_lamp' if m=='gb_lamp' else 'gb_lampdark','body'); continue
        if c[0]<-1.55 and c[1]>.70 and abs(c[2])>.40: src(C(k),('gb_turnR' if c[2]>0 else 'gb_turnL') if .80<a[1]<.82 and b[1]-a[1]<.03 and c[0]<-1.82 else 'gb_lampdark','body'); continue   # tail lamp internals
        if c[0]<-1.98 and c[1]<.36: src(C(k),{True:'gb_reverse',False:'gb_light_grey'}[m=='gb_lamp'],'body'); continue
        if b[2]-a[2]>.9 and a[1]>.95: src(C(k),'gb_light_grey','body'); continue      # rear screen heater lines
        if n_>8000: src(C(k),'gb_lining','body'); LINING=C(k); continue
        if b[1]<.18 and b[2]-a[2]>1: src(C(k),'gb_under','body'); continue
        if abs(c[2])>.79 or c[0]<-1.4 or c[0]>1.0 or c[1]>1.225 and c[0]<-.6: src(C(k),'gb_light_grey','body'); continue
        if (b-a)[1]>.65 and (b-a)[0]>2: continue
        if a[1]>.85 and (b-a)[0]>1.4: src(C(k),'gb_trim','body'); continue   # left window surround half
        SKIP+=n_; continue                                              # stock low-poly interior: replaced by the new cabin
    if m=='gb_glass':
        big=(b-a)[1]>.2 and (b-a)[0]>.5; src(C(k),('gb_windshield' if c[0]>0 else 'gb_glass') if big and n_<2600 else 'gb_trim','body'); continue
    if m=='gb_taillight': src(C(k),'gb_taillight','body'); continue
    if m=='gb_paint' and abs(c[2])<.02 and c[0]>2.0 and n_<2500 and b[2]-a[2]<.14: src(C(k),'gb_badge','body'); continue
    if m in('gb_tire','gb_rim'):
        ax=1.3125 if c[0]>0 else -1.2625; r_=np.hypot(T[C(k)][:,:,0]-ax,T[C(k)][:,:,1]-.3145).max(); m='gb_tire' if r_>.262 else 'gb_rim'
    src(C(k),m,'body')
print('interior triangles dropped',SKIP)
# ------------------------------------------------------------------ carbon parts
BUMP=bvh(np.where((lab==near((2.0,.45,.7),['gb_paint']))|(lab==near((2.1,.21,0),['gb_trim'])))[0]); ROCK=bvh(np.where(np.isin(lab,[near((0,.2,.86),['gb_paint']),near((0,.2,-.86),['gb_paint'])]))[0])
def carbon_loft(name,rows,mat='gb_carbon',caps=True,smooth=48,uvs=None):
    P=A(rows); o=grid(name,P,mat,cv=True,smooth=smooth); m=P.shape[1]
    vol=0; ctr=P.mean((0,1)); 
    # outward orientation check
    fv=[(P[i,j]-ctr)@np.cross(P[min(i+1,len(P)-1),j]-P[i,j],P[i,(j+1)%m]-P[i,j]) for i in range(0,len(P)-1,3) for j in range(m)]
    if sum(fv)<0: o.data.flip_normals()
    if caps:
        for k in(0,-1): 
            pt=P[k]; nn=np.cross(pt[m//3]-pt[0],pt[2*m//3]-pt[0]); out=pt.mean(0)-P[1 if k==0 else -2].mean(0); 
            from mathutils.geometry import tessellate_polygon
            X=nrm(pt[m//2]-pt[0]); N0=nrm(out); Y=nrm(np.cross(N0,X)); X=np.cross(Y,N0); fl=[Vector(((p-pt[0])@X,(p-pt[0])@Y,0)) for p in pt]; tr=tessellate_polygon([fl]); F=[]
            for t in tr:
                a,b,c=[pt[i] for i in t]; F.append(tuple(t) if np.cross(b-a,c-a)@out>0 else tuple(t[::-1]))
            mesh(name+'_cap',pt,F,mat,[(f.x,f.y) for f in fl],None,180)
    return o
def rpc(pts,r,seg=2):
    # like rpoly but every corner always gives seg+1 points, so sections loft cleanly
    pts=A(pts); n=len(pts); out=[]
    for i in range(n):
        p,a,b=pts[i],nrm(pts[i-1]-pts[i]),nrm(pts[(i+1)%n]-pts[i]); ang=math.acos(np.clip(a@b,-1,1)); ri=r[i]
        if ang>pi-.03: out+=[p-b*1e-5*(seg/2-k) for k in range(seg+1)]; continue
        d=min(ri/tan(ang/2),.45*np.linalg.norm(pts[i-1]-p),.45*np.linalg.norm(pts[(i+1)%n]-p)); ri=d*tan(ang/2); c=p+nrm(a+b)*ri/sin(ang/2); q0,q1=p+a*d-c,p+b*d-c; a0,a1=math.atan2(q0[1],q0[0]),math.atan2(q1[1],q1[0]); da=(a1-a0+pi)%(2*pi)-pi
        for k in range(seg+1): t=a0+da*k/seg; out.append(c+ri*A((cos(t),sin(t))))
    return A(out)
# ---- front splitter: contour of the lower bumper, stepped forward, corners turned up beside the arches
n0=len(OBJ); node('splitter')
cz=A([0,.12,.24,.33,.42,.50,.56,.62,.68,.74,.79,.825,.848,.858]); cx=A([2.121,2.117,2.105,2.088,2.062,2.026,1.996,1.958,1.910,1.852,1.793,1.735,1.680,1.632])
half=spline(np.stack([cx,cz],1),60); pl=np.concatenate([half[::-1]*[1,-1],half[1:]]); pl=resample(np.c_[pl,np.zeros(len(pl))],121,False)[:,:2]; tt=np.gradient(pl,axis=0); tt/=np.linalg.norm(tt,axis=1)[:,None]; nn=np.stack([tt[:,1],-tt[:,0]],1); nn*=np.sign(nn[len(nn)//2,0]); rows=[]
D1=[]
for pas in(0,1):
  if pas:
    q=A(D1); w_=np.array([1,2,3,2,1])/9; q=np.maximum(q,np.stack([np.convolve(np.pad(q[:,k],2,'edge'),w_,'valid') for k in range(3)],1)); q=np.stack([np.convolve(np.pad(q[:,k],2,'edge'),w_,'valid') for k in range(3)],1)
  for i_,((x,z),(nx,nz)) in enumerate(zip(pl,nn)):
    az=abs(z); u=float(np.clip((az-.40)/.458,0,1)); O=V(x,0,z); D=V(nx,0,nz)
    def wall(y,dflt=0.):
        h=hit(BUMP,O+D*.12+V(0,y,0),-D,.30); return dflt if h is None else float((h-O)@D)
    yr=.188+.040*S1(.25,.80,u)+.010*S1(.86,1,u); W=[wall(y,-.03) for y in np.linspace(.168,yr-.002,9)]; d1=max(max(W[:4]),-.03); d2_=max(W[-1],d1-.030); mid=max([w-(d1+(d2_-d1)*i/8) for i,w in enumerate(W)]+[0]); d1+=mid; d2_+=mid; D1.append((d1,d2_,yr))
    if not pas: continue
    d1,d2_,yr=q[i_][0]+.0015,q[i_][1]+.0015,q[i_][2]
    lead=float(lerpk(u,(0,.3,.7,1),(.036,.034,.030,.024))); e=max(d1,0)+lead if u<.02 else max(d1,-.005)+lead; lift=.018*S1(.55,1.,u); th=.0125
    sec=[(-.10,.142),(e-.004,.1375+lift*.5),(e,.1420+lift*.6),(e-.0015,.1375+th+lift),(d1+.012,.1375+th+.0065+lift*.9),(d1+.0075,.170),(d2_+.0065,yr-.002),(d2_+.0035,yr),(d2_+.0005,yr-.003),(d1+.0015,.166),(d1-.004,.160),(-.10,.158)]
    s=rpc(sec,[.001,.003,.003,.003,.007,.006,.0012,.0012,.0012,.003,.003,.001],2); rows.append([O+D*a+V(0,b,0) for a,b in s])
carbon_loft('splitter',rows)
for sg in(-1,1): # small end fences ahead of the wheels
    P=[]; 
    for u in np.linspace(0,1,9):
        k=60+sg*int(round(58-20*u)); (x,z),(nx,nz)=pl[k],nn[k]; O=V(x,0,z); D=V(nx,0,nz); d1=.018; h=.052*(1-u)**.8+.004; b=.160+.012*(1-u); sec=rpc([(d1,b),(d1+.0055,b),(d1+.0095,b+h),(d1+.0045,b+h)],[.0005,.001,.002,.002],2); P.append([O+D*a+V(0,y,0) for a,y in sec])
    carbon_loft('fence',P)
own(n0,'splitter')
# ---- side skirts
for sg,S in((1,'R'),(-1,'L')):
    n0=len(OBJ); node('skirt_'+S); rows=[]
    xs=np.concatenate([np.linspace(.905,.76,10),np.linspace(.74,-.72,40),np.linspace(-.74,-.885,10)])
    for x in xs:
        f_=S1(.72,.90,x); r_=S1(-.72,-.88,x)
        def rk(y,x=x,df=.84):
            h=hit(ROCK,V(np.clip(x,-.87,.86),y,sg*1.2),V(0,0,-sg),.6); z=abs(h[2]) if h is not None else df; return z if z>.80 else df
        yt=.200+.026*r_+.030*f_; z1=rk(yt); z2=rk(.186); z3=max(rk(.174,df=.838),.836); tip=max(z1,z2,z3)+.0165+.006*r_+.004*f_; ylow=.134+.004*f_
        sec=[(z1+.0010,yt-.004),(z1+.0038,yt),(z1+.0068,yt-.003),(z2+.0100,.182),(tip-.004,.157+.004*r_),(tip,.1475),(tip-.001,ylow+.002),(tip-.006,ylow),(.795,ylow+.003),(.795,.160),(z3-.004,.1625),(z2+.0012,.180)]
        s=rpc(sec,[.0008,.0012,.0014,.010,.003,.002,.002,.002,.001,.001,.002,.002],2); rows.append([V(x,y,sg*z) for z,y in s])
    carbon_loft('skirt',rows); own(n0,'skirt_'+S)
# ---- diffuser strakes and kicked-up channel floor (the bumper insert itself is re-skinned in carbon)
n0=len(OBJ); DIFT=bvh(dfc)
for z in(-.335,-.225,-.112,.112,.225,.335):
    k=1-.25*(abs(z)>.3); pf=rpoly([(-1.845,.196),(-1.845,.225),(-2.00,.300),(-2.088+.10*z*z,.300),(-2.146+.22*z*z,.262),(-2.150+.22*z*z,.236),(-2.090,.176+.010*(1-k)),(-1.98,.158+.012*(1-k)),(-1.90,.166)],[.004,.004,.02,.004,.010,.006,.03,.03,.02],4); f=Fr(V(0,0,z-.0032),V(1,0,0),V(0,1,0)); f=f if f.N[2]>0 else Fr(V(0,0,z+.0032),V(1,0,0),V(0,1,0)); plate('strake',f,pf,.0064,'gb_carbon',.0018,2,back=True)
rows=[]
for u in np.linspace(0,1,14): x=-1.80-.292*u; y=.182+.050*u**1.7; rows.append([V(x-.0*z,y+dy,z) for z,dy in [(z,0) for z in np.linspace(-.372,.372,31)]+[(z,.0055) for z in np.linspace(.372,-.372,31)]])
carbon_loft('kick',rows); own(n0,'diffuser')
# ---- duckbill on the boot lid
n0=len(OBJ); node('spoiler',(-1.95,.97,0),'trunk')
ez=A([0,.12,.24,.30,.36,.42,.48,.54,.585]); ex=A([-2.036,-2.031,-2.010,-1.990,-1.962,-1.924,-1.880,-1.826,-1.778]); ey=A([.9655,.9645,.9600,.9560,.9500,.9405,.9280,.9110,.8960])
def crest(z):
    best=None
    for x in np.arange(-1.55,-2.05,-.004):
        h=LIDT.ray_cast(Vector((x,1.15,z)),Vector((0,-1,0)),.5)
        if h[0] is None: 
            if best is not None: break
            continue
        if abs(h[1].y)>.62 and h[0].y>.86: best=(x,h[0].y)
    return best
zz_=np.linspace(0,.592,38); cr=A([crest(max(z,.002)) for z in zz_]); from scipy.ndimage import gaussian_filter1d as gf; cr=np.c_[np.polyval(np.polyfit(zz_**2,cr[:,0],4),zz_**2),np.polyval(np.polyfit(zz_**2,cr[:,1],3),zz_**2)]; print('crest',np.round(cr[::5],3).tolist()); ex,ey,ez=cr[:,0]-.002,cr[:,1],zz_
half=spline(np.c_[ex,ey,ez],46); L=np.concatenate([half[::-1]*[1,1,-1],half[1:]]); L=resample(L,97,False); t_=np.gradient(L[:,[0,2]],axis=0); t_/=np.linalg.norm(t_,axis=1)[:,None]; nb=np.stack([t_[:,1],-t_[:,0]],1); nb*=np.sign(-nb[len(nb)//2,0]); nb=np.stack([np.convolve(np.pad(nb[:,k],6,'edge'),np.ones(13)/13,'valid') for k in(0,1)],1); nb/=np.linalg.norm(nb,axis=1)[:,None]; rows=[]
for p,(nx,nz) in zip(L,nb):
    az=abs(p[2]); k=float(lerpk(az,(0,.20,.36,.48,.55,.592),(1,.97,.82,.50,.20,.03))); H=.066*k+.0045*min(1,.15+k/.3); B=.050+.112*k; D=V(nx,0,nz)
    def deck(d,dy=0):
        q=p-D*d; h=hit(LIDT,V(q[0],1.15,q[2]),V(0,-1,0),.5); return V(q[0],(h[1] if h is not None and h[1]>.86 else p[1])+dy,q[2])
    top=[]; kk=.12+.88*min(1,k/.35); Q=[deck(B,.0010),deck(B-.004,.0034*kk+.0006),deck(B*.72,.0062*kk+.004*k),deck(B*.46,.0080*kk+.016*k)]
    lip=p+D*(.016*k+.004)+V(0,H,0); q1=p-D*(.018)+V(0,.0035*min(1,.2+k/.3)+H*.70,0)
    face=[lip+D*.0035+V(0,-.0030,0),lip+D*.0010+V(0,-.0085,0),p+D*(.0085+.004*k)+V(0,H*.45,0),p+D*.0060+V(0,.002,0),p+D*.0045+V(0,-.0035,0),p+D*.0008+V(0,-.0030,0)]
    c=spline(A(Q+[q1,lip]),15); under=[deck(d,.0004) for d in np.linspace(.006,B-.003,7)]; rows.append(list(c)+face+under)
carbon_loft('spoiler',rows,smooth=55); own(n0,'spoiler')
# ------------------------------------------------------------------ axle-back exhaust
n0=len(OBJ); node('exhaust'); R=.03175; TZ,TY=.4475,.2955
def pipe(pts,r,n=24,k=60,mat='gb_steel',**kw): return tube('pipe',spline(pts,k),r,mat,n,smooth=70,**kw)
def band(p,d,r,w=.030): # clamp with bolt
    f=Fr(V(p),nrm(np.cross(V(d),(0,1,0)) if abs(d[1])<.9 else V(1,0,0)),nrm(np.cross(nrm(V(d)),nrm(np.cross(V(d),(0,1,0)))))); f=f.at(0,0,-w/2); lathe('band',f,[(r+.0006,0),(r+.0028,.001),(r+.0030,w/2),(r+.0028,w-.001),(r+.0006,w)],'gb_plate',32); box('ear',Fr(f.p(0,-(r+.010),w/2),f.X,f.N).at(0,0,-.005),.022,w*.8,.010,'gb_plate',.001,.002,back=True); tube('bolt',[f.p(-.020,-(r+.011),w/2),f.p(.024,-(r+.011),w/2)],.0038,'gb_plate',8)
X0,Y0=-1.700,.262
pipe([(-.95,.205,.0),(-1.20,.205,0),(-1.42,.215,0),(-1.56,.240,0),(-1.640,.255,0),(X0+.012,Y0,0)],R)                 # mid pipe into the junction
lathe('flange',Fr(V(-1.505,.231,0),V(0,0,1),V(0,1,0)).at(0,0,-.006),[(R,0),(.052,0),(.054,.002),(.054,.010),(.052,.012),(R,.012)],'gb_plate',28)
for sg in(-1,1):
    pipe([(X0,Y0,0),(X0-.004,Y0+.003,sg*.10),(X0-.012,Y0+.010,sg*.22),(X0-.020,Y0+.018,sg*.33),(X0-.036,TY-.012,sg*.405),(X0-.075,TY-.004,sg*.440),(X0-.130,TY,sg*TZ),(X0-.215,TY,sg*TZ)],R,k=70)
    band((X0-.006,Y0+.0055,sg*.150),(-.05,.05,sg),R); band((X0-.198,TY,sg*TZ),(1,0,0),R,.026)
    # hanger rod and rubber
    tube('hang',spline([(X0-.128,TY-.004,sg*(TZ-.030)),(X0-.120,TY+.022,sg*(TZ-.058)),(X0-.098,TY+.040,sg*(TZ-.074)),(X0-.070,TY+.046,sg*(TZ-.080))],14),.0048,'gb_steel',8); box('rub',Fr(V(X0-.082,TY+.066,sg*(TZ-.078)),V(0,0,1),V(0,1,0)).at(0,0,-.012),.030,.058,.024,'gb_seal',.004,.008,back=True)
own(n0,'exhaust')
for sg,S in((1,'R'),(-1,'L')):
    n0=len(OBJ); node('tip_'+S); r5=.0635; xa=X0-.190; xb=xa-.052; xe=-2.066; n=64; th=np.linspace(0,2*pi,n,endpoint=False); prof=[(xa,R+.0016,0),(xa-.022,R+.0016,0),(xa-.030,R+.003,.0),(xb+.004,r5-.006,0),(xb-.006,r5-.0008,.0),(xb-.014,r5,.06)]+[(xb-.014+(xe-xb+.014)*u,r5,u) for u in np.linspace(.12,1,20)]
    cut=lambda t:.030*sin(t)   # angle cut: the top edge reaches further back
    ys=lambda x,r,u,t:V(x-cut(t)*max(0,u)**2.2,TY+r*sin(t),sg*TZ+r*cos(t)); w=.0016
    ring=prof+[(xe-.0009,r5-w*.25,1),(xe-.0012,r5-w*.55,1),(xe-.0006,r5-w*.95,1)]+[(xe+.006,r5-w,1)]+[(xe+(xb-.012-xe)*v,r5-w,1-v) for v in np.linspace(.15,1,10)]+[(xb+.006,r5-.008,0),(xa-.026,R+.0004,0),(xa+.02,R-.0015,0)]
    P=A([[ys(x,r,u,t) for t in th] for x,r,u in ring])
    # u = distance back from the lip in metres (drives the heat tint), v = around
    s_lip=[max(0,abs(x-xe)) for x,r,u in ring]; uv=A([[(s,q/n) for q in range(n)] for s in s_lip]); inner=len(prof)+3
    grid('tip',P,'gb_tip',cv=True,uv=uv,smooth=40,rev=sg>0) if False else grid('tip',P,'gb_tip',cv=True,uv=uv,smooth=40)
    mesh('bore',P[-1],[tuple(range(n))],'gb_seal',smooth=180)
    own(n0,'tip_'+S)
n0=len(OBJ); g1=[(-1.12,.84,.60),(-1.10,.36,.66),(-.98,.30,.68),(-.60,.196,.70),(.55,.196,.70),(.70,.26,.70),(.84,.50,.70),(.86,.84,.72)]; grid('tub',A([[V(x,y,z) for z in np.linspace(-w,w,10)] for x,y,w in g1]),'gb_light_grey',smooth=30)
for sg in(-1,1): grid('tubs',A([[V(x,y,sg*z) for y,z in((.196,.70),(.30,.715),(.318,.722),(.318,.748))] for x in np.linspace(-.66,.70,14)]),'gb_light_grey',smooth=30)
own(n0,'body')
# underside behind the axle: recessed tray, subframe, differential and half shafts, so the pipe run reads
n0=len(OBJ); grid('tray',A([[V(x,y,z) for z in np.linspace(-w,w,8)] for x,y,w in((-1.34,.176,.70),(-1.36,.40,.70),(-1.55,.44,.68),(-1.86,.43,.58),(-1.93,.40,.52))]),'gb_under',smooth=30)
tube('xm',[V(-1.40,.30,-.55),V(-1.40,.30,.55)],.030,'gb_under',10); lathe('diffh',Fr(V(-1.2625,.300,-.075),V(1,0,0),V(0,1,0)),[(0,0),(.05,.004),(.085,.03),(.090,.075),(.085,.12),(.05,.146),(0,.15)],'gb_metal' if False else 'gb_caliper',20)
for sg in(-1,1): tube('shaft',[V(-1.2625,.300,sg*.07),V(-1.2625,.3145,sg*.66)],.017,'gb_caliper',10); tube('arm',[V(-1.40,.27,sg*.30),V(-1.30,.22,sg*.66)],.016,'gb_under',8)
own(n0,'body')
# ------------------------------------------------------------------ carbon rear-window louvers (rear screen only)
import os
import louvers as LV
n0=len(OBJ); (node('louvers') if __import__('os').environ.get('LOUVERS') else None)
LV_G=LV.load_glass(); LV_C,LV_ERR=LV.fit(LV_G); print('louver surface fit max mm',round(float(LV_ERR.max())*1000,2))
if os.environ.get('LOUVERS'):   # not released yet: only built on request
    for LV_h,LV_rows in LV.slats(LV_C,LV_G): carbon_loft('louver',LV_rows,smooth=40)
own(n0,'louvers')
# ------------------------------------------------------------------ write
from collections import defaultdict
grp=defaultdict(list); dg=bpy.context.evaluated_depsgraph_get()
for o in OBJ:
    if o.modifiers: me=bpy.data.meshes.new_from_object(o.evaluated_get(dg)); o.modifiers.clear(); o.data=me
    grp[OWN.get(o,'body')].append(o)
tot={}
for nd,os_ in grp.items():
    for o in bpy.context.selected_objects: o.select_set(False)
    for o in os_: o.select_set(True)
    bpy.context.view_layer.objects.active=os_[0]; bpy.ops.object.join(); o=bpy.context.view_layer.objects.active; o.name=nd+'_mesh'; o.data.name=nd; o.parent=NODES[nd]; p=PIV[nd]; o.matrix_parent_inverse=__import__('mathutils').Matrix.Identity(4); o.location=(-p[0],p[2],-p[1]); tot[nd]=len(o.data.loop_triangles) if o.data.calc_loop_triangles() is None else 0
print(tot,sum(tot.values()))
json.dump(dict(loops={k:np.round(resample(side_loop(k,1 if k=='R' else -1)[0],170),5).tolist() for k in('L','R')},pivots={k:list(map(float,v)) for k,v in PIV.items()}),open('body.json','w'),indent=1)
bpy.ops.wm.save_as_mainfile(filepath='/home/claude/brz/body.blend')
bpy.ops.export_scene.gltf(filepath='/home/claude/brz/body_raw.glb',export_yup=True,export_apply=False,export_materials='EXPORT',export_image_format='NONE',export_animations=False,export_skins=False,export_morph=False)
