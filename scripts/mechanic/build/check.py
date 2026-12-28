"""Clearances on the real solids over a full 720-degree cycle. python3 check.py mustang|brz [step] [out.json]"""
import sys; from cast import *; import pose
def build(n): E=Eng(n); E.camfront=(246 if E.v8 else 158); E.crank(); E.rod(); E.piston(); E.valvetrain(); E.cams(); block(E); head(E); return E
def ov(a,b):
    A,B=a.bounding_box(),b.bounding_box()
    if any(A[i]>B[i+3] or B[i]>A[i+3] for i in range(3)): return 0.
    x=a^b; return 0. if x.is_empty() else x.volume()
def run(E,step=10):
    R={}; W=lambda k,v,th: R.__setitem__(k,(v,th)) if v>R.get(k,(0,0))[0] else R.setdefault(k,(0,0)); G_={}; g=lambda k,v,th: G_.__setitem__(k,(v,th)) if v<G_.get(k,(99,0))[0] else None
    blk=[E.parts[k]['m'] for k in('block',) if k in E.parts] or [E.parts['block_R']['m'],E.parts['block_L']['m']]; heads=[E.parts[f'head_{b.id}']['m'] for b in E.B]; caps=E.parts.get('maincaps'); plug=[p for p in pose.plugs(E) if p[0]=='sparkplug']
    for th in range(0,720,step):
        P={k:m for k,m,_ in pose.moving(E,th)}
        for b in blk: W('crank in block',ov(P['crank'],b),th)
        if caps: W('crank in main caps',ov(P['crank'],caps['m']),th)
        for i,c in enumerate(E.cyl):
            n=c['n']; t=f'#{n}'; h=heads[c['bank']]; pi=P['piston'+t]; W('piston in crank',ov(pi,P['crank']),th); W('piston in rod',ov(pi,P['rod'+t]),th); W('rod in crank',ov(P['rod'+t],P['crank']),th); W('piston in head',ov(pi,h),th); W('piston in plug',max(ov(pi,q[1]) for q in plug),th)
            for b in blk: W('rod in block',ov(P['rod'+t],b)+ov(P['rodcap'+t],b)+ov(P['rodbolts'+t],b),th); W('piston in block',ov(pi,b),th)
            for o in E.cyl:
                if o['pin']==c['pin'] and o['n']>n: W('rod in neighbour rod',ov(P['rod'+t],P[f"rod#{o['n']}"]),th)
            for k in('in','ex'):
                for sx in(-1,1):
                    a=f'{t}{k}{sx}'; v=P[f'valve_{k}{a}']; W('valve in piston',ov(v,pi),th); W('valve in head',ov(v,h),th); cam=P[f"cam_{k}_{E.B[c['bank']].id}"]; W('roller in cam',ov(P['roller'+a],cam),th); W('follower in cam',ov(P['follower'+a],cam),th); W('follower in head',ov(P['follower'+a],h),th); W('cam in head',ov(cam,h),th) if sx>0 else None; W('spring in head',ov(P['spring'+a],h),th); W('valve in plug',max(ov(v,q[1]) for q in plug),th); g('roller to cam gap',P['roller'+a].min_gap(cam,3.),th); q=P['roller'+a].min_gap(cam,3.); R['worst roller gap']=max(R.get('worst roller gap',(0,0)),(q,th)); g('valve to piston gap',v.min_gap(pi,9.),th)
                    if k=='in': 
                        for s2 in(-1,1): W('intake in exhaust valve',ov(v,P[f'valve_ex{t}ex{s2}']),th)
        for i in range(3): pass
    return R,G_
if __name__=='__main__':
    E=build(sys.argv[1]); R,G_=run(E,int(sys.argv[2]) if len(sys.argv)>2 else 15)
    for k,v in R.items(): print(f'{k:28s} {v[0]:9.3f} at {v[1]}')
    print(G_); json.dump(dict(overlap_mm3=R,gap_mm=G_),open(sys.argv[3],'w')) if len(sys.argv)>3 else None
