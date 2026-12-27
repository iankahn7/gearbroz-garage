import numpy as np, ctypes, cv2
L=ctypes.CDLL('/home/claude/brz/librast_c.so'); fp=ctypes.POINTER(ctypes.c_float); ip=ctypes.POINTER(ctypes.c_int)
def cam(eye,tgt,fov,h,up=(0,1,0)):
    e=np.array(eye,float); f=np.array(tgt,float)-e; f/=np.linalg.norm(f); r=np.cross(f,up); r/=np.linalg.norm(r); u=np.cross(r,f); return np.concatenate([e,r,u,f,[h/2/np.tan(np.radians(fov)/2)]]).astype(np.float32)
def render(T,C,eye,tgt,fov=28,w=960,h=540,N=None,near=.02,ss=2,up=(0,1,0),bg=(.12,.13,.15)):
    """T (n,3,3) tris, C (n,3)"""
    T=np.ascontiguousarray(T,np.float32).reshape(-1,9); n=len(T); C=np.ascontiguousarray(C,np.float32)
    if N is None: q=T.reshape(-1,3,3); nn=np.cross(q[:,1]-q[:,0],q[:,2]-q[:,0]); nn/=np.linalg.norm(nn,axis=1)[:,None]+1e-12; N=np.repeat(nn[:,None],3,1)
    N=np.ascontiguousarray(N,np.float32).reshape(-1,9); W,H=w*ss,h*ss; out=np.zeros((H,W,3),np.float32); out[:]=bg; z=np.zeros((H,W),np.float32); i=np.zeros((H,W),np.int32); c=cam(eye,tgt,fov,H,up)
    L.rast(n,T.ctypes.data_as(fp),N.ctypes.data_as(fp),C.ctypes.data_as(fp),c.ctypes.data_as(fp),W,H,ctypes.c_float(near),out.ctypes.data_as(fp),z.ctypes.data_as(fp),i.ctypes.data_as(ip))
    im=(np.clip(out,0,1)**(1/1.6)*255).astype(np.uint8); im=cv2.resize(im,(w,h),interpolation=cv2.INTER_AREA); return im[...,::-1],i
def grid(ims,cols,path):
    h,w=ims[0].shape[:2]; r=(len(ims)+cols-1)//cols; s=np.zeros((r*h,cols*w,3),np.uint8)
    for k,i in enumerate(ims): s[(k//cols)*h:(k//cols+1)*h,(k%cols)*w:(k%cols+1)*w]=i
    cv2.imwrite(path,s,[1,88])
def tint(v): ctypes.c_int.in_dll(L,'TINT').value=v
