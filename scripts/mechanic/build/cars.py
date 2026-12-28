from dress import *
from dress import _px
def inj(s,name,L,r=7.5):  # injector along +z, tip at the origin
    s.add(name,lathe([(0,0),(2.2,0),(2.4,2),(3.9,3),(3.9,20),(r,24),(r,46),(5.2,48),(5.2,L),(0,L)],(0,0,0),(0,0,1),26)+cbox((-4.5,r-2,30),(4.5,r+13,42),1.5),'steelbright' if 'di' in name else 'plasticblack',inst=name)
def fuel(s,hpump):
    v8=s.v8; di=[]; pi_=[]; dr=[]; pr=[]
    for b in s.B:
        W=lambda p:b.P(*p); Dw=nrm(b.V*s.di[1]+b.U*s.di[2]); D0=[W(p) for p in b.di]; di+= [[*map(float,p),*map(float,Dw)] for p in D0]; e=[p+Dw*66 for p in D0]; dr.append(U(cyl(e[0]+V(28,0,0)+Dw*8,e[-1]-V(28,0,0)+Dw*8,7.4,None,24)-cyl(e[0]+V(20,0,0)+Dw*8,e[-1]-V(20,0,0)+Dw*8,4.4,None,18),U([cyl(p-Dw*4,p+Dw*4,7.6,None,20) for p in e]))); s.path[f'direct_{b.id}']=[p+Dw*8 for p in e]
        P0=[]; 
        for x in b.xs:
            fv=94 if v8 else 90; q=W((x,fv+17,s.u0+(60 if v8 else 62))); tgt=W((x,30,s.u0+16)); d=nrm(b.V*(.52 if v8 else .60)+b.U*(.85 if v8 else .80)); tip=q+d*13; P0.append((tip,d)); pi_.append([*map(float,tip),*map(float,d)])
        e=[t+d*54 for t,d in P0]; d=P0[0][1]; pr.append(U(cyl(e[0]+V(30,0,0)+d*8,e[-1]-V(30,0,0)+d*8,8,None,24)-cyl(e[0]+V(22,0,0)+d*8,e[-1]-V(22,0,0)+d*8,5.4,None,18),U([cyl(p-d*4,p+d*4,8.2,None,20) for p in e]))); s.path[f'port_{b.id}']=[p+d*8 for p in e]
    inj(s,'inj_direct',62,8.); inj(s,'inj_port',50,7.); s.meta['inj_direct']=di; s.meta['inj_port']=pi_; s.add('rail_direct',U(dr),'steelbright'); s.add('rail_port',U(pr),'steel')
    p,d=hpump; d=nrm(d); s.add('hpfp',U(cyl(p,p+d*16,17,None,36),cyl(p+d*15,p+d*44,25,None,44),cyl(p+d*43,p+d*52,20,None,36),cyl(p+d*30,p+d*30+nrm(np.cross(d,(1,0,0)))*38,6,None,18),cyl(p-d*(33-23.5),p,8,None,20)),'steelbright'); s.path['hpfp']=p+d*30
def runners(s,R_out,wall,build,mat):
    m=[]; h=[]; s.path['runners']={}
    for b in s.B:
        for c in b.cyl: P=spline(build(b,c),34); s.path['runners'][c['n']]=P; m.append(sweep(P,R_out,24)); a=nrm(P[0]-P[1]); z=nrm(P[-1]-P[-2]); h.append(sweep(np.vstack([P[:1]+a*3,P,P[-1:]+z*6]),R_out-wall,24))
    return m,h
def flat_flange(b,x,v,u,r,t,inward): return b.w(M.hull(cyl((x,v,u),(x,v+inward*t,u),r,None,40)+cyl((x-r-8,v,u),(x-r-8,v+inward*t,u),9,None,20)+cyl((x+r+8,v,u),(x+r+8,v+inward*t,u),9,None,20)))
def throttle(s,p,mat='cast'):
    x,y,z=p; s.add('throttle',ring((x,y,z),(x+46,y,z),47,40,60)+ring((x,y,z),(x+7,y,z),55,40.05,60)+cbox((x+10,y-26,z-88),(x+42,y+24,z-44),5)-cyl((x-1,y,z),(x+50,y,z),40,None,60)+ring((x+38,y,z),(x+46,y,z),49,40,60),mat); s.add('throttleplate',(cyl((-1.1,0,0),(1.1,0,0),39.6,None,60)+cyl((0,0,-44),(0,0,44),4,None,18)),'steelbright',move='throttle'); s.meta['throttle']=[x+23,y,z]
def mustang(s):
    s.path={}; s.camfront=246; s.crank(); s.rod(); s.piston(); s.valvetrain(); s.cams(); block(s); head(s); timing(s); xf=s.xf; pl=(xf+20,xf+42); u0=s.u0
    accessories(s,dict(plane=pl,damper=(xf+7,xf+48,86),belts=dict(main=dict(c=[('crank',0,0,82,1),('idler_r',172,104,34,1),('waterpump',150,0,60,-1),('tensioner',172,-104,34,1),('alternator',20,-238,28,1)]),ac=dict(c=[('crank',0,0,80,1),('compressor',4,212,56,1)],x0=xf+7,x1=xf+19)),alt=(20,-238,xf-96,xf-4,66),wp=(150,0,s.X1+2,36),wpin=(-6,58),ac=(4,212,xf-126,xf+3,58)))
    rear(s); pan(s,-62,s.X0,s.X1,[(s.X0,-62,118),(s.X1,-62,118),(s.X1,-96,104),(s.X0,-104,108),(60,-128,100),(-190,-196,92),(20,-196,92)],'plasticblack')
    pk=spline([(s.X1+7,-74,0),(s.X1-14,-98,0),(150,-112,0),(60,-140,0),(-60,-168,0),(-90,-178,0)],30); s.path['pickup']=pk; s.add('pickup',pipe(pk,10,1.6,18)+cyl(pk[-1]+V(0,-2,0),pk[-1]+V(0,-10,0),30,None,36),'steel'); s.add('windage',U([_sector(-205,150,97.5,99.7,-118*pi/180,118*pi/180)])-U([box((x-34,-110,-70+k*32),(x+34,-60,-57+k*32)) for x in(-150,-50,50) for k in range(5)]),'plasticblack')
    a=V(172,-34,-134); d=nrm(V(0,-.62,-.78)); _filter(s,a+d*10,d,38,96); s.add('filterhousing',cyl(a-d*16,a+d*12,33,None,40)+cbox((120,-52,-136),(222,-14,-112),5),'cast'); s.path['filter']=(a,d)
    # intake manifold: eight runners arch over the plenum that lies between the banks
    def rb(b,c):
        x=c['x']; k=np.sign(b.U[2]); q=b.P(x,94.4,u0+58); dx=13*k; return [q,q+b.V*30,V(x+dx*.4,362,86*k),V(x+dx*.8,414,44*k),V(x+dx,424,-6*k),V(x+dx,398,-58*k),V(x+dx,346,-74*k),V(x+dx,302,-46*k),V(x+dx,290,-30*k)]
    m,h=runners(s,23.5,3.2,rb,'plastic'); pl_=M.hull(cyl((-190,284,0),(205,284,0),46,None,48)+cyl((-150,296,0),(190,296,0),44,None,48)); pi_=M.hull(cyl((-186.6,284,0),(201,284,0),42.6,None,48)+cyl((-147,296,0),(186,296,0),40.6,None,48)); nk=spline([(190,292,0),(238,312,-4),(276,338,-10),(300,347,-13),(312,347,-13)],18); nr=np.linspace(41,43.6,18); fl=[flat_flange(b,x,94.3,u0+58,24,9,1) for b in s.B for x in b.xs]
    s.add('intake',U(m+[pl_,sweep(nk,nr,32)]+fl)-U(h+[pi_,sweep(np.vstack([[(180,290,0)],nk,[(320,347,-13)]]),39.6,32)]),'plastic'); s.path['neck']=nk; throttle(s,(312.2,347,-13)); s.path['plenum']=[(200,290,0),(-150,290,0)]
    # the enclosed cold air intake, traced from Ian's photo (same outline as the engine bay model)
    LID=[(1.440,-.400),(1.434,-.590),(1.472,-.690),(1.540,-.722),(1.640,-.655),(1.790,-.553),(1.922,-.520),(1.928,-.336),(1.878,-.258),(1.822,-.206),(1.612,-.220),(1.538,-.262)]; WIN=[(1.636,-.384),(1.652,-.584),(1.730,-.560),(1.846,-.478),(1.842,-.352),(1.790,-.306),(1.708,-.312)]; O=s.meta['origin']=[1.26,.42,0]; tr=lambda L:[((x-O[0])*1000,z*1000) for x,z in L]
    ex=lambda pg,y0,y1: U([CS([np.array(p.exterior.coords)[:-1][:,::-1].tolist()] if not Polygon(np.array(p.exterior.coords)[:,::-1]).exterior.is_ccw is False else [np.array(p.exterior.coords)[:-1][:,::-1][::-1].tolist()]).extrude(y1-y0).transform(np.array([[0,1,0,0],[0,0,1,y0],[1,0,0,0]],float)) for p in (pg.geoms if hasattr(pg,'geoms') else [pg])])
    lid=Polygon(tr(LID)).buffer(12).buffer(-12).buffer(-10).buffer(10); win=Polygon(tr(WIN)).buffer(8).buffer(-8); y0,y1=168,440
    F0,F1=V(492,339,-330),V(482,339,-508); ax=nrm(F1-F0); tb=spline([(359,347,-13),(392,349,-18),(432,348,-52),(470,342,-124),(488,339,-200),(492,339,-252)],30); s.path['caitube']=tb; hole=cyl(V(492,339,-262),V(492,339,-150),63,None,56)
    yn=266; ntc=Polygon([(-900,xf+16),(-385,xf+16),(-385,-900),(900,-900),(900,xf+16)]) if 0 else Polygon([(-900,900),(xf+16,900),(xf+16,-372),(-900,-372)]); low=lid.difference(ntc).buffer(-4).buffer(4)
    s.add('cai_box',(ex(lid,yn,y1)+ex(low,y0,yn+.1)-ex(lid.buffer(-3.2),yn+3.2,y1-3.2)-ex(low.buffer(-3.2),y0+3.2,yn+4)-ex(win,y1-6,y1+4)-hole-cbox((560,190,-470),(700,300,-360),4))+ex(win.buffer(5).difference(win.buffer(-1)),y1-.5,y1+2.5),'plastic'); s.add('cai_window',ex(win.buffer(-1.2),y1-2.6,y1-.6),'glass'); 
    s.add('cai_tube',U(pipe(tb,np.interp(np.linspace(0,1,30),[0,.12,.7,1],[51,54,59,62]),3,40),U([ring(tb[-6]+ax*k*9,tb[-6]+ax*(k*9+5),65,60,40) for k in range(4)])) if 0 else pipe(tb,np.interp(np.linspace(0,1,30),[0,.12,.7,1],[51,54,59,62]),3,40),'plastic'); n=120; L_=np.linalg.norm(F1-F0); ro,ri=92.,82.; st=CS([[(r*cos(2*pi*i/n),r*sin(2*pi*i/n)) for i in range(n) for r in(ro if i%2==0 else ri,)]]); inn=CS([[(r*cos(2*pi*i/n),r*sin(2*pi*i/n)) for i in range(n) for r in((ro-2.2) if i%2==0 else (ri-2.2),)]]); s.add('cai_filter',put((st-inn).extrude(L_-18),frame(F0+ax*12,ax)),'pleat'); s.add('cai_filtercaps',U(ring(F0-ax*2,F0+ax*13,95,60,56),cyl(F1-ax*8,F1+ax*4,95,None,56)),'rubber'); s.path['filterair']=(F0,F1)
    # exhaust manifolds, catalysts
    s.path['exhaust']={}
    for b in s.B:
        k=np.sign(b.U[2]); m=[];h=[]
        for i,c in enumerate(b.cyl):
            q=b.P(c['x'],-92.4,u0+40); col=V(-262,-18-10*(i%2),(236+16*(i//2))*k); P=spline([q,q-b.V*26,V(c['x']-26,66-i*9,(300-4*i)*k),V(c['x']*.55-120,18-i*7,(292-9*i)*k),V(-214,2-i*7,(262-i*3)*k),V(-262,-26,240*k)],34); s.path['exhaust'][c['n']]=P; m.append(sweep(P,19.5,22)); h.append(sweep(np.vstack([P[:1]+b.V*4,P,P[-1:]+nrm(P[-1]-P[-2])*4]),17.4,22))
        co=spline([V(-250,-22,244*k),V(-280,-34,234*k),V(-330,-64,214*k),V(-352,-78,206*k)],14); m+=[sweep(co,np.interp(np.linspace(0,1,14),[0,.3,1],[33,36,32]),30)]+[flat_flange(b,x,-92.3,u0+40,22,9,-1) for x in b.xs]; h+=[sweep(co,np.interp(np.linspace(0,1,14),[0,.3,1],[31,34,30]),30)]; s.add(f'headers_{b.id}',U(m)-U(h),'exhaust'); a0=V(-352,-78,206*k); a1=V(-500,-118,176*k); d=nrm(a1-a0); s.add(f'cat_{b.id}',lathe([(29.8,0),(32,0),(54,26),(54,124),(32,152),(29.8,152),(29.8,150),(51.8,123),(51.8,27),(29.8,2)],a0,d,44),'exhaust'); cc=cyl(a0+d*32,a0+d*118,51.4,None,40)-U([box((-300,-60+i*7.6,-99),(300,-57.6+i*7.6,99)).transform(np.column_stack([frame(V(0,0,0),V(1,0,0))[:,:3],V(0,0,0)])) for i in range(0)]); s.add(f'catbrick_{b.id}',cc,'ceramic'); s.path[f'cat_{b.id}']=(a0,a1)
    bL=s.B[1]; fuel(s,(bL.P(-196,s.K['in']['C'][0],s.K['in']['C'][1]+33),bL.U)); ccx=s.X1
    s.add('starter',U(cyl((s.rear+4,-56,176),(s.rear+118,-56,176),36,None,40),cyl((s.rear+36,-14,196),(s.rear+112,-14,196),19,None,30),cyl((s.rear-6,-56,176),(s.rear+6,-56,176),27,None,36)),'cast'); s.add('startergear',at(gear(11,12,3,3,s.rear-10,s.rear+2,6),-56,176),'steel',move='starter'); s.meta['starter']=[-56,176]
    ho=spline([(s.X1+6,204,38),(s.X1+34,236,64),(s.X1+70,250,96)],12); s.add('thermostat',pipe(ho,24,3,28)+cyl(ho[0]-V(8,8,6),ho[0]+V(3,3,3),33,None,36)-sweep(np.vstack([[ho[0]-V(12,12,9)],ho]),20.8,24),'cast'); s.path['thermostat']=ho
    pts=[(-330,150),(-330,-150),(-60,-196),(250,-150),(326,-70),(326,70),(250,150),(-60,196)]; cv=M.hull_points([(x,456+(8 if abs(z)<100 else 0)-(18 if x<-300 else 0),z) for x,z in pts]+[(x*1.0+(6 if x<0 else 0),436,z*1.05) for x,z in pts]); s.add('enginecover',(cv-cv.scale((.975,1,.965)).translate((0,-5.2,0)))+U([cbox((-150,463,sg*46-5),(90,467,sg*46+5),1.5) for sg in(-1,1)])-U([cbox((-120+k*62,440,sg*82-17),(-76+k*62,480,sg*82+17),3) for k in range(4) for sg in(-1,1)]),'plastic'); tidy(s)
def _filter(s,o,d,R,H):
    can=lathe([(9,2),(R-7,2),(R,8),(R,H-12),(R-6,H),(0,H+1.5),(0,H-1),(R-7,H-2.4),(R-1.6,H-13),(R-1.6,9),(R-8,4.2),(9,4.2)],o,d,48); n=44; pts=[(r*cos(pi*i/n),r*sin(pi*i/n)) for i in range(2*n) for r in((R-5) if i%2 else 17.5,)]; el=CS([pts]); inn=CS([[(q[0]*(1-1.5/math.hypot(*q)),q[1]*(1-1.5/math.hypot(*q))) for q in pts]]); s.add('oilfilter',can+put(ring((0,0,8),(0,0,H-10),16.2,14.6,32)-U([cyl((0,0,z),(20*cos(t),20*sin(t),z),2,None,10) for z in np.arange(16,H-14,10) for t in np.linspace(0,2*pi,6,endpoint=False)]),frame(o,d)),'filter'); s.add('filtermedia',put((el-inn).extrude(H-20).translate((0,0,9)),frame(o,d)),'filterpaper')
def _sector(x0,x1,r0,r1,a0,a1):
    t=np.linspace(a0*.28,a1*.28,40); P=[(-r1*cos(q),r1*sin(q)) for q in t]+[(-r0*cos(q),r0*sin(q)) for q in t[::-1]]; pg=Polygon(P); return _px(pg,x0,x1)
def brz(s):
    s.path={}; s.camfront=158; s.crank(); s.rod(); s.piston(); s.valvetrain(); s.cams(); block(s); head(s); timing(s); xf=s.xf; pl=(xf+18,xf+38); u0=s.u0; s.meta['origin']=[1.18,.42,0]
    accessories(s,dict(plane=pl,damper=(xf+7,xf+42,74),belts=dict(main=dict(c=[('crank',0,0,70,1),('idler_r',150,196,30,1),('alternator',258,158,28,1),('idler_c',168,16,31,-1),('compressor',248,-134,54,1),('tensioner',130,-200,30,1),('waterpump',-8,-166,48,1),('idler_l',-92,-88,26,1)])),alt=(258,158,xf-126,xf-6,62),wp=(-8,-166,s.X1+6,32),wpin=(66,34),ac=(248,-134,xf-128,xf+6,56)))
    rear(s); pan(s,-94.4,s.X0,s.X1,[(s.X0,-94.4,86),(s.X1,-94.4,86),(s.X1,-112,78),(s.X0,-112,78),(-110,-152,74),(60,-152,74)],'steel'); 
    pk=spline([(s.X1+7,-74,0),(s.X1-10,-104,0),(90,-116,0),(20,-130,0),(-20,-136,0)],24); s.path['pickup']=pk; s.add('pickup',pipe(pk,9.5,1.5,18)+cyl(pk[-1]+V(0,-1,0),pk[-1]+V(0,-8,0),28,None,36),'steel')
    a=V(s.X1+36,196,-250); a=V(262,176,-262); d=V(0,1,0); _filter(s,a,d,36,78); s.add('filterhousing',U(cyl(a-V(0,36,0),a+V(0,1.6,0),40,None,44),cbox((xf-4,60,-286),(a[0]+16,150,-238),6)),'cast'); s.path['filter']=(a,d); s.add('oilcap',lathe([(0,0),(20,0),(21,3),(21,15),(17,19),(0,19)],a+V(6,-20,-58),d,20)+cyl(a+V(6,-86,-50),a+V(6,-19,-58),15,None,28),'plasticlight')
    # intake manifold: a central chamber with one curved runner to each head
    def rb(b,c):
        x=c['x']; k=np.sign(b.U[2]); q=b.P(x,90.4,u0+58); xx=x*.62; return [q,q+V(0,32,0),V(x*.96,b.V[1]*188,(u0+48)*k),V(x*.86,262,(u0-6)*k),V(x*.74,300,(170)*k),V(xx,306,112*k),V(xx,300,62*k)]
    m,h=runners(s,25.5,3.2,rb,'plastic'); pl_=cbox((-92,262,-70),(92,340,70),16); pi_=cbox((-88.5,265.5,-66.5),(88.5,336.5,66.5),14); nk=spline([(82,300,4),(112,296,4),(132,288,4),(150,284,4)],12); fl=[flat_flange(b,x,90.3,u0+58,25,9,1) for b in s.B for x in b.xs]; s.add('intake',U(m+[pl_,sweep(nk,43,32)]+fl)-U(h+[pi_,sweep(np.vstack([[(70,302,4)],nk,[(160,282,4)]]),39.8,32)]),'plastic'); s.path['neck']=nk; throttle(s,(150.2,284,4)); s.path['plenum']=[(80,300,4),(-60,300,4)]
    # stock air box and ribbed duct on the driver side at the front
    tb=spline([(197,284,4),(236,282,6),(300,262,8),(372,240,-30),(424,232,-92),(436,230,-142)],36); s.path['caitube']=tb; ri_=np.interp(np.linspace(0,1,36),[0,.1,1],[50,46,50]); rib=U([ring(tb[i]-nrm(tb[i+1]-tb[i])*1.6,tb[i]+nrm(tb[i+1]-tb[i])*1.6,51.5,44,36) for i in range(4,24,2)]); s.add('cai_tube',pipe(tb,ri_,3,36)+rib,'rubber'); bx=cbox((330,128,-372),(560,300,-140),12); s.add('cai_box',bx-cbox((333.2,131.2,-368.8),(556.8,296.8,-143.2),11)-cyl((436,230,-160),(436,230,-120),47,None,44)-cbox((540,150,-330),(580,210,-200),4)+ring((436,230,-146),(436,230,-128),51,46.8,44)-box((325,213.6,-380),(565,214.8,-139.9)),'plasticblack'); st=[]; 
    st=[(345+i*6.2,-6 if i%2 else 14) for i in range(33)]
    pg=LineString(st).buffer(.9); s.add('cai_filter',_ex(pg,-352,-160).translate((0,205,0)),'pleatw'); s.path['filterair']=(V(545,180,-256),V(440,215,-256)); s.add('cai_filtercaps',box((338,196,-358),(552,200,-154))-box((345,190,-352),(545,204,-160)),'rubber')
    # exhaust: ports underneath, pipes paired and joined ahead of the catalyst
    s.path['exhaust']={}; m=[];h=[]; ends={}
    for b in s.B:
        k=np.sign(b.U[2])
        for c in b.cyl:
            q=b.P(c['x'],-90.4,u0+40); P=spline([q,q-V(0,26,0),V(c['x']+10,-150,(204)*k),V(c['x']*.5+90,-172,130*k),V(150,-176,(52 if c['n'] in(1,2) else 26)*k),V(196,-178,(24 if c['n'] in(1,2) else 12)*k),V(214,-178,0)],36); s.path['exhaust'][c['n']]=P; m.append(sweep(P,21,22)); h.append(sweep(np.vstack([P[:1]+V(0,4,0),P,P[-1:]+V(3,0,0)]),18.8,22))
        m+=[flat_flange(b,x,-90.3,u0+40,24,9,-1) for x in b.xs]
    s.path['cat_R']=(V(214,-178,0),V(60,-206,0)); s.path['cat_L']=s.path['cat_R']; ret=spline([(214,-178,0),(240,-190,0),(236,-212,0),(200,-220,0),(150,-220,0)],18); m.append(sweep(ret,34,28)); h.append(sweep(np.vstack([ret,[ret[-1]-V(4,0,0)]]),31.6,28)); s.add('headers_R',U(m)-U(h),'exhaust'); a0=V(150,-220,0); d=V(-1,0,0); s.add('cat_R',lathe([(31,0),(33.6,0),(56,26),(56,132),(33.6,160),(31,160),(31,158),(53.8,131),(53.8,27),(31,2)],a0,d,44),'exhaust'); s.add('catbrick_R',cyl(a0+d*32,a0+d*126,53.4,None,40),'ceramic'); s.path['cat_R']=(a0,a0+d*160)
    bL=s.B[1]; fuel(s,(bL.P(-140,s.K['in']['C'][0],s.K['in']['C'][1]+33),bL.U)); s.add('starter',U(cyl((s.rear+4,112,122),(s.rear+112,112,122),34,None,40),cyl((s.rear+30,150,108),(s.rear+104,150,108),18,None,30),cyl((s.rear-22,112,122),(s.rear+6,112,122),25,None,36)),'cast'); s.add('startergear',at(gear(11,12,3,3,s.rear-24,s.rear-10,6),112,122),'steel',move='starter'); s.meta['starter']=[112,122]
    ho=spline([(s.X1+4,30,-196),(s.X1+30,18,-226),(s.X1+66,6,-250)],12); s.add('thermostat',pipe(ho,23,3,28)+cyl(ho[0]-V(6,-3,-6),ho[0]+V(2,-1,-2),31,None,36)-sweep(np.vstack([[ho[0]-V(12,-6,-12)],ho]),19.8,24),'cast'); s.path['thermostat']=ho
    cv=M.hull_points([(x,356+(6 if abs(x-0)<60 else 0),z) for x in(-104,-60,60,104) for z in(-66,66)]+[(x,336,z) for x in(-112,112) for z in(-78,78)]); s.add('enginecover',cv-cv.scale((.965,1,.95)).translate((0,-4.6,0)),'plastic'); tidy(s)
def _ex(pg,z0,z1):
    p=np.array(pg.exterior.coords)[:-1]; m=CS([p.tolist()] if pg.exterior.is_ccw else [p[::-1].tolist()]).extrude(z1-z0); return m.translate((0,0,z0))

def carve(s,a,*bs):
    for a in ([a] if a in s.parts else [k for k in s.parts if k.rsplit('_',1)[0]==a and k[-2:] in('_L','_R')]):
        T=s.parts[a]
        for b in bs:
            for b in ([b] if b in s.parts else [k for k in s.parts if k.rsplit('_',1)[0]==b and k[-2:] in('_L','_R')]):
                T['m']=T['m']-_pl(s,b)
def _pl(s,b):
    P=s.parts[b]; m=P['m']
    if b in('alt_rotor',): m=at(m,*s.meta['spin_alt'])
    if b=='wp_impeller': m=at(m,*s.meta['spin_wp'])
    return m
def tidy(s):
    """where two castings share space the later one gives way, so a section never shows two solids in one place"""
    ax=lambda c,r,x0,x1: cyl((x0,c[1],c[2]),(x1,c[1],c[2]),r,None,48); C={c['id']:c['c'] for c in s.meta['cams']}
    for i,b in enumerate(s.B):
        cv=s.parts[f'cover_{b.id}']
        for k in('in','ex'): cv['m']=cv['m']-ax(C[f'cam_{k}_{b.id}'],15.5,s.camfront-60,s.camfront+40)-ax(C[f'cam_{k}_{b.id}'],23.6,-999,s.camfront-22)
    import pose
    for k,m,t in pose.plugs(s):
        if k.startswith('coil'):
            for q in('cover_R','cover_L'): s.parts[q]['m']=s.parts[q]['m']-m
    carve(s,'cover','hpfp'); carve(s,'camcaps','hpfp'); carve(s,'head','guides','capscrews','headbolts','sparkplug'); carve(s,'frontcover','oilpump_body'); carve(s,'rod','rodbolts'); carve(s,'rodcap','rodbolts')
    wy,wz=s.meta['spin_wp']; f=s.parts['frontcover']; f['m']=f['m']-cyl((s.X1-9,wy,wz),(s.xf+40,wy,wz),(36 if s.v8 else 32)+9.3,None,56)
    if s.v8: carve(s,'block','capbolts','waterpump','thermostat'); carve(s,'filterhousing','block','oilpan','frontcover'); 
    else: carve(s,'block','capbolts'); r=cyl((s.rear-90,0,0),(s.rear+.6,0,0),154,None,96); [s.parts[k].__setitem__('m',s.parts[k]['m']-r) for k in('block_R','block_L','oilpan','maincaps') if k in s.parts]; carve(s,'filterhousing','frontcover','block','head','waterpump')
    carve(s,'crank','damperbolt'); carve(s,'waterpump','block','head','oilpan','tensioners'); carve(s,'thermostat','waterpump','block','head','frontcover'); wi=_pl(s,'wp_impeller'); s.parts['thermostat']['m']=s.parts['thermostat']['m']-cyl((s.X1-9,wy,wz),(s.xf+40,wy,wz),(36 if s.v8 else 32)+2.6,None,48)
    for k in('alternator','compressor','starter'): carve(s,k,'block','frontcover','oilpan','head'); 
    carve(s,'frontcover','thermostat'); carve(s,'oilpan','block','frontcover','oilpump_body'); carve(s,'intake','rail_direct','rail_port','head','thermostat'); carve(s,'alternator','intake','alt_stator'); carve(s,'alt_stator','alt_windings','guides_timing'); carve(s,'throttle','intake'); carve(s,'cai_tube','throttle'); carve(s,'cai_box','cai_tube','frontcover'); carve(s,'enginecover','intake','rail_port'); carve(s,'cat','headers'); carve(s,'catbrick','headers'); carve(s,'headers','head'); carve(s,'pickup','oilpan','oilpump_body','block'); carve(s,'cai_filtercaps','cai_filter'); carve(s,'starter','startergear')
    sg=s.meta['starter']; q=s.parts['starter']; q['m']=q['m']-cyl((s.rear-30,0,0),(s.rear+1.5,0,0),173 if s.v8 else 154,None,96)-at(cyl((s.rear-30,0,0),(s.rear+6,0,0),21,None,30),*sg)
    p=s.parts['throttle']; t=s.meta['throttle']; p['m']=p['m']-cyl((t[0],t[1],t[2]-46),(t[0],t[1],t[2]+46),4.05,None,20)
    carve(s,'oilfilter','filterhousing','oilpan'); carve(s,'filterhousing','capbolts','oilcap') if 'oilcap' in s.parts else carve(s,'filterhousing','capbolts'); carve(s,'alternator','guides_timing','tensioners'); carve(s,'frontcover','waterpump','pickup','alt_stator'); 
    for k,P in s.parts.items():
        d=P['m'].decompose()
        if len(d)>1: P['m']=U([q for q in d if q.volume()>25])
