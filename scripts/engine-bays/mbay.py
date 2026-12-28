"""Engine bay of Ian's 2022 Mustang GT, laid out from his own photo (positions solved with cam_ian)."""
from bay import *
from scipy.interpolate import PchipInterpolator as PCH
FL=flat(0,0,0)
xz=lambda p:A([(-z,-x) for x,z in p])
S1=lambda a,b,x:(lambda t:t*t*(3-2*t))(np.clip((np.asarray(x,float)-a)/(b-a),0,1))
def loc(x,y,z): return V(x,y,z)
def mir(p): return [(x,-z) for x,z in p]
SHUT=np.load('/home/claude/eng/mus_raw.npy'); SHUT=SHUT[~np.isnan(SHUT).any(1)]
shz=PCH(*(lambda a:(a[:,0],a[:,1]))(A(sorted({round(float(p[0]),3):(float(p[0]),float(p[2])) for p in SHUT if p[2]>.62}.values()))))   # |z| of the shut line at x
shy=PCH(*(lambda a:(a[:,0],a[:,1]))(A(sorted({round(float(p[0]),3):(float(p[0]),float(p[1])) for p in SHUT if p[2]>.62}.values()))))
frx=PCH(*(lambda a:(a[:,0],a[:,1]))(A(sorted({round(float(p[2]),3):(float(p[2]),float(p[0])) for p in SHUT if p[2]<.60}.values()))))   # x of the front shut line at |z|
fry=PCH(*(lambda a:(a[:,0],a[:,1]))(A(sorted({round(float(p[2]),3):(float(p[2]),float(p[1])) for p in SHUT if p[2]<.60}.values()))))
# ======================================================================= engine
def cover_h(X,Y):
    x,z=-np.asarray(Y),-np.asarray(X); a=np.abs(z); h=.888-.050*S1(.20,.46,a)-.012*S1(.10,.22,a); h=h+.010*S1(1.55,1.05,x); h=h-.050*np.clip((x-1.546)/.034,0,1)-.003*np.clip((x-1.538)/.010,0,1); return h
def engine():
    with part('engine'):
        P=[(1.572,.448),(1.420,.447),(1.300,.395),(1.170,.300),(1.084,.231),(1.012,.125)]; D=[(1.050,-.118),(1.110,-.235),(1.205,-.290),(1.322,-.436),(1.392,-.440),(1.446,-.362),(1.500,-.300),(1.570,-.270)]
        out=P+[(1.012,.112),(1.300,.114),(1.428,.110),(1.404,.068),(1.06,.066),(1.052,.052),(1.052,-.040),(1.06,-.046),(1.340,-.040),(1.425,-.098),(1.300,-.108),(1.050,-.108)]+D+[(1.578,-.18),(1.580,0),(1.580,.25)]
        o=rpoly(xz(out),[.03,.03,.03,.03,.03,.012,.006,.02,.022,.022,.004,.006,.006,.004,.02,.022,.02,.006,.02,.03,.03,.02,.02,.03,.03,.035,.0,.0,.0],5)
        gr=lambda pts,w=.0046,d=-.0030:(band(xz(pts),w,2),d,.0011)
        F=[]
        # passenger side: long step lines, lettering strip, sloped gills and the oil filler well
        F+=[gr([(1.105,.228),(1.548,.232)],.0044,-.003), gr([(1.075,.200),(1.545,.198)]), gr([(1.293,.200),(1.293,.182)],.003), gr([(1.420,.198),(1.420,.182)],.003), gr([(1.340,.252),(1.415,.385)],.004,-.003)]
        F+=[(rpoly(xz([(1.318,.176),(1.318,.146),(1.532,.140),(1.532,.176)]),.004,3),-.0030,.0016)]
        for k in range(3): x0=1.180+.043*k; F.append((rpoly(xz([(x0,.246),(x0+.040+.006*k,.300+.022*k),(x0+.054+.006*k,.300+.022*k),(x0+.020,.246)]),.004,3),.0040,.0030))
        F+=[(A([(-.380+.0455*cos(t),-1.505+.0455*sin(t)) for t in np.linspace(0,2*pi,44,endpoint=False)]),-.0190,.0060)]
        # driver side
        F+=[gr([(1.110,-.222),(1.548,-.244)],.0044,-.003), gr([(1.075,-.186),(1.545,-.190)]), gr([(1.300,-.190),(1.300,-.150)],.003), gr([(1.182,-.114),(1.210,-.148),(1.545,-.146)],.003)]
        F+=[(rpoly(xz([(1.272,-.150),(1.268,-.180),(1.532,-.184),(1.532,-.156)]),.004,3),-.0030,.0016)]
        F+=[(rpoly(xz([(1.262,-.262),(1.300,-.350),(1.340,-.415),(1.388,-.420),(1.432,-.345),(1.492,-.284),(1.500,-.262)]),[.008,.02,.02,.02,.02,.01,.006],4),.0095,.0045), gr([(1.165,-.232),(1.200,-.268)],.003)]
        # centre spine: raised web widening into the badge plinth
        sp=rpoly(xz([(1.056,.050),(1.330,.052),(1.402,.060),(1.462,.106),(1.560,.110),(1.560,-.110),(1.470,-.106),(1.372,-.040),(1.330,-.034),(1.056,-.036)]),[.004,.02,.03,.02,.012,.012,.02,.03,.02,.004],4); F.append((sp,.0120,.0085))
        F+=[(rpoly(xz([(1.488,.094),(1.546,.096),(1.546,-.096),(1.482,-.092)]),.010,4),.0065,.0040)]
        relief('cover',FL,o,'ptex',F,(),cover_h,0,.062,.0085,area=1.4e-4,smooth=50,sidemat=None,step=.018,seg=3,lines=[[(-1,-q),(1,-q)] for q in(1.538,1.547)])
        hh=lambda x,z:float(cover_h(-z,-x))
        # silver badge: brushed plate, dark numerals, small red dot (text comes from the label atlas)
        e=Fr(V(1.522,hh(1.522,0)+.0185,.004),V(0,-.012,-1),V(-1,.03,0)); e=Fr(V(1.522,hh(1.510,0)+.0178,.004),V(.03,0,-1),V(-1,.10,0)); box('badge',e,.156,.044,.0040,'emblem',.0012,.009,3); dec('badge50',e.at(0,0,.0044),.150,.0400)
        # moulded lettering in the two strips
        for z in(.158,-.168):
            n0=len(OB); text('cvt',Fr(V(1.425,-.0028,z),V(1,0,0),V(0,0,-1)) if 0 else Fr(V(1.425,-.0028,z),V(-1,0,0),V(0,0,1)),'POWERED BY FORD',.0150,.0014,'ptex',1.0,.06); drape(n0,cover_h)
        # oil filler cap down in its well
        c=flat(1.505,hh(1.505,.380)-.0185,.380); lathe('ofc',c,[(0,.0060),(.020,.0062),(.0240,.0050),(.0300,.0046),(.0345,.0030),(.0350,-.012)],'psatin',40); plate('ofg',c.at(0,0,.0055,rz=.5),rrect(.046,.011,.004,3),.0105,'psatin',.002,2); dec('oilcap',c.at(0,0,.0066),.050,.050)
        # intake runners showing through the two slots
        for z0,s in((.090,1),(-.076,-1)):
            for k in range(4):
                x=1.118+.083*k+(.012 if s<0 else 0); hose('run',[(x,.800,z0-s*.060),(x,.846,z0-s*.034),(x,.862,z0),(x,.846,z0+s*.036),(x,.795,z0+s*.066)],.0315,'psmooth',18,5,caps=False)
                tube('rib',[V(x,.8785,z0-s*.020),V(x,.8795,z0),V(x,.8785,z0+s*.020)],.0022,'psmooth',6)
        box('plenum',flat(1.24,.70,.008),.10,.50,.135,'psmooth',.02,.03,3)
        # under the cover: long block, heads and cam covers as dark castings
        box('block',flat(1.21,.30,0),.44,.62,.32,'iron',.02,.03)
        for s in(-1,1):
            f=Fr(V(1.24,.640,s*.255),V(0,s*.62,-1)*1.,V(-1,0,0)); f=Fr(V(1.24,.610,s*.262),nrm(V(0,s*.55,-1)),V(-1,0,0)); box('cam',f,.225,.58,.105,'psatin',.012,.03,3)
            for x in(1.02,1.18,1.34,1.48): bolt(f.at(.098,-(x-1.24),.105),.005,.005,'zinc')
            hd=Fr(V(1.24,.50,s*.225),nrm(V(0,s*.55,-1)),V(-1,0,0)); box('head',hd,.20,.56,.12,'cast',.01,.02)
        accessory()
def accessory():
    """front of the engine: pulleys, belt, alternator, water pump. Sits in shadow below the cover and duct"""
    X=1.565; f=lambda y,z,x=X:Fr(V(x,y,z),V(0,0,-1),V(0,1,0))
    box('fcov',Fr(V(1.520,.500,0),V(0,0,-1),V(0,1,0)),.42,.44,.030,'cast',.006,.05,3)
    PU=[(.345,0,.082,'iron'),(.545,.030,.066,'blackmet'),(.560,-.175,.030,'pdark'),(.430,-.165,.036,'pdark'),(.655,.205,.030,'alu'),(.470,.180,.055,'blackmet')]
    for y,z,r,m in PU: lathe('pul',f(y,z),[(0,.012),(r*.30,.012),(r*.34,.006),(r*.80,.004),(r*.86,.018),(r*.90,.022),(r*.94,.0215),(r*.92,.017),(r*.95,.012),(r*.92,.008),(r*.95,.002),(r*.90,-.004),(r*.5,-.006)],m,36); bolt(f(y,z).at(0,0,.012),.008,.007)
    path=[(.345-.078,0),(.40,-.079),(.395,-.165),(.43,-.204),(.50,-.150),(.56,-.207),(.594,-.175),(.609,.010),(.690,.195),(.675,.232),(.47,.237),(.33,.082)]; P=[(X+.012,y,z) for y,z in path]
    pl=ring(unary_union([Point(z,y).buffer(r*.955) for y,z,r,m in PU]).convex_hull); P=A([(X+.012,y,z) for z,y in dens(pl,.02)]); tube('belt',P,1.,'rubber',4,closed=True,up=(1,0,0),sect=[(.0022,.012),(-.0022,.012),(-.0022,-.012),(.0022,-.012)],smooth=30)
    a=f(.655,.205,1.535); lathe('alt',a,[(0,.012),(.060,.010),(.066,.002),(.068,-.020),(.068,-.105),(.060,-.118),(0,-.120)],'cast',36)
    for k in range(20): t=2*pi*k/20; box('afin',a.at(.050*cos(t),.050*sin(t),.0075,rz=t),.020,.0036,.005,'void',.0005,.001)
# ======================================================================= intake
BOX_Y=.862
def intake():
    with part('throttle'):
        c=V(1.560,.752,.004); ax=nrm(V(1,.10,-.10)); f=facing(c,ax); lathe('tb',f,[(.036,.0),(.050,.0),(.054,.004),(.054,.030),(.050,.034),(.049,.052),(.044,.054)],'alu',44); plate('tbf',f.at(0,0,-.012),rpoly([(-.058,-.050),(.058,-.050),(.058,.050),(-.058,.050)],.014,5),.016,'alu',.002,2)
        for sx in(-1,1):
            for sy in(-1,1): bolt(f.at(sx*.047,sy*.040,.004),.0045,.005,'zinc')
        mo=f.at(.070,-.006,.004); plate('tbm',mo,rrect(.040,.074,.010,4),.040,'pdark',.004,2); conn(Fr(mo.p(.0,.040,.020),mo.X,mo.N),.024,.018,.030,'pgrey',wires=3); hose('tbw',[mo.p(0,.070,.020),mo.p(-.01,.085,.0),mo.p(-.03,.08,-.05)],.0045,'loom')
        band_clamp(f.p(0,0,.044),ax,.0535,.012,'steel',2.2)
    with part('intake'):
        # curved black inlet tube, ribbed coupling and cuff
        P=[c+ax*.040,c+ax*.075,V(1.690,.772,-.024),V(1.733,.780,-.068),V(1.748,.786,-.118),V(1.750,.788,-.150)]; Q=spline(P,34); u=np.linspace(0,1,34); R=np.interp(u,[0,.10,.35,.7,1],[.052,.0555,.0600,.0625,.0625]); tube('duct',Q,R,'ptex',36,caps=False,smooth=60)
        lathe('d0',facing(c+ax*.040,ax),[(.0555,-.004),(.0570,-.002),(.0570,.012),(.0545,.015)],'psatin',36)
        a0=V(1.750,.788,-.150); a1=V(1.744,.790,-.262); d=a1-a0; L=np.linalg.norm(d); n=[(0,.0625)]
        for k in range(4): s=.016+.0185*k; n+=[(s-.0075,.0628),(s-.0045,.0685),(s,.0705),(s+.0045,.0685),(s+.0075,.0628)]
        n+=[(.086,.0640),(.088,.0655),(L,.0655)]; tube('bellow',[a0+d*s/L for s,_ in n],[r for _,r in n],'rubber',40,caps=False,smooth=55)
        for s in(.094,): band_clamp(a0+d*s/L,d,.0655,.0115,'steel',.9)
        band_clamp(a0+d*.001/L-0*d,d,.0632,.010,'steel',2.6)
        # moulded port boss with the crankcase hose and its quick connector
        bn=nrm(V(.74,.62,.26)); bp=V(1.704,.776,-.040)+bn*.078; g=facing(bp-bn*.006,bn); lathe('boss',g.at(0,0,-.030),[(.032,0),(.027,.016),(.0215,.030),(.0180,.036),(.0165,.036),(.0165,.030),(.009,.030)],'ptex',30); lathe('nip',g,[(.0075,-.006),(.0075,.014),(.009,.016),(.009,.019),(.0055,.020)],'psatin',18)
        q0=g.p(0,0,.016); hose('pcv',[q0,q0+V(-.004,.014,.024),V(1.735,.850,.052),V(1.680,.846,.078),V(1.620,.815,.088),V(1.570,.775,.086)],.0092,'rubhose',12)
        qf=facing(q0+V(-.003,.009,.014),nrm(V(-.2,.5,.85))); box('qc',qf.at(0,0,-.012),.031,.025,.026,'white',.003,.004); box('qct',qf.at(0,.012,-.004),.012,.006,.012,'pdark',.001,.001)
        airbox()
def lid_h(X,Y): x,z=-np.asarray(Y),-np.asarray(X); return .878-.044*np.clip((x-1.655)/.275,0,1)-.010*np.clip((-.575-z)/.145,0,1)
def airbox():
    LID=[(1.440,-.400),(1.434,-.590),(1.472,-.690),(1.540,-.722),(1.640,-.655),(1.790,-.553),(1.922,-.520),(1.928,-.336),(1.878,-.258),(1.822,-.206),(1.612,-.220),(1.538,-.262)]; ro=[.03,.045,.05,.045,.05,.04,.028,.035,.05,.05,.05,.045]
    o=rpoly(xz(LID),ro,6); step_in=off(o,-.030); 
    WIN=rpoly(xz([(1.636,-.384),(1.652,-.584),(1.730,-.560),(1.846,-.478),(1.842,-.352),(1.790,-.306),(1.708,-.312)]),[.016,.020,.02,.018,.018,.016,.016],5); GL=off(WIN,-.016)
    step_in=ring(poly(off(o,-.028)).union(poly(off(WIN,.022))).buffer(.006).buffer(-.006).intersection(poly(o).buffer(-.004))); F=[(step_in,.0125,.0115),(off(WIN,.008),.0035,.0045),(WIN,-.0075,.0060)]
    # soft crease running from the window corners to the rim, as on the moulded lid
    F+=[(band(xz([(1.470,-.44),(1.600,-.300)]),.006,2),-.0015,.0025)]
    relief('lid',FL,o,'ptex2',F,[GL],lid_h,0,.030,.0050,area=3e-4,smooth=46,step=.02,seg=3,hdepth=.010,lines=[xz([(1.655,-.10),(1.655,-.80)]),xz([(1.40,-.575),(2.0,-.575)])])
    # stepped flange below the lid, then the enclosed housing
    relief('flg',flat(0,-.0305,0),off(o,.0035),'psatin',(),[off(o,-.012)],lid_h,0,.0055,.0015,area=6e-4,step=.03)
    lo=off(o,-.010); lp=A(lo); rows=[]
    for y,ins in((.802,0),(.780,.004),(.700,.018),(.600,.040),(.560,.055)): q=lib.inset(lp,ins); rows.append(np.column_stack([-q[:,1],np.full(len(q),y),-q[:,0]]))
    grid('tub',A(rows),'psatin',cv=True,rev=True,smooth=50); q=rows[-1]; mesh('tubb',q,[tuple(range(len(q)))],'psatin')
    for x,z in((1.458,-.416),(1.456,-.632),(1.597,-.262),(1.788,-.238),(1.902,-.352),(1.900,-.500),(1.690,-.612)): torx(facing(V(x,float(lid_h(-z,-x))+.0008,z),(0.03,1,0)),.0072,'steel')
    # clear window set below the lid, on a seated gasket, with the pleated filter lying beneath it
    relief('gask',flat(0,-.0095,0),off(GL,.007),'rubber',(),[off(GL,-.0015)],lid_h,0,.002,.0006,area=1,step=.03)
    v=dens(off(GL,.003),.03); mesh('win',FL.p(v[:,0],v[:,1],lid_h(v[:,0],v[:,1])-.0082),[tuple(range(len(v)))],'window',smooth=180)
    b=off(GL,.014); q=dens(b,.02); H0=lid_h(q[:,0],q[:,1]); rows=[FL.p(q[:,0],q[:,1],H0-.0115),FL.p(q[:,0],q[:,1],H0-.062)]; grid('well',A(rows),'psmooth',cv=True,smooth=60)
    # filter: a low cylinder lying across the box, pleats running round it, black end cap toward the engine
    c0=V(1.752,.759,-.330); c1=V(1.742,.759,-.508); ax=nrm(c1-c0); f=facing(c0,ax); n=176; R0,R1=.0930,.0835; th=np.linspace(0,2*pi,n,endpoint=False); r=np.where(np.arange(n)%2==0,R0,R1); L=np.linalg.norm(c1-c0)
    P=A([[f.p(rr*cos(t),rr*sin(t),s) for s in(.012,L*.5,L-.010)] for t,rr in zip(th,r)]); grid('pleats',P,'pleat',cu=True,smooth=0)
    for s in(.075,.150):   # wire screen bands
        tube('wire',[f.p((R0+.0008)*cos(t),(R0+.0008)*sin(t),s) for t in np.linspace(0,2*pi,48,endpoint=False)],.0007,'mesh',4,closed=True,up=tuple(ax))
    lathe('fcap0',f,[(0,-.004),(.080,-.004),(.093,.0),(.0955,.005),(.0955,.013),(.092,.016)],'rubber',44); lathe('fcap1',facing(c1,-ax),[(0,-.002),(.084,-.002),(.0935,.002),(.0950,.007),(.0935,.012)],'rubber',44)
    relief('bfloor',flat(0,.560,0),off(o,-.07),'psmooth',(),(),None,0,0,0,area=.01)
    # sensor on the tube side of the box and its lead
    s=facing(V(1.640,float(lid_h(.232,-1.640))-.030,-.232),(.15,.55,.85)); box('maf',s.at(0,0,-.010),.034,.024,.022,'pdark',.002,.003); conn(s.at(0,0,.010),.022,.016,.030,'pdark',wires=4); hose('mafw',[s.p(0,0,.045),V(1.612,.850,-.170),V(1.575,.820,-.140),V(1.540,.760,-.150)],.0045,'loom')
    # mounts and the grommet at the front corner
    g=facing(V(1.940,.778,-.425),(.05,1,0)); lathe('gro',g,[(0,.004),(.006,.004),(.0075,.002),(.013,.002),(.015,.008),(.0245,.009),(.0275,.005),(.0275,-.010)],'rubber',30)
# ======================================================================= coolant bottle
def bottle():
    with part('coolant'):
        C=V(1.757,.742,.208); a,b,h=.090,.168,.066   # half sizes: x, z, y
        nu,nv=150,60; Z=[]
        for i in range(nu+1):
            w=-1+2*i/nu; ww=np.sign(w)*(1-(1-abs(w))**1.55); z=C[2]+b*ww; k=max(0,1-abs(ww)**2.7)**(1/2.7); gr=sum(math.exp(-((z-g)/.0048)**2) for g in(.130,.186,.246,.304))*(.0095 if k>.35 else 0); rows=[]
            for j in range(nv):
                t=2*pi*j/nv; e=2.5; c_,s_=cos(t),sin(t); r=(abs(c_)**e+abs(s_)**e)**(-1/e); x=(a*k-gr)*r*c_; y=(h*(.18+.82*k)*k**.15-gr)*r*s_ if k>0 else 0
                sh=.014*math.exp(-((z-.222)/.085)**4)*max(0,s_)*S1(.35,-.6,x/a) if k>.2 else 0     # raised shoulder that carries the filler neck
                x+=.010*(z-C[2])*-1; rows.append((C[0]+x,C[1]+y+sh,z))
            Z.append(rows)
        grid('bottle',A(Z),'bottle',cv=True,rev=True,smooth=80)
        # mould parting line and a coolant level inside
        tube('part',[V(C[0]+(a*k_+.0006)*sx,C[1],z) for sx,k_,z in [(1,max(0,1-abs(w)**2.7)**(1/2.7),C[2]+b*w) for w in np.linspace(-.985,.985,40)]+[(-1,max(0,1-abs(w)**2.7)**(1/2.7),C[2]+b*w) for w in np.linspace(.985,-.985,40)]],.0014,'bottle',5,closed=True)
        cap=flat(1.692,.812,.218); lathe('neck',cap,[(.0275,-.022),(.0275,.0),(.0290,.002),(.0290,.006)],'bottle',32)
        n=48; th=np.linspace(0,2*pi,n,endpoint=False); prof=[(.0315,.004),(.0325,.006),(.0325,.026),(.0305,.0295),(.0265,.0305)]; P=A([[cap.p((r+(.0011 if (i%4<2 and 1<=j<=2) else 0))*cos(t),(r+(.0011 if (i%4<2 and 1<=j<=2) else 0))*sin(t),z) for j,(r,z) in enumerate(prof)] for i,t in enumerate(th)]); grid('cap',P,'psatin',cu=True,smooth=32); mesh('capt',P[:,-1],[tuple(range(n))],'psatin'); dec('coolcap',cap.at(0,0,.0308),.050,.050)
        for z in(.262,.138): # feet bolted to the radiator support
            f=Fr(V(1.850,.728,z),V(0,0,-1),V(-.75,.66,0)); plate('foot',f,rrect(.042,.052,.005,3),.0055,'bottle',.0015,1,back=True); bolt(f.at(0,-.004,.0055),.0068,.0055,'zinc')
        # overflow hoses with silver fittings
        n1=facing(V(1.699,.806,.128),(0,1,-.1)); lathe('f1',n1,[(.008,-.006),(.008,.010),(.0105,.012),(.0105,.018),(.0075,.020),(.0075,.030)],'alubright',18); box('f1c',n1.at(0,0,.009),.024,.020,.012,'zinc',.002,.004); hose('h1',[n1.p(0,0,.026),n1.p(0,0,.050)+V(-.02,.0,-.004),V(1.610,.818,.130),V(1.570,.780,.150)],.0072,'rubhose')
        n2=facing(V(1.826,.790,.118),(.75,.65,-.05)); lathe('f2',n2,[(.007,-.008),(.007,.006),(.0095,.008),(.0095,.016),(.0070,.018)],'alubright',18); hose('h2',[n2.p(0,0,.010),n2.p(0,0,.034),V(1.888,.796,.098),V(1.920,.760,.086),V(1.925,.700,.082)],.0082,'hoseclear',14); lathe('f2b',facing(V(1.866,.806,.106),(.8,-.1,-.2)),[(.0092,-.009),(.0100,-.007),(.0100,.007),(.0092,.009)],'alubright',18)
# ======================================================================= cooling pack and front cover
def front():
    X=1.898
    # radiator, fan shroud and top tank
    box('rad',Fr(V(1.905,.500,0),V(0,0,-1),V(0,1,0)),.76,.40,.030,'core',.002,.01); box('tank',Fr(V(1.880,.712,0),V(0,0,-1),V(-1,0,0)),.80,.052,.024,'pdark',.006,.012,3)
    tube('tankline',[V(1.862,.742,z) for z in np.linspace(.372,-.38,12)],.0032,'alubright',8)
    for z in np.linspace(.34,-.36,7): box('tk',flat(1.866,.735,z),.022,.016,.010,'pdark',.002,.002)
    fs=Fr(V(1.866,.500,0),V(0,0,-1),V(0,1,0)); holes=[A([(s*.180+.158*cos(t),.158*sin(t)) for t in np.linspace(0,2*pi,40,endpoint=False)]) for s in(-1,1)]; f=Fr(V(1.866,.500,0),V(0,0,1),V(0,1,0)); relief('shroud',f,rrect(.76,.40,.03,4),'pdark',(),holes,None,0,.020,.004,area=.004,hdepth=.02)
    for s in(-1,1):
        h=f.at(s*.180,0,.004); lathe('hub',h,[(0,.022),(.042,.020),(.046,.0),(.046,-.010)],'psatin',26)
        for k in range(9): t=2*pi*k/9; b=h.at(.098*cos(t),.098*sin(t),.0,rz=t).at(0,0,0,rx=.45); plate('bl',b,rrect(.112,.040,.012,3),.003,'psatin',.001,1,back=True)
        for k in range(4): t=pi/4+pi/2*k; tube('arm',[h.p(.044*cos(t),.044*sin(t),.012),h.p(.160*cos(t+.2),.160*sin(t+.2),.012)],.005,'pdark',6)
    # upper radiator hose from the engine to the passenger corner, clamped
    hose('uhose',[(1.600,.700,.150),(1.650,.715,.235),(1.700,.690,.330),(1.790,.700,.392),(1.862,.712,.392)],.0225,'rubhose',18); spring_clamp(V(1.835,.708,.393),(1,.1,0),.0228); 
    hose('lhose',[(1.600,.560,-.120),(1.680,.600,-.090),(1.770,.660,-.060),(1.820,.640,-.040),(1.870,.560,-.010)],.0190,'rubhose',16); hose('hh',[(1.560,.690,-.150),(1.660,.735,-.110),(1.760,.728,-.060),(1.830,.700,-.110),(1.872,.690,-.200)],.0105,'rubhose',12)
    # the big moulded cover over the radiator support
    HX=lambda X,Y:.782-.060*np.clip(np.abs(X)/.55,0,1)**2-.006*S1(-2.05,-2.20,Y)
    zz=np.linspace(-.590,.590,41); fr_=[(float(frx(min(abs(z),.555)))-.018-(.10*(abs(z)-.555)/.035 if abs(z)>.555 else 0),z) for z in zz]
    out=[(1.930,.392),(1.958,.440),(1.972,.520),(1.990,.598),(2.060,.600)]+fr_[::-1]+[(2.075,-.600),(1.998,-.598),(1.972,-.530),(1.955,-.470),(1.944,-.400),(1.930,-.375)]
    o=ring(poly(xz(out)).buffer(-.012,quad_segs=4).buffer(.012,quad_segs=4))
    PK=rpoly(xz([(2.036,.092),(2.040,-.092),(2.066,-.108),(2.170,-.112),(2.176,.110),(2.060,.108)]),.012,4)
    CR=rpoly(xz([(2.062,.076),(2.062,.044),(2.044,.040),(2.044,-.034),(2.058,-.040),(2.058,-.058),(2.112,-.058),(2.112,-.036),(2.170,-.030),(2.170,.074)]),.007,3)
    F=[(PK,-.0240,.0140),(rpoly(xz([(1.936,.322),(2.004,.326),(2.004,-.350),(1.936,-.360)]),.008,4),-.0085,.0060),(rpoly(xz([(1.945,.120),(1.996,.122),(1.996,-.340),(1.945,-.340)]),.005,3),.0045,.0035)]
    F+=[(rpoly(xz([(2.030,.545),(2.018,.365),(2.040,.338),(2.088,.340),(2.106,.362),(2.100,.540)]),[.02,.03,.02,.02,.02,.02],5),.0200,.0150),(rpoly(xz([(2.006,-.436),(2.020,-.545),(2.064,-.515),(2.112,-.430),(2.128,-.352),(2.084,-.336)]),[.03,.02,.03,.03,.02,.02],5),.0230,.0180)]
    for z in(-.505,-.400,-.292,-.192,-.100,.006,.107,.198,.288,.380,.466,.535):
        x=float(frx(abs(z)))-.040; w=.040 if z in(-.505,-.292,-.100,.107,.288,.466,.535) else 0
        if w: F.append((rrect(w,.022,.003,3,cx=-z,cy=-x),.0050,.0030))
    SQ=[(2.127,.138),(2.132,-.140)]
    for x,z in SQ: F+=[(rrect(.032,.030,.004,3,cx=-z,cy=-x),.0032,.0015)]
    relief('fcover',FL,o,'ptex',F,[CR]+[rrect(.017,.015,.002,3,cx=-z,cy=-x) for x,z in SQ],HX,0,.030,.0060,area=2.2e-4,smooth=48,step=.022,hdepth=.030)
    hx=lambda x,z:float(HX(-z,-x))
    for x,z in((2.158,.426),(2.183,.198),(2.186,-.192),(2.160,-.445),(1.972,-.423),(1.970,.392)): clip(facing(V(x,hx(x,z)-.001,z),(.05,1,0)),.0105)
    dec('warnicons',Fr(V(1.970,hx(1.970,-.290)-.0035+.0005,-.290),V(0,0,-1),V(-1,0,0)),.086,.048,'dark')
    for x,z in((1.924,.382),): g=facing(V(x,.792,z),(.05,1,0)); lathe('gro',g,[(0,.004),(.006,.004),(.0075,.002),(.015,.002),(.017,.010),(.0290,.011),(.0330,.006),(.0330,-.012)],'rubber',32)
    # front bulb seal
    zz=np.linspace(-.600,.600,61); ps=[V(float(frx(min(abs(z),.555)))-.021-(max(0,abs(z)-.555)*1.3),float(fry(min(abs(z),.555)))-.018-max(0,abs(z)-.555)*.25,z) for z in zz]; tube('fseal',ps,.0098,'rubber',12); ribbonish=[p+V(-.012,-.010,0) for p in ps]; tube('fsealb',ribbonish,1.,'rubber',4,sect=[(.010,.002),(-.010,.002),(-.010,-.002),(.010,-.002)])
    latch(2.100,.746,.012)
def latch(x,y,z):
    b=Fr(V(x,y-.052,z),V(0,0,-1),V(-1,0,0)); box('lwell',b.at(0,0,-.030),.150,.170,.004,'void',.0005,.004); plate('lpl',b,rpoly([(-.052,-.050),(.052,-.050),(.046,.048),(-.046,.048)],.010,3),.004,'blackmet',.001,1)
    for s in(-1,1): bolt(b.at(s*.036,-.034,.004),.006,.005,'zinc')
    w=Fr(V(x-.004,y-.048,z),V(0,0,-1),V(0,1,0)); hk=rpoly([(-.026,.0),(.026,.0),(.030,.030),(.016,.056),(.006,.056),(.012,.034),(.004,.020),(-.006,.020),(-.012,.036),(-.004,.054),(-.018,.056),(-.030,.032)],.003,3); plate('claw',w.at(0,0,-.004),hk,.005,'zinc',.0008,1,back=True); plate('claw2',w.at(.004,-.004,.008),rpoly([(-.022,0),(.022,0),(.020,.030),(.004,.046),(-.010,.040),(-.020,.026)],.004,3),.004,'blackmet',.0008,1,back=True)
    # return spring across the opening
    p0,p1=V(x+.050,y-.012,z-.006),V(x-.022,y-.004,z-.026); n=11; t=np.linspace(0,1,n*10+1); d=p1-p0; u=nrm(np.cross(d,UP)); v_=np.cross(nrm(d),u); tube('spr',A([p0+d*(.12+.76*q)+u*.0070*cos(2*pi*n*q)+v_*.0070*sin(2*pi*n*q) for q in t]),.00135,'zinc',6); tube('spe',[p0,p0+d*.12+u*.007],.0013,'zinc',6); tube('spe2',[p1,p1-d*.12+u*.007],.0013,'zinc',6)
    tube('lev',spline([V(x-.030,y-.006,z+.030),V(x-.034,y+.004,z-.004),V(x-.030,y+.002,z-.044)],14),.0032,'zinc',8); hose('lcab',[V(x-.010,y-.044,z+.050),V(x-.012,y-.050,z+.085),V(x-.05,y-.06,z+.14)],.0035,'pdark')
# ======================================================================= sheet metal
SG=((-1,'D'),(1,'P'))
ZI=PCH([.70,.90,1.10,1.30,1.50,1.70,1.86,1.98],[.795,.770,.735,.705,.675,.628,.585,.560]); ZO=PCH([.70,.90,1.10,1.30,1.50,1.70,1.86,1.98],[.860,.850,.838,.822,.798,.752,.700,.650]); YT=PCH([.70,.90,1.10,1.30,1.50,1.70,1.80,1.855,1.885,1.93,1.98],[.900,.898,.893,.884,.868,.842,.824,.800,.762,.738,.730])
def rail(s):
    xs=np.linspace(.70,1.905,56); R=[]
    for x in xs:
        a,b,y=float(ZI(x)),float(ZO(x)),float(YT(x)); w=b-a; wz=.592 if x<1.80 else .592-.05*(x-1.80)/.18
        lo=.735 if .93<x<1.77 else .62
        prof=[(wz,.36),(wz,lo-.01),(wz+.010,lo+.018),(min(a-.030,wz+.05),lo+.040),(a-.012,min(lo+.075,y-.030)),(a-.004,y-.020),(a,y-.006),(a+.007,y),(a+w*.30,y+.0015),(a+w*.42,y-.0045),(a+w*.62,y-.0045),(a+w*.74,y+.0010),(b-.008,y),(b,y-.006),(b+.003,y-.026),(b+.004,y-.16)]
        R.append([V(x,yy,s*zz) for zz,yy in prof])
    grid('rail',A(R),'paint',rev=s>0,smooth=45)
    # gutter between the rail and the fender, the fender's folded flange and its long rubber seal
    G=[]; Se=[]
    for x in np.linspace(.70,1.93,46):
        q=float(shz(np.clip(x,.70,2.0))); y=float(shy(np.clip(x,.70,2.0))); b=float(ZO(x)); G.append([V(x,yy,s*zz) for zz,yy in((b+.004,.765 if x<1.80 else .66),(q-.030,.765 if x<1.80 else .66),(q-.030,y-.050),(q-.029,y-.022),(q-.012,y-.020),(q-.0045,y-.017),(q-.0042,y-.010))]); Se.append(V(x,y-.0165,s*(q-.0215)))
    grid('gut',A(G),['void','paint'],rev=s>0,smooth=40,fm=lambda i,j:0 if j<2 else 1)
    Se=A(Se); m=Se[:,0]>.80; tube('fdseal',Se[m],1.,'rubber',8,sect=[(.0075*cos(t),.0055*sin(t)+.001) for t in np.linspace(0,2*pi,8,endpoint=False)]); tube('fdseal2',Se[m]+V(0,.0048,-s*.002),.0038,'rubber',8)
    # painted ear where the rail meets the headlamp carrier
    e=ccw(xz([(1.700,s*.600),(1.795,s*.545),(1.838,s*.522),(1.858,s*.545),(1.850,s*.572),(1.800,s*.640),(1.700,s*.665)])); relief('ear',FL,rpoly(e,[.004,.02,.018,.018,.02,.01,.004],4),'paint',[],[A([(-s*.548+.0055*cos(t),-1.826+.0075*sin(t)) for t in np.linspace(0,2*pi,14,endpoint=False)])],lambda X,Y:.806-.18*np.clip(-Y-1.72,0,1),0,.010,.0025,area=4e-4,step=.02,smooth=50)
    for x in(1.02,1.16): lathe('hole',flat(x,float(YT(x))+.0020,s*(float(ZI(x))+.012)),[(0,.0002),(.0055,.0002),(.0065,0)],'void',14)
    # hood release cable clipped along the driver's rail
    if s<0:
        pc=[V(x,float(YT(x))+.0040,s*(float(ZI(x))-.004+.010*sin(6*x))) for x in(.86,1.0,1.14,1.28,1.42,1.52,1.62,1.72)]+[V(1.82,.822,-.632),V(1.94,.800,-.560)]; hose('cable',pc,.0030,'pdark',7)
        for x in(1.44,1.60): i=flat(x,float(YT(x))+.0015,s*(float(ZI(x))-.004+.010*sin(6*x))); box('cc',i,.012,.010,.0085,'pdark',.001,.002)
def tower(s):
    c=V(1.332,.905,s*.583); f=flat(*c); R=[(.0165,-.030),(.0165,-.0015),(.0185,.0),(.0290,.0005),(.0315,-.0022),(.0345,-.0065),(.0400,-.0072),(.0430,-.0050),(.0470,-.0048),(.0500,-.0095),(.0560,-.0120),(.0760,-.0128),(.0850,-.0150),(.0920,-.0215),(.0960,-.0340),(.1010,-.0700),(.1080,-.1300),(.1200,-.2400)]
    P=[]; n=72
    for i in range(n):
        t=2*pi*i/n; row=[]
        for r,z in R:
            k=1+ (0 if r<.05 else .10*max(0,cos(2*t))*S1(.05,.10,r)); q=f.p(r*k*cos(t),r*k*sin(t),z); row.append(q)
        P.append(row)
    grid('tower',A(P),'paint',cu=True,smooth=42); lathe('thole',f.at(0,0,-.022),[(0,.0),(.010,.001),(.0165,.0)],'void',20); lathe('trod',f.at(0,0,-.022),[(0,.012),(.006,.012),(.0068,.010),(.0068,0)],'iron',14)
    for k in range(3): t=pi/2+2*pi*k/3+(.35 if s>0 else -.35); stud(f.at(.0655*cos(t),.0655*sin(t),-.0125),.0062,.019,'zinc')
    # reinforcement bridging the tower to the rail and the cowl side
    xs=np.linspace(1.18,1.50,18); R=[]
    for x in xs:
        a=float(ZI(x)); u=(x-1.332)/.16; y=.8865-.018*u*u; R.append([V(x,yy,s*zz) for zz,yy in((.600,y-.075-.03*u*u),(.612+.03*u*u,y-.012),(.640,y-.002),((.640+a)/2,y-.004),(a-.010,min(y-.002,float(YT(x))-.002)),(a+.010,float(YT(x))-.0005))])
    grid('tbridge',A(R),'paint',rev=s>0,smooth=50)
    sf=facing(c+V(.082,-.030,-s*.050),(1,.35,-s*.3)); stud(sf,.0050,.016,'zinc')
def corners(s):
    """black covers over the headlamp and beside the cowl, so no corner of the bay looks into the body"""
    out=[]
    for x in(1.900,1.960,2.020,2.080,2.130,2.165): out.append((x,float(shz(min(x,2.17)))-.016))
    o=out+[(2.190,.600),(2.182,.562),(2.110,.585),(2.040,.592),(1.985,.585),(1.930,.560),(1.885,.575),(1.878,.640)]; H=PCH([1.86,1.95,2.0,2.05,2.1,2.15,2.2],[.772,.7725,.769,.761,.7505,.7395,.728])
    relief('lampc',FL,rpoly(xz([(x,s*z) for x,z in o]),.010,3),'psatin',[(rpoly(xz([(1.930,s*.640),(1.930,s*.820),(1.985,s*.800),(2.040,s*.755),(2.050,s*.640)]),.018,4),-.0040,.0050),(rpoly(xz([(2.075,s*.625),(2.072,s*.720),(2.120,s*.665),(2.140,s*.615)]),.012,4),-.0030,.0040)],(),lambda X,Y:H(np.clip(-Y,1.86,2.2)),0,.020,.0030,area=4e-4,step=.02,smooth=50)
    for x,z in((1.955,.835),(2.060,.700),(2.150,.610)): clip(flat(x,float(H(x))+.001,s*z),.0080)
    c=[(.600,.735),(.905,.735),(1.000,.738),(1.020,.744),(.990,.752),(.900,.764),(.700,.790),(.600,.860)]; relief('cside',FL,rpoly(xz([(x,s*z) for x,z in c]),.010,3),'ptex',[],(),lambda X,Y:.898+.02*S1(-.85,-.62,Y),0,.040,.0040,area=6e-4,step=.03,smooth=50)
def uprights(s):
    """black headlamp carriers that run down to the radiator support on both sides"""
    p0,p1=V(1.722 if s>0 else 1.705,.832 if s>0 else .846,s*(.656 if s>0 else .745)),V(1.972,.785,s*.566); d=p1-p0; L=np.linalg.norm(d); X=nrm(np.cross(UP,d)); f=Fr(p0+d*.5,X,-d); w=.078
    relief('upr',f,ccw([(-w/2,L/2),(-w/2,-L*.06),(-w*.56,-L*.12),(-w*.56,-L/2),(w*.56,-L/2),(w*.56,-L*.12),(w/2,-L*.06),(w/2,L/2)]),'psmooth',[(rrect(w*.74,L*.38,.008,4,cy=L*.27),-.006,.004),(rrect(.012,L*.30,.004,3,cx=.012,cy=L*.27),.004,.002),(rrect(w*.60,L*.20,.006,3,cy=-L*.02),.010,.006),(rrect(w*.86,L*.24,.010,4,cy=-L*.33),-.010,.006)],(),None,.019,.070,.004,area=6e-4,step=.02,smooth=45)
    for q in(.36,.18): clip(f.at(-.004,L*q,.014),.0085)
    foot=Fr(V(1.788,.800,s*(.650 if s<0 else .605)),V(0,0,-1),V(-1,0,0))
def fusebox():
    c=V(1.606,.838,.560); f=Fr(c,nrm(V(-.374,-.03,-.927)),nrm(V(-.927,.02,.374))); o=rpoly([(-.058,.128),(.050,.128),(.060,.118),(.060,.010),(.070,.002),(.070,-.112),(.054,-.132),(-.054,-.132),(-.058,-.122)],.006,3)
    relief('fuse',f,o,'ptex',[(rpoly([(.028,.006),(.069,-.004),(.069,-.034),(.028,-.024)],.003,2),.005,.003),(rrect(.092,.013,.003,2,cx=0,cy=-.114),-.004,.003)],(),None,0,.030,.0045,area=5e-4,smooth=45,step=.02); relief('fuseb',f.at(0,0,-.030),off(o,-.004),'psatin',(),(),None,0,.115,.002,area=1,step=.03)
    dec('fuselab',f.at(.012,-.114,-.0036),.070,.010,'dark')
    for y in(.028,-.058): # retaining arms onto the rail
        a=f.at(-.054,y,-.014); plate('farm',a.at(-.040,0,.006),rpoly([(-.052,-.018),(.046,-.016),(.046,.016),(-.040,.018)],.005,3),.010,'psatin',.002,2,back=True); box('fcl',a.at(-.050,-.004,-.012),.020,.018,.024,'pdark',.002,.003)
    conn(Fr(V(1.688,.800,.448),nrm(V(.45,0,-.9)),nrm(V(-.9,.1,-.45))),.046,.032,.040,'pdark',wires=0); b=Fr(V(1.676,.812,.446),nrm(V(.35,0,-.93)),V(.93,.0,.35)); box('cn2',b.at(0,0,-.020),.046,.060,.034,'psmooth',.003,.004)
    for i in range(5): z=.430+.0055*i; w_=.004*((i*7)%5-2)/2; hose('gw',[V(1.704,.806,z),V(1.722,.806+w_*.5,z-.001),V(1.742,.790+w_,z+.002+w_),V(1.758,.750,.448+.0025*i),V(1.764,.700,.452+.0012*i),V(1.765,.62,.455+.0006*i)],.0011,'white' if i%2==0 else 'grey',5,5)
    lathe('gwt',facing(V(1.763,.715,.452),(0.05,-1,0.02)),[(.0062,0),(.0074,.002),(.0074,.05),(.0062,.052)],'tape',12)
    corr('fl1',[(1.580,.800,.470),(1.640,.812,.420),(1.700,.790,.398),(1.760,.750,.405),(1.800,.700,.430)],.0095); corr('fl2',[(1.545,.780,.440),(1.600,.770,.400),(1.660,.740,.370),(1.700,.690,.360)],.0110)
def fluids():
    # brake fluid reservoir on its master cylinder and booster
    c=V(1.160,.925,-.440); o=rpoly([(-.058,-.040),(-.030,-.060),(.030,-.062),(.062,-.036),(.064,.028),(.034,.056),(-.030,.058),(-.060,.030)],.022,6); f=Fr(c,V(.12,0,-.99),V(-.99,0,-.12)); relief('bres',f,o,'white2',[(off(o,-.010),.0035,.004)],(),None,.030,.030,.006,area=4e-4,step=.012); 
    q=off(o,-.004); relief('bres2',f,q,'white2',(),(),None,0,.036,.001,area=1,step=.02)
    for k in range(9): a=2*pi*k/9; box('brb',facing(f.p(.0605*cos(a),.0580*sin(a),.012),f.p(cos(a),sin(a),0)-f.o),.0016,.036,.0012,'white2',.0003,.0003)
    bc=f.at(-.022,.026,.033); lathe('bcn',bc,[(.0245,-.004),(.0245,.006)],'white2',26); lathe('bc',bc.at(0,0,.004),[(0,.0140),(.0200,.0142),(.0235,.0128),(.0248,.0100),(.0248,0)],'psatin',36); dec('brakecap',bc.at(0,0,.0184),.042,.042)
    m=Fr(V(1.175,.848,-.438),V(0,0,-1),V(0,1,0)); lathe('mc',m.at(0,0,-.10),[(0,.170),(.022,.170),(.025,.166),(.025,.060),(.033,.056),(.033,.020),(.040,.016),(.040,0)],'cast',26); box('mcb',flat(1.180,.862,-.438),.040,.080,.030,'cast',.004,.006); 
    lathe('boost',Fr(V(.985,.815,-.438),V(0,0,-1),V(0,1,0)),[(0,.088),(.050,.086),(.060,.078),(.118,.062),(.126,.050),(.128,.040),(.128,.026),(.124,.016),(.118,-.05)],'blackmet',48)
    hose('vac',[(1.060,.900,-.360),(1.090,.935,-.340),(1.080,.945,-.260),(1.050,.930,-.180),(1.030,.900,-.110)],.0098,'rubhose'); conn(facing(V(1.140,.860,-.375),(-.2,.3,1)),.022,.030,.030,'white',wires=3)
    for k in range(5): z=-.470-.008*k; hose('bl',[(1.230-.02*k,.838,-.455-.006*k),(1.235-.02*k,.850,-.500),(1.190-.02*k,.905,-.560-.006*k),(1.120-.016*k,.930,-.640),(1.055-.010*k,.905,-.690),(1.010-.008*k,.830,-.715),(.990-.006*k,.72,-.722)],.0028,'zinc',7,5)
    # washer filler
    hose('wneck',[(1.880,.560,.510),(1.876,.650,.508),(1.862,.715,.502),(1.836,.765,.496)],[.0225]*25,'white2',20,8); ax=nrm(V(-.42,.90,-.08)); w=facing(V(1.833,.771,.495),ax); lathe('wcap',w,[(0,.0105),(.024,.0100),(.0295,.0080),(.0312,.0050),(.0312,-.002),(.0295,-.003)],'blue',40); plate('wtab',w.at(0,-.032,.001),rrect(.026,.016,.006,4),.005,'blue',.0015,2,back=True); dec('washercap',w.at(0,0,.0108),.036,.036); hose('wstrap',[w.p(.02,-.030,0),V(1.880,.755,.470),V(1.905,.745,.440)],.0020,'pdark',6)
def cowl():
    HC=lambda X,Y:(lambda x,z:.948-.030*S1(1.02,1.30,x)-.018*S1(.55,.80,np.abs(z))+.006*S1(.95,.82,x))(-np.asarray(Y),-np.asarray(X))
    back=[(float(np.interp(abs(z),[0,.3,.5,.62,.74],[.822,.812,.782,.752,.700])),z) for z in np.linspace(-.74,.74,21)]
    fr_=[(1.300,.742),(1.318,.700),(1.316,.516),(1.348,.480),(1.346,.392),(1.300,.372),(1.200,.318),(1.064,.236),(.985,.140),(.940,.075),(.950,-.130),(.965,-.300),(.965,-.560),(.930,-.700),(.880,-.760)]
    o=ring(poly(xz(back+fr_)).buffer(-.010,quad_segs=4).buffer(.010,quad_segs=4))
    grl=lambda pts:rpoly(xz(pts),.012,4); GP=grl([(1.012,.690),(.905,.520),(.878,.268),(.900,.262),(.985,.470),(1.070,.610),(1.050,.690)]); GD=grl([(.838,-.262),(.822,-.700),(.880,-.690),(.915,-.330),(.898,-.262)])
    F=[(off(GP,.010),-.004,.004),(off(GD,.010),-.004,.004),(rpoly(xz([(.798,.640),(.840,.280),(.846,-.030),(.876,-.030),(.858,.250),(.862,.520),(.835,.640)]),.012,4),.010,.010),(rpoly(xz([(1.120,.700),(1.105,.560),(1.200,.440),(1.290,.420),(1.300,.690)]),.02,4),.007,.010),(band(xz([(1.060,.300),(.960,.150),(.915,.020),(.930,-.200),(.940,-.560),(.905,-.690)]),.014,3),.006,.005),(band(xz([(1.290,.720),(1.180,.722),(1.09,.70)]),.020,3),.006,.006)]
    relief('cowl',FL,o,'ptex',F,[GP,GD],HC,0,.055,.0060,area=5e-4,smooth=50,step=.03,hdepth=.012)
    hc=lambda x,z:float(HC(-z,-x))
    for G in(GP,GD): # louvre mesh
        p=poly(G); x0,y0,x1,y1=p.bounds
        for a0 in np.arange(x0,x1,.0125):
            q=p.intersection(LineString([(a0,y0-1),(a0,y1+1)]))
            for g in (q.geoms if hasattr(q,'geoms') else [q]):
                if g.length>.004: c=np.array(g.coords); tube('lv',[FL.p(a0,b,hc(-b,-a0)-.006) for b in np.linspace(c[0][1],c[-1][1],3)],1.,'psatin',4,sect=[(.0011,.004),(-.0011,.004),(-.0011,-.004),(.0011,-.004)],caps=False,smooth=20)
        for b0 in np.arange(y0,y1,.0125):
            q=p.intersection(LineString([(x0-1,b0),(x1+1,b0)]))
            for g in (q.geoms if hasattr(q,'geoms') else [q]):
                if g.length>.004: c=np.array(g.coords); tube('lh',[FL.p(a,b0,hc(-b0,-a)-.0075) for a in np.linspace(c[0][0],c[-1][0],5)],1.,'psatin',4,sect=[(.0011,.0035),(-.0011,.0035),(-.0011,-.0035),(.0011,-.0035)],caps=False,smooth=20)
    relief('cowlfl',flat(0,-.075,0),off(o,-.02),'void',(),(),HC,0,0,0,area=.01)
    for x,z in((1.300,.560),(1.180,.335),(1.010,.190),(.955,-.030),(.965,-.240),(.960,-.520),(1.255,.720)): clip(facing(V(x-.010,hc(x,z)+.001,z),(0,1,0)),.0105)
    # passenger cover over the battery: folded front lip, with the wall below it
    box('battery',flat(1.115,.700,.565),.175,.260,.190,'psmooth',.006,.010)
    # firewall insulation
    R=[]
    for z in np.linspace(-.78,.78,33): x=.880-.05*(abs(z)>.55); R.append([V(x+.02+.010*sin(9*z),y,z) for y in(.905,.80,.65,.50,.36)])
    grid('fwall',A(R),'liner',smooth=60,rev=False)
    box('trunkp',Fr(V(.905,.880,.30),V(0,0,-1),V(0,1,0)),.30,.10,.020,'pdark',.004,.01)
    # seal along the glass, wiper arms and blades parked under the rear edge of the hood
    gx=PCH([0,.20,.40,.60,.70],[.812,.800,.772,.722,.690]); gy=PCH([0,.20,.40,.60,.70],[1.004,.998,.988,.978,.972]); zz=np.linspace(-.70,.70,41); W=[]
    for z in zz: x,y=float(gx(abs(z))),float(gy(abs(z))); W.append([V(x-.014,y-.003,z),V(x+.002,y-.006,z),V(x+.010,y-.014,z),V(x+.012,y-.026,z),V(x+.018,.945,z)])
    grid('gseal',A(W),'rubber',rev=True,smooth=60)
    for piv,tip,mid in((V(.905,.950,-.050),V(.792,.962,.640),V(.862,.970,.200)),(V(.752,.952,-.690),V(.842,.972,-.110),V(.816,.966,-.450))):
        n=facing(piv,(0,1,0)); lathe('wp',n,[(0,.020),(.011,.020),(.0135,.016),(.0135,-.02)],'psatin',22); d=mid-piv; tube('warm',spline([piv+V(0,.010,0),piv+d*.35+V(0,.010,0),mid+V(0,.004,0)],12),1.,'psatin',8,sect=[(.0125*cos(t),.0055*sin(t)) for t in np.linspace(0,2*pi,10,endpoint=False)]); a=mid+(mid-tip)*.62; bl=spline([a,mid+V(.008,0,0),tip],20); tube('wbl',bl,1.,'psatin',8,sect=[(.0075,-.004),(.0050,.006),(-.0050,.006),(-.0075,-.004)],smooth=30); tube('wrb',A(bl)+V(-.001,-.0065,0),1.,'rubber',4,sect=[(.0022,.004),(-.0022,.004),(-.0008,-.004),(.0008,-.004)])
def looms():
    # black hoses that loop across the passenger strut tower
    L1=[(1.235,.890,.690),(1.270,.903,.692),(1.330,.900,.704),(1.400,.898,.694),(1.445,.892,.652),(1.462,.888,.590),(1.468,.888,.520),(1.452,.905,.482),(1.390,.925,.470),(1.300,.940,.470)]; hose('hl1',L1,.0125,'rubhose',14); hose('hl2',[(1.300,.945,.500),(1.340,.945,.462),(1.420,.905,.455),(1.500,.850,.452),(1.560,.790,.450)],.0140,'tape',14)
    for p,t in(((1.462,.888,.560),(0,0,1)),((1.40,.918,.471),(1,0,0)),((1.52,.835,.452),(.7,-.6,0))): c=facing(V(*p),V(*t)); lathe('tw',c,[(.0150,-.010),(.0160,-.008),(.0160,.008),(.0150,.010)],'tape',14)
    br=facing(V(1.442,.905,.566),(1,.2,0)); box('hbk',br.at(0,0,-.004),.018,.034,.004,'zinc',.0006,.003,back=True); stud(br.at(0,.006,0),.0045,.010,'zinc')
    fit=facing(V(1.372,.915,.480),(0,1,0)); lathe('acf',fit,[(.010,-.03),(.010,.010),(.0125,.012),(.0125,.022),(.009,.024),(.009,.034),(.0110,.036),(.0110,.044),(0,.046)],'alubright',20)
    # harness across the back of the engine and down the driver side
    corr('ln1',[(1.02,.905,.150),(.985,.900,.040),(.990,.905,-.080),(1.010,.900,-.220),(1.060,.880,-.300)],.0100); hose('ln2',[(.990,.915,.020),(1.040,.925,.050),(1.060,.900,.090)],.0060,'loom'); conn(facing(V(1.025,.915,.045),(.6,.5,.3)),.022,.018,.030,'pgrey',wires=2)
    corr('ln3',[(1.480,.800,-.330),(1.440,.835,-.455),(1.360,.800,-.470),(1.250,.780,-.420)],.0085); corr('ln4',[(1.520,.800,.310),(1.590,.780,.300),(1.650,.740,.330)],.0085)
    hose('fuel',[(1.030,.880,-.180),(1.080,.850,-.300),(1.160,.780,-.350)],.0058,'pdark')
    for x,z in((1.44,-.268),(1.405,-.360)): b=facing(V(x+.05,.845,z),(.6,.6,.2)); box('scl',b,.014,.010,.008,'white',.001,.002)
    # dark floor of the bay
    box('under',flat(1.38,.200,0),1.50,1.24,.004,'void',.001,.01); box('xm',flat(1.62,.24,0),1.10,.10,.09,'blackmet',.01,.02)
    for s in(-1,1): box('leg',Fr(V(1.40,.42,s*.47),V(0,0,-1),V(-1,0,0)),.10,1.0,.16,'blackmet',.015,.02)
DEC=[]
def dec(key,fr,w,h,tone='light'):
    """printed label: a flat card that samples the label atlas"""
    P=[fr.p(x*w/2,y*h/2,0) for x,y in((-1,-1),(1,-1),(1,1),(-1,1))]; o=mesh('dec:'+key,P,[(0,1,2,3)],'decal',[(0,0),(1,0),(1,1),(0,1)],None,180); o['key']=key; DEC.append(key)
import bay; bay.HINT.update(fwall=(1,0,0),well='in',gut=(0,1,0),rail=(0,1,0),gseal=(1,.6,0),shroud=(-1,0,0),tub='out',fuseb='out'); bay.PAL.update(ptex2=(.020,.020,.021,.47,0,.75,17),white2=(.52,.505,.45,.38,0,.2,30),hoseclear=(.34,.34,.33,.22,0,.1,30))
def build():
    engine(); intake(); bottle(); front(); cowl()
    for s,_ in SG: rail(s); tower(s); uprights(s); corners(s)
    fusebox(); fluids(); looms()
PAINT=(.012,.125,.80)
VIEWS=dict(over=((3.45,2.25,.02),(1.45,.76,0),32),top=((1.46,3.2,.001),(1.45,.7,0),36),drv=((2.3,1.75,-1.55),(1.45,.75,-.15),38),pas=((2.3,1.75,1.55),(1.45,.75,.15),38),cai=((2.05,1.35,-.95),(1.70,.80,-.30),36),eng=((2.05,1.45,.0),(1.40,.82,0),36),rear=((.55,1.9,.9),(1.7,.75,0),50))
if __name__=='__main__':
    import time; t=time.time(); build(); n=sum(len(o['T']) for o in OB); print('objects',len(OB),'tris',n,round(time.time()-t,1)); 
    from collections import Counter
    c=Counter()
    for o in OB: c[o['name']]+=len(o['T'])
    print(c.most_common(24))
