from cab import *
from dash import *
topy=lambda x:K(x,(-.52,-.34,-.20,-.02,.03,.17,.28,.36,.40),(.530,.538,.542,.540,.532,.524,.528,.538,.550))
def T(x,z,n=0):
    e=.01; t=nrm(V(2*e,topy(x+e)-topy(x-e),0)); f=Fr((x,topy(x),z),(0,0,1),t); return (f if f.N[1]>0 else Fr((x,topy(x),z),(0,0,-1),t)).at(0,0,n)
def build():
    zl=lambda x:K(x,(-.52,-.10,.12,.24,.34,.40),(-.080,-.086,-.094,-.104,-.112,-.120)); zr=lambda x:K(x,(-.52,-.10,.12,.24,.34,.40),(.080,.084,.090,.102,.112,.120))
    xs=np.linspace(-.52,.40,66); rows=[]; prof=[(0,-.33),(.004,-.22),(.009,-.12),(.006,-.055),(.001,-.024),(-.004,-.011),(-.012,-.0030),(-.024,-.0004)]
    for x in xs:
        y=topy(x); a,b=zl(x),zr(x); L=[V(x,max(.21,y+dy),a-dz) for dz,dy in prof]; R=[V(x,max(.21,y+dy),b+dz) for dz,dy in prof][::-1]; mid=[V(x,y+.0010*(1-((2*u-1)**2)),a+.024+(b-a-.048)*u) for u in np.linspace(0,1,33)[1:-1]]; rows.append(L+mid+R)
    from matplotlib.path import Path
    skip=lambda c:c[1]>topy(c[0])-.004 and ((-.330<c[0]<-.045 and -.060<c[2]<.060) or (.185<c[0]<.350 and abs(c[2])<.060) or (-.045<c[0]<.155 and -.082<c[2]<-.046))
    P=np.asarray(A(rows),float); nu,nv=P.shape[:2]; Fc=[f for f in grid_faces(nu,nv)]; VV=P.reshape(-1,3); keep=[f for f in Fc if not skip(VV[list(f)].mean(0))]; mesh('con',VV,keep,'plastic_black',None,None,60); mesh('con_bk',P[0],[tuple(range(nv))],'plastic_black')
    # stack side walls, satin frame that runs down the stack and round the shifter
    D=lib.DP
    for sg in(-1,1):
        w=[D.p(sg*(.150 if v>.03 else .150-.022*(.055-v)/.15),v,0) for v in np.linspace(.055,-.095,10)]; z_=w[-1][2]; sheet('stk_w',[[p+V(d,0,0) for d in(0,.06,.14,.22)] for p in w],'plastic_black',rev=sg<0,smooth=50)
    pts=[D.p(-.1315,.030,.0015),D.p(-.1290,-.035,.0015),D.p(-.1250,-.090,.0022)]; q=[V(.345,topy(.345)+.0045,-.1055),V(.270,topy(.27)+.0045,-.0930),V(.205,topy(.205)+.0045,-.0780),V(.176,topy(.176)+.0045,-.0560),V(.166,topy(.166)+.0045,-.0200)]; h=pts+q; full=h+[p*V(1,1,-1) for p in h[::-1]]; pth=spline(full,150); Nn=[]; 
    for i in range(150): t=pth[min(149,i+1)]-pth[max(0,i-1)]; Nn.append(t)
    # flat satin band, about 9 mm wide
    up=[]; 
    for i,p in enumerate(pth): k=S1(.36,.40,p[0]); up.append(nrm(lib.DP.N*k+V(0,1,0)*(1-k)))
    up=A(up); T_=A([nrm(v) for v in Nn]); sd=A([nrm(np.cross(u,t)) for u,t in zip(up,T_)]); sec=[(-.0052,-.002),(-.0050,.0018),(-.0036,.0032),(.0036,.0032),(.0050,.0018),(.0052,-.002)]; sheet('frame',[[p+s*a+u*b for a,b in sec] for p,s,u in zip(pth,sd,up)],'satin',smooth=40,rev=False)
    # ---- shifter: plate, boot, lever, reverse collar, knob
    c=V(.268,0,-.002); f=T(.268,-.002); s=f.X[2]
    plate('sh_pl',f.at(0,0,-.0015),rpoly([(-.062,.062),(.062,.062),(.058,-.045),(.036,-.078),(-.036,-.078),(-.058,-.045)],.012,4),.0035,'gloss',.0012,2,hole=rpoly([(-.050,.052),(.050,.052),(.046,-.040),(.029,-.066),(-.029,-.066),(-.046,-.040)],.010,4))
    B0=ccw(rpoly([(-.0505,.0525),(.0505,.0525),(.0465,-.0405),(.0295,-.0665),(-.0295,-.0665),(-.0465,-.0405)],.010,5)); m=len(B0)
    piv=f.p(0,-.006,-.030)
    with at_node('shifter',piv,axis=(0,0,1)):
        rows=[]; 
        for u in np.linspace(0,1,17): k_=1-.735*u**.78; w=1+.060*sin(u*pi*4.6)*(1-u)**.6*(u>0); rows.append([f.p(p[0]*k_*(w+.035*(1-u)*cos(4*math.atan2(p[1],p[0]))),(p[1]+.006)*k_*w-.006+.004*u,.0005+.050*u**1.1) for p in B0])
        sheet('boot',rows,'leather_black',cv=True,smooth=80)
        ln=[A([rows[i][int(np.argmin(np.abs(B0[:,0]-dx)+(B0[:,1]>0)*9))] for i in range(1,16)]) for dx in(-.0032,.0032)]
        for l in ln: ribbon('st',l,A([nrm(V(-.8,.8,0))]*len(l)),.0026,'stitch_r',lift=.0010)
        P0=f.p(0,-.002,.046); P1=V(P0[0]-.004,.632,P0[2]); ax=nrm(P1-P0); X=V(0,0,1); g=Fr(P0,X,np.cross(ax,X)); g=g if g.N@ax>0 else Fr(P0,-X,np.cross(ax,-X)); H=np.linalg.norm(P1-P0)
        lathe('shaft',g,[(.0150,-.004),(.0145,.004),(.0110,.008),(.0092,.012),(.0092,H-.004)],'plastic_satin',30)
        kn=[(0,.0438),(.0120,.0436),(.0180,.0426),(.0205,.0408),(.0218,.0370),(.0240,.0300),(.0248,.0215),(.0236,.0120),(.0200,.0040),(.0160,-.0010),(.0125,-.0040)]; q=g.at(0,0,H); lathe('knob',q,kn[4:],'leather_black',44,smooth=60); lathe('knob_c',q,kn[:5],'satin',44,smooth=30,flat=True); lathe('knob_b',q,[(.0128,-.0030),(.0140,-.0045),(.0138,-.0075),(.0110,-.0090)],'satin',36)
        tp=Fr(q.p(0,0,.0440),V(0,0,1),V(1,0,0)); tp=tp if tp.N[1]>0 else Fr(tp.o,V(0,0,-1),V(1,0,0)); label('pattern',tp.at(0,0,.0002),.0300,.0300); ctl('shifter.knob',Fr(q.p(0,0,.018),V(0,0,1),V(0,1,0)),.052,.052,.026,back=.026)
        with at_node('collar',g.p(0,0,H*.42),'shifter',axis=g.N): r=g.at(0,0,H*.36); lathe('col',r,[(.0100,-.004),(.0170,-.003),(.0186,.000),(.0186,.0045),(.0160,.0070),(.0140,.0095),(.0140,.0170),(.0158,.0190),(.0158,.0225),(.0105,.0240)],'plastic_satin',40); ctl('shifter.collar',Fr(r.p(0,0,.010),V(0,0,1),V(0,1,0)),.040,.030,.020,back=.020)
    ctl('shifter.boot',f.at(0,-.040,.010),.070,.045,.016)
    # ---- driving-mode keys: VSC OFF, blank, TRACK
    f=T(.103,.024); s=f.X[2]; plate('mk_f',f.at(0,0,-.001),rrect(.0840,.0290,.004),.0026,'gloss',.0010,2)
    for i,k in enumerate(('vscoff','blankkey','track')):
        q=f.at(s*(-.0272+.0272*i),0,.0014); box('mk',q,.0258,.0245,.0044,'panel_silver',.0014,.0022); 
        if k!='blankkey': qq=Fr(q.p(0,0,.0046),V(0,0,1),V(1,0,0)); qq=qq if qq.N[1]>0 else Fr(qq.o,V(0,0,-1),V(1,0,0)); label('m_'+k,qq,.0215,.0200); ctl('mode.'+k,qq.at(0,0,-.003),.0272,.0270,.010)
    # ---- seat-heater rockers
    f=T(.052,.024); plate('sh_f',f.at(0,0,-.001),rrect(.0600,.0345,.005),.0030,'gloss',.0012,2)
    for i,S in enumerate(('L','R')):
        q=f.at(s*(-.0145+.0290*i),0,.0010)
        with at_node('heat_'+S,q.o,axis=(0,0,1)):
            w=.0245; pr=[(-.0150,.0005),(-.0148,.0062),(-.0070,.0042),(0,.0034),(.0070,.0042),(.0148,.0062),(.0150,.0005)]; P=[[q.p(u*w/2,y,z) for y,z in pr] for u in(-1,-.92,.92,1)]; sheet('hk',P,'plastic_satin',smooth=25,rev=False)
            for kk,rv in((0,True),(-1,False)): mesh('hk_e',P[kk],[tuple(range(7)) if rv else tuple(reversed(range(7)))],'plastic_satin')
            qq=Fr(q.p(0,0,.0064),V(0,0,1),V(1,0,0)); qq=qq if qq.N[1]>0 else Fr(qq.o,V(0,0,-1),V(1,0,0)); label('heat',qq.at(0,0,-.0002),.0210,.0270)
        qq=Fr(q.p(0,0,.0020),V(0,0,1),V(1,0,0)); qq=qq if qq.N[1]>0 else Fr(qq.o,V(0,0,-1),V(1,0,0)); ctl('heat%s.hi'%S,qq.at(0,.0092,0),.0270,.0125,.010); ctl('heat%s.off'%S,qq,.0270,.0058,.010); ctl('heat%s.lo'%S,qq.at(0,-.0092,0),.0270,.0125,.010)
    # ---- mechanical handbrake with its release button
    zc=-.0640; f=T(.050,zc); plate('hb_r',f.at(0,0,-.001),rrect(.0400,.206,.010,6),.0036,'plastic_satin',.0014,2,hole=rrect(.0310,.196,.007,6))
    with at_node('handbrake',(-.040,.500,zc),axis=(0,0,1)):
        rows=[]; ly=lambda x: np.interp(x,(-.028,.040,.120,.205),(topy(-.03)+.030,topy(.04)+.050,topy(.12)+.072,topy(.2)+.094))   # the boot climbs to the underside of the lever along its whole length
        for u in np.linspace(0,1,17):
            k_=1-.42*u+.05*sin(u*15)*(1-u); B=rrect(.0315*k_,.192*(1-.22*u),.007*(1-.3*u),6); e_=sin(u*pi/2)**.8; r_=[]
            for p in B: q0=f.p(p[0],p[1]+.004*u,-.004); r_.append(V(q0[0],q0[1]+(ly(q0[0])-.004-q0[1])*e_,q0[2]))
            rows.append(r_)
        sheet('hb_b',rows,'leather_black',cv=True,smooth=80)
        c=spline([(-.028,topy(-.03)+.030,zc),(.040,topy(.04)+.050,zc),(.120,topy(.12)+.072,zc),(.205,topy(.2)+.094,zc)],30); rr=np.interp(np.linspace(0,1,30),(0,.1,.35,.6,.8,.93,1),(.0110,.0135,.0142,.0146,.0156,.0150,.0128)); tube('hb_l',c,rr,'leather_black',22,sect=[(cos(t)*.94,sin(t)*1.10) for t in np.linspace(0,2*pi,22,endpoint=False)]); dstitch(c[1:-2]+V(0,.0162,0),[V(-.2,1,0)]*27,[V(0,0,1)]*27,.0078)
        e=nrm(c[-1]-c[-3]); q=Fr(c[-1],V(0,0,1),np.cross(e,V(0,0,1))); q=q if q.N@e>0 else Fr(c[-1],V(0,0,-1),np.cross(e,V(0,0,-1))); lathe('hb_t',q,[(.0128,-.003),(.0130,.0010),(.0118,.0030),(.0080,.0034)],'satin',30); lathe('hb_btn',q,[(0,.0140),(.0050,.0136),(.0066,.0118),(.0068,.0020)],'chrome',26)
        ctl('handbrake.button',Fr(q.p(0,0,.004),V(0,0,1),V(0,1,0)),.030,.034,.020,back=.012); g=Fr(c[17],V(1,0,0),V(0,0,-1)); g=g if g.N[1]>0 else Fr(c[17],V(1,0,0),V(0,0,1)); ctl('handbrake.lever',g,.135,.036,.022,back=.016)
    # ---- rear console: split lid over cupholders, AUX and USB
    x0,x1=-.040,-.335; ym=topy(-.19)
    f=Fr((-.1875,ym+.0005,0),(0,0,1),(1,0,0)); f=f if f.N[1]>0 else Fr(f.o,(0,0,-1),f.Y); s=f.X[2]
    plate('cb_f',f.at(0,0,-.002),rrect(.1300,.3050,.010,5),.0060,'plastic_satin',.0020,2,hole=rrect(.1180,.2930,.007,5))
    W=[f.p(rrect(.1180*k_,.2930*k_,.007,5)[:,0],rrect(.1180*k_,.2930*k_,.007,5)[:,1],np.full(24,z)) for k_,z in((1,.002),(.985,-.045),(.97,-.105))]; sheet('cb_w',W,'plastic_black',cv=True,smooth=50); mesh('cb_fl',W[-1],[tuple(range(24))],'felt')
    for x in(-.115,-.205): # cupholders
        q=Fr((x-.020,ym-.058,0),f.X,f.Y); lathe('cup',q,[(.0480,.0),(.0420,.0010),(.0400,-.0015),(.0385,-.030),(.0370,-.044),(0,-.044)],'plastic_satin',40); ctl('console.cup'+('1' if x>-.15 else '2'),q.at(0,0,-.010),.080,.080,.014,'disc')
    q=Fr((-.0500,ym-.030,0),(0,0,1),(0,1,0)); box('pt',q.at(0,0,-.002),.104,.040,.004,'plastic_satin',.001,.003)
    for z,w,h,k in((-.030,.010,.010,'aux'),(.010,.014,.0065,'usb1'),(.034,.014,.0065,'usb2')):
        p=q.at(z,.002,.002)
        if k=='aux': lathe('aux',p,[(.0022,.0002),(.0040,.0012),(.0056,.0008),(.0060,0)],'satin',22); lathe('auxh',p,[(0,.0003),(.0022,.0003)],'void',18)
        else: box('usb',p,w,h,.0012,'satin',.0003,.0008,hole=rrect(w-.003,h-.003,.0003)); box('usbh',p,w-.003,h-.003,.0004,'void',.0001,.0002)
        ctl('console.'+k,p,.022,.022,.010)
    label('auxusb',q.at(.004,-.0115,.0022),.0700,.0080)
    for sg,S in((-1,'L'),(1,'R')):
        with at_node('lid_'+S,(-.1875,ym+.006,sg*.0600),axis=(1,0,0)):
            g=Fr((-.1875,ym+.0050,sg*.0296),(0,0,1),(1,0,0)); g=g if g.N[1]>0 else Fr(g.o,(0,0,-1),g.Y); plate('lid',g,rrect(.0574,.2880,.007,5),.0110,'leather_black',.0045,4,back=True,dome=.0010); box('lid_u',g.at(0,0,-.003),.050,.278,.0032,'plastic_black',.001,.005); ctl('console.lid'+S,g.at(0,-.02,.006),.054,.235,.014)
    q=Fr((-.052,ym+.0165,0),f.X,f.Y); 
    with at_node('lid_R'): box('lt',Fr((-.050,ym+.0130,.006),f.X,f.Y),.046,.020,.0050,'plastic_satin',.002,.005); ctl('console.latch',Fr((-.050,ym+.0140,.006),f.X,f.Y),.052,.028,.014)
def pedals():
    # carpet: footwells, tunnel sides, rear floor
    fy=lambda x:K(x,(-.52,-.40,.0,.42,.56,.66,.76,.84),(.214,.212,.212,.216,.232,.300,.440,.560)); xs=np.concatenate([np.linspace(-.52,.45,16),np.linspace(.50,.84,12)]); zs=np.linspace(-.70,.70,44)
    sheet('floor',[[V(x,fy(x)+.050*S1(.640,.70,abs(z))+.10*S1(.20,.12,abs(z)),z) for z in zs] for x in xs],'carpet',smooth=80); sheet('fire',[[V(.84,.56,z),V(.852,.66,z),V(.84,.78,z),V(.80,.87,z)] for z in np.linspace(-.72,.72,10)],'carpet',smooth=80,rev=True)
    for sg in(-1,1):
        q=[(-.02,sg*.150),(.55,sg*.165),(.56,sg*.600),(-.02,sg*.620)][::sg]; c=A(q); n,m=26,22; P=[]
        for i in range(n):
            r=[]
            for j in range(m): a,b=i/(n-1),j/(m-1); p=(1-a)*(1-b)*c[0]+a*(1-b)*c[1]+a*b*c[2]+(1-a)*b*c[3]; r.append(V(p[0],fy(p[0])+.010,p[1]))
            P.append(r)
        P=A(P); grid('fmat',P,'floormat',uv=P[...,[2,0]],smooth=80); e=np.concatenate([P[0,:],P[1:,-1],P[-1,-2::-1],P[-2:0:-1,0]]); tube('bind',e,.0042,'leather_black',8,closed=True)
        lf=Fr((.03,fy(.03)+.0112,sg*.50),(0,0,1),(1,0,0)); lf=lf if lf.N[1]>0 else Fr(lf.o,(0,0,-1),lf.Y); label('matbrz',lf.at(0,0,0),.105,.030)
    def pad(node,c,w,h,tilt,studs,arm,back=.0065,top=1.):
        f=Fr(c,(0,0,1),(sin(tilt),cos(tilt),0)); o=rpoly([(-w/2*top,h/2),(w/2*top,h/2),(w/2,-h/2),(-w/2,-h/2)],.012,5)
        cm=at_node(node,arm[-1],axis=(0,0,1)) if node else at_node('cabin')
        with cm:
            plate('ped',f,o,.0060,'alu',.0018,2,back=True)
            for x,y,r in studs: lathe('stud',f.at(x*w,y*h,.0060),[(0,.0016),(r*.72,.0016),(r,.0004)],'rubber',18); lathe('studr',f.at(x*w,y*h,.0058),[(r*1.03,0),(r*1.12,.0012),(r*1.24,.0)],'alu',18)
            if arm: tube('arm',spline(arm,14),.0085,'metal_dark',10)
        return f
    big=[(-.24,.40,.0085),(.26,.32,.0060),(0,.20,.0105),(-.28,.08,.0060),(.27,.04,.0085),(-.12,-.08,.0085),(.22,-.20,.0060),(-.24,-.27,.0100),(.10,-.40,.0085),(.30,-.36,.0045)]; sm=[(-.26,.26,.0075),(.26,.26,.0075),(0,.02,.0095),(-.28,-.24,.0070),(.28,-.24,.0070),(0,.36,.0050),(0,-.36,.0055)]
    f=pad(None,(.610,.352,-.505),.070,.185,rad(46),big,[]); ctl('pedal.rest',f,.076,.19,.014)
    f=pad('clutch',(.590,.405,-.408),.062,.068,rad(30),sm,[(.600,.412,-.408),(.650,.48,-.405),(.690,.60,-.400),(.700,.720,-.400)],top=.86)
    with at_node('clutch'): ctl('pedal.clutch',f,.070,.076,.014)
    f=pad('brake',(.590,.405,-.300),.066,.068,rad(30),sm,[(.600,.412,-.300),(.650,.48,-.303),(.690,.60,-.306),(.700,.720,-.306)],top=.86)
    with at_node('brake'): ctl('pedal.brake',f,.074,.076,.014)
    f=pad('gas',(.612,.375,-.205),.050,.135,rad(36),[(a*1.0,b,c*.85) for a,b,c in big[:8]],[(.622,.390,-.205),(.665,.48,-.208),(.690,.60,-.215)],top=.92)
    with at_node('gas'): ctl('pedal.gas',f,.056,.142,.014)
