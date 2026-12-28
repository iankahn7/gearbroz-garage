"""Hood and engine bay, with real mouse or touch input. CAR=mus|brz [TOUCH=1 Q=/tmp/mus2] python3 hood.py out.json"""
import sys,json,os,traceback; import flowlib as F; from flowlib import *
F.R.clear(); A=os.environ.get('CAR','mus'); NAME='mustang' if A=='mus' else 'brz'; X=f'GBG.{A}.explorer.'; H=X+'hood.'; U=".gx-root:not(.gx-off) "; B=".gb-bay.on "
SH=f"/home/claude/eng/t/{'m' if T else 'd'}_{A}_"
hs=lambda: js(f"({{s:+{H}s.toFixed(4),a:+{H}angle.toFixed(2),mode:{X}mode,vis:{H}visible,want:{H}wanted,mv:{H}moving,bay:document.body.classList.contains('gx-bay')}})")
gap=f"""(()=>{{const X=GBG.{A}.explorer,c=GBG.camera,o=GBG.CARS.{NAME}.position,R=new GBG.THREE.Raycaster();R.layers.enableAll();R.near=0;R.far=.6;const M=[...X.hood.bay.meshes];const hn=GBG.scene.getObjectByName('hood_mesh')||GBG.scene.getObjectByName('hood');hn&&hn.traverse(q=>q.isMesh&&M.push(q));let m=9,w='';for(let i=0;i<60;i++){{const y=1-2*(i+.5)/60,r=Math.sqrt(1-y*y),a=i*2.39996,d=new GBG.THREE.Vector3(r*Math.cos(a),y,r*Math.sin(a));R.set(c.position,d);for(const q of M){{const s=q.material.side;q.material.side=2;const h=R.intersectObject(q,false)[0];q.material.side=s;if(h&&h.distance<m){{m=h.distance;w=q.name}}}}}}return [+m.toFixed(3),w,c.near]}})()"""
CALLS='(()=>{const i=GBG.renderer.info;i.autoReset=false;i.reset();__q.step(16,1,true);const r=[i.render.calls,i.render.triangles];i.autoReset=true;return r})()'
def settle(n=200):
    for _ in range(n//5):
        step(5,33); q=hs()
        if not q['mv'] and q['mode'] in('bay','orbit') and not js(f"!!({X}flying||{X}moving)") and (q['want'] or not q['vis']): return q
    return hs()
def scr(name): ev(['shot',SH+name+'.png'])
def front(): js(f"(()=>{{const o=GBG.CARS.{NAME}.position;GBG.controls.autoRotate=false;GBG.camera.position.set(o.x+4.6,1.75,o.z-2.6);GBG.controls.target.set(o.x+.4,.72,o.z);GBG.controls.update();return 1}})()"); step(6)
def hoodpx():  # a visible pixel on the hood
    return js(f"""(()=>{{const X=GBG.{A}.explorer,W=innerWidth,H=innerHeight;X.sync();GBG.camera.updateMatrixWorld();const c=X.picker.census(GBG.camera,W>>1,H>>1,{{mode:X.mode}}),e=c.hits['ext.hood'];if(!e)return null;let b=null,bd=1e9;for(let y=e.y0;y<=e.y1;y+=2)for(let x=e.x0;x<=e.x1;x+=2)if(c.idAt(x,y)==='ext.hood'&&document.elementFromPoint(x*2+1,y*2+1)===GBG.renderer.domElement){{const d=Math.hypot(x-e.x,y-e.y);if(d<bd){{bd=d;b=[x*2+1,y*2+1]}}}}return b}})()""")
def button():
    js(f"GBG.select('{NAME}');1"); step(130); front(); pr=cam(); c0=js(CALLS); t=js(f"document.querySelector('{U}[data-t=hood]').innerText"); ok('Open hood button is there',t.strip().lower()=='open hood',t); scr('0_closed')
    sel(U+'[data-t=hood]'); tr=[]; ev(['wait',250])
    for k in range(150):
        step(1,33); q=hs(); tr.append((q['s'],q['a']))
        if k==22: scr('1_half')
        if q['s']>=1 and not q['mv']: break
    a=[x[1] for x in tr]; mv=[i for i,x in enumerate(tr) if x[0]>0]; dur=(len(tr)-mv[0])*.033; jump=max(abs(x-y) for x,y in zip(a,a[1:])); ok('hood opens in 1.5 to 2.6 s with no jump',1.5<=dur<=2.6 and jump<2.6,f'{dur:.2f}s, biggest step {jump:.2f} deg per frame, peak {max(a)}, rests at {a[-1]}')
    q=settle(260); print('   draw calls and triangles closed / open:',c0,js(CALLS)); ok('camera ends at the engine overview, visitor in control',q['mode']=='bay' and js(X+'bayView')=='overview' and js('GBG.controls.enabled'),q); step(20); scr('2_open'); return pr,c0
def presets():
    vs=js(f"{X}cfg.bay.views.map(v=>v.id)"); bad=[]; g=[]
    for v in vs:
        sel(f"{B}[data-v={v}]"); n=0
        while n<120:
            step(3,33); n+=3
            if hs()['mode']=='bay': break
        step(12,33); c=js(gap); g.append((v,round(n*.033,2),c[0])); c[0]>=max(.05,c[2]+.01) and js(X+'bayView')==v or bad.append((v,c,js(X+'bayView'))); scr('v_'+v)
    ok('every camera preset works from its button',not bad,bad or g)
def markers():
    ids=js(f"Object.keys({X}cfg.bay.parts)"); r=[]
    for i in ids:
        sel(f"{B}[data-v=overview]"); q=settle(120); step(14,33); p=js(f"(()=>{{const m={X}bayUI.marks['{i}'].el,r=m.querySelector('i').getBoundingClientRect();return [m.classList.contains('in'),r.x+13,r.y+13,innerWidth,innerHeight]}})()")
        if not(p[0] and 0<p[1]<p[3] and 0<p[2]<p[4]): r.append((i,'marker not on screen',p)); continue
        press(p[1],p[2]); settle(120); step(14,33); ev(['wait',450]); o=js(f"({{open:{X}bayUI.sel,t:document.querySelector('{B}.gb-card h3').innerText,w:document.querySelector('{B}.gb-card').getBoundingClientRect().toJSON()}})"); w=o['w']; fit=w['x']>=-1 and w['right']<=p[3]+1 and w['y']>=-1 and w['bottom']<=p[4]+1; g=js(gap); scr('p_'+i)
        seen=js(f"(()=>{{const p={X}cfg.bay.parts['{i}'].at,o=GBG.CARS.{NAME}.position,v=new GBG.THREE.Vector3(p[0]+o.x,p[1],p[2]+o.z).project(GBG.camera);return [(v.x*.5+.5)*innerWidth,(.5-v.y*.5)*innerHeight]}})()"); clear=not(w['x']<=seen[0]<=w['right'] and w['y']<=seen[1]<=w['bottom']) and 0<seen[0]<p[3] and 0<seen[1]<p[4]
        if o['open']!=i or not fit or not clear or g[0]<.05: r.append((i,o['open'],fit,clear,seen,g))
        sel(B+'.gb-card .x'); step(4); ev(['wait',450]); 
        if js(X+'bayUI.sel'): r.append((i,'did not close'))
    ok(f'{len(ids)} component markers open their card, card fits, part stays in view',not r,r or ids)
def free():
    sel(f"{B}[data-v=overview]"); settle(120); W,Hh=js('[innerWidth,innerHeight]'); cx,cy=W//2,Hh//2-40; g=[]; near0=cam()
    if T:
        for dx,dy in((260,0),(-420,40),(0,300),(60,-420),(300,200)):
            ev(['touch','touchStart',[[cx,cy]]]); [ev(['touch','touchMove',[[cx+dx*k/6,cy+dy*k/6]]]) for k in range(1,7)]; ev(['touch','touchEnd',[]]); step(14,33); g.append(js(gap))
        ev(['touch','touchStart',[[cx-30,cy],[cx+30,cy]]]); [ev(['touch','touchMove',[[cx-30-20*k,cy],[cx+30+20*k,cy]]]) for k in range(1,7)]; ev(['touch','touchEnd',[]]); step(20,33); g.append(js(gap))
    else:
        for b in((420,0),(-700,60),(0,420),(80,-560),(500,260),(-300,-420)):
            ev(['move',cx,cy],['down']); [ev(['move',cx+b[0]*k/8,cy+b[1]*k/8]) for k in range(1,9)]; ev(['up']); step(14,33); g.append(js(gap))
        ev(['move',cx,cy]); [ev(['wheel',-240]) for _ in range(14)]; step(20,33); g.append(js(gap)); scr('z_in')
        for b in((420,200),(-600,-300),(200,500),(0,-700)):
            ev(['move',cx,cy],['down']); [ev(['move',cx+b[0]*k/8,cy+b[1]*k/8]) for k in range(1,9)]; ev(['up']); step(14,33); g.append(js(gap))
        [ev(['wheel',240]) for _ in range(20)]; step(20,33); g.append(js(gap)); q=js("GBG.camera.position.y"); ok('camera never drops under the floor',q>.05,q)
    ok('orbit, zoom and pan: camera never enters the hood or the engine',min(x[0] for x in g)>.04,[x[0] for x in g]); ok('  still in inspection, still in control',hs()['mode']=='bay' and js('GBG.controls.enabled'),hs())
def shut(pr,c0):
    sel(B+'[data-a=shut]'); tr=[]
    for k in range(160):
        step(1,33); q=hs(); tr.append((q['s'],q['a']))
        if k==20: scr('3_closing')
        if not q['vis'] and not q['mv']: break
    a=[x[1] for x in tr]; jump=max(abs(x-y) for x,y in zip(a,a[1:])); ok('Close hood lowers it in 1.5 to 2.6 s and latches flush',1.5<=len(tr)*.033<=2.6 and a[-1]==0 and jump<3.2,f'{len(tr)*.033:.2f}s, biggest step {jump:.2f}, last {a[-6:]}'); q=settle(200); step(40); ok('back to the same outside view',q['mode']=='orbit' and near(cam()[:6],pr[:6],.02),[cam()[:6],pr[:6]])
    c1=js(CALLS); ok('no engine drawn once closed',abs(c1[0]-c0[0])<=1 and abs(c1[1]-c0[1])<50 and not js(H+'visible'),(c0,c1)); h=js(f"(()=>{{const h=GBG.scene.getObjectByName('hood');return [h?.rotation.z,h?.rotation.x,h?.rotation.y]}})()"); ok('hood pose restored exactly',all(abs(v or 0)<1e-6 for v in h),h); scr('4_closed_again')
def onhood():
    front(); p=hoodpx(); assert p,'hood not pickable'; press(*p); ev(['wait',60]); step(4,33); w=hs(); q=settle(260); ok('tapping the hood itself opens it',w['want'] and q['mode']=='bay' and q['s']==1,(p,q))
    sel(B+'[data-v=under]'); settle(120); step(20,33); p=hoodpx(); assert p,'underside not pickable'; press(*p); q=settle(260); ok('tapping the raised hood closes it',not q['vis'] and q['mode']=='orbit',q)
def reverse():
    if hs()['mode']=='bay': sel(B+'[data-a=shut]'); settle(260)
    front(); sel(U+'[data-t=hood]'); tr=[]
    for _ in range(26): step(1,33); tr.append(hs()['a'])
    top=tr[-1]; js(X+'hoodToggle();1') if js(f"!document.querySelector('{B}[data-a=shut]')") else sel(B+'[data-a=shut]')
    for _ in range(120):
        step(1,33); q=hs(); tr.append(q['a'])
        if not q['vis']: break
    j=max(abs(a-b) for a,b in zip(tr,tr[1:])); ok('closing mid-way turns it round smoothly',tr[-1]==0 and j<3.2 and max(tr)<top+8,f'turned at {top:.1f}, peak {max(tr):.1f}, biggest step {j:.2f}'); settle(200)
    front(); sel(U+'[data-t=hood]'); settle(260); sel(B+'[data-a=shut]'); tr=[]
    for _ in range(38): step(1,33); tr.append(hs()['a'])
    bn=(B+'[data-a=shut]') if js(f"!!document.querySelector('{B}[data-a=shut]')") else (U+'[data-t=hood]'); t=js(f"document.querySelector('{bn}').innerText"); low=tr[-1]; sel(bn)
    for _ in range(100): step(1,33); tr.append(hs()['a'])
    q=settle(200); j=max(abs(a-b) for a,b in zip(tr,tr[1:])); ok('opening again while it is closing',t.strip().lower()=='open hood' and q['mode']=='bay' and q['s']==1 and j<3.2 and 0<low<45,f'button said {t!r}, turned at {low:.1f}, biggest step {j:.2f}'); sel(B+'[data-a=shut]'); settle(260)
    bt=lambda: (B+'[data-a=shut]') if js(f"!!document.querySelector('{B}[data-a=shut]')") else (U+'[data-t=hood]'); n=0; tr=[]
    for k in range(14):
        try: sel(bt()); n+=1
        except Exception as e: k<8 and print('   not pressable',k,str(e)[-90:],hs())
        for _ in range(2+k%5): step(1,33); tr.append(hs()['a'])
    q=settle(400); j=max(abs(a-b) for a,b in zip(tr,tr[1:])); st=(q['mode']=='bay' and q['s']==1) or (q['mode']=='orbit' and not q['vis']); ok('rapid presses end in a clean state',st and j<3.2 and js('GBG.controls.enabled'),(n,round(j,2),q)); 
    if q['mode']=='bay': sel(B+'[data-a=shut]'); settle(260)
def early():
    for wait_,what in((6,'top'),(45,'driver'),(70,'top')):
        front(); sel(U+'[data-t=hood]'); step(wait_,33); sel(f"{B}[data-v={what}]"); q=settle(300); step(20,33); g=js(f"[GBG.controls.minDistance,GBG.controls.maxDistance,GBG.camera.near,document.body.className,GBG.camera.position.distanceTo(GBG.controls.target),{X}bayView]"); want=js(f"(()=>{{const v={X}cfg.bay.views.find(q=>q.id==='{what}'),t=innerHeight>innerWidth?{{...v,...(v.tall||{{}})}}:v;return Math.hypot(...t.p.map((x,i)=>x-t.t[i]))}})()"); ok(f'choosing a camera {wait_} frames into the opening lands properly',q['mode']=='bay' and q['s']==1 and g[0]<1 and g[2]<.05 and 'gx-fly' not in g[3] and abs(g[4]-want)<.35 and g[5]==what,(g,round(want,2))); sel(B+'[data-a=shut]'); settle(260)
    front(); sel(U+'[data-t=hood]'); step(40,33); js(f"{X}bayPart(Object.keys({X}cfg.bay.parts)[0]);1"); q=settle(300); g=js(f"[GBG.controls.minDistance,document.body.className,{X}bayUI.sel]"); ok('choosing a part during the opening lands properly',q['mode']=='bay' and g[0]<1 and 'gx-fly' not in g[1] and g[2],g); sel(B+'[data-a=shut]'); settle(260)
def keysx():
    if T: return
    front(); js("document.activeElement.blur();1"); ev(['key','h']); q=settle(260); a=q['mode']=='bay'; ev(['key','Escape']); q=settle(200); b=q['mode']=='orbit' and q['s']==1; ev(['key','h']); q=settle(260); ok('H opens, Escape leaves with the hood up, H closes',a and b and not q['vis'],(a,b,q))
def out():
    front(); sel(U+'[data-t=hood]'); settle(260); sel(B+'[data-a=out]'); q=settle(200); step(10); scr('5_outside_open'); ok('Exterior view keeps the hood up',q['mode']=='orbit' and q['s']==1 and q['vis'],q)
    t=js(f"document.querySelector('{U}[data-t=hood]').innerText"); ok('  button now says Close hood',t.strip().lower()=='close hood',t)
    sel(U+'#gxSit'); 
    for _ in range(80):
        step(4,33)
        if js(X+'mode')=='seat': break
    step(40,33); q=hs(); ok('sitting down shuts the hood first',q['mode']=='seat' and not q['vis'],q); js(X+'exit();1'); settle(400)
def switch():
    other='brz' if NAME=='mustang' else 'mustang'; front(); sel(U+'[data-t=hood]'); settle(260); js(f"GBG.select('{other}');1"); step(140); a=js(f"({{b:document.body.className,v:{H}visible,s:{H}s,near:GBG.camera.near,minD:GBG.controls.minDistance,pan:GBG.controls.enablePan}})"); scr('6_other'); js(f"GBG.select('{NAME}');1"); step(140); q=hs(); ok('switching cars with the hood open tidies up',not a['v'] and 'gx-bay' not in a['b'] and q['mode']=='orbit' and not q['vis'],(a,q)); front(); sel(U+'[data-t=hood]'); q=settle(260); ok('  and it opens again afterwards',q['mode']=='bay' and q['s']==1,q); sel(B+'[data-a=shut]'); settle(260)
def mech():
    if T: return
    front(); sel(U+'[data-t=hood]'); settle(260); sel(B+'[data-a=out]'); settle(200); ev(['js',"document.querySelector('#mechBtn').click();1"],['wait',2500])
    for _ in range(34): step(20); ev(['wait',60])
    m=js(f"({{robot:document.querySelector('#mechBtn').classList.contains('robot'),v:{H}visible,s:{H}s,live:{X}live}})"); scr('7_mech'); ev(['js',"document.querySelector('#mechBtn').click();1"],['wait',400])
    for _ in range(44): step(20); ev(['wait',60])
    n=js(f"({{robot:document.querySelector('#mechBtn').classList.contains('robot'),v:{H}visible,s:{H}s,live:{X}live}})"); scr('8_back'); ok('MECH MODE with the hood up: hood shuts, robot forms, car comes back whole',m['robot'] and not m['v'] and not n['robot'] and n['live'] and n['s']==0,(m,n)); front(); sel(U+'[data-t=hood]'); q=settle(260); ok('  hood opens after MECH MODE',q['mode']=='bay',q); sel(B+'[data-a=shut]'); settle(260)
L=js("performance.getEntriesByType('resource').filter(r=>/bay\\//.test(r.name)).map(r=>r.name.split('/').pop())"); print('bay files fetched so far',L)
P=None
for f in (sys.argv[2].split(',') if len(sys.argv)>2 else ['button','presets','markers','free','shut','onhood','reverse','early','keysx','out','switch','mech']):
    try:
        if f=='button': P=button()
        elif f=='shut': shut(*P)
        else: globals()[f]()
    except Exception as e: ok(f,False,'crashed: '+repr(e)[:220]); traceback.print_exc()
r=ask(dict(ev=[['js','1']])); lg=[l for l in r['logs'] if 'Driver' not in l and 'KHR' not in l]; ok('no console errors',not lg,lg); json.dump(F.R,open(sys.argv[1],'w'),indent=1); print(sum(x['ok'] for x in F.R),'of',len(F.R),'passed')
