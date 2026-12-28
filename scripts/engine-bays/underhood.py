"""Shared pieces for both hoods: a smooth copy of the skin from below, the stamped inner panel frame, hinges, striker and prop rod."""
from bay import *
from rays import Rays
from scipy.interpolate import RegularGridInterpolator
from scipy.ndimage import gaussian_filter, distance_transform_edt
class Skin:
    def __init__(s,T,res=.008,blur=2.2):
        s.R=Rays(T); P=T.reshape(-1,3); s.x=np.arange(P[:,0].min()-.05,P[:,0].max()+.05,res); s.z=np.arange(P[:,2].min()-.05,P[:,2].max()+.05,res)
        X,Z=np.meshgrid(s.x,s.z,indexing='ij'); Y=s.R.down(np.stack([X.ravel(),Z.ravel()],1)).reshape(X.shape); s.ok=~np.isnan(Y); i=distance_transform_edt(~s.ok,return_distances=False,return_indices=True); Y=Y[tuple(i)]; s.raw=RegularGridInterpolator((s.x,s.z),Y,bounds_error=False,fill_value=None); s.sm=RegularGridInterpolator((s.x,s.z),gaussian_filter(Y,blur),bounds_error=False,fill_value=None); s.sm2=RegularGridInterpolator((s.x,s.z),gaussian_filter(Y,blur*4),bounds_error=False,fill_value=None)
        fn=np.cross(T[:,1]-T[:,0],T[:,2]-T[:,0]); k=np.linalg.norm(fn,axis=1)>1e-10; q=[Polygon(t[:,[2,0]]*[1,-1]).buffer(1e-4) for t in T[k] if abs((t[1,0]-t[0,0])*(t[2,2]-t[0,2])-(t[1,2]-t[0,2])*(t[2,0]-t[0,0]))>1e-9]; s.out=ring(unary_union(q).buffer(.002).buffer(-.002).simplify(.0012))   # plan outline in (z,-x)
    def _q(s,f,x,z): x,z=np.broadcast_arrays(np.asarray(x,float),np.asarray(z,float)); return f(np.stack([x.ravel(),z.ravel()],-1)).reshape(x.shape)
    def y(s,x,z): return s._q(s.raw,x,z)
    def ys(s,x,z): return s._q(s.sm,x,z)
    def yy(s,x,z): return s._q(s.sm2,x,z)
FD=Fr(V(0,0,0),V(0,0,1),V(-1,0,0))      # looks up at the hood from below: local X = z, local Y = -x, N points down
zx=lambda p:A([(z,-x) for x,z in p])
def und(S,depth,k=1.):  # height field for the underside: -surface height
    return lambda X,Y:-(S.ys(-np.asarray(Y),np.asarray(X))*k+S.yy(-np.asarray(Y),np.asarray(X))*(1-k)-depth(X,Y) if callable(depth) else S.ys(-np.asarray(Y),np.asarray(X))*k+S.yy(-np.asarray(Y),np.asarray(X))*(1-k)-depth)
def under(x,z,S,d): """frame on the underside at (x,z), d below the skin, looking down"""; return Fr(V(x,float(S.ys(x,z))-d,z),V(0,0,1),V(-1,0,0))
def inner_panel(S,mat,feats,holes=(),inset=.0075,edge=.011,deep=.024,step=.022,area=3.2e-4):
    out=lib.ccw(S.out); o=off(out,-inset); pl=Polygon(out)
    def d(X,Y):
        p=np.stack([np.ravel(X),np.ravel(Y)],1); s=np.maximum(sd_in(p,out),0).reshape(np.shape(X)); t=np.clip((s-.030)/.016,0,1); return edge+(deep-edge)*t*t*(3-2*t)
    F=[(lambda q:q if q[1]>=0 or True else q)(f) for f in feats]
    return relief('inner',FD,o,mat,F,holes,und(S,d,.55),0,.0,.0012,area=area,smooth=48,step=step,hdepth=.010,seg=1)
def prop_rod(P0,d0,L,up=UP,r=.0042,mat='blackmet',tipmat='rubber'):
    """rod drawn in its stowed place: pivot eye at P0, tip at P0+d0*L with the hooked end that enters the hood"""
    d=nrm(d0); n=nrm(np.cross(d,up)); u=np.cross(n,d); q=P0+d*L
    tube('rod',spline([P0,P0+d*.03,P0+d*L*.5,q-d*.030,q-d*.010],40),r,mat,10); tube('rodeye',[P0+n*.012*cos(t)*0+d*.0*t+ (d*.0075*cos(t)+u*.0075*sin(t)) for t in np.linspace(0,2*pi,14,endpoint=False)],r*.9,mat,7,closed=True,up=tuple(n))
    lathe('rodtip',facing(q-d*.034,d),[(r*1.02,0),(r*1.7,.002),(r*1.7,.022),(r*1.25,.026),(r*1.2,.036),(r*.7,.040),(0,.0405)],tipmat,14); lathe('grip',facing(P0+d*L*.62,d),[(r*1.02,0),(r*1.75,.003),(r*1.75,.105),(r*1.02,.108)],'foam',12)
def striker(c,mat='zinc',plate_mat='blackmet',w=.030,h=.052):
    """U-shaped bar under the front edge that the latch grips. c = where it meets the inner panel"""
    f=Fr(V(*c),V(0,0,1),V(-1,0,0)); plate('stkp',f.at(0,0,-.002),rpoly([(-.042,-.030),(.042,-.030),(.050,.0),(.038,.034),(-.038,.034),(-.050,.0)],.010,4),.008,plate_mat,.003,2)
    for s in(-1,1): bolt(f.at(s*.033,.0,.006),.0058,.005,'zinc')
    b=f.p(0,0,.006); D=-UP; tube('stk',spline([b+V(0,0,-w/2),b+D*(h-.012)+V(0,0,-w/2),b+D*h+V(0,0,-w/2+.010),b+D*h+V(0,0,w/2-.010),b+D*(h-.012)+V(0,0,w/2),b+V(0,0,w/2)],34),.0042,mat,10)
    hk=Fr(V(c[0]-.016,c[1]-.006,c[2]+.030),V(1,0,0),V(0,1,0)); plate('safety',hk,rpoly([(-.008,.0),(.010,.0),(.010,-.030),(.022,-.046),(.016,-.056),(-.004,-.044),(-.006,-.020)],.004,3),.0035,mat,.0008,1,back=True)
