# builds garage-xrlab.html: the garage page on a clock the test controls, with the headset emulator in front of it (never published)
R='/home/claude/gearbroz-garage/'; s=open(R+'garage.html').read()
def r(a,b):
    global s
    assert s.count(a)==1,(s.count(a),a[:70]); s=s.replace(a,b)
r('<head>\n','''<head><script>(()=>{const n=performance.now.bind(performance),raf=window.requestAnimationFrame.bind(window),caf=window.cancelAnimationFrame.bind(window);window.__vt=null;window.__hold=false;performance.now=()=>window.__vt==null?n():window.__vt;window.__rt=n;
let q=[],id=1e6;window.requestAnimationFrame=f=>{if(!window.__hold)return raf(t=>window.__hold?q.push([++id,f]):f(performance.now()));q.push([++id,f]);return id};window.cancelAnimationFrame=i=>{const k=q.findIndex(e=>e[0]===i);if(k>=0)q.splice(k,1);else caf(i)};
window.__tick=(ms=13.89,k=1)=>{if(window.__vt==null)window.__vt=n();for(let i=0;i<k;i++){window.__vt+=ms;const c=q;q=[];for(const[,f]of c)try{f(window.__vt)}catch(e){console.error('raf '+(e.stack||e))}}return q.length};})()</script>
<script src="/_iw/iwer.min.js"></script><script src="/_iw/iwer-sem.min.js"></script><script>(()=>{const Q=new URLSearchParams(location.search);if(Q.has('ua'))Object.defineProperty(navigator,'userAgent',{value:Q.get('ua')==='q'?'Mozilla/5.0 (X11; Linux x86_64; Quest 3S) AppleWebKit/537.36 (KHTML, like Gecko) OculusBrowser/41.0.0.0 Chrome/140.0.0.0 VR Safari/537.36':Q.get('ua'),configurable:true});if(Q.has('stub')){Object.defineProperty(navigator,'xr',{value:{isSessionSupported:async()=>true,addEventListener(){}},configurable:true});return}if(Q.has('noxr'))return;if(Q.has('noinst')){new IWER.XRDevice(IWER.metaQuest3);return}const d=window.__dev=new IWER.XRDevice(IWER[Q.get('dev')||'metaQuest3S']||IWER.metaQuest3);d.installRuntime();d.stereoEnabled=Q.has('stereo');d.position.set(0,1.68,0);d.fovy=Q.has('fov')?+Q.get('fov'):1.45;})()</script>
''')
r("  if (tier < 3 && now - startT > 5000)","  if (false && tier < 3 && now - startT > 5000)")
open(R+'garage-xrlab.html','w').write(s)
