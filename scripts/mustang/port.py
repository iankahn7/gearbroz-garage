import re
def edit(f,subs):
    s=open('/home/claude/cabin/'+f).read()
    for a,b in subs:
        assert s.count(a)==1,(f,s.count(a),a[:90]); s=s.replace(a,b)
    open(f,'w').write(s)
# ---------------------------------------------------------------- dash
edit('dash.py',[
("from lib import *\nimport lib\nZC=-.385                       # driver centreline (wheel, column, cluster)\nLAB=[]                         # decals: (key, frame, w, h, mat)\ndef label(key,fr,w,h,n=.0004,mat='decal'): LAB.append((key,fr.at(0,0,n),w,h,mat))\n","from cab import *\nimport lib\n"),
("def round_vent(fr,R):","def round_vent(fr,R,id):"),
("    f=fr.at(0,0,-.012,rz=rad(-7)); r=R-.012\n    for y in(-.019,0,.019):","    ctl('vent.'+id,fr.at(0,0,-.004),2*R-.012,2*R-.012,.012,'disc'); nd=at_node('vent_'+id,fr.p(0,0,-.014)); nd.__enter__(); f=fr.at(0,0,-.012,rz=rad(-7)); r=R-.012\n    for y in(-.019,0,.019):"),
("    box('tab',f.at(0,0,.006),.016,.0060,.0035,'satin',.0010,.0015)\ndef slat_vent(fr,w,h,n=4):","    box('tab',f.at(0,0,.006),.016,.0060,.0035,'satin',.0010,.0015); nd.__exit__()\ndef slat_vent(fr,w,h,n,id):"),
("    for i in range(n): box('sl',fr","    ctl('vent.'+id,fr.at(0,0,-.002),w,h,.010); nd=at_node('vent_'+id,fr.p(0,0,-.016)); nd.__enter__()\n    for i in range(n): box('sl',fr"),
("    box('svt',fr.at(0,0,.000),.034,.0075,.0045,'satin',.0014,.002)","    box('svt',fr.at(0,0,-.004),.034,.0075,.0045,'satin',.0014,.002); nd.__exit__()"),
("    for f in vf: round_vent(f,VR)","    for f,q in zip(vf,('CL','CC','CR')): round_vent(f,VR,q)"),
("label('plaque',pf.at(0,0,.0040),.066,.0215)","label('plaque',pf.at(0,0,.0040),.066,.0215); ctl('dash.plaque',pf.at(0,0,.004),.074,.029,.003)"),
(".128,.044,4); slat_vent",".128,.044,4,'R'); slat_vent"),(".128,.050,4)",".128,.050,4,'L')"),
("    k=lf.at(.002,0,.004); lathe('lk',k","    for id_,x_,y_,h_ in(('lights.fog',-.0325,0,.040),('dimmer.up',.0335,.0105,.0195),('dimmer.dn',.0335,-.0105,.0195)):\n        q=lf.at(x_,y_,.0040)\n        with at_node('k_'+id_.replace('.',''),q.o,axis=q.N): box('lkey',q,.0185,h_,.0016,'plastic_satin',.0007,.0016)\n        ctl(id_,q.at(0,0,.0016),.0185,h_,.004)\n    k=lf.at(.002,0,.004); ctl('lights.knob',k.at(0,0,.010),.046,.046,.006,'disc',back=.008); lk_n=at_node('knob_lights',k.o,axis=k.N); lk_n.__enter__(); lathe('lk',k"),
("label('lightsw',k.at(0,0,.0102),.032,.032); label('lightbtns',lf.at(0,0,.0044),.084,.044)","lk_n.__exit__(); label('lightsw',k.at(0,0,.0102),.032,.032); label('lightbtns',lf.at(0,0,.0058),.084,.044)"),
("(.0732,.010),(.0735,-.004)]],'satin',72)","(.0732,.010),(.0735,-.004)]],'satin',72)\n        lathe('halo',f,[(r*.921,z) for r,z in[(.0572,-.0145),(.0580,-.0098),(.0590,-.0060)]],'halo',72)"),
("LAB.append(('tach' if sg<0 else 'speedo',f.at(0,0,-.0292),.0994,.0994,'dial'))","LAB.append(('tach' if sg<0 else 'speedo',f.at(0,0,-.0292),.0994,.0994,'dial','cabin')); LAB.append(('tellL' if sg<0 else 'tellR',f.at(0,0,-.0286),.0994,.0994,'tell','cabin')); screen('dialL' if sg<0 else 'dialR',f.at(0,0,-.0270),.0994,.0994) if False else None\n        ctl('g.tach' if sg<0 else 'g.speed',f.at(0,0,-.0292),.0990,.0990,.0100,'disc'); ctl('g.coolant' if sg<0 else 'g.fuel',f.at(0,-.0330,-.0290),.0420,.0230,.0115); ctl('g.redline',f.at(.0430*cos(rad(-9)),.0430*sin(rad(-9)),-.0290,rz=rad(-9)),.0120,.0240,.0112) if sg<0 else ctl('g.kmh',f.at(0,.0145,-.0290),.0300,.0090,.0112)"),
("LAB.append(('info',b.at(0,0,.0012),.0935,.0535,'panel')); LAB.append(('prnds',C.at(0,-.0195,.0004),.070,.012,'panel'))","screen('info',b.at(0,0,.0012),.0935,.0535,0); screen('prnds',C.at(0,-.0195,.0004),.070,.012,0)"),
("    low('glove',.212","    gb_n=at_node('glovebox',(.588,.570,.456)); gb_n.__enter__()\n    low('glove',.212"),
("grid('gl_e',A([[V(x,y,z),V(x+.022,y+.004,z)] for x,y in c]),'plastic_black',rev=z<.3)","grid('gl_e',A([[V(x,y,z),V(x+.022,y+.004,z)] for x,y in c]),'plastic_black',rev=z<.3)\n    tb=[(.505,.768),(.512,.700),(.545,.632),(.590,.600),(.640,.612),(.655,.680),(.660,.745)]; grid('gl_tub',A([[V(x,y,z) for z in np.linspace(.235,.678,6)] for x,y in tb]),'carpet',smooth=70)\n    for z_ in(.235,.678): mesh('gl_ts',[V(x,y,z_) for x,y in tb],[tuple(range(len(tb)))],'carpet')\n    box('manual',Fr((.600,.625,.44),(0,0,1),(1,-.1,0)),.20,.10,.022,'leather_black',.003,.006); gb_n.__exit__(); gf=Fr((.4875,.725,.456),(0,0,1),(-.13,1,0)); ctl('glovebox',gf,.47,.105,.006)"),
("lathe('lock',lk.at(0,0,.010),[(0,.0012),(.0055,.0012),(.0062,.0022),(.0085,.0022),(.0092,0)],'metal_dark',24)","lathe('lock',lk.at(0,0,.010),[(0,.0012),(.0055,.0012),(.0062,.0022),(.0085,.0022),(.0092,0)],'metal_dark',24); ctl('glovebox.lock',lk.at(0,0,.010),.032,.038,.006)"),
("box('trunk_rel',Fr((.4895,.744,-.500),(0,0,1),(-.02,1,0)),.024,.018,.003,'plastic_satin',.001,.002)","""tr=Fr((.4895,.744,-.500),(0,0,1),(-.02,1,0)); box('trunk_b',tr,.032,.026,.0016,'gloss',.0006,.003)
    with at_node('btn_trunk',tr.o,axis=tr.N): box('trunk_rel',tr.at(0,0,.0012),.024,.018,.0032,'plastic_satin',.001,.002); label('trunk',tr.at(0,0,.0046),.018,.012)
    ctl('trunk',tr.at(0,0,.003),.030,.024,.006)
    hr=Fr((.512,.655,-.690),(0,0,1),(-.30,1,0))
    with at_node('lever_hood',hr.p(0,.02,0),axis=(0,0,1)): box('hoodl',hr,.062,.030,.012,'plastic_satin',.003,.005,back=True); label('hood',hr.at(0,0,.0124),.030,.016)
    ctl('hood',hr.at(0,0,.012),.064,.034,.006)"""),
("    # audio shelf\n","    # audio shelf\n"),
("LAB.append(('sync',f.at(0,0,.0036),.174,.1045,'panel'))","screen('sync',f.at(0,0,.0036),.174,.1045,0)"),
("        k=f.at(sg*.108,.0005,.0085); n=120;","        k=f.at(sg*.108,.0005,.0085); ctl('audio.'+l,k.at(0,0,.014),.046,.046,.006,'disc',back=.010); kn=at_node('knob_'+l,k.o,axis=k.N); kn.__enter__(); n=120;"),
("'metal_dark',.0002,.0005)\n        for i in range(6): box('grl'","'metal_dark',.0002,.0005)\n        kn.__exit__()\n        for i in range(6): box('grl'"),
("        for sy_ in(-1,1): plate('akey',kb.at(sx_*.0290,sy_*.0066,.003)","""        for sy_ in(-1,1):
          aid={(-1,1):'prev',(1,1):'next',(-1,-1):'play',(1,-1):'sound'}[(sx_,sy_)]; ctl('audio.'+aid,kb.at(sx_*.0290,sy_*.0066,.0064),.0350,.0114,.004)
          with at_node('k_a'+aid,kb.p(sx_*.029,sy_*.0066,.003),axis=kb.N): plate('akey',kb.at(sx_*.0290,sy_*.0066,.003)"""),
("    box('akp',kb.at(0,0,.003),.0280,.0150,.0046,'plastic_satin',.0012,.002);","    ctl('audio.power',kb.at(0,0,.0076),.0276,.0146,.005)\n    with at_node('k_apower',kb.p(0,0,.003),axis=kb.N): box('akp',kb.at(0,0,.003),.0280,.0150,.0046,'plastic_satin',.0012,.002)\n   "),
("        k=f.at(sg*.0482,0,.0016); n=60; rows=[]","        q_='L' if sg<0 else 'R'; k=f.at(sg*.0482,0,.0016); ctl(f'temp{q_}.up',k.at(0,.0096,.012),.0110,.0180,.004); ctl(f'temp{q_}.dn',k.at(0,-.0096,.012),.0110,.0180,.004); rn=at_node('rock_'+q_,k.p(0,0,-R_ROCK),axis=k.X); rn.__enter__(); n=60; rows=[]"),
("box('rmark',r,.0072,.0030,.0008,'satin',.0003,.0006)\n","box('rmark',r,.0072,.0030,.0008,'satin',.0003,.0006); rn.__exit__()\n"),
("o=[(.0600,y0),(xo(y0),y0),(xo(y1),y1),(.0600,y1)]; plate('skey'","""o=[(.0600,y0),(xo(y0),y0),(xo(y1),y1),(.0600,y1)]; sid=('heat' if t==0 else 'cool')+q_; wd=xo((y0+y1)/2)-.060; ctl('seat.'+sid,f.at(sg*(.060+wd/2),(y0+y1)/2,.0050),wd-.001,.0170,.004)
            with at_node('k_'+sid,f.p(sg*.075,(y0+y1)/2,.0016),axis=f.N): plate('skey'"""),
("            if i==1 and y==0: box('fan',f.at(x,y,.0016),.0282,.0138,.0062,'plastic_satin',.0014,.002)\n            else: box('ckey',f.at(x,y,.0016),w-.0009,h,.0034,'plastic_satin',.0009,.0010)","""            if i==1 and y==0:
                with at_node('k_fan',f.p(0,0,.002),axis=f.Y): box('fan',f.at(x,y,.0016),.0282,.0138,.0062,'plastic_satin',.0014,.002)
                ctl('climate.fandn',f.at(-.0072,0,.0078),.0136,.0136,.005); ctl('climate.fanup',f.at(.0072,0,.0078),.0136,.0136,.005)
            else:
                cid=(('maxdef','def','rdef'),('power','','recirc'),('maxac','ac','auto'))[i][0 if y>0 else 1 if y==0 else 2]; ctl('climate.'+cid,f.at(x,y,.0050),w-.001,h,.004)
                with at_node('k_c'+cid,f.p(x,y,.0016),axis=f.N): box('ckey',f.at(x,y,.0016),w-.0009,h,.0034,'plastic_satin',.0009,.0010)"""),
("k=f.at(-.0670,.0005,.0008); lathe('st_ring'","k=f.at(-.0670,.0005,.0008); ctl('start',k.at(0,0,.0086),.0320,.0320,.006,'disc',back=.008); lathe('st_ring'"),
("lathe('st_btn',k,[(0,.0086),(.0090,.0084),(.0120,.0078),(.0128,.0062)],'alu',48); label('start',k.at(0,0,.0088),.0215,.0215)","sn=at_node('btn_start',k.o,axis=k.N); sn.__enter__(); lathe('st_btn',k,[(0,.0086),(.0090,.0084),(.0120,.0078),(.0128,.0062)],'alu',48); label('start',k.at(0,0,.0088),.0215,.0215); sn.__exit__()"),
("        k=f.at(x,.0020,.0008); t=np.linspace","        k=f.at(x,.0020,.0008); ctl('tg.'+l,k.at(0,-.0010,.0098),.0200,.0240,.006,back=.006); tn=at_node('tg_'+l,k.p(0,0,0),axis=k.X); tn.__enter__(); t=np.linspace"),
("k.X,k.Y*.86-k.N*.42),.0170,.0085)","k.X,k.Y*.86-k.N*.42),.0170,.0085); tn.__exit__()"),
("label('usb',f.at(-.057,-.004,.0012),.010,.005); lathe('sock',f.at(.0565,.000,.001),[(0,.0050),(.0125,.0046),(.0145,.0034),(.0152,0)],'plastic_satin',36)","label('usb',f.at(-.057,-.004,.0012),.010,.005); lathe('sock',f.at(.0565,.000,.001),[(0,.0050),(.0125,.0046),(.0145,.0034),(.0152,0)],'plastic_satin',36); ctl('console.usb',f.at(-.057,.005,.002),.024,.020,.005); ctl('console.outlet',f.at(.0565,0,.004),.031,.031,.005,'disc')"),
("[(0,.006),(.007,.005),(.011,.0015),(.012,0)],'plastic_satin',20)","[(0,.006),(.007,.005),(.011,.0015),(.012,0)],'plastic_satin',20); ctl('dash.sensor',Fr((.70,.970,.10),(0,0,1),(1,0,0)),.030,.030,.006,'disc')"),
])
s=open('dash.py').read(); s=s.replace("def build():","R_ROCK=.0122\ndef build():",1); open('dash.py','w').write(s)
# ---------------------------------------------------------------- wheel
s=open('/home/claude/cabin/wheel.py').read()
s=s.replace("from lib import *\nimport lib, dash, cv2","from cab import *\nimport lib, dash, cv2").replace("ZC=dash.ZC\n","").replace("/home/claude/cabin/pony.png","/home/claude/mus/pony.png").replace("dash.label","label")
s=s.replace("def build():\n    a=rad(24)","def build():\n    with at_node('column',(.565,.800,ZC)): build_()\ndef build_():\n    a=rad(24)")
def R(a,b):
    global s
    assert s.count(a)==1,(s.count(a),a[:90]); s=s.replace(a,b)
R("for x,y,w,h in((0,.0098,.030,.0070),(0,-.0098,.030,.0070),(-.0185,0,.0080,.0205),(.0185,0,.0080,.0205),(0,0,.0235,.0105)): box('wkey',f.at(x,y,0),w,h,.0026,'plastic_satin',.0008,.0014)","""ks=('volup','voldn','prev','next','mute') if mx<0 else ('up','down','left','right','ok')
        for id_,(x,y,w,h) in zip(ks,((0,.0098,.030,.0070),(0,-.0098,.030,.0070),(-.0185,0,.0080,.0205),(.0185,0,.0080,.0205),(0,0,.0235,.0105))):
            with at_node('w_'+id_,f.p(x,y,0),'column',f.N): box('wkey',f.at(x,y,0),w,h,.0026,'plastic_satin',.0008,.0014)
            ctl('wheel.'+id_,f.at(x,y,.0026),w,h,.0035)""")
R(": plate('wk2',W.at(0,0,.0062),rpoly(px(L1,1 if mx<0 else -1),.0022,3),.0026,'plastic_satin',.0009,2)",""":
            id_=(('cruise.setup','cruise.res','cruise.setdn','cruise.onoff') if mx<0 else ('wheel.voice','wheel.phone','wheel.media','wheel.hangup'))[q]; P2=px(L1,1 if mx<0 else -1); c2=(P2.min(0)+P2.max(0))/2; z2=P2.max(0)-P2.min(0)
            with at_node('w_'+id_.split('.')[1],W.p(c2[0],c2[1],.0062),'column',W.N): plate('wk2',W.at(0,0,.0062),rpoly(P2,.0022,3),.0026,'plastic_satin',.0009,2)
            ctl(id_,W.at(c2[0],c2[1],.0088),z2[0]*.86,z2[1]*.90,.0035)""")
R("    prof=[(0,.0270)","    ctl('wheel.rim',W.at(0,.1705,.0165),.110,.030,.006); ctl('wheel.horn',W.at(0,0,.0262),.128,.128,.006,'disc')\n    hn=at_node('horn',W.p(0,0,0),'column',W.N); hn.__enter__()\n    prof=[(0,.0270)")
R("label('airbag',W.at(0,-.0585,.0218,rx=rad(-20)),.020,.0045)","label('airbag',W.at(0,-.0585,.0218,rx=rad(-20)),.020,.0045); hn.__exit__()")
R("        o=W.at(sg*.045,.012,-.062); p=","        o=W.at(sg*.045,.012,-.062); st_n=at_node('stalk_'+l,o.p(0,0,0),'column'); st_n.__enter__(); sx=nrm(o.p(sg*.128,.012,.018)-o.p(sg*.06,.005,.006)); sf=lambda a_:Fr(o.p(sg*a_,.0065,.0135+.09*(a_-.08)),W.X,W.Y); ctl('turn.arm' if sg<0 else 'wiper.arm',sf(.082 if sg<0 else .076),.052 if sg<0 else .040,.026,.008,back=.020); (ctl('wiper.ring',sf(.106),.016,.028,.009,back=.020),ctl('wiper.end',sf(.123),.016,.026,.009,back=.020)) if sg>0 else ctl('turn.end',sf(.119),.020,.026,.009,back=.020); p=")
R("W.X,W.Y),.030,.011)\n","W.X,W.Y),.030,.011)\n        if sg>0: tube('wring',[c[11],c[12]],[.0140,.0140],'plastic_black',16,up=W.N,sect=[(cos(t)*.72,sin(t)*1.1) for t in np.linspace(0,2*pi,16,endpoint=False)])\n        st_n.__exit__()\n")
R("pd=W.at(sg*.098,.030,-.034); plate('paddle'","pd=W.at(sg*.098,.030,-.034); ctl('paddle.minus' if sg<0 else 'paddle.plus',pd.at(sg*.0245,.002,.0045),.026,.052,.005); pn=at_node('paddle_'+('L' if sg<0 else 'R'),pd.p(-sg*.028,0,0),'column',W.Y); pn.__enter__(); plate('paddle'")
R("pd.at(sg*.0265,.004,.0047),.010,.010)","pd.at(sg*.0265,.004,.0047),.010,.010); pn.__exit__()")
s=s.rstrip()+"""
    tl=Fr(W.p(-.052,-.048,-.105),(0,0,1),(-1,.1,0)); tl=Fr(V(.452,.784,ZC-.052),(0,0,1),(-1,.12,0)); tl=tl if tl.N[1]<0 else Fr(tl.o,-tl.X,tl.Y)
    with at_node('tiltlever',(.475,.786,ZC-.052),'column',(0,0,1)): box('tiltl',tl,.022,.062,.010,'plastic_satin',.003,.006,back=True)
    ctl('tilt',Fr((.430,.783,ZC-.052),(0,0,1),(.15,1,0)),.026,.022,.012,back=.050)
"""
open('wheel.py','w').write(s)
