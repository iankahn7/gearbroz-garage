"""Underside of Ian's hood: painted inner panel, moulded liner with its pressed shapes, wavy rear seal, striker, hinges and prop rod (from his photo)."""
from underhood import *
HOOD=np.load('/home/claude/eng/mhood.npz')['T']; HINGE=V(.630,.985,0); OPEN=46.
ROD0=V(1.945,.8165,-.606); RODQ=(1.800,-.800); STOW=V(.034,-.0235,1.)
_S=None
def skin():
    global _S
    if _S is None: _S=Skin(HOOD)
    return _S
def rot(p,a): a=rad(a); d=np.asarray(p,float)-HINGE; R=A([[cos(a),-sin(a),0],[sin(a),cos(a),0],[0,0,1]]); return d@R.T+HINGE
def rod_len():
    q=V(RODQ[0],float(skin().ys(*RODQ))-.026,RODQ[1]); return float(np.linalg.norm(rot(q,OPEN)-ROD0)),q
def sym(p): return p+[(x,-z) for x,z in p[::-1]]
def build():
    S=skin(); L,q=rod_len()
    with part('hood','hood'):
        # ---- body-colour stamping. The front band and the rear band stay bare; the liner hides the middle
        F=[]
        F+=[(rpoly(zx(sym([(2.165,.02),(2.158,.300),(2.118,.420),(2.070,.420),(2.095,.300),(2.105,.110),(2.060,.085),(2.050,.0)])),.014,3),-.0070,.0060)]
        for s in(-1,1):
            F+=[(rpoly(zx([(1.985,s*.690),(1.700,s*.812),(1.200,s*.842),(1.200,s*.822),(1.700,s*.790),(1.965,s*.668)]),.008,3),.0050,.0040)]
            F+=[(rpoly(zx([(.735,s*.660),(.812,s*.410),(.800,s*.300),(.782,s*.300),(.780,s*.410),(.712,s*.640)]),.008,3),-.0050,.0040),(rpoly(zx([(.800,s*.260),(.800,s*.030),(.785,s*.030),(.785,s*.260)]),.007,3),.0040,.0035)]
            F+=[(rpoly(zx([(2.030,s*.540),(1.985,s*.615),(1.960,s*.590),(2.000,s*.520)]),.010,3),-.0060,.0050)]
        ho=[]
        for s in(-1,1):
            for x,z,a,b in((2.030,.235,.020,.036),(2.110,.505,.012,.018),(1.560,.838,.010,.016)): ho.append(A([(s*z+b*cos(t),-x+a*sin(t)) for t in np.linspace(0,2*pi,22,endpoint=False)]))
        IN=dict(F=F,ho=ho)
        gap=off(S.out,-.036); relief('hvoid',FD,gap,'void',(),(),und(S,.0050),0,0,0,area=.004,step=.05)
        # ---- moulded acoustic liner with the outline from the photo
        rear=[(.930,.735),(.948,.640),(.950,.470),(.930,.408),(.882,.398),(.862,.358),(.878,.322),(.905,.280),(.900,.140),(.912,0)]; side=[(1.050,.786),(1.300,.800),(1.560,.790),(1.720,.745),(1.840,.690),(1.935,.560),(1.975,.420)]; fr_=[(1.995,.200),(1.985,.120),(1.940,.090),(1.935,0)]
        half=[(.912,0)]+rear[::-1][1:]+[(.935,.768)]+side+fr_[:-1]; o=rpoly(zx(half+[(x,-z) for x,z in half[::-1][:-1]]),.028,5)
        inner_panel(S,'paint',F,ho+[off(o,-.030)])
        def lh(X,Y):
            x,z=-np.asarray(Y),np.asarray(X); a=np.abs(z); w=.0042*np.sin(17*x+3*np.cos(9*z))*np.sin(14*z+2)+.0024*np.sin(31*x-23*z)+.0016*np.sin(47*z+9*np.sin(8*x)); return -(S.yy(x,z)*.55+S.ys(x,z)*.45-.0345-w)
        G=[]
        G+=[(rpoly(zx([(1.362,-.300),(1.430,-.292),(1.418,0),(1.430,.292),(1.362,.300),(1.350,0)]),.014,4),.0165,.0100)]           # the long raised bar
        for s in(-1,1):
            G+=[(rpoly(zx([(1.455,s*.060),(1.470,s*.300),(1.505,s*.372),(1.640,s*.360),(1.700,s*.300),(1.700,s*.060)]),.040,6),-.0170,.0170)]   # pressed bays behind the vents
            G+=[(rpoly(zx([(1.020,s*.470),(1.150,s*.560),(1.330,s*.560),(1.430,s*.500),(1.470,s*.560),(1.440,s*.700),(1.060,s*.710)]),.050,6),.0150,.0160)]
            G+=[(rpoly(zx([(1.735,s*.100),(1.735,s*.420),(1.800,s*.520),(1.880,s*.420),(1.905,s*.120)]),.035,5),-.0130,.0140)]
            G+=[(band(zx([(1.020,s*.330),(1.170,s*.345),(1.300,s*.420)]),.030,4),-.0110,.0100)]
        slots=[rpoly(zx([(1.500,s*.455),(1.560,s*.440),(1.612,s*.470),(1.626,s*.590),(1.590,s*.612),(1.548,s*.590)]),.018,5) for s in(-1,1)]
        for q_ in slots: G+=[(off(q_,.014),.0045,.0090)]
        CL=[(1.330,.232),(1.020,.232),(1.350,.652),(1.045,.655),(1.250,.755),(1.660,.200),(1.860,.330),(1.690,.690)]
        for x,z in CL:
            for s in(-1,1): G+=[(A([(s*z+.021*cos(t),-x+.021*sin(t)) for t in np.linspace(0,2*pi,18,endpoint=False)]),-.0065,.0090)]
        G=[g for g in G]
        relief('liner',FD,o,'liner',G,slots,lh,0,.0095,.0055,area=2.4e-4,smooth=70,step=.022,hdepth=.016,seg=2)
        hh=lambda x,z:float(-lh(z,-x))
        for x,z in CL:
            for s in(-1,1): clip(Fr(V(x,hh(x,s*z)+.0050,s*z),V(0,0,1),V(-1,0,0)),.0115)
        for s in(-1,1):   # frayed light edge the photo shows around both openings
            tube('slotrim',[V(-y,hh(-y,x)+.0005,x) for x,y in dens(slots[0 if s<0 else 1],.012)],.0014,'pgrey',5,closed=True)
        # ---- wavy rubber seal across the rear band
        sp=[(.748,-.735),(.796,-.650),(.848,-.540),(.880,-.420),(.876,-.300),(.856,-.170),(.846,-.060),(.845,0)]; P=sp+[(x,-z) for x,z in sp[:-1][::-1]]; sq=spline(A([(x,float(S.ys(x,z))-.0235 if abs(z)<.62 else float(S.ys(x,z))-.0225,z) for x,z in P]),90); tube('rseal',sq,1.,'rubber',8,sect=[(.0068*cos(t),.0060*sin(t)) for t in np.linspace(0,2*pi,10,endpoint=False)]); tube('rseal2',A(sq)+V(0,.0055,0),1.,'rubber',4,sect=[(.0095,.0012),(-.0095,.0012),(-.0095,-.0012),(.0095,-.0012)])
        # ---- front: striker, bump pads, side seals of the liner, rod socket
        striker((2.096,float(S.ys(2.096,.012))-.018,.012),w=.032,h=.066)
        for x,z in((1.924,.382),(1.940,-.425)): lathe('pad',under(x,z,S,.0345 if abs(z)<.2 else .024),[(0,.012),(.020,.012),(.024,.008),(.026,-.004)],'blackmet',22)
        g=Fr(q+UP*.004,V(0,0,1),V(-1,0,0)); lathe('sock',g,[(.0060,-.004),(.0060,.005),(.0085,.0068),(.0150,.0062),(.0185,.0030),(.0190,0)],'psatin',22); lathe('sockv',g.at(0,0,-.003),[(0,0),(.0062,0)],'void',14)
        # ---- hinge arms bolted to the underside
        for s in(-1,1):
            z=s*.752; w=.030; xs=np.linspace(.655,.905,16); R=[]
            for x in xs: y=float(S.ys(x,z))-.031+.006*S1_(.90,.86,x)*0; k=np.clip((x-.655)/.075,0,1); y=(HINGE[1]+.006)*(1-k)+y*k; R.append([V(x,y+.008,z-w/2),V(x,y,z-w/2+.001),V(x,y-.001,z),V(x,y,z+w/2-.001),V(x,y+.008,z+w/2)])
            grid('harm',A(R),'paint',rev=False,smooth=50)
            lathe('hbar',Fr(V(HINGE[0],HINGE[1],z-.019),V(1,0,0),V(0,1,0)),[(0,0),(.0105,0),(.0115,.0015),(.0115,.0365),(.0105,.038),(0,.038)],'paint',20); tube('hneck',[V(HINGE[0]+.004,HINGE[1],z),V(.664,HINGE[1]+.004,z)],1.,'paint',4,sect=[(.013,.0035),(-.013,.0035),(-.013,-.0035),(.013,-.0035)])
            for x in(.800,.875): bolt(Fr(V(x,float(S.ys(x,z))-.0325,z),V(0,0,1),V(-1,0,0)),.0070,.0055,'zinc')
    with part('hood','bay'):
        for s in(-1,1): # body half of the hinge
            z=s*.752; f=Fr(V(HINGE[0],HINGE[1]-.045,z+s*.0225),V(1,0,0),V(0,1,0)); f=f if s>0 else Fr(f.o,V(-1,0,0),V(0,1,0)); k=1 if s>0 else -1
            plate('hbody',f.at(0,0,-.002),rpoly([(-.014,.058),(.014,.058),(.018*1,.036),(.060*k if k>0 else .030,-.040),(-.030 if k>0 else -.060,-.040),(-.018,.036)],.008,4),.0045,'paint',.001,1,back=True); lathe('hpin',Fr(V(HINGE[0],HINGE[1],z-.027),V(1,0,0),V(0,1,0)),[(0,0),(.006,0),(.0062,.001),(.0062,.053),(0,.054)],'zinc',14)
            b=flat(HINGE[0]+.020,.932,z+s*.004); box('hfoot',b,.052,.110,.006,'paint',.0015,.008); 
            for x in(-.034,.034): bolt(b.at(0,x,.006),.0075,.006,'zinc')
        # the knuckles sit right under the lower corners of the windshield: a black shield keeps them out of the view through the glass
        for s in(-1,1): box('hshd',flat(.617,1.0022,s*.752),.044,.076,.0012,'pdark',.0003); box('hshr',flat(.5955,.950,s*.752),.0012,.076,.0532,'pdark',.0003); box('hshi',flat(.617,.950,s*.7145),.044,.0012,.0532,'pdark',.0003)
        # rod pivot bracket and the clip that holds the rod when it is down
        b=Fr(ROD0+V(-.004,-.012,-.004),V(0,0,-1),V(-1,0,0)); box('rbk',b,.034,.030,.005,'blackmet',.001,.005); tube('rpin',[ROD0+V(-.012,-.0,0),ROD0+V(.014,0,0)],.0035,'zinc',8); 
        c=ROD0+nrm(STOW)*(L*.905); g=flat(c[0],c[1]-.018,c[2]); box('rclip',g,.016,.024,.012,'pdark',.002,.003)
        for s in(-1,1): box('rclj',g.at(0,s*.0072,.010),.014,.0045,.013,'pdark',.0012,.0015)
    with part('hood','rod'): prop_rod(ROD0,STOW,L)
S1_=lambda a,b,x:(lambda t:t*t*(3-2*t))(np.clip((np.asarray(x,float)-a)/(b-a),0,1))
NODES=dict(bay=(0,0,0),hood=tuple(HINGE),rod=tuple(ROD0))
def rod_pose():
    """direction of the rod when it carries the hood"""
    L,q=rod_len(); return nrm(rot(q,OPEN)-ROD0)
HINT.update(inner=(0,-1,0),hvoid=(0,-1,0),liner=(0,-1,0),harm=(0,-1,0))
if __name__=='__main__':
    import time; t=time.time(); build(); print('objects',len(OB),'tris',sum(len(o['T']) for o in OB),round(time.time()-t,1),'rod',rod_len()[0].__round__(4),rod_pose().round(3))
    sys.path.insert(0,'/home/claude/mus'); import rast,cv2; from view import colours; import view; view.PAINT=(.012,.125,.80); bay_=sys.modules['bay']; orient(None,True); G=gather(None); C=colours(G,PAL); h=G['node']=='hood'; T=G['T'].copy(); T[h]=rot(T[h],OPEN); N=G['N'].copy(); a=rad(OPEN); N[h]=N[h]@A([[cos(a),-sin(a),0],[sin(a),cos(a),0],[0,0,1]]).T
    H=rot(HOOD,OPEN); T=np.concatenate([T,H]); C=np.concatenate([C,np.tile((.1,.3,.85),(len(H),1))]); fn=np.cross(H[:,1]-H[:,0],H[:,2]-H[:,0]); fn/=np.linalg.norm(fn,axis=1)[:,None]+1e-15; N=np.concatenate([N,np.repeat(fn[:,None],3,1)])
    v=np.load('cam_ian.npy'); c=view.cam_from(v,945); im,_=rast.render(T,C,c['eye'],c['tgt'],c['fov'],709*2,945*2,N=N,up=c['up'],ss=1); ph=cv2.imread('ref/ian.png'); cv2.imwrite('t/h_ref.jpg',np.hstack([cv2.resize(ph,None,fx=2,fy=2)[:660],im[:660]]))
    ims=[rast.render(T,C,e,t_,f,1100,760,N=N)[0] for e,t_,f in(((3.1,.95,0),(1.35,1.35,0),44),((1.6,1.1,-1.7),(.78,1.05,-.75),24))]; rast.grid(ims,2,'t/h_two.jpg')
