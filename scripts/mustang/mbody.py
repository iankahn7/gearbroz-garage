"""Ian's Mustang: door structure. The source model already has the doors, handles, mirrors and glass as separate pieces;
this adds what an open door shows: hemmed edges, painted jambs, seals, hinges, latches and the lit sill plates.
car space: +x forward, +y up, +z right (passenger). Metres."""
import bpy,sys,json,pickle
bpy.ops.wm.read_factory_settings(use_empty=True)
from lib import *
import lib
from mathutils import Vector
from mathutils.bvhtree import BVHTree
for n,c,m_,r in [('gb_doorpaint',(.01,.05,.55),.4,.3),('gb_jamb',(.01,.05,.5),.3,.35),('gb_seal',(.012,.012,.013),0,.7),('gb_plate',(.55,.56,.58),1,.3),('gb_inner',(.02,.02,.022),0,.7),('gb_sill',(.45,.46,.48),1,.35)]: material(n,c,m_,r)
D=pickle.load(open('car.pkl','rb')); d=D['rUMPF.003_CarPaint2_0']; OWN={}
S1=lambda a,b,x:(lambda t:t*t*(3-2*t))(np.clip((np.asarray(x,float)-a)/(b-a),0,1))
HX,HZ=.598,.888      # hinge line
def own(n0,nd):
    for o in OBJ[n0:]: OWN[o]=nd
def loop(ix):
    from collections import Counter,defaultdict
    e=Counter(); g=d['g'][ix]; T=d['T'][ix]; pos={}
    for tr,t in zip(g,T):
        for k in range(3): pos[tr[k]]=t[k]
        a,b,c=tr
        for u,v in((a,b),(b,c),(c,a)): e[(min(u,v),max(u,v))]+=1
    nb=defaultdict(list)
    for(u,v),c in e.items():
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
    return sorted(out,key=lambda L:-np.ptp(L[:,0]))
def resample(L,n):
    Q=np.concatenate([L,L[:1]]); s=np.concatenate([[0],np.cumsum(np.linalg.norm(np.diff(Q,axis=0),axis=1))]); u=np.linspace(0,s[-1],n,endpoint=False); return np.stack([np.interp(u,s,Q[:,k]) for k in range(3)],1)
def ring(name,L,n,prof,mat,sg,sel=None,rev=False,smooth=35):
    N=len(L); rows=[]
    for off,dep in prof:
        off=np.broadcast_to(off,(N,)); dep=np.broadcast_to(dep,(N,)); rows.append(np.stack([L[:,0]+n[:,0]*off,L[:,1]+n[:,1]*off,L[:,2]-sg*dep],1))
    P=A(rows)
    if sel is not None:
        i=np.where(sel)[0]; brk=np.where(np.diff(i)>1)[0]; i=np.concatenate([i[brk[0]+1:],i[:brk[0]+1]]) if len(brk) else i; P=P[:,i]; return grid(name,P,mat,rev=rev,smooth=smooth)
    return grid(name,P,mat,cv=True,rev=rev,smooth=smooth)
out={}
for sg,S,k in((1,'R',1),(-1,'L',0)):
    ix=d['lab']==k; LL=loop(ix); L=resample(LL[0],190); print(S,'loops',[len(q) for q in LL[:4]],L.min(0).round(3),L.max(0).round(3))
    q=L[:,:2]; ar=(q[:,0]*np.roll(q[:,1],-1)-np.roll(q[:,0],-1)*q[:,1]).sum(); L=L[::-1] if ar<0 else L; q=L[:,:2]
    t=np.roll(q,-2,0)-np.roll(q,2,0); t/=np.linalg.norm(t,axis=1)[:,None]+1e-9; n=np.stack([t[:,1],-t[:,0]],1)
    for _ in range(3): n=(np.roll(n,1,0)+n*2+np.roll(n,-1,0))/4
    n/=np.linalg.norm(n,axis=1)[:,None]; out[S]=L.round(4).tolist()
    top=(n[:,1]>.80)&(L[:,1]>.90); low=~top; front=S1(.45,.85,n[:,0])*S1(.985,.93,L[:,1]); zin=np.abs(L[:,2]); d2=lambda z:np.maximum(.012,zin-z); rv=sg>0
    n0=len(OBJ)
    ring('hem',L,n,[(-.0006,0),(-.0012,.0018),(-.0034,.0026),(-.0036,.0120)],'gb_doorpaint',sg,rev=rv,smooth=60)
    ring('edge',L,n,[(-.0036,.0120),(-.0190,.0135),(-.0215,.0170),(-.0230,d2(.880)),(-.0290,d2(.872)),(-.0300,d2(.832)),(-.0370,d2(.824)),(-.0385,d2(.768)),(-.060,d2(.764)),(-.12,d2(.768))],'gb_doorpaint',sg,sel=low,rev=rv,smooth=40)
    ring('dseal',L,n,[(-.0300+.0045*cos(a),d2(.8235)-.0045-.0045*sin(a)) for a in np.linspace(0,2*pi,10)],'gb_seal',sg,sel=low,rev=rv,smooth=80)
    ring('top_in',L,n,[(-.0036,.0100),(-.0040,d2(.836)),(-.012,d2(.832))],'gb_inner',sg,sel=top,rev=rv,smooth=30)
    i=np.argmin((L[:,1]-.62)**2+(L[:,0]+.72)**2); N_=V(n[i][0],n[i][1],0); e=L[i]-N_*.0232; f=Fr(V(e[0],e[1],sg*.905),V(0,0,1),nrm(np.cross(N_,V(0,0,1)))); f=f if f.N@N_>0 else Fr(f.o,V(0,0,-1),f.Y)
    box('latch',f,.056,.090,.0022,'gb_plate',.0008,.008); box('latch_s',f.at(0,0,.0022),.036,.014,.0006,'gb_seal',.0001,.003)
    for a,b in((.018,.032),(-.018,.032),(0,-.034)): lathe('scr',f.at(a,b,.0022),[(0,.0018),(.0035,.0016),(.0048,.0004)],'gb_plate',12)
    for y in(.40,.74): ax=V(HX,y,sg*HZ); box('hd',Fr(ax+V(-.026,0,-sg*.010),V(1,0,0),V(0,1,0)),.050,.050,.006,'gb_doorpaint',.001,.004,back=True)
    tube('check',[V(HX-.07,.57,sg*(HZ-.040)),V(HX+.030,.57,sg*(HZ-.034))],.007,'gb_plate',8); own(n0,'door_'+S)
    # ---- body side
    n0=len(OBJ); rj=not rv
    ring('jamb',L,n,[(.0036,.0004),(.0042,.0045),(.0042+.050*front,.0055+.005*front),(.0046+.056*front,.013+.012*front),(-.0085*(1-front)+.060*front,.0205+.03*front),(-.0095*(1-front)+.060*front,d2(.886)-.004),(-.0100,d2(.878)),(-.0140,d2(.866)),(-.0150,d2(.832)),(-.0210,d2(.824)),(-.0225,d2(.772)),(-.0240,d2(.735))],'gb_jamb',sg,sel=low,rev=rj,smooth=40)
    ring('jseal',L,n,[(-.0215+.0065*cos(a),d2(.8205)-.0070*sin(a)) for a in np.linspace(0,2*pi,11)],'gb_seal',sg,sel=low,rev=rj,smooth=80)
    e=L[i]-N_*.0098; f=Fr(V(e[0],e[1],sg*.905),V(0,0,1),nrm(np.cross(-N_,V(0,0,1)))); f=f if f.N@N_<0 else Fr(f.o,V(0,0,-1),f.Y); box('stk',f,.044,.064,.003,'gb_plate',.001,.006); tube('stk_u',spline([f.p(0,y,z) for y,z in((.015,.002),(.015,.018),(.008,.025),(-.008,.025),(-.015,.018),(-.015,.002))],20),.0045,'gb_plate',10)
    for y in(.40,.74):
        ax=V(HX,y,sg*HZ); lathe('hk',Fr(ax-V(0,.032,0),V(1,0,0),V(0,0,-1)),[(0,0),(.0092,0),(.0092,.064),(0,.064)],'gb_jamb',16); box('hl',Fr(ax+V(.026,0,-sg*.008),V(1,0,0),V(0,1,0)),.058,.054,.005,'gb_jamb',.001,.004,back=True)
    # lit sill plate on the step
    bot=L[np.abs(L[:,0]+.05)<.25]; yb=bot[bot[:,1]<.5][:,1].mean(); f=Fr((-.02,yb+.0235,sg*.795),(sg,0,0),(0,0,-sg)); f=f if f.N[1]>0 else Fr(f.o,(-sg,0,0),(0,0,-sg)); out['sill_'+S]=[*map(float,f.o)]; own(n0,'body')
    print('sill',f.o.round(3),f.X,f.Y,f.N)
from collections import defaultdict
g=defaultdict(list); dg=bpy.context.evaluated_depsgraph_get()
for o in OBJ:
    if o.modifiers: me=bpy.data.meshes.new_from_object(o.evaluated_get(dg)); o.modifiers.clear(); o.data=me
    g[OWN[o]].append(o)
for nd,os_ in g.items():
    for o in bpy.context.selected_objects: o.select_set(False)
    for o in os_: o.select_set(True)
    bpy.context.view_layer.objects.active=os_[0]; bpy.ops.object.join(); o=bpy.context.view_layer.objects.active; o.name=nd+'_frame'; o.data.name=nd+'_frame'; o.data.calc_loop_triangles(); print(nd,len(o.data.loop_triangles))
json.dump(out,open('doorloop.json','w')); bpy.ops.wm.save_as_mainfile(filepath='/home/claude/mus/frame.blend')
bpy.ops.export_scene.gltf(filepath='/home/claude/mus/frame.glb',export_yup=True,export_apply=False,export_materials='EXPORT',export_image_format='NONE',export_animations=False)
