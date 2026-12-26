from cab import *
# the stack face: one inclined frame shared by vents, head unit, dials and switches
def build():
    zs=np.linspace(-.735,.735,90)
    # ---- top pad, windscreen to front edge
    xe=lambda z:K(abs(z),(0,.30,.55,.66,.735),(.452,.450,.446,.462,.52)); ye=lambda z:K(abs(z),(0,.5,.66,.735),(.905,.904,.898,.888))
    us=np.linspace(0,1,22); P=[]
    for u in us:
        r=[]
        for z in zs: x0=.800-.24*z*z; y0=.874-.02*z*z; x=x0+(xe(z)+.006-x0)*u; y=y0+(ye(z)+.004-y0)*u+.030*sin(pi*min(1,u*1.02))*(1-.55*(abs(z)/.735)**3); r.append(V(x,y,z))
        P.append(r)
    for a,b in((.0045,-.0025),(.0015,-.0070),(0,-.0125)): P.append([V(xe(z)+a-.0015,ye(z)+.004+b-.0005,z) for z in zs])
    sheet('top',P,'soft',smooth=75)
    # defroster slot, corner tweeter grilles
    f=Fr((.735,.9055,0),(0,0,1),(1,-.16,0)); f=f if f.N[1]>0 else Fr(f.o,(0,0,-1),f.Y)
    for i in range(3): box('defr',f.at(0,-.012+i*.012,.0065),.62-.05*i,.0050,.0030,'metal_dark',.0008,.002)
    for sg in(-1,1):
        f=Fr((.600,.924,sg*.560),(0,0,1),(1,-.10,0)); f=f if f.N[1]>0 else Fr(f.o,(0,0,-1),f.Y); plate('twt',f.at(0,0,-.004),rpoly([(-.075,-.040),(.075,-.036),(.060,.045),(-.060,.045)],.018,5),.0055,'grille',.002,2); 
    # ---- passenger front pad, silver strip, carved shelf, glovebox surround
    zp=np.linspace(.168,.735,42); X=lambda z:xe(z)-.0; 
    def col(z,pts): return [V(x+X(z)-.452+(.030*S1(.60,.735,z)),y,z) for x,y in pts]
    pad=[(.4505,.8955),(.4455,.888),(.4430,.872),(.4435,.858),(.4455,.8475),(.449,.8445)]; sheet('ppad',A([col(z,spline(pad,12)) for z in zp]).transpose(1,0,2),'soft',smooth=60,rev=False)
    s=[col(z,[(.4425,.8405)])[0] for z in np.linspace(.172,.560,40)]; tube('strip',s,.0040,'satin',8,sect=[(cos(t)*.55,sin(t)*1.0) for t in np.linspace(0,2*pi,8,endpoint=False)])
    shelf=[(.449,.8375),(.462,.832),(.480,.818),(.488,.800),(.482,.783),(.462,.770),(.436,.760),(.419,.748),(.411,.732),(.413,.716),(.422,.706),(.430,.702)]
    zz=np.linspace(.150,.735,44); sheet('shelf',A([col(z,spline(shelf,30)) for z in zz]).transpose(1,0,2),'plastic_black',smooth=60,rev=False)
    low=[(.430,.702),(.433,.700),(.436,.640),(.452,.585),(.482,.545),(.530,.520),(.600,.510)]; LW=spline(low,60)   # a real opening behind the glovebox lid
    def lowp(nm,z0,z1,y0,y1,n):
        P=A([p for p in LW if y0-1e-6<=p[1]<=y1+1e-6]); ye=[y for y in(y1,y0) if not any(abs(p[1]-y)<1e-4 for p in P)]; ex=lambda y:float(np.interp(-y,-LW[:,1],LW[:,0])); L=sorted([tuple(p) for p in P]+[(ex(y),y) for y in ye if LW[:,1].min()<y<LW[:,1].max()],key=lambda p:-p[1])
        sheet(nm,A([col(z,L) for z in np.linspace(z0,z1,n)]).transpose(1,0,2),'plastic_black',smooth=60)
    lowp('glov_a',.128,.213,.0,1.,5); lowp('glov_b',.647,.735,.0,1.,6); lowp('glov_t',.213,.647,.6895,1.,20); lowp('glov_u',.213,.647,.0,.5735,20)
    ex=lambda y:float(np.interp(-y,-LW[:,1],LW[:,0]))
    for y,bx in((.6895,.4525),(.5735,.4805)): sheet('glov_r',A([[col(z,[(ex(y),y)])[0],V(bx,y,z)] for z in np.linspace(.213,.647,8)]),'felt')
    for z in(.213,.647): sheet('glov_s',A([[col(z,[(ex(y),y)])[0],V(.452+.028*(.690-y)/.118,y,z)] for y in np.linspace(.5735,.6895,8)]),'felt')
    # the shelf's inner end returns to the stack
    e=A(col(.150,spline(shelf,30))); sheet('shelf_e',[e,e+V(.03,0,-.03)],'plastic_black',rev=True)
    # glovebox lid (opens), bin with outlet and tyre-pressure switch
    gz0,gz1=.205,.655; hinge=(.470,.560,(gz0+gz1)/2)
    with at_node('glovebox',hinge):
        gp=[(.4285,.692),(.4245,.690),(.4245,.684),(.4275,.640),(.4430,.588),(.4600,.566),(.466,.564)]; sheet('glid',A([col(z,spline(gp,18)) for z in np.linspace(gz0,gz1,20)]).transpose(1,0,2),'plastic_black',smooth=50)
        for z,rv in((gz0,True),(gz1,False)): q=A(col(z,spline(gp,18))); sheet('glid_e',[q,q+V(.020,.002,0)],'plastic_black',rev=rv)
        sheet('gl_in',A([col(z,[(.440,.688),(.446,.640),(.460,.592),(.472,.570)]) for z in np.linspace(gz0+.004,gz1-.004,6)]).transpose(1,0,2),'felt',rev=True)
        c=A(col(.40,[(.4262,.655)])[0]); gf=Fr(c,(0,0,1),(.06,1,0)); plate('gl_h',gf.at(0,0,-.001),rpoly([(-.062,-.011),(.062,-.011),(.052,.011),(-.056,.011)],.003),.0035,'plastic_satin',.0012,2); plate('gl_p',gf.at(-.004,.0,.0022),rpoly([(-.050,-.0065),(.040,-.0065),(.034,.0065),(-.046,.0065)],.002),.0022,'gloss',.0008,1); ctl('glovebox.latch',gf,.128,.026,.012)
    B=[(.452,.690),(.560,.690),(.590,.640),(.585,.575),(.480,.572)]; sheet('gbin',A([[V(x,y,z) for x,y in B] for z in np.linspace(gz0+.008,gz1-.008,8)]),'felt',smooth=30,rev=True)
    for z,rv in((gz0+.008,1),(gz1-.008,0)): mesh('gbin_e',[V(x,y,z) for x,y in B],[tuple(range(5)) if rv else tuple(reversed(range(5)))],'felt')
    of=Fr((.5835,.635,.300),(0,0,1),(.10,1,0)); lathe('outlet',of,[(0,.0065),(.0115,.0063),(.0135,.0050),(.0145,0)],'plastic_satin',28); box('outc',of.at(0,.016,0),.020,.006,.003,'plastic_satin',.001,.002); label('outlet12',of.at(0,-.021,.0006),.022,.007); ctl('glovebox.outlet',of,.034,.040,.012)
    tf=Fr((.5845,.632,.560),(0,0,1),(.10,1,0)); box('tpms',tf,.026,.026,.004,'plastic_satin',.0012,.003); label('tpms',tf.at(0,0,.0044),.018,.018); ctl('glovebox.tpms',tf,.032,.032,.010)
    # ---- outer vents: deep round pods
    for sg,S in((-1,'L'),(1,'R')):
        o=V(.396,.788,sg*.597); Nn=nrm(V(-1,.06,-sg*.20)); X=nrm(np.cross(V(0,1,0),Nn)); f=Fr(o,X,np.cross(Nn,X)); f=f if f.N@Nn>0 else Fr(o,-X,np.cross(Nn,X))
        R=.0525; lathe('pod',f,[(R+.013,-.075),(R+.0125,-.045),(R+.0100,-.015),(R+.0070,-.002),(R+.0025,.0060),(R-.0015,.0072),(R-.0050,.0050),(R-.0072,-.002),(R-.0085,-.012)],'plastic_black',64)
        lathe('pod_r',f,[(R-.0080,-.010),(R-.0076,.0005),(R-.0095,.0022),(R-.0116,.0008),(R-.0125,-.010)],'plastic_satin',64)
        lathe('pod_c',f,[(R-.0122,-.004),(R-.0135,-.020),(R-.018,-.042),(0,-.046)],'gloss',44)
        with at_node('vent_'+S,f.o,axis=f.N):
            lathe('v_hub',f,[(0,.0008),(.0062,.0006),(.0088,-.0010),(.0100,-.0050),(.0100,-.016)],'satin',32); r1=R-.0135
            for a in np.linspace(0,2*pi,3,endpoint=False)+rad(90): d=f.X*cos(a)+f.Y*sin(a); e=-f.X*sin(a)+f.Y*cos(a); q=Fr(f.p(0,0,-.012)+d*(.009+r1)/2,d,e); box('v_arm',q,r1-.009,.0044,.0075,'plastic_satin',.0012,.0015)
            for rr in(.0200,.0305): 
                for a0 in(100,220,340): lathe('v_arc',f.at(0,0,-.012),[(rr+.0012,.0),(rr+.0012,.0065),(rr-.0012,.0065),(rr-.0012,.0)],'plastic_satin',20,a0=rad(a0),a1=rad(a0+100))
            tab=f.at((r1-.006)*cos(rad(90)),(r1-.006)*sin(rad(90)),-.004); box('v_tab',tab,.012,.006,.004,'plastic_satin',.001,.0015); ctl('vent.'+S,f,.095,.095,.012,'disc')
        # pod collar melts into the dash end
        n=40; th=np.linspace(0,2*pi,n,endpoint=False); a=A([f.p((R+.0125)*cos(t),(R+.0125)*sin(t),-.040) for t in th]); b=A([V(.470,.795+.092*sin(t)*(1 if sin(t)>0 else 1.05),sg*(.610)+.098*cos(t)*(f.X[2])) for t in th]); c=A([V(.60,.79+.10*sin(t),sg*.625+.108*cos(t)*(f.X[2])) for t in th]); sheet('collar',[a,b,c],'soft',cv=True,smooth=80,rev=True)
    # ---- centre vents with hazard switch
    a=rad(5); F=Fr((.4465,.8665,0),(0,0,1),(sin(a),cos(a),0)); o=rpoly([(-.166,.0285),(.166,.0285),(.166,-.0265),(-.166,-.0265)],.004)
    plate('vpan',F.at(0,0,-.030),o,.030,'plastic_black',.002,2)
    for sg,S in((-1,'CL'),(1,'CR')):
        c=F.at(sg*.0735,.000,0); w,h=.1130,.0385; plate('vfr',c.at(0,0,-.0005),rrect(w+.007,h+.007,.004),.0040,'gloss',.0012,2,hole=rrect(w,h,.0025)); box('vbk',c.at(0,0,.0001),w,h,.0004,'void',.0001,.001)
        with at_node('vent_'+S,c.p(0,0,-.010),axis=c.X):
            for y in(-.0115,0,.0115): box('vsl',c.at(0,y,.0010,rx=rad(-64)),w-.004,.0095,.0018,'plastic_satin',.0006,.0008)
            box('vtab',c.at(0,0,.0046),.030,.0050,.0036,'satin',.0011,.0015)
        for x in np.linspace(-w/2+.012,w/2-.012,7): box('vv',c.at(x,0,.0002),.0013,h-.003,.0012,'metal_dark',.0002,.0003)
        ctl('vent.'+S,c,w,h,.012)
        wh=F.at(sg*.1480,0,-.0005); box('vwheel_s',wh,.0072,.030,.0016,'void',.0002,.001); lathe('vwheel',Fr(F.p(sg*.1480,0,-.0045),F.Y,F.N).at(0,0,-.0026),[(0,0),(.0100,0),(.0105,.0006),(.0105,.0046),(.0100,.0052),(0,.0052)],'plastic_satin',26); ctl('ventwheel.'+S,wh,.013,.034,.012)
    hz=F.at(0,.0005,0); box('hz_f',hz.at(0,0,-.0005),.0300,.0420,.0045,'satin',.0014,.0030); box('hz',hz.at(0,0,.0036),.0250,.0365,.0024,'plastic_satin',.0010,.002); label('hazard',hz.at(0,0,.0062),.0150,.0130); ctl('hazard',hz.at(0,0,.0035),.030,.042,.010)
    # ---- head unit
    b=rad(13); H=Fr((.4040,.7755,0),(0,0,1),(sin(b),cos(b),0)); lib.HU=H; hw,hh=.1270,.0700
    plate('hu_b',H.at(0,0,-.055),rrect(2*hw-.006,2*hh-.004,.006),.056,'plastic_black',.002,2); plate('hu',H.at(0,0,0),rrect(2*hw,2*hh,.0055,5),.0085,'panel_grey',.0022,3)
    plate('hu_g',H.at(0,-.0005,.0076),rrect(.1865,.1215,.0025),.0020,'gloss',.0008,1); screen('star',H.at(0,.0010,.0097),.1740,.1044,.0003)
    for sg,k,lb in((-1,'vol','volume'),(1,'tune','tune')):
        q=H.at(sg*.1100,.0405,.0085)
        with at_node('knob_'+k,q.o,axis=q.N):
            n=56; th=np.linspace(0,2*pi,n,endpoint=False); pr=[(0,.0128),(.0062,.0127),(.0080,.0118),(.0084,.0100),(.0086,.0020),(.0096,.0006),(.0100,0)]
            sheet('kn',A([[q.p((r+(.00022 if i%2 and .001<z<.0115 else 0))*cos(t),(r+(.00022 if i%2 and .001<z<.0115 else 0))*sin(t),z) for r,z in pr] for i,t in enumerate(th)]),'plastic_satin',cu=True,smooth=35); box('kn_m',q.at(0,.0058,.0121),.0010,.0032,.0008,'decal_w',.0002,.0003)
        label(lb,H.at(sg*.1100,.0585,.0087),.0240,.0085); ctl('head.'+k+'.turn',q,.0290,.0290,.016,'disc',.55); ctl('head.'+k+'.press',q.at(0,0,.004),.0150,.0150,.0130,'disc')
    for sg,ks in((-1,('home','phone','apps')),(1,('radio','seekup','seekdn'))):
        box('hk_f',H.at(sg*.1095,-.0095,.0080),.0265,.0520,.0016,'gloss',.0006,.002)
        for i,k in enumerate(ks): q=H.at(sg*.1095,.0072-.0167*i,.0092); box('hk',q,.0245,.0140,.0034,'plastic_satin',.0010,.0012); label('hk_'+k,q.at(0,0,.0036),.0200,.0090); ctl('head.'+k,q,.0265,.0160,.010)
        for i in range(2): box('hk_r',H.at(sg*.1095,-.0012-.0167*i,.0122),.0262,.0016,.0014,'satin',.0004,.0006)
    label('nfc',H.at(.1090,-.0555,.0087),.0085,.0085)
    # ---- dial panel + switch row, set back under the screen
    c=rad(24); D=Fr((.4180,.6350,0),(0,0,1),(sin(c),cos(c),0)); lib.DP=D
    ol=rpoly([(-.150,.055),(.150,.055),(.128,-.095),(-.128,-.095)],.004); plate('dp',D.at(0,0,-.050),ol,.050,'plastic_black',.002,2)
    for i,(x,k) in enumerate(((-.0660,'tempL'),(0,'fan'),(.0660,'tempR'))):
        q=D.at(x,.0170,.0); lathe('d_base',q,[(.0290,-.001),(.0290,.0030),(.0280,.0044),(.0262,.0046)],'satin',56); lathe('d_wall',q,[(.0262,.0050),(.0262,.0)],'gloss',48)
        with at_node('dial_'+k,q.o,axis=q.N):
            n=72; th=np.linspace(0,2*pi,n,endpoint=False); pr=[(.0258,.0010),(.0256,.0125),(.0250,.0152),(.0238,.0162),(.0226,.0157),(.0219,.0140),(.0217,.0100)]
            sheet('ring',A([[q.p((r+(.00035 if i%2 and .003<z<.0140 and r>.0245 else 0))*cos(t),(r+(.00035 if i%2 and .003<z<.0140 and r>.0245 else 0))*sin(t),z) for r,z in pr] for i,t in enumerate(th)]),['knurl','satin'],cu=True,smooth=40,fm=lambda i,j:1 if j>=1 else 0)
        lathe('d_glass',q,[(0,.0116),(.0217,.0112)],'gloss',44,flat=True); screen('clim'+'012'[i],q,.0400,.0400,.0120); ctl('climate.'+k,q,.0580,.0580,.018,'disc')
    for x in(-.0330,.0330): box('lnk',D.at(x,.0170,.0),.0140,.0085,.0030,'plastic_satin',.0010,.001)
    # upper row (two + two) and the five lower toggle keys
    for x,w,k in((-.0520,.0420,'auto'),(-.0065,.0420,'onoff'),(.0360,.0370,'ac'),(.0745,.0350,'maxac')):
        q=D.at(x-.0025,-.0255,.0004); box('ukey',q,w,.0118,.0038,'plastic_satin',.0010,.0014); label('u_'+k,q.at(0,0,.0040),w-.003,.0098); ctl('climate.'+k,q,w,.0125,.010)
    for i,k in enumerate(('defrost','reardef','mode','recirc','sync')):
        q=D.at(-.0560+.0280*i,-.0485,.0004); s=[(.0105,.0010),(.0095,.0062),(.0060,.0078),(-.0040,.0098),(-.0130,.0136),(-.0150,.0136),(-.0155,.0118),(-.0130,.0085),(-.0110,.0010)]; w=.0248
        P=[[q.p(u*w/2,y,z) for y,z in s] for u in(-1,-.94,0,.94,1)]; P=A(P); P[0]=P[0]*.0+A([q.p(-w/2+.0004,y*.985,z*.94) for y,z in s]); P[-1]=A([q.p(w/2-.0004,y*.985,z*.94) for y,z in s]); sheet('lkey',P,'panel_silver',cv=False,smooth=30,rev=True)
        for kk,rv in((0,False),(-1,True)): mesh('lk_e',P[kk],[tuple(range(9)) if rv else tuple(reversed(range(9)))],'panel_silver')
        qq=Fr(q.p(0,-.0015,.0096),q.X,nrm(q.p(0,.0060,.0078)-q.p(0,-.0040,.0098))); label('l_'+k,qq.at(0,.0005,-.0006),.0200,.0140); ctl('climate.'+k,q,.0260,.0290,.017)
    # engine start button, on its own pod to the driver's side
    q=Fr(D.p(-.1345,.0300,.0140),V(-.10,0,1),D.Y); lib.STARTF=q; lathe('st_pod',q,[(.0300,-.055),(.0292,-.012),(.0275,-.002),(.0250,.0015)],'plastic_black',56); lathe('st_r',q,[(.0252,-.001),(.0250,.0045),(.0232,.0066),(.0212,.0060),(.0204,.0030),(.0200,-.002)],'chrome',56)
    with at_node('btn_start',q.o,axis=q.N): lathe('st_b',q,[(0,.0036),(.0165,.0034),(.0186,.0022),(.0192,-.001)],'plastic_satin',48,flat=True); label('start',q.at(0,0,.0040),.0250,.0250); ctl('start',q,.0460,.0460,.012,'disc')
    # ---- driver's lower panel, knee bolster, end cap
    zk=np.linspace(-.735,-.150,36); kn=[(.452,.835),(.440,.800),(.424,.760),(.420,.715),(.430,.665),(.455,.610),(.500,.560),(.570,.530)]; 
    zk=np.unique(np.r_[zk,[ZC+s*d for s in(-1,1) for d in(.160,.166,.172,.178,.184)]]); kn2=[(.500,.735),(.470,.738),(.440,.734),(.424,.722),(.430,.665),(.455,.610),(.500,.560),(.570,.530)]   # the panel drops away under the gauges
    kA,kB=A(spline(kn,26)),A(spline(kn2,26)); kz=lambda z: kA+(kB-kA)*S1(.184,.160,abs(z-ZC))
    sheet('knee',A([[V(x+.036*S1(-.62,-.735,z)+.0*z,y-.012*S1(-.30,-.17,z),z) for x,y in kz(z)] for z in zk]).transpose(1,0,2),'plastic_black',smooth=60)
    q=Fr((.4215,.704,-.612),(.18,0,1),(-.10,1,0)); lib.LLP=q; plate('llp',q,rpoly([(-.038,-.052),(.036,-.050),(.040,.046),(.028,.053),(-.030,.053),(-.040,.044)],.010),.0065,'plastic_satin',.0025,3)
    w_=q.at(.0,.020,.0065); box('dim_f',w_,.0300,.0440,.0022,'gloss',.001,.003)
    with at_node('dimmer',w_.p(0,0,-.006),axis=w_.X): 
        r=.0165; n=40; th=np.linspace(-pi,pi,n,endpoint=False); fw=w_.at(-.004,0,-.0085); sheet('dimw',[[fw.p(-.0085 if j==0 else .0085,(r+(.0004 if i%2 else 0))*sin(t),(r+(.0004 if i%2 else 0))*cos(t)) for i,t in enumerate(th)] for j in(0,1)],'rubber',cv=True,smooth=30,rev=True); label('dimdots',fw.at(.0045,0,r+.0002),.0042,.0200)
    label('dimicon',w_.at(.0,-.0265,.0004),.0090,.0070); ctl('dimmer',w_,.034,.050,.014); t=q.at(0,-.032,.0065); box('trk',t,.0290,.0270,.0040,'plastic_satin',.0014,.003); label('trunk',t.at(0,0,.0044),.0190,.0085); ctl('trunk',t,.032,.030,.010)
    # bonnet release under the dash
    q=Fr((.470,.560,-.560),(0,0,1),(.5,1,0)); box('hoodr',q,.054,.026,.014,'plastic_satin',.004,.006); label('hood',q.at(0,.0,.0145),.0200,.0120); ctl('hood',q,.062,.034,.020)
    cluster()
def cluster():
    # ---- binnacle: lens tilted to the driver, deep hood with a soft visor
    a=rad(20); C=Fr((.4640,.8300,ZC+.004),(0,0,1),(sin(a),cos(a),0)); lib.CL=C; W,Hh=.2900,.1130
    k=W/1050.; px=lambda L:A([((x-744)*k,(365-y)*k) for x,y in L])      # traced from the guide's drawing (its own pixel grid)
    o=px([(221,494),(224,440),(236,392),(262,345),(306,290),(370,245),(440,211),(520,181),(600,161),(640,155),(848,155),(890,161),(968,181),(1048,211),(1118,245),(1182,290),(1226,345),(1252,392),(1264,440),(1267,494),(1262,530),(1250,552),(1228,563),(840,563),(800,572),(744,577),(688,572),(648,563),(260,563),(238,552),(226,530)]); lib.CLO=o
    mesh('cl_back',C.p(ccw(o)[:,0],ccw(o)[:,1],np.full(len(o),-.0006)),[tuple(range(len(o)))],'void',smooth=180); screen('cluster',C,1100*k,440*k,0)
    # frame lip around the lens, tub, and brow
    oo=ccw(rpoly(o,.004,2)); n=len(oo); rows=[]
    for g,z in((0,0.0004),(-.0010,.0050),(-.0050,.0080),(-.0120,.0100)): q=inset(oo,g); rows.append(C.p(q[:,0],q[:,1],np.full(n,z)))
    sheet('cl_lip',rows,'plastic_black',cv=True,smooth=50,rev=False)
    # tub: superellipse rings opening toward the driver
    N=96; th=np.linspace(0,2*pi,N,endpoint=False); R0=A(inset(oo,-.0118)); 
    ang=np.arctan2(R0[:,1]+.004,R0[:,0]); od=np.argsort(ang); th0=ang[od]; rr=np.linalg.norm(R0+V(0,.004),axis=1)[od]; base=np.interp(th,np.r_[th0-2*pi,th0,th0+2*pi],np.r_[rr,rr,rr])
    def ring(sx,up,dn,z,lift=0,shift=0):
        out=[]
        for t,r in zip(th,base): c,s=cos(t),sin(t); y=-.004+r*s*(up if s>0 else dn)+lift*max(0,s); out.append(C.p(r*c*sx+shift,y,z))
        return A(out)
    r=[ring(1,1,1,.0100),ring(1.015,1.03,1.01,.030),ring(1.04,1.10,1.04,.060,.004),ring(1.075,1.17,1.05,.088,.008),ring(1.10,1.20,1.06,.098,.010)]; sheet('tub',r,'soft',cv=True,smooth=80,rev=False)
    # brow: from the tub's front edge over the top and back into the dash
    top=(th>-.10)&(th<pi+.10)|(th>2*pi-.10); idx=[i for i in np.argsort(((th+pi/2)%(2*pi))) if -.16<((th[i]+pi/2)%(2*pi))-pi/2<pi+.16]; e=r[-1][idx]; m=len(idx); u=np.linspace(0,1,m); rows=[]
    ctr=C.p(0,-.004,.098)
    for dx,off,bl in((0,0,0),(-.0030,.0030,0),(-.0040,.0075,0),(-.0020,.0120,0),(.0040,.0155,0),(.020,.0185,0),(.055,.0200,0),(.110,.0170,.20),(.170,.0080,.62),(.230,0,1)):
        row=[]
        for p in e:
            d=p-ctr; d[0]=0; d=nrm(d); q=p+d*off*1.0+V(dx,0,0); yd=.874+.030; xw=q[0]; ydeck=float(np.interp(xw,(.45,.52,.60,.70,.80),(.905,.922,.925,.908,.872)))-.004; y=q[1]*(1-bl)+min(ydeck,q[1]+.01)*bl if q[1]>ydeck-.01 or bl>0 else q[1]; row.append(V(xw,y,q[2]))
        rows.append(row)
    P=A(rows); sheet('brow',P,'suede',smooth=80,rev=False)
    mesh('fill',[V(.505,.69,-.60),V(.505,.69,-.125),V(.505,.900,-.125),V(.505,.900,-.60)],[(0,1,2,3)],'void',smooth=180)   # nothing to see through beside the gauges
    # wing that sweeps toward the centre of the car
    nn=surf_normals(P); 
    # below the lens: cover down to the column
    sheet('valance',A([[C.p(x,-.0585-.004*abs(x)/.14,.010),C.p(x*1.02,-.068,.055),C.p(x*1.04,-.078,.086),C.p(x*1.05,-.105,.075),C.p(x*1.05,-.150,.030)] for x in np.linspace(-.165,.165,20)]),'plastic_black',smooth=70)
    # trip reset, left of the lens
    q=Fr((.4180,.8060,ZC-.182),(.30,0,1),(.18,1,0)); lathe('tr_p',q,[(.0205,-.030),(.0200,-.004),(.0185,0),(.0150,.0012)],'plastic_black',40); lathe('tr_b',q,[(0,.0052),(.0120,.0050),(.0136,.0038),(.0140,0)],'plastic_satin',40,flat=True); label('trip',q.at(0,0,.0056),.0200,.0140); ctl('trip',q,.036,.036,.012,'disc')
