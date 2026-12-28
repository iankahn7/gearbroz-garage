import sys; import cars,pose; from cars import *
n=sys.argv[1]; E=Eng(n); getattr(cars,n)(E)
def placed(E,th):
    S=pose.static(E)+pose.plugs(E); sp={'alt_rotor':'spin_alt','wp_impeller':'spin_wp'}
    for k,p in E.parts.items():
        mv=p.get('move')
        if not mv or k=='crank' or k.startswith('cam_'): continue
        m=p['m']
        if k.startswith('pulley_'): m=at(m,*E.meta['pulleys'][k[7:]]['c'][1:])
        elif k in sp: m=at(m,*E.meta[sp[k]])
        elif mv=='throttle': m=m.translate(tuple(E.meta['throttle']))
        elif k.startswith('phaser'): m=m.translate((0,*([q['c'] for q in E.meta['cams'] if q['id']==mv][0][1:])))
        elif mv=='gerotor': m=at(m,3.4,0)
        S.append((k,m,p['mat']))
    return S+pose.moving(E,th)
if __name__=='__main__':
    S=placed(E,40); bb=[m.bounding_box() for _,m,_ in S]; seen={}
    for i in range(len(S)):
        for j in range(i+1,len(S)):
            a,b=bb[i],bb[j]
            if any(a[k]>b[k+3] or b[k]>a[k+3] for k in range(3)): continue
            v=(S[i][1]^S[j][1]).volume()
            if v>60: 
                key=tuple(sorted((S[i][0].split('#')[0],S[j][0].split('#')[0]))); seen[key]=max(seen.get(key,0),v)
    for k,v in sorted(seen.items(),key=lambda t:-t[1]): print(f'{k[0]:18s}{k[1]:18s}{v/1000:9.2f} cm3')
