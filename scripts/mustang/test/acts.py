import sys,json,os; from q import ask; import cv2,numpy as np
E='-.265,1.14,-.385'
L=[('tilt up',"do('tilt',1);C.do('tilt',1)",'-.2,1.1,-.75>.35,.86,-.40@40'),('tilt dn',"do('tilt',-1);C.do('tilt',-1)",'-.2,1.1,-.75>.35,.86,-.40@40'),
('turn L',"do('turn','L')",'.0,1.0,-.80>.40,.87,-.45@34'),('turn R',"do('turn','R')",'.0,1.0,-.80>.40,.87,-.45@34'),('wiper hi',"do('wiper','hi')",'.05,1.05,.0>.40,.87,-.25@34'),
('gear P',"do('press')",'-.25,.95,.25>.20,.60,0@36'),('gear S',"S.gear='S';C.changed()",'-.25,.95,.25>.20,.60,0@36'),('hbrake set',"S.handbrake=true;C.changed()",'-.05,1.0,-.30>-.05,.62,-.03@50'),('hbrake rel',"do('pbrake')",'-.05,1.0,-.30>-.05,.62,-.03@50'),
('glove',"do('glove')",'-.05,.95,.25>.50,.66,.40@50'),('armrest',"do('armrest')",'.10,1.05,-.05>-.35,.60,0@44'),('glasses',"do('glasses')",'-.42,1.10,-.05>-.08,1.31,0@36'),('visor+vanity L',"do('vanity','L')",'-.34,1.10,-.42>.05,1.24,-.33@58'),
('window L half',"do('window',['L','half'])",E+'>-.05,1.05,-.80@60'),('window R open',"do('window',['R',1])",E+'>.10,1.05,.80@60'),('mirror L 0',"do('press')",E+'>.42,.98,-.93@22'),('mirror L up/out',"do('mirSel','L');for(const i of [1,2,3]){C.do('mirror',[-1,0]);C.do('mirror',[0,1])}",E+'>.42,.98,-.93@22'),('mirror R',"do('press')",E+'>.42,.98,.93@16'),
('seat 0',"do('press')",'.35,1.08,.10>-.15,.72,-.40@56'),('seat back+recline',"do('seat',['L','slide',-1]);C.do('seat',['L','slide',-1]);C.do('seat',['L','slide',-1]);for(const i of [1,2,3,4])C.do('seat',['L','recline',1]);for(const i of [1,2,3])C.do('seat',['L','head',1])",'.35,1.08,.10>-.15,.72,-.40@56'),
('belt L off',"do('press')",'.40,1.10,.0>-.2,.80,-.50@50'),('belt L on',"do('belt','L')",'.40,1.10,.0>-.2,.80,-.50@50'),('vents',"do('vent',['CC',2,2]);C.do('vent',['CC',2,2]);C.do('vent',['CL',-2,-2])",'.05,1.0,-.05>.55,.90,0@30'),('map L',"do('map','L')",'.1,1.12,.35>-.05,.70,-.35@66'),('night map R',"do('night',true);C.do('map','R')",'-.36,1.12,0>.3,.75,.3@70'),
('low fuel?',"do('startSeq')",'.13,1.045,-.385>.588,.895,-.385@34'),('sport+',"do('drive','Sport+')",'.13,1.045,-.385>.588,.895,-.385@34'),('oil temp',"do('startSeq');setTimeout(()=>0);C.S.ign='run';C.do('view','gd.oilt')",'.13,1.045,-.385>.588,.895,-.385@34'),('tires',"do('view','gd.tires')",'.13,1.045,-.385>.588,.895,-.385@34'),('gforce',"do('view','gforce')",'.13,1.045,-.385>.588,.895,-.385@34')]
only=sys.argv[2:] ; ev=[]; ims=[]
L=[l for l in L if not only or any(o in l[0] for o in only)]
for n,a,v in L:
    v,f=v.split('@'); e,t=v.split('>'); ev+=[['js',f"(()=>{{const C=GBG.mus.car,S=C.S;GBG.mus.explorer.closeCard(true);C.settle();S.night=false;{'C.' if a.startswith('do(') else ''}{a};return 1}})()"],['step',50,110 if n.startswith('low') else 70],['js',f"(()=>{{const X=GBG.mus.explorer,r=X.rig,e=[{e}],t=[{t}],d=[0,1,2].map(i=>t[i]-e[i]),L=Math.hypot(...d);r.eye.set(...e);r.yaw=Math.atan2(d[2],d[0]);r.pitch=Math.asin(d[1]/L);r.fov={f};}})()"],['shot',f'/tmp/sh/a_{len(ims)}.png','gl']]; ims.append(n)
r=ask(dict(ev=ev),1500); print(r.get('error','')[:500])
O=[]
for k,n in enumerate(ims): m=cv2.resize(cv2.imread(f'/tmp/sh/a_{k}.png'),(480,270),interpolation=cv2.INTER_AREA); cv2.putText(m,n,(6,16),0,.5,(0,255,255),1); O.append(m)
while len(O)%5: O.append(np.zeros_like(O[0]))
cv2.imwrite(sys.argv[1],np.vstack([np.hstack(O[i:i+5]) for i in range(0,len(O),5)]),[1,88])
