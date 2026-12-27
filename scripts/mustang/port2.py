exec(open('port.py').read().split('# ----')[0])
edit('console.py',[
("from lib import *\nimport lib, dash\nfrom dash import grid_cut, label","from cab import *\nimport lib, dash\nfrom dash import grid_cut"),
("or (-.185<c[0]<.030 and -.082<c[2]<-.030)","or (-.185<c[0]<.030 and -.082<c[2]<-.030) or (-.478<c[0]<-.212 and abs(c[2])<.066)"),
("    for (cx,_) in CUPS:\n","    ctl('console.cupF',f.at(0,CUPS[0][0]+.0375,.001),.072,.072,.006,'disc'); ctl('console.cupR',f.at(0,CUPS[1][0]+.0375,.001),.072,.072,.006,'disc')\n    for (cx,_) in CUPS:\n"),
("    label('gate',f.at(-.0255*1,-.022,.0014),.018,.100)\n","    label('gate',f.at(-.0255*1,-.022,.0014),.018,.100); ctl('shifter.gate',f.at(-.0255,-.022,.0014),.022,.104,.004); shn=at_node('shifter',f.p(.004,.010,-.060),axis=(0,0,1)); shn.__enter__()\n"),
("mesh('knob_cap',rows[-1],[tuple(range(28))],'chrome',None,None,180)","mesh('knob_cap',rows[-1],[tuple(range(28))],'chrome',None,None,180); kf=Fr(P1+ax*.024-fx*.036,(0,0,1),ax); ctl('shifter.knob',kf,.050,.066,.012,back=.070)"),
("box('release',kb.at(0,-.004,0),.022,.016,.0022,'plastic_satin',.0009,.003); label('pm',kb.at(0,-.004,.0024),.018,.013)","rn=at_node('sh_release',kb.o,'shifter',kb.N); rn.__enter__(); box('release',kb.at(0,-.004,0),.022,.016,.0032,'plastic_satin',.0009,.003); rn.__exit__(); ctl('shifter.release',kb.at(0,-.004,.0024),.026,.020,.006); shn.__exit__()"),
("    grid('hb_boot',A(rows)","    hbn=at_node('handbrake',(-.165,topy(-.165)-.010,zc),axis=(0,0,1)); hbn.__enter__(); grid('hb_boot',A(rows)"),
("(.0105,-.0005),(.0118,-.004)],'chrome',24)","(.0105,-.0005),(.0118,-.004)],'chrome',24); q_=Fr(c[17]+V(-.0,.016,0),(1,.10,0),(0,0,-1)); q_=q_ if q_.N[1]>0 else Fr(q_.o,-q_.X,q_.Y); ctl('pbrake.lever',q_,.120,.032,.008,back=.030); ctl('pbrake.button',Fr(c[-1]+V(.004,.004,0),(0,0,1),(-.5,1,0)) if Fr(c[-1],(0,0,1),(-.5,1,0)).N[1]>0 else Fr(c[-1]+V(.004,.004,0),(0,0,-1),(-.5,1,0)),.024,.024,.010,back=.012); hbn.__exit__()"),
("    xs=np.linspace(0,1,34); x0,x1=-.176,-.505; rows=[]","""    # storage under the lid: a lined bin with the second USB port and the power point
    bz,bx0,bx1,by=.0655,-.212,-.478,topy(-.35)-.004; fl=by-.150; ring_=lambda k,y:[V(x,y,z) for x,z in((bx0-k,-bz+k),(bx0-k,bz-k),(bx1+k,bz-k),(bx1+k,-bz+k))]
    grid('bin',A([ring_(0,by+.004),ring_(.002,by-.03),ring_(.006,fl+.01),ring_(.012,fl)]),'carpet',cv=True,smooth=30); mesh('bin_f',ring_(.012,fl),[(0,1,2,3)],'carpet'); plate('bin_r',Fr(((bx0+bx1)/2,by+.001,0),(0,0,1),(1,0,0)),rrect(2*bz+.020,bx0-bx1+.020,.012),.004,'plastic_satin',.0015,2,hole=rrect(2*bz-.002,bx0-bx1-.002,.008)) if Fr((0,0,0),(0,0,1),(1,0,0)).N[1]>0 else plate('bin_r',Fr(((bx0+bx1)/2,by+.001,0),(0,0,-1),(1,0,0)),rrect(2*bz+.020,bx0-bx1+.020,.012),.004,'plastic_satin',.0015,2,hole=rrect(2*bz-.002,bx0-bx1-.002,.008))
    wf=Fr((bx0-.0050,by-.062,0),(0,0,1),(0,1,0)); wf=wf if wf.N[0]<0 else Fr(wf.o,(0,0,-1),(0,1,0)); box('usb2',wf.at(.028,0,0),.024,.014,.003,'satin',.0008,.002,hole=rrect(.0140,.0050,.0004)); label('usb',wf.at(.028,.014,.0004),.012,.006); lathe('sock2',wf.at(-.026,0,0),[(0,.0060),(.0125,.0056),(.0150,.0040),(.0158,0)],'plastic_satin',32); ctl('bin.usb',wf.at(.028,.002,.003),.030,.030,.004); ctl('bin.outlet',wf.at(-.026,0,.006),.032,.032,.004,'disc')
    arn=at_node('armrest',(-.506,topy(-.506)+.010,0),axis=(0,0,1)); arn.__enter__()
    xs=np.linspace(0,1,34); x0,x1=-.176,-.505; rows=[]"""),
(",.036,.013,.005,'plastic_satin',.002,.004)",",.036,.013,.005,'plastic_satin',.002,.004); af=Fr((-.34,topy(-.34)+.078,0),(0,0,1),(1,0,0)); af=af if af.N[1]>0 else Fr(af.o,(0,0,-1),(1,0,0)); ctl('console.armrest',af,.150,.250,.008,back=.030); lf_=Fr((x0+.008,topy(x0)+.030,.002),(0,0,1),(0,1,0)); lf_=lf_ if lf_.N[0]>0 else Fr(lf_.o,(0,0,-1),(0,1,0)); ctl('console.latch',lf_,.042,.020,.006); arn.__exit__()"),
("'rubber',rev=False,smooth=60)","'rubber',rev=False,smooth=60); tf=Fr((.375,topy(.375)-.004,0),(0,0,-1),(1,0,0)); tf=tf if tf.N[1]>0 else Fr(tf.o,(0,0,1),(1,0,0)); ctl('console.tray',tf,.150,.060,.006)"),
])
edit('shell.py',[
("from lib import *\nimport lib, dash\nfrom dash import label","from cab import *\nimport lib, dash"),
("S1=lambda a,b,x:(lambda t:t*t*(3-2*t))(np.clip((np.asarray(x,float)-a)/(b-a),0,1))\n",""),
("filepath='/home/claude/cabin/car.glb'","filepath='/home/claude/cabin/car.glb'"),
("    pad((.615,.395,-.345),.096,.060,rad(38),4);","    for nm,pv,c_,w_,h_,t_ in(('brake',(.71,.72,-.36),(.615,.395,-.345),.096,.060,38),('gas',(.73,.62,-.25),(.640,.385,-.235),.056,.125,34),(None,None,(.650,.375,-.590),.070,.170,44)):\n        f_=Fr(c_,(0,0,1),(sin(rad(t_)),cos(rad(t_)),0)).at(0,0,.008)\n        if nm:\n            with at_node(nm,pv,axis=(0,0,1)): ctl('pedal.'+nm,f_,w_,h_,.008)\n        else: ctl('pedal.rest',f_,w_,h_,.008)\n    n_=at_node('brake'); n_.__enter__(); pad((.615,.395,-.345),.096,.060,rad(38),4);"),
("    pad((.640,.385,-.235)","    n_.__exit__(); n_=at_node('gas'); n_.__enter__(); pad((.640,.385,-.235)"),
("    pad((.650,.375,-.590)","    n_.__exit__(); pad((.650,.375,-.590)"),
("def door(sg):\n","""def door(sg):
    S_='L' if sg<0 else 'R'
    with at_node('dpanel_'+S_,(.598,.5,sg*.888)): door_(sg,S_)
    # lit sill plate on the body side of the opening
    f=Fr((-.02,.2865,sg*.812),(sg,0,0),(0,0,-sg)); f=f if f.N[1]>0 else Fr(f.o,(-sg,0,0),(0,0,-sg)); box('step',f,1.02,.074,.006,'plastic_black',.002,.01); box('stepa',f.at(0,0,.006),.620,.044,.0016,'alu',.0006,.006); label('sill',f.at(0,0,.0078),.300,.030,.0004,'sill'); ctl('door%s.sill'%S_,f.at(0,0,.0076),.62,.050,.006)
def door_(sg,S_):
"""),
("    f=D(.275,.868,.0); plate('dh_b'","    ctl(f'door{S_}.armrest',Fr(w(-.16,.705,.0),D(0,.8).X,(0,.35,-sg)) if Fr(w(-.16,.705,.0),D(0,.8).X,(0,.35,-sg)).N[1]>0 else Fr(w(-.16,.705,.0),-D(0,.8).X,(0,.35,-sg)),.34,.050,.012,back=.02)\n    f=D(.275,.868,.0); plate('dh_b'"),
("    s=[(-.040,.0010)","    s=[(-.040,.0010)") if False else ("box('dh_p',h.at(0,0,-.0002),.100,.032,.0006,'gloss',.0002,.008); s=","box('dh_p',h.at(0,0,-.0002),.100,.032,.0006,'gloss',.0002,.008); ctl(f'door{S_}.handle',h.at(0,0,.0085),.096,.034,.006,back=.008); ihn=at_node('ihandle_'+S_,h.p(.034*fx,0,.001),'dpanel_'+S_); ihn.__enter__(); s="),
("'satin',smooth=45,rev=fx>0)","'satin',smooth=45,rev=fx>0); ihn.__exit__()"),
("lk=f.at(.066*fx,0,.0055); box('lock_b',lk,.016,.036,.0022,'gloss',.0008,.003); label('lock',lk.at(0,0,.0024),.012,.030)","lk=f.at(.066*fx,0,.0055); lkn=at_node('lock_'+S_,lk.o,'dpanel_'+S_,lk.X); lkn.__enter__(); box('lock_b',lk,.016,.036,.0022,'gloss',.0008,.003); label('lock',lk.at(0,0,.0024),.012,.030); lkn.__exit__(); ctl(f'door{S_}.unlock',lk.at(0,.0088,.0022),.018,.0172,.005); ctl(f'door{S_}.lock',lk.at(0,-.0088,.0022),.018,.0172,.005)"),
("box('ph',f.at(0,dy,.001),.248,hh,.0105,'satin',.0040,.004)","box('ph',f.at(0,dy,.001),.248,hh,.0105,'satin',.0040,.004)\n    ctl(f'door{S_}.pull',f.at(0,.006,.0115),.250,.040,.006)"),
("    f=Fr(V(.115,.7135,sg*.720),(1,0,0),(0,0,1)); f=f if f.N[1]>0 else Fr(f.o,(-1,0,0),(0,0,1)); box('ws',f,.092,.040,.003,'gloss',.0012,.006)\n    for q in((-.020,.020) if sg<0 else (0,)): box('wsw',f.at(q,0,.003),.026,.018,.0055,'plastic_satin',.0024,.004)\n","""    f=Fr(V(.150,.7135,sg*.716),(1,0,0),(0,0,-1)); f=f if f.N[1]>0 else Fr(f.o,(1,0,0),(0,0,1)); iy=1 if f.Y[2]*sg<0 else -1   # +Y*iy points into the cabin
    if sg<0:
        box('ws',f.at(-.034,0,0),.066,.052,.003,'gloss',.0012,.006); box('ms',f.at(.040,0,0),.066,.052,.003,'plastic_satin',.0012,.014)
        for id_,y_ in(('L',-.0125*iy),('R',.0125*iy)):
            q=f.at(-.034,y_,.003); 
            with at_node('sw_win'+id_,q.p(0,0,.001),'dpanel_L',(0,0,1)): box('wsw',q,.036,.0190,.0062,'plastic_satin',.0026,.004); label('winsw',q.at(-.004,0,.0062),.014,.008)
            ctl('window.'+id_,q.at(0,0,.006),.038,.0215,.006)
        m=f.at(.040,0,.003); lathe('mring',m.at(-.004,0,0),[(.0165,0),(.0168,.0018),(.0186,.0022),(.0194,.0010),(.0196,0)],'satin',40); 
        with at_node('mirpad',m.p(-.004,0,0),'dpanel_L',m.N): lathe('mpad',m.at(-.004,0,0),[(0,.0042),(.012,.0040),(.0150,.0030),(.0160,0)],'plastic_satin',36); label('mpad',m.at(-.004,0,.0043),.028,.028)
        for id_,x_,y_ in(('up',.0098,0),('dn',-.0098,0),('lt',0,-.0098*iy),('rt',0,.0098*iy)): ctl('mirror.'+id_,m.at(-.004+x_,y_,.0042),.0105 if y_ else .0095,.0105 if x_ else .0095,.004)
        for id_,y_ in(('L',-.0195*iy),('R',.0195*iy)):
            q=m.at(.0235,y_,0)
            with at_node('mirsel_'+id_,q.o,'dpanel_L',q.N): box('msel',q,.0110,.0110,.0032,'plastic_satin',.0009,.002); label('sel'+id_,q.at(0,0,.0033,rz=-pi/2 if iy>0 else pi/2),.009,.009)
            ctl('mirror.'+id_,q.at(0,0,.0032),.0130,.0130,.004)
    else:
        box('ws',f,.066,.040,.003,'gloss',.0012,.006); q=f.at(0,0,.003)
        with at_node('sw_winRp',q.p(0,0,.001),'dpanel_R',(0,0,1)): box('wsw',q,.036,.0200,.0062,'plastic_satin',.0026,.004); label('winsw',q.at(-.004,0,.0062),.014,.008)
        ctl('window.Rp',q.at(0,0,.006),.040,.0240,.006)
    # low storage pocket
    pf=D(-.16,.350,-.004); plate('pock',pf,rrect(.44,.115,.022),.030,'plastic_black',.008,3,hole=rrect(.408,.083,.014)); box('pockb',pf.at(0,0,.0005),.42,.095,.001,'gloss',.0003,.01); box('pockl',pf.at(0,-.022,.018),.41,.040,.010,'plastic_black',.004,.006); ctl(f'door{S_}.pocket',pf.at(0,.0,.030),.44,.115,.004)
"""),
("'grille',40)\n    box('refl'","'grille',40); ctl(f'door{S_}.speaker',f.at(0,0,.006),.156,.156,.005,'disc')\n    box('refl'"),
("    P=[V(.62,.985,sg*.800),V(.40,.985,sg*.812),V(.40,1.012,sg*.808),V(.60,1.045,sg*.775)]; f=Fr(V(.545,1.004,sg*.783),D(0,.8).X,(0,1,0)); lathe('twt',f.at(0,0,-.004),[(.030,-.006),(.029,.003),(.026,.005),(0,.007)],'grille',28)\n    # step plate\n    box('step',Fr((.0,.283,sg*.775),(1,0,0),(0,0,-sg)) if sg>0 else Fr((.0,.283,sg*.775),(-1,0,0),(0,0,-sg)),1.16,.075,.006,'plastic_black',.002,.01); ",
"""    P=A([[V(.60,.984,sg*.803),V(.22,.984,sg*.806)],[V(.60,.990,sg*.800),V(.23,.992,sg*.803)],[V(.575,.998,sg*.797),V(.262,1.012,sg*.797)],[V(.530,1.006,sg*.794),V(.300,1.036,sg*.789)],[V(.480,1.018,sg*.790),V(.335,1.054,sg*.783)],[V(.420,1.040,sg*.785),V(.362,1.062,sg*.780)]])
    P=A([[a+(b-a)*u for u in np.linspace(0,1,8)] for a,b in P]); grid('sail',P,'plastic_black',smooth=60,rev=sg>0); q=(P[2,3]+P[2,4])/2; f=Fr(q+V(0,.004,-sg*.002),D(0,.8).X,(0,1,-sg*.32)); f=f if f.N[2]*sg<0 else Fr(f.o,-f.X,f.Y); lathe('twr',f,[(.0225,0),(.0228,.0026),(.0205,.0038),(.0198,.0010)],'plastic_satin',30); lathe('twt',f,[(.0200,.0012),(.012,.0032),(0,.0040)],'grille',28); ctl(f'door{S_}.tweeter',f.at(0,0,.004),.044,.044,.004,'disc')"""),
("    for sg in(-1,1):\n        z0,z1=.115,.555; P=[]","    for sg in(-1,1):\n        S_='L' if sg<0 else 'R'; vn=at_node('visor_'+S_,(.030,1.306,sg*.335),axis=(0,0,1)); vn.__enter__()\n        z0,z1=.115,.555; P=[]"),
("P[0,1]+V(-.004,.004,sg*.02)],.004,'plastic_satin',8)","""P[0,1]+V(-.004,.004,sg*.02)],.004,'plastic_satin',8)
        a_,b_=P[5,3],P[5,4]; nx=nrm(b_-a_); vf=Fr((a_+b_)/2+V(0,-.0005,0),(0,0,1),nx); vf=vf if vf.N[1]<0 else Fr(vf.o,(0,0,-1),nx); ctl('roof.visor'+S_,vf.at(0,0,0),.40,.110,.006)
        a_,b_=P[5,7],P[5,8]; mid_=P[5].mean(0)+V(0,.0085,0); hf=Fr(mid_,(0,0,1),-nx); hf=hf if hf.N[1]>0 else Fr(mid_,(0,0,-1),-nx); box('vmf',hf,.170,.072,.003,'plastic_satin',.001,.006); box('vmg',hf.at(0,0,.0030),.140,.050,.0006,'mirror',.0002,.003)
        with at_node('vanity_'+S_,hf.p(0,.030,.0036),'visor_'+S_,(0,0,1)): box('vmc',hf.at(0,0,.0036),.150,.060,.0026,'headliner_l',.001,.005)
        ctl('roof.vanity'+S_,hf.at(0,0,.006),.150,.060,.006); vn.__exit__()"""),
("    for x in(-.040,.040): box('lamp',f.at(x,-.022,.016),.052,.046,.0014,'lampw',.0005,.010)\n    box('ohs',f.at(0,.040,.016),.060,.020,.002,'plastic_satin',.0008,.004)","""    fs=1 if f.X[2]>0 else -1
    for S_,x in(('L',-.040*fs),('R',.040*fs)):
        box('lampr',f.at(x,.030,.0155),.062,.050,.0016,'plastic_satin',.0008,.012); box('lamp',f.at(x,.030,.0160),.052,.040,.0024,'lamp_'+S_,.0010,.010); ctl('roof.map'+S_,f.at(x,.030,.018),.056,.044,.005)
    with at_node('glasses',f.p(0,-.062,.012),axis=(0,0,1)):
        box('ohg',f.at(0,-.034,.0155),.118,.056,.0034,'plastic_satin',.0014,.010); box('ohgt',f.at(0,-.034,-.024),.100,.044,.038,'felt' if 'felt' in lib.MATS else 'rubber',.002,.006,back=True)
    ctl('roof.glasses',f.at(0,-.034,.019),.118,.056,.005)"""),
("    bk=ccw(o); m=len(bk);","    mn=at_node('mirror',f.p(0,0,-.040)); mn.__enter__(); ctl('roof.mirror',f.at(0,0,.003),.246,.062,.005); bk=ccw(o); m=len(bk);"),
("inset(o,.004),.0012,'mirror',.0003,1)\n","inset(o,.004),.0012,'mirror',.0003,1); mn.__exit__()\n"),
("box('tongm',f.at(0,-.034,.002),.024,.040,.0025,'chrome',.0008,.002)","box('tongm',f.at(0,-.034,.002),.024,.040,.0025,'chrome',.0008,.002); ctl('belt.'+('L' if sg<0 else 'R'),f.at(0,-.008,.008),.056,.075,.006)"),
])
# ---- seats: body / backrest / headrest / switches as separate nodes
s=open('/home/claude/cabin/seats.py').read()
def R(a,b,c=1):
    global s
    assert s.count(a)==c,(s.count(a),a[:90]); s=s.replace(a,b)
R("from lib import *\n","from cab import *\n")
R("def front_seat(zc,side):\n","def front_seat(zc,side):\n    S_='L' if side<0 else 'R'\n    with at_node('seat_'+S_,(0,.25,zc)): front_seat_(zc,side,S_)\ndef front_seat_(zc,side,S_):\n")
R("    # centre line of the front surface (x,y); t runs bottom -> top\n","    bn=at_node('back_'+S_,(-.196,.436,zc),'seat_'+S_,(0,0,1)); bn.__enter__()\n")
R("    # ---------- headrest: tapered pad on two posts ----------\n","    ctl(f'seat{S_}.back',Fr((-.215,.80,zc),(0,0,1),(-.32,1,0)) if Fr((0,0,0),(0,0,1),(-.32,1,0)).N[0]>0 else Fr((-.215,.80,zc),(0,0,-1),(-.32,1,0)),.28,.30,.030,back=.05)\n    # ---------- headrest: tapered pad on two posts ----------\n")
R("hh=.198\n","hh=.198; hn=at_node('headrest_'+S_,base,'back_'+S_,up); hn.__enter__(); hf_=Fr(base+up*.10+fw*.030,(0,0,1),up); hf_=hf_ if hf_.N[0]>0 else Fr(hf_.o,(0,0,-1),up); ctl(f'seat{S_}.head',hf_,.215,.165,.012,back=.07)\n")
R("    # ---------- cushion ----------\n","    hn.__exit__(); bn.__exit__(); ctl(f'seat{S_}.cushion',Fr((.08,.490,zc),(0,0,1),(1,.12,0)) if Fr((0,0,0),(0,0,1),(1,.12,0)).N[1]>0 else Fr((.08,.490,zc),(0,0,-1),(1,.12,0)),.30,.36,.030,back=.03)\n    # ---------- cushion ----------\n")
R("            plate('lever',","            with at_node('lever_'+S_,(-.150,.398,zc+sg*.264),'seat_'+S_,(0,0,1)): plate('lever',")
R("            plate('sw',Fr((.142,.355,zc+sg*.268),f.X,f.Y),","            lf_=Fr((-.09,.402,zc+sg*.276),f.X,f.Y); ctl(f'seat{S_}.recline',lf_,.150,.040,.006); sf_=Fr((.142,.355,zc+sg*.276),f.X,f.Y)\n            ctl(f'seat{S_}.slide',sf_,.068,.028,.006)\n            if S_=='L':\n                lb=Fr((.080,.348,zc+sg*.268),f.X,f.Y); ctl('seatL.lumbar',lb.at(0,0,.006),.028,.030,.006); lathe('lumb',lb,[(0,.0055),(.0095,.0055),(.0115,.0040),(.0120,0)],'plastic_satin',28); label('lumbar',lb.at(0,0,.0056),.018,.018)\n            with at_node('sw_seat'+S_,(.142,.355,zc+sg*.268),'seat_'+S_): plate('sw',Fr((.142,.355,zc+sg*.268),f.X,f.Y),")
R("tube('stalk',[q.p(0,-.04,0)","ctl('buckle.'+S_,Fr(q.p(0,.030,.012),q.X,q.Y) if False else top.at(0,0,.002),.040,.026,.008,back=.03); tube('stalk',[q.p(0,-.04,0)")
open('seats.py','w').write(s)
# ---- artwork
s=open('/home/claude/cabin/art.py').read().replace("/home/claude/cabin/","/home/claude/mus/")
R("x,y=pod(0,1); txt(c,'RES',x,y-1.9,2.9); txt(c,'+',x,y+2.2,4); x,y=pod(1,1); txt(c,'SET',x,y-1.9,2.9); ln(c,[(x-1.2,y+2.4),(x+1.2,y+2.4)],.5); x,y=pod(2,1); swheel(c,x,y,2.5,W); x,y=pod(3,1); txt(c,'CNCL',x,y,2.7)","x,y=pod(0,1); txt(c,'SET',x,y-1.9,2.9); txt(c,'+',x,y+2.2,4); x,y=pod(1,1); txt(c,'RES CNCL',x,y,2.35,sx=.92); x,y=pod(2,1); txt(c,'SET',x,y-1.9,2.9); ln(c,[(x-1.2,y+2.4),(x+1.2,y+2.4)],.5); x,y=pod(3,1); txt(c,'ON OFF',x,y,2.5,sx=.95)")
i=s.index("def L_voice(c):"); j=s.index("def L_turn(c)"); s=s[:i]+"""def handset(c,x,y,r): c.set_source_rgba(*W); c.set_line_width(1.15); c.set_line_cap(cairo.LINE_CAP_ROUND); c.new_path(); c.arc(x+1.2,y-1.2,r,rad(70),rad(200)); c.stroke()
def L_voice(c):
    x,y=pod(1,-1); handset(c,x,y,3.0); x,y=pod(0,-1); circ(c,x-2.6,y-.6,.95); [circ(c,x-1.2,y-.6,r,.42,W,-46,46) for r in(1.9,3.2,4.4)]; x,y=pod(3,-1); c.save(); c.translate(x,y); c.rotate(rad(135)); c.scale(.92,.92); handset(c,-1.2,1.2,2.8); c.restore(); x,y=pod(2,-1); txt(c,'M',x,y,3.6)
def L_mpad(c): [fl(c,[(dx*11.2,dy*11.2),(dx*8.2-dy*1.9,dy*8.2-dx*1.9),(dx*8.2+dy*1.9,dy*8.2+dx*1.9)]) for dx,dy in((1,0),(-1,0),(0,1),(0,-1))]
def L_trunk(c): ln(c,[(-6,1.6),(-5.6,-.4),(-2.4,-.8),(-.6,-2.6),(2.4,-2.6),(3.6,-1)],.55); ln(c,[(-6,1.6),(5.8,1.6),(5.8,-.6),(3.6,-.9)],.55); circ(c,-3.4,1.7,1.0); circ(c,3.2,1.7,1.0); ln(c,[(3.7,-1.2),(6.4,-4.2)],.7)
def L_hood(c): ln(c,[(-11,3),(-10,-.6),(-4,-1.4),(-1,-4.6),(5,-4.6),(9,-1),(11,0),(11,3)],.8,W,True); ln(c,[(-10,-1.4),(-4.6,-6.2)],1.0); circ(c,-6,3,1.7); circ(c,6.4,3,1.7)
def L_winsw(c): ln(c,[(-5,2.2),(-3.4,-2.2),(3.4,-2.2),(5,2.2)],.5,W,True)
def L_lumbar(c): ln(c,[(-2,-6),(-1,0),(1,4),(5,4.4)],1.1); fl(c,[(-4.4,-1),(-4.4,3),(-6.6,1)]); fl(c,[(3,-1.6),(3,1.8),(5.2,.1)])
def L_sill(c):
    txt(c,'MUSTANG',0,0,17,(.97,.98,1),track=.34)
"""+s[j:]
R("def L_lightbtns(c): beam(c,-32,-9,2.2,-1); ln(c,[(-37.4,-12),(-34.6,-6)],.4); txt(c,'0',-31.5,9,4.2,W); beam(c,33,-9,2.2,1); circ(c,33,9,1.6,.4); [ln(c,[(33+2.2*cos(a),9+2.2*sin(a)),(33+3.0*cos(a),9+3.0*sin(a))],.4) for a in np.linspace(0,2*pi,8,endpoint=False)]",
"def L_lightbtns(c):\n    beam(c,-31.4,0,2.3,-1); ln(c,[(-36.6,-3.2),(-34.2,3.2)],.45)\n    for y,s_ in((-10.5,1.25),(10.5,.8)): circ(c,33.5,y,1.5*s_,.45); [ln(c,[(33.5+2.2*s_*cos(a),y+2.2*s_*sin(a)),(33.5+3.3*s_*cos(a),y+3.3*s_*sin(a))],.45) for a in np.linspace(0,2*pi,8,endpoint=False)]")
R("lock=(12,30,","trunk=(18,12,L_trunk),hood=(30,16,L_hood),winsw=(14,8,L_winsw),mpad=(28,28,L_mpad),selL=(9,9,lambda c:txt(c,'L',0,0,5.4)),selR=(9,9,lambda c:txt(c,'R',0,0,5.4)),lumbar=(18,18,L_lumbar),sill=(300,30,L_sill),lock=(12,30,")
R("it.append(('sync',174,104.5,lambda c:sync(c,174,104.5))); ","")
R("KS=dict(","KS=dict(sill=3.4,")
open('art.py','w').write(s)
s=open('build.py').read() if False else open('/home/claude/cabin/build.py').read()
s=s.replace("from lib import *\nimport lib","from cab import *\nimport lib,cab").replace("/home/claude/cabin/","/home/claude/mus/").replace("M('gloss'","M('felt',(.014,.014,.015),0,1); M('halo',(.02,.02,.022),0,.4); M('lamp_L',(.42,.42,.40),0,.3); M('lamp_R',(.42,.42,.40),0,.3); M('sill',(1,1,1),0,.5); M('tell',(.01,.01,.012),0,.3); M('info',(.01,.01,.012),0,.12); M('prnds',(.01,.01,.012),0,.12); M('sync',(.01,.01,.012),0,.12)\nM('gloss'").replace(" M('info',(.01,.01,.012),0,.12); M('mirror'"," M('mirror'").replace("tot=0\n","cab._flush(); tot=0\n",1).replace("print('OBJECTS'","print('nodes',len(NODE),'controls',len(CTL),'labels',len(LAB)); print('OBJECTS'")
open('build.py','w').write(s)
