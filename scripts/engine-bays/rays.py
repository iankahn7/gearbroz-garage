"""small ray helper on embree"""
import numpy as np
from embreex import rtcore_scene as rs
from embreex.mesh_construction import TriangleMesh
class Rays:
    def __init__(s,T): s.T=np.asarray(T,np.float32); s.sc=rs.EmbreeScene(); TriangleMesh(s.sc,s.T)
    def hit(s,o,d,full=False):
        o=np.asarray(o,np.float32); d=np.asarray(d,np.float32)
        return s.sc.run(o,d,output=True) if full else s.sc.run(o,d)
    def down(s,xz,y=2.):
        xz=np.asarray(xz,float).reshape(-1,2); o=np.stack([xz[:,0],np.full(len(xz),y),xz[:,1]],1); r=s.hit(o,np.tile((0,-1.,0),(len(o),1)),True); y_=np.full(len(o),np.nan); g=r['geomID']>=0; y_[g]=y-r['tfar'][g]; return y_
