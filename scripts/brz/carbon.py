# 2x2 twill: tows as shallow half-round ribs; warp/weft directions tilt the normal differently
import numpy as np, cv2
S=1024; N=16; u=(np.arange(S)+.5)/S*N; X,Y=np.meshgrid(u,u); ix,iy=np.floor(X).astype(int),np.floor(Y).astype(int); fx,fy=X-ix-.5,Y-iy-.5
warp=((ix+iy)%4)<2                      # vertical tow on top
across=np.where(warp,fx,fy); along=np.where(warp,fy,fx); 
d=np.where(warp,(ix+iy)%4,3-((ix+iy)%4)) # position within the 2-over float
la=np.where(warp,(( ix+iy)%4)+along+.5,(((ix+iy)%4)-2)+along+.5)/2-.5   # -.5..5 along the visible float
h=.5*np.sqrt(np.clip(1-(across*1.96)**2,0,1))+.22*(1-(la*2)**2)
fil=.018*np.sin(across*2*np.pi*7)
from scipy.ndimage import gaussian_filter as G; h=G(h+fil,1.2,mode='wrap')
gx=(np.roll(h,-1,1)-np.roll(h,1,1)); gy=(np.roll(h,-1,0)-np.roll(h,1,0)); k=5.5
nx,ny=-gx*k,-gy*k; nx=np.where(warp,nx,nx*.8); n=np.stack([nx,ny,np.ones_like(nx)],-1); n/=np.linalg.norm(n,axis=-1)[...,None]
im=((n*.5+.5)*255).astype(np.uint8); im=cv2.resize(im,(512,512),interpolation=cv2.INTER_AREA); cv2.imwrite('/tmp/carbon_n.png',im[...,::-1])
al=np.where(warp,.62,1.0)*(.72+.28*h/h.max()); al=G(al,1,mode='wrap'); a=cv2.resize((np.clip(al*.5,0,1)*255).astype(np.uint8),(512,512),interpolation=cv2.INTER_AREA); cv2.imwrite('/tmp/carbon_a.png',a)
