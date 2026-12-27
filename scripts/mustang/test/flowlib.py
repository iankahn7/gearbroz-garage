"""End-to-end checks with real browser input where a visitor would use it. flow.py mouse|touch out.json"""
import sys,json,math,time; from q import ask
T=__import__('os').environ.get('TOUCH')=='1'; R=[]
import os
def ev(*a):
    r=ask(dict(ev=list(a)),900)
    if 'error' in r: raise RuntimeError(r['error'][:400])
    return r['ev']
js=lambda s: ev(['js',s])[0]
step=lambda n,ms=50: ev(['step',ms,n])
def ok(name,cond,note=''): R.append(dict(test=name,ok=bool(cond),note=str(note)[:260])); print('PASS' if cond else 'FAIL',name,str(note)[:200],flush=True)
press=lambda x,y: ev(['tap',x,y] if T else ['click',x,y],['wait',40])
def sel(s):
    p=js(f"(()=>{{const b=([...document.querySelectorAll({json.dumps(s)})].find(e=>!e.closest('.gx-off'))||null);if(!b)return null;b.scrollIntoView?.({{block:'nearest'}});const r=b.getBoundingClientRect(),x=r.x+r.width/2,y=r.y+r.height/2,e=document.elementFromPoint(x,y);return e&&(b.contains(e)||e.contains(b))?[x,y]:['blocked',e?.className,r.x,r.y,r.width]}})()"); 
    if not p or p[0]=='blocked': raise RuntimeError(f'{s} not pressable {p}'[-200:])
    press(*p)
S=lambda k: js('GBG.mus.car.S.'+k); mode=lambda: js('GBG.mus.explorer.mode')
def wait_mode(m,n=260):
    for _ in range(n//10):
        step(10)
        if mode()==m and not js('GBG.mus.explorer.flying||GBG.mus.explorer.moving'): return True
    return False
cam=lambda: js('[...GBG.camera.position.toArray(),...GBG.controls.target.toArray(),GBG.camera.fov,GBG.camera.near,GBG.controls.minDistance,GBG.controls.maxDistance]')
def view(p,t): js(f"(()=>{{GBG.controls.autoRotate=false;GBG.camera.position.set({p});GBG.controls.target.set({t});GBG.controls.update();return 1}})()"); step(6)
def partpx(i): return js(f"(()=>{{const X=GBG.mus.explorer,W=innerWidth,H=innerHeight;X.sync();GBG.camera.updateMatrixWorld();const c=X.picker.census(GBG.camera,W>>1,H>>1,{{mode:X.mode}}),e=c.hits['{i}'];if(!e)return null;let b=null,bd=1e9;for(let y=e.y0;y<=e.y1;y++)for(let x=e.x0;x<=e.x1;x++)if(c.idAt(x,y)==='{i}'&&document.elementFromPoint(x*2+1,y*2+1)===GBG.renderer.domElement){{const d=Math.hypot(x-e.x,y-e.y);if(d<bd){{bd=d;b=[x*2+1,y*2+1]}}}}return b}})()")
near=lambda a,b,e=1e-3: max(abs(x-y) for x,y in zip(a,b))<e
