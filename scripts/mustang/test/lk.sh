# lk.sh out name=eye>at@fov ... : seated camera poses through the engine rig, GL only
o=$1; shift; mkdir -p $o; python3 - "$o" "$@" <<'P'
import sys,json; sys.path.insert(0,'/home/claude/mus'); from q import ask
o=sys.argv[1]; ev=[]; 
for a in sys.argv[2:]:
    if a.startswith('js:='): ev.append(['js',a[4:]]); continue
    if a.startswith('step='): n=a[5:]; ev.append(['step',50,int(n)]); continue
    n,v=a.split('=',1); v,f=v.split('@'); e,t=v.split('>'); ev.append(['js',f"(()=>{{const X=GBG.mus.explorer,r=X.rig,e=[{e}],t=[{t}],d=[0,1,2].map(i=>t[i]-e[i]),L=Math.hypot(...d);r.eye.set(...e);r.yaw=Math.atan2(d[2],d[0]);r.pitch=Math.asin(d[1]/L);r.fov={f};}})()"]); ev.append(['shot',f'{o}/{n}.png','gl'])
r=ask(dict(ev=ev),1500); print([x for x in r['ev'] if x is not None],r.get('error','')[:600],[l for l in r['logs'] if 'Driver' not in l][:4])
P
