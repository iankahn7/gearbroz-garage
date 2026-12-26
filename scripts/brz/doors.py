from cab import *
import json
J=json.load(open('/home/claude/brz/body.json'))
def outline(S,ins):
    L=A(J['loops'][S])[:,:2]; return ccw(inset(ccw(L),ins))
def door(sg,S):
    O=outline(S,.0385); piv=J['pivots']['door_'+S]
    O0=ccw(A(J['loops'][S])[:,:2])
    def xl(y):
        if y>.835: p,q0,q1=xs_(O,.835),xs_(O0,.835),xs_(O0,min(y,.888)); return p[0]+q1[0]-q0[0],p[1]+q1[1]-q0[1]
        return xs_(O,y)
    def xs_(O,y):
        x=[]; 
        for i in range(len(O)):
            a,b=O[i],O[(i+1)%len(O)]
            if (a[1]>y)!=(b[1]>y): x.append(a[0]+(b[0]-a[0])*(y-a[1])/(b[1]-a[1]))
        return (min(x),max(x)) if len(x)>1 else None
    with at_node('dpanel_'+S,piv):
        PODc=V(.090,.608); pd=nrm(V(.199,.205)); pn=V(-pd[1],pd[0])
        def dz(x,y):
            z=K(y,(.30,.42,.50,.60,.70,.76,.82,.86,.885,.90),(.742,.738,.730,.720,.712,.706,.700,.700,.706,.722))
            # armrest: long pad, its front end climbing into the switch pod
            arm=.070*S1(-.60,-.50,x)*(1-S1(-.030,.040,x))*S1(.485,.500,y)*(1-S1(.556,.572,y)); 
            r=V(x,y)-PODc; u,v=r@pd,r@pn; pod=.062*(1-S1(.128,.155,abs(u)))*(1-S1(.030,.046,v))*S1(-.120,-.060,v); low=.030*S1(.36,.44,y)*(1-S1(.500,.56,y))*(1-S1(.30,.46,x))
            z-=max(arm,pod,low*.9)
            ins=S1(0,.010,y-(.735+.10*max(0,x+.10)))*0; z-=.004*S1(.772,.780,y)*(1-S1(.888,.90,y))
            z-=.016*S1(.44,.60,x)*S1(.70,.80,y)
            return z
        ys=np.unique(np.concatenate([np.linspace(.335,.48,9),np.linspace(.480,.505,7),np.linspace(.51,.55,5),np.linspace(.552,.576,7),np.linspace(.59,.72,16),np.linspace(.73,.79,10),np.linspace(.80,.900,14)])); rows=[]
        for y in ys:
            a,b=xl(min(y,.8955)); xd=min(b-.05,K(y,(.335,.498,.576,.772,.776,.900),(.020,.020,-.030,.117,.100,-.030))); rows.append([V(x,y,sg*dz(x,y)) for x in np.r_[np.linspace(a,xd,56),np.linspace(xd,b,23)[1:]]])   # one column of the panel follows the trim lines, so the materials meet on a clean edge
        P=A(rows)
        def fm(i,j):
            y=P[i,j][1]; fr=j<55
            if y>.775 and fr: return 2     # suede upper, cut on the diagonal
            if .576<y<.772 and fr: return 1 # leather insert
            if .498<y<.574 and fr: return 1
            return 0
        grid('dpan',P,['soft','leather_black','suede'],fm=fm,rev=sg>0,smooth=70)
        e=P[-1]; sheet('dsill',[e,e+V(0,.0035,sg*.010),V(0,0,0)+A([V(p[0],.8985,sg*.742) for p in e])],'felt',rev=sg>0,smooth=50)
        bd=[P[:,0],P[0,:],P[:,-1]]
        for q,rv in zip(bd,(sg<0,sg>0,sg>0)): sheet('dret',[q,A([V(p[0],p[1],sg*.7460) for p in q])],'plastic_black',rev=not rv,smooth=30)
        w=lambda x,y,n=0:V(x,y,sg*(dz(x,y)-n)); 
        def Dr(x,y,n=0,X=(1,0,0),Y=(0,1,0)): f=Fr(w(x,y,n),X,Y); return f if f.N[2]*sg<0 else Fr(f.o,-f.X,f.Y)
        # stitched armrest pad laid on top
        us=np.linspace(0,1,30); rows=[]
        for u in us:
            x=-.475+.440*u; e_=min(1,min(u,1-u)/.07); g=sqrt(max(0,1-(1-e_)**2)); hw=.030*(.55+.45*g); zc=.690; y0=.5640; rows.append([V(x,y0+h*(.35+.65*g)+.010*S1(.75,1,u),sg*(zc+a*hw/.030)) for a,h in spline([(.030,-.006),(.031,.002),(.026,.0095),(.012,.0125),(-.010,.0122),(-.025,.0085),(-.031,.0),(-.030,-.010)],20)])
        P2=A(rows); sheet('armpad',P2,'leather_black',smooth=80,rev=sg>0); N2=surf_normals(P2); N2=N2*np.sign((N2@V(0,1,0))[...,None]+1e-9); 
        for kk,rv in((0,sg<0),(-1,sg>0)): mesh('arm_e',P2[kk],[tuple(range(20)) if rv else tuple(reversed(range(20)))],'leather_black',smooth=180)
        for j in(11,12): 
            jj=11 if j==11 else 13; ribbon('st',P2[2:-2,jj],N2[2:-2,jj],.0028,'stitch_r',lift=.0011)
        ctl('door%s.armrest'%S,Fr(P2[15,10],V(1,0,0),V(0,0,-1)) if Fr(P2[15,10],V(1,0,0),V(0,0,-1)).N[1]>0 else Fr(P2[15,10],V(1,0,0),V(0,0,1)),.40,.060,.012)
        # inner handle in its angled bezel, red lock tab ahead of it
        f=Dr(.170,.812,.001); mx=f.X[0]; ol=[(-.095,.020),(-.070,-.026),(.040,-.036),(.078,-.018),(.092,.034),(.060,.037),(-.040,.030)]; plate('hz',f,rpoly([(mx*x,y) for x,y in ol],.014,5),.0050,'plastic_satin',.0020,3,hole=rpoly([(mx*x*.86,y*.80) for x,y in ol],.012,5)); plate('hz_r',f.at(0,0,.0044),rpoly([(mx*x*.90,y*.86) for x,y in ol],.012,5),.0018,'satin',.0008,1,hole=rpoly([(mx*x*.865,y*.81) for x,y in ol],.012,5)); mesh('hz_b',f.p(rpoly([(mx*x*.87,y*.82) for x,y in ol],.012,5)[:,0],rpoly([(mx*x*.87,y*.82) for x,y in ol],.012,5)[:,1],np.full(42,.0004)),[tuple(range(42))],'void',smooth=180)
        with at_node('ihandle_'+S,f.p(mx*.058,0,.002),'dpanel_'+S,axis=f.Y):
            pth=spline([f.p(mx*x,y,z) for x,y,z in((.056,.006,.006),(.040,-.010,.012),(.010,-.0165,.017),(-.030,-.0100,.017),(-.060,.006,.011),(-.072,.012,.005))],26); tube('ih',pth,[.0036+.0032*sin(pi*min(1,u*1.05))**.6 for u in np.linspace(0,1,26)],'chrome',14,up=f.N,sect=[(cos(t)*1.35,sin(t)*.70) for t in np.linspace(0,2*pi,14,endpoint=False)]); ctl('door%s.handle'%S,f.at(-mx*.012,-.004,.002),.110,.040,.022)
        q=f.at(mx*.064,.008,.0010)
        with at_node('locktab_'+S,q.o,'dpanel_'+S,axis=f.Y): box('lktab',q,.020,.026,.0080,'plastic_satin',.0020,.003); box('lkred',q.at(-mx*.0068,0,.0074),.0050,.020,.0012,'buckle_red',.0003,.001); ctl('door%s.lock'%S,q,.028,.034,.014)
        label('locktab',q.at(mx*.0035,0,.0084),.0100,.0100)
        # switch pod face
        zc=sg*(.7195-.062); Nn=nrm(V(pn[0],pn[1],-sg*.34)); Yv=nrm(V(pd[0],pd[1],0)); Xv=nrm(np.cross(Yv,Nn)); c=V(PODc[0]+pn[0]*.0405,PODc[1]+pn[1]*.0405,sg*.688); g=Fr(c,Xv,Yv); g=g if g.N@Nn>0 else Fr(c,-Xv,Yv); lib.POD_=g
        plate('pod',g.at(0,0,-.018),rpoly([(-.034,-.118),(.034,-.118),(.036,.100),(.026,.122),(-.026,.122),(-.036,.100)],.014,5),.021,'plastic_black',.005,3); plate('podf',g.at(0,0,.0028),rpoly([(-.0265,-.098),(.0265,-.098),(.028,.094),(.018,.110),(-.018,.110),(-.028,.094)],.010,5),.0018,'gloss',.0008,1); h=g.at(0,0,.0046)
        if S=='L':
            k=h.at(0,.070,0); lathe('mk_b',k,[(.0200,0),(.0198,.0030),(.0180,.0046),(.0160,.0040)],'satin',44)
            with at_node('mirrorknob',k.o,'dpanel_'+S,axis=k.N): lathe('mk',k,[(0,.0110),(.0100,.0108),(.0132,.0096),(.0142,.0070),(.0146,.0030)],'plastic_satin',40,flat=True); box('mkm',k.at(0,.0090,.0108),.0016,.0060,.0008,'decal_w',.0002,.0004)
            label('mirrorlr',k.at(0,0,.0052),.0480,.0480,0)
            ctl('mirror.L',k.at(-.0165,.0150,0),.013,.013,.012); ctl('mirror.R',k.at(.0165,.0150,0),.013,.013,.012)
            for d,x,y in(('up',0,.0085),('down',0,-.0085),('left',-.0085,0),('right',.0085,0)): ctl('mirror.'+d,k.at(x,y,.0060),.0105 if y else .0080,.0080 if y else .0105,.010)
            q=h.at(0,.0340,0); box('dl',q,.0440,.0165,.0050,'plastic_satin',.0014,.003); label('doorlock',q.at(0,0,.0054),.0400,.0110); ctl('doorL.lockall',q.at(-.0110,0,0),.0215,.0180,.010); ctl('doorL.unlockall',q.at(.0110,0,0),.0215,.0180,.010)
            for x,k_ in((-.0125,'winL'),(.0125,'winR')):
                q=h.at(x,-.0060,0)
                with at_node('sw_'+k_,q.o,'dpanel_'+S,axis=q.X): P=[[q.p(u*.0115,y,z) for y,z in((-.0170,.0010),(-.0165,.0052),(-.004,.0050),(.0080,.0085),(.0150,.0110),(.0172,.0095),(.0175,.0010))] for u in(-1,-.92,.92,1)]; sheet('wsw',P,'plastic_satin',smooth=25); [mesh('wsw_e',P[kk],[tuple(range(7)) if rv else tuple(reversed(range(7)))],'plastic_satin') for kk,rv in((0,True),(-1,False))]; box('wsl',q.at(0,.0145,.0106),.020,.0022,.0010,'satin',.0003,.0006)
                label('winauto',Fr(q.p(0,-.0095,.0056),q.X,q.Y),.0160,.0090); ctl('window.'+k_[-1],q,.0245,.0360,.013)
            q=h.at(0,-.0560,0); box('wl',q,.0440,.0190,.0048,'plastic_satin',.0014,.003); label('winlock',q.at(0,0,.0052),.0180,.0130); ctl('window.lock',q,.046,.022,.010)
        else:
            q=h.at(0,.0560,0); box('dl',q,.0440,.0165,.0050,'plastic_satin',.0014,.003); label('doorlock',q.at(0,0,.0054),.0400,.0110); ctl('doorR.lockall',q.at(-.0110,0,0),.0215,.0180,.010); ctl('doorR.unlockall',q.at(.0110,0,0),.0215,.0180,.010); q=h.at(0,.0050,0)
            with at_node('sw_winRp',q.o,'dpanel_'+S,axis=q.X): P=[[q.p(u*.0120,y,z) for y,z in((-.0170,.0010),(-.0165,.0052),(-.004,.0050),(.0080,.0085),(.0150,.0110),(.0172,.0095),(.0175,.0010))] for u in(-1,-.92,.92,1)]; sheet('wsw',P,'plastic_satin',smooth=25); [mesh('wsw_e',P[kk],[tuple(range(7)) if rv else tuple(reversed(range(7)))],'plastic_satin') for kk,rv in((0,True),(-1,False))]; box('wsl',q.at(0,.0145,.0106),.021,.0022,.0010,'satin',.0003,.0006)
            label('winauto',Fr(q.p(0,-.0095,.0056),q.X,q.Y),.0160,.0090); ctl('window.Rp',q,.028,.038,.013)
        # pocket with bottle holder, speaker
        f=Dr(.400,.480,.002); lathe('spk',f,[(.0790,-.004),(.0790,.003),(.0745,.0060),(.0715,.0045),(.0705,.0005)],'plastic_satin',48); lathe('spkg',f,[(.0708,.0008),(.045,.0040),(0,.0052)],'grille',40); ctl('door%s.speaker'%S,f,.14,.14,.012,'disc')
        f=Dr(-.18,.420,.012); plate('pocket',f,rpoly([(-.26,.040),(.26,.052),(.25,-.050),(-.24,-.055)],.03,5),.014,'plastic_black',.005,3); box('pk_s',f.at(0,.048,-.004),.46,.010,.010,'void',.002,.004); ctl('door%s.pocket'%S,f,.48,.10,.018)
def trim():
    # sill covers with an aluminium insert, kick panels, rear side trims, pillar and roof lining taken from the car's own shell
    for sg,S in((-1,'L'),(1,'R')):
        X=np.linspace(-.60,.585,40); sheet('sillc',[[V(x,y,sg*z) for x in X] for y,z in((.2935,.7395),(.3085,.7340),(.3160,.7230),(.3175,.7000),(.3120,.6840),(.2980,.6720),(.2150,.6620))],'plastic_black',rev=sg>0,smooth=50)
        f=Fr((.02,.3176,sg*.711),(1,0,0),(0,0,-1)); f=f if f.N[1]>0 else Fr(f.o,(1,0,0),(0,0,1)); box('sillf',f.at(0,0,-.001),.560,.0180,.0022,'gloss',.0008,.004); box('silla',f.at(0,0,.0008),.548,.0125,.0016,'alu',.0006,.003); ctl('sill'+S,f,.56,.030,.008)
        sheet('kick',[[V(x,y,sg*(.700-.02*S1(.66,.84,x)+.03*S1(.75,.86,y))) for y in np.linspace(.21,.86,8)] for x in np.linspace(.585,.84,7)],'plastic_black',rev=sg<0,smooth=60)
        # quarter panel behind the door
        O=[]; ys=np.linspace(.28,.925,20); 
        xf=lambda y:K(y,(.28,.36,.50,.62,.74,.84,.925),(-.500,-.560,-.622,-.648,-.660,-.650,-.625))
        P=[[V(xf(y)+(-1.13-xf(y))*u,y,sg*(K(y,(.28,.55,.80,.925),(.712,.706,.700,.716))-.055*S1(.0,.75,u)*(1-.35*S1(.75,.92,y))+.022*S1(0,.03,.04-min(1,u)*.9)*0-.020*gx_(y,.56,.05)*S1(.05,.2,u))) for u in np.linspace(0,1,24)] for y in ys]; sheet('quart',P,'soft',rev=sg<0,smooth=70); e=A(P)[:,0]; sheet('quart_e',[e,A([V(p[0]+.004,p[1],sg*.7250) for p in e])],'plastic_black',rev=sg>0)
        sheet('quart_t',[A(P)[-1],A(P)[-1]+V(0,.006,sg*.020)],'plastic_black',rev=sg<0)
def gx_(t,c,w): return math.exp(-((t-c)/w)**2)
def build(): door(-1,'L'); door(1,'R'); trim()
