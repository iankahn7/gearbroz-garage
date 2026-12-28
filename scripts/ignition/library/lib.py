"""makes the two sound libraries. Nothing here is a recording. What is measured from a real car: the order levels in ../a/orders_mustang.json, taken from Ian's own in-car clip (1,900 to 4,700 rpm)."""
import json,os,subprocess,sys,numpy as np
from scipy.signal import butter,sosfilt,fftconvolve,lfilter
SR=48000; OUT='/home/claude/gearbroz-garage/assets/audio/engines'; os.environ['KX']='.30'
M=json.load(open('../a/orders_mustang.json')); MO=np.array(M['orders'])
rng=np.random.default_rng(11)
OCT=np.array([31,63,125,250,500,1000,2000,4000,8000.])
TGT={'mustang':{700:[-13,-4,-4.5,-6.5,-9,-13,-19,-27,-37],2500:[-26,-12,-4,-4,-6,-9,-14,-22,-32],7000:[-40,-24,-12,-6,-3.5,-5.5,-9,-16,-26]},'brz':{750:[-17,-7,-4.5,-5.5,-7.5,-10,-15,-22,-32],2500:[-30,-13,-6,-4.5,-5,-7.5,-12,-19,-29],7000:[-44,-28,-15,-6,-3.5,-5,-8,-14,-24]}}
def target(car,rpm):
    k=sorted(TGT[car]); return np.array([np.interp(np.log(rpm),np.log(k),[TGT[car][q][i] for q in k]) for i in range(9)])
def cycles(rpm,sec=2.7,mn=9): c=max(mn,int(round(sec*rpm/120))); return c+(c%2==0)
def exact(rpm,cyc): n=int(round(120/rpm*SR*cyc)); return 120*SR*cyc/n,n
def exh(car,rpm,cyc,pe,T,var,seed,nz=1,st=1,traj=None):
    r,n=exact(rpm,cyc); e=dict(os.environ); 
    if traj is not None: traj.astype('<f4').tofile('tr.raw'); e['TRAJ']='tr.raw'
    subprocess.run(['./exh',car,repr(r),str(cyc),str(pe),str(T),str(var),str(seed),str(nz),str(st),'t.raw'],check=True,env=e); return r,np.fromfile('t.raw','<f4').reshape(-1,2).astype(float)
def bands(x): F=(np.abs(np.fft.rfft(x,axis=0))**2).sum(1); f=np.fft.rfftfreq(len(x),1/SR); p=np.array([F[(f>=c/1.414)&(f<c*1.414)].sum() for c in OCT]); return 10*np.log10(p/p.sum()+1e-7)
def ring(x,G):
    """apply a gain curve (function of Hz) around the loop, no edges"""
    F=np.fft.rfft(x,axis=0); f=np.fft.rfftfreq(len(x),1/SR); g=10**(G(f)/20); return np.fft.irfft(F*(g[:,None] if x.ndim>1 else g),len(x),axis=0)
def shape(x,car,rpm,amount=.72,lim=10):
    for _ in range(2):
        d=np.clip((target(car,rpm)-bands(x))*amount,-lim,lim); d-=d.mean(); x=ring(x,lambda f:np.interp(np.log2(np.maximum(f,20)),np.log2(OCT),d)+np.where(f<26,-40*np.log2(26/np.maximum(f,1)),0))
    return x
def signature(x,rpm,cyc):
    """lean the half orders of the V8 toward what Ian's car really does. Only the balance between orders, only 60 % of the way, inside the measured range and held flat beyond it"""
    ks=np.array(sorted(int(k) for k in M['bands'])); real=np.array([[M['bands'][str(k)][i][0] for i in range(16)] for k in ks]); r=np.array([np.interp(np.clip(rpm,ks[0],ks[-1]),ks,real[:,i]) for i in range(16)])
    F=np.fft.rfft(x,axis=0); m=np.abs(F).sum(1); idx=[int(round(o*2*cyc)) for o in MO[:16]]; a=np.array([20*np.log10(m[i]+1e-9) for i in idx]); a-=a[7]; r=r-r[7]; w=max(2,int(cyc*.28))
    for i,o,g in zip(idx,MO[:16],np.clip((r-a)*.6,-6,10)):
        if o in(4,8) or o<1: continue
        F[max(1,i-w):i+w+1]*=10**(g*(1 if rpm>1300 else .55)/20)
    return np.fft.irfft(F,len(x),axis=0)
def align(x,car,cyc):
    """turn the loop so the firing order starts at the same point in every band: neighbours then add up instead of cancelling"""
    q=4 if car=='mustang' else 2; k=q*2*cyc; ph=np.angle(np.fft.rfft(x.mean(1) if x.ndim>1 else x)[k]); s=int(round(ph/(2*np.pi)*len(x)/k)); return np.roll(x,s,axis=0)
def norm(x,rms=.11,pk=.89): x=x-x.mean(0); g=rms/np.sqrt((x**2).mean()); g=min(g,pk/np.abs(x).max()); return x*g
def soft(x,k=2.2): s=np.sqrt((x**2).mean())*k*2.2; return np.tanh(x/s)*s
bp=lambda x,a,b,o=2:sosfilt(butter(o,[a,min(b,SR*.49)],'bandpass',fs=SR,output='sos'),x,axis=0)
lp=lambda x,f,o=2:sosfilt(butter(o,f,'low',fs=SR,output='sos'),x,axis=0)
MAN={}
def save(car,name,x,loop=None,**kw):
    d=f'{OUT}/{car}'; os.makedirs(d,exist_ok=True); x=np.asarray(x); st=x.ndim>1; body=x
    if loop: pad=int(.12*SR); reps=np.concatenate([x]*(2+int(2*pad/len(x))),0); body=np.concatenate([x[-pad:] if len(x)>=pad else reps[-pad:],x,reps[:2*pad]],0)
    raw=(np.clip(body,-.99,.99)*32767).astype('<i2').tobytes(); subprocess.run(['ffmpeg','-y','-loglevel','error','-f','s16le','-ar',str(SR),'-ac','2' if st else '1','-i','-','-c:a','libmp3lame','-q:a','4' if st else '5','-map_metadata','-1',f'{d}/{name}.mp3'],input=raw,check=True)
    e=dict(file=f'{name}.mp3',n=len(body),**kw); 
    if loop: e.update(rpm=round(loop[0],4),at=pad,len=len(x))
    MAN[car][name]=e; return e
# ------------------------------------------------------------------ the layers
def exhaust(car):
    v=car=='mustang'; idle=700 if v else 750; cold=1200 if v else 1700; P=dict
    L=[P(n='idle_a',r=idle,s='idle',pe=.98,T=760,va=.13,cy=17),P(n='idle_b',r=idle,s='idle',pe=.98,T=760,va=.13,cy=23),P(n='cold_a',r=cold,s='cold',pe=2.7,T=900,va=.14,cy=29),P(n='cold_b',r=cold,s='cold',pe=2.7,T=900,va=.14,cy=37)]
    for r in (1000,1400,1900,2600,3400,4300,5400,6600,7400): L.append(P(n=f'on_{r}',r=r,s='on',pe=1.9+r/3400,T=900+r/28,va=.055 if r>2000 else .08,cy=None))
    for r in (1000,1700,2600,3800,5200,6800): L.append(P(n=f'off_{r}',r=r,s='off',pe=.62+r/26000,T=820,va=.30 if r>1500 else .2,cy=None))
    for i,b in enumerate(L):
        cyc=b['cy'] or cycles(b['r']); r,x=exh(car,b['r'],cyc,b['pe'],b['T'],b['va'],i+3+(0 if v else 40),nz={'idle':.8,'cold':1.5,'on':1.,'off':1.2}[b['s']],st=1.15 if v else .9)
        raw=float(np.sqrt((x**2).mean())); x=shape(x,car,r); 
        if v and b['s'] in('on','idle','cold'): x=signature(x,r,cyc)
        if b['s']=='off': x=ring(x,lambda f:np.interp(np.log2(np.maximum(f,20)),np.log2([60,250,900,3000,9000]),[1,2,0,-5,-9]))
        x=align(soft(x),car,cyc); x=norm(x); save(car,b['n'],x,(r,),layer='exhaust',state=b['s'],source='modelled',cyc=cyc)
        print(car,b['n'],round(r,1),round(len(x)/SR,2),'s raw',round(raw,2),'oct',[round(float(q)) for q in bands(x)],flush=True)
def burst(n,modes,rs):
    t=np.arange(n)/SR; return sum(a*np.sin(2*np.pi*f*t*(1+.004*rs.standard_normal())+rs.uniform(0,6.28))*np.exp(-t*d) for f,a,d in modes)
def mech(car):
    v=car=='mustang'; N=8 if v else 4; fo=[0,90,180,270,360,450,540,630] if v else [0,180,360,540]
    for r0 in (800,1600,3000,5000,7000):
        cyc=cycles(r0,2.4); r,n=exact(r0,cyc); x=np.zeros(n); rs=np.random.default_rng(r0+(0 if v else 1)); cy=n/cyc; hi=r/7000
        def put(deg,y,g): i=int(round(deg/720*cy))%n; k=min(len(y),n); idx=(i+np.arange(k))%n; np.add.at(x,idx,y[:k]*g)
        for c in range(cyc):
            for i,f in enumerate(fo):
                for off,g in ((248 if v else 243,.55),(372,.7),(255,.4),(380,.5)): put(c*720+f+off+rs.normal(0,1.2),burst(int(.018*SR),[(1900 if v else 1450,.5,420),(3350 if v else 2650,.6,520),(5200,.3,700)],rs),g*rs.uniform(.7,1.25)*(.5+.9*hi))
                put(c*720+f-(70 if v else 62)+rs.normal(0,.6),burst(int(.010*SR),[(4300 if v else 3900,.8,900),(7100,.6,1300),(9800,.3,1600)],rs),rs.uniform(.6,1.1)*(1.0 if v else 1.35)*(1-.6*hi))
                if not v: put(c*720+f+20,burst(int(.03*SR),[(620,.7,190),(1120,.5,260)],rs),rs.uniform(.25,.8)*.8*(1-.5*hi))
        t=np.arange(n)/n; tw=lambda o,a: a*np.sin(2*np.pi*round(o*2*cyc)*t+rs.uniform(0,6.28)); x+=tw(21 if v else 24,.05+.10*hi)+tw(42 if v else 48,.03+.06*hi)+tw(33.5,.02+.03*hi)+tw(9 if v else 7.5,.04)
        nn=rs.standard_normal(n); x+=ring(nn,lambda f:-20*np.abs(np.log2(np.maximum(f,20)/(900+1500*hi)))*.55)*(.05+.10*hi); x=ring(x,lambda f:np.where(f<180,-24*np.log2(180/np.maximum(f,1)),0)); save(car,f'mech_{r0}',norm(align(x,car,cyc),.09),(r,),layer='mech',state='any',source='modelled',cyc=cyc)
def intake(car):
    v=car=='mustang'; N=8 if v else 4; fo=[0,90,180,270,360,450,540,630] if v else [0,180,360,540]; H=[(92,1,9),(236,.8,14),(410,.55,22),(780,.3,40)] if v else [(118,1,11),(290,.9,18),(560,.6,30),(980,.35,55)]
    for r0 in (1000,2000,3500,5200,7000):
        cyc=cycles(r0,2.4); r,n=exact(r0,cyc); rs=np.random.default_rng(r0+7); th=np.arange(n)/n*720*cyc; u=np.zeros(n)
        for i,f in enumerate(fo):
            l=(th-f-352)%720; u+=np.where(l<236,np.sin(np.pi*np.clip(l,0,236)/236)**1.7*(1-.35*np.sin(np.pi*np.clip(l,0,236)/118)),0)*(1+.04*rs.standard_normal())
        u=np.gradient(u)*n; F=np.fft.rfft(u); f=np.fft.rfftfreq(n,1/SR); G=sum(a*(q*30)**.5/(1j*(f-q)/(q*.10+w)+1) for q,a,w in H); x=np.fft.irfft(F*G,n); x/=np.sqrt((x**2).mean()); fl=np.clip(np.interp(th%180 if v else th%180,[0,60,120,180],[.5,1,.8,.5]),0,1)
        nn=rs.standard_normal(n); nn=ring(nn,lambda f:-9*np.abs(np.log2(np.maximum(f,20)/(1100+r0*.14)))); nn/=np.sqrt((nn**2).mean()); x=x+nn*fl*(.16+.34*r0/7000); x=ring(x,lambda f:np.interp(np.log2(np.maximum(f,20)),np.log2([30,60,300,1500,6000]),[-18,0,0,-7,-22])); save(car,f'intake_{r0}',norm(align(soft(x,1.8),car,cyc),.10),(r,),layer='intake',state='on',source='modelled',cyc=cyc)
def cabin(car):
    """what reaches the seats. Mustang, 1,900 to 4,700 rpm: engine orders at the levels measured in Ian's clip. Everywhere else, and the whole BRZ: the exhaust model through the same car-to-ear curve"""
    v=car=='mustang'; q=np.arange(.5,20.5,.5); ph=np.random.default_rng(4).uniform(0,6.28,len(q)); fire=4 if v else 2; ph[int(fire*2-1)]=0
    def model(c,r0,pe):
        cyc=cycles(r0); r,x=exh(c,r0,cyc,pe,1000,.05,5); F=np.abs(np.fft.rfft(x.mean(1)))/len(x)*2; return r,20*np.log10(np.array([F[int(round(o*2*cyc))-1:int(round(o*2*cyc))+2].max() for o in q])+1e-9)
    f,d=[],[]
    for k in M['bands']:
        r,a=model('mustang',int(k),2.2+int(k)/4000); real=np.array([z[0] for z in M['bands'][k]]); f+=list(q[:32]*r/60); d+=list(real-a[:32])
    f,d=np.array(f),np.array(d); T=lambda g:float(np.average(d,weights=np.exp(-((np.log2(f/g))/.33)**2)))
    grid=np.geomspace(25,1250,40); tv=np.array([T(g) for g in grid]); 
    for r0 in ((700,1200,1900,2700,3500,4300,4700,5600,6600,7400) if v else (750,1200,1700,2400,3200,4200,5200,6300,7400)):
        meas=v and str(r0) in M['bands']; pe=.98 if r0<=750 else 2.2+r0/4000; r,a=model(car,r0,pe); lev=a+np.interp(np.log(q*r/60),np.log(grid),tv)+np.where(q*r/60>1250,-9*np.log2(np.maximum(q*r/60,1)/1250),0)
        if meas: z=np.array([k[0] for k in M['bands'][str(r0)]]); nf=np.array([k[1] for k in M['bands'][str(r0)]]); lev[:32]=np.where(z-nf>1.5,z,np.minimum(z,lev[:32]))
        cyc=cycles(r0,2.6); r,n=exact(r0,cyc); t=np.arange(n)/n; x=np.zeros(n); rs=np.random.default_rng(r0)
        for o,l,p in zip(q,lev,ph):
            am=1+.22*sum(rs.normal()*np.cos(2*np.pi*k*t+rs.uniform(0,6.28)) for k in range(1,7))/2.4; x+=10**(l/20)*am*np.sin(2*np.pi*round(o*2*cyc)*t+p)
        rm=np.sqrt((x**2).mean()); nn=ring(rs.standard_normal(n),lambda f:np.interp(np.log2(np.maximum(f,20)),np.log2([25,70,160,500,2000,8000]),[-20,0,-3,-14,-28,-46])); x+=nn/np.sqrt((nn**2).mean())*rm*.16; save(car,f'cabin_{r0}',norm(x,.13),(r,),layer='cabin',state='any',source='measured' if meas else 'modelled',cyc=cyc); print(car,'cabin',r0,'measured' if meas else 'model',flush=True)
def smoothstep(t): t=np.clip(t,0,1); return t*t*(3-2*t)
START={ # seconds: crank from, fires at, flare peak (rpm, when), settles to by. Mustang turns over quicker and catches sooner
 'mustang':dict(cold=dict(crank=.72,rpm=215,peak=1820,tp=.42,to=1230,ts=2.6),warm=dict(crank=.48,rpm=230,peak=1620,tp=.34,to=720,ts=2.4)),
 'brz':dict(cold=dict(crank=.94,rpm=245,peak=2080,tp=.50,to=1720,ts=2.2),warm=dict(crank=.62,rpm=260,peak=1700,tp=.40,to=780,ts=2.6))}
def curve(k,T=None):
    """engine speed through a start. The web page runs the same curve, so needle, pistons, vapour and sound agree"""
    t=np.arange(0,T or k['crank']+k['ts']+.6,1/1500); r=np.zeros_like(t); c=k['crank']; a=t<c; r[a]=k['rpm']*(1-np.exp(-t[a]*14)); u=t[~a]-c; up=smoothstep(u/k['tp']); r1=k['rpm']+(k['peak']-k['rpm'])*up; r2=k['to']+(k['peak']-k['to'])*np.exp(-np.maximum(0,u-k['tp'])*2.1); r[~a]=np.where(u<k['tp'],r1,r2); return t,r
def follow(x,k,kind,v):
    """rides the level the way the real event goes: a cough and a bark as it catches, then down to the idle it settles at"""
    from loud import K
    x=x/np.abs(x).max()*.6; n=len(x); t=np.arange(n)/SR; u=t-k['crank']; tail=-14.5 if kind=='cold' else -18.5; pk=-7.0 if v else -8.5; sz=k['tp']*.8
    env=np.where(u<0,-30,np.where(u<.05,-13.5,np.where(u<sz,-13.5+(pk+13.5)*np.clip((u-.05)/(sz-.05),0,1)**.7,tail+(pk-tail)*np.exp(-np.maximum(0,u-sz)*2.6))))
    p=(K(x)**2).sum(1); w=int(.09*SR); L=10*np.log10(fftconvolve(p,np.ones(w)/w,'same').clip(1e-9)); lim=np.where(u<0,2,26); g=np.clip(env-L,-16,lim); w=int(.05*SR); g=fftconvolve(np.pad(g,w,mode='edge'),np.hanning(2*w+1)/w,'same')[w:-w][:n]; x=x*10**(g/20)[:,None]; return np.tanh(x/.95)*.95
def oneshots(car):
    v=car=='mustang'; comp=4 if v else 2
    for kind in('cold','warm'):
        k=START[car][kind]; t,r=curve(k); rr=r.copy(); a=t<k['crank']; tr_t=np.arange(0,t[-1],64/96000); R=np.interp(tr_t,t,r); u=tr_t-k['crank']; pe=np.where(u<0,.50,np.where(u<.09,3.0,np.where(u<k['tp']+.12,4.4 if kind=='cold' else 3.7,(2.7 if kind=='cold' else 1.0)+(1.7)*np.exp(-np.maximum(0,u-k['tp']-.12)*3.4))))
        _,x=exh(car,1000,41,1,760 if kind=='cold' else 900,.16,21,nz=2.0 if kind=='cold' else 1.2,st=1.2 if v else 1.0,traj=np.stack([np.maximum(R,30),pe],1)); 
        d=np.clip((target(car,1500)-bands(x))*.7,-9,9); d-=d.mean(); x=ring(np.concatenate([x,np.zeros((SR//4,2))]),lambda f:np.interp(np.log2(np.maximum(f,20)),np.log2(OCT),d)+np.where(f<26,-40,0))[:len(x)]; i=int(k['crank']*SR); x[:i]*=.55; x=follow(soft(x,3.0),k,kind,v); x=x/max(np.abs(x).max()/.86,1e-9) if np.abs(x).max()>.86 else x; f=int(.25*SR); x[-f:]*=np.cos(np.linspace(0,np.pi/2,f))[:,None]; save(car,f'start_{kind}',x,layer='exhaust',state='start_'+kind,source='modelled',crank=k['crank'],end=round(len(x)/SR,3))
        # the starter motor: a small geared motor that labours on every compression
        n=len(x); tt=np.arange(n)/SR; rp=np.interp(tt,t,r); ang=np.cumsum(rp/60)/SR; load=np.cos(2*np.pi*ang*comp/2*1.0*2/2); rate=rp*(1-.16*load*(rp<400)); mesh=np.cumsum(np.minimum(rate,330)/60*(132 if v else 119))/SR; env=smoothstep(tt/.03)*(1-smoothstep((tt-k['crank']-.16)/.10)); rs=np.random.default_rng(3)
        w=sum(g*np.sin(2*np.pi*m*mesh+p) for m,g,p in((1,.9,0),(2,.55,1),(3,.30,2),(.355,.5,.4),(4,.14,.3),(.71,.22,1.1))); w=np.tanh(w*(1.0+.45*load))*env*(.75+.35*np.maximum(0,load)); w+=bp(rs.standard_normal(n),700,3800)*env*.10*(1+.8*load)
        c=burst(int(.12*SR),[(310,1.2,60),(840,.8,95),(2300,.6,210),(4100,.4,300)],rs)*.9; y=np.zeros(n); y+=w*.55; y[:len(c)]+=c; d2=int((k['crank']+.17)*SR); y[d2:d2+len(c)]+=c[:max(0,min(len(c),n-d2))]*.35; thump=np.where(tt<k['crank'],np.maximum(0,-load)**3,0)*np.sin(2*np.pi*58*tt)*.5*env; y+=thump; save(car,f'starter_{kind}',lp(y,6500)/np.abs(y).max()*.8,layer='mech',state='start_'+kind,source='modelled')
    # shutdown: fuel off, the last turns are pure compression, then a small rock back
    t=np.arange(0,1.5,64/96000); idle=700 if v else 750; J=(2.5 if v else 3.1); R=np.maximum(0,idle*(1-t/(.78 if v else .60))**1.0); R=np.where(t<(.78 if v else .60),R,0); _,x=exh(car,1000,41,1,760,.1,33,nz=.8,st=1,traj=np.stack([np.maximum(R,2),np.where(t<.03,.95,.46)],1)); x=x*np.interp(np.arange(len(x))/SR,[0,.05,.5,.8,1.0],[1,.9,.75,.45,0])[:,None]; x=lp(x,1700); save(car,'stop',x/np.abs(x).max()*.6,layer='exhaust',state='stop',source='modelled')
    n=int(1.5*SR); y=np.zeros(n); rs=np.random.default_rng(9)
    for q,g in((.02,.35),(.52 if v else .42,.5),(.70 if v else .54,.8),(.80 if v else .62,.45)): b=burst(int(.16*SR),[(92 if v else 118,1.4,26),(240,.6,50),(1300,.3,160)],rs)*g; i=int(q*SR); y[i:i+len(b)]+=b
    save(car,'stop_mech',y/np.abs(y).max()*.55,layer='mech',state='stop',source='modelled')
    # button and electrics
    b=np.zeros(int(.35*SR)); 
    for q,modes,g in((0,[(1450,.9,260),(2900,.7,380),(5200,.4,600),(210,1.0,70)],1),(.075,[(1900,.7,320),(3600,.6,500),(160,.7,80)],.62)): z=burst(int(.12*SR),modes,rs)*g; i=int(q*SR); b[i:i+len(z)]+=z
    save(car,'button',b/np.abs(b).max()*.7,layer='ui',state='press',source='synthesised')
    n=int(1.5*SR); t=np.arange(n)/SR; e=smoothstep(t/.06)*(1-smoothstep((t-1.15)/.3)); f0=168 if v else 192; pump=sum(g*np.sin(2*np.pi*f0*m*(t+.01*np.exp(-t*9))) for m,g in((1,.6),(2,.5),(3,.35),(5,.2),(8,.12)))*e*.5+bp(rs.standard_normal(n),900,5200)*e*.05
    for q,g in((.02,.8),(.055,.5),(.31,.4)): z=burst(int(.03*SR),[(2700,1,420),(4900,.7,700)],rs)*g; i=int(q*SR); pump[i:i+len(z)]+=z
    save(car,'electrics',pump/np.abs(pump).max()*.5,layer='mech',state='ignition',source='modelled')
if __name__=='__main__':
    for car in sys.argv[1:] or('mustang','brz'):
        MAN[car]={}; exhaust(car); mech(car); intake(car); cabin(car); oneshots(car)
        json.dump({'car':car,'rate':SR,'start':START[car],'sounds':MAN[car]},open(f'{OUT}/{car}/library.json','w'),separators=(',',':'))
