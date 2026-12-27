from cab import *
import lib, dash
from dash import grid_cut
def topy(x): return float(lerpk(x,(-.52,-.20,.05,.20,.32,.40,.46),(.548,.552,.553,.560,.572,.592,.612)))
def halfw(x): return float(lerpk(x,(-.52,-.10,.10,.24,.36,.46),(.098,.100,.103,.112,.126,.134)))
CUPS=[(.012,.047),(-.087,.047)]; CR=.0385
def fig8(r,gap=.030,n=40):
    a=V(CUPS[0][0],0); b=V(CUPS[1][0],0); d=abs(a[0]-b[0]); t0=math.acos(min(1,(d/2)/r))+rad(16); up=[]
    P=[a+r*V(cos(t),sin(t)) for t in np.linspace(-pi+t0,pi-t0,n)]; Q=[b+r*V(cos(t),sin(t)) for t in np.linspace(t0,2*pi-t0,n)]
    def fil(p,q): m=(p+q)/2; m=V(m[0],m[1]*.90); return [p+(q-p)*u+(m-(p+q)/2)*4*u*(1-u) for u in(.25,.5,.75)]
    return A(P+fil(P[-1],Q[0])+Q+fil(Q[-1],P[0]))  # (x forward, z') in console plane
def body():
    xs=np.linspace(-.52,.46,71); rows=[]; prof=[(0,-.36),(.004,-.24),(.010,-.12),(.006,-.055),(.001,-.026),(-.004,-.012),(-.013,-.0035),(-.026,-.0005)]
    for x in xs:
        w,y=halfw(x),topy(x); L=[(-(w+a),max(.21,y+b)) for a,b in prof]; m=np.linspace(-(w-.026),w-.026,37)[1:-1]; R=[(-z,yy) for z,yy in L[::-1]]
        rows.append([V(x,yy,z) for z,yy in L+[(z,y+.0012*(1-(z/(w-.026))**2)) for z in m]+R])
    from matplotlib.path import Path
    f8=Path(fig8(CR+.0045)+V(0,0)); 
    def skip(c):
        if c[1]<topy(c[0])-.004: return False
        return f8.contains_point((c[0],-(c[2]-CUPS[0][1])*-1)) or (.108<c[0]<.268 and abs(c[2])<.036) or (-.185<c[0]<.030 and -.082<c[2]<-.030) or (-.478<c[0]<-.212 and abs(c[2])<.066)
    grid_cut('console',rows,'plastic_black',skip,rev=False,smooth=60)
    P=A(rows); grid('con_back',A([P[0],P[0]*V(1,1,1)+V(.001,0,0)]),'plastic_black'); mesh('con_bk',P[0],[tuple(range(P.shape[1]))],'plastic_black')
    # stitched knee pads sweeping back from the stack
    for sg in(-1,1):
        xs=np.linspace(-.02,.45,34); e=[]; q=[]
        for x in xs:
            u=(x+.02)/.47; w=halfw(x)+.008; h=.030+.085*u**.8; y=topy(x)-.045; e.append([V(x,y+.004,sg*w),V(x,y,sg*(w+.010)),V(x,y-h*.35,sg*(w+.014)),V(x,y-h*.8,sg*(w+.011)),V(x,y-h,sg*(w+.004)),V(x,y-h-.004,sg*(w-.004))])
        e=A(e); grid('kneepad',e,'leather_black',rev=sg>0,smooth=70); N=normals_of(e); s=1 if N[10,2][2]*sg>0 else -1; ribbon('kpst',e[1:-1,1]+V(0,-.004,0),A([V(0,.25,sg)]*32),.0026,'stitch',lift=.0022); ribbon('kpst',e[1:-1,3],A([V(0,-.15,sg)]*32),.0026,'stitch',lift=.0012)
def build():
    body()
    T=lambda x,z,rz=0:Fr((x,topy(x),z),(0,0,1),(-(-1),.0,0)) # X toward passenger, Y forward, N up?
    def T(x,z,n=0):
        e=.01; t=nrm(V(2*e,topy(x+e)-topy(x-e),0)); f=Fr((x,topy(x),z),(0,0,1),t); return f if f.N[1]>0 else Fr((x,topy(x),z),(0,0,-1),t)
    # ---------- cupholders ----------
    f=T(-.0375,CUPS[0][1]); sg=f.X[2]; to=lambda P:A([(sg*z_,x+.0375) for x,z_ in P])
    o,i=to(fig8(CR+.0085)),to(fig8(CR)); plate('cup_ring',f.at(0,0,.0002),o,.0055,'satin',.0022,3,hole=i)
    i2=ccw(to(fig8(CR+.0004))); n=len(i2); W=[f.p(i2[:,0]*k,i2[:,1]*k,np.full(n,z)) for k,z in((1,.002),(.99,-.02),(.975,-.055),(.95,-.066))]; grid('cup_wall',A(W),'gloss',cv=True,rev=False,smooth=60); mesh('cup_fl',W[-1],[tuple(range(n))],'rubber')
    ctl('console.cupF',f.at(0,CUPS[0][0]+.0375,.001),.072,.072,.006,'disc'); ctl('console.cupR',f.at(0,CUPS[1][0]+.0375,.001),.072,.072,.006,'disc')
    for (cx,_) in CUPS:
        for a in(rad(35),rad(155),rad(270)): q=f.at(sg*0+.0335*cos(a),cx+.0375+.0335*sin(a),-.030,rz=a+pi/2); box('cup_tab',Fr(q.o,q.X,f.N),.014,.030,.005,'rubber',.002,.003)
    # ---------- shifter: satin surround, gate, PRNDS, leather boot, lever in Park ----------
    f=T(.188,0); s=f.X[2]; plate('sh_ring',f.at(0,0,.0002),rrect(.092,.176,.022,8),.0048,'satin',.0020,3,hole=rrect(.078,.162,.016,8)); plate('sh_pl',f.at(0,0,-.004),rrect(.079,.163,.016,8),.0050,'gloss',.0006,1)
    label('gate',f.at(-.0255*1,-.022,.0014),.018,.100); ctl('shifter.gate',f.at(-.0255,-.022,.0014),.022,.104,.004); shn=at_node('shifter',f.p(.004,.010,-.060),axis=(0,0,1)); shn.__enter__()
    B0=ccw(rrect(.040,.092,.013,6,cx=.010,cy=.016)); m=len(B0); rows=[]; top=V(.004,.036)
    for u in np.linspace(0,1,15): k=1-.70*u**.85; w=1+.075*sin(u*pi*5.0)*(1-u)*(u>0); rows.append([f.p(top[0]*u+(p[0]-.010)*k*w+.010*(1-u),top[1]*u+(p[1]-.016)*k*w+.016*(1-u),.0015+.052*u) for p in B0])
    grid('boot',A(rows),'leather_black',cv=True,smooth=80); 
    # lever shaft and knob (leans slightly rearward of vertical in Park, handle toward the dash)
    P0=f.p(.004,.036,.045); P1=V(P0[0]+.012,.705,P0[2]); ax=nrm(P1-P0); L=np.linalg.norm(P1-P0)
    sh=[(0,.0088,.0110),(.12,.0092,.0125),(.35,.0098,.0145),(.6,.0112,.0170),(.80,.0128,.0198),(.92,.0135,.0208),(1,.0120,.0190)]; fx=nrm(np.cross(ax,(0,0,1))); fx=fx if fx[0]>0 else -fx; th=np.linspace(0,2*pi,28,endpoint=False)
    rows=[[P0+ax*L*u+V(0,0,1)*a*cos(t)+fx*b*sin(t) for t in th] for u,a,b in sh]; grid('lever',A(rows),'chrome',cv=True,smooth=60,rev=True)
    K=[(-.006,.0150,.0215,.0),(.0,.0185,.0265,.0),(.010,.0215,.0310,-.001),(.022,.0228,.0340,-.003),(.033,.0222,.0345,-.0045),(.042,.0200,.0325,-.0055),(.049,.0160,.0280,-.006),(.0535,.0100,.0190,-.006),(.0552,.0030,.0058,-.006)]
    sup=lambda t,p:(np.sign(cos(t))*abs(cos(t))**p,np.sign(sin(t))*abs(sin(t))**p); rows=[[P1+ax*h+V(0,0,1)*a*sup(t,.88)[0]+fx*(b*sup(t,.88)[1]+d) for t in th] for h,a,b,d in K]; grid('knob_lv',A(rows),['leather_black','chrome'],cv=True,smooth=70,rev=True,fm=lambda i,j:1 if i>=3 else 0); mesh('knob_cap',rows[-1],[tuple(range(28))],'chrome',None,None,180); kf=Fr(P1+ax*.024-fx*.036,(0,0,1),ax); ctl('shifter.knob',kf,.050,.066,.012,back=.070)
    kb=Fr(P1+ax*.030-V(0,0,1)*.0222,-fx,ax); kb=kb if kb.N[2]<0 else Fr(kb.o,fx,ax); rn=at_node('sh_release',kb.o,'shifter',kb.N); rn.__enter__(); box('release',kb.at(0,-.004,0),.022,.016,.0032,'plastic_satin',.0009,.003); rn.__exit__(); ctl('shifter.release',kb.at(0,-.004,.0024),.026,.020,.006); shn.__exit__()
    # ---------- handbrake with leather boot, driver side ----------
    zc=-.056; f=T(-.0775,zc); plate('hb_ring',f.at(0,0,-.001),rrect(.060,.222,.012,6),.0035,'plastic_satin',.0014,2,hole=rrect(.049,.211,.008,6)); rows=[]
    for u in np.linspace(0,1,13): h=.036*sin(min(1,u*1.15)*pi/2); k=1-.62*u; B=rrect(.049*k+.0*u,.205*(1-.52*u),.010*(1-.4*u),5); rows.append([f.p(p[0]*(1+.06*sin(u*13)*(1-u)),p[1]-.028*u,-.006+h) for p in B])
    hbn=at_node('handbrake',(-.165,topy(-.165)-.010,zc),axis=(0,0,1)); hbn.__enter__(); grid('hb_boot',A(rows),'leather_black',cv=True,smooth=80); c=spline([(-.150,topy(-.15)+.020,zc),(-.08,topy(-.08)+.032,zc),(.0,topy(0)+.043,zc),(.072,topy(.07)+.052,zc)],24); tube('hb_lever',c,[.0110,.0125,.0135,.0140,.0143,.0145,.0146,.0147,.0147,.0147,.0147,.0147,.0147,.0148,.0150,.0152,.0155,.0157,.0158,.0157,.0155,.0150,.0143,.0135],'leather_black',18,sect=[(cos(t)*.92,sin(t)*1.12) for t in np.linspace(0,2*pi,18,endpoint=False)]); ribbon('hbst',c[2:-2]+V(0,-.0165,0),A([V(0,-1,0)]*20),.0022,'stitch_k'); e=Fr(c[-1],V(0,0,1),V(0,1,0)); e=e if e.N[0]>0 else Fr(c[-1],V(0,0,-1),V(0,1,0)); lathe('hb_btn',e,[(0,.0085),(.0045,.008),(.0062,.006),(.0064,.0),(.0105,-.0005),(.0118,-.004)],'chrome',24); q_=Fr(c[17]+V(-.0,.016,0),(1,.10,0),(0,0,-1)); q_=q_ if q_.N[1]>0 else Fr(q_.o,-q_.X,q_.Y); ctl('pbrake.lever',q_,.120,.032,.008,back=.030); ctl('pbrake.button',Fr(c[-1]+V(.004,.004,0),(0,0,1),(-.5,1,0)) if Fr(c[-1],(0,0,1),(-.5,1,0)).N[1]>0 else Fr(c[-1]+V(.004,.004,0),(0,0,-1),(-.5,1,0)),.024,.024,.010,back=.012); hbn.__exit__()
    # ---------- padded armrest ----------
    # storage under the lid: a lined bin with the second USB port and the power point
    bz,bx0,bx1,by=.0655,-.212,-.478,topy(-.35)-.004; fl=by-.150; ring_=lambda k,y:[V(x,y,z) for x,z in((bx0-k,-bz+k),(bx0-k,bz-k),(bx1+k,bz-k),(bx1+k,-bz+k))]
    grid('bin',A([ring_(0,by+.004),ring_(.002,by-.03),ring_(.006,fl+.01),ring_(.012,fl)]),'carpet',cv=True,smooth=30); mesh('bin_f',ring_(.012,fl),[(0,1,2,3)],'carpet'); plate('bin_r',Fr(((bx0+bx1)/2,by+.001,0),(0,0,1),(1,0,0)),rrect(2*bz+.020,bx0-bx1+.020,.012),.004,'plastic_satin',.0015,2,hole=rrect(2*bz-.002,bx0-bx1-.002,.008)) if Fr((0,0,0),(0,0,1),(1,0,0)).N[1]>0 else plate('bin_r',Fr(((bx0+bx1)/2,by+.001,0),(0,0,-1),(1,0,0)),rrect(2*bz+.020,bx0-bx1+.020,.012),.004,'plastic_satin',.0015,2,hole=rrect(2*bz-.002,bx0-bx1-.002,.008))
    wf=Fr((bx0-.0050,by-.062,0),(0,0,1),(0,1,0)); wf=wf if wf.N[0]<0 else Fr(wf.o,(0,0,-1),(0,1,0)); box('usb2',wf.at(.028,0,0),.024,.014,.003,'satin',.0008,.002,hole=rrect(.0140,.0050,.0004)); label('usb',wf.at(.028,.014,.0004),.012,.006); lathe('sock2',wf.at(-.026,0,0),[(0,.0060),(.0125,.0056),(.0150,.0040),(.0158,0)],'plastic_satin',32); ctl('bin.usb',wf.at(.028,.002,.003),.030,.030,.004); ctl('bin.outlet',wf.at(-.026,0,.006),.032,.032,.004,'disc')
    arn=at_node('armrest',(-.506,topy(-.506)+.010,0),axis=(0,0,1)); arn.__enter__()
    xs=np.linspace(0,1,34); x0,x1=-.176,-.505; rows=[]
    for u in xs:
        x=x0+(x1-x0)*u; e=min(1,min(u,1-u)/.10); g=sqrt(max(0,1-(1-e)**2)); hw=.094*(.90+.10*g); h=.010+.060*g+.004*sin(pi*u); y0=topy(x)-.002; pr=[(-hw,0),(-hw-.002,h*.45),(-hw+.003,h*.78),(-hw+.013,h*.955),(-hw+.030,h*1.01),(-.03,h*1.03),(0,h*1.035)]; pr=pr+[(-a,b) for a,b in pr[-2::-1]]; s=spline(pr,41); rows.append([V(x,y0+b,a+.002) for a,b in s])
    P=A(rows); grid('armrest',P,'leather_black',smooth=80,rev=True); mesh('ar_f',P[0],[tuple(reversed(range(41)))],'leather_black'); mesh('ar_b',P[-1],[tuple(range(41))],'leather_black'); 
    for j in(9,31): ribbon('arst',P[3:-3,j],A([V(0,1,0)]*28),.0028,'stitch',lift=.0012)
    ribbon('arst',P[4,9:32],A([V(.5,.9,0)]*23),.0028,'stitch',lift=.0012)
    box('latch',Fr((x0+.004,topy(x0)+.030,.002),(0,0,1),(0,1,0)),.036,.013,.005,'plastic_satin',.002,.004); af=Fr((-.34,topy(-.34)+.078,0),(0,0,1),(1,0,0)); af=af if af.N[1]>0 else Fr(af.o,(0,0,-1),(1,0,0)); ctl('console.armrest',af,.150,.250,.008,back=.030); lf_=Fr((x0+.008,topy(x0)+.030,.002),(0,0,1),(0,1,0)); lf_=lf_ if lf_.N[0]>0 else Fr(lf_.o,(0,0,-1),(0,1,0)); ctl('console.latch',lf_,.042,.020,.006); arn.__exit__()
    # stack to console transition: padded toe and tray floor
    grid('toe',A([[V(.333,topy(.333)-.001,z),V(.337,topy(.337)+.0025,z),V(.36,topy(.36)+.0025,z),V(.40,topy(.40)+.0025,z),V(.43,topy(.40)+.01,z)] for z in np.linspace(-.095,.095,8)]),'rubber',rev=False,smooth=60); tf=Fr((.375,topy(.375)+.002,0),(0,0,-1),(1,0,0)); tf=tf if tf.N[1]>0 else Fr(tf.o,(0,0,1),(1,0,0)); ctl('console.tray',tf,.150,.060,.006)
