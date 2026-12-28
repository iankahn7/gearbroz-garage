"""Underside of the BRZ's aluminium hood: body-colour inner frame with its W-shaped ribs at the back, insulation pad over the front half, prop rod on the passenger side."""
from underhood import *
HOOD=np.load('/home/claude/eng/bhood.npz')['T']; HINGE=V(.700,.866,0); OPEN=52.
ROD0=V(1.784,.6765,.385); RODQ=(1.530,.560); STOW=V(.0,.006,-1.)
NODES=dict(bay=(0,0,0),hood=tuple(HINGE),rod=tuple(ROD0)); _S=None
def skin():
    global _S
    if _S is None: _S=Skin(HOOD,.008,2.0)
    return _S
def rot(p,a): a=rad(a); d=np.asarray(p,float)-HINGE; R=A([[cos(a),-sin(a),0],[sin(a),cos(a),0],[0,0,1]]); return d@R.T+HINGE
def rod_len(): q=V(RODQ[0],float(skin().ys(*RODQ))-.022,RODQ[1]); return float(np.linalg.norm(rot(q,OPEN)-ROD0)),q
def rod_pose(): L,q=rod_len(); return nrm(rot(q,OPEN)-ROD0)
sym=lambda p:p+[(x,-z) for x,z in p[::-1]]
def build():
    S=skin(); L,q=rod_len()
    with part('hood','hood'):
        F=[]; P=lambda pts,r,dz=-.0100,w=.0075:(rpoly(zx(pts),r,4),dz,w)
        # pockets between the ribs: what is left standing reads as a W across the rear half
        F+=[P([(.948,-.120),(.945,.120),(1.160,.026),(1.160,-.026)],.022)]
        for s in(-1,1):
            F+=[P([(.985,s*.165),(1.318,s*.030),(1.318,s*.235)],.024),P([(.925,s*.200),(.905,s*.330),(1.255,s*.262),(1.262,s*.232)],.020),P([(.930,s*.372),(1.300,s*.292),(1.318,s*.505),(1.180,s*.560)],.026),P([(.850,s*.420),(.830,s*.545),(.905,s*.600),(1.120,s*.575),(.905,s*.405)],.020)]
            F+=[P([(1.050,s*.622),(1.440,s*.628),(1.450,s*.664),(1.050,s*.664)],.012,.0050,.0050),P([(1.530,s*.600),(1.640,s*.560),(1.690,s*.480),(1.660,s*.470),(1.600,s*.540),(1.520,s*.572)],.010,-.0050,.0050)]
        F+=[P(sym([(1.858,.02),(1.850,.200),(1.822,.330),(1.795,.330),(1.815,.200),(1.822,.090),(1.800,.070),(1.795,.0)]),.012,-.0060,.0060)]
        ho=[A([(z+b*cos(t),-x+a*sin(t)) for t in np.linspace(0,2*pi,20,endpoint=False)]) for x,z,a,b in((1.782,.150,.014,.026),(1.782,-.150,.014,.026),(1.440,.690,.008,.014),(1.440,-.690,.008,.014),(1.100,.690,.008,.014),(1.100,-.690,.008,.014),(.870,.250,.010,.018),(.870,-.250,.010,.018))]
        pad=rpoly(zx(sym([(1.352,.0),(1.352,.440),(1.400,.530),(1.480,.560),(1.600,.505),(1.700,.420),(1.752,.300),(1.768,.100),(1.768,.0)])),[.01,.05,.05,.05,.05,.05,.05,.05,.01,.01,.05,.05,.05,.05,.05,.05,.05,.01],5)
        inner_panel(S,'paint',F,ho+[off(pad,-.028)],inset=.0065,edge=.0100,deep=.0215,step=.018,area=2.6e-4); relief('hvoid',FD,off(S.out,-.034),'void',(),(),und(S,.0045),0,0,0,area=.004,step=.05)
        def lh(X,Y):
            x,z=-np.asarray(Y),np.asarray(X); w=.0014*np.sin(23*x+2*np.cos(11*z))*np.sin(19*z+1); return -(S.yy(x,z)*.6+S.ys(x,z)*.4-.0265-w)
        CL=[(1.395,0),(1.395,.300),(1.480,.500),(1.625,.440),(1.735,.215),(1.560,.150)]; G=[(off(pad,-.034),.0030,.010)]
        for x,z in CL:
            for s in((1,) if z==0 else (-1,1)): G+=[(A([(s*z+.018*cos(t),-x+.018*sin(t)) for t in np.linspace(0,2*pi,18,endpoint=False)]),-.0050,.0075)]
        relief('liner',FD,pad,'liner',G,(),lh,0,.0085,.0060,area=2.6e-4,smooth=70,step=.02,seg=3); hh=lambda x,z:float(-lh(z,-x))
        for x,z in CL:
            for s in((1,) if z==0 else (-1,1)): clip(Fr(V(x,hh(x,s*z)+.0020,s*z),V(0,0,1),V(-1,0,0)),.0100)
        striker((1.806,float(S.ys(1.806,.006))-.0145,.006),w=.028,h=.050)
        for s in(-1,1): lathe('pad',under(1.776,s*.434,S,.0205),[(0,.0035),(.016,.0035),(.018,.0015),(.019,-.004)],'blackmet',20)
        g=Fr(q+UP*.0035,V(0,0,1),V(-1,0,0)); lathe('sock',g,[(.0060,-.004),(.0060,.005),(.0085,.0066),(.0145,.0060),(.0180,.0030),(.0185,0)],'psatin',22); lathe('sockv',g.at(0,0,-.003),[(0,0),(.0062,0)],'void',14); ar=under(RODQ[0]-.038,RODQ[1]-.010,S,.0225); plate('arrow',ar,rpoly([(-.004,-.012),(.004,-.012),(.004,.002),(.010,.002),(0,.014),(-.010,.002),(-.004,.002)],.0006,1),.0006,'pgrey',.0001,1)
        dec('hood1',Fr(V(1.200,hh2(S,1.200,-.590)-.0012,-.588),V(-1,0,0),V(0,0,-1)) if 0 else Fr(under(1.215,-.592,S,.0216).o,V(0,0,1),V(-1,0,0)),.052,.086); dec('hood2',Fr(under(1.115,-.592,S,.0216).o,V(0,0,1),V(-1,0,0)),.052,.060)
        tube('rseal',[V(float(np.interp(abs(z),[0,.2,.4,.55,.66],[.938,.930,.888,.838,.785])),float(S.ys(float(np.interp(abs(z),[0,.2,.4,.55,.66],[.938,.930,.888,.838,.785])),z))-.0235,z) for z in np.linspace(-.655,.655,50)],1.,'rubber',8,sect=[(.0060*cos(t),.0052*sin(t)) for t in np.linspace(0,2*pi,10,endpoint=False)])
        for s in(-1,1):
            z=s*.606; w=.028; xs=np.linspace(.722,.930,14); R=[]
            for x in xs: k=np.clip((x-.722)/.060,0,1); y=(HINGE[1]+.002)*(1-k)+(float(S.ys(x,z))-.0275)*k; R.append([V(x,y+.007,z-w/2),V(x,y,z-w/2+.001),V(x,y-.001,z),V(x,y,z+w/2-.001),V(x,y+.007,z+w/2)])
            R=A(R); grid('harm',R[3:],'paint',smooth=50); grid('harmd',R[:4],'pdark',smooth=50); lathe('hbar',Fr(V(HINGE[0],HINGE[1]-.004,z-.017),V(1,0,0),V(0,1,0)),[(0,0),(.0085,0),(.0095,.0015),(.0095,.0325),(.0085,.034),(0,.034)],'pdark',18); tube('hneck',[V(HINGE[0]+.004,HINGE[1]-.003,z),V(.730,HINGE[1]+.002,z)],1.,'pdark',4,sect=[(.012,.003),(-.012,.003),(-.012,-.003),(.012,-.003)])
            for x in(.850,.912): bolt(Fr(V(x,float(S.ys(x,z))-.0290,z),V(0,0,1),V(-1,0,0)),.0065,.0055,'zinc')
    with part('hood','bay'):
        for s in(-1,1):
            z=s*.606; k=s; f=Fr(V(HINGE[0],HINGE[1]-.042,z+s*.020),V(s,0,0),V(0,1,0)); plate('hbody',f.at(0,0,-.002),rpoly([(-.012,.050),(.012,.050),(.016,.030),(.050*k if k>0 else .026,-.036),(-.026 if k>0 else -.050,-.036),(-.016,.030)],.007,4),.004,'pdark',.001,1,back=True); lathe('hpin',Fr(V(HINGE[0],HINGE[1]-.004,z-.024),V(1,0,0),V(0,1,0)),[(0,0),(.0055,0),(.0055,.048),(0,.048)],'pdark',12); b=flat(HINGE[0]+.018,.818,z+s*.004); box('hfoot',b,.046,.10,.005,'paint',.0015,.007)
            for x in(-.030,.030): bolt(b.at(0,x,.005),.0068,.006,'zinc')
        b=Fr(ROD0+V(-.004,-.014,.006),V(0,0,-1),V(-1,0,0)); box('rbk2',b,.034,.030,.006,'blackmet',.001,.005); tube('rpin',[ROD0+V(-.012,0,0),ROD0+V(.013,0,0)],.0032,'zinc',8)
        c=ROD0+nrm(STOW)*(L*.90); g=flat(c[0],c[1]-.018,c[2]); box('rclip',g,.016,.022,.012,'pdark',.002,.003)
        for s in(-1,1): box('rclj',g.at(0,s*.0068,.010),.014,.0042,.012,'pdark',.0012,.0015)
    with part('hood','rod'): prop_rod(ROD0,STOW,L,r=.0038)
def hh2(S,x,z): return float(S.ys(x,z))-.0215
from bbay import dec
HINT.update(inner=(0,-1,0),hvoid=(0,-1,0),liner=(0,-1,0),harm=(0,-1,0),harmd=(0,-1,0))
if __name__=='__main__': build(); print(len(OB),sum(len(o['T']) for o in OB),'rod',round(rod_len()[0],3),rod_pose().round(3))
