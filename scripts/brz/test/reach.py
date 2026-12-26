"""Reaches for every control with real browser input. For each one: bring it into view, find a pixel where the part can really be seen,
press there with a mouse click or a finger tap, check the card that opens, then press every preview button in it and Reset.
usage: reach.py mouse|touch out.json [prefix,prefix...]"""
import sys,json,time; from q import ask
kind,out=sys.argv[1],sys.argv[2]; only=sys.argv[3].split(',') if len(sys.argv)>3 else None; T=kind=='touch'
def ev(*a):
    r=ask(dict(ev=list(a)),600)
    if 'error' in r: raise RuntimeError(r['error'][:300])
    return r['ev']
LIB=r"""window.__t={ px(id){const X=GBG.brz.explorer,G=GBG,W=innerWidth,H=innerHeight,k=3,w=Math.round(W/k),h=Math.round(H/k);X.sync();G.camera.updateMatrixWorld();const c=X.picker.census(G.camera,w,h,{mode:X.mode});const dom=(x,y)=>{const e=document.elementFromPoint(x,y);return e===G.renderer.domElement};
 const reg=GBG.brz.cfg.region(id,GBG.brz.car.S,GBG.brz.cab); if(reg){const p=X.centre(id).project(G.camera);const x=(p.x*.5+.5)*W,y=(-p.y*.5+.5)*H;const tries=[[0,0]];const r=X.rect(id);for(const a of [-.35,.35])for(const b of [-.35,.35])tries.push([a*(r.x1-r.x0),b*(r.y1-r.y0)]);for(const a of [-.44,.44]){tries.push([a*(r.x1-r.x0),0],[0,a*(r.y1-r.y0)])}for(const [a,b] of tries){if(dom(x+a,y+b)&&X.pickAt(x+a,y+b,1.5)===id)return [x+a,y+b,r.x1-r.x0,r.y1-r.y0]}return null}
 const e=c.hits[id]; if(!e)return null; let best=null,bd=-1;const W0=w; const at=(i,j)=>i>=0&&j>=0&&i<w&&j<h&&c.idAt(i,j)===id; for(let j=e.y0;j<=e.y1;j++)for(let i=e.x0;i<=e.x1;i++){if(!at(i,j))continue;let q=0;for(let r=1;r<8;r++){if(at(i-r,j)&&at(i+r,j)&&at(i,j-r)&&at(i,j+r))q=r;else break}const s=q*3-Math.hypot(i-e.x,j-e.y)*.25;if(s>bd||best===null){if(dom((i+.5)*k,(j+.5)*k)){bd=s;best=[(i+.5)*k,(j+.5)*k]}}} const r=X.rect(id);return best&&[...best,r.x1-r.x0,r.y1-r.y0]},
 st(){const X=GBG.brz.explorer;return {open:X.ui.open,h:document.querySelector('.gx-card h3')?.textContent,mode:X.mode}}, S(){const s=JSON.parse(JSON.stringify(GBG.brz.car.S));for(const k of ['rpm','rpmShown','coolant','check','seq','lamps','ign'])if(k!=='ign')delete s[k];return JSON.stringify(s)},
 acts(){return [...document.querySelectorAll('.gx-card .acts button')].filter(b=>b.style.display!=='none').map(b=>({i:b.dataset.i,alt:b.dataset.alt,t:b.innerText.trim(),hold:(b.getAttribute('aria-label')||'').includes('press and hold')}))},
 btn(s){const b=document.querySelector('.gx-card '+s);if(!b)return null;b.scrollIntoView({block:'center'});const r=b.getBoundingClientRect(),x=r.x+r.width/2,y=r.y+r.height/2;const e=document.elementFromPoint(x,y);return e&&b.contains(e)?[x,y,r.width,r.height]:null} };1"""
press=lambda x,y: ['tap',x,y] if T else ['click',x,y]
def settle(n=60):
    for _ in range(12):
        if not ev(['step',50,n//4],['js','GBG.brz.explorer.moving||GBG.brz.explorer.flying'])[1]: return
def diff(a,b):
    a,b=json.loads(a),json.loads(b); d=[]
    def w(p,x,y):
        if isinstance(x,dict) and isinstance(y,dict): [w(p+[k],x.get(k),y.get(k)) for k in {*x,*y}]
        elif x!=y: d.append('.'.join(p)+f': {x} -> {y}')
    w([],a,b); return d
ev(['js',LIB]); 
if ev(['js','__t.st()'])[0]['mode']!='seat': raise SystemExit('sit in the car first')
ids=ev(['js','GBG.brz.cfg.order'])[0]; names=ev(['js','Object.fromEntries(GBG.brz.cfg.order.map(i=>[i,GBG.brz.cfg.data[i].n]))'])[0]
ids=[i for i in ids if not i.startswith('ext.') and (not only or any(i.startswith(p) for p in only))]
LIT=dict(turnL="car.do('turn','L')",turnR="car.do('turn','R')",high="car.do('lights','on');car.do('high')",park="car.do('lights','park');car.do('info',0)",brake="car.do('info',0)",belt="car.do('info',0)",master="car.do('info',0);car.do('trunk')",trac="car.do('trac')",vsc="car.do('vsc')",cruise="car.do('cruise')",coolant="car.do('startSeq')",check="car.do('press');car.do('press')",battery="car.do('press');car.do('press')",oil="car.do('press');car.do('press')",abs="car.do('press');car.do('press')",skid="car.do('press');car.do('press')",airbag="car.do('press');car.do('press')",steer="car.do('press');car.do('press')")
R={}; t0=time.time(); ev(['js','GBG.brz.explorer.closeCard(true);1'])
for n,i in enumerate(ids):
    r=R[i]=dict(name=names[i],reach=False)
    try:
        ev(['js',"(()=>{const X=GBG.brz.explorer,car=GBG.brz.car;X.closeCard(true);car.settle();X.arrive();car.S.ign='off';return 1})()"]); lamp=i[5:] if i.startswith('lamp.') else None
        if lamp:
            if lamp not in LIT: r['note']='never lit in the parked preview; reachable through Find a control'; continue
            ev(['js',"(()=>{const car=GBG.brz.car;"+LIT[lamp]+";return 1})()"],['step',50,60 if lamp=='coolant' else 4])
        ev(['js',f"GBG.brz.explorer.goto({json.dumps(i)},false);1"],['step',50,8]); need=ev(['js',f"!!GBG.brz.cfg.data[{json.dumps(i)}].need"])[0]
        if need: ev(['wait',320],['step',50,12])   # covers open first, then the view moves in
        if lamp and lamp in('abs','skid','airbag','steer','check','battery','oil'): ev(['js',"(()=>{const X=GBG.brz.explorer,v=X.viewOf('cl.tach');1})()"],['step',50,22])
        else: settle(44)
        p=None
        for _ in range(8):   # a flashing arrow is only a target while it is lit
            p=ev(['js',f"__t.px({json.dumps(i)})"])[0]
            if p: break
            ev(['step',50,3])
        if not p: r['note']='no visible pixel from its view'; continue
        r['px']=[round(v,1) for v in p]; ev(press(p[0],p[1]),['wait',30],['step',50,2]); s=ev(['js','__t.st()'])[0]; r['opened']=s['open']; r['reach']=s['open']==i and s['h'].lower()==names[i].lower()
        if not r['reach']: continue
        ev(["wait",330]); settle(40); base=ev(['js','__t.S()'])[0]; acts=ev(['js','__t.acts()'])[0]; r['acts']={}; done=set()
        for _ in range(9):
            todo=[a for a in ev(['js','__t.acts()'])[0] if (a['i'],a['alt']) not in done]
            if not todo: break
            a=todo[0]; done.add((a['i'],a['alt'])); sel=f'[data-i="{a["i"]}"]' if a['i'] is not None else f'[data-alt="{a["alt"]}"]'; b0=ev(['js','__t.S()'])[0]; q=ev(['js','__t.btn('+json.dumps(sel)+')'])[0]
            if not q: r['acts'][a['t']]='button not pressable'; continue
            if a['hold']:
                if T: ev(['touch','touchStart',[[q[0],q[1]]]],['wait',40],['step',40,12],['wait',60]); mid=ev(['js','__t.S()'])[0]; ev(*[z for _ in range(8) for z in(['step',50,10],['wait',45])],['touch','touchEnd',[]])
                else: ev(['move',q[0],q[1]],['down'],['wait',40],['step',40,12],['wait',60]); mid=ev(['js','__t.S()'])[0]; ev(*[z for _ in range(8) for z in(['step',50,10],['wait',45])],['up'])
                early=[d for d in diff(b0,mid)]; 
            else: ev(press(q[0],q[1]),['wait',30]); early=None
            ev(['step',50,2]); d=diff(b0,ev(['js','__t.S()'])[0]); live=ev(['js',"document.querySelector('.gx-card .live')?.textContent||''"])[0]; seq=ev(['js','GBG.brz.car.busy()'])[0]
            r['acts'][a['t']+(' (alt)' if a['alt'] is not None else '')]=dict(changed=d[:6],said=live[:90],seq=seq,**({'early':early} if early else {})); 
            if ev(['js','__t.st()'])[0]['open']!=i: r['acts'][a['t']]['moved_to']=ev(['js','__t.st()'])[0]['open']; break
        if ev(['js','__t.st()'])[0]['open']==i and r['acts'] and ev(['js',"(()=>{const b=document.querySelector('[data-f=reset]');return b&&!b.hidden})()"])[0]:
            q=ev(['js','__t.btn("[data-f=reset]")'])[0]; 
            if q: ev(press(q[0],q[1]),['wait',30],['step',50,3]); r['reset']=diff(base,ev(['js','__t.S()'])[0])[:5]
            else: r['reset']='not pressable'
        q=ev(['js','__t.btn(".gx-x")'])[0]; ev(press(q[0],q[1]),['wait',20],['step',50,1]); r['closed']=ev(['js','__t.st()'])[0]['open'] is None
    except Exception as e: r['error']=str(e)[:300]
    if n%25==0: json.dump(R,open(out,'w'),indent=1); print(n,i,round(time.time()-t0),flush=True)
json.dump(R,open(out,'w'),indent=1); bad={i:(r.get('note') or r.get('opened') or r.get('error')) for i,r in R.items() if not r['reach']}; print(len(R),'tried',sum(r['reach'] for r in R.values()),'reached; not:',bad)
