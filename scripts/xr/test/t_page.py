import sys; sys.path.insert(0,'/home/claude/ign'); from gi import *
import shot
from playwright.sync_api import sync_playwright
from garage import *
def go(w,h,mobile,tag):
    p=sync_playwright().start(); b=p.chromium.launch(headless=False,args=['--use-gl=angle','--use-angle=gl','--ignore-gpu-blocklist','--in-process-gpu','--no-sandbox']); cx=b.new_context(viewport=dict(width=w,height=h),**(dict(is_mobile=True,has_touch=True,device_scale_factor=2) if mobile else {})); pg=cx.new_page(); pg.set_default_timeout(200000); req=[]; er=[]
    pg.on('request',lambda r:req.append(r.url)); pg.on('pageerror',lambda e:er.append(str(e)[:300]))
    import re; NM='/home/claude/garage/node_modules/three/'
    def route(r):
        u=r.request.url; m=re.match(r'https://cdn.jsdelivr.net/npm/three@[^/]+/(.*)',u)
        if m: return r.fulfill(path=NM+m.group(1),content_type='application/javascript')
        return shot.serve(r) if u.startswith('http://dev.local/') else r.abort()
    pg.route('**/*',route); pg.goto('http://dev.local/garage-capture.html?internal=1'); pg.wait_for_function("!document.getElementById('loader')&&window.GBG&&GBG.ign&&GBG.vr"); J=lambda s:pg.evaluate('async()=>{'+s+'}')
    for _ in range(12): J("__q.step(50,6,false);await new Promise(r=>setTimeout(r,120))")
    x=[u for u in req if '/xr/' in u or 'iwer' in u]; print(tag,'xr files loaded while browsing:',[u.split('/')[-1] for u in x], 'errors',er)
    print(J("const r=document.querySelector('#xrBar button').getBoundingClientRect(),o=[];for(const e of document.querySelectorAll('button,a')){if(e.closest('#xrBar')||e.closest('.xrc')||!e.offsetParent&&getComputedStyle(e).position!=='fixed')continue;const q=e.getBoundingClientRect(),s=getComputedStyle(e);if(q.width&&s.visibility!=='hidden'&&+s.opacity>.05&&q.left<r.right&&q.right>r.left&&q.top<r.bottom&&q.bottom>r.top)o.push(e.id||e.className||e.textContent.slice(0,20))}return {btn:document.querySelector('#xrBar').innerText,box:[r.x,r.y,r.width,r.height].map(Math.round),overlaps:o}"))
    pic=lambda n:(J("__q.step(16.67,1,true);const c=GBG.renderer.domElement;let i=document.querySelector('#__s');if(!i){i=new Image();i.id='__s';i.style.cssText='position:fixed;inset:0;width:100vw;height:100vh;z-index:0;pointer-events:none';c.after(i)}i.src=c.toDataURL('image/jpeg',.9);await i.decode()"),pg.screenshot(path=f'/tmp/p_{tag}_{n}.jpg',type='jpeg',quality=88))
    pic('home'); (pg.tap if mobile else pg.click)('#xrBar button',timeout=8000); pg.wait_for_timeout(300); pic('card'); print('card open:',J("return document.querySelector('.xrc').classList.contains('on')")); pg.keyboard.press('Escape'); pg.wait_for_timeout(200); print('closes on Escape:',J("return !document.querySelector('.xrc').classList.contains('on')")); b.close(); p.stop()
go(1280,720,False,'desk'); go(1024,700,False,'mid'); go(390,844,True,'phone')
