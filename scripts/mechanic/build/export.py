"""Writes the two model files and the data file for one engine."""
import sys,json,os; from chassis import *; import cars,pose
n=sys.argv[1]; OUT='out'; os.makedirs(OUT,exist_ok=True); s=Eng(n); getattr(cars,n)(s); chassis(s,DM if n=='mustang' else DB); v8=s.v8
ck=lambda v: [round(float(q),3) for q in v]; pl=lambda P,d=1: [[round(float(q),d) for q in p] for p in P]
def thin(P,e=.6):
    P=np.asarray(P,float)
    def rec(a,b):
        if b<=a+1: return [a]
        ab=P[b]-P[a]; L=np.linalg.norm(ab); d=np.linalg.norm(np.cross(P[a+1:b]-P[a],ab/L),axis=1) if L>1e-6 else np.linalg.norm(P[a+1:b]-P[a],axis=1); i=int(d.argmax())
        return [a] if d[i]<e else rec(a,a+1+i)+rec(a+1+i,b)
    return P[rec(0,len(P)-1)+[len(P)-1]]
q_=s.parts['startergear']; q_['m']=q_['m'].translate((0,-float(s.meta['starter'][0]),-float(s.meta['starter'][1])))   # turns about its own shaft
# fluids as solids, so a section can show them filling the passages
s.add('gas_chamber',s.gas0,'gas',inst='gas')
for b in s.B: s.add(f'water_block_{b.id}',b.w(b.jacket),'water'); s.add(f'water_head_{b.id}',b.w(b.hjacket),'water')
_ms=[c['x'] for c in s.cyl]
s.add('oil_gallery',U([cyl((s.X0+1,gy,gz),(s.X1-1,gy,gz),6.4 if v8 else 5.4,None,18) for gy,gz in s.gal]),'oilfill')
# ---- where each part goes in the exploded view: [x, y, z, along its own cylinder bank, across the bank toward the intake], and which step it moves in
X8=dict(enginecover=(0,560,0,0,0,0),cai_box=(330,300,-240,0,0,1),cai_window=(330,420,-240,0,0,1),cai_filter=(300,300,-160,0,0,1),cai_filtercaps=(300,300,-160,0,0,1),cai_tube=(250,300,0,0,0,1),throttle=(190,300,0,0,0,2),throttleplate=(190,300,0,0,0,2),intake=(0,300,0,0,0,2),rail_port=(0,235,0,0,0,3),inj_port=(0,215,0,0,0,3),hpfp=(-160,90,-200,0,0,3),coil=(0,0,0,760,0,3),cover=(0,0,0,690,0,4),sparkplug=(0,0,0,650,0,4),
 belt_main=(560,0,0,0,0,3),belt_ac=(590,0,0,0,0,3),damper=(500,0,0,0,0,4),damperbolt=(640,0,0,0,0,4),pulley=(470,0,0,0,0,4),waterpump=(400,60,0,0,0,4),wp_impeller=(430,60,0,0,0,4),alternator=(280,0,-330,0,0,4),alt_rotor=(420,0,-330,0,0,4),alt_stator=(330,0,-330,0,0,4),alt_windings=(330,0,-330,0,0,4),compressor=(280,0,330,0,0,4),thermostat=(230,160,0,0,0,4),frontcover=(330,0,0,0,0,5),seal_front=(420,0,0,0,0,5),
 guides_timing=(210,0,0,0,0,6),tensioners=(210,0,0,0,0,6),chains=(150,0,0,0,0,6),cranksprocket=(130,-330,0,0,0,6),oilpump_inner=(150,-330,0,0,0,6),oilpump_outer=(190,-330,0,0,0,6),oilpump_body=(230,-330,0,0,0,6),phaser=(110,0,0,590,0,6),
 camcaps=(0,0,0,640,0,7),cam=(0,0,0,590,0,7),follower=(0,0,0,545,0,8),roller=(0,0,0,545,0,8),lash=(0,0,0,515,0,8),retainer=(0,0,0,535,0,8),spring=(0,0,0,500,0,8),head=(0,0,0,400,0,9),guides=(0,0,0,400,0,9),seats=(0,0,0,400,0,9),capscrews=(0,0,0,690,0,7),headbolts=(0,0,0,460,0,9),inj_direct=(0,0,0,400,110,9),rail_direct=(0,330,0,0,0,9),valve_in=(0,0,0,300,0,9),valve_ex=(0,0,0,300,0,9),gasket=(0,0,0,270,0,9),headers=(0,-60,0,0,-300,3),cat=(-160,-110,0,0,-300,3),catbrick=(-300,-150,0,0,-300,3),
 piston=(0,0,0,255,0,10),rings=(0,0,0,255,0,10),wristpin=(0,0,0,255,0,10),rod=(0,0,0,165,0,10),rodbush=(0,0,0,165,0,10),rodbearing=(0,0,0,165,0,10),rodcap=(0,0,0,120,0,10),rodbolts=(0,0,0,105,0,10),oilpan=(0,-820,0,0,0,5),pickup=(0,-680,0,0,0,6),windage=(0,-600,0,0,0,6),capbolts=(0,-520,0,0,0,11),maincaps=(0,-430,0,0,0,11),mainbearings=(0,-250,0,0,0,11),crank=(0,-330,0,0,0,11),flexplate=(-220,-330,0,0,0,11),oilfilter=(0,-190,-230,0,0,4),filtermedia=(0,-190,-230,0,0,4),filterhousing=(0,-80,-130,0,0,4),starter=(-180,-60,220,0,0,4),startergear=(-240,-60,220,0,0,4),block=(0,0,0,0,0,12),block_R=(0,0,0,0,0,12),liners=(0,0,0,0,0,12))
XB=dict(X8,enginecover=(0,420,0,0,0,0),cai_box=(300,210,-160,0,0,1),cai_window=(0,0,0,0,0,1),cai_filter=(300,330,-160,0,0,1),cai_filtercaps=(300,330,-160,0,0,1),cai_tube=(230,260,-40,0,0,1),throttle=(150,260,0,0,0,2),throttleplate=(150,260,0,0,0,2),intake=(0,260,0,0,0,2),rail_port=(0,170,0,0,0,3),inj_port=(0,130,0,0,0,3),rail_direct=(0,250,0,0,0,9),coil=(0,0,0,900,0,3),cover=(0,0,0,830,0,4),sparkplug=(0,0,0,790,0,4),camcaps=(0,0,0,790,0,7),capscrews=(0,0,0,830,0,7),cam=(0,0,0,745,0,7),phaser=(110,0,0,745,0,6),follower=(0,0,0,705,0,8),roller=(0,0,0,705,0,8),lash=(0,0,0,680,0,8),retainer=(0,0,0,695,0,8),spring=(0,0,0,665,0,8),head=(0,0,0,560,0,9),guides=(0,0,0,560,0,9),seats=(0,0,0,560,0,9),headbolts=(0,0,0,620,0,9),inj_direct=(0,0,0,560,100,9),valve_in=(0,0,0,470,0,9),valve_ex=(0,0,0,470,0,9),gasket=(0,0,0,440,0,9),piston=(0,0,0,430,0,10),rings=(0,0,0,430,0,10),wristpin=(0,0,0,430,0,10),rod=(0,0,0,350,0,10),rodbush=(0,0,0,350,0,10),rodbearing=(0,0,0,350,0,10),rodcap=(0,0,0,310,0,10),rodbolts=(0,0,0,295,0,10),
 headers=(0,-330,0,0,0,3),cat=(-120,-360,0,0,0,3),catbrick=(-300,-360,0,0,0,3),oilpan=(0,-420,0,0,0,5),pickup=(0,-300,0,0,0,6),crank=(0,0,0,0,0,12),mainbearings=(0,0,0,0,0,12),maincaps=(0,-160,0,0,0,11),capbolts=(0,-230,0,0,0,11),block=(0,0,0,170,0,11),liners=(0,0,0,170,0,11),flywheel=(-200,0,0,0,0,10),clutchdisc=(-280,0,0,0,0,10),clutchcover=(-370,0,0,0,0,10),cranksprocket=(120,0,0,0,0,6),oilpump_inner=(150,0,0,0,0,6),oilpump_outer=(190,0,0,0,0,6),oilpump_body=(230,0,0,0,0,6),alternator=(140,220,200,0,0,4),alt_rotor=(260,220,200,0,0,4),alt_stator=(190,220,200,0,0,4),alt_windings=(190,220,200,0,0,4),compressor=(140,220,-200,0,0,4),waterpump=(360,-60,-60,0,0,4),wp_impeller=(390,-60,-60,0,0,4),thermostat=(230,60,-160,0,0,4),oilfilter=(120,220,-160,0,0,4),filtermedia=(120,300,-160,0,0,4),filterhousing=(120,120,-160,0,0,4),oilcap=(120,260,-220,0,0,4),starter=(-220,170,160,0,0,4),startergear=(-300,170,160,0,0,4))
for q in(X8,XB): q.update(water_block=q['block'],water_head=q['head'],oil_gallery=q['block'],gas_chamber=(0,0,0,0,0,12),linkA=(150,0,0,0,0,6),linkB=(150,0,0,0,0,6))
XT={k:((v[0]*1.35 if v[0]>=130 and 3<=v[5]<=6 else v[0]),*v[1:]) for k,v in (X8 if v8 else XB).items()}
def xp(k):
    b=k[:-2] if k[-2:] in('_R','_L') else k
    for q in(k,b,b.split('_')[0]):
        if q in XT: return list(XT[q])
    print('no explode',k); return [0,0,0,0,0,12]
crease=dict(spring=60)
def pack(parts,path):
    L=[]; t=0
    for k,p in parts.items():
        VV,NN,FF=tris(p['m'],38.); t+=len(FF); L.append((k,VV,NN,FF))
    write_glb(path,L); return t
meta=dict(id=n,spec=s.spec,origin=s.meta['origin'],bounds=[],parts={},car={})
for k,p in s.parts.items(): bb=p['m'].bounding_box(); meta['parts'][k]=dict(mat=p['mat'],x=xp(k),c=ck([(bb[i]+bb[i+3])/2 for i in range(3)]),r=round(float(np.linalg.norm(np.array(bb[3:])-bb[:3])/2),1),**({'inst':1} if p.get('inst') else {}),**({'move':p['move']} if p.get('move') else {}),**({'spin':p['spin']} if p.get('spin') else {}))
for k,p in s.car.items(): bb=p['m'].bounding_box(); meta['car'][k]=dict(mat=p['mat'],c=ck([(bb[i]+bb[i+3])/2 for i in range(3)]),r=round(float(np.linalg.norm(np.array(bb[3:])-bb[:3])/2),1),**({'move':p['move']} if p.get('move') else {}),**({'axis':ck(p['axis'])} if p.get('axis') else {}),**({'at':p['at']} if p.get('at') else {}))
tE=pack(s.parts,f'{OUT}/{n}-raw.glb'); tC=pack(s.car,f'{OUT}/{n}-car-raw.glb')
meta['banks']=[dict(id=b.id,h=int(b.h),U=ck(b.U),V=ck(b.V),xs=ck(b.xs)) for b in s.B]; meta['deck']=float(s.u0); meta['rear']=float(s.rear); meta['x']=[float(s.X0),float(s.X1)]; meta['xf']=float(s.xf); meta['camfront']=s.camfront
meta['K']={k:dict(C=ck(q['C']),T=ck(q['T']),P=ck(q['P']),e1=ck(q['e1']),e2=ck(q['e2']),r0=ck(q['r0']),a=ck(q['a']),c=ck(q['c']),s0=float(q['s0']),hs=float(q['hs']),x=q['q']['x'],lift=q['q']['lift'],lut=[round(float(v),6) for v in q['lut']]) for k,q in s.K.items()}
meta['pistonTop']=float(s.meta['pistonTop'])
for q in('cams','plugs','chains','belts','pulleys','spin_alt','spin_wp','throttle','inj_direct','inj_port','starter','oilpump','drive'): meta[q]=s.meta[q]
P=s.path; F={}; J=lambda *a: np.vstack([np.asarray(q,float).reshape(-1,3) for q in a]); port=lambda b,k,i,j: np.asarray(s.flow[b.i][k][i][j])
rn=[]; ex=[]
for b in s.B:
    for i,c in enumerate(b.cyl):
        run=np.asarray(P['runners'][c['n']])[::-1]; hp=[port(b,'in',i,j) for j in(0,1)]
        for j in(0,1):
            q=hp[j]; q=q if np.linalg.norm(q[0]-run[-1])<np.linalg.norm(q[-1]-run[-1]) else q[::-1]; rn.append(dict(cyl=c['n'],pts=pl(thin(J(run,q)))))
        er=np.asarray(P['exhaust'][c['n']])
        for j in(0,1):
            q=port(b,'ex',i,j); q=q if np.linalg.norm(q[-1]-er[0])<np.linalg.norm(q[0]-er[0]) else q[::-1]; ex.append(dict(cyl=c['n'],pts=pl(thin(J(q,er)))))
f0,f1=P['filterair']; tb=np.asarray(P['caitube']); amb=[]
if v8:
    ax=nrm(f1-f0); u1=nrm(np.cross(ax,(0,1,0))); u2=np.cross(ax,u1)
    for i in range(10): t=2*pi*i/10; r=u1*cos(t)+u2*sin(t); m=f0+ax*(30+i%3*45); amb.append(pl([m+r*165+V(0,0,0),m+r*92,m+r*50,f0+ax*8,f0-ax*20,tb[-1]]))
else:
    for i in range(6): z=-200-i*24; amb.append(pl([(600,165,z),(545,175,z),(470,176,z),(455,222,z*.7-80),(440,232,-170),tb[-1]]))
main=J(tb[::-1],np.asarray(P['neck'])[::-1] if not v8 else np.asarray(P['neck'])[::-1],P['plenum'])
F['air']=[dict(id='filter',pts=p) for p in amb]+[dict(id='main',pts=pl(thin(main)),w=26)]+[dict(id='runner',**r) for r in rn]
F['exhaust']=[dict(id='port',**r) for r in ex]
for k in('R','L'):
    if f'cat_{k}' in P and f'cat_{k}' in s.parts: a,b_=P[f'cat_{k}']; F['exhaust'].append(dict(id='cat',pts=pl([a,a+nrm(b_-a)*150]),w=30))
for k,p in s.carflow['pipes'].items(): F['exhaust'].append(dict(id='pipe',car=1,pts=pl(thin(p)),w=18))
fu=[dict(id='feed',pts=pl(thin(s.carflow['fuelmain'])),car=1)]; hp=np.asarray(P['hpfp'])
for b in s.B:
    r=np.asarray(P[f'direct_{b.id}']); r=r if r[0][0]<r[-1][0] else r[::-1]; fu.append(dict(id='direct',pts=pl(J([hp,hp+(r[0]-hp)*.5+V(-20,40,0)] if b.id=='L' else [hp,V(s.X0+10,(260 if v8 else 200),0)],r)))); r2=np.asarray(P[f'port_{b.id}']); r2=r2 if r2[0][0]<r2[-1][0] else r2[::-1]; fu.append(dict(id='port',pts=pl(J([hp+V(-20,10,0)] if b.id=='L' else [hp+V(-20,10,0),V(s.X0,(300 if v8 else 240),0)],r2))))
F['fuel']=fu
# oil: pickup -> pump -> filter -> main gallery -> mains -> rods; gallery -> heads -> cams; back down to the pan
fa,fd=P['filter']; pk=np.asarray(P['pickup'])[::-1]; pump=[V(s.X1+8,-42,0),V(s.X1+8,-34,24),V(s.X1+8,0,42),V(s.X1+8,40,14)]; oil=[dict(id='pickup',pts=pl(thin(J(pk,pump)))),dict(id='filter',pts=pl([pump[-1],V(s.X1-4,30,-60 if v8 else -80),fa-fd*8,fa+fd*30,fa+fd*82,fa+fd*30,fa-fd*4]))]
ms=[m for m in s.mains] if hasattr(s,'mains') else np.linspace(s.X1-20,s.X0+20,5); pinx=sorted({round(float(c['x']),2) for c in s.cyl}); gl=s.gal
for gy,gz in gl: oil.append(dict(id='gallery',pts=pl([fa-fd*4,V(s.X1-6,gy,gz),V(s.X0+6,gy,gz)])))
for m in ms: gy,gz=gl[0]; oil.append(dict(id='main',pts=pl([V(m,gy,gz),V(m,nrm(V(0,gy,gz))[1]*34,nrm(V(0,gy,gz))[2]*34),V(m,0,0)])))
for b in s.B:
    gy,gz=gl[0] if v8 else gl[0 if b.U[2]>0 else 1]
    for k in('in','ex'): C=s.K[k]['C']; oil.append(dict(id='head',pts=pl([V(s.X1-14,gy,gz),b.P(s.X1-12,(1 if k=='in' else -1)*34,s.u0-6),b.P(b.xs[0]+52 if b.xs[0]>b.xs[-1] else b.xs[-1]+52,C[0],C[1]-30),b.P(max(b.xs)+44,C[0],C[1]),b.P(min(b.xs)-44,C[0],C[1])])))
    lo=-78; oil.append(dict(id='drain',pts=pl([b.P(min(b.xs)-50,lo,s.u0+90),b.P(min(b.xs)-50,lo,s.u0),b.P(min(b.xs)-50,lo*.95,100 if v8 else 110),V(min(b.xs)-20,(-110 if v8 else -112),30*np.sign(b.U[2]))])))
F['oil']=oil
wy,wz=s.meta['spin_wp']; pi_=V(s.X1+10,wy,wz); th_=np.asarray(P['thermostat']); co=[dict(id='cold',pts=pl(thin(J(s.carflow['cold'],[pi_]))),car=1),dict(id='hot',pts=pl(thin(J(th_[:1],s.carflow['hot']))),car=1),dict(id='bypass',pts=pl([th_[0],th_[0]*.5+pi_*.5+V(10,0,0),pi_]))]; bo2=s.spec['bore']/2+7.5
for b in s.B:
    xa,xb=max(b.xs)+s.spec['bore']/2+4,min(b.xs)-s.spec['bore']/2-4
    for sg in(-1,1): co.append(dict(id='block',pts=pl(thin([pi_,b.P(xa+6,sg*30,s.u0-60)]+[b.P(x,sg*(bo2 if abs(x-b.xs[int(np.argmin(abs(np.array(b.xs)-x)))])<30 else bo2*.72),s.u0-48) for x in np.linspace(xa,xb,20)],.3))))
    for i,x in enumerate(b.xs): co.append(dict(id='head',pts=pl([b.P(x,-bo2,s.u0-48),b.P(x+3,-bo2+4,s.u0-2),b.P(x+22,-44,s.u0+26),b.P(x+26,0,s.u0+34),b.P(x+22,44,s.u0+30),b.P(x+26,58,s.u0+46)])))
    co.append(dict(id='return',pts=pl([b.P(xb+30,58,s.u0+46),b.P(xa-14,58,s.u0+46),th_[0]])))
F['coolant']=co
F['electric']=[dict(id='starter' if i==2 else 'coils' if i>3 else 'charge' if i==1 else 'battery',pts=pl(thin(p)),car=1) for i,p in enumerate(s.carflow['elec'])]
c=s.carflow; F['power']=[dict(id='crank',pts=pl([V(s.X1,0,0),V(s.rear-20,0,0)])),dict(id='trans',car=1,pts=pl(J([V(s.rear-20,0,0)],c['trans'][1:]))),dict(id='shaft',car=1,pts=pl(J(c['trans'][-1:],c['prop'],c['axle'][:1])))]+[dict(id='axle',car=1,pts=pl([c['axle'][0],[c['axle'][1][0],c['axle'][1][1],c['axle'][1][2]*k]])) for k in(1,-1)]
meta['flow']=F
json.dump(meta,open(f'{OUT}/{n}.json','w'),separators=(',',':')); print(n,'engine tris',tE,'car tris',tC,'json',os.path.getsize(f'{OUT}/{n}.json')//1024,'KB'); print({k:len(v) for k,v in F.items()})
