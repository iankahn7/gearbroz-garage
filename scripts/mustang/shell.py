from cab import *
import lib, dash
from mathutils import Vector
import json
from mathutils.bvhtree import BVHTree
def car_tree():
    before=set(bpy.data.objects); bpy.ops.import_scene.gltf(filepath='/home/claude/cabin/car.glb'); new=[o for o in bpy.data.objects if o not in before]; V_,F,K=[],[],[]
    for o in new:
        if o.type!='MESH' or not o.name.startswith('rUMPF') or o.name.startswith('rUMPF.005'): continue
        if not(o.name.startswith('rUMPF.004') or 'Glass' in o.name): continue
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
    for nm,pv,c_,w_,h_,t_ in(('brake',(.71,.72,-.36),(.615,.395,-.345),.096,.060,38),('gas',(.73,.62,-.25),(.640,.385,-.235),.056,.125,34),(None,None,(.650,.375,-.590),.070,.170,44)):
        f_=Fr(c_,(0,0,1),(sin(rad(t_)),cos(rad(t_)),0)).at(0,0,.008)
        if nm:
            with at_node(nm,pv,axis=(0,0,1)): ctl('pedal.'+nm,f_,w_,h_,.008)
        else: ctl('pedal.rest',f_,w_,h_,.008)
    n_=at_node('brake'); n_.__enter__(); pad((.615,.395,-.345),.096,.060,rad(38),4); tube('arm',spline([(.628,.40,-.345),(.665,.47,-.345),(.70,.60,-.36),(.71,.72,-.36)],12),.009,'metal_dark',8)
    n_.__exit__(); n_=at_node('gas'); n_.__enter__(); pad((.640,.385,-.235),.056,.125,rad(34),6); tube('arm',spline([(.655,.40,-.235),(.70,.50,-.235),(.73,.62,-.25)],10),.007,'metal_dark',8)
    n_.__exit__(); pad((.650,.375,-.590),.070,.170,rad(44),7)
# ---------- doors ----------
REC=[(-.56,.765),(-.56,.888),(.0,.905),(.40,.905),(.425,.868),(.37,.832),(.18,.824),(.10,.795),(.02,.768)]
LP=json.load(open('/home/claude/mus/doorloop.json'))['R']; LP=A(LP)
def _edge(y,rear):
    q=LP[np.abs(LP[:,1]-y)<.03]; return (q[:,0].min() if rear else q[:,0].max()) if len(q) else (-.6 if rear else .6)
_ye=np.linspace(.26,.96,30); _re=A([_edge(y,1) for y in _ye]); _fe=A([_edge(y,0) for y in _ye])
def xr(y): return max(-.63,float(np.interp(y,_ye,_re))+.062)
def xf(y): return min(.62,float(np.interp(y,_ye,_fe))-.028)
def door_z(x,y):
    z=float(lerpk(y,(.25,.40,.60,.74,.78,.90,.950,.972,.988),(.735,.748,.754,.754,.757,.766,.772,.782,.806)))
    top=float(lerpk(x,(-.62,-.2,.12,.34,.44,.60),(.700,.704,.712,.722,.735,.80))); arm=.064*S1(top-.150,top-.028,y)*(1-S1(top-.008,top+.010,y))*S1(.50,.30,x)*(1-.35*S1(.10,.36,x)); z-=arm
    pk=.030*S1(.27,.30,y)*(1-S1(.44,.475,y))*S1(.34,.20,x); z-=pk
    d=sdf_poly(REC,x,y); z+=.0070*S1(.002,-.008,d); z-=.0022*math.exp(-((d-.007)/.006)**2)
    z-=.010*S1(.50,.60,x)
    return z
def door(sg):
    S_='L' if sg<0 else 'R'
    with at_node('dpanel_'+S_,(.598,.5,sg*.888)): door_(sg,S_)
    # lit sill plate on the body side of the opening
    f=Fr((-.02,.2865,sg*.812),(sg,0,0),(0,0,-sg)); f=f if f.N[1]>0 else Fr(f.o,(-sg,0,0),(0,0,-sg)); box('step',f,1.02,.074,.006,'plastic_black',.002,.01); box('stepa',f.at(0,0,.006),.620,.044,.0016,'alu',.0006,.006); label('sill',f.at(0,0,.0078),.300,.030,.0004,'sill'); ctl('door%s.sill'%S_,f.at(0,0,.0076),.62,.050,.006)
def door_(sg,S_):
    xs=np.linspace(-.63,.62,66); ys=np.unique(np.concatenate([np.linspace(.262,.62,14),np.linspace(.62,.73,14),np.linspace(.74,.93,20),np.linspace(.935,.988,6)])); yy=[max(y,.262) for y in ys]; XM=A([[xr(y)+(xf(y)-xr(y))*(x+.63)/1.25 for y in yy] for x in xs]); P=A([[V(XM[i,j],y,sg*(door_z(XM[i,j],y)+.030*S1(.300,.262,y))) for j,y in enumerate(yy)] for i,x in enumerate(xs)])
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
    ctl(f'door{S_}.armrest',Fr(w(-.16,.705,.0),D(0,.8).X,(0,.35,-sg)) if Fr(w(-.16,.705,.0),D(0,.8).X,(0,.35,-sg)).N[1]>0 else Fr(w(-.16,.705,.0),-D(0,.8).X,(0,.35,-sg)),.34,.050,.012,back=.02)
    f=D(.275,.868,.0); plate('dh_b',f,rpoly([(-.088,-.020),(.088,-.027),(.088,.027),(-.088,.029)],.012,5),.0055,'plastic_satin',.0020,2); h=f.at(-.012*fx*-1,0,.0056); plate('dh_ring',h,rrect(.108,.040,.011),.0030,'satin',.0012,2,hole=rrect(.099,.031,.008)); box('dh_p',h.at(0,0,-.0002),.100,.032,.0006,'gloss',.0002,.008); ctl(f'door{S_}.handle',h.at(0,0,.0085),.096,.034,.006,back=.008); ihn=at_node('ihandle_'+S_,h.p(.034*fx,0,.001),'dpanel_'+S_); ihn.__enter__(); s=[(-.040,.0010),(-.030,.0055),(0,.0085),(.028,.0085),(.036,.0062),(.037,.0020)]; grid('dh_l',[[h.p(np.clip(x*fx,-.05,.05)+.010*-fx,y,n) for x,n in s] for y in(-.0125,-.0115,-.006,.006,.0115,.0125)],'satin',smooth=45,rev=fx>0); ihn.__exit__()
    lk=f.at(.066*fx,0,.0055); lkn=at_node('lock_'+S_,lk.o,'dpanel_'+S_,lk.X); lkn.__enter__(); box('lock_b',lk,.016,.036,.0022,'gloss',.0008,.003); label('lock',lk.at(0,0,.0024),.012,.030); lkn.__exit__(); ctl(f'door{S_}.unlock',lk.at(0,.0088,.0022),.018,.0172,.005); ctl(f'door{S_}.lock',lk.at(0,-.0088,.0022),.018,.0172,.005)
    # pull handle: satin double bar set in the armrest
    y0=.700; f=Fr(w(.225,.688,.004),D(0,.8).X,nrm(V(0,1,0))); 
    box('ph_p',f.at(0,.004,-.004),.262,.052,.0060,'gloss',.002,.006)
    for dy,hh in((.017,.0125),(-.004,.0110)): box('ph',f.at(0,dy,.001),.248,hh,.0105,'satin',.0040,.004)
    ctl(f'door{S_}.pull',f.at(0,.006,.0115),.250,.040,.006)
    # window switches on the armrest pad
    f=Fr(V(.150,.7135,sg*.716),(1,0,0),(0,0,-1)); f=f if f.N[1]>0 else Fr(f.o,(1,0,0),(0,0,1)); iy=1 if f.Y[2]*sg<0 else -1   # +Y*iy points into the cabin
    if sg<0:
        box('ws',f.at(-.034,0,0),.066,.052,.003,'gloss',.0012,.006); box('ms',f.at(.040,0,0),.066,.052,.003,'plastic_satin',.0012,.014)
        for id_,y_ in(('L',-.0125*iy),('R',.0125*iy)):
            q=f.at(-.034,y_,.003); 
            with at_node('sw_win'+id_,q.p(0,0,.001),'dpanel_L',(0,0,1)): box('wsw',q,.036,.0190,.0062,'plastic_satin',.0026,.004); label('winsw',q.at(-.004,0,.0062),.014,.008)
            ctl('window.'+id_,q.at(0,0,.006),.038,.0215,.006)
        m=f.at(.040,0,.003); lathe('mring',m.at(-.004,0,0),[(.0165,0),(.0168,.0018),(.0186,.0022),(.0194,.0010),(.0196,0)],'satin',40); 
        with at_node('mirpad',m.p(-.004,0,0),'dpanel_L',m.N): lathe('mpad',m.at(-.004,0,0),[(0,.0042),(.012,.0040),(.0150,.0030),(.0160,0)],'plastic_satin',36); label('mpad',m.at(-.004,0,.0043),.028,.028)
        for id_,x_,y_ in(('up',.0098,0),('dn',-.0098,0),('lt',0,-.0098*iy),('rt',0,.0098*iy)): ctl('mirror.'+id_,m.at(-.004+x_,y_,.0042),.0105 if y_ else .0095,.0105 if x_ else .0095,.004)
        for id_,y_ in(('L',-.0195*iy),('R',.0195*iy)):
            q=m.at(.0235,y_,0)
            with at_node('mirsel_'+id_,q.o,'dpanel_L',q.N): box('msel',q,.0110,.0110,.0032,'plastic_satin',.0009,.002); label('sel'+id_,q.at(0,0,.0033,rz=-pi/2 if iy>0 else pi/2),.009,.009)
            ctl('mirror.'+id_,q.at(0,0,.0032),.0130,.0130,.004)
    else:
        box('ws',f,.066,.040,.003,'gloss',.0012,.006); q=f.at(0,0,.003)
        with at_node('sw_winRp',q.p(0,0,.001),'dpanel_R',(0,0,1)): box('wsw',q,.036,.0200,.0062,'plastic_satin',.0026,.004); label('winsw',q.at(-.004,0,.0062),.014,.008)
        ctl('window.Rp',q.at(0,0,.006),.040,.0240,.006)
    # low storage pocket
    pf=D(-.16,.350,-.004); plate('pock',pf,rrect(.44,.115,.022),.030,'plastic_black',.008,3,hole=rrect(.408,.083,.014)); box('pockb',pf.at(0,0,.0005),.42,.095,.001,'gloss',.0003,.01); box('pockl',pf.at(0,-.022,.018),.41,.040,.010,'plastic_black',.004,.006); ctl(f'door{S_}.pocket',pf.at(0,.0,.030),.44,.115,.004)
    # speaker, grille, puddle lamp, pocket
    f=D(.435,.462,.002); lathe('spk',f,[(.086,-.004),(.086,.004),(.0815,.007),(.0785,.0055),(.0775,.001)],'plastic_satin',48); lathe('spkg',f,[(.0778,.0012),(.05,.005),(0,.0065)],'grille',40); ctl(f'door{S_}.speaker',f.at(0,0,.006),.156,.156,.005,'disc')
    box('refl',D(-.50,.33,.0),.05,.020,.002,'buckle_red',.0008,.003)
    f=D(-.10,.476,.002); 
    # sail trim with tweeter
    P=A([[V(.60,.984,sg*.803),V(.22,.984,sg*.806)],[V(.60,.990,sg*.800),V(.23,.992,sg*.803)],[V(.575,.998,sg*.797),V(.262,1.012,sg*.797)],[V(.530,1.006,sg*.794),V(.300,1.036,sg*.789)],[V(.480,1.018,sg*.790),V(.335,1.054,sg*.783)],[V(.420,1.040,sg*.785),V(.362,1.062,sg*.780)]])
    P=A([[a+(b-a)*u for u in np.linspace(0,1,8)] for a,b in P]); grid('sail',P,'plastic_black',smooth=60,rev=sg>0); q=(P[2,3]+P[2,4])/2; f=Fr(q+V(0,.004,-sg*.002),D(0,.8).X,(0,1,-sg*.32)); f=f if f.N[2]*sg<0 else Fr(f.o,-f.X,f.Y); lathe('twr',f,[(.0225,0),(.0228,.0026),(.0205,.0038),(.0198,.0010)],'plastic_satin',30); lathe('twt',f,[(.0200,.0012),(.012,.0032),(0,.0040)],'grille',28); ctl(f'door{S_}.tweeter',f.at(0,0,.004),.044,.044,.004,'disc')
# ---------- roof lining, pillars: follow the real shell, stop at the glass ----------
def lining():
    """pillar trims, headliner and rear quarters, laid out from the true edges of the glass"""
    T,K=car_tree(); lib.CARTREE=(T,K)
    def cv(P): P=A(P,float); s=np.concatenate([[0],np.cumsum(np.linalg.norm(np.diff(P,axis=0),axis=1))]); s/=s[-1]; return lambda t:np.stack([np.interp(t,s,P[:,k]) for k in range(3)],-1)
    def sm(P,n): # smooth resample
        c=spline(A(P,float),160); return cv(c)(np.linspace(0,1,n))
    WS=[(.549,.990,.808),(.52,1.001,.805),(.478,1.019,.797),(.411,1.055,.782),(.329,1.102,.761),(.245,1.151,.739),(.165,1.196,.719),(.09,1.237,.703),(.019,1.275,.689)]
    SG=[(.426,.990,.833),(.33,1.052,.812),(.245,1.102,.792),(.176,1.141,.776),(.118,1.173,.762),(.06,1.203,.748),(0,1.233,.737),(-.065,1.261,.728),(-.131,1.286,.720)]
    TOP=[(-.131,1.286,.720),(-.198,1.292,.717),(-.279,1.295,.714),(-.384,1.295,.711),(-.505,1.289,.709),(-.626,1.274,.708),(-.721,1.258,.708),(-.796,1.244,.708)]
    BF=[(-.693,.985,.830),(-.71,1.043,.807),(-.744,1.123,.767),(-.778,1.204,.728),(-.796,1.244,.708)]; BR=[(-.888,.985,.822),(-.894,1.03,.811),(-.909,1.08,.785),(-.925,1.139,.753),(-.936,1.18,.731),(-.945,1.215,.713)]
    QT=[(-.945,1.215,.713),(-1.03,1.190,.720),(-1.12,1.166,.722),(-1.203,1.146,.724),(-1.218,1.114,.742),(-1.211,1.080,.763),(-1.180,1.046,.785),(-1.20,.990,.778),(-1.34,.975,.762),(-1.55,.995,.742),(-1.74,1.022,.700)]; RS=[(-.945,1.268,.600),(-1.083,1.270,.566),(-1.20,1.240,.562),(-1.268,1.221,.560),(-1.384,1.188,.557),(-1.475,1.160,.554),(-1.567,1.131,.550),(-1.672,1.101,.538),(-1.735,1.085,.525)]
    cen=lambda p:V(p[0]*.55-.12,.98,0)
    def strip(name,Pa,Pb,n,m,bulge,mat,sg,lap=.007,inset=.004,smooth=80):
        a,b=sm(Pa,n),sm(Pb,n); rows=[]
        for p,q in zip(a,b):
            d=q-p; L=np.linalg.norm(d); d/=L; row=[]; mid=(p+q)/2; inn=cen(mid)-mid; inn-=d*(inn@d); inn/=np.linalg.norm(inn)
            for u in np.linspace(0,1,m): w=min(1,min(u,1-u)*L/.016); r=p-d*lap+d*(L+2*lap)*u+inn*(inset+bulge*(1-(1-w)**2)**.5); row.append(V(r[0],r[1],sg*r[2]))
            rows.append(row)
        return grid(name,A(rows),mat,smooth=smooth)
    def roofy(x,z):
        h=T.ray_cast(Vector((x,-z,1.0)),Vector((0,0,1)),1); return h[0].z if h[0] is not None and not K[h[2]] else None
    # headliner: follows the roof skin 22 mm below it and meets the glass edges
    side=cv(sm([(.030,1.283,.655),(.0,1.279,.695)]+TOP+[(-.86,1.232,.708),(-.945,1.215,.700),(-1.03,1.225,.640),(-1.083,1.268,.566)],80)); WT=[(.064,1.317,0),(.062,1.316,.182),(.055,1.311,.359),(.043,1.298,.541),(.030,1.283,.655)]; RT=[(-1.074,1.310,0),(-1.072,1.308,.166),(-1.069,1.304,.313),(-1.066,1.296,.426),(-1.064,1.286,.503),(-1.077,1.270,.566)]
    nu,nv=46,21; S_=side(np.linspace(0,1,nu)); Fv=cv(WT)(np.linspace(0,1,nv)); Rv=cv(RT)(np.linspace(0,1,nv)); H=np.zeros((nu,nv,3))
    for i in range(nu):
        u=i/(nu-1)
        for j in range(nv):
            v=j/(nv-1); x=(1-u)*Fv[j,0]+u*Rv[j,0]+v**3*(S_[i,0]-((1-u)*Fv[-1,0]+u*Rv[-1,0])); z=v*S_[i,2]; e=(1-v)*0+v; lin=(1-v)*((1-u)*1.317+u*1.31)+v*S_[i,1]
            y=roofy(x,z) if .012<u<.988 and v<.93 else None; edge=min(1,min(u,1-u)*22,(1-v)*9); yb=S_[i,1]-.004 if v>.999 else (Fv[j,1] if u<.5 else Rv[j,1])-.004
            H[i,j]=(x,y if y is not None else np.nan,z); H[i,j,1]=H[i,j,1]-.004-.020*edge if y is not None else np.nan
        H[i,-1]=S_[i]-V(0,.005,0)
    H[0]=Fv-V(-.004,.005,0); H[-1]=Rv-V(.004,.005,0)
    for i in range(nu):
        g=np.isnan(H[i,:,1]); H[i,g,1]=np.interp(np.arange(nv)[g],np.arange(nv)[~g],H[i,~g,1])
    from scipy.ndimage import gaussian_filter
    Y0=H[...,1].copy(); Yf=np.concatenate([Y0[:,:0:-1],Y0],1); Ys=gaussian_filter(Yf,(1.0,1.0),mode='nearest')[:,nv-1:]; w=np.clip(np.minimum(np.minimum(np.arange(nu),nu-1-np.arange(nu))[:,None]/3,(nv-1-np.arange(nv))[None]/2),0,1); H[...,1]=Y0*(1-w)+Ys*w
    for sg in(-1,1):
        grid('headl',H*V(1,1,sg),'headliner',smooth=85)
        strip('apil',WS,SG,30,11,.020,'plastic_black',sg); strip('arail',[(.019,1.275,.689),(.004,1.280,.692),(-.02,1.283,.695)],[(-.131,1.288,.722),(-.150,1.290,.721),(-.17,1.292,.720)],4,8,.010,'headliner',sg,lap=.010)
        strip('bpilu',BF,BR,18,11,.020,'plastic_black',sg); strip('cpil',RS,QT,44,13,.012,'headliner',sg,lap=.006); strip('qlow',[(-.885,1.034,.813),(-1.0,1.038,.806),(-1.10,1.043,.796),(-1.19,1.050,.785)],[(-.885,.978,.800),(-1.0,.978,.795),(-1.10,.978,.788),(-1.19,.978,.780)],10,6,.006,'plastic_black',sg,lap=.004)
def overhead():
    # visors
    for sg in(-1,1):
        S_='L' if sg<0 else 'R'; vn=at_node('visor_'+S_,(.030,1.306,sg*.335),axis=(0,0,1)); vn.__enter__()
        z0,z1=.115,.555; P=[]
        for u in np.linspace(0,1,12):
            z=z0+(z1-z0)*u; row=[]
            for v,n in((0,0),(.02,-.006),(.12,-.010),(.5,-.0115),(.9,-.010),(.98,-.006),(1,0),(.98,.004),(.02,.004)): x=.028-.150*v-.020*u*u; y=float(lerpk(x,(-.2,-.05,.03),(1.362,1.332,1.305)))-.050*u**2.2+n; row.append(V(x,y,sg*z))
            P.append(row)
        P=A(P); grid('visor',P,'headliner_l',cv=True,smooth=60,rev=sg<0)
        for k,rv in((0,sg<0),(-1,sg>0)): mesh('vis_e',P[k],[tuple(range(9)) if rv else tuple(reversed(range(9)))],'headliner_l')
        tube('vis_p',[P[0,1]+V(-.004,.004,-sg*.02),P[0,1]+V(-.004,.004,sg*.02)],.004,'plastic_satin',8)
        a_,b_=P[5,3],P[5,4]; nx=nrm(b_-a_); vf=Fr((a_+b_)/2+V(0,-.0005,0),(0,0,1),nx); vf=vf if vf.N[1]<0 else Fr(vf.o,(0,0,-1),nx); ctl('roof.visor'+S_,vf.at(0,0,0),.40,.110,.045)
        a_,b_=P[5,7],P[5,8]; mid_=P[5].mean(0)+V(0,.0085,0); hf=Fr(mid_,(0,0,1),-nx); hf=hf if hf.N[1]>0 else Fr(mid_,(0,0,-1),-nx); box('vmf',hf,.170,.072,.003,'plastic_satin',.001,.006); box('vmg',hf.at(0,0,.0030),.140,.050,.0006,'mirror',.0002,.003)
        with at_node('vanity_'+S_,hf.p(0,.030,.0036),'visor_'+S_,(0,0,1)): box('vmc',hf.at(0,0,.0036),.150,.060,.0026,'headliner_l',.001,.005)
        ctl('roof.vanity'+S_,hf.at(0,0,.006),.150,.060,.006); vn.__exit__()
    # overhead console with map lamps
    f=Fr((-.075,1.352,0),(0,0,1),(1,-.12,0)); f=f if f.N[1]<0 else Fr((-.075,1.352,0),(0,0,-1),(1,-.12,0)); box('ohc',f,.165,.150,.016,'plastic_black',.006,.022); 
    fs=1 if f.X[2]>0 else -1
    for S_,x in(('L',-.040*fs),('R',.040*fs)):
        box('lampr',f.at(x,.030,.0155),.062,.050,.0016,'plastic_satin',.0008,.012); box('lamp',f.at(x,.030,.0160),.052,.040,.0024,'lamp_'+S_,.0010,.010); ctl('roof.map'+S_,f.at(x,.030,.018),.056,.044,.005)
    with at_node('glasses',f.p(0,-.006,.012),axis=(0,0,1)):
        box('ohg',f.at(0,-.034,.0155),.118,.056,.0034,'plastic_satin',.0014,.010); box('ohgt',f.at(0,-.034,-.024),.100,.044,.038,'felt' if 'felt' in lib.MATS else 'rubber',.002,.006,back=True)
    ctl('roof.glasses',f.at(0,-.034,.019),.118,.056,.005)
    # mirror
    c=V(.165,1.205,-.008); n=nrm(V(-1,-.12,-.20)); X=nrm(np.cross((0,1,0),n)); f=Fr(c,X,(0,1,0)); f=f if f.N@n>0 else Fr(c,-X,(0,1,0)); o=rpoly([(-.128,.026),(-.110,.034),(.110,.034),(.128,.026),(.122,-.024),(.100,-.033),(-.100,-.033),(-.122,-.024)],.012,4)
    mn=at_node('mirror',f.p(0,0,-.040)); mn.__enter__(); ctl('roof.mirror',f.at(0,0,.003),.246,.062,.005); bk=ccw(o); m=len(bk); R=[f.p(bk[:,0]*k,bk[:,1]*k,np.full(m,z)) for k,z in((1,0),(1.015,-.008),(.97,-.022),(.80,-.036),(.45,-.044))]; grid('mir_h',A(R),'plastic_satin',cv=True,rev=False,smooth=70); mesh('mir_hb',R[-1],[tuple(range(m))],'plastic_satin'); plate('mir_r',f,o,.003,'plastic_satin',.0012,2,hole=inset(o,.0045)); plate('mir_g',f.at(0,0,.0004),inset(o,.004),.0012,'mirror',.0003,1); mn.__exit__()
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
        f=Fr(V(-.707,.72,sg*.717),(1,0,0) if sg<0 else (-1,0,0),(0,1,0)); box('tong',f,.050,.034,.008,'plastic_satin',.003,.006); box('tongm',f.at(0,-.034,.002),.024,.040,.0025,'chrome',.0008,.002); ctl('belt.'+('L' if sg<0 else 'R'),f.at(0,-.008,.008),.056,.075,.006)
        # B-pillar lower trim
        grid('bpil',A([[V(x,y,sg*(.752-.010*sin(pi*(x+.82)/.195)+.045*S1(.90,1.0,y))) for y in np.linspace(.26,.995,14)] for x in np.linspace(-.82,-.625,8)]),'plastic_black',rev=sg<0,smooth=70)
def build(): floor(); pedals(); door(-1); door(1); lining(); overhead(); rear(); belts()
