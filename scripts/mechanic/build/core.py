"""Everything inside the engine that both cars share: block, heads, crank train, valvetrain. Built from the same numbers the simulation uses."""
from kit import *
from shapely.geometry import Polygon
G=1.0   # head gasket
class Bank:
    def __init__(s,E,i):
        b=E.spec['banks'][i]; a=rad(b['axis']); s.i=i; s.id=b['id']; s.U=V(0,cos(a),sin(a)); s.V=V(0,abs(sin(a)),-np.sign(a)*cos(a)); s.F=np.column_stack([V(1,0,0),s.V,s.U,V(0,0,0)]); s.h=float(np.sign(np.linalg.det(s.F[:,:3]))); s.cyl=[c for c in E.cyl if c['bank']==i]; s.xs=[c['x'] for c in s.cyl]
    def P(s,x,v,u): return V(x,0,0)+s.V*v+s.U*u
    def D(s,x,v,u): return V(x,0,0)+s.V*v+s.U*u
    def w(s,m): return put(m,s.F)
class Eng:
    def __init__(s,name):
        s.name=name; S=s.spec=json.load(open(f'/home/claude/mech/spec_{name}.json')); s.v8=S['type'].startswith('90'); s.R=S['stroke']/2; s.L=S['rod']; s.dk=S['deck']; s.bore=S['bore']; s.ch=s.dk-s.L-s.R
        s.cyl=[dict(c,x=S['pins'][c['pin']]['x']+((1 if c['bank']==0 else -1)*S['bankOffset']/2 if s.v8 else 0)) for c in S['cyl']]; n=len(s.cyl); s.fire={c:i*720/n for i,c in enumerate(S['order'])}; s.B=[Bank(s,0),Bank(s,1)]; s.parts={}; s.meta={}; s.a1=-S['banks'][0]['axis']; s.valves()
    def add(s,name,m,mat,**k): assert not m.is_empty(),name; assert m.status()==Error.NoError,(name,m.status()); s.parts[name]=dict(m=m,mat=mat,**k); return m
    # ---------------------------------------------------------------- valve plane geometry, bank coordinates (v,u)
    def valves(s):
        S=s.spec; s.K={}; s.apex=S['bore']/2*tan(rad(S['valve']['in']['tilt'])); s.v0=-1.; s.u0=s.dk+G; f=S['follower']
        for k,sd in(('in',1),('ex',-1)):
            q=S['valve'][k]; t=rad(q['tilt']); a=V(sd*sin(t),cos(t)); c=V(q['v'],s.u0+s.apex-tan(t)*abs(q['v']-s.v0)+.4); T=c+a*q['len']; P=T+V(sd*f['len'],-q['lift']*.42); e1=nrm(T-P); e2=V(-e1[1],e1[0]); e2=e2 if e2[1]>0 else -e2; r0=P+e1*np.linalg.norm(T-P)/f['ratio']+e2*3.; C=r0+e2*(S['camBase']+f['roller']); d=T-P
            def psi(L,a=a,d=d):   # follower angle that puts the pad L further down along the valve axis
                w=0.
                for _ in range(12): R=np.array([[cos(w),-sin(w)],[sin(w),cos(w)]]); g=(R@d-d)@a+L; h=(np.array([[-sin(w),-cos(w)],[cos(w),-sin(w)]])@d)@a; w-=g/h
                return w
            s.K[k]=dict(side=sd,t=t,a=a,c=c,T=T,P=P,e1=e1,e2=e2,r0=r0,C=C,psi=psi,lut=[psi(q['lift']*i/64) for i in range(65)],q=q)
    def bump(s,x): u=1-x*x; return 0. if abs(x)>=1 else u*u*(1+.55*x*x)
    def lift(s,k,phi): c=s.spec['cam'][k]; return s.spec['valve'][k]['lift']*s.bump(phi/(c['dur']/2))
    def peak(s,n,k): c=s.spec['cam'][k]; o=(360-c['open']) if k=='in' else (180-c['open']); return (s.fire[n]+o+c['dur']/2)%720
    # ---------------------------------------------------------------- crank train
    def crank(s):
        S=s.spec; Rm,Rp=S['mainDia']/2,S['pinDia']/2; pins=S['pins']; v8=s.v8; hp=24.15 if v8 else 11.; web=12.9 if v8 else 8.; half=(50 if v8 else 28.25); cw=78 if v8 else 57.5; L=[]; hole=[]
        xs=[p['x'] for p in pins]; mains=[xs[0]+half]+[(a+b)/2 for a,b in zip(xs,xs[1:])]+[xs[-1]-half]; s.mains=mains
        for p in pins:
            a=rad(s.a1+p['phase']); d=V(0,cos(a),-sin(a)); o=d*s.R; X=V(1,0,0); L.append(cyl(X*(p['x']-hp)+o,X*(p['x']+hp)+o,Rp,None,48)); 
            for sg in(-1,1):
                x0,x1=sorted((p['x']+sg*hp,p['x']+sg*(hp+web))); c=.0; th=np.linspace(-1,1,17)*rad(58 if v8 else 50); q=V(0,-d[2],d[1]); arc=[(-d*cos(t)+q*sin(t))*cw for t in th]; body=M.hull(cyl(X*x0+o,X*x1+o,Rp+8 if v8 else Rp+4,None,40)+cyl(X*x0,X*x1,Rm+5,None,40)) if hasattr(M,'hull') else None; w=poly([(z[1],z[2]) for z in arc]+[(z[1],z[2]) for z in((q*(Rm+2)+d*6),(-q*(Rm+2)+d*6))],x0,x1); w=M.hull(w); L+= [body,w]
                m0=min(mains,key=lambda m:abs(m-(p['x']+sg*half))); hole.append(cyl(V(m0,0,0)-d*4,V(p['x'],0,0)+o+d*4,2.6,None,10))
        for i,m in enumerate(mains): w=(half-hp-web)+.3; a,b=m-w,m+w; a,b=(a-6,b) if i==len(mains)-1 else (a,b); L.append(cyl((a,0,0),(b,0,0),Rm,None,56))
        nose=mains[0]+12; s.nose=nose; tip=nose+(122 if v8 else 84); L+=[cyl((nose-3,0,0),(tip,0,0),19 if v8 else 18,None,40)]; rf=mains[-1]-18; L+=[cyl((rf-(16 if v8 else 24),0,0),(rf+3,0,0),46 if v8 else 42,None,56)]; s.rear=rf-(16 if v8 else 24)
        c=U(L)-U(hole+[cyl((s.rear-1,0,0),(s.rear+14,0,0),12,None,24),cyl((tip-34,0,0),(tip+1,0,0),6.5,None,18)]+[cyl((s.rear-1,31*cos(t),31*sin(t)),(s.rear+17,31*cos(t),31*sin(t)),4.5,None,12) for t in np.linspace(0,2*pi,8,endpoint=False)]); s.tip=tip; s.add('crank',c,'forged',move='crank')
        sh=[]; rb=[]
        for m in mains: w=(half-hp-web)-1.2; sh.append(ring((m-w,0,0),(m+w,0,0),Rm+2.3,Rm+.25,48)-cyl((m,0,0),(m,60,0),2.6,None,10))
        s.add('mainbearings',U(sh),'bearing')
    def rod(s):
        S=s.spec; v8=s.v8; rb=S['pinDia']/2; ro=rb+2.0; w=23.4 if v8 else 21.2; L=s.L; X=V(1,0,0); h=w/2; OB=ro+7.5
        big=cyl((-h,0,0),(h,0,0),OB,None,56)+U([cbox((-h+1.5,sg*(ro+1)-(0 if sg>0 else 12),-20),(h-1.5,sg*(ro+1)+(12 if sg>0 else 0),20),2) for sg in(-1,1)]); wr=S['wristDia']/2; small=cyl((-h+1,0,L),(h-1,0,L),wr+6.,None,44); bt=8.6 if v8 else 8.
        beam=M.hull(cbox((-bt/1.,-17,24),(bt/1.,17,30),1)+cbox((-bt*.86,-11.5,L-14),(bt*.86,11.5,L-8),1)); pk=M.hull(cbox((0,-9.5,46),(9,9.5,50),1)+cbox((0,-6,L-26),(8,6,L-22),1)); beam=beam-pk.translate((2.4,0,0))-pk.mirror((1,0,0)).translate((-2.4,0,0))
        r=U(big,small,beam)-cyl((-h-1,0,0),(h+1,0,0),ro,None,56)-cyl((-h-1,0,L),(h+1,0,L),wr+1.3,None,36)-cyl((0,0,L+wr),(0,0,L+30),1.8,None,10); tilt=0 if v8 else 45   # FA: the big end is split on the diagonal
        n=V(0,sin(rad(tilt)),cos(rad(tilt))); up=r.trim_by_plane(tuple(n),.05); dn=r.trim_by_plane(tuple(-n),.05); q=V(0,cos(rad(tilt)),-sin(rad(tilt))); B=[bolt(q*sg*(ro+6.2)-n*(20 if v8 else 16.2),-n,4.2,34 if v8 else 27,6.2,6 if v8 else 4.6) for sg in(-1,1)]
        s.add('rod',up,'forgedlight',inst='rod'); s.add('rodcap',dn-U(B),'forgedlight',inst='rod'); s.add('rodbolts',U(B),'steel',inst='rod'); s.add('rodbearing',ring((-h+1,0,0),(h-1,0,0),ro-.05,rb+.3,48),'bearing',inst='rod'); s.add('rodbush',ring((-h+1,0,L),(h-1,0,L),wr+1.25,wr+.08,36),'bronze',inst='rod')
    def piston(s):
        S=s.spec; v8=s.v8; R=S['bore']/2-.35; ch=s.ch; wr=S['wristDia']/2; sk=20.; top=ch
        g=[7.,1.2,4.2,1.2,3.0,2.0]; z=top; prof=[(0,-sk),(R-.25,-sk)]; ys=[]; 
        for i in(0,2,4): a=z-g[i]; b=a-g[i+1]; ys.append((a,b)); z=b
        for a,b in reversed(ys): prof+=[(R-.25,b),(R-4.4,b),(R-4.4,a),(R-.25,a)]
        prof+=[(R-.3,top-.6),(R-.9,top),(0,top)]; p=lathe(prof,(0,0,0),(0,0,1),96)
        if v8: dome=M.hull(cyl((0,0,top-1),(0,0,top+.2),R-7,None,64)+cbox((-26,-9,top),(26,7,top+5.6),1.5)); p=p+dome
        else: p=p-lathe([(0,top-1.6),(24,top-1.6),(27,top+1),(0,top+1)],(0,0,0),(0,0,1),64)
        inner=lathe([(0,-sk-1),(R-5.5,-sk-1),(R-6.5,top-22),(R-10,top-13),(R-18,top-8.6),(0,top-7.6)],(0,0,0),(0,0,1),64); boss=U([cyl((sg*13.0 if v8 else sg*12.0,0,0),(sg*(R-9),0,0),wr+6.5,None,36)+box((min(sg*13.,sg*(R-9)),-11,0),(max(sg*13.,sg*(R-9)),11,top-7)) for sg in(-1,1)])
        p=p-inner+(boss^lathe([(0,-sk),(R-2,-sk),(R-2,top-5),(0,top-5)],(0,0,0),(0,0,1),64)); side=U([box((sg*(R-9.8) if sg>0 else -R-2,-24,-sk-1),(R+2 if sg>0 else -(R-9.8),24,top-19)) for sg in(-1,1)]); p=p-side-cyl((-R-1,0,0),(R+1,0,0),wr+.05,None,36)
        rel=[]
        for k in('in','ex'):
            q=s.K[k]; c0=V(0,q['c'][0],q['c'][1]-s.dk+top); a=V(0,*q['a'])
            for sx in(-1,1): o=c0+V(sx*q['q']['x'],0,0)-a*(5.2 if k=='in' else 4.4); rel.append(cyl(o,o+a*30,q['q']['d']/2+1.6,None,40))
        p=p-U(rel); s.add('piston',p,'piston',inst='piston'); rg=[]
        for j,(a,b) in enumerate(ys): rg.append(lathe([(R-4.2,b+.06),(R+.3,b+.06),(R+.3,a-.06),(R-4.2,a-.06)],(0,0,0),(0,0,1),96)-box((-.35,0,b-1),(.35,R+4,a+1)))
        s.add('rings',U(rg),'steel',inst='piston'); s.add('wristpin',ring((-(R-9.5),0,0),(R-9.5,0,0),wr,wr-4.2,36),'steel',inst='piston'); s.meta['pistonTop']=top
    # ---------------------------------------------------------------- valvetrain, each part in its own frame
    def valvetrain(s):
        S=s.spec; hs=36.; f=S['follower']
        for k in('in','ex'):
            q=S['valve'][k]; r=q['d']/2; st=q['stem']/2; ln=q['len']; p=[(0,0),(r-.6,0),(r,.5),(r,1.5),(r-2.4,3.9),(r*.62,6.2),(st+3.2,11),(st+.6,18),(st,25),(st,ln-7),(st-.7,ln-6.4),(st-.7,ln-5.2),(st,ln-4.6),(st,ln-.4),(st-.4,ln),(0,ln)]; v=lathe(p,(0,0,0),(0,0,1),40)
            if s.v8 and k=='ex': v=v-lathe([(0,14),(1.4,14),(1.4,ln-34),(0,ln-34)],(0,0,0),(0,0,1),16)   # sodium-filled exhaust valve
            s.add(f'valve_{k}',v,'valve' if k=='in' else 'valvex',inst=f'valve_{k}'); s1=ln-7; s0=s1-hs; s.K[k]['s0']=s0; s.K[k]['hs']=hs
        s.add('retainer',lathe([(2.6,-1),(5.4,-1),(5.6,1.2),(13.2,1.2),(13.2,3.2),(8.6,3.4),(7.4,6),(2.6,6)],(0,0,0),(0,0,1),36),'steel',inst='retainer'); s.add('spring',helix((0,0,0),(0,0,hs),10.6,1.75,6.4,8,14),'spring',inst='spring')
        # roller finger follower: x' toward the valve, y' away from the head, z' along the cam. pivot at the origin
        q=s.K['in']; dl=float(np.linalg.norm(q['T']-q['P'])); rr=f['roller']; rx=dl/f['ratio']; pl=[(-7,-2),(-6,4),(rx-rr*.8,8.2),(rx+rr*.8,8.2),(dl+4,3.2),(dl+5,0),(dl-3,-.2),(rx+rr,-3.8),(rx-rr,-4.4),(5,-4)]
        side=CS([pl[::-1]]).extrude(2.4) ; side=side if side.volume()>0 else CS([pl]).extrude(2.4); b=U(side.translate((0,0,4.8)),side.translate((0,0,-7.2)),box((dl-5,-.0,-5),(dl+4,2.6,5)),lathe([(0,-1.),(5.6,-1.),(6.6,1.5),(5.6,4.6),(0,4.6)],(0,0,0),(0,1,0),24)); b=b-M.sphere(4.1,24).translate((0,-1.6,0)); b=b-cyl((rx,3,-9),(rx,3,9),2.6,None,20)
        s.add('follower',b,'steel',inst='follower'); s.add('roller',ring((rx,3,-4.4),(rx,3,4.4),rr,3.4,36)+cyl((rx,3,-7.6),(rx,3,7.6),2.55,None,20),'steelbright',inst='follower'); s.add('lash',lathe([(0,-32),(5.6,-32),(5.9,-31.5),(5.9,-9),(5.2,-8.4),(3.9,-8),(3.9,-3.9),(3.3,-.6),(2,1.9),(0,2.5)],(0,-1.6,0),(0,1,0),28),'steel',inst='lash'); s.meta['rollerX']=rx
    def lobepoly(s,b,k,pk):
        q=s.K[k]; f=s.spec['follower']; pts=[]
        for i in range(0,720,2):
            phi=i-360.; w=q['psi'](s.lift(k,phi)); R=np.array([[cos(w),-sin(w)],[sin(w),cos(w)]]); rc=q['P']+R@(q['r0']-q['P'])-q['C']; g=b.h*rad(pk+phi)/2; pts.append((cos(g)*rc[0]-sin(g)*rc[1],sin(g)*rc[0]+cos(g)*rc[1]))
        pg=Polygon(pts).buffer(0).buffer(-f['roller'],quad_segs=24); s.lobemin=pg.area; return np.array(pg.exterior.coords)[:-1]
    def cams(s):
        S=s.spec; w=13.4; s.meta['cams']=[]
        for b in s.B:
            for k in('in','ex'):
                q=s.K[k]; xs=sorted(b.xs,reverse=True); half=S['pitch']/2; x1=xs[0]+half+(0 if s.v8 else 8); x0=xs[-1]-half; front=s.camfront; L=[cyl((x0-8,0,0),(front,0,0),11.2,None,36)]; J=[x0]+[(a+c)/2 for a,c in zip(xs,xs[1:])]+[x1]; b.J=J
                if not s.v8: J=[xs[-1]-half+4,(xs[0]+xs[1])/2,xs[0]+half+2]; b.J=J
                L+=[cyl((x-8.5,0,0),(x+8.5,0,0),13.4,None,40) for x in J]; bodies=U(L); lob=[]
                for c in b.cyl:
                    pl=s.lobepoly(b,k,s.peak(c['n'],k)); 
                    for sx in(-1,1): x=c['x']+sx*q['q']['x']; m=CS([pl.tolist()] if Polygon(pl).exterior.is_ccw else [pl[::-1].tolist()]).extrude(w); lob.append(m.transform(np.array([[0,0,1,x-w/2],[1,0,0,0],[0,1,0,0]],float)))
                m=U([bodies]+lob)-cyl((x0-9,0,0),(front+1,0,0),5.6,None,20); FF=b.F.copy(); FF[:,3]=0; s.add(f'cam_{k}_{b.id}',put(m,FF),'camsteel',move=f'cam_{k}_{b.id}'); C=b.P(0,*q['C']); s.meta['cams'].append(dict(id=f'cam_{k}_{b.id}',kind=k,bank=b.i,c=[round(float(v),4) for v in C]))
