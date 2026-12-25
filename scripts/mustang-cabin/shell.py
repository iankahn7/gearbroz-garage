from lib import *
import lib, dash
from dash import label
from mathutils import Vector
from mathutils.bvhtree import BVHTree
S1=lambda a,b,x:(lambda t:t*t*(3-2*t))(np.clip((np.asarray(x,float)-a)/(b-a),0,1))
def car_tree():
    before=set(bpy.data.objects); bpy.ops.import_scene.gltf(filepath='/home/claude/cabin/car.glb'); new=[o for o in bpy.data.objects if o not in before]; V_,F,K=[],[],[]
    for o in new:
        if o.type!='MESH' or not o.name.startswith('rUMPF') or o.name.startswith('rUMPF.005'): continue
        b=len(V_); V_+=[o.matrix_world@v.co for v in o.data.vertices]
        g='Win' in o.name
        for p in o.data.polygons: F.append([b+i for i in p.vertices]); K.append(g)
    T=BVHTree.FromPolygons(V_,F)
    for o in new: bpy.data.objects.remove(o,do_unlink=True)
    return T,K
def sdf_poly(P,x,y):
    P=A(P); q=V(x,y); d=1e9; ins=False
    for i in range(len(P)):
        a,b=P[i],P[(i+1)%len(P)]; e=b-a; t=np.clip(((q-a)@e)/(e@e),0,1); d=min(d,np.linalg.norm(q-a-e*t))
        if (a[1]>y)!=(b[1]>y) and x<(b[0]-a[0])*(y-a[1])/(b[1]-a[1])+a[0]: ins=not ins
    return -d if ins else d
fy=lambda x:float(lerpk(x,(-.66,-.60,-.55,-.32,.0,.40,.56,.66,.78,.86),(.34,.27,.235,.225,.222,.224,.240,.300,.440,.560)))
def floor():
    xs=np.concatenate([np.linspace(-.66,-.52,7),np.linspace(-.45,.5,14),np.linspace(.55,.86,12)]); zs=np.linspace(-.74,.74,38)
    grid('floor',A([[V(x,fy(x)+.045*S1(.655,.74,abs(z))+.09*S1(.21,.13,abs(z))*(x>-.6),z) for z in zs] for x in xs]),'carpet',smooth=80,rev=False)
    grid('fire',A([[V(.86,.56,z),V(.875,.66,z),V(.86,.80,z),V(.80,.93,z)] for z in np.linspace(-.76,.76,10)]),'carpet',smooth=80,rev=True)
    for sg in(-1,1): grid('kick',A([[V(x,y,sg*(.752-.02*S1(.6,.86,x))) for y in np.linspace(.22,.86,8)] for x in np.linspace(.50,.88,8)]),'plastic_black',rev=sg<0,smooth=60)
    # diamond-quilted blue mats with bound edges
    def mat(name,c,r=.045):
        c=A(c); n=34; m=30; P=[]
        for i in range(n):
            row=[]
            for j in range(m):
                u,v=i/(n-1)*2-1,j/(m-1)*2-1; k=.12; uu,vv=u*sqrt(1-k*v*v*.5*abs(v)**4),v*sqrt(1-k*u*u*.5*abs(u)**4); a,b=(uu+1)/2,(vv+1)/2; q=(1-a)*(1-b)*c[0]+a*(1-b)*c[1]+a*b*c[2]+(1-a)*b*c[3]; row.append(V(q[0],fy(q[0])+.013+.006*S1(.93,1,max(abs(u),abs(v)))*-1,q[1]))
            P.append(row)
        P=A(P); uv=P[...,[2,0]]; grid(name,P,'mat_blue',uv=uv,smooth=80); e=np.concatenate([P[0,:],P[1:,-1],P[-1,-2::-1],P[-2:0:-1,0]]); tube('bind',e,.0050,'leather_black',8,closed=True); 
        inn=np.concatenate([P[1,1:-1],P[2:-1,-2],P[-2,-3:0:-1],P[-3:1:-1,1]]); inn=np.concatenate([inn,inn[:1]]); ribbon('bindst',inn,A([V(0,1,0)]*len(inn)),.0026,'stitch',lift=.0012)
    for sg in(-1,1): mat('mat_f',[(-.02,sg*.165),(.63,sg*.180),(.64,sg*.640),(-.02,sg*.665)][::sg]); mat('mat_r',[(-.585,sg*.150),(-.36,sg*.150),(-.36,sg*.655),(-.585,sg*.655)][::sg])
def pedals():
    zc=-.385
    def pad(c,w,h,tilt,n,vert=False):
        f=Fr(c,(0,0,1),(sin(tilt),cos(tilt),0)); box('ped',f,w,h,.007,'alu',.0022,.009,back=True); 
        for i in range(n):
            u=(i-(n-1)/2)/n
            if vert: box('pedr',f.at(u*w*.88,0,.007),w/n*.42,h*.78,.0022,'rubber',.0008,.002)
            else: box('pedr',f.at(0,u*h*.88,.007),w*.80,h/n*.42,.0022,'rubber',.0008,.002)
        return f
    pad((.615,.395,-.345),.096,.060,rad(38),4); tube('arm',spline([(.628,.40,-.345),(.665,.47,-.345),(.70,.60,-.36),(.71,.72,-.36)],12),.009,'metal_dark',8)
    pad((.640,.385,-.235),.056,.125,rad(34),6); tube('arm',spline([(.655,.40,-.235),(.70,.50,-.235),(.73,.62,-.25)],10),.007,'metal_dark',8)
    pad((.650,.375,-.590),.070,.170,rad(44),7)
# ---------- doors ----------
REC=[(-.56,.765),(-.56,.888),(.0,.905),(.40,.905),(.425,.868),(.37,.832),(.18,.824),(.10,.795),(.02,.768)]
def door_z(x,y):
    z=float(lerpk(y,(.25,.40,.60,.74,.78,.90,.950,.972,.988),(.735,.748,.754,.754,.757,.766,.772,.782,.806)))
    top=float(lerpk(x,(-.62,-.2,.12,.34,.44,.60),(.700,.704,.712,.722,.735,.80))); arm=.064*S1(top-.150,top-.028,y)*(1-S1(top-.008,top+.010,y))*S1(.50,.30,x)*(1-.35*S1(.10,.36,x)); z-=arm
    pk=.030*S1(.27,.30,y)*(1-S1(.44,.475,y))*S1(.34,.20,x); z-=pk
    d=sdf_poly(REC,x,y); z+=.0070*S1(.002,-.008,d); z-=.0022*math.exp(-((d-.007)/.006)**2)
    z-=.010*S1(.50,.60,x)
    return z
def door(sg):
    xs=np.linspace(-.63,.62,66); ys=np.unique(np.concatenate([np.linspace(.25,.62,13),np.linspace(.62,.73,14),np.linspace(.74,.93,20),np.linspace(.935,.988,6)])); Z=A([[door_z(x,y) for y in ys] for x in xs]); P=A([[V(x,y,sg*Z[i,j]) for j,y in enumerate(ys)] for i,x in enumerate(xs)])
    def fm(i,j): return 0 if ys[j]>.545 else 1
    grid('door',P,['leather_black','plastic_black'],fm=fm,rev=sg<0,smooth=80)
    w=lambda x,y,n=0:V(x,y,sg*(door_z(x,y)-n)); D=lambda x,y,n=0:Fr(w(x,y,n),(-sg,0,0),(0,1,0))   # X runs rearward/forward, N into the cabin
    if D(0,.8).N[2]*sg>0: D=lambda x,y,n=0:Fr(w(x,y,n),(sg,0,0),(0,1,0))
    fx=D(0,.8).X[0]
    grid('sill',A([[V(x,.988,sg*.806),V(x,.992,sg*.814),V(x,.990,sg*.835)] for x in np.linspace(-.63,.62,12)]),'rubber',rev=sg<0)
    # stitched outline of the insert plus four slanted double seams
    c=rpoly(REC,.022,5); c=np.concatenate([c,c[:1]]); d=[]
    for a,b in zip(c[:-1],c[1:]):
        for u in np.linspace(0,1,max(2,int(np.linalg.norm(b-a)/.02)),endpoint=False): d.append(a+(b-a)*u)
    cen=V(-.1,.845); d=A([p+nrm(p-cen)*.013 for p in d]); d=np.concatenate([d,d[:1]]); ribbon('dst',[w(x,y,.0006) for x,y in d],[V(0,0,-sg)]*len(d),.0030,'stitch',lift=.0011)
    for k in range(4):
        xa=-.47+.072*k
        for o in(0,.0075): u=np.linspace(0,1,9); ribbon('dst',[w(xa+o+.052*(1-t)*1.0,.775+.108*t,.0002) for t in u],[V(0,0,-sg)]*9,.0024,'stitch',lift=.0010)
    # release handle in a satin bezel, lock button
    f=D(.275,.868,.0); plate('dh_b',f,rpoly([(-.088,-.020),(.088,-.027),(.088,.027),(-.088,.029)],.012,5),.0055,'plastic_satin',.0020,2); h=f.at(-.012*fx*-1,0,.0056); plate('dh_ring',h,rrect(.108,.040,.011),.0030,'satin',.0012,2,hole=rrect(.099,.031,.008)); box('dh_p',h.at(0,0,-.0002),.100,.032,.0006,'gloss',.0002,.008); s=[(-.040,.0010),(-.030,.0055),(0,.0085),(.028,.0085),(.036,.0062),(.037,.0020)]; grid('dh_l',[[h.p(np.clip(x*fx,-.05,.05)+.010*-fx,y,n) for x,n in s] for y in(-.0125,-.0115,-.006,.006,.0115,.0125)],'satin',smooth=45,rev=fx>0)
    lk=f.at(.066*fx,0,.0055); box('lock_b',lk,.016,.036,.0022,'gloss',.0008,.003); label('lock',lk.at(0,0,.0024),.012,.030)
    # pull handle: satin double bar set in the armrest
    y0=.700; f=Fr(w(.225,.688,.004),D(0,.8).X,nrm(V(0,1,0))); 
    box('ph_p',f.at(0,.004,-.004),.262,.052,.0060,'gloss',.002,.006)
    for dy,hh in((.017,.0125),(-.004,.0110)): box('ph',f.at(0,dy,.001),.248,hh,.0105,'satin',.0040,.004)
    # window switches on the armrest pad
    f=Fr(V(.115,.7135,sg*.720),(1,0,0),(0,0,1)); f=f if f.N[1]>0 else Fr(f.o,(-1,0,0),(0,0,1)); box('ws',f,.092,.040,.003,'gloss',.0012,.006)
    for q in((-.020,.020) if sg<0 else (0,)): box('wsw',f.at(q,0,.003),.026,.018,.0055,'plastic_satin',.0024,.004)
    # speaker, grille, puddle lamp, pocket
    f=D(.435,.462,.002); lathe('spk',f,[(.086,-.004),(.086,.004),(.0815,.007),(.0785,.0055),(.0775,.001)],'plastic_satin',48); lathe('spkg',f,[(.0778,.0012),(.05,.005),(0,.0065)],'grille',40)
    box('refl',D(-.50,.33,.0),.05,.020,.002,'buckle_red',.0008,.003)
    f=D(-.10,.476,.002); 
    # sail trim with tweeter
    P=[V(.62,.985,sg*.800),V(.40,.985,sg*.812),V(.40,1.012,sg*.808),V(.60,1.045,sg*.775)]; f=Fr(V(.545,1.004,sg*.783),D(0,.8).X,(0,1,0)); lathe('twt',f.at(0,0,-.004),[(.030,-.006),(.029,.003),(.026,.005),(0,.007)],'grille',28)
    # step plate
    box('step',Fr((.0,.283,sg*.775),(1,0,0),(0,0,-sg)) if sg>0 else Fr((.0,.283,sg*.775),(-1,0,0),(0,0,-sg)),1.16,.075,.006,'plastic_black',.002,.01); 
# ---------- roof lining, pillars: follow the real shell, stop at the glass ----------
def lining():
    T,K=car_tree(); lib.CARTREE=(T,K)
    def hit(x,a,y0=1.0):
        o=Vector((x,0,y0)); d=Vector((0,-cos(a),sin(a))); h=T.ray_cast(o,d,2)
        if h[2] is None: return None,True
        # look past a trim frame that sits right over glass
        return V(x,h[0].z,-h[0].y),K[h[2]]
    xs=np.concatenate([np.arange(-1.72,-1.0,.022),np.arange(-1.0,0,.040),np.arange(0,.66,.022)]); th=np.radians(np.arange(0,90.1,2.0)); nx,nt=len(xs),len(th); H=[[hit(x,t) for t in th] for x in xs]; keep=A([[not h[1] for h in r] for r in H]); pos=np.zeros((nx,nt,3)); off=np.full((nx,nt),.020)
    for i in range(nx):
        for j in range(nt):
            if H[i][j][0] is not None: pos[i,j]=H[i][j][0]
    k0=keep.copy()
    for i in range(nx):
        for j in range(nt):
            if k0[i,j]:
                if any(0<=i+a<nx and 0<=j+b<nt and not k0[i+a,j+b] for a,b in((1,0),(-1,0),(0,1),(0,-1))): off[i,j]=.021 if xs[i]>.03 else .009
                continue
            best=None
            for a,b in((0,1),(0,-1),(1,0),(-1,0),(1,1),(1,-1),(-1,1),(-1,-1)):
                if best is not None and a and b: break
                p,q=i+a,j+b
                if 0<=p<nx and 0<=q<nt and k0[p,q]:
                    lo,hi=0.,1.  # lo at the kept neighbour
                    for _ in range(9):
                        m=(lo+hi)/2; h=hit(xs[p]+(xs[i]-xs[p])*m,th[q]+(th[j]-th[q])*m)
                        if h[1]: hi=m
                        else: lo=m; bh=h[0]; 
                    h=hit(xs[p]+(xs[i]-xs[p])*lo,th[q]+(th[j]-th[q])*lo)
                    if best is None or lo<best[0]: best=(lo,h[0])
            if best is not None: pos[i,j]=best[1]; keep[i,j]=True; off[i,j]=.0165 if xs[i]>.03 else .0035
    for sg in(-1,1):
        Vv=[]; 
        for i in range(nx):
            for j in range(nt): c=V(pos[i,j][0],1.0,0); d=nrm(c-pos[i,j]) if keep[i,j] else V(0,1,0); q=pos[i,j]+d*off[i,j]; Vv.append(V(q[0],q[1],sg*q[2]))
        F=[];fm=[]
        for i in range(nx-1):
            for j in range(nt-1):
                q=[(i,j),(i+1,j),(i+1,j+1),(i,j+1)]; q=[p for p in q if keep[p]]
                if len(q)<3: continue
                # drop faces that bridge a jump in depth
                pp=[pos[p] for p in q]; 
                if max(np.linalg.norm(pp[a]-pp[a-1]) for a in range(len(pp)))>.16: continue
                F.append(tuple(p[0]*nt+p[1] for p in q)); fm.append(1 if (xs[i]>.03 or (xs[i]<-.62 and th[j]<rad(34) ) ) else 0)
        mesh('lining',Vv,flip(F) if sg>0 else F,['headliner','plastic_black'],None,fm,80)
def overhead():
    # visors
    for sg in(-1,1):
        z0,z1=.115,.555; P=[]
        for u in np.linspace(0,1,12):
            z=z0+(z1-z0)*u; row=[]
            for v,n in((0,0),(.02,-.006),(.12,-.010),(.5,-.0115),(.9,-.010),(.98,-.006),(1,0),(.98,.004),(.02,.004)): x=.028-.150*v-.020*u*u; y=float(lerpk(x,(-.2,-.05,.03),(1.362,1.332,1.305)))-.050*u**2.2+n; row.append(V(x,y,sg*z))
            P.append(row)
        P=A(P); grid('visor',P,'headliner_l',cv=True,smooth=60,rev=sg<0)
        for k,rv in((0,sg<0),(-1,sg>0)): mesh('vis_e',P[k],[tuple(range(9)) if rv else tuple(reversed(range(9)))],'headliner_l')
        tube('vis_p',[P[0,1]+V(-.004,.004,-sg*.02),P[0,1]+V(-.004,.004,sg*.02)],.004,'plastic_satin',8)
    # overhead console with map lamps
    f=Fr((-.075,1.352,0),(0,0,1),(1,-.12,0)); f=f if f.N[1]<0 else Fr((-.075,1.352,0),(0,0,-1),(1,-.12,0)); box('ohc',f,.165,.150,.016,'plastic_black',.006,.022); 
    for x in(-.040,.040): box('lamp',f.at(x,-.022,.016),.052,.046,.0014,'lampw',.0005,.010)
    box('ohs',f.at(0,.040,.016),.060,.020,.002,'plastic_satin',.0008,.004)
    # mirror
    c=V(.165,1.205,-.008); n=nrm(V(-1,-.12,-.20)); X=nrm(np.cross((0,1,0),n)); f=Fr(c,X,(0,1,0)); f=f if f.N@n>0 else Fr(c,-X,(0,1,0)); o=rpoly([(-.128,.026),(-.110,.034),(.110,.034),(.128,.026),(.122,-.024),(.100,-.033),(-.100,-.033),(-.122,-.024)],.012,4)
    bk=ccw(o); m=len(bk); R=[f.p(bk[:,0]*k,bk[:,1]*k,np.full(m,z)) for k,z in((1,0),(1.015,-.008),(.97,-.022),(.80,-.036),(.45,-.044))]; grid('mir_h',A(R),'plastic_satin',cv=True,rev=False,smooth=70); mesh('mir_hb',R[-1],[tuple(range(m))],'plastic_satin'); plate('mir_r',f,o,.003,'plastic_satin',.0012,2,hole=inset(o,.0045)); plate('mir_g',f.at(0,0,.0004),inset(o,.004),.0012,'mirror',.0003,1)
    tube('mir_s',spline([f.p(0,0,-.040),V(.215,1.222,0),V(.245,1.243,0)],8),.0085,'plastic_satin',10); box('mir_b',Fr((.248,1.245,0),(0,0,1),(-.62,.78,0)),.040,.060,.014,'plastic_satin',.005,.010)
def rear():
    # two compact buckets
    for sg in(-1,1):
        zc=sg*.335
        def pad(sp,n,hwf,hbf,name,seam,rev,capf=None):
            sp=spline(sp,120); L=np.concatenate([[0],np.cumsum(np.linalg.norm(np.diff(sp,axis=0),axis=1))]); L/=L[-1]; rows=[]; pr=np.linspace(-1,1,33); ts=np.linspace(0,1,n)
            for t in ts:
                e=.006; at=lambda q:V(np.interp(np.clip(q,0,1),L,sp[:,0]),np.interp(np.clip(q,0,1),L,sp[:,1]),0); T_=nrm(at(t+e)-at(t-e)); U=V(-T_[1],T_[0],0); U=U if (U[1]>0 or U[0]>0) else -U; hw=hwf(t); row=[]
                for s in pr:
                    a=abs(s); z=s*hw; d=hbf(t)*S1(.45,.80,a)*(1-S1(.86,1.0,a))-.045*S1(.84,1.0,a)**1.5*(1-S1(.66,.84,t) if name=='rs_b' else 1)-.0032*math.exp(-((a-.56)/.022)**2)-.0030*sum(math.exp(-((t-q)/.012)**2) for q in seam)*(a<.56); row.append(at(t)+U*d+V(0,0,zc+z))
                rows.append(row)
            P=A(rows); fm=lambda i,j:(0 if max(abs(pr[j]),abs(pr[j+1]))<=.57 else (1 if max(abs(pr[j]),abs(pr[j+1]))<.93 else 2)); grid(name,P,['leather_perf','leather_white','leather_black'],fm=fm,smooth=80,rev=rev); return P
        pad([(-1.08,.475),(-.95,.470),(-.80,.488),(-.68,.495),(-.625,.478),(-.605,.430),(-.61,.34)],30,lambda t:.262,lambda t:.040*(1-S1(.75,1,t)),'rs_c',(.42,),False)
        P=pad([(-1.02,.470),(-1.075,.58),(-1.135,.72),(-1.195,.86),(-1.235,.925),(-1.275,.940),(-1.32,.925)],34,lambda t:.262-.030*S1(.6,.9,t),lambda t:.050*(1-S1(.62,.9,t)),'rs_b',(.30,.58),False)
        # side trim beside the rear seat
        xs=np.linspace(-1.42,-.70,26); ys=np.linspace(.26,.995,18); grid('rside',A([[V(x,y,sg*(.748-.072*S1(.86,.75,y)*S1(-.90,-1.02,x)-.034*S1(.62,.52,y)*S1(-.70,-.80,x)*(1-S1(-.90,-1.02,x))+.045*S1(.90,1.0,y))) for y in ys] for x in xs]),'plastic_black',rev=sg<0,smooth=80)
        # belts: rear
        q=spline([(-1.33,.945,sg*.50),(-1.26,.955,sg*.47),(-1.19,.88,sg*.44),(-1.10,.66,sg*.42),(-1.035,.515,sg*.40),(-1.03,.465,sg*.395)],18); ribbon('rbelt',q,A([V(.8,.6,0)]*18),.046,'webbing',lift=.006); 
        f=Fr((-1.0,.505,sg*.06+sg*.03),(0,0,1),(.5,.9,0)); box('rbk',f,.030,.052,.018,'plastic_black',.004,.005); box('rbr',f.at(0,.018,.018),.020,.014,.002,'buckle_red',.0008,.002)
    box('rs_mid',Fr((-.86,.46,0),(0,0,1),(1,0,0)),.14,.42,.034,'leather_black',.012,.02) if False else grid('rs_mid',A([[V(x,y,z) for z in np.linspace(-.075,.075,5)] for x,y in spline([(-1.26,.92),(-1.13,.70),(-1.05,.50),(-.80,.478),(-.64,.47),(-.61,.36)],20)]),'leather_black',rev=True,smooth=80)
    # closed bulkhead behind the rear seat (no view into the boot)
    grid('bulk',A([[V(x,y,z) for z in np.linspace(-.76,.76,14)] for x,y in((-1.125,.24),(-1.135,.48),(-1.21,.70),(-1.285,.90),(-1.30,.935))]),'carpet',smooth=80)
    # parcel shelf with speaker grilles
    xs=np.linspace(-1.24,-1.86,14); grid('shelf',A([[V(x,.925+.10*S1(-1.3,-1.86,x),z) for z in np.linspace(-.74,.74,22)] for x in xs]),'carpet',smooth=80,rev=False)
    for sg in(-1,1): f=Fr((-1.50,.962,sg*.40),(0,0,1),(1,-.17,0)); f=f if f.N[1]>0 else Fr(f.o,(0,0,-1),(1,-.17,0)); lathe('pspk',f,[(.075,-.004),(.074,.004),(.068,.007),(0,.009)],'grille',32)
    grid('rfloor',A([[V(x,y,z) for z in np.linspace(-.72,.72,8)] for x,y in((-.60,.25),(-.62,.36),(-1.1,.40))]),'carpet')
def belts():
    for sg in(-1,1):
        D=V(-.745,1.100,sg*.733); q=spline([D+V(0,.0,0),(-.728,.96,sg*.738),(-.705,.70,sg*.722),(-.680,.45,sg*.714),(-.655,.30,sg*.705)],22); ribbon('fbelt',q,A([V(.55,0,-sg*.84)]*22),.047,'webbing',lift=.004)
        f=Fr(D+V(.008,.012,-sg*.006),(1,0,0) if sg<0 else (-1,0,0),(0,1,0)); box('dring',f,.062,.030,.010,'plastic_satin',.004,.012); box('dring_c',f.at(0,.030,-.002),.036,.050,.012,'plastic_black',.004,.014)
        f=Fr(V(-.707,.72,sg*.717),(1,0,0) if sg<0 else (-1,0,0),(0,1,0)); box('tong',f,.050,.034,.008,'plastic_satin',.003,.006); box('tongm',f.at(0,-.034,.002),.024,.040,.0025,'chrome',.0008,.002)
        # B-pillar lower trim
        grid('bpil',A([[V(x,y,sg*(.752-.010*sin(pi*(x+.82)/.195)+.045*S1(.90,1.0,y))) for y in np.linspace(.26,.995,14)] for x in np.linspace(-.82,-.625,8)]),'plastic_black',rev=sg<0,smooth=70)
def build(): floor(); pedals(); door(-1); door(1); lining(); overhead(); rear(); belts()
