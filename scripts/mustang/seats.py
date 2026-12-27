from cab import *
import numpy as np
def spaced(segs):  # list of (n, bunch) per segment -> params with samples bunched near seam ends
    ts=[]
    for k,(n,b0,b1) in enumerate(segs):
        u=np.linspace(0,1,n,endpoint=False)
        if b0 and b1: u=.5-.5*np.cos(pi*u); u=.5*u+.5*(3*u*u-2*u**3)
        elif b0: u=u**1.6
        elif b1: u=1-(1-u)**1.6
        ts+=list(k+u)
    return A(ts+[len(segs)])
def loft(name,rows,half,seams,mats,fm,row_seams,groove=.0032,gw=.0042,flipz=False,zc=0,rev=False,stitch=()):
    """half(row)-> control points (z,d) of the right half profile. frame(row)->(origin,Z,D). returns grid P (rows, cols,3)"""
def half_to_full(H): return np.concatenate([H[::-1]*A([-1,1]),H[1:]])

def front_seat(zc,side):
    S_='L' if side<0 else 'R'
    with at_node('seat_'+S_,(0,.25,zc)): front_seat_(zc,side,S_)
def front_seat_(zc,side,S_):
    """side=+1 passenger (door is +z), -1 driver"""
    # ---------- backrest ----------
    bn=at_node('back_'+S_,(-.196,.436,zc),'seat_'+S_,(0,0,1)); bn.__enter__()
    sp=spline([(-.150,.430),(-.158,.520),(-.180,.625),(-.215,.740),(-.262,.860),(-.312,.970),(-.352,1.050),(-.366,1.082)],200)
    L=np.concatenate([[0],np.cumsum(np.linalg.norm(np.diff(sp,axis=0),axis=1))]); L/=L[-1]
    sx=lambda t:np.interp(t,L,sp[:,0]); sy=lambda t:np.interp(t,L,sp[:,1])
    seamT=[.30,.52,.735]
    ts=np.unique(np.concatenate([np.linspace(0,1,34),*[np.linspace(s-.012,s+.012,5) for s in seamT],1-np.geomspace(.002,.12,9),np.linspace(0,.03,4)]))
    segs=[(9,0,1),(7,1,0),(7,0,0),(7,0,0),(6,0,1),(5,1,0),(4,0,0),(6,0,0)]; tp=spaced(segs); iA=9; iB=36; iC=sum(s[0] for s in segs[:6])
    P=[]; 
    def prof(t):
        k=lambda ys,xs=(0,.12,.35,.6,.8,.93,1): float(lerpk(t,xs,ys))
        wi=k((.150,.150,.146,.140,.136,.128,.115)); wb=k((.232,.250,.262,.262,.252,.232,.200)); hb=k((.020,.050,.072,.062,.034,.014,.004)); th=k((.085,.095,.105,.100,.085,.070,.055))
        c=[(0,-.004),(wi,.002),(wi+(wb-wi)*.40,hb*.80),(wi+(wb-wi)*.74,hb),(wb-.004,hb-.024),(wb+.006,hb-.062),(wb+.001,-th*.55),(wb-.028,-th),(0,-th-.014)]
        return A(c),wb,th,hb
    for t in ts:
        c,wb,th,hb=prof(t); sb=float(np.clip((t-.52)/.34,0,1)); sb=.98*sb*sb*(3-2*sb); h=spline(c,ts=np.interp(tp,[0,3,5,8],[0,3,5+sb,8]))   # the white wraps further round the shoulder
        # round the top: shoulders roll in and the section closes
        if t>.80:
            q=(t-.80)/.20; f=sqrt(max(0,1-q**2.6)); wt=.55+.45*f; h[:,0]*=wt
            if t>.90: q2=(t-.90)/.10; g=sqrt(max(0,1-q2*q2)); mid=-th*.45; h[:,1]=mid+(h[:,1]-mid)*max(.02,g)
        # piping grooves at the two long seams
        s=np.concatenate([[0],np.cumsum(np.linalg.norm(np.diff(h,axis=0),axis=1))]); n=np.gradient(h,axis=0); n=np.stack([-n[:,1],n[:,0]],1); n/=np.linalg.norm(n,axis=1)[:,None]+1e-9
        fade=1 if t<.9 else max(0,(1-t)/.1)
        gA=np.exp(-((s-s[iA])/.0036)**2)*.0028*(1 if t<seamT[-1]+.004 else 0); gB=np.exp(-((s-s[iB])/.0036)**2)*.0034
        puff=np.where(np.arange(len(s))<iA,np.sin(np.clip(s/s[iA],0,1)*pi)*0,0)
        row=sum(np.exp(-((t-q)*.70/.0042)**2) for q in seamT)*.0040*(np.arange(len(s))<=iA)
        # slight pillowing of each insert panel between seams
        edges=[.0]+seamT; pil=0
        for a,b in zip(edges[:-1],edges[1:]):
            if a<t<b: pil=.0035*(1-(2*(t-a)/(b-a)-1)**4)
        row=row-pil*np.clip(1-(s/s[iA])**4,0,1)*(np.arange(len(s))<=iA)
        h=h-n*0+n*0; h[:,0]+= (n[:,0])*(gA+gB+row)*fade; h[:,1]+=(n[:,1])*(gA+gB+row)*fade
        full=half_to_full(h); e=.004; T=nrm(V(sx(min(1,t+e))-sx(max(0,t-e)),sy(min(1,t+e))-sy(max(0,t-e)),0)); D=V(T[1],-T[0],0)  # forward normal
        o=V(sx(t),sy(t),zc); P.append([o+V(0,0,z)+D*d for z,d in full])
    P=A(P); nc=P.shape[1]; mid=nc//2
    def fm(i,j):
        k=min(abs(j-mid),abs(j+1-mid)); t=.5*(ts[i]+ts[i+1]) if i+1<len(ts) else 1
        if k<iA: return 0 if t<seamT[-1] else 1
        if k<iB: return 1
        return 2 if k<iC else 3
    grid('seat_back',P,['leather_perf','leather_white','leather_black','plastic_black'],fm=fm,smooth=75,rev=True)
    c=P[-1]; mesh('seat_back_cap',c,[tuple(range(nc-1))],'leather_black',smooth=180)
    N=-normals_of(P); 
    r0,r1=2,int(np.searchsorted(ts,.93))
    for sg in(-1,1):
        for off in(-2,2): j=mid+sg*(iB+off); ribbon('st',P[r0:r1,j],N[r0:r1,j]*1,.0032,'stitch',lift=.0013)
        for off in(2,): j=mid+sg*(iA+off); e=int(np.searchsorted(ts,seamT[-1])); ribbon('st',P[r0:e,j],N[r0:e,j],.0028,'stitch_w',lift=.0011)
    for q in seamT:
        i=int(np.argmin(abs(ts-q)))+2; ribbon('st',P[i,mid-iA+1:mid+iA],N[i,mid-iA+1:mid+iA],.0028,'stitch_w',lift=.0011)
    ctl(f'seat{S_}.back',Fr((-.215,.80,zc),(0,0,1),(-.32,1,0)) if Fr((0,0,0),(0,0,1),(-.32,1,0)).N[0]>0 else Fr((-.215,.80,zc),(0,0,-1),(-.32,1,0)),.28,.30,.030,back=.05)
    # ---------- headrest: tapered pad on two posts ----------
    hz=np.unique(np.concatenate([np.linspace(0,1,20),np.geomspace(.002,.14,7),1-np.geomspace(.002,.16,8)])); 
    hs=[(8,0,0),(5,0,0),(5,0,0),(7,0,1),(7,1,0)]; hp=spaced(hs); jB=25; H=[]
    base=V(-.392,1.100,zc); up=nrm(V(-.16,1,0)); fw=V(up[1],-up[0],0); hh=.198; hn=at_node('headrest_'+S_,base,'back_'+S_,up); hn.__enter__(); hf_=Fr(base+up*.10+fw*.030,(0,0,1),up); hf_=hf_ if hf_.N[0]>0 else Fr(hf_.o,(0,0,-1),up); ctl(f'seat{S_}.head',hf_,.215,.165,.012,back=.07)
    for t in hz:
        w=float(lerpk(t,(0,.18,.5,.8,1),(.092,.110,.125,.119,.094))); dF=float(lerpk(t,(0,.25,.6,1),(.030,.026,.036,.050))); dB=float(lerpk(t,(0,.4,1),(.050,.062,.050)))
        c=A([(0,dF-.004),(w*.62,dF),(w-.006,dF-.016),(w+.002,dF-.045),(w*.80,-dB+.006),(0,-dB-.006)]); h=spline(c,ts=hp)
        g=1.
        if t<.14: g=sqrt(max(0,1-(1-t/.14)**2))
        if t>.72: g=sqrt(max(0,1-((t-.72)/.28)**2.7))
        g=max(g,.02); m=(dF-dB)/2; h=A([[z*(.60+.40*g),m+(d-m)*(.25+.75*g if g>.03 else .02)] for z,d in h]) if g<1 else h
        s=np.concatenate([[0],np.cumsum(np.linalg.norm(np.diff(h,axis=0),axis=1))]); n=np.gradient(h,axis=0); n=np.stack([-n[:,1],n[:,0]],1); n/=np.linalg.norm(n,axis=1)[:,None]+1e-9
        h=h+n*(np.exp(-((s-s[jB])/.0034)**2)*.0032*g)[:,None]
        o=base+up*(t*hh); cw=(1-g) if t>.5 else 0; H.append([o+V(0,0,z)+fw*d-up*(.022*cw*(z/w)**2) for z,d in half_to_full(h)])
    H=A(H); nc=H.shape[1]; mid=nc//2; grid('headrest',H,['leather_white','leather_black'],fm=lambda i,j:0 if min(abs(j-mid),abs(j+1-mid))<jB else 1,smooth=75,rev=True)
    for k,rv in((0,True),(-1,False)): mesh('hr_cap',H[k],[tuple(range(nc-1)) if rv==False else tuple(reversed(range(nc-1)))],['leather_black'],smooth=180)
    HN=-normals_of(H); a,b=6,len(hz)-7
    for sg in(-1,1):
        for off in(-2,2): j=mid+sg*(jB+off); ribbon('st',H[a:b,j],HN[a:b,j],.0030,'stitch',lift=.0013)
    for sg in(-1,1):
        p0=base+V(0,0,sg*.055)+fw*-.012; tube('post',[p0+up*.03,p0-up*.05],.0065,'satin',12); f=Fr(p0-up*.022,(0,0,1),fw); lathe('collar',Fr(p0-up*.026,V(0,0,1),-fw),[(.0,.012),(.010,.012),(.0125,.009),(.013,-.01)],'plastic_black',16)
    hn.__exit__(); bn.__exit__(); ctl(f'seat{S_}.cushion',Fr((.08,.490,zc),(0,0,1),(1,.12,0)) if Fr((0,0,0),(0,0,1),(1,.12,0)).N[1]>0 else Fr((.08,.490,zc),(0,0,-1),(1,.12,0)),.30,.36,.030,back=.03)
    # ---------- cushion ----------
    cp=spline([(-.215,.452),(-.12,.458),(0,.474),(.12,.492),(.21,.502),(.272,.497),(.305,.472),(.316,.430),(.312,.372)],240)
    CL=np.concatenate([[0],np.cumsum(np.linalg.norm(np.diff(cp,axis=0),axis=1))]); CLt=CL[-1]; CL/=CLt
    cseam=[.355,.60]; ct=np.unique(np.concatenate([np.linspace(0,1,34),*[np.linspace(s-.012,s+.012,5) for s in cseam]]))
    segs=[(9,0,1),(6,1,0),(6,0,0),(6,0,1),(6,1,0),(6,0,0)]; tp=spaced(segs); iA,iB=9,27; P=[]
    for t in ct:
        k=lambda ys,xs=(0,.2,.45,.62,.74,.86,1): float(lerpk(t,xs,ys))
        wi=k((.150,.155,.160,.165,.168,.160,.150)); wb=k((.240,.252,.262,.262,.255,.240,.228)); hb=k((.040,.046,.046,.036,.022,.010,.004)); dn=k((.105,.115,.125,.135,.120,.060,.020))
        h=spline(A([(0,-.006),(wi,.0),(wi+(wb-wi)*.42,hb*.82),(wi+(wb-wi)*.74,hb),(wb-.003,hb-.020),(wb+.007,hb-.060),(wb+.002,-dn)]),ts=tp)
        s=np.concatenate([[0],np.cumsum(np.linalg.norm(np.diff(h,axis=0),axis=1))]); n=np.gradient(h,axis=0); n=np.stack([-n[:,1],n[:,0]],1); n/=np.linalg.norm(n,axis=1)[:,None]+1e-9; ix=np.arange(len(s))
        g=np.exp(-((s-s[iA])/.0036)**2)*.0028*(1 if t<.80 else max(0,1-(t-.8)/.1))+np.exp(-((s-s[iB])/.0036)**2)*.0034
        g=g+sum(np.exp(-((t-q)*CLt/.0042)**2) for q in cseam)*.0040*(ix<=iA)
        ed=[0]+cseam+[.80]
        for a,b in zip(ed[:-1],ed[1:]):
            if a<t<b: g=g-.0035*(1-(2*(t-a)/(b-a)-1)**4)*np.clip(1-(s/s[iA])**4,0,1)*(ix<=iA)
        g=g+.006*exp_(t,.22,.13)*np.exp(-(h[:,0]/.10)**2)   # compression where you sit
        h=h+n*g[:,None]; e=.004; ox,oy=np.interp(t,CL,cp[:,0]),np.interp(t,CL,cp[:,1]); T=nrm(V(np.interp(min(1,t+e),CL,cp[:,0])-np.interp(max(0,t-e),CL,cp[:,0]),np.interp(min(1,t+e),CL,cp[:,1])-np.interp(max(0,t-e),CL,cp[:,1]),0)); U=V(-T[1],T[0],0)
        P.append([V(ox,oy,zc+z)+U*d for z,d in half_to_full(h)])
    P=A(P); nc=P.shape[1]; mid=nc//2
    def fmc(i,j):
        k=min(abs(j-mid),abs(j+1-mid)); t=.5*(ct[i]+ct[min(i+1,len(ct)-1)])
        if k<iA: return 0 if t<cseam[-1] else 1
        return 1 if k<iB else 2
    grid('seat_cush',P,['leather_perf','leather_white','leather_black'],fm=fmc,smooth=75,rev=False)
    N=normals_of(P); r0,r1=3,len(ct)-2
    for sg in(-1,1):
        for off in(-2,2): j=mid+sg*(iB+off); ribbon('st',P[r0:r1,j],N[r0:r1,j],.0032,'stitch',lift=.0013)
        j=mid+sg*(iA+2); e=int(np.searchsorted(ct,.80)); ribbon('st',P[r0:e,j],N[r0:e,j],.0028,'stitch_w',lift=.0011)
    for q in cseam: i=int(np.argmin(abs(ct-q)))+2; ribbon('st',P[i,mid-iA+1:mid+iA],N[i,mid-iA+1:mid+iA],.0028,'stitch_w',lift=.0011)
    # ---------- base: side shields, recliner cover, lever, power switch, rails ----------
    for sg in(-1,1):
        out=sg==side; f=Fr((0,0,zc+sg*.236),(sg,0,0),(0,1,0)); mx=sg
        ol=rpoly([(mx*x,y) for x,y in[(-.265,.300),(-.285,.405),(-.250,.462),(-.185,.468),(-.115,.420),(.02,.400),(.20,.408),(.288,.420),(.292,.392),(.262,.318),(.10,.296),(-.12,.292)]],.022,5)
        plate('shield',f,ol,.030,'plastic_black',.008,3,back=True)
        lathe('recl',Fr((-.196,.436,zc+sg*.262),f.X,f.Y),[(0,.010),(.020,.010),(.034,.006),(.036,0),(.036,-.01)],'plastic_black',28)
        if out:
            with at_node('lever_'+S_,(-.150,.398,zc+sg*.264),'seat_'+S_,(0,0,1)): plate('lever',Fr((-.09,.398,zc+sg*.264),f.X,f.Y),rpoly([(mx*x,y) for x,y in[(-.075,.022),(-.015,.018),(.055,.002),(.060,-.010),(.01,-.012),(-.075,-.006)]],.008,4),.012,'plastic_satin',.004,3)
            plate('swb',Fr((.130,.352,zc+sg*.264),f.X,f.Y),rpoly([(mx*x,y) for x,y in[(-.085,.024),(.085,.032),(.078,-.020),(-.065,-.026)]],.012,4),.004,'plastic_black',.002,2)
            lf_=Fr((-.09,.402,zc+sg*.276),f.X,f.Y); ctl(f'seat{S_}.recline',lf_,.150,.040,.006); sf_=Fr((.142,.355,zc+sg*.276),f.X,f.Y)
            ctl(f'seat{S_}.slide',sf_,.068,.028,.006)
            if S_=='L':
                lb=Fr((.080,.348,zc+sg*.268),f.X,f.Y); ctl('seatL.lumbar',lb.at(0,0,.006),.028,.030,.006); lathe('lumb',lb,[(0,.0055),(.0095,.0055),(.0115,.0040),(.0120,0)],'plastic_satin',28); label('lumbar',lb.at(0,0,.0056),.018,.018)
            with at_node('sw_seat'+S_,(.142,.355,zc+sg*.268),'seat_'+S_): plate('sw',Fr((.142,.355,zc+sg*.268),f.X,f.Y),rpoly([(mx*x,y) for x,y in[(-.030,.006),(.032,.014),(.028,-.008),(-.026,-.010)]],.005,4),.008,'plastic_satin',.003,3)
        f2=Fr((0,.262,zc+sg*.185),(1,0,0),(0,0,-1)); box('rail',f2.at(.02,0,-.02),.62,.045,.030,'metal_dark',.003,.004)
    f=Fr((.0,.30,zc),(1,0,0),(0,0,-1)); box('pan',f.at(.02,0,0),.52,.44,.09,'plastic_black',.01,.02)
    # leather webbing guide on the shoulder (belt keeper) and AIRBAG tag on the outer bolster seam
    # ---------- buckle beside the console ----------
    bz=zc-side*.292; q=Fr((-.130,.500,bz),(1,0,0) if side<0 else (-1,0,0),nrm(V(.28,1,0))); g=q.at(0,0,-.012)
    plate('buckle',g,rrect(.044,.088,.008,4,0,0),.024,'plastic_black',.004,3,back=True); t=q.at(0,.0445,0); top=Fr(q.p(0,.044,0),q.X,-q.N); box('buckle_red',top.at(0,0,0),.026,.013,.0022,'buckle_red',.001,.003); ctl('buckle.'+S_,Fr(q.p(0,.030,.012),q.X,q.Y) if False else top.at(0,0,.002),.040,.026,.008,back=.03); tube('stalk',[q.p(0,-.04,0),q.p(-.0,-.17,0)],.011,'plastic_black',10)
def exp_(t,c,w): return math.exp(-((t-c)/w)**2)
