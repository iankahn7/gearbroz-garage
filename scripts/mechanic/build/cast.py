"""Block, heads, covers: solids with real bores, ports, water jackets and oil drillings cut out of them."""
from core import *
def block(s):
    S=s.spec; v8=s.v8; dk=s.dk; bo=S['bore']; Rm=S['mainDia']/2+2.3; X0,X1=(-228,228) if v8 else (-150,150); s.X0,s.X1=X0,X1; ms=s.mains
    zmax=70 if v8 else 68; wall=6.5 if v8 else 5.6; jk=8.5; solid=[]; cut=[]; keep=[]; liners=[]; s.path={}
    for b in s.B:
        xs=b.xs; xa,xb=(X0,X1) if v8 else (min(xs)-66,max(xs)+66); L=[cbox((xa,-zmax,62),(xb,zmax,dk),3)]; L.append(cbox((xa,-zmax-6,dk-13),(xb,zmax+6,dk),2)); 
        for i,x in enumerate(sorted(xs)): # ribs on the outside, cast bosses for the head bolts
            for v in(-1,1): L.append(cyl((x-S['pitch']/2 if i else x-S['pitch']/2+(8 if v8 else 0),v*(zmax-6),100),(x-S['pitch']/2 if i else x-S['pitch']/2+(8 if v8 else 0),v*(zmax-6),dk-2),11,None,20))
            L.append(box((x-2,-zmax-4.5,84),(x+2,-zmax+2,dk-6)))
        solid.append(b.w(U(L))); C=[]; W=[]; 
        for x in xs: C+=[cyl((x,0,40 if v8 else 62),(x,0,dk+2),bo/2 if v8 else bo/2+2.6,None,96)]; W.append(cyl((x,0,116),(x,0,dk+(4 if not v8 else -9)),bo/2+wall+jk,None,64)); 
        core=U([cyl((x,0,100),(x,0,dk+5),bo/2+wall,None,72) for x in xs]); lim=box((min(xs)-bo/2-wall-jk-1,-zmax+4.5,112),(max(xs)+bo/2+wall+jk+1,zmax-4.5,dk+6)); bl=sorted({round(x+e*S['pitch']/2,2) for x in xs for e in(-1,1)}); s.bl=getattr(s,'bl',{}); s.bl[b.i]=bl
        pil=U([cyl((x,v*52,60),(x,v*52,dk+6),10.5,None,24) for x in bl for v in(-1,1)]); jac=(U(W)-core-pil)^lim
        if v8: # closed deck with transfer holes up to the head
            C+=[cyl((x+dx,v*57,dk-14),(x+dx,v*57,dk+2),4.2,None,14) for x in xs for dx in(-22,0,22) for v in(-1,1)]
        else: liners.append(b.w(U([ring((x,0,66),(x,0,dk),bo/2+2.55,bo/2,96) for x in xs])))
        C+=[jac]+[cyl((x,v*52,dk-70),(x,v*52,dk+2),6.2,None,16) for x in bl for v in(-1,1)]; cut.append(b.w(U(C))); b.jacket=jac
        s.path[f'jacket_{b.id}']=[(max(xs)+bo/2,-(bo/2+wall+jk/2),dk-45),(min(xs)-bo/2,-(bo/2+wall+jk/2),dk-45)]
    if v8:
        solid+= [poly([(-62,-114),(-62,114),(8,118),(70,96),(104,34),(104,-34),(70,-96),(8,-118)],X0,X1),poly([(-62,-126),(-62,126),(-50,126),(-46,116),(-46,-116),(-50,-126)],X0,X1)]+[box((x-3,-60,-124),(x+3,40,124)) for x in(-170,-60,60,170)]
        R=88.; hw=38.2
        for p in S['pins']: x=p['x']; cut.append(cyl((x-hw,0,0),(x+hw,0,0),R,None,72)); cut.append(box((x-hw,-66,-R),(x+hw,0,R))); cut.append(cyl((x-25,0,0),(x+25,0,0),101,None,72))
        for m in ms: cut+=[cyl((m-16,0,0),(m+16,0,0),Rm,None,56),box((m-15,-66,-54),(m+15,0,54))]
        gal=(98.,0.); s.gal=[gal]; cut.append(cyl((X0-1,gal[0],gal[1]),(X1+1,gal[0],gal[1]),6.5,None,18)); cut+=[cyl((m,gal[0],0),(m,Rm-2,0),3.,None,12) for m in ms]
    else:
        solid+= [cbox((X0,-88,-76),(X1,94,76),9),cbox((X0,-98,-92),(X1,-84,92),2)]+[box((x-3,-86,-80),(x+3,92,80)) for x in(-85,-28,28,85)]
        R=74.; hw=20.4
        for p in S['pins']: x=p['x']; cut.append(cyl((x-hw,0,0),(x+hw,0,0),R,None,64)); cut.append(box((x-hw,-101,-56),(x+hw,-40,56))); cut.append(cyl((x-12.5,0,0),(x+12.5,0,0),86.5,None,64))
        for m in ms: cut+=[cyl((m-14,0,0),(m+14,0,0),Rm,None,56)]
        s.gal=[(78.,50.),(78.,-50.)]
        for y,z in s.gal: cut.append(cyl((X0-1,y,z),(X1+1,y,z),5.5,None,18)); cut+=[cyl((m,y,z),V(m,0,0)+nrm(V(0,y,z))*(Rm-2),2.8,None,12) for m in ms]
    cut+= [cyl((X1-24,0,0),(X1+2,0,0),Rm+8,None,48),cyl((X0-2,0,0),(X0+(16 if v8 else 25),0,0),47 if v8 else 43,None,48)]
    bell=[V(X0,150*cos(t)*(1 if v8 else .92)+(10 if v8 else 0),158*sin(t)) for t in np.linspace(0,2*pi,10,endpoint=False)+.3]; fl=[cyl(p,p+V(12,0,0),13,None,18) for p in bell if p[1]>-95]; web=M.hull(U([cyl(p+V(1,0,0),p+V(7,0,0),9,None,14) for p in bell if p[1]>-95]))-cyl((X0-2,0,0),(X0+20,0,0),116,None,64); solid+=[U(fl),web]; cut+=[cyl(p-V(1,0,0),p+V(14,0,0),5,None,12) for p in bell]
    m=U(solid)-U(cut)
    if v8: s.add('block',m,'cast'); 
    else: s.add('block_R',m.trim_by_plane((0,0,1),.03),'cast',half=1); s.add('block_L',m.trim_by_plane((0,0,-1),.03),'cast',half=-1); s.add('liners',U(liners),'iron')
    if v8:
        s.add('liners',U([b.w(U([ring((x,0,88),(x,0,dk),bo/2+.0,bo/2-.28,96) for x in b.xs])) for b in s.B]),'iron',thin=True)
        caps=[]; bs=[]
        for mm in ms: 
            c=M.hull(box((mm-12,-52,-52),(mm+12,-.2,52))+box((mm-12,-64,-34),(mm+12,-50,34)))-cyl((mm-16,0,0),(mm+16,0,0),Rm,None,56); B=[bolt((mm,-58 if abs(z)<40 else -46,z),(0,-1,0),5 if abs(z)<40 else 4,62 if abs(z)<40 else 44) for z in(-46,46)]; B+=[bolt((mm,-24,sg*114),(0,0,sg),4,74) for sg in(-1,1)]; B=U(B); caps.append(c-B); bs.append(B)
        s.add('maincaps',U(caps),'iron'); s.add('capbolts',U(bs),'steel')
def ports(s,b,k):
    """centre lines from the two valve seats, joining into one passage, to the flange. bank coordinates"""
    q=s.K[k]; sd=q['side']; u0=s.u0; a=V(0,*q['a']); O=[]; ex=(94 if s.v8 else 90) if k=='in' else -(92 if s.v8 else 90)
    ue=u0+(58 if k=='in' else 40)
    for x in b.xs:
        two=[]
        for sx in(-1,1):
            c=V(x+sx*q['q']['x'],*q['c']); J=V(x+sx*6.5,sd*(58 if k=='in' else 60),u0+(47 if k=='in' else 37)); two.append(spline([c-a*1.,c+a*9,c+a*21+V(0,sd*2.,0),J,V(x+sx*2.,ex*.86,ue-4*(k=='in')),V(x,ex,ue)],17))
        O.append(two)
    return O
def head(s):
    S=s.spec; v8=s.v8; u0=s.u0; bo=S['bore']; s.flow={}
    for b in s.B:
        xs=b.xs; xa,xb=min(xs)-S['pitch']/2-13,max(xs)+S['pitch']/2+13; xa,xb=(xa,xb) if v8 else (xa+2,xb+4); Ki,Ke=s.K['in'],s.K['ex']; w2i=Ki['P'][0]+15; w2e=-Ke['P'][0]+15; w1=80; ut=min(Ki['C'][1],Ke['C'][1])-1; fl=u0+72; b.xa,b.xb,b.ut,b.w2i,b.w2e=xa,xb,ut,w2i,w2e
        out=[(-w1,u0),(w1,u0),(w1,u0+66),(w2i,u0+80),(w2i,ut),(-w2e,ut),(-w2e,u0+80),(-w1,u0+66)]; body=poly(out,xa,xb); L=[body]; 
        L+=[cyl((x,80,u0+58),(x,93.6 if v8 else 89.6,u0+58),24,None,32) for x in xs]+[cyl((x,-80,u0+40),(x,-91.6 if v8 else -89.6,u0+40),23,None,32) for x in xs]
        cav=box((xa+7,-w2e+6,fl),(xb-7,w2i-6,ut+30)); C=[]; Kp=[]; J=b.J
        plug=lambda x,r:cyl((x,s.v0,fl-6),(x,s.v0,ut-2),r,None,32); Kp+= [plug(x,16.5) for x in xs]
        for k in('in','ex'):
            q=s.K[k]; Cc=q['C']; Kp+=[box((x-8,Cc[0]-19,fl-2),(x+8,Cc[0]+19,ut)) for x in J]
            for x in xs:
                for sx in(-1,1):
                    xx=x+sx*q['q']['x']; P=V(xx,*q['P']); Kp.append(cyl(P-V(0,0,34),P-V(0,0,10.5),9.5,None,22))
        solid=U(L)-(cav-U(Kp))
        for x in xs:
            pent=poly([(-bo/2,u0-1),(bo/2,u0-1),(bo/2,u0+s.apex-tan(Ki['t'])*(bo/2-s.v0)),(s.v0,u0+s.apex),(-bo/2,u0+s.apex-tan(Ke['t'])*(bo/2+s.v0))],x-bo/2,x+bo/2); C.append(pent^cyl((x,0,u0-2),(x,0,u0+40),bo/2-.6,None,80)); C+=[cyl((x,s.v0,u0+s.apex-3),(x,s.v0,u0+36),6.1,None,24),cyl((x,s.v0,u0+27),(x,s.v0,ut+2),12.2,None,30)]
        if b.i==0: s.gas0=(C[0].translate((-xs[0],0,-u0))).trim_by_plane((0,0,1),0.)
        s.flow[b.i]={}; infl=[]; seats=[]; guides=[]; vb=[]
        for k in('in','ex'):
            q=s.K[k]; r=q['q']['d']/2; Pp=ports(s,b,k); s.flow[b.i][k]=[[np.array([b.P(*p) for p in w]) for w in two] for two in Pp]; a=V(0,*q['a']); rr=[r-2.6,r-2.8,r-3.2,15.5 if k=='in' else 13.5,18 if k=='in' else 15,20 if k=='in' else 16.5]
            for xi,two in enumerate(Pp):
                for w in two: C.append(sweep(np.vstack([w,w[-1:]+(w[-1]-w[-2])*.6]),rr,24)); infl.append(sweep(w[1:],np.array(rr)+5.2,18))
                for sx in(-1,1):
                    c=V(xs[xi]+sx*q['q']['x'],*q['c']); C.append(cyl(c-a*3,c+a*6.4,r+1.7,None,40)); seats.append(lathe([(r-2.7,1.5),(r+.1,.25),(r+1.6,.25),(r+1.6,6.3),(r-2.7,6.3)],c,a,40)); g0,g1=33.,q['s0']-3; guides.append(ring(c+a*g0,c+a*(g1+9),5.6,q['q']['stem']/2+.12,24)); C.append(cyl(c+a*(g0-1),c+a*(g1+10),5.55,None,24)); C.append(cyl(c+a*(q['s0']-2),c+a*(q['s0']+60),15.2,None,28)); infl.append(cyl(c+a*20,c+a*70,10,None,16)); P=V(c[0],*q['P']); C.append(cyl(P-V(0,0,34.),P+V(0,0,4),6.05,None,24))
            C.append(cyl((xa-1,q['P'][0],q['P'][1]-22),(xb+1,q['P'][0],q['P'][1]-22),2.6,None,12))      # oil feed along the lash adjusters
            C+=[cyl((x-9.5,*q['C']),(x+9.5,*q['C']),13.55,None,40) for x in J]+[cyl((xa-2,*q['C']),(xb+2,*q['C']),12.4,None,32)]
        bl=s.bl[b.i]; C+=[cyl((x,v*52,u0-1),(x,v*52,fl+20),6.4,None,16) for x in bl for v in(-1,1)]+[cyl((x,v*52,fl-6),(x,v*52,fl+20),10,None,20) for x in bl for v in(-1,1)]
        di0=[V(x,43.,u0+3.2) for x in xs]; da=18. if s.v8 else 16.; dd=nrm(V(0,cos(rad(da)),sin(rad(da)))); s.di=dd; b.di=di0; C+=[cyl(p-dd*3,p+dd*30,4.1,None,18) for p in di0]+[cyl(p+dd*24,p+dd*75,8.2,None,20) for p in di0]
        jb=box((xa+9,-w1+6.5,u0+9),(xb-9,w1-6.5,u0+61)); sub=infl+[cyl((x,s.v0,u0),(x,s.v0,ut),17.2,None,24) for x in xs]+[cyl((x,v*52,u0),(x,v*52,ut),10.5,None,18) for x in bl for v in(-1,1)]+[cyl(p-dd*5,p+dd*80,12.4,None,16) for p in di0]+[M.hull(cyl((x,0,u0),(x,0,u0+13),bo/2-3,None,40)+cyl((x,s.v0,u0+20),(x,s.v0,u0+21.5),15,None,24)) for x in xs]
        jac=jb-U(sub); jac=U([p for p in jac.decompose() if p.volume()>1500]); b.hjacket=jac; C.append(jac); C+=[cyl((x+dx,v*57,u0-2),(x+dx,v*57,u0+12),4.2,None,14) for x in xs for dx in(-22,0,22) for v in(-1,1)]
        h=solid-U(C); h=max(h.decompose(),key=lambda p:p.volume()); s.add(f'head_{b.id}',b.w(h),'cast'); s.add(f'seats_{b.id}',b.w(U(seats)),'iron'); s.add(f'guides_{b.id}',b.w(U(guides)),'bronze')
        gk=box((xa+3,-73,s.dk+.05),(xb-3,73,u0-.05))-U([cyl((x,0,s.dk-1),(x,0,u0+1),bo/2+.8,None,80) for x in xs]+[cyl((x,v*52,s.dk-1),(x,v*52,u0+1),6.6,None,16) for x in bl for v in(-1,1)]+[cyl((x+dx,v*57,s.dk-1),(x+dx,v*57,u0+1),4.2,None,14) for x in xs for dx in(-22,0,22) for v in(-1,1)]); s.add(f'gasket_{b.id}',b.w(gk),'gasket')
        s.add(f'headbolts_{b.id}',b.w(U([bolt((x,v*52,fl-5.8),(0,0,1),5.9,fl-6-(s.dk-64),8.6,8) for x in bl for v in(-1,1)])),'steel')
        cc=[]; cb=[]
        for k in('in','ex'):
            q=s.K[k]; Cc=q['C']
            for x in J: B=U([bolt((x,Cc[0]+z,ut+13),(0,0,1),3.1,30,4.8,4) for z in(-17.2,17.2)]); cc.append(M.hull(box((x-7.6,Cc[0]-21.5,ut+.1),(x+7.6,Cc[0]+21.5,ut+13))+cyl((x-7.6,*Cc),(x+7.6,*Cc),18,None,36).trim_by_plane((0,0,1),float(ut+.1)))-cyl((x-9,*Cc),(x+9,*Cc),13.55,None,40)-B); cb.append(B)
        s.add(f'camcaps_{b.id}',b.w(U(cc)),'machined'); s.add(f'capscrews_{b.id}',b.w(U(cb)),'steel')
        # cam cover: a shell with raised camshaft tunnels and coil openings
        top=ut+32; o=M.hull(U([cyl((xa,*(s.K[k]['C']+V(0,2))),(xb,*(s.K[k]['C']+V(0,2))),27,None,40) for k in('in','ex')]+[box((xa,-w2e,ut),(xb,w2i,ut+8))])).trim_by_plane((0,0,1),float(ut+.1)); i=M.hull(U([cyl((xa+3.2,*(s.K[k]['C']+V(0,2))),(xb-3.2,*(s.K[k]['C']+V(0,2))),23.8,None,40) for k in('in','ex')]+[box((xa+3.2,-w2e+3.2,ut-6),(xb-3.2,w2i-3.2,ut+6))])); mid=box((xa-1,-21,ut+20.),(xb+1,19,ut+60)); cv=(o-mid)-(i-mid.translate((0,0,-3.2))-box((xa-1,-24,ut+16.8),(xb+1,22,ut+70))); cv=cv+U([ring((x,s.v0,ut+1),(x,s.v0,ut+21),17.5,13.4,32) for x in xs])-U([cyl((x,s.v0,ut-4),(x,s.v0,ut+30),13.35,None,32) for x in xs]); fl_=box((xa-4,-w2e-5,ut+.1),(xb+4,w2i+5,ut+5))-box((xa+3.2,-w2e+3.2,ut-1),(xb-3.2,w2i-3.2,ut+7)); s.add(f'cover_{b.id}',b.w(cv+fl_),'plastic')
        # ignition coil and spark plug
        s.meta.setdefault('plugs',{})[b.i]=[[round(float(z),3) for z in b.P(x,s.v0,u0+s.apex)] for x in xs]
    pl=[(0,-2.6),(1.2,-2.6),(1.2,1.),(3.6,1.),(3.9,-.6),(5.9,-.6),(5.9,17),(7.8,17),(7.8,19.5),(8.2,20),(8.2,28),(6.6,29.5),(5.2,31),(5.2,54),(2.6,56),(2.6,64),(0,64)]
    s.add('sparkplug',lathe(pl,(0,0,0),(0,0,1),30)+cbox((-1.3,-6.,-4.2),(1.3,.6,-2.9),.3)+cbox((-1.3,-6.,-4.2),(1.3,-4.4,.5),.3),'ceramic',inst='plug'); cl=s.B[0].ut+20-(s.u0+s.apex); s.add('coil',U(cyl((0,0,50),(0,0,cl+2),11,None,26)-cyl((0,0,49),(0,0,66),5.6,None,18),cbox((-13,-19,cl+2),(13,17,cl+26),3),cbox((-8,13,cl+6),(8,32,cl+20),2)),'plasticblack',inst='plug')
