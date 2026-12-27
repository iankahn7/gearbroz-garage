# local-only capture copy of the garage page (manual render, no adaptive quality)
s=open('/home/claude/gearbroz-garage/garage.html').read()
def R(a,b):
    global s
    assert a in s,a[:50]; s=s.replace(a,b,1)
R("  if (tier < 3 && now - startT > 5000) {","  if (false && tier < 3 && now - startT > 5000) {")
R("function loop() {\n  requestAnimationFrame(loop);\n","function loop() {\n  requestAnimationFrame(loop);\n  if (window.__manual) return;\n")
R("  if (isMobile && !SCENE) { if (paced","  if (isMobile && !SCENE) { if (false && paced")
R("  if (!needsDraw(now)) {","  if (!needsDraw(now) && !window.__go) {")
R("if (isMobile) gtao.enabled = false;","if (isMobile) gtao.enabled = false;\nwindow.__q = { get gtao() { return gtao; }, get bloom() { return bloom; }, get refl() { return refl; }, get composer() { return composer; }, renderer, scene };")
open('/home/claude/gearbroz-garage/garage-capture.html','w').write(s)
# deterministic stepping for tests: a virtual clock, frames on request, optional drawing
s=open('/home/claude/gearbroz-garage/garage-capture.html').read()
def R(a,b):
    global s
    assert a in s,a[:50]; s=s.replace(a,b,1)
R("<head>","<head><script>(()=>{const n=performance.now.bind(performance);window.__vt=null;performance.now=()=>window.__vt==null?n():window.__vt;window.__rt=n;})()</script>")
R("function loop() {\n  requestAnimationFrame(loop);\n  if (window.__manual) return;\n","function loop() {\n  if (!window.__go) requestAnimationFrame(loop);\n  if (window.__manual && !window.__go) return;\n")
R("  composer.render();\n  const busy","  if (window.__nodraw) { scene.updateMatrixWorld(); camera.updateMatrixWorld(); } else composer.render();\n  const busy")
R("window.__q = {","window.__q = { step(ms, n = 1, draw = false) { if (window.__vt == null) window.__vt = performance.now(); window.__manual = true; for (let i = 0; i < n; i++) { window.__vt += ms; window.__go = true; window.__nodraw = !draw; try { loop(); } finally { window.__go = false; window.__nodraw = false; } } },")
open('/home/claude/gearbroz-garage/garage-capture.html','w').write(s)
