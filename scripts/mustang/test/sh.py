import sys,json; from q import ask
# sh.py out p>t@fov ... with js:=... pre steps
o=sys.argv[1]; ev=[]; n=0; names=[]
for a in sys.argv[2:]:
    if a.startswith('js:='): ev.append(['js',a[4:]+';1'])
    elif a.startswith('step='): ev.append(['step',50,int(a[5:])])
    else:
        pt,f=a.split('@'); p,t=pt.split('>'); ev.append(['js',f"(()=>{{const c=GBG.camera;GBG.controls.enabled=false;GBG.camHold=true;GBG.__c=[[{p}],[{t}],{f}];c.position.set({p});c.fov={f};c.updateProjectionMatrix();c.lookAt({t});c.updateMatrixWorld();return 1}})()"]); fn=f'{o}_{n}.png'; names.append(fn); ev.append(['shot',fn,'gl']); n+=1
ev.append(['js','GBG.camHold=false;GBG.controls.enabled=true;1'])
r=ask(dict(ev=ev),1500); print(r.get('error','')[:800],[l for l in r['logs'] if 'Driver' not in l and 'KHR' not in l][:6])
import cv2,numpy as np
im=[cv2.imread(f) for f in names]
if im:
    c=2 if len(im)>1 else 1; r_=(len(im)+c-1)//c; h,w=im[0].shape[:2]; S=np.zeros((r_*h,c*w,3),np.uint8)
    for k,i in enumerate(im): S[(k//c)*h:(k//c+1)*h,(k%c)*w:(k%c+1)*w]=i
    cv2.imwrite(o+'.jpg',S,[1,90])
