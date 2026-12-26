from cab import *
from mathutils import Vector
from mathutils.bvhtree import BVHTree
def lining():
    from grow import T,SN,lab,names,mi,FC
    ix=np.where(np.isin(mi,[names.index('gb_light_grey')]))[0]; k=lab[ix[np.argmin(((FC[ix]-A((-.4,1.235,0)))**2).sum(1))]]; q=np.where(lab==k)[0]; v=T[q].reshape(-1,3); n=SN[q].reshape(-1,3); key=np.round(np.concatenate([v*1e4,n*60],1)).astype(np.int64); _,i,inv=np.unique(key,axis=0,return_index=True,return_inverse=True); inv=inv.ravel().reshape(-1,3); ok=(inv[:,0]!=inv[:,1])&(inv[:,1]!=inv[:,2])&(inv[:,0]!=inv[:,2]); lib.LIN=BVHTree.FromPolygons([Vector(p) for p in v],[(3*a,3*a+1,3*a+2) for a in range(len(q))]); o=mesh('lining',v[i],[tuple(t) for t in inv[ok]],'headliner',smooth=60); return o
def under(x,z,y0=1.0):
    h=lib.LIN.ray_cast(Vector((x,y0,z)),Vector((0,1,0)),.6); return h[0].y if h[0] is not None else 1.22
def down(x,z,dx=.02): # frame on the headliner looking down, X to the car's right as seen by someone facing forward, Y forward
    y=under(x,z); t=nrm(V(2*dx,under(x+dx,z)-under(x-dx,z),0)); f=Fr((x,y,z),(0,0,1),-t); return f if f.N[1]<0 else Fr((x,y,z),(0,0,1),t)
def build():
    lining()
    # ---- overhead console: two map lights, SOS and i keys, DOOR switch, microphone, airbag lamp
    xc=-.012; f=down(xc,0); f=Fr(f.o+f.N*.0,f.X,f.Y); print('overhead',f.o.round(3),f.N.round(2),f.Y.round(2)); lib.OH=f; yv=f.Y  # Y points rearward here or forward; keep readable from the seat
    plate('oh',f.at(0,0,-.012),rpoly([(-.105,.070),(.105,.070),(.098,-.075),(-.098,-.075)],.022,6),.030,'plastic_black',.008,4)
    q=f.at(0,0,.018); lib.OHF=q
    for sg,S in((-1,'L'),(1,'R')): c=q.at(sg*.0580,.0320,0); plate('ml_r',c,rrect(.0820,.0520,.010,5),.0026,'plastic_satin',.0012,2,hole=rrect(.0740,.0440,.007,5)); plate('ml_'+S,c,rrect(.0750,.0450,.007,5),.0022,'lamp_'+S,.0009,2); label('mapl',c.at(sg*0,-.0165,.0026),.0120,.0060); ctl('roof.map'+S,c,.0800,.0500,.010)
    c=q.at(0,-.0130,0); box('oh_s',c,.1900,.0180,.0016,'gloss',.0006,.003)
    for x,k,m in((-.0650,'sos','key_red'),(-.0270,'info','key_blue')): p=c.at(x,0,.0014); box('k',p,.0330,.0130,.0030,m,.0010,.002); label(k,p.at(0,0,.0034),.0290,.0100); ctl('roof.'+k,p,.0360,.0170,.010)
    p=c.at(.0520,0,.0014); box('ds_s',p,.0560,.0110,.0008,'void',.0002,.002); label('doorsw',p.at(0,-.0125,.0002),.0600,.0060)
    with at_node('doorswitch',p.o,axis=p.X): box('ds',p.at(0,0,.0006),.0190,.0100,.0042,'plastic_satin',.0014,.002); [box('dsr',p.at(-.004+.004*i,0,.0046),.0010,.0080,.0006,'satin',.0002,.0003) for i in range(3)]
    for i,k in enumerate(('off','door','on')): ctl('roof.door'+k,p.at(-.0190+.0190*i,0,0),.0185,.0170,.010)
    for i in range(3): [lathe('mic',q.at(-.020+.005*j,.0400-.004*i,0),[(0,.0003),(.0013,.0003),(.0016,0)],'void',8) for j in range(9)]
    p=q.at(0,-.0480,0); box('ab',p,.1100,.0170,.0018,'gloss',.0007,.003); label('airbag',p.at(0,0,.0022),.1000,.0130); ctl('roof.airbag',p,.1100,.0190,.008)
    # ---- visors on their hinges, vanity mirror under a cover
    for sg,S in((-1,'L'),(1,'R')):
        zc=sg*.345; h=under(.062,zc)-.012; r=under(-.075,zc)-.014; 
        with at_node('visor_'+S,(.066,h,zc),axis=(0,0,1)):
            P=[]; 
            for u in np.linspace(-1,1,14):
                row=[]; e=1-.10*abs(u)**6
                for v,n in((0,0),(.03,-.0055),(.12,-.0075),(.5,-.0085),(.88,-.0075),(.97,-.0055),(1,0),(.97,.0040),(.5,.0055),(.03,.0040)): row.append(V(.066-.150*v*e,h+(r-h)*v+n,zc+u*.172))
                P.append(row)
            P=A(P); sheet('vis',P,'headliner_l',cv=True,smooth=60); [mesh('vis_e',P[k],[tuple(range(10)) if rv else tuple(reversed(range(10)))],'headliner_l') for k,rv in((0,True),(-1,False))]
            Yf=nrm(V(-.150,r-h,0)); g=Fr(V(.066-.078,(h+r)/2-.0090,zc),(0,0,1),Yf); g=g if g.N[1]<0 else Fr(g.o,(0,0,-1),Yf); lib.VIS=g
            ctl('roof.visor'+S,g.at(0,0,-.004),.34,.145,.006,back=.0125)
            t_=Fr(V(.066-.078,(h+r)/2+.0050,zc),(0,0,1),-Yf); t_=t_ if t_.N[1]>0 else Fr(t_.o,(0,0,-1),-Yf)   # the mirror sits on the face that is hidden against the headliner until the visor comes down
            box('van_f',t_,.124,.078,.0020,'plastic_black',.0008,.006); box('van_m',t_.at(0,-.002,.0012),.100,.056,.0008,'mirror',.0002,.003); ctl('roof.vanity'+S,t_,.124,.078,.010)
            with at_node('vanity_'+S,t_.p(0,.034,.0022),'visor_'+S,axis=t_.X): box('van_c',t_.at(0,0,.0018),.114,.068,.0024,'plastic_black',.001,.005); box('van_t',t_.at(0,-.0300,.0034),.020,.0040,.0020,'plastic_satin',.0008,.001)
        tube('visp',[V(.066,h,zc-.175),V(.066,h,zc+.175)],.0042,'plastic_satin',8)
    # ---- day/night mirror on its stalk
    o=V(.178,1.128,0); X=nrm(V(-.0,0,1)); Yv=nrm(V(.10,1,0)); m=Fr(o,X,Yv); lib.MIR=m; mt=V(.232,under(.20,0)-.004,0)
    lathe('mm',Fr((.228,1.196,0),(0,0,1),nrm(V(1,.55,0))),[(0,.012),(.014,.011),(.020,.006),(.022,-.002)],'plastic_black',26); tube('mst',spline([(.224,1.190,0),(.212,1.170,0),(.198,1.145,0),(.192,1.132,0)],10),.0075,'plastic_black',12)
    with at_node('mirror',(.192,1.130,0),axis=(0,0,1)):
        ol=rpoly([(-.118,.024),(-.100,.034),(.100,.034),(.118,.024),(.114,-.026),(.100,-.034),(-.100,-.034),(-.114,-.026)],.014,5); plate('mh',m.at(0,0,-.020),ol,.022,'plastic_black',.006,4,back=True); plate('mg',m.at(0,0,.0016),inset(ol,.0050),.0008,'mirror',.0002,1); ctl('roof.mirror',m,.232,.066,.008,back=.012)
        with at_node('mirrortab',m.p(0,-.034,-.006),'mirror',axis=X): box('mt',m.at(0,-.040,-.010),.026,.016,.007,'plastic_black',.002,.003,back=True); ctl('roof.mirrortab',m.at(0,-.041,-.004),.036,.020,.012,back=.012)
