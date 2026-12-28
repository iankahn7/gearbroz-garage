"""Puts every moving part where the simulation says it is at crank angle th. Same formulas as the site, so clearances can be measured on the real solids."""
from core import *
def rot(ax,a,m): return m
def rx(a): c,s=cos(a),sin(a); return np.array([[1,0,0],[0,c,-s],[0,s,c]],float)
def tf(R,o): return np.column_stack([R,o])
def slider(E,c,th):
    b=E.B[c['bank']]; a=rad(E.a1+E.spec['pins'][c['pin']]['phase']+th); pin=V(0,E.R*cos(a),-E.R*sin(a)); al=pin@b.U; sd=np.linalg.norm(pin-b.U*al)*np.sign((pin-b.U*al)@b.V or 1); w=al+math.sqrt(E.L**2-sd*sd); return pin+V(c['x'],0,0),V(c['x'],0,0)+b.U*w,b
def moving(E,th,only=None):
    out=[]; P=E.parts; add=lambda n,T,tag: out.append((n+tag,P[n]['m'].transform(T),P[n]['mat'])) if (only is None or n in only) else None
    add('crank',tf(rx(-rad(th)),V(0,0,0)),'')
    for c in E.cyl:
        pin,wr,b=slider(E,c,th); z=nrm(wr-pin); X=V(1,0,0)*b.h; T=frame(pin,z,X)
        for n in('rod','rodcap','rodbolts','rodbearing','rodbush'): add(n,T,f"#{c['n']}")
        T=frame(wr,b.U,X)
        for n in('piston','rings','wristpin'): add(n,T,f"#{c['n']}")
        l=(th-E.fire[c['n']])%720
        for k in('in','ex'):
            q=E.K[k]; d=(th-E.peak(c['n'],k)+360)%720-360; L=E.lift(k,d); a=b.V*q['a'][0]+b.U*q['a'][1]
            for sx in(-1,1):
                x=c['x']+sx*q['q']['x']; o=b.P(x,*q['c']); g=f"#{c['n']}{k}{sx}"; add(f'valve_{k}',frame(o-a*L,a),g); add('retainer',frame(o+a*(q['s0']+q['hs']-L),a),g); F=frame(o+a*q['s0'],a); F=F.copy(); F[:,2]*=(q['hs']-L)/q['hs']; add('spring',F,g); w=q['psi'](L); R=np.array([[cos(w),-sin(w)],[sin(w),cos(w)]]); e1,e2=R@q['e1'],R@q['e2']; f1=b.V*e1[0]+b.U*e1[1]; f2=b.V*e2[0]+b.U*e2[1]; FF=np.column_stack([f1,f2,np.cross(f1,f2),b.P(x,*q['P'])]); add('follower',FF,g); add('roller',FF,g); add('lash',frame(b.P(x,*q['P']),-b.U).copy() if 0 else np.column_stack([np.cross(b.U,V(1,0,0)),b.U,V(1,0,0),b.P(x,*q['P'])]),g)
    for m in E.meta['cams']: add(m['id'],tf(rx(-rad(th)/2),V(*m['c'])),'')
    return out
def plugs(E):
    out=[]
    for b in E.B:
        for p in E.meta['plugs'][b.i]:
            for n in('sparkplug','coil'): T=frame(p,b.U,V(1,0,0)*b.h); out.append((n,E.parts[n]['m'].transform(T),E.parts[n]['mat']))
    return out
def static(E): return [(k,p['m'],p['mat']) for k,p in E.parts.items() if not p.get('inst') and not p.get('move')]
