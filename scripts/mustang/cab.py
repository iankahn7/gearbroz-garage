"""Shared state for the Mustang cabin: movable nodes, control targets, labels."""
from lib import *
import lib
ZC=-.385; NODE={'cabin':(0,0,0)}; PARENT={}; OWN={}; CTL=[]; LAB=[]; _cur=['cabin']; _mark=[0]
def _flush():
    for o in OBJ[_mark[0]:]: OWN[o]=_cur[0]
    _mark[0]=len(OBJ)
class at_node:
    """parts made inside this block belong to a movable node with the given pivot (car space)"""
    def __init__(s,name,pivot=None,parent=None,axis=None):
        s.n=name
        if name not in NODE: NODE[name]=tuple(map(float,pivot)); PARENT[name]=parent
        if axis is not None: AXIS[name]=[float(q) for q in nrm(axis)]
    def __enter__(s): _flush(); s.p=_cur[0]; _cur[0]=s.n
    def __exit__(s,*a): _flush(); _cur[0]=s.p
AXIS={}
def ctl(id,fr,w,h,d=.010,shape='box',r0=0.,back=.003,node=None):
    """pick target: a box (or ring) standing on the surface frame. X right, Y up, N toward the viewer"""
    CTL.append(dict(id=id,node=node or _cur[0],o=[round(float(q),5) for q in fr.o],X=[round(float(q),5) for q in fr.X],Y=[round(float(q),5) for q in fr.Y],w=round(float(w),5),h=round(float(h),5),d=round(float(d),5),b=back,shape=shape,r0=round(float(r0),5)))
def label(key,fr,w,h,n=.0004,mat='decal'): LAB.append((key,fr.at(0,0,n),w,h,mat,_cur[0]))
def screen(key,fr,w,h,n=.0004): LAB.append((key,fr.at(0,0,n),w,h,key,_cur[0]))
S1=lambda a,b,x:(lambda t:t*t*(3-2*t))(np.clip((np.asarray(x,float)-a)/(b-a),0,1))
K=lambda x,xs,ys:float(lerpk(x,xs,ys))
def sheet(name,rows,mat,**k): return grid(name,A(rows),mat,**k)
def stitch(path,Nm,mat='stitch_r',w=.0026,lift=.0012): return ribbon('stitch',path,Nm,w,mat,lift=lift)
def dstitch(path,Nm,side,gap=.0070,mat='stitch_r',w=.0026,lift=.0012):
    path,Nm=A(path),A(Nm)
    for s in(-.5,.5): ribbon('stitch',path+A(side)*gap*s,Nm,w,mat,lift=lift)
def surf_normals(P,flip=1): return normals_of(A(P))*flip
def screw(fr,r=.004): lathe('screw',fr,[(0,.0006),(r*.8,.0006),(r,0)],'metal_dark',14)
