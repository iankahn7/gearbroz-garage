# sheet.py out ids... : one card close-up per control, as a visitor sees it, on a contact sheet
import sys,json,os; from q import ask
import cv2,numpy as np
o=sys.argv[1]; ids=sys.argv[2:]; os.makedirs('/tmp/sh',exist_ok=True); ims=[]; Wd=int(os.environ.get('W','480')); C=int(os.environ.get('C','5'))
for k in range(0,len(ids),6):
    ev=[]
    for i in ids[k:k+6]: ev+=[['js',f"GBG.mus.explorer.closeCard(true);GBG.mus.car.settle();GBG.mus.car.do('press');{os.environ.get('PRE','')};GBG.mus.explorer.goto('{i}',true);1"],['step',50,6],['wait',1000 if i.startswith('seat') or 'sill' in i else 300],['step',50,70],['shot',f'/tmp/sh/{i}.png']]
    r=ask(dict(ev=ev),900); r.get('error') and print(r['error'][:300])
for i in ids:
    m=cv2.imread(f'/tmp/sh/{i}.png'); m=cv2.resize(m,(Wd,int(Wd*m.shape[0]/m.shape[1])),interpolation=cv2.INTER_AREA); cv2.putText(m,i,(6,14),0,.45,(0,255,255),1); ims.append(m)
while len(ims)%C: ims.append(np.zeros_like(ims[0]))
cv2.imwrite(o,np.vstack([np.hstack(ims[i:i+C]) for i in range(0,len(ims),C)]),[1,86])
