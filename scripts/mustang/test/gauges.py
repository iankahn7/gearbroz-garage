"""Graphics-only needle bench: fixed rpm and mph, photographed against the printed dial. gauges.py out.jpg"""
import sys; from q import ask; import cv2,numpy as np
ev=[['js',"GBG.mus.explorer.closeCard(true);GBG.mus.car.settle();GBG.mus.car.do('press');1"],['step',50,90],['js',"(()=>{const r=GBG.mus.explorer.rig;r.eye.set(.20,1.0,-.385);const d=[.388,-.105,0],L=Math.hypot(...d);r.yaw=0;r.pitch=Math.asin(d[1]/L);r.fov=34;return 1})()"]]
for i,(a,b) in enumerate([(0,0),(2000,40),(4000,80),(6000,120),(8000,160)]): ev+=[['js',f"GBG.mus.car.bench({{rpm:{a},mph:{b}}});1"],['step',50,60],['shot',f'/tmp/g{i}.png','gl']]
ev+=[['js','GBG.mus.car.bench(null);GBG.mus.car.settle();1']]; r=ask(dict(ev=ev),600); print(r.get('error','ok'))
im=[cv2.imread(f'/tmp/g{i}.png')[130:560,90:1190] for i in range(5)]+[np.zeros((430,1100,3),np.uint8)]; cv2.imwrite(sys.argv[1],np.vstack([np.hstack(im[i:i+2]) for i in(0,2,4)]))
