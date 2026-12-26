from cab import *
def build():
    a=rad(21); W=Fr((.2050,.7930,ZC),(0,0,1),(sin(a),cos(a),0)); lib.W=W
    with at_node('column',(.520,.672,ZC),axis=(0,0,1)):
        # rim: leather, flattened bottom third, red stitching on the inside
        n=160; th=np.linspace(0,2*pi,n,endpoint=False); R=.1660; rows=[]
        g_=lambda t:sum(math.exp(-((((t-c+pi)%(2*pi))-pi)/.22)**2) for c in(rad(32),rad(148)))
        for t in th:
            g=g_(t); rr=.0148+.0022*g; rz=.0172+.0010*g; row=[]
            for s in np.linspace(0,2*pi,20,endpoint=False): cr,cz=cos(s),sin(s); r=R+rr*cr*(1+.10*cz)-.0010*g*(cr<0); row.append(W.p(r*cos(t),r*sin(t),rz*cz))
            rows.append(row)
        P=A(rows); L=2*pi*R; uv=np.stack(np.meshgrid(np.linspace(0,.104,20),np.linspace(0,L,n)),-1); grid('rim',np.concatenate([P,P[:1]])[:, :],['leather_black','leather_perf'],cv=True,smooth=80,rev=True,fm=lambda i,j:0)
        for a0,a1 in((38,142),(196,252),(288,344)):
            tt=np.radians(np.linspace(a0,a1,int((a1-a0)*.9))); st=A([W.p((R-.0149)*cos(t),(R-.0149)*sin(t),.0030) for t in tt]); Nn=A([-(W.X*cos(t)+W.Y*sin(t)) for t in tt])
            for off in(-.0024,.0024): ribbon('rimst',st+W.N*off,Nn,.0024,'stitch_r',lift=.0010)
        for t in(rad(30),rad(150),rad(214),rad(326)): tube('joint',[W.p((R+.0156*cos(s))*cos(t),(R+.0156*cos(s))*sin(t),.0180*sin(s)) for s in np.linspace(0,2*pi,24)],.0009,'plastic_black',5,caps=False)
        ctl('wheel.rim',W.at(0,R,.0),.13,.034,.026,back=.02)
        # centre: round boss, raised badge disc
        prof=[(0,.0410),(.012,.0409),(.030,.0403),(.0480,.0392),(.0535,.0386),(.0548,.0372),(.0560,.0372),(.0572,.0380),(.0660,.0352),(.0760,.0280),(.0815,.0190),(.0835,.0080),(.0836,-.018)]; lathe('boss',W,prof,'leather_black',84,smooth=60,flat=True)
        E=W.at(0,.0095,.0404,rx=rad(-1)); el=lambda k,m=48:A([(.0300*k*cos(t),.0163*k*sin(t)) for t in np.linspace(0,2*pi,m,endpoint=False)]); plate('bdg_r',E.at(0,0,-.0004),el(1.),.0026,'chrome',.0010,2,hole=el(.90)); plate('bdg',E,el(.905),.0012,'badge',.0004,1)
        def star(x,y,s): 
            o=[]; 
            for q in range(4): b=pi/2*q; o+=[(x+s*cos(b)*(1.45 if q%2==0 else 1),y+s*sin(b)*.95),(x+s*.20*cos(b+pi/4),y+s*.20*sin(b+pi/4))]
            plate('star',E.at(0,0,.0010),A(o),.0012,'chrome',.0003,1)
        star(-.0125,.0022,.0085)
        for x,y in((.0035,.0050),(.0120,.0062),(.0065,-.0010),(.0155,-.0002),(.0110,-.0068)): star(x,y,.0040)
        label('srs',W.at(0,-.0330,.0398),.0220,.0110); ctl('wheel.horn',W.at(0,0,.0372),.118,.118,.010,'disc')
        # upper arms: gloss blades from the boss to the rim, pods below them
        for mx in(-1,1):
            f=lambda L:rpoly([(mx*x,y) for x,y in L],.004,3)
            plate('arm_b',W.at(0,0,-.016),rpoly([(mx*x,y) for x,y in[(.060,.040),(.110,.034),(.150,.036),(.158,.010),(.156,-.018),(.120,-.030),(.062,-.034)]],.008,3),.018,'plastic_black',.004,2,back=True)
            plate('arm',W.at(0,0,.0030),f([(.066,.0420),(.108,.0345),(.1500,.0400),(.1530,.0300),(.1230,.0215),(.082,.0210)]),.0110,'gloss',.0030,3)
            # pod: dial with four directions + three keys on the outer edge
            q=W.at(mx*.1040,-.0015,.0065); lib.POD=q; plate('pod',q,rpoly([(mx*x,y) for x,y in[(-.026,.012),(-.014,.0265),(.014,.0245),(.0330,.0120),(.0345,-.010),(.020,-.0275),(-.012,-.0290),(-.028,-.012)]],.009,4),.0095,'plastic_satin',.0030,3)
            d=q.at(-mx*.0055,-.0015,.0095); lathe('ring',d,[(.0200,0),(.0200,.0016),(.0188,.0022),(.0092,.0026),(.0084,.0014)],'plastic_satin',56); lathe('ctr',d,[(0,.0012),(.0052,.0016),(.0078,.0030),(.0084,.0014)],'plastic_satin',40,flat=True); label('padL' if mx<0 else 'padR',d.at(0,0,.0027),.0380,.0380)
            S='L' if mx<0 else 'R'
            for k,x,y in((('volup',0,.0140),('voldn',0,-.0140),('prev',-.0140,0),('next',.0140,0)) if mx<0 else (('up',0,.0140),('down',0,-.0140),('left',-.0140,0),('right',.0140,0))): ctl('wheel.'+k,d.at(x,y,.0008),.0125 if y else .0110,.0110 if y else .0125,.008)
            if mx>0: ctl('wheel.enter',d,.0165,.0165,.009,'disc')
            for i,k in enumerate(('source','answer','end') if mx<0 else ('return','blank','voice')):
                L=([(.0170,.0190),(.0230,.0165),(.0300,.0090),(.0215,.0062)],[(.0222,.0050),(.0312,.0076),(.0322,-.0060),(.0215,-.0085)],[(.0206,-.0098),(.0312,-.0075),(.0190,-.0235),(.0060,-.0255),(.0080,-.0215),(.0150,-.0180)])[i]; c=A(L).mean(0); kf=q.at(0,0,.0092); plate('pk',kf,rpoly([(mx*x,y) for x,y in L],.0016,3),.0018,'plastic_satin',.0007,2)
                if k!='blank': lf=q.at(mx*c[0],c[1],.0111); label('pk_'+k,lf,.0125,.0095); ctl('wheel.'+k,q.at(mx*c[0],c[1],.0095),.0150,.0110 if i<2 else .0130,.008)
        # lower spoke, satin
        o=rpoly([(-.0270,-.0690),(.0270,-.0690),(.0370,-.1500),(-.0370,-.1500)],.004,3); plate('low',W.at(0,0,-.002),o,.0130,'satin_dk',.0040,3,back=True); plate('low_b',W.at(0,0,-.018),rpoly([(-.040,-.060),(.040,-.060),(.044,-.150),(-.044,-.150)],.004,3),.016,'plastic_black',.003,2,back=True)
        # column shroud
        e=A([W.p(0,-.008,-z) for z in np.linspace(.300,.040,14)]); tube('shroud',e,[.060-.006*i/13 for i in range(14)],'plastic_black',28,sect=lambda u:[(cos(t)*1.10,sin(t)*.78) for t in np.linspace(0,2*pi,28,endpoint=False)])
        # stalks. shaft plus end section with its printed ring
        def stalk(node,o,tip,mat='plastic_satin'):
            with at_node(node,o,'column'):
                o,tip=V(o),V(tip); ax=nrm(tip-o); L=np.linalg.norm(tip-o); up=nrm(np.cross(np.cross(ax,W.N),ax)); f=Fr(o,ax,np.cross(up,ax)); f=f if f.N@W.N>0 else Fr(o,ax,-np.cross(up,ax)); 
                rs=[(0,.0070,.0085),(.30,.0074,.0095),(.52,.0084,.0118),(.60,.0090,.0135),(.62,.0096,.0142),(.70,.0098,.0146),(.705,.0092,.0138),(.72,.0092,.0138),(.725,.0102,.0150),(.92,.0104,.0150),(.985,.0092,.0132),(1.,.0060,.0095)]
                P=A([[f.p(u*L,b*cos(t),a_*sin(t)) for t in np.linspace(0,2*pi,22,endpoint=False)] for u,a_,b in rs]); sheet('stalk',P,mat,cv=True,smooth=45,rev=True); mesh('stk_e',P[-1],[tuple(range(22))],mat); o_=np.mean(P[-1],0); 
                return f,L
        f,L=stalk('stalk_light',W.p(-.062,.014,-.052),W.p(-.196,.026,-.030)); 
        lf=lambda x,w,h,f=f:Fr(f.p(x,0,.0102),W.X,W.Y).at(0,0,0)
        with at_node('stalk_light'): 
            label('lightst',lf(L*.78,0,0),.0500,.0210); ctl('lights.end',f.at(L*.86,0,0),L*.27,.030,.013,back=.012); ctl('lights.arm',f.at(L*.50,0,0),L*.36,.026,.012,back=.010)
        f,L=stalk('stalk_wiper',W.p(.062,.014,-.052),W.p(.196,.026,-.030))
        with at_node('stalk_wiper'):
            label('wiperst',Fr(f.p(L*.64,0,.0102),W.X,W.Y),.0520,.0210); ctl('wiper.ring',f.at(L*.665,0,0),L*.10,.032,.0135,back=.012); ctl('wiper.arm',f.at(L*.40,0,0),L*.38,.026,.012,back=.010); ctl('wiper.end',f.at(L*.865,0,0),L*.27,.030,.012,back=.012)
        # cruise stalk, lower right
        o=W.p(.050,-.052,-.040); tip=W.p(.128,-.098,-.018)
        with at_node('stalk_cruise',o,'column'):
            ax=nrm(tip-o); f=Fr(o,ax,W.N*-1+0); f=Fr(o,ax,np.cross(W.N,ax)); f=f if f.N@W.N>0 else Fr(o,ax,-np.cross(W.N,ax)); tube('crs',[o,o+ax*.030],.0075,'plastic_satin',14); q=f.at(.058,0,-.005); box('crb',q.at(0,0,-.006),.066,.026,.018,'plastic_satin',.004,.005,back=True); t=q.at(.0355,0,-.003); box('crt',t,.010,.022,.011,'panel_grey',.003,.003,back=True); lib.CR=q
            q2=Fr(q.p(0,0,.0122),W.X,W.Y) if False else q.at(0,0,.0122); label('cruise',q2,.0560,.0230)
            ctl('cruise.onoff',t.at(0,0,-.002),.014,.026,.016); ctl('cruise.res',q.at(.004,.0060,.0100),.040,.0095,.007); ctl('cruise.set',q.at(.004,-.0070,.0100),.040,.0095,.007); ctl('cruise.cancel',q.at(-.024,0,.0100),.012,.024,.007)
    with at_node('tiltlever',(.375,.690,ZC-.030),axis=(0,0,1)):
        tube('tl',spline([(.395,.688,ZC-.040),(.350,.676,ZC-.045),(.305,.670,ZC-.048)],10),[.005,.0055,.006,.007,.0082,.0092,.0098,.0100,.0092,.006],'plastic_satin',12,sect=[(cos(t)*1.5,sin(t)*.7) for t in np.linspace(0,2*pi,12,endpoint=False)]); ctl('tilt',Fr((.335,.671,ZC-.046),(1,0,0),(0,0,1)),.075,.034,.014,back=.014)
