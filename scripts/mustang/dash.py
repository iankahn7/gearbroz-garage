from cab import *
import lib
def grid_cut(name,P,mat,skip,**k):
    """grid with faces removed where skip(center) is true (openings are covered by trim rings)"""
    P=np.asarray(P,float); nu,nv=P.shape[:2]; F=[f for f in grid_faces(nu,nv)]; V_=P.reshape(-1,3)
    keep=[f for f in F if not skip(V_[list(f)].mean(0))]
    du=np.concatenate([[0],np.cumsum(np.linalg.norm(np.diff(P,axis=0),axis=2).mean(1))]); dv=np.concatenate([[0],np.cumsum(np.linalg.norm(np.diff(P,axis=1),axis=2).mean(0))]); uv=np.stack(np.meshgrid(dv,du),-1).reshape(-1,2)
    if k.get('rev'): keep=flip(keep)
    return mesh(name,V_,keep,mat,uv,None,k.get('smooth',60))
XZ=lambda x,y,z:np.stack(np.broadcast_arrays(x,y,z),-1)
# ---------- key curves across the car ----------
fas_top=lambda z:lerpk(z,(-.76,-.51,-.24,-.15,.10,.20,.30,.76),(.905,.915,.958,.968,.968,.948,.932,.926))
fas_bot=lambda z:lerpk(z,(-.76,-.51,-.235,-.175,-.120,.120,.175,.32,.76),(.822,.815,.800,.806,.850,.850,.806,.800,.800))
fas_x=lambda z:lerpk(z,(-.76,-.51,-.24,0,.25,.50,.68,.76),(.545,.520,.488,.480,.476,.484,.512,.545))
def fascia_pt(z,v): # v 0 top ..1 bottom; convex band
    yt,yb,xb=fas_top(z),fas_bot(z),fas_x(z); y=yt+(yb-yt)*v; x=xb+.040*(1-v)**2.4*(1) + .020*max(0,(v-.45)/.55)**2
    return V(x,y,z)
VENTS=[-.120,0,.120]; VR=.046
def vent_frame(z):
    a,b=fascia_pt(z,.36),fascia_pt(z,.62); Y=nrm(a-b); return Fr(fascia_pt(z,.47),(0,0,1),Y)
def round_vent(fr,R,id):
    lathe('v_ring',fr,[(R-.0075,-.010),(R-.0072,.004),(R-.0055,.0085),(R-.0025,.0100),(R+.0005,.0080),(R+.0015,.004),(R+.0025,-.004)],'satin',56)
    lathe('v_ring2',fr,[(R-.0105,-.016),(R-.0100,.001),(R-.0085,.0035),(R-.0075,.001),(R-.0075,-.012)],'gloss',56)
    lathe('v_can',fr,[(R-.010,.000),(R-.0115,-.022),(R-.016,-.048),(0,-.050)],'plastic_black',40)
    ctl('vent.'+id,fr.at(0,0,-.004),2*R-.012,2*R-.012,.012,'disc'); nd=at_node('vent_'+id,fr.p(0,0,-.014)); nd.__enter__(); f=fr.at(0,0,-.012,rz=rad(-7)); r=R-.012
    for y in(-.019,0,.019):
        w=2*sqrt(max(1e-6,r*r-y*y))-.001; q=f.at(0,y,0,rx=rad(-14)); s=A([(-.014,-.0010),(-.004,-.0024),(.006,-.0026),(.0085,-.0010),(.0085,.0012),(.004,.0024),(-.006,.0018),(-.014,.0008)])
        P=[[q.o+q.X*(w/2*u)+q.N*a+q.Y*b for a,b in s] for u in np.linspace(-1,1,7)]; grid('vane',P,'plastic_satin',cv=True,smooth=50)
    q=f.at(0,0,-.002,rz=pi/2); box('vane_v',q,2*r-.004,.0022,.004,'plastic_black',.0006,.0008)
    box('tab',f.at(0,0,.006),.016,.0060,.0035,'satin',.0010,.0015); nd.__exit__()
def slat_vent(fr,w,h,n,id):
    plate('sv',fr,rrect(w,h,.008),.006,'plastic_black',.002,2,hole=rrect(w-.010,h-.010,.006)); box('svb',fr.at(0,0,-.032),w-.004,h-.004,.004,'plastic_black',.001,.002)
    ctl('vent.'+id,fr.at(0,0,-.002),w,h,.010); nd=at_node('vent_'+id,fr.p(0,0,-.016)); nd.__enter__()
    for i in range(n): box('sl',fr.at(0,-h/2+.010+(h-.020)*i/(n-1),-.016,rx=rad(68)),w-.011,.020,.0022,'plastic_satin',.0008,.001)
    box('svt',fr.at(0,0,-.004),.034,.0075,.0045,'satin',.0014,.002); nd.__exit__()
def deck_y(x,z):
    c=.835-.30*z*z; u=np.clip((x-.525)/(c-.525),0,1); return .972+.010*np.sin(pi*np.minimum(1,u*1.2))-.020*u**3-.030*(abs(z)/.755)**6
def hood(name,lip,x0,xd,deck,mat,under=.066,N=72,drop=.0):
    """padded brow: lip curve [(z,y)..] at x0(z); rolls over the top and melts into the deck at xd"""
    c=spline(lip,N); d=np.gradient(c,axis=0); n=np.stack([-d[:,1],d[:,0]],1); n/=np.linalg.norm(n,axis=1)[:,None]; n*=np.sign(n[:,1:2]+1e-9); rows=[]
    X0=A([x0(z) for z in c[:,0]])
    for dx,off,bl in[(under,-.020,0),(.030,-.0195,0),(.010,-.0185,0),(.002,-.0150,0),(-.0025,-.0095,0),(-.0015,-.0040,0),(.0035,-.0010,0),(.012,0,0),(.030,.0010,0),(.055,0,0),(.095,0,.18),(.125,0,.50),(.155,0,.84),(.185,0,1.0),(xd,0,1.0)]:
        q=c+n*off; dy=deck_y(X0+dx,q[:,0])-.0025; y=np.where(bl>0,q[:,1]*(1-bl)+np.minimum(dy,q[:,1]+.02)*bl,q[:,1]); rows.append(XZ(X0+dx,y,q[:,0]))
    P=A(rows); grid(name,P,mat,smooth=80,rev=False); N_=normals_of(P); 
    for i,o_ in((8,0),(8,.0042)): ribbon('hst',P[i]+V(o_,0,0),N_[i]*np.sign((N_[i]@V(0,1,0))[:,None]+1e-9),.0024,'stitch_k',lift=.0007)
    return P
def cl_panel(fr,o,holes):
    from mathutils.geometry import tessellate_polygon
    from mathutils import Vector
    o=ccw(o); L=[o]+[A([(x+r*cos(t),r*sin(t)) for t in np.linspace(0,2*pi,56,endpoint=False)])[::-1] for x,r in holes]; al=np.concatenate(L); T=[]
    for t in tessellate_polygon([[Vector((*p,0)) for p in q] for q in L]):
        q=al[list(t)]; u1,u2=q[1]-q[0],q[2]-q[0]; T.append(tuple(t) if u1[0]*u2[1]-u1[1]*u2[0]>0 else tuple(t[::-1]))
    mesh('cl_panel',fr.p(al[:,0],al[:,1],np.zeros(len(al))),T,'plastic_black',None,None,30)
    grid('cl_skirt',A([fr.p(o[:,0],o[:,1],np.full(len(o),z)) for z in(0,-.05)]),'plastic_black',cv=True,smooth=40)
R_ROCK=.0122
def build():
    zs=np.linspace(-.755,.755,152)
    # ---------- deck under the windshield ----------
    us=np.linspace(0,1,16); cowl=lambda z:.835-.30*z*z; P=A([[V(.525+(cowl(z)-.525)*u,.972+.010*sin(pi*min(1,u*1.2))-.020*u**3-.030*(abs(z)/.755)**6,z) for z in zs] for u in us]); grid('deck',P,'plastic_black',smooth=70)
    for i in range(7): x=.548+i*.0085; box('rib',Fr((x,.9760+.0007*i,.0),(0,0,1),(1,0,0)).at(0,0,0),.262-.008*i,.0034,.0045,'plastic_satin',.0010,.0012)
    box('ribbase',Fr((.574,.9752,0),(0,0,1),(1,0,0)),.272,.066,.0012,'plastic_black',.0005,.004)
    # ---------- the two brows ----------
    hood('brow_d',[(-.752,.948),(-.735,.968),(-.690,.985),(-.60,1.001),(-.48,1.012),(ZC,1.016),(-.29,1.013),(-.215,1.004),(-.178,.988),(-.160,.966),(-.152,.945)],lambda z:float(lerpk(z,(-.755,-.60,-.385,-.20,-.15),(.560,.530,.512,.508,.512))),.215,.978,'leather_black')
    hood('brow_p',[(.146,.948),(.156,.968),(.180,.985),(.24,.997),(.34,1.003),(.50,1.003),(.64,.994),(.715,.982),(.742,.968),(.753,.948)],lambda z:float(lerpk(z,(.14,.20,.40,.62,.755),(.505,.500,.500,.520,.560))),.215,.978,'leather_black')
    # ---------- brushed fascia ----------
    vs=np.concatenate([np.linspace(0,1,26)])
    def fasc(z0,z1,n): return A([[fascia_pt(z,v) for z in np.linspace(z0,z1,n)] for v in vs])
    vf=[vent_frame(z) for z in VENTS]; cut=lambda c:any(np.linalg.norm(c-f.o)<VR-.0035 for f in vf)
    Pc=fasc(-.236,.748,246); ze=lambda v:-.186-.040*float(np.clip((v-.62)/.38,0,1))**1.3; Pc=A([[fascia_pt(ze(v)+(.748-ze(v))*u,v) for u in np.linspace(0,1,246)] for v in vs]); grid_cut('fascia',Pc,'alu',cut,rev=True); Pl=fasc(-.752,-.562,50); grid_cut('fascia_l',Pl,'alu',lambda c:False,rev=True)
    for P in(Pc,Pl):  # rolled lower and upper returns, dark
        b=P[-1]; grid('fas_ret',A([b,b+V(.006,-.003,0),b+V(.030,-.004,0)]),'plastic_black',rev=True,smooth=30); t=P[0]; grid('fas_rett',A([t+V(.050,.000,0),t+V(.004,.0015,0),t]),'plastic_black',rev=True,smooth=30)
    for f,q in zip(vf,('CL','CC','CR')): round_vent(f,VR,q)
    e=Pc[:,0]; grid('fas_in',A([e,e+V(.045,0,.004),e+V(.10,0,.004)]),'plastic_black',smooth=50); e=Pl[:,-1]; grid('fas_in',A([e,e+V(.05,0,-.004)]),'plastic_black',rev=True)
    # end caps: slim satin trim where the fascia meets the door
    for P,k in((Pc,-1),(Pl,0)): e=P[:,k]; tube('fcap',np.concatenate([e+V(-.001,0,0)]),.0045,'satin',8)
    # recess above the fascia: back wall both sides
    for z0,z1 in((.146,.752),(-.752,-.588)):
        z=np.linspace(z0,z1,40); yt=A([fas_top(q) for q in z]); x=A([fas_x(q) for q in z]); tp=(lerpk(z,(.146,.18,.24,.34,.50,.64,.752),(.955,.978,.990,.995,.995,.986,.950)) if z0>0 else lerpk(z,(-.752,-.69,-.60,-.52),(.945,.978,.993,1.002))); grid('slot',A([XZ(x+.030,yt-.004,z),XZ(x+.075,np.minimum(yt+.002,tp),z),XZ(x+.082,np.minimum(yt+.030,tp),z),XZ(x+.080,tp,z)]),'plastic_black',rev=True,smooth=40)
    # passenger plaque and outer vents
    pf=Fr((.542,.957,.262),(-.02,0,1),(.20,.98,0)); box('plaque',pf,.074,.029,.0035,'satin',.0012,.0025); box('plaque_i',pf.at(0,0,.0036),.068,.023,.0003,'plastic_satin',.0001,.0015); label('plaque',pf.at(0,0,.0040),.066,.0215); ctl('dash.plaque',pf.at(0,0,.004),.074,.029,.003)
    slat_vent(Fr((.572,.952,.660),(-.16,0,1),(.16,.98,0)),.128,.044,4,'R'); slat_vent(Fr((.588,.938,-.668),(.16,0,1),(.16,.98,0)),.128,.050,4,'L')
    # ---------- lighting control ----------
    s0=fascia_pt(-.655,.50); s1=fascia_pt(-.655,.2); lf=Fr(s0+V(-.003,0,0),(.10,0,1),s1-s0); 
    plate('lsw',lf,rpoly([(-.044,.022),(.044,.026),(.044,-.026),(-.044,-.022)],.006),.004,'gloss',.0015,2); plate('lswt',lf.at(0,0,.0002),rpoly([(-.046,.024),(.046,.028),(.046,-.028),(-.046,-.024)],.007),.0034,'satin',.0012,2,hole=rpoly([(-.0435,.0215),(.0435,.0255),(.0435,-.0255),(-.0435,-.0215)],.006))
    for id_,x_,y_,h_ in(('lights.fog',-.0325,0,.040),('dimmer.up',.0335,.0105,.0195),('dimmer.dn',.0335,-.0105,.0195)):
        q=lf.at(x_,y_,.0040)
        with at_node('k_'+id_.replace('.',''),q.o,axis=q.N): box('lkey',q,.0185,h_,.0016,'plastic_satin',.0007,.0016)
        ctl(id_,q.at(0,0,.0016),.0185,h_,.004)
    k=lf.at(.002,0,.004); ctl('lights.knob',k.at(0,0,.010),.046,.046,.006,'disc',back=.008); lk_n=at_node('knob_lights',k.o,axis=k.N); lk_n.__enter__(); lathe('lk',k,[(0,.010),(.0165,.010),(.0185,.0085),(.0190,.002),(.0190,0)],'plastic_satin',40); lathe('lkr',k,[(.0190,0),(.0192,.0065),(.0205,.0075),(.0222,.0060),(.0226,0)],'satin',48); box('lkp',k.at(0,.0145,.0095),.0022,.006,.0012,'decal_w' if 'decal_w' in lib.MATS else 'satin',.0003,.0005); lk_n.__exit__(); label('lightsw',k.at(0,0,.0102),.032,.032); label('lightbtns',lf.at(0,0,.0058),.084,.044)
    # ---------- instrument cluster ----------
    a=rad(17); C=Fr((.588,.903,ZC),(0,0,1),(sin(a),cos(a),0)); RX=.1200
    ol=rpoly([(-.212,-.083),(.196,-.083),(.206,.020),(.170,.078),(-.170,.078),(-.216,.020)],.02); cl_panel(C.at(0,0,-.002),ol,[(sg*RX,.0604) for sg in(-1,1)])
    # valance under the cluster, meets the column
    grid('cl_val',A([[C.p(x,-.078,-.004) , C.p(x,-.092,.020), C.p(x,-.104,.050), C.p(x,-.125,.070),C.p(x,-.17,.060)] for x in np.linspace(-.222,.212,24)]),'plastic_black',smooth=60)
    for sg in(-1,1):
        f=C.at(sg*RX,0,0)
        lathe('can',f,[(r*.921,z) for r,z in[(.0535,-.0300),(.0545,-.0285),(.0580,-.010),(.0625,.012),(.0660,.030),(.0668,.036)]],'gloss',72)
        lathe('ring',f,[(r*.921,z) for r,z in[(.0668,.034),(.0672,.0385),(.0690,.0415),(.0712,.0412),(.0726,.0385),(.0730,.032),(.0732,.010),(.0735,-.004)]],'satin',72)
        lathe('halo',f,[(r*.921,z) for r,z in[(.0548,-.0125),(.0560,-.0098),(.0572,-.0066)]],'halo',72)
        lathe('faced',f,[(0,-.0300),(.0497,-.0300)],'gloss',64); LAB.append(('tach' if sg<0 else 'speedo',f.at(0,0,-.0292),.0994,.0994,'dial','cabin')); LAB.append(('tellL' if sg<0 else 'tellR',f.at(0,0,-.0286),.0994,.0994,'tell','cabin')); screen('dialL' if sg<0 else 'dialR',f.at(0,0,-.0270),.0994,.0994) if False else None
        ctl('g.tach' if sg<0 else 'g.speed',f.at(0,0,-.0292),.0990,.0990,.0100,'disc'); ctl('g.coolant' if sg<0 else 'g.fuel',f.at(0,-.0330,-.0290),.0420,.0230,.0115); ctl('g.redline',f.at(.0430*cos(rad(-9)),.0430*sin(rad(-9)),-.0290,rz=rad(-9)),.0120,.0240,.0112) if sg<0 else ctl('g.kmh',f.at(0,.0145,-.0290),.0300,.0090,.0112)
        lathe('lens',f,[(0,.0105),(.030,.0100),(.0566,.0085)],'lens',48)
        # subsidiary hub wells
        lathe('hubwell',f.at(0,-.0286,-.0290),[(.0072,.0004),(.0088,.0010),(.0100,.0004)],'gloss',28)
    b=C.at(0,.0215,-.002); plate('disp_frame',b,rrect(.104,.066,.004),.006,'gloss',.002,2,hole=rrect(.0945,.0545,.0015)); screen('info',b.at(0,0,.0012),.0935,.0535,0); screen('prnds',C.at(0,-.0275,.0004),.104,.028,0)
    lib.CL=C; lib.RX=RX; lib.FACE_N=-.0292
    # ---------- lower dash ----------
    def low(name,z0,z1,prof,mat='plastic_black',n=30):
        c=spline(prof,18); zz=np.linspace(z0,z1,n); grid(name,A([[V(x+ .035*max(0,(abs(z)-.62)/.13)**2,y,z) for z in zz] for x,y in c]),mat,smooth=60,rev=True)
    low('knee',-.752,-.168,[(.520,.806),(.505,.798),(.490,.770),(.492,.715),(.520,.640),(.575,.575),(.66,.530),(.76,.515)]); low('glove_b',.168,.752,[(.512,.798),(.508,.786),(.506,.745),(.522,.660),(.560,.590),(.62,.545),(.70,.520),(.78,.512)])
    gb_n=at_node('glovebox',(.588,.570,.456)); gb_n.__enter__()
    low('glove',.212,.700,[(.500,.782),(.489,.779),(.483,.768),(.487,.735),(.505,.665),(.540,.604),(.580,.572),(.592,.566),(.602,.572)])
    for z in(.212,.700): c=spline([(.489,.779),(.483,.768),(.487,.735),(.505,.665),(.540,.604),(.580,.572)],18); grid('gl_e',A([[V(x,y,z),V(x+.022,y+.004,z)] for x,y in c]),'plastic_black',rev=z<.3)
    tb=[(.505,.768),(.512,.700),(.545,.632),(.590,.600),(.640,.612),(.655,.680),(.660,.745)]; grid('gl_tub',A([[V(x,y,z) for z in np.linspace(.235,.678,6)] for x,y in tb]),'carpet',smooth=70)
    for z_ in(.235,.678): mesh('gl_ts',[V(x,y,z_) for x,y in tb],[tuple(range(len(tb)))],'carpet')
    box('manual',Fr((.600,.625,.44),(0,0,1),(1,-.1,0)),.20,.10,.022,'leather_black',.003,.006); gb_n.__exit__(); gf=Fr((.4875,.725,.456),(0,0,1),(-.13,1,0)); ctl('glovebox',gf,.47,.105,.006)
    lk=Fr((.496,.772,.190),(0,0,1),(.05,1,0)); plate('lockb',lk,rrect(.034,.040,.004),.010,'plastic_black',.002,2); lathe('lock',lk.at(0,0,.010),[(0,.0012),(.0055,.0012),(.0062,.0022),(.0085,.0022),(.0092,0)],'metal_dark',24); ctl('glovebox.lock',lk.at(0,0,.010),.032,.038,.006)
    # left knee panel details: cubby door, release
    kp=Fr((.4905,.735,-.60),(0,0,1),(-.02,1,0)); plate('cubby',kp,rrect(.115,.060,.016),.0030,'plastic_black',.0015,2); tr=Fr((.4895,.744,-.500),(0,0,1),(-.02,1,0)); box('trunk_b',tr,.032,.026,.0016,'gloss',.0006,.003)
    with at_node('btn_trunk',tr.o,axis=tr.N): box('trunk_rel',tr.at(0,0,.0012),.024,.018,.0032,'plastic_satin',.001,.002); label('trunk',tr.at(0,0,.0046),.018,.012)
    ctl('trunk',tr.at(0,0,.003),.030,.024,.006)
    hr=Fr((.512,.655,-.690),(0,0,1),(-.30,1,0))
    with at_node('lever_hood',hr.p(0,.02,0),axis=(0,0,1)): box('hoodl',hr,.062,.030,.012,'plastic_satin',.003,.005,back=True); label('hood',hr.at(0,0,.0124),.030,.016)
    ctl('hood',hr.at(0,0,.012),.064,.034,.006)
    # ---------- centre stack ----------
    d=rad(25); S=Fr((.484,.846,0),(0,0,1),(sin(d),cos(d),0)); lib.S=S; q=lambda v:-(v-.055)  # q = distance below the vent centres along the face
    hw=lambda v:float(lerpk(v,(.05,.10,.20,.235,.285,.33,.41),(.158,.162,.160,.152,.122,.108,.104)))
    vv=np.linspace(.052,.415,40); side=[(hw(v),q(v)) for v in vv]; ol=A(side+[(-a_,b_) for a_,b_ in side[::-1]])
    plate('stack',S.at(0,0,-.060),ol,.060,'plastic_black',.003,2)
    for sg in(-1,1): # stitched leather rails that sweep down to the console
        path=[S.p(sg*(hw(v)+.0045),q(v),.003) for v in np.linspace(.062,.418,46)]; tube('rail_l',path,.0092,'leather_black',12,up=S.N); ribbon('rst',[p+S.N*.0088-S.X*sg*.0035 for p in path],[S.N]*46,.0024,'stitch_k',lift=.0003)
        w=[[S.p(sg*(hw(v)+.004),q(v),n) for n in(-.002,-.05,-.12,-.20)] for v in np.linspace(.055,.418,24)]; grid('stk_side',w,'plastic_black',rev=sg<0,smooth=60)
    # screen
    f=S.at(0,q(.1265),0); plate('bez',f,rpoly([(-.125,.068),(.125,.068),(.125,-.063),(-.125,-.063)],.006),.0105,'plastic_black',.002,2,hole=rrect(.194,.119,.004)); plate('scr_g',f.at(0,0,.0005),rrect(.196,.121,.003),.0028,'gloss',.0004,1); screen('sync',f.at(0,0,.0036),.174,.1045,0)
    # audio shelf
    f=S.at(0,q(.2150),0); plate('shelf',f,rpoly([(-.145,.0225),(.145,.0225),(.139,-.0235),(-.139,-.0235)],.006),.0085,'plastic_black',.002,2)
    for sg,l in((-1,'vol'),(1,'tune')):
        k=f.at(sg*.108,.0005,.0085); ctl('audio.'+l,k.at(0,0,.014),.046,.046,.006,'disc',back=.010); kn=at_node('knob_'+l,k.o,axis=k.N); kn.__enter__(); n=120; th=np.linspace(0,2*pi,n,endpoint=False); pr=[(.0168,.0165),(.0180,.0188),(.0202,.0190),(.0216,.0176),(.0222,.0150),(.0222,.0060),(.0214,.0030),(.0205,0)]
        P=A([[k.p((r+(.00035 if (i%2 and .004<z<.0165) else 0))*cos(t),(r+(.00035 if(i%2 and .004<z<.0165) else 0))*sin(t),z) for r,z in pr] for i,t in enumerate(th)]); grid('knob',P,'chrome',cu=True,smooth=32); lathe('knobcap',k,[(0,.0150),(.0155,.0150),(.0168,.0166)],'plastic_satin',36); label(l,k.at(0,0,.0151),.024,.012)
        for i in range(8):
            th_=2*pi*i/8; box('notch',k.at(.0192*cos(th_),.0192*sin(th_),.0186,rz=th_),.0016,.0055,.0007,'metal_dark',.0002,.0005)
        kn.__exit__()
        for i in range(6): box('grl',f.at(sg*.0735,.0095-i*.0038,.0085),.022,.0012,.0008,'plastic_satin',.0003,.0004)
    kb=f.at(0,.001,.0085); box('kback',kb,.112,.040,.003,'gloss',.001,.003)
    for sg in(-1,1): box('kbar',kb.at(sg*.0520,0,.002),.0068,.0365,.0065,'satin',.0020,.0020)
    for sx_ in(-1,1):
        for sy_ in(-1,1):
          aid={(-1,1):'prev',(1,1):'next',(-1,-1):'play',(1,-1):'sound'}[(sx_,sy_)]; ctl('audio.'+aid,kb.at(sx_*.0290,sy_*.0066,.0064),.0350,.0114,.004)
          with at_node('k_a'+aid,kb.p(sx_*.029,sy_*.0066,.003),axis=kb.N): plate('akey',kb.at(sx_*.0290,sy_*.0066,.003),rpoly([(-.0178,-.0058),(.0178,-.0058),(.0178,.0058),(-.0178,.0058)],.0012,3),.0034,'plastic_satin',.0010,2)
    box('akt',kb.at(0,.0160,.003),.094,.0052,.0026,'plastic_satin',.0008,.001); box('akb',kb.at(0,-.0160,.003),.094,.0052,.0026,'plastic_satin',.0008,.001)
    ctl('audio.power',kb.at(0,0,.0076),.0276,.0146,.005)
    with at_node('k_apower',kb.p(0,0,.003),axis=kb.N): box('akp',kb.at(0,0,.003),.0280,.0150,.0046,'plastic_satin',.0012,.002)
    label('audio',kb.at(0,0,.0077),.094,.0262)
    # climate panel
    f=S.at(0,q(.2690),0); tz=lambda e:rpoly([(-.1055-e,.0190+e),(.1055+e,.0190+e),(.0800+e*.7,-.0190-e),(-.0800-e*.7,-.0190-e)],.0045); plate('cl_t',f,tz(.0016),.0040,'satin',.0008,2,hole=tz(.0002)); plate('cl_b',f,tz(.0),.0016,'gloss',.0004,1)
    for sg in(-1,1):
        q_='L' if sg<0 else 'R'; k=f.at(sg*.0482,0,.0016); ctl(f'temp{q_}.up',k.at(0,.0096,.012),.0110,.0180,.004); ctl(f'temp{q_}.dn',k.at(0,-.0096,.012),.0110,.0180,.004); rn=at_node('rock_'+q_,k.p(0,0,-R_ROCK),axis=k.X); rn.__enter__(); n=60; rows=[]
        for i,t in enumerate(np.linspace(-1.05,1.05,n)): R=.0245; rows.append([k.p(x,R*sin(t)*.0185/(R*sin(1.05)),R*cos(t)-R*cos(1.05)+(.00045 if (i%2) else 0)) for x in np.linspace(-.0048,.0048,9)])
        grid('rocker',rows,'chrome',smooth=20,rev=False); r=k.at(0,0,.0124); box('rmark',r,.0072,.0030,.0008,'satin',.0003,.0006); rn.__exit__()
        for s2 in(-1,1): box('rs',k.at(s2*.0054,0,0),.0010,.0372,.0070,'plastic_satin',.0003,.0004)
        # outer seat keys (two stacked), colour bars
        for t,(y0,y1) in enumerate(((.0006,.0182),(-.0182,-.0006))): 
            xo=lambda y:.0800+(y+.019)*(.0255/.038)-.0016; o=[(.0600,y0),(xo(y0),y0),(xo(y1),y1),(.0600,y1)]; sid=('heat' if t==0 else 'cool')+q_; wd=xo((y0+y1)/2)-.060; ctl('seat.'+sid,f.at(sg*(.060+wd/2),(y0+y1)/2,.0050),wd-.001,.0170,.004)
            with at_node('k_'+sid,f.p(sg*.075,(y0+y1)/2,.0016),axis=f.N): plate('skey',f.at(0,0,.0016),rpoly([(sg*a_,b_) for a_,b_ in o],.0022,4),.0034,'plastic_satin',.0010,2)
    for i,(x,w) in enumerate(((-.0278,.0282),(0,.0252),(.0278,.0282))):
        for y,h in((.0126,.0116),(0,.0122),(-.0126,.0116)): 
            if i==1 and y==0:
                with at_node('k_fan',f.p(0,0,.002),axis=f.Y): box('fan',f.at(x,y,.0016),.0282,.0138,.0062,'plastic_satin',.0014,.002)
                ctl('climate.fandn',f.at(-.0072,0,.0078),.0136,.0136,.005); ctl('climate.fanup',f.at(.0072,0,.0078),.0136,.0136,.005)
            else:
                cid=(('maxdef','def','rdef'),('power','','recirc'),('maxac','ac','auto'))[i][0 if y>0 else 1 if y==0 else 2]; ctl('climate.'+cid,f.at(x,y,.0050),w-.001,h,.004)
                with at_node('k_c'+cid,f.p(x,y,.0016),axis=f.N): box('ckey',f.at(x,y,.0016),w-.0009,h,.0034,'plastic_satin',.0009,.0010)
    label('climate',f.at(0,0,.0052),.208,.040); label('fan',f.at(0,0,.0080),.0270,.0128)
    # start button and four toggles
    f=S.at(0,q(.3120),0); cap=lambda e:rrect(.172+2*e,.0315+2*e,.0157+e,10); plate('tg_f',f,cap(.0022),.0040,'plastic_satin',.0014,2,hole=cap(0)); plate('tg_b',f,cap(.0005),.0008,'gloss',.0003,1)
    k=f.at(-.0670,.0005,.0008); ctl('start',k.at(0,0,.0086),.0320,.0320,.006,'disc',back=.008); lathe('st_ring',k,[(.0128,.006),(.0132,.0092),(.0146,.0098),(.0156,.0080),(.0158,0)],'red_ring',48); sn=at_node('btn_start',k.o,axis=k.N); sn.__enter__(); lathe('st_btn',k,[(0,.0086),(.0090,.0084),(.0120,.0078),(.0128,.0062)],'alu',48); label('start',k.at(0,0,.0088),.0215,.0215); sn.__exit__()
    for x,l in zip((-.0335,-.0050,.0230,.0512),('hazard','tcoff','steer','mode')):
        k=f.at(x,.0020,.0008); ctl('tg.'+l,k.at(0,-.0010,.0098),.0200,.0240,.006,back=.006); tn=at_node('tg_'+l,k.p(0,0,0),axis=k.X); tn.__enter__(); t=np.linspace(-.35,pi-.10,18); R=.0098; w=.0190; P=[[k.p(u,R*cos(a_)*1.05-.001,max(0,R*sin(a_))) for u in(-w/2,-w/2+.0008,0,w/2-.0008,w/2)] for a_ in t]; grid('tg_bar',P,'chrome',smooth=40,rev=True)
        for s2 in(-1,1): plate('tg_e',Fr(k.p(s2*w/2,-.001,0),k.N,k.Y) if s2<0 else Fr(k.p(s2*w/2,-.001,0),-k.N,k.Y),A([(-s2*0+(-1 if s2>0 else 1)*max(0,R*sin(a_)),R*cos(a_)*1.05) for a_ in np.linspace(0,pi,16)]),.0004,'chrome',.0001,1)
        # the lever paddle that flicks out below the barrel
        s=[(.0060,.0088),(.0010,.0102),(-.0045,.0122),(-.0105,.0142),(-.0128,.0140),(-.0132,.0125),(-.0110,.0112),(-.0060,.0085)]; P=[[k.p(u*(.0086-.0006*(i/7)),y,n) for y,n in s] for i,u in enumerate(np.linspace(-1,1,8))]; grid('tg_pad',P,'satin',cv=True,smooth=45); 
        for u,rv in((-1,1),(1,0)): mesh('tg_pe',[k.p(u*.0086,y,n) for y,n in s],[tuple(range(8)) if rv else tuple(reversed(range(8)))],'satin')
        label(l,Fr(k.p(0,.0045,.0098),k.X,k.Y*.86-k.N*.42),.0170,.0085); tn.__exit__()
        box('tg_gap',f.at(x+.0142,.0005,.0006),.0055,.0270,.0050,'gloss',.001,.001)
    box('tg_end',f.at(.0735,.0005,.0006),.0150,.0230,.0060,'satin',.004,.007)
    # tray, USB, socket
    f=S.at(0,q(.3560),0); plate('tray',f,rrect(.176,.044,.004),.0010,'gloss',.0004,1); box('usb',f.at(-.057,.014,.001),.0180,.0085,.0016,'satin',.0004,.0012,hole=rrect(.0140,.0050,.0004)); label('usb',f.at(-.057,.003,.0012),.010,.005); lathe('sock',f.at(.0565,.0065,.001),[(0,.0050),(.0125,.0046),(.0145,.0034),(.0152,0)],'plastic_satin',36); ctl('console.usb',f.at(-.057,.011,.002),.024,.020,.005); ctl('console.outlet',f.at(.0565,.0065,.004),.031,.031,.005,'disc')
    # speaker/sensor dome on the deck
    lathe('sun',Fr((.70,.966,.10),(0,0,1),(1,0,0)),[(0,.006),(.007,.005),(.011,.0015),(.012,0)],'plastic_satin',20); ctl('dash.sensor',Fr((.70,.970,.10),(0,0,1),(1,0,0)),.030,.030,.006,'disc')
