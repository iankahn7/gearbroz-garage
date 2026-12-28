"""fast look at a bay: python3 view.py mbay ref|a|b ... -> t/v_*.jpg"""
import sys,importlib,numpy as np,cv2; sys.path.insert(0,'/home/claude/mus')
import rast
def colours(G,PAL):
    C=np.zeros((len(G['T']),3)); 
    for m in np.unique(G['mat']):
        c={'paint':PAINT,'decal':(.6,.6,.2),'window':(.10,.12,.14),'bottle':(.62,.60,.50),'ghost':(.3,.3,.3)}.get(m) or PAL[m][:3]; C[G['mat']==m]=c
    return np.clip(C,0,1)**.62*.9
def cam_from(v,H,hh=None):
    import cv2 as c; R=c.Rodrigues(v[3:6])[0]; e=v[:3]; return dict(eye=e,tgt=e+R[2],up=-R[1],fov=float(np.degrees(2*np.arctan(H/2/v[6]))))
def body(car):
    import pickle
    if car=='m':
        D=pickle.load(open('/home/claude/mus/car.pkl','rb')); T=[];N=[];C=[]; mk=np.load('/home/claude/eng/mhood_mask.npy')
        for k in D:
            if k.startswith(('Cube.','Circle','rUMPF.005','Plane.014')): continue
            t=D[k]['T']; n=D[k]['N']
            if k=='rUMPF.004_CarPaint2_0': t=t[~mk]; n=n[~mk]
            T.append(t); N.append(n); C.append(np.tile((.03,.2,.75) if 'CarPaint' in k else (.05,.05,.055) if 'Plastik' in k or 'Black' in k else (.25,.27,.3),(len(t),1)))
        return np.concatenate(T),np.concatenate(N),np.concatenate(C)**.62*.9
    import sys; sys.path.insert(0,'/home/claude/brz'); import os; o=os.getcwd(); os.chdir('/home/claude/brz'); import grow as g; os.chdir(o); keep=g.lab!=252; col={'gb_paint':(.8,.8,.8)}; C=np.array([col.get(g.names[m],(.06,.06,.065)) for m in g.mi[keep]]); return g.T[keep],g.SN[keep],C**.62*.9
PAINT=(.012,.125,.80)
if __name__=='__main__':
    mod=sys.argv[1]; which=sys.argv[2:] or ['ref']; car=mod[0]; PAINT=(.012,.125,.80) if car=='m' else (.80,.81,.82); M=importlib.import_module(mod); M.build(); import bay; bay.orient(None,True)
    G=bay.gather(None); C=colours(G,bay.PAL); bT,bN,bC=body(car); T=np.concatenate([G['T'],bT]); N=np.concatenate([G['N'],bN]); CC=np.concatenate([C,bC])
    H=[]
    if hasattr(M,'VIEWS'): V=M.VIEWS
    for w in which:
        if w=='ref':
            if car=='m': v=np.load('cam_ian.npy'); W_,H_=709,945; ph=cv2.imread('ref/ian.png')
            else: v=np.load('cam_verus.npy'); W_,H_=1024,1024; ph=cv2.imread('ref/verus.png')
            c=cam_from(v,H_); im,_=rast.render(T,CC,c['eye'],c['tgt'],c['fov'],W_,H_,N=N,up=c['up']); cv2.imwrite(f't/v_ref.jpg',np.hstack([ph,im]),[1,90]); continue
        if w.startswith('crop'):   # crop:x0,y0,x1,y1 of the reference
            if car=='m': v=np.load('cam_ian.npy'); W_,H_=709,945; ph=cv2.imread('ref/ian.png')
            else: v=np.load('cam_verus.npy'); W_,H_=1024,1024; ph=cv2.imread('ref/verus.png')
            x0,y0,x1,y1=[int(q) for q in w[5:].split(',')]; s=3; c=cam_from(v,H_); im,_=rast.render(T,CC,c['eye'],c['tgt'],c['fov'],W_*s,H_*s,N=N,up=c['up'],ss=1); a=cv2.resize(ph[y0:y1,x0:x1],None,fx=s,fy=s,interpolation=cv2.INTER_CUBIC); cv2.imwrite('t/v_crop.jpg',np.hstack([a,im[y0*s:y1*s,x0*s:x1*s]]),[1,90]); continue
        e,t,f=M.VIEWS[w]; im,_=rast.render(T,CC,e,t,f,1500,950,N=N); cv2.imwrite(f't/v_{w}.jpg',im,[1,90])
