from cab import *
import lib, dash, cv2
def build():
    with at_node('column',(.565,.800,ZC)): build_()
def build_():
    a=rad(24); W=Fr((.352,.874,ZC),(0,0,1),(sin(a),cos(a),0)); lib.W=W
    k=.0007; px=lambda L,mx=1:A([((x-688)*k*mx,(411-y)*k) for x,y in L])
    # rim: oval section with thumb contours near 10 and 2, stitched seam on the inside
    n=132; th=np.linspace(0,2*pi,n,endpoint=False); R=.1705; rows=[]
    for t in th:
        g=sum(math.exp(-((((t-c+pi)%(2*pi))-pi)/.20)**2) for c in(rad(38),rad(142))); rr=.0150+.0022*g; rz=.0172+.0008*g; row=[]
        for s in np.linspace(0,2*pi,18,endpoint=False):
            cr,cz=cos(s),sin(s); r=R+rr*cr*(1+.10*cz) - .0012*g*(cr<0); row.append(W.p(r*cos(t),r*sin(t),rz*cz))
        rows.append(row)
    P=A(rows); L=2*pi*R; uv=np.stack(np.meshgrid(np.linspace(0,.104,18),np.linspace(0,L,n)),-1)
    grid('rim',np.concatenate([P,P[:1]]),'leather_black',cv=True,smooth=80,rev=True)
    st=A([W.p((R-.0150)*cos(t),(R-.0150)*sin(t),.0035) for t in np.linspace(0,2*pi,133)]); Nn=A([-(W.X*cos(t)+W.Y*sin(t)) for t in np.linspace(0,2*pi,133)])
    for off in(-.0022,.0022): ribbon('rimst',st+W.N*off,Nn,.0022,'stitch_k',lift=.0009)
    for t in(rad(30),rad(150),rad(215),rad(325)): # leather panel joints
        tube('joint',[W.p((R+.0158*cos(s))*cos(t),(R+.0158*cos(s))*sin(t),.0180*sin(s)) for s in np.linspace(0,2*pi,24)],.0008,'plastic_black',5,caps=False)
    # spoke backing (dark) and satin faces
    back=ccw(px([(470,352),(600,335),(776,335),(906,352),(915,440),(810,505),(748,520),(742,628),(634,628),(628,520),(566,505),(461,440)])); plate('sp_back',W.at(0,0,-.020),rpoly(back,.012,4),.014,'plastic_black',.004,3,back=True)
    SL=[(600,349),(545,352),(508,361),(484,377),(470,402),(468,428),(480,438),(515,436),(560,432),(600,434)]
    for mx in(-1,1):
        m=-mx; o=px(SL,1 if mx<0 else -1); plate('sp_s',W.at(0,0,-.006),rpoly(o,[0,.01,.01,.01,.01,.008,.006,.01,.01,0],4),.0165,'satin',.0045,3)
        pod=px([(505,386),(582,381),(584,425),(498,423)],1 if mx<0 else -1); plate('pod',W.at(0,0,.0095),rpoly(pod,.004,4),.0022,'gloss',.0010,2)
        cx=((543-688)*k)*(1 if mx<0 else -1); f=W.at(cx,(411-403)*k,.0112)
        ks=('volup','voldn','prev','next','mute') if mx<0 else ('up','down','left','right','ok')
        for id_,(x,y,w,h) in zip(ks,((0,.0098,.030,.0070),(0,-.0098,.030,.0070),(-.0185,0,.0080,.0205),(.0185,0,.0080,.0205),(0,0,.0235,.0105))):
            with at_node('w_'+id_,f.p(x,y,0),'column',f.N): box('wkey',f.at(x,y,0),w,h,.0026,'plastic_satin',.0008,.0014)
            ctl('wheel.'+id_,f.at(x,y,.0026),w,h,.0035)
        label('wheelL' if mx<0 else 'wheelR',f.at(0,0,.0028),.0470,.0280)
        low=px([(516,449),(588,453),(603,500),(549,498),(530,480)],1 if mx<0 else -1); plate('pod2',W.at(0,0,-.004),rpoly(low,.005,4),.0105,'gloss',.0022,2)
        for q,(L1) in enumerate(([(521,452),(551,454),(557,474),(530,473)],[(554,454),(585,456),(592,476),(560,474)],[(533,477),(558,478),(565,496),(550,495)],[(562,478),(593,480),(598,497),(569,496)])):
            id_=(('cruise.setup','cruise.res','cruise.setdn','cruise.onoff') if mx<0 else ('wheel.voice','wheel.phone','wheel.media','wheel.hangup'))[q]; P2=px(L1,1 if mx<0 else -1); c2=(P2.min(0)+P2.max(0))/2; z2=P2.max(0)-P2.min(0)
            with at_node('w_'+id_.split('.')[1],W.p(c2[0],c2[1],.0062),'column',W.N): plate('wk2',W.at(0,0,.0062),rpoly(P2,.0022,3),.0026,'plastic_satin',.0009,2)
            ctl(id_,W.at(c2[0],c2[1],.0088),z2[0]*.86,z2[1]*.90,.0035)
        label('cruise' if mx<0 else 'voice',W.at(((560-688)*k)*(1 if mx<0 else -1),(411-475)*k,.0091),.0600,.0360)
    # lower spoke with the open slot
    plate('sp_l',W.at(0,0,-.006),rpoly(px([(651,515),(657,600),(668,622),(708,622),(719,600),(725,515)]),[.002,.004,.008,.008,.004,.002],5),.0135,'satin',.0042,3,hole=rpoly(px([(683,532),(693,532),(696,606),(680,606)]),.003,4)); box('slotb',W.at(0,-.112,-.007),.030,.070,.003,'gloss',.001,.002)
    # airbag boss
    ctl('wheel.rim',W.at(0,.1705,.0165),.110,.030,.006); ctl('wheel.horn',W.at(0,0,.0262),.128,.128,.006,'disc')
    hn=at_node('horn',W.p(0,0,0),'column',W.N); hn.__enter__()
    prof=[(0,.0270),(.006,.02695),(.012,.0269),(.018,.0268),(.024,.0265),(.030,.0262),(.036,.0258),(.0430,.0250),(.0440,.0238),(.0455,.0238),(.0465,.0246),(.056,.0225),(.066,.0175),(.0725,.0100),(.0750,.0010),(.0752,-.014)]; lathe('boss',W,prof,'leather_black',72,smooth=60,flat=True)
    lathe('boss_r',W,[(.0432,.0246),(.0436,.0262),(.0447,.0268),(.0458,.0262),(.0462,.0246)],'chrome',72)
    # raised running pony: outline taken from the emblem already on this car model
    im=cv2.imread('/home/claude/mus/pony.png',cv2.IMREAD_UNCHANGED); m=im[...,3] if im.shape[2]==4 else im[...,0]; cs,_=cv2.findContours((m>127).astype(np.uint8),cv2.RETR_EXTERNAL,cv2.CHAIN_APPROX_NONE); cs=sorted(cs,key=cv2.contourArea)[::-1]; big=cv2.contourArea(cs[0]); al=np.concatenate([c[:,0] for c in cs if cv2.contourArea(c)>.02*big]); lo,hi=al.min(0),al.max(0); s=.062/(hi[0]-lo[0]); c0=(lo+hi)/2
    for c in cs:
        if cv2.contourArea(c)<.02*big: continue
        c=cv2.approxPolyDP(c,(hi[0]-lo[0])*.0035,True)[:,0].astype(float)
        if len(c)<4: continue
        plate('pony',W.at(0,0,.0258),A([((x-c0[0])*s*lib.PSX,-(y-c0[1])*s) for x,y in c]),.0030,'chrome',.0005,1)
    label('airbag',W.at(0,-.0585,.0218,rx=rad(-20)),.020,.0045); hn.__exit__()
    # column shroud, stalks, paddles
    e=spline([(.560,.806,0),(.500,.825,0),(.440,.843,0),(.395,.858,0)],14); tube('column',[V(x,y-.012,ZC) for x,y,_ in e],[.066-.012*i/13 for i in range(14)],'plastic_black',20,sect=lambda u:[(cos(t)*1.12,sin(t)*.80) for t in np.linspace(0,2*pi,20,endpoint=False)])
    for sg,l in((-1,'turn'),(1,'wiper')):
        o=W.at(sg*.045,.012,-.062); st_n=at_node('stalk_'+l,o.p(0,0,0),'column'); st_n.__enter__(); sx=nrm(o.p(sg*.128,.012,.018)-o.p(sg*.06,.005,.006)); sf=lambda a_:Fr(o.p(sg*a_,.0065,.0135+.09*(a_-.08)),W.X,W.Y); ctl('turn.arm' if sg<0 else 'wiper.arm',sf(.098 if sg<0 else .076),(.090 if sg<0 else .040),.026,.008,back=.020); (ctl('wiper.ring',sf(.106),.016,.028,.009,back=.020),0) if sg>0 else 0; p=[o.p(0,0,0),o.p(sg*.045,.004,.004),o.p(sg*.095,.008,.012),o.p(sg*.128,.012,.018)]; c=spline(p,16); tube('stalk',c,[.0085,.0085,.0088,.009,.0095,.0102,.0108,.0115,.012,.0123,.0125,.0125,.012,.011,.0095,.006],'plastic_satin',12,up=W.N,sect=[(cos(t)*.72,sin(t)*1.1) for t in np.linspace(0,2*pi,12,endpoint=False)]); label(l,Fr(o.p(sg*.098,.0082,.0202),W.X,W.Y),.030,.011)
        if sg>0: tube('wring',[c[11],c[12]],[.0140,.0140],'plastic_black',16,up=W.N,sect=[(cos(t)*.72,sin(t)*1.1) for t in np.linspace(0,2*pi,16,endpoint=False)])
        st_n.__exit__()
        pd=W.at(sg*.098,.030,-.034); ctl('paddle.minus' if sg<0 else 'paddle.plus',pd.at(sg*.0245,.002,.0045),.026,.052,.005); pn=at_node('paddle_'+('L' if sg<0 else 'R'),pd.p(-sg*.028,0,0),'column',W.Y); pn.__enter__(); plate('paddle',pd,rpoly([(sg*x,y) for x,y in[(-.030,.022),(.012,.040),(.034,.030),(.036,-.020),(.014,-.036),(-.030,-.018)]],.008,4),.0045,'plastic_satin',.0016,2,back=True); label('minus' if sg<0 else 'plus',pd.at(sg*.0265,.004,.0047),.010,.010); pn.__exit__()
    tl=Fr(W.p(-.052,-.048,-.105),(0,0,1),(-1,.1,0)); tl=Fr(V(.452,.784,ZC-.052),(0,0,1),(-1,.12,0)); tl=tl if tl.N[1]<0 else Fr(tl.o,-tl.X,tl.Y)
    with at_node('tiltlever',(.475,.786,ZC-.052),'column',(0,0,1)): box('tiltl',tl,.022,.062,.010,'plastic_satin',.003,.006,back=True)
    ctl('tilt',Fr((.430,.783,ZC-.052),(0,0,1),(.15,1,0)),.026,.022,.012,back=.050)
