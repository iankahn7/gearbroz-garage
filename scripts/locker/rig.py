# real garage page on a stepped clock: performance.now and requestAnimationFrame are driven by hand, so a computer without a graphics card sees every frame at 60 a second
import time; from playwright.sync_api import sync_playwright
CLOCK="""(()=>{const rn=performance.now.bind(performance),rr=window.requestAnimationFrame.bind(window);let t=null,q=[],id=0;window.__real=rn;
performance.now=()=>t===null?rn():t;window.requestAnimationFrame=f=>{if(t===null)return rr(f);q.push(f);return ++id};
window.__freeze=()=>{t=rn();};window.__step=(n,draw=true,ms=16.6667)=>{const C=GBG.composer,o=C.render;if(!draw)C.render=()=>{};for(let i=0;i<n;i++){if(draw==='last')C.render=i===n-1?o:()=>{};t+=ms;const a=q;q=[];for(const f of a)f(t)}C.render=o;return t};})()"""
class Rig:
    def __init__(s,w=1280,h=720,mobile=False,url='/garage?internal=1',reduced=False,block=None):
        s.p=sync_playwright().start(); s.b=s.p.chromium.launch(args=['--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist'])
        kw=dict(is_mobile=True,has_touch=True,user_agent='Mozilla/5.0 (Linux; Android 14; Pixel 8) AppleWebKit/537.36 Chrome/130 Mobile Safari/537.36') if mobile else {}
        s.cx=s.b.new_context(viewport=dict(width=w,height=h),reduced_motion='reduce' if reduced else 'no-preference',**kw); s.pg=s.cx.new_page(); s.err=[]; s.log=[]
        s.pg.on('pageerror',lambda e:s.err.append(str(e)[:400])); s.pg.on('console',lambda m:m.type in('error','warning') and 'ReadPixels' not in m.text and 'parallel_shader' not in m.text and s.log.append(m.text[:300]))
        if block: s.pg.route(block,lambda r:r.abort())
        s.pg.add_init_script(CLOCK); s.pg.goto('http://127.0.0.1:8002'+url,wait_until='commit'); s.pg.wait_for_function("window.GBG&&GBG.locker&&!GBG.busy()",timeout=170000)
        s.pg.evaluate("GBG.locker.ready.then(()=>window.__rk=1)"); s.pg.wait_for_function("window.__rk",timeout=120000); s.pg.evaluate("GBG.controls.autoRotate=false;document.querySelector('#tSpin').classList.remove('on')"); s.pg.wait_for_timeout(1500); s.pg.evaluate("__freeze()"); s.step(5)
    def ev(s,e,*a): return s.pg.evaluate(e,*a)
    def step(s,n,draw=False): s.ev(f"__step({n},{'true' if draw is True else repr(draw) if draw else 'false'})")
    def shot(s,name): s.ev('GBG.wake(2000)'); s.step(2,True); s.pg.screenshot(path=f'/tmp/{name}.png',timeout=90000)
    def wait(s,cond,n=900):
        for _ in range(n):
            if s.ev('!!('+cond+')'): return True
            s.step(3); s.pg.wait_for_timeout(30)
        raise TimeoutError(cond)
    def phase(s): return s.ev("GBG.locker.view?.phase")
    def jeans(s,how='jeans'):
        s.ev(f"void GBG.locker.open('{how}')")
        for _ in range(600):
            s.step(6); s.pg.wait_for_timeout(100)
            if s.phase()=='jeans': break
        s.step(110); return s.phase()
    def close(s): s.b.close(); s.p.stop()
