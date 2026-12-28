"""Everything bolted to the outside, and the timing drive. Positions follow each car; shapes marked approximate in the accuracy report."""
from cast import *
from shapely.geometry import Point,LineString,MultiPoint
from shapely.ops import unary_union
def X2(pg,x0,x1): return U([M_ for M_ in [ _px(p,x0,x1) for p in (pg.geoms if hasattr(pg,'geoms') else [pg])]])
def _px(p,x0,x1): m=poly(np.array(p.exterior.coords)[:-1],x0,x1); return m-U([poly(np.array(h.coords)[:-1],x0-1,x1+1) for h in p.interiors]) if len(p.interiors) else m
rp=lambda z,p: p/(2*sin(pi/z))
def arc_between(A,B,side,R,d,t=.5):
    """circle that bows the straight run from sprocket A to B by d. side +1: guide pushes from inside the loop, -1: tensioner pushes from outside"""
    P,L,_=loop([A,B]); return None
def pulley(y,z,x0,x1,r,hub=12,groove=6,spokes=0):
    n=groove; w=x1-x0; prof=[(hub,x0),(r-5,x0),(r+1.5,x0+.5)]; g=(w-3)/n
    for i in range(n): a=x0+1.5+i*g; prof+=[(r,a+g*.1),(r-2.4,a+g*.5),(r,a+g*.9)]
    prof+=[(r+1.5,x1-.5),(r-5,x1),(r-6,x0+4),(hub+9,x0+4),(hub+9,x1-1),(hub,x1-1)]; m=lathe(prof,(0,0,0),(1,0,0),56)
    if spokes: m=m-U([cyl((x0-1,(r+hub)*.5*cos(t),(r+hub)*.5*sin(t)),(x1+1,(r+hub)*.5*cos(t),(r+hub)*.5*sin(t)),(r-hub)*.2,None,18) for t in np.linspace(0,2*pi,spokes,endpoint=False)])
    return at(m,y,z)
def gerotor(N=8,e=3.4,R0=36.,rt=8.2):
    T=[Point(R0*cos(2*pi*i/(N+1)),R0*sin(2*pi*i/(N+1))).buffer(rt,quad_segs=12) for i in range(N+1)]; cav=Point(0,0).buffer(R0+e*.9-.2,quad_segs=48); outer=cav.difference(unary_union(T)); from shapely import affinity as af
    inner=Point(0,0).buffer(R0+3,quad_segs=48)
    for k in range(0,360,2):
        t=2*pi*k/360; q=af.translate(af.rotate(unary_union(T),(t*N/(N+1)-0)*57.29578*1.,origin=(0,0)),e,0); inner=inner.difference(af.rotate(q,-t*57.29578,origin=(0,0)))
    inner=max(inner.geoms,key=lambda g:g.area) if hasattr(inner,'geoms') else inner; return inner.buffer(-.12),outer.buffer(.05)
def timing(s):
    S=s.spec; T=S['timing']; p=T['pitch']; rc,rm=rp(T['crankTeeth'],p),rp(T['camTeeth'],p); v8=s.v8; X1=s.X1; s.chains=[]; g=lambda z,x,w,b,ph=0: gear(z,rp(z,p),2.4,3.2,x-w/2,x+w/2,b,ph)
    x0=X1+1; pw=13; inner,outer=gerotor(); ecc=3.4; s.meta['oilpump']=dict(e=ecc,n=8); s.add('oilpump_inner',X2(inner,x0+2,x0+pw)-cyl((0,0,0),(999,0,0),(19.2 if v8 else 18.2),None,40),'steel',move='crank'); s.add('oilpump_outer',X2(Point(0,0).buffer(47.5,quad_segs=24).difference(outer),x0+2,x0+pw),'forgedlight',move='gerotor')
    s.add('oilpump_body',(ring((x0,0,0),(x0+pw+4,0,0),56,47.9+ecc,56)+cyl((x0-.4,0,0),(x0+1.7,0,0),56,None,56)+cyl((x0+pw+.4,0,0),(x0+pw+4,0,0),56,None,56)+cbox((x0,-86,-16),(x0+pw+4,-48,16),2))-cyl((x0-2,0,0),(x0+pw+9,0,0),21,None,40)-cyl((x0+4,-90,0),(x0+4,-44,0),7,None,20)-at(cyl((x0+1.6,0,0),(x0+pw+.5,0,0),47.9,None,48),ecc,0),'machined')
    xs=x0+pw+12; planes=[xs+14,xs]; L=[]                      # passenger chain in front, driver chain behind
    cr=[g(T['crankTeeth'],x,7.4,19.1 if v8 else 18.1) for x in planes]; s.add('cranksprocket',U(cr)+ring((x0+pw+5,0,0),(planes[0]+4,0,0),24,19.1 if v8 else 18.1,40),'steel',move='crank'); Cc=lambda k,b: s.B[b].P(0,*s.K[k]['C'])[1:]
    gd=[]; tn=[]
    for bi,b in enumerate(s.B):
        x=planes[bi]; ci,ce=Cc('in',bi),Cc('ex',bi); outz=np.sign(ce[1])
        if v8:
            # crank drives the exhaust cam; a short second chain carries the intake cam
            ring_=[(0,0,rc,1),(ce[0],ce[1],rm,1)] ; z2=34; xx=x+(-13 if bi==0 else 13); sec=[(ci[0],ci[1],rp(z2,p),1),(ce[0],ce[1],rp(z2,p),1)] if bi==1 else [(ce[0],ce[1],rp(z2,p),1),(ci[0],ci[1],rp(z2,p),1)]
            s.add(f'phaser_ex_{b.id}',at(g(T['camTeeth'],x,7.4,11.6)+g(z2,xx,7.4,11.6)+cyl((min(x,xx)-3.8,0,0),(max(x,xx)+13,0,0),39,None,60)-cyl((-999,0,0),(999,0,0),11.6,None,30)-U([cyl((max(x,xx)+8,29*cos(t),29*sin(t)),(max(x,xx)+20,29*cos(t),29*sin(t)),3.4,None,10) for t in np.linspace(0,2*pi,5,endpoint=False)]),0,0),'machined',move=f'cam_ex_{b.id}'); s.add(f'phaser_in_{b.id}',g(z2,xx,7.4,11.6)+cyl((xx-10,0,0),(xx+17,0,0),39,None,60)-cyl((-999,0,0),(999,0,0),11.6,None,30)-U([cyl((xx+12,29*cos(t),29*sin(t)),(xx+20,29*cos(t),29*sin(t)),3.4,None,10) for t in np.linspace(0,2*pi,5,endpoint=False)]),'machined',move=f'cam_in_{b.id}')
            circ=ring_; loops=[(f'primary_{b.id}',circ,x),(f'secondary_{b.id}',sec,xx)]
        else:
            circ=[(0,0,rc,1),(ce[0],ce[1],rm,1),(ci[0],ci[1],rm,1)] if bi==0 else [(0,0,rc,1),(ci[0],ci[1],rm,1),(ce[0],ce[1],rm,1)]; loops=[(f'primary_{b.id}',circ,x)]
            for k in('in','ex'): s.add(f'phaser_{k}_{b.id}',g(T['camTeeth'],x,7.4,11.6)+cyl((min(planes)-9,0,0),(x+16,0,0),41,None,60)-cyl((-999,0,0),(999,0,0),11.6,None,30)-U([cyl((x+11,30*cos(t),30*sin(t)),(x+20,30*cos(t),30*sin(t)),3.4,None,10) for t in np.linspace(0,2*pi,5,endpoint=False)]),'machined',move=f'cam_{k}_{b.id}')
        for nm,cc,xc in loops:
            C=list(cc)
            if nm.startswith('primary'):
                # the tight run comes back to the crank; the tensioner arm leans on the slack run that leaves it
                P0,_,_=loop(C); 
                def tang(A,B):
                    a=np.array((A[0],-A[1]),float); q=np.array((B[0],-B[1]),float); d=q-a; D=np.linalg.norm(d); d/=D; k=(A[2]-B[2])/D; h=math.sqrt(1-k*k); m=np.array((d[0]*k+d[1]*h,d[1]*k-d[0]*h)); return a+m*A[2],q+m*B[2]
                a,q=tang(C[0],C[1]); d=nrm(np.r_[q-a,0])[:2]; n=np.array((d[1],-d[0])); mid=a+(q-a)*.55; R=420.; dep=9.; c=mid+n*(R-dep); ten=(c[0],-c[1],R,-1)
                a2,q2=tang(C[-1],C[0]); d2=nrm(np.r_[q2-a2,0])[:2]; n2=np.array((d2[1],-d2[0])); mid2=a2+(q2-a2)*.5; R2=900.; c2=mid2-n2*(R2-4.); gui=(c2[0],-c2[1],R2,1); C=[C[0],ten]+C[1:]+[gui]
            Pth,Lp,_=loop(C,1.5); nl=int(round(Lp/p)); nl+=nl%2; s.chains.append(dict(id=nm,x=round(xc,2),n=nl,len=round(Lp,3),drive='crank' if nm.startswith('primary') else 'cam',teeth=T['crankTeeth'] if nm.startswith('primary') else 34,path=[[round(float(v),2) for v in q_] for q_ in Pth]))
            if nm.startswith('primary'):
                LS=LineString(np.vstack([Pth,Pth[:1]])); body=Polygon(Pth)
                for (cy,cz,R,t),lst,wd,hh in((C[1],tn,.8,11),(C[-1],gd,.75,8)):
                    cc_=np.array((cy,cz)); A_,B_=(C[0],C[2]) if lst is tn else (C[-2],C[0]); m_=(np.array(A_[:2])+np.array(B_[:2]))/2; dd=nrm(np.r_[m_-cc_,0])[:2]; span=np.linalg.norm(np.array(A_[:2])-np.array(B_[:2]))*wd/2/R; ang=np.linspace(-span,span,24); e_=np.array((-dd[1],dd[0])); r1,r2=(R-4.2,R-4.2-hh); ar=[cc_+(dd*cos(q_)+e_*sin(q_))*r1 for q_ in ang]+[cc_+(dd*cos(q_)+e_*sin(q_))*(r2+ (hh-3)*(abs(q_)/span)**2) for q_ in ang[::-1]]; pgn=Polygon(ar).buffer(1.2).buffer(-.4); lst.append(X2(pgn,xc-5,xc+5)); s.gshape=getattr(s,'gshape',[])+[pgn]
    s.add('guides_timing',U(gd),'plasticlight'); s.add('tensioners',U(tn),'plasticlight'); 
    # chain links: plates and rollers, one pitch long, along +z of the link frame, x across
    def link(w,t): o=Point(0,0).buffer(3.5).union(Point(0,p).buffer(3.5)).union(Polygon([(-2.4,0),(2.4,0),(2.4,p),(-2.4,p)])); pl=lambda a,b: _px(Polygon(o.exterior),a,b); return pl(w,w+t)+pl(-w-t,-w)
    s.add('linkA',link(3.5,1.1)+cyl((-3.6,0,0),(3.6,0,0),2.3,None,14)+cyl((-3.6,0,p),(3.6,0,p),2.3,None,14),'chain',inst='linkA'); s.add('linkB',link(4.75,1.1)+cyl((-6.2,0,0),(6.2,0,0),1.25,None,10)+cyl((-6.2,0,p),(6.2,0,p),1.25,None,10),'chain',inst='linkB')
    # front cover: one shell over the whole drive
    A=[Point(0,0).buffer(74 if v8 else 78)]; hull=[]
    for bi in(0,1):
        ci,ce=Cc('in',bi),Cc('ex',bi); r=rm+15 if not v8 else rm+13; q=MultiPoint([ci,ce]).convex_hull.buffer(r); hull.append(unary_union([A[0],q]).convex_hull if not v8 else unary_union([q,unary_union([A[0],Point(*ce).buffer(30),Point(*ci).buffer(24)]).convex_hull]))
    O=unary_union(hull).buffer(6).buffer(-6); O=O.union(Polygon([(-62 if v8 else -98,-112 if v8 else -84),(-62 if v8 else -98,112 if v8 else 84),(40,96 if v8 else 84),(40,-96 if v8 else -84)])); O=unary_union([O]+[q.buffer(9) for q in s.gshape]); O=O.buffer(14).buffer(-14); O=O.buffer(-8).buffer(8); O=O if O.geom_type=='Polygon' else max(O.geoms,key=lambda g:g.area); O=Polygon(O.exterior); xf=planes[0]+(28 if v8 else 24); s.xf=xf; sh=X2(O,X1+.3,xf)-X2(O.buffer(-4.),X1-1,xf-4)-cyl((xf-9,0,0),(xf+2,0,0),32,None,48)+X2(O.buffer(5).difference(O.buffer(-7)),X1+.3,X1+7); rib=U([X2(LineString([Cc('ex',bi),(0,0)]).buffer(2).intersection(O),xf-.2,xf+4) for bi in(0,1)]+[X2(LineString([Cc('in',bi),(0,0)]).buffer(2).intersection(O),xf-.2,xf+4) for bi in(0,1)]+[at(ring((xf-.2,0,0),(xf+5,0,0),r_,r_-4,56),*Cc(k,bi)) for bi in(0,1) for k in('in','ex') for r_ in(36,)]+[ring((xf-.2,0,0),(xf+5,0,0),52,32.4,56)])
    sh=sh+(rib-cyl((xf-1,0,0),(xf+9,0,0),32.3,None,48)); s.add('frontcover',sh,'cast'); s.add('seal_front',ring((xf-7,0,0),(xf+1.5,0,0),31.9,26.05,48),'rubber'); s.planes=planes; s.meta['chains']=s.chains; s.coverO=O
def accessories(s,D):
    """D: dict of circles for the main belt, and housings"""
    xb0,xb1=D['plane']; s.meta['belts']=[]; hubs=[]
    for nm,bl in D['belts'].items():
        C=[(c[1],c[2],c[3]+1.9,c[4]) for c in bl['c']]; P,Lb,w=loop(C,2.5); s.meta['belts'].append(dict(id=nm,x=[bl.get('x0',xb0),bl.get('x1',xb1)],len=round(Lb,2),drive=C[0][2],path=[[round(float(v),2) for v in q] for q in P])); a,b=bl.get('x0',xb0)+1.5,bl.get('x1',xb1)-1.5; pg=Polygon(P); s.add(f'belt_{nm}',X2(pg.buffer(1.9,quad_segs=8).difference(pg.buffer(-1.9,quad_segs=8)),a,b),'rubber')
        for c in bl['c']:
            n,y,z,r,t=c
            if n=='crank': continue
            s.add(f'pulley_{n}',at(pulley(0,0,bl.get('x0',xb0),bl.get('x1',xb1),r,9,6 if t>0 else 1,5 if r>40 else 0),0,0),'steel' if t>0 and r>40 else 'plasticblack' if n.startswith('idler') or n.startswith('tension') else 'steelbright',move='pulley'); s.meta.setdefault('pulleys',{})[n]=dict(c=[0,round(y,2),round(z,2)],r=r,turn=t,ratio=round(C[0][2]/(r+1.9),5))
    c=D['damper']; grv=U([ring((bl.get('x0',xb0)+.6,0,0),(bl.get('x1',xb1)-.6,0,0),140,bl['c'][0][3],72) for bl in D['belts'].values()]); s.add('damper',lathe([(19.1 if s.v8 else 18.1,c[0]),(40,c[0]),(40,c[0]+4),(c[2]-9,c[0]+4),(c[2]-9,c[0]),(c[2],c[0]),(c[2],c[1]),(c[2]-9,c[1]),(c[2]-9,c[0]+12),(38,c[0]+12),(38,c[1]-2),(19.1 if s.v8 else 18.1,c[1]-2)],(0,0,0),(1,0,0),72)-U([cyl((c[0]-1,(c[2]-9+38)*.5*cos(t),(c[2]-9+38)*.5*sin(t)),(c[1]+1,(c[2]-9+38)*.5*cos(t),(c[2]-9+38)*.5*sin(t)),(c[2]-47)*.33,None,20) for t in np.linspace(0,2*pi,6,endpoint=False)])+ring((s.xf-10,0,0),(c[0]+1,0,0),26,19.1 if s.v8 else 18.1,56)-grv,'steel',move='crank'); s.add('damperbolt',bolt((c[1]-1.9,0,0),(1,0,0),8,30,14,9),'steelbright',move='crank')
    # alternator: housing with vents, rotor and stator inside
    y,z,xa,xb,r=D['alt']; F=lambda m: at(m,y,z); hs=lathe([(8,xa),(r-6,xa),(r,xa+8),(r,xb-8),(r-6,xb),(8,xb),(8,xb-4),(r-10,xb-5),(r-5,xb-10),(r-5,xa+10),(r-10,xa+5),(8,xa+4)],(0,0,0),(1,0,0),56); vent=U([cbox((xx,r*.55*1,-2.6),(xx+18,r+3,2.6),1).transform(np.column_stack([rx3(t),(0,0,0)])) for xx in(xa-6,xb-12) for t in np.linspace(0,2*pi,18,endpoint=False)]); hs=(hs-vent)+U([cyl((xa+16,(r+6)*cos(t),(r+6)*sin(t)),(xb-12,(r+6)*cos(t),(r+6)*sin(t)),8,None,18) for t in(.6,2.6,4.5)]); s.add('alternator',F(hs),'cast')
    st=ring((xa+22,0,0),(xb-22,0,0),r-5.4,r*.66,48)-U([box((xa,r*.62,-1.3),(xb,r*.74,1.3)).transform(np.column_stack([rx3(t),(0,0,0)])) for t in np.linspace(0,2*pi,36,endpoint=False)]); coil=U([ring((xa+12,0,0),(xa+22.5,0,0),r*.82,r*.68,40),ring((xb-22.5,0,0),(xb-12,0,0),r*.82,r*.68,40)]); s.add('alt_stator',F(st),'iron'); s.add('alt_windings',F(coil),'copper'); claw=U([cyl((xa+26,0,0),(xb-26,0,0),r*.40,None,40)]+[M.hull(box((xa+24 if i%2 else xb-32,r*.2,-r*.15),(xa+32 if i%2 else xb-24,r*.63,r*.15))+box((xb-34 if i%2 else xa+26,r*.52,-r*.05),(xb-26 if i%2 else xa+34,r*.62,r*.05))).transform(np.column_stack([rx3(t),(0,0,0)])) for i,t in enumerate(np.linspace(0,2*pi,12,endpoint=False))]+[cyl((xa+3,0,0),(D['plane'][1]-2,0,0),7.8,None,24)]); s.add('alt_rotor',claw,'steel',move='pulley',spin='alternator'); s.meta['spin_alt']=[y,z]
    # belt-driven water pump: pulley hub, shaft, impeller in its volute
    y,z,xi,R=D['wp']; xo=D['plane'][0]; imp=U([cyl((xi,0,0),(xi+3,0,0),R,None,48),cyl((xi,0,0),(xo+3,0,0),7,None,24)]+[M.hull(box((xi+2,R*.28,-1.4),(xi+13,R*.4,1.4))+box((xi+2,R*.9,R*.30),(xi+13,R*.97,R*.42))) .transform(np.column_stack([rx3(t),(0,0,0)])) for t in np.linspace(0,2*pi,7,endpoint=False)]); s.add('wp_impeller',imp,'steelbright',move='pulley',spin='waterpump'); body=ring((xi-6,0,0),(xi+22,0,0),R+9,R+2.5,56)+cyl((xi-10,0,0),(xi-5,0,0),R+9,None,56)+(cyl((xi+16,0,0),(xo-3,0,0),20,None,40)+cyl((xi+16,0,0),(xi+22,0,0),R+9,None,56))-cyl((xi+14,0,0),(xo,0,0),11,None,30); body=body+cyl((xi+8,D['wpin'][0]*.35,D['wpin'][1]*.35),(xi+8,D['wpin'][0],D['wpin'][1]),21,None,32)-cyl((xi+8,D['wpin'][0]*.2,D['wpin'][1]*.2),(xi+8,D['wpin'][0]*1.1,D['wpin'][1]*1.1),16.5,None,32)-cyl((xi-5,0,0),(xi+16.5,0,0),R+2.5,None,56); s.add('waterpump',at(body,y,z),'cast'); s.meta['spin_wp']=[y,z]
    y,z,xa,xb,r=D['ac']; c_=U(cyl((xa,0,0),(xb-14,0,0),r*.82,None,48),cyl((xb-18,0,0),(xb,0,0),r*.62,None,40),cbox((xa+16,r*.4,-24),(xb-40,r+8,24),4))-U([cyl((xa+8,r*.48*cos(t),r*.48*sin(t)),(xb-24,r*.48*cos(t),r*.48*sin(t)),r*.17,None,18) for t in np.linspace(0,2*pi,7,endpoint=False)]); s.add('compressor',at(c_,y,z),'cast')
def rx3(a): c,s=cos(a),sin(a); return np.array([[1,0,0],[0,c,-s],[0,s,c]],float)
def rear(s):
    xr=s.rear; v8=s.v8; R=165 if v8 else 146
    rg=ring((xr-9,0,0),(xr-1 if v8 else xr-11+18,0,0),R+3.,R-5,96); teeth=U([box((xr-8.5,R+2,-1.4),(xr-1.5,R+6.2,1.4)).transform(np.column_stack([rx3(t),(0,0,0)])) for t in np.linspace(0,2*pi,132,endpoint=False)])
    if v8: f=cyl((xr-4,0,0),(xr-1,0,0),R-4.8,None,96)-U([cyl((xr-6,105*cos(t),105*sin(t)),(xr+1,105*cos(t),105*sin(t)),20,None,28) for t in np.linspace(0,2*pi,6,endpoint=False)])-cyl((xr-6,0,0),(xr+1,0,0),12,None,30); s.add('flexplate',f+rg+teeth,'steel',move='crank')
    else:
        f=lathe([(14,xr-1),(48,xr-1),(56,xr-7),(R-26,xr-7),(R-22,xr-1),(R-5.2,xr-1),(R-5.2,xr-24),(R-40,xr-24),(R-44,xr-20),(60,xr-20),(52,xr-16),(14,xr-16)],(0,0,0),(1,0,0),96); s.add('flywheel',f+rg.translate((-6,0,0))+teeth.translate((-6,0,0)),'iron',move='crank'); s.add('clutchdisc',ring((xr-32,0,0),(xr-24.4,0,0),112,74,72)+ring((xr-31,0,0),(xr-26,0,0),74.5,17,60)+ring((xr-40,0,0),(xr-20,0,0),20,12.5,36),'forgedlight',move='crank'); s.add('clutchcover',lathe([(116,xr-24.2),(132,xr-24.2),(132,xr-27),(124,xr-30),(118,xr-50),(86,xr-56),(86,xr-52),(113,xr-46)],(0,0,0),(1,0,0),72)+ring((xr-42,0,0),(xr-32.3,0,0),112,76,72)+U([M.hull(box((xr-54,30,-3),(xr-51.5,32,3))+box((xr-50,104,-7),(xr-47.5,106,7))).transform(np.column_stack([rx3(t),(0,0,0)])) for t in np.linspace(0,2*pi,18,endpoint=False)]),'steel',move='crank')
def pan(s,top,xa,xb,pts,mat):
    """pts: outer section corners (x,y,halfwidth) from rail to sump"""
    def ho(k): return M.hull_points([(x,y,sg*(w-k)) for x,y,w in pts for sg in(-1,1) for x in(x+(k if x<(xa+xb)/2 else -k),)]+[])
    o=M.hull_points([(x,y,sg*w) for x,y,w in pts for sg in(-1,1)]); i=M.hull_points([(x+(3.4 if x<(xa+xb)/2 else -3.4),y+(3.4 if y<top-1 else 2),sg*(w-3.4)) for x,y,w in pts for sg in(-1,1)]); w0=max(w for x,y,w in pts if y>=top-1); rail=box((xa-6,top-6,-w0-9),(xb+6,top-.3,w0+9))-box((xa+3.4,top-8,-w0+3.4),(xb-3.4,top+1,w0-3.4)); s.add('oilpan',(o-i)+rail,mat)
