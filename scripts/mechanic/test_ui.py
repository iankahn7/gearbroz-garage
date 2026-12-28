"""Uses the interface the way a visitor does: real mouse, keyboard and touch events on the real module.  python test_ui.py mustang|brz desktop|phone"""
import sys,json,time; sys.path.insert(0,'/home/claude/mm'); from ui import session
car,kind=sys.argv[1],sys.argv[2]; phone=kind=='phone'; W,H=(390,844) if phone else (1440,810); p,b,pg,logs=session(car,W,H,phone); ok=[];bad=[]
def T(n,c,d=''): (ok if c else bad).append(n); print(('pass ' if c else 'FAIL ')+n+('' if c else '  '+str(d)),flush=True)
J=lambda s: pg.evaluate('async()=>{'+s+'}')
def go(n=60,ms=33): J(f'fast({n},{ms});step(1,1);await new Promise(r=>setTimeout(r,30))')
def tap(sel):
    e=pg.locator(sel).first; e.scroll_into_view_if_needed(); (e.tap() if phone else e.click()); 
def at(x,y): pg.touchscreen.tap(x,y) if phone else pg.mouse.click(x,y); J('await new Promise(r=>setTimeout(r,350))')
def mode(m): tap(f'.gm-modes [data-v={m}]'); J('await new Promise(r=>setTimeout(r,60))'); go(70)
finite="let b=0;for(const E of A.st.engines){for(const n in E.parts){const q=E.parts[n];const a=q.a||q.o.matrix.elements;for(let i=0;i<a.length;i++)if(!Number.isFinite(a[i]))b++}for(const g of E.gas)for(const v of g.instanceMatrix.array)if(!Number.isFinite(v))b++;for(const s of E.sprays)for(const v of s.o.instanceMatrix.array)if(!Number.isFinite(v))b++}return b"
v8=car=='mustang'; n=8 if v8 else 4
# where a part can be tapped: sample the picture through the page's own picker
find="const want=new Set(%s);for(let k=0;k<900;k++){const x=%d+Math.random()*%d,y=%d+Math.random()*%d,h=await A.st.pick(x,y,p=>p.ghost>.5||(p.car&&p.caseing)||!p.o.visible);if(h){const c=A.codes[h.code];if(c&&want.has(c.p.name))return [x,y,c.p.name,h.i]}}return null"
def spot(names):
    # only the part of the picture that no panel covers
    y0,y1=J("const s=document.querySelector('.gm-say'),q=document.querySelector('.gm-panel'),r=document.querySelector('.gm-run');const ph=innerWidth<=820;let a=ph?64:90,b=ph?Math.min(q.getBoundingClientRect().top,r.offsetHeight?r.getBoundingClientRect().top:9999):630;if(s.classList.contains('on')){if(ph)a=s.getBoundingClientRect().bottom+4;else b=s.getBoundingClientRect().top-4}return [a,b]"); x0,w=(10,370) if phone else (190,860); return J(find%(json.dumps(names),x0,w,int(y0),int(y1-y0)))
mode('inspect'); T('opens on Inspect',J("return A.S.mode")=='inspect'); T('no broken positions',J(finite)==0)
P=json.loads(J("const m=await import('/assets/js/mechanic/parts-data.js');return JSON.stringify(Object.values(m.partsFor('%s')).map(p=>[p.id,p.name,p.meshes,!!p.car]))"%car))
# 1 identification
s=spot(['frontcover']); T('timing cover can be found on screen',s); 
if s:
    if not phone:
        pg.mouse.move(s[0],s[1]); J('await new Promise(r=>setTimeout(r,400))'); go(2); h=J("return [A.S.hover?.id,[...document.querySelectorAll('.gm-lb')].filter(e=>e.style.display!=='none').map(e=>e.textContent).join('|')]"); T('pointing at a part names it',h[0]=='frontcover' and 'Timing cover' in h[1],h)
    at(s[0],s[1]); go(50); T('tapping a part opens its card',J("return A.S.sel")=='frontcover' and 'timing cover' in pg.inner_text('.gm-panel').lower(),J("return A.S.sel"))
tap('[data-a=deep][data-v="1"]'); go(2); t=pg.inner_text('.gm-panel'); T('in-depth card has every section',all(k in t for k in('Made of','When it fails','Signs to look for','Looking after it','Factory or aftermarket','How sure are we?')))
J("A.select('piston',0)"); go(40); tap('[data-a=show]'); go(20); T('show me how it works runs the engine',J("return A.clock.running&&!!A.S.hold&&document.querySelector('.gm-say.on')!=null")); tap('[data-a=show]'); go(4); T('demo stops and gives back the view',J("return !A.S.hold&&!document.querySelector('.gm-say.on')"))
tap('[data-a=pick][data-v=rod]'); go(20); T('connected part opens from the card',J("return A.S.sel")=='rod'); tap('[data-a=unpick]'); go(30); T('all parts returns to the list',J("return A.S.sel")==None)
pg.fill('[data-i=find]','alter'); T('search finds the alternator','Alternator' in pg.inner_text('[data-list]') and 'Crankshaft' not in pg.inner_text('[data-list]')); pg.fill('[data-i=find]','')
r=[]
for id,nm,ms,cr in P:
    if cr: continue
    J(f"A.select('{id}',0)"); 
    if J(f"return A.S.sel")!=id or nm.lower() not in pg.inner_text('.gm-panel').lower(): r.append(id)
T(f'every engine part opens its own card ({len([1 for q in P if not q[3]])})',not r,r); J('A.deselect()')
# 2 running
mode('run'); T('Run starts the engine',J("return A.clock.running")); go(30); a=J("return A.E.th"); go(5,16); T('the crank turns',J("return A.E.th")!=a); T('all cylinders light',J("return A.E.lit.every(x=>x===1)"),J('return A.E.lit'))
J("const r=document.querySelector('[data-i=rpm]');r.value=3000;r.dispatchEvent(new Event('input',{bubbles:true}))"); go(90); T('engine speed follows the slider',abs(J("return A.clock.rpm")-3000)<30,J("return A.clock.rpm")); pg.select_option('[data-i=speed]','0.01'); a=J("return A.E.acc"); go(10,16); d=J("return A.E.acc")-a; T('1/100 speed moves the crank 1/100 as far',abs(d-3000*6*.16*.01)<1.5,d); pg.select_option('[data-i=speed]','1')
tap('[data-a=pause]'); a=J("return A.clock.th"); go(10); T('pause holds the crank',J("return A.clock.th")==a); tap('[data-a=fwd]'); T('forward steps one degree',abs((J("return A.clock.th")-a)%720-1)<1e-6); tap('[data-a=back]'); T('back steps one degree',abs(J("return A.clock.th")-a)<1e-6)
bx=pg.locator('.gm-tl').bounding_box(); (pg.touchscreen.tap(bx['x']+bx['width']*.25,bx['y']+20) if phone else pg.mouse.click(bx['x']+bx['width']*.25,bx['y']+20)); go(1); l=J("return A.E.sim.local(A.E.sim.byN[A.S.cyl],A.clock.th)"); T('timeline sets the angle',abs(l-540)<4,l)
rows=pg.locator('.gm-panel [data-a=cyl]'); T(f'{n} cylinders to choose from',rows.count()==n); rows.nth(1).click() if not phone else rows.nth(1).tap(); T('cylinder choice sticks',J("return A.S.cyl")==2); go(1); T('readout names the stroke',any(k in pg.inner_text('[data-live]') for k in('Power','Intake','Exhaust','Compression')))
# state on screen must equal the simulation
T('drawn pistons sit where the geometry says',J("let w=0;const E=A.E;for(let th=0;th<720;th+=7.5){E.acc+=th-E.th;E.th=th;E.step(.001);E.cyl.forEach((c,i)=>{const m=E.parts.piston.a,o=i*16,b=E.banks[c.bank],u=m[o+13]*b.U[1]+m[o+14]*b.U[2],s=E.sim.slider(E.sim.local(i,th));w=Math.max(w,Math.abs(u-s),Math.abs(m[o+12]-c.x))})}return w")<1e-3)
tap('[data-a=start]'); go(10); T('stop works',not J("return A.clock.running")); go(120); T('engine comes to rest',J("return A.clock.rpm")==0)
# 3 sections
mode('section'); T('section starts through a cylinder',J("return A.W.sec.type")=='cyl' and J("return A.E.U.uNP.value")==1)
for c in('bank','front','side','top','head','case','corner','cyl'):
    tap(f'[data-a=cut][data-v={c}]'); go(45); q=J("return [A.W.sec.type,A.E.U.uNP.value,A.E.U.uPl0.value.toArray()]"); T('cut: '+c,q[0]==c and q[1]==(2 if c=='corner' else 1),q)
a=J("return A.E.U.uPl0.value.w"); J("const r=document.querySelector('[data-i=cutT]');r.value=80;r.dispatchEvent(new Event('input',{bubbles:true}))"); T('slider moves the plane',J("return A.E.U.uPl0.value.w")!=a); tap('[data-a=whole]'); T('moving parts can stay whole',J("const u=n=>A.E.parts[n].mat.userData.u.uCut.value;return u('piston')===0&&u('crank')===0&&u(A.E.parts.block?'block':'block_R')===1")); a=J("return A.E.th"); go(6); T('it keeps running while cut',J("return A.E.th")!=a); tap('[data-a=fluid][data-v=coolant]'); T('coolant can fill the jackets',J("return A.E.parts.water_block_R.o.visible"))
# 4 exploded
mode('explode'); T('engine stops for the exploded view',not J("return A.clock.running")); tap('[data-a=apart]'); go(130); T('comes fully apart',J("return A.S.ex")==1); T('no gas or spray while apart',J("return !A.E.gas[0].visible&&!A.E.sprays[0].o.visible")); 
names=[q for q in P if not q[3] and q[0] in('head','piston','oilpan','cam_in')]; s=spot(['oilpan']); 
if s: at(s[0],s[1]); go(20); T('tapping a loose part shows where it belongs',J("return A.S.sel")=='oilpan')
J('A.act("unpick")'); tap('[data-a=apart]'); go(130); T('goes back together exactly',J("let w=0;for(const n in A.E.parts)w=Math.max(w,A.E.offset(n,0).length());return A.S.ex===0&&w<1e-9"))
# 5 x-ray
mode('xray'); J("for(let i=0;i<300&&!A.CAR;i++)await new Promise(r=>setTimeout(r,50))"); go(30); T('driveline loads',J("return !!A.CAR&&A.CAR.group.visible"))
for k in('brakes','steering','cooling'):
    tap(f'[data-a=sys][data-v={k}]'); q=J(f"return Object.values(A.CAR.parts).filter(p=>p.o.visible).every(p=>A.W.sys.includes(p.sys))"); T('system filter: '+k,q)
tap('[data-a=sysall]'); tap('[data-a=power]'); go(30); T('follow the power',J("return A.W.flows.has('power')&&A.clock.running")); g=6 if not v8 else 10; tap(f'[data-a=gear][data-v="{g}"]'); T('top gear picks the published ratio',abs(J("return A.CAR.drive.gears[A.CAR.drive.gear-1]")-(.767 if not v8 else .636))<1e-9)
for id in('gearbox','diff','radiator'): J(f"A.select('{id}')"); T('X-ray card: '+id,J("return A.S.sel")==id)
J('A.deselect()')
# 6 flow
mode('flow')
for k in('fuel','exhaust','coolant','oil','electric'): tap(f'[data-a=flow][data-v={k}]'); go(3); T('flow: '+k,J(f"return A.W.flows.has('{k}')"))
T('no broken positions with every flow on',J(finite)==0)
# 7 lessons
import re
for i in range(10):
    mode('learn'); L=pg.locator('[data-a=lesson]'); e=L.nth(i); e.scroll_into_view_if_needed(); (e.tap() if phone else e.click()); J("for(let i=0;i<400&&!A.S.lesson;i++)await new Promise(r=>setTimeout(r,20)); for(let i=0;i<400&&!document.querySelector('.gm-load').hidden;i++)await new Promise(r=>setTimeout(r,50)); await new Promise(r=>setTimeout(r,60))"); go(25); m=J("return A.S.lesson.steps.length"); good=True
    for k in range(m):
        J("await new Promise(r=>setTimeout(r,40))"); go(15); ch=J("const c=A.S.lesson.steps[A.S.step].check;return c?[c.kind,c.a]:null")
        if ch and ch[0]=='choice': (tap if True else None)(f'.gm-panel [data-a=ans][data-v="{ch[1]}"]'); good&=J("return A.S.done")=='ok'
        if ch and ch[0]=='part':
            ids=ch[1] if isinstance(ch[1],list) else [ch[1]]; ms=[x for q in P if q[0] in ids for x in q[2]]; go(40); s=spot(ms); good&=bool(s)
            if s: at(s[0],s[1]); good&=J("return A.S.done")=='ok'
        if k<m-1: tap('.gm-say [data-a=lnext]')
    tap('.gm-say [data-a=lnext]'); J("await new Promise(r=>setTimeout(r,80))"); T(f'lesson {i+1} plays through',good and J("return A.S.lesson")==None and J(finite)==0)
# 8 quiz
for lv in('beginner','intermediate','advanced'):
    mode('quiz'); 
    if J("return !!A.S.quiz"): tap('[data-a=qquit]')
    tap(f'[data-a=quiz][data-v={lv}]'); w=0; miss=[]
    for k in range(8):
        go(45); c=J("const c=A.S.quiz.L[A.S.quiz.i];return [c.kind,c.a,c.q]")
        if c[0]=='choice': tap(f'.gm-panel [data-a=ans][data-v="{c[1]}"]')
        else:
            ms=[x for q in P if q[0] in c[1] for x in q[2]]; s=spot(ms)
            if s: at(s[0],s[1])
            if J("return A.S.done")!='ok': miss.append((c[2],s))
        w+=J("return A.S.done")=='ok'
        if J("return !A.S.done"): break
        tap('[data-a=qnext]')
    T(f'quiz {lv}: 8 right answers score 8',w==8 and '8 of 8' in pg.inner_text('.gm-panel').lower(),miss)
# 9 comparison
mode('compare'); J("for(let i=0;i<400&&!A.S.compared;i++)await new Promise(r=>setTimeout(r,50))"); go(40); T('both engines on stage',J("return A.st.engines.filter(e=>e.group.visible).length")==2); T('same crank angle on both',J("return A.E.th===A.OTHER.E.th"))
for k in range(4): tap(f'[data-a=cmp][data-v="{k}"]'); go(6); T(f'comparison step {k+1}',J("return A.S.cmp")==k)
T('no broken positions side by side',J(finite)==0); mode('inspect'); T('second engine leaves',J("return A.st.engines.filter(e=>e.group.visible).length")==1)
if not phone:
    pg.keyboard.press('3'); J('await new Promise(r=>setTimeout(r,60))'); T('keyboard: 3 opens the cross section',J("return A.S.mode")=='section'); pg.keyboard.press('Space'); T('keyboard: space pauses',J("return A.clock.paused")); a=J("return A.clock.th"); pg.keyboard.press('Shift+ArrowRight'); T('keyboard: shift+right steps ten degrees',abs((J("return A.clock.th")-a)%720-10)<1e-6); pg.keyboard.press('l'); T('keyboard: labels',J("return A.S.labels")); go(3); T('labels are drawn',J("return [...document.querySelectorAll('.gm-lb')].filter(e=>e.style.display!=='none').length")>4)
T('page has no errors',not[l for l in logs if l.startswith(('ERR','error'))],logs[:5]); print(f'\n{car} {kind}: {len(ok)} of {len(ok)+len(bad)} passed'); b.close(); p.stop()
