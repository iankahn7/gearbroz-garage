"""python3 look.py out.jpg W H 'eye>target@fov' … : needs parts dict from a module"""
import sys; sys.path.insert(0,'/home/claude/mus'); import rast,cv2; from kit import *
COL=dict(cast=(.62,.64,.66),machined=(.75,.77,.8),forged=(.42,.44,.47),forgedlight=(.5,.5,.52),steel=(.45,.46,.5),steelbright=(.75,.76,.8),camsteel=(.5,.5,.55),piston=(.8,.8,.82),iron=(.33,.33,.35),bearing=(.8,.62,.4),bronze=(.75,.55,.3),valve=(.7,.72,.8),valvex=(.65,.5,.42),spring=(.35,.42,.6),gasket=(.25,.35,.5),plastic=(.12,.12,.13),plasticblack=(.09,.09,.1),ceramic=(.92,.92,.9),exhaust=(.55,.45,.38),rubber=(.07,.07,.07),copper=(.8,.45,.25),pump=(.6,.62,.6),chain=(.55,.56,.6),filter=(.1,.2,.55),pleat=(.7,.2,.18),glass=(.5,.6,.7))
def render(items,cams,out,W=960,H=720,cols=2,scale=1):
    T=[];N=[];C=[]
    for m,mat in items:
        if m.is_empty(): continue
        P,n,F=tris(m); T.append(P[F]); N.append(n[F]); C.append(np.tile(COL.get(mat,(.8,.2,.8)),(len(F),1)))
    T=np.concatenate(T).astype(float)*.001; N=np.concatenate(N).astype(float); C=np.concatenate(C); I=[]
    for c in cams:
        e,t=c.split('>'); t,f=t.split('@'); e=np.array([float(x) for x in e.split(',')]); t=np.array([float(x) for x in t.split(',')]); up=np.array((0,1,0.)) if abs(nrm(t-e)[1])<.95 else np.array((1,0,0.)); I.append(rast.render(T,C,e*.001,t*.001,float(f),W,H,N=N,up=up,ss=2)[0])
    while len(I)%cols: I.append(I[0]*0)
    cv2.imwrite(out,np.vstack([np.hstack(I[i:i+cols]) for i in range(0,len(I),cols)]),[1,88])
