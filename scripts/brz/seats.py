from cab import *
def spaced(segs):
    ts=[]
    for k,(n,b0,b1) in enumerate(segs):
        u=np.linspace(0,1,n,endpoint=False)
        if b0 and b1: u=.5*(.5-.5*np.cos(pi*u))+.5*(3*u*u-2*u**3)
        elif b0: u=u**1.6
        elif b1: u=1-(1-u)**1.6
        ts+=list(k+u)
    return A(ts+[len(segs)])
f2=lambda H:np.concatenate([H[::-1]*A([-1,1]),H[1:]])
gx=lambda t,c,w:math.exp(-((t-c)/w)**2)
def offs(h): n=np.gradient(h,axis=0); n=np.stack([-n[:,1],n[:,0]],1); return n/(np.linalg.norm(n,axis=1)[:,None]+1e-9)
def arcl(h): return np.concatenate([[0],np.cumsum(np.linalg.norm(np.diff(h,axis=0),axis=1))])
def front_seat(zc,side,S):
    """side +1 passenger (door at +z), -1 driver"""
    piv=(-.10,.300,zc)
    with at_node('seat_'+S,piv,axis=(1,0,0)):
        # ---- cushion
        cp=spline([(-.350,.408),(-.27,.412),(-.16,.424),(-.05,.443),(.04,.456),(.100,.453),(.134,.430),(.146,.392),(.142,.340)],240); CL=arcl(cp); T=CL[-1]; CL/=T
        cseam=[.42]; ct=np.unique(np.concatenate([np.linspace(0,1,36),*[np.linspace(s-.012,s+.012,5) for s in cseam]])); segs=[(3,0,0),(7,0,1),(6,1,0),(6,0,0),(6,0,1),(6,1,0),(6,0,0)]; tp=spaced(segs); i0,iA,iB=3,10,28; P=[]
        for t in ct:
            k=lambda ys,xs=(0,.2,.45,.62,.74,.86,1):K(t,xs,ys)
            wi=k((.142,.150,.158,.164,.168,.162,.150)); wb=k((.232,.246,.262,.268,.264,.250,.234)); hb=k((.050,.064,.070,.056,.034,.014,.004)); dn=k((.09,.10,.105,.105,.095,.055,.02))
            h=spline(A([(0,-.006),(.0135,-.006),(wi,.0),(wi+(wb-wi)*.42,hb*.80),(wi+(wb-wi)*.72,hb),(wb-.004,hb-.018),(wb+.006,hb-.056),(wb+.001,-dn)]),ts=tp); s=arcl(h); n=offs(h); ix=np.arange(len(s))
            g=gx_=np.exp(-((s-s[iA])/.0036)**2)*.0030*(1 if t<.82 else max(0,1-(t-.82)/.1))+np.exp(-((s-s[iB])/.0036)**2)*.0034+sum(np.exp(-((t-q)*T/.0045)**2) for q in cseam)*.0042*(ix<=iA)
            ed=[0]+cseam+[.84]
            for a,b in zip(ed[:-1],ed[1:]):
                if a<t<b: g=g-.0038*(1-(2*(t-a)/(b-a)-1)**4)*np.clip(1-(s/s[iA])**4,0,1)*(ix<=iA)
            g=g+.007*gx(t,.24,.14)*np.exp(-(h[:,0]/.10)**2); h=h+n*g[:,None]; e=.004; ox,oy=np.interp(t,CL,cp[:,0]),np.interp(t,CL,cp[:,1]); Tn=nrm(V(np.interp(min(1,t+e),CL,cp[:,0])-np.interp(max(0,t-e),CL,cp[:,0]),np.interp(min(1,t+e),CL,cp[:,1])-np.interp(max(0,t-e),CL,cp[:,1]),0)); U=V(-Tn[1],Tn[0],0); P.append([V(ox,oy,zc+z)+U*d for z,d in f2(h)])
        P=A(P); nc=P.shape[1]; m=nc//2
        def fm(i,j):
            q=min(abs(j-m),abs(j+1-m)); t=.5*(ct[i]+ct[min(i+1,len(ct)-1)])
            if q<i0 and .42<t<.985: return 0
            if q<iA: return 1 if t<.80 else 2
            if q<iB: return 2 if q<iA+12 else 3
            return 3
        grid('cush',P,['red','suede_perf','suede','leather_black'],fm=fm,smooth=75); N=normals_of(P); r0,r1=3,len(ct)-2
        for sg in(-1,1):
            for off in(-2,2): j=m+sg*(iB+off); ribbon('st',P[r0:r1,j],N[r0:r1,j],.0034,'stitch_r',lift=.0014)
        ctl('seat%s.cushion'%S,Fr(P[14,m],V(0,0,1),nrm(P[18,m]-P[10,m])),.26,.24,.012,back=.02)
        # ---- base: shields, rails, levers on the door side
        for sg in(-1,1):
            out=sg==side; f=Fr((-.08,0,zc+sg*.236),(1,0,0),(0,1,0)); f=f if f.N[2]*sg>0 else Fr(f.o,(-1,0,0),(0,1,0)); mx=f.X[0]; ol=rpoly([(mx*x,y) for x,y in[(-.290,.262),(-.312,.360),(-.262,.420),(-.185,.418),(-.110,.372),(.02,.352),(.16,.362),(.215,.374),(.222,.345),(.190,.280),(.06,.258),(-.13,.252)]],.02,5); plate('shield',f,ol,.028,'plastic_black',.008,3,back=True)
            if out:
                h=f.at(mx*.045,.330,.028)
                with at_node('lever_height_'+S,f.p(mx*-.080,.330,.030),'seat_'+S,axis=f.N) if S=='L' else at_node('seat_'+S):
                    if S=='L': plate('lv_h',h,rpoly([(mx*x,y) for x,y in[(-.155,.012),(-.060,.0145),(.120,.0100),(.132,.0010),(.120,-.0090),(-.060,-.0135),(-.155,-.0140)]],.006,4),.014,'plastic_satin',.0045,3); ctl('seatL.height',h,.29,.034,.018)
                r=f.at(mx*-.228,.372,.024)
                with at_node('lever_recline_'+S,r.o,'seat_'+S,axis=f.N): plate('lv_r',r,rpoly([(mx*x,y) for x,y in[(-.034,.016),(.026,.021),(.098,.036),(.104,.024),(.050,-.001),(.020,-.016),(-.030,-.016)]],.007,4),.018,'plastic_satin',.005,3); ctl('seat%s.recline'%S,r.at(mx*.030,.006,0),.150,.062,.022)
            q=Fr((-.08,.252,zc+sg*.185),(1,0,0),(0,0,-1)); box('rail',q.at(0,0,-.028),.60,.044,.030,'metal_dark',.003,.004)
        with at_node('lever_slide_'+S,(.05,.262,zc),'seat_'+S,axis=(0,0,1)):
            pth=spline([(.06,.268,zc-.12),(.135,.272,zc-.115),(.158,.276,zc-.06),(.160,.277,zc),(.158,.276,zc+.06),(.135,.272,zc+.115),(.06,.268,zc+.12)],40); tube('slide',pth,.0068,'metal_dark',10); ctl('seat%s.slide'%S,Fr((.162,.277,zc),(0,0,1),(0,1,0)),.17,.040,.020,back=.012)
        box('pan',Fr((-.09,.296,zc),(1,0,0),(0,0,-1)).at(0,0,-.03),.46,.42,.07,'plastic_black',.01,.02)
        # ---- buckle, on the tunnel side
        bz=zc-side*.283; q=Fr((-.265,.475,bz),(1,0,0) if side<0 else (-1,0,0),nrm(V(.30,1,0))); g=q.at(0,0,-.012); plate('buckle',g,rrect(.044,.080,.008,4,0,0),.024,'plastic_black',.004,3,back=True); top=Fr(q.p(0,.040,0),q.X,-q.N); top=top if top.N[1]>0 else Fr(top.o,top.X,q.N); box('buckle_red',top,.030,.016,.0024,'buckle_red',.001,.003); tube('stalk',[q.p(0,-.035,0),q.p(0,-.15,0)],.011,'plastic_black',10); ctl('belt.buckle'+S,top,.048,.030,.012,back=.03)
        # ---- backrest
        with at_node('back_'+S,(-.335,.372,zc),'seat_'+S,axis=(0,0,1)):
            sp=spline([(-.318,.392),(-.330,.470),(-.354,.570),(-.388,.680),(-.428,.790),(-.466,.890),(-.492,.965),(-.500,.992)],200); L=arcl(sp); LT=L[-1]; L/=LT; sx=lambda t:np.interp(t,L,sp[:,0]); sy=lambda t:np.interp(t,L,sp[:,1]); seamT=[.34,.62]
            ts=np.unique(np.concatenate([np.linspace(0,1,36),*[np.linspace(s-.012,s+.012,5) for s in seamT],1-np.geomspace(.002,.12,9),np.linspace(0,.03,4)])); segs=[(3,0,0),(7,0,1),(7,1,0),(7,0,0),(7,0,0),(6,0,1),(5,1,0),(4,0,0),(6,0,0)]; tp=spaced(segs); i0,iA,iB=3,10,37; iC=sum(s[0] for s in segs[:7]); P=[]; 
            for t in ts:
                k=lambda ys,xs=(0,.12,.35,.6,.8,.93,1):K(t,xs,ys)
                wi=k((.142,.142,.140,.150,.160,.150,.128)); wb=k((.232,.248,.262,.266,.258,.232,.196)); hb=k((.026,.064,.086,.066,.030,.012,.004)); th=k((.080,.090,.100,.095,.080,.066,.052))
                h=spline(A([(0,-.004),(.0135,-.0035),(wi,.002),(wi+(wb-wi)*.40,hb*.78),(wi+(wb-wi)*.74,hb),(wb-.004,hb-.022),(wb+.005,hb-.060),(wb+.001,-th*.55),(wb-.028,-th),(0,-th-.012)]),ts=tp)
                if t>.80:
                    q=(t-.80)/.20; h[:,0]*=.55+.45*sqrt(max(0,1-q**2.6))
                    if t>.90: q2=(t-.90)/.10; g=sqrt(max(0,1-q2*q2)); mid=-th*.45; h[:,1]=mid+(h[:,1]-mid)*max(.02,g)
                s=arcl(h); n=offs(h); ix=np.arange(len(s)); fade=1 if t<.9 else max(0,(1-t)/.1); g=np.exp(-((s-s[iA])/.0036)**2)*.0030*(1 if t<.86 else 0)+np.exp(-((s-s[iB])/.0036)**2)*.0034+sum(np.exp(-((t-q)*LT/.0045)**2) for q in seamT)*.0042*(ix<=iA); ed=[0]+seamT+[.9]
                for a,b in zip(ed[:-1],ed[1:]):
                    if a<t<b: g=g-.0036*(1-(2*(t-a)/(b-a)-1)**4)*np.clip(1-(s/s[iA])**4,0,1)*(ix<=iA)
                h=h+n*(g*fade)[:,None]; e=.004; Tn=nrm(V(sx(min(1,t+e))-sx(max(0,t-e)),sy(min(1,t+e))-sy(max(0,t-e)),0)); D=V(Tn[1],-Tn[0],0); o=V(sx(t),sy(t),zc); P.append([o+V(0,0,z)+D*d for z,d in f2(h)])
            P=A(P); nc=P.shape[1]; m=nc//2
            def fb(i,j):
                q=min(abs(j-m),abs(j+1-m)); t=.5*(ts[i]+ts[i+1]) if i+1<len(ts) else 1
                if q<i0 and .62<t<.93: return 0
                if q<iA: return 1 if t<.62 else 2
                if q<iB: return 2 if q<iA+14 else 3
                return 3 if q<iC else 4
            grid('back',P,['red','suede_perf','suede','leather_black','leather_black'],fm=fb,smooth=75,rev=True); mesh('back_cap',P[-1],[tuple(range(nc-1))],'leather_black',smooth=180); N=-normals_of(P); r0,r1=2,int(np.searchsorted(ts,.93))
            for sg in(-1,1):
                for off in(-2,2): j=m+sg*(iB+off); ribbon('st',P[r0:r1,j],N[r0:r1,j],.0034,'stitch_r',lift=.0014)
            i=int(np.searchsorted(ts,.45)); ctl('seat%s.back'%S,Fr(P[i,m],V(0,0,1),nrm(P[i+3,m]-P[i-3,m])),.26,.30,.012,back=.02)
            # shoulder release for the rear seats, and the belt guide loop
            i=int(np.searchsorted(ts,.86)); jj=m+side*(iC-3); c=P[i,jj]; f=Fr(c+V(-.018,.006,0),V(0,0,-side),nrm(V(-.35,1,0))); f=f if f.N[0]<0 else Fr(f.o,-f.X,f.Y); 
            with at_node('fold_'+S,f.o,'back_'+S,axis=f.X): plate('fold_f',f.at(0,0,-.004),rrect(.110,.056,.010),.012,'plastic_black',.004,3); box('fold_l',f.at(0,-.006,.008),.074,.024,.008,'plastic_satin',.003,.004); ctl('seat%s.fold'%S,f,.110,.056,.020)
            g=A([c+V(.030,.020,side*.002)+V(.022*cos(t),.018*sin(t),side*.012) for t in np.linspace(-.6,3.8,16)]); tube('guide',g,.0042,'leather_black',8)
            # ---- headrest on two posts
            hz=np.unique(np.concatenate([np.linspace(0,1,20),np.geomspace(.002,.14,7),1-np.geomspace(.002,.16,8)])); hp=spaced([(8,0,0),(5,0,0),(5,0,0),(7,0,1),(7,1,0)]); jB=25; H=[]; hh=.158
            with at_node('headrest_'+S,(-.505,.99,zc),'back_'+S,axis=nrm(V(-.22,1,0))):
                base=V(-.515,.998,zc); up=nrm(V(-.16,1,0)); fw=V(up[1],-up[0],0)
                for t in hz:
                    w=K(t,(0,.18,.5,.8,1),(.098,.122,.134,.122,.090)); dF=K(t,(0,.25,.6,1),(.030,.028,.036,.046)); dB=K(t,(0,.4,1),(.046,.058,.046)); h=spline(A([(0,dF-.004),(w*.62,dF),(w-.006,dF-.016),(w+.002,dF-.045),(w*.80,-dB+.006),(0,-dB-.006)]),ts=hp); g=1.
                    if t<.14: g=sqrt(max(0,1-(1-t/.14)**2))
                    if t>.70: g=sqrt(max(0,1-((t-.70)/.30)**2.7))
                    g=max(g,.02); md=(dF-dB)/2; h=A([[z*(.60+.40*g),md+(d-md)*(.25+.75*g if g>.03 else .02)] for z,d in h]) if g<1 else h; s=arcl(h); h=h+offs(h)*(np.exp(-((s-s[jB])/.0034)**2)*.0030*g)[:,None]; o=base+up*(t*hh); cw=(1-g) if t>.5 else 0; H.append([o+V(0,0,z)+fw*d-up*(.020*cw*(z/w)**2) for z,d in f2(h)])
                H=A(H); nc=H.shape[1]; m=nc//2; grid('hr',H,['suede','leather_black'],fm=lambda i,j:0 if min(abs(j-m),abs(j+1-m))<jB else 1,smooth=75,rev=True)
                for k,rv in((0,True),(-1,False)): mesh('hr_cap',H[k],[tuple(range(nc-1)) if not rv else tuple(reversed(range(nc-1)))],'leather_black',smooth=180)
                HN=-normals_of(H)
                for sg in(-1,1): 
                    for off in(-2,2): j=m+sg*(jB+off); ribbon('st',H[6:len(hz)-7,j],HN[6:len(hz)-7,j],.0030,'stitch_r',lift=.0013)
                    p0=base+V(0,0,sg*.052)+fw*-.010; tube('post',[p0+up*.03,p0-up*.07],.0060,'satin',12)
            for sg in(-1,1): p0=base+V(0,0,sg*.052)+fw*-.010; lathe('collar',Fr(p0-up*.024,V(0,0,1),-fw),[(0,.010),(.010,.010),(.0125,.007),(.013,-.01)],'plastic_black',16)
            p0=base+V(0,0,side*.052)+fw*-.010-up*.020; q=Fr(p0+V(0,0,side*.016),V(0,0,side),-fw); q=q if q.N[1]>0 else Fr(q.o,-q.X,q.Y); box('hr_btn',q,.010,.011,.007,'plastic_satin',.002,.002); ctl('seat%s.headrest'%S,q,.030,.030,.022,back=.012)
    # belt: B-pillar guide, webbing over the shoulder to the sill, tongue
    s=side; a=V(-.660,1.035,s*.655); b=P[int(np.searchsorted(ts,.88)),m if False else (P.shape[1]//2+s*(iC-6))]+V(.010,.022,0); c=V(-.555,.34,s*.690)
    path=spline([a,a*.45+b*.55+V(0,.004,0),b,V(-.520,.80,s*.640),V(-.535,.55,s*.672),c],50); Nm=A([nrm(V(.35,.15,-s))]*50); ribbon('belt',path,Nm,.047,'webbing',lift=.0); box('bg',Fr(a+V(-.008,.012,s*.004),V(1,0,0),V(0,1,0)) if s<0 else Fr(a+V(-.008,.012,s*.004),V(-1,0,0),V(0,1,0)),.070,.052,.014,'plastic_black',.005,.010); tg=path[34]; box('tongue',Fr(tg+V(.006,0,-s*.004),V(1,0,0),V(0,1,0)) if s<0 else Fr(tg+V(.006,0,-s*.004),V(-1,0,0),V(0,1,0)),.050,.040,.006,'plastic_black',.002,.006); ctl('belt.'+S,Fr(path[26],V(1,0,0) if s<0 else V(-1,0,0),V(0,1,0)),.06,.16,.010)
def rear():
    for sg in(-1,1):
        zc=sg*.318; hw=.238
        # cushion with a suede centre and leather surround
        us=np.linspace(0,1,24); vs=np.linspace(-1,1,33); P=[]
        for u in us:
            x=-.860+.360*u; r=[]
            for v in vs:
                y=.445+.055*u-.040*gx(u,.42,.28)*(1-v*v)+.018*abs(v)**4; y-=.10*S1(.90,1.,u)**1.5+.045*S1(.92,1.,abs(v)); g=gx(abs(v),.66,.025)*.004+gx(u,.90,.015)*.0*0; r.append(V(x+.018*(1-v*v)*S1(.6,1,u),y-g,zc+v*hw))
            P.append(r)
        fm=lambda i,j:0 if abs(vs[j]+vs[j+1])/2<.66 and us[i]<.90 else 1; grid('rcush',P,['suede','leather_black'],fm=fm,smooth=75); P=A(P); N=normals_of(P); 
        for j in(5,27): ribbon('st',P[1:21,j],N[1:21,j],.0030,'stitch_r',lift=.0012)
        # backrest
        P=[]; ys=np.linspace(0,1,24)
        for u in ys:
            y=.440+.520*u; x0=-.870-.205*u; r=[]
            for v in vs: x=x0+.030*(1-abs(v)**6)*(1-.4*u)-.030*gx(u,.45,.3)*(1-v*v)-.05*S1(.92,1,u)-gx(abs(v),.72,.022)*.004; r.append(V(x,y+.010*(1-v*v)*u,zc+v*hw*(1-.03*u)))
            P.append(r)
        fm=lambda i,j:0 if abs(vs[j]+vs[j+1])/2<.72 and ys[i]<.80 else 1; grid('rback',P,['suede','leather_black'],fm=fm,smooth=75,rev=True)
        q=Fr((-.845,.482,sg*.095),(1,0,0) if sg>0 else (-1,0,0),nrm(V(.5,1,0))); top=Fr(q.o,(0,0,1),nrm(V(1,-.4,0))); top=top if top.N[1]>0 else Fr(top.o,(0,0,-1),top.Y); box('rbk',top.at(0,0,-.03),.026,.052,.034,'plastic_black',.004,.006); box('rbr',top.at(0,.008,.004),.018,.022,.0022,'buckle_red',.001,.003)
    # leather centre section of the one-piece rear backrest, and tunnel tray
    grid('rmid',A([[V(-.850-.205*u-.05*S1(.92,1,u)+.012*(1-(z/.085)**4),.440+.520*u,z) for z in np.linspace(-.085,.085,9)] for u in np.linspace(0,1,20)]),'leather_black',smooth=75,rev=True)
    grid('rtray',A([[V(x,y,z) for z in np.linspace(-.085,.085,6)] for x,y in((-.862,.442),(-.70,.440),(-.52,.437),(-.505,.43),(-.50,.30))]),'plastic_black',smooth=40)
    # release strap for the folding backrest sits at the top edge
    for sg in(-1,1):
        f=Fr((-1.064,.952,sg*.47),(0,0,1),nrm(V(-.25,1,0))); box('strap',f.at(0,-.012,.010),.022,.034,.003,'webbing',.0008,.002)
    # parcel shelf and heel board
    grid('shelf_r',A([[V(x,y,z*w) for z in np.linspace(-1,1,14)] for x,y,w in((-1.095,.955,.56),(-1.12,.970,.60),(-1.30,.962,.60),(-1.52,.945,.56),(-1.62,.930,.52))]),'headliner',smooth=60); grid('heel',A([[V(x,y,z) for z in np.linspace(-.60,.60,14)] for x,y in((-.505,.44),(-.500,.34),(-.505,.225),(-.48,.214))]),'carpet',smooth=40)
def build():
    front_seat(ZC,-1,'L'); front_seat(-ZC,1,'R'); rear()
