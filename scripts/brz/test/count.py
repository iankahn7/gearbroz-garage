"""Per-panel count: the reference inventory against what the page offers and what real mouse and touch input reached.
count.py registry.json reach_mouse.json reach_touch.json flow_mouse.json flow_touch.json"""
import json,sys,os; sys.path.insert(0,os.path.join(os.path.dirname(os.path.abspath(__file__)),'..')); from reference_inventory import P
reg,m,t,fm,ft=[json.load(open(a)) for a in sys.argv[1:6]]; ext=lambda F:{r['test'].split()[1].strip(','):r['ok'] for r in F if r['test'].startswith('press ')}; hm=lambda F,w:any(r['ok'] for r in F if w in r['test'])
em,et=ext(fm),ext(ft)
for F,e in((fm,em),(ft,et)): e['ext.handleL']=hm(F,'driver handle:'); e['ext.handleR']=hm(F,'passenger handle opens')
rows=[]; seen=set()
for name,L in P.items():
    ids=[x['id'] for x in L]; seen|=set(ids); mp=[i for i in ids if i in reg]; ok=lambda R,e:[i for i in ids if (e.get(i) if i.startswith('ext.') else R.get(i,{}).get('reach'))]; a,b=ok(m,em),ok(t,et); rows.append((name,len(ids),len(mp),len(a),len(b),[i for i in ids if i not in mp or i not in a or i not in b]))
extra=[i for i in reg if i not in seen]; a=[i for i in extra if m.get(i,{}).get('reach')]; b=[i for i in extra if t.get(i,{}).get('reach')]; rows.append(('STARLINK inner screens (extra)',len(extra),len(extra),len(a),len(b),[i for i in extra if i not in a or i not in b]))
print('| Panel | Expected | Mapped | Mouse | Touch | Missing or unverified |\n|---|---|---|---|---|---|')
for r in rows: print('| '+' | '.join(map(str,r[:5]))+' | '+(', '.join(r[5]) or 'none')+' |')
print('| **Total** | '+' | '.join(str(sum(r[k] for r in rows)) for k in(1,2,3,4))+' | |')
