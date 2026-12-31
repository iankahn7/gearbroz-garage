# the same nine stops in any version. GBROOT chooses the build
from xrig import *
tag=sys.argv[1]; q='&stereo=1&ua=q'; x=VR(1200,640,q=q)
# count the work the driver is given
x.J("""const g=GBG.renderer.getContext(),C=window.__C={prog:0,link:0,tex:0,buf:0,uni:0,bytes:0,texb:0};const w=(n,f)=>{const o=g[n].bind(g);g[n]=(...a)=>{f(a);return o(...a)}};w('linkProgram',()=>C.link++);w('useProgram',()=>C.prog++);w('bindTexture',()=>C.tex++);for(const n of['uniform1f','uniform2f','uniform3f','uniform4f','uniform1i','uniform3fv','uniform4fv','uniformMatrix4fv','uniformMatrix3fv','uniform2fv','uniform1fv'])w(n,()=>C.uni++);for(const n of['bufferData','bufferSubData'])w(n,a=>{C.buf++;const d=a[1]?.byteLength??a[2]?.byteLength??0;C.bytes+=d});for(const n of['texImage2D','texSubImage2D','texStorage2D'])w(n,()=>C.texb++)""")
t=time.time(); x.enter(); x.secs(1); print('entered',round(time.time()-t,1)); x.J("window.__nodraw=false;GBG.vr.app.gov.tick=()=>false")
STOPS=[('between',[5.35,1.65,0],[0,.75,0],''),('mustang',[2.0,1.62,.45],[.6,.75,2.35],''),('brz',[2.0,1.62,-.45],[.6,.7,-2.35],''),('paint_close',[1.25,1.45,1.05],[1.0,.75,1.7],''),('bay',[3.0,1.66,1.7],[1.5,.95,2.35],"GBG.vr.app.mode.actions.pick('mustang');GBG.vr.app.mode.actions.hood()"),('wide',[-7,1.65,7],[0,.6,0],''),('menu',[5.35,1.65,0],None,'')]
OUT={}
def meas(n,k=10):
    x.J("__tick(13.89,3)"); r=x.J(f"""const R=GBG.renderer,g=R.getContext(),A=GBG.vr.app,C=__C,px=new Uint8Array(4),fin=()=>g.readPixels(0,0,1,1,g.RGBA,g.UNSIGNED_BYTE,px);const c0={{...C}},ms=[],cpu=[];for(let i=0;i<{k};i++){{fin();const a=__rt();__tick(13.89,1);const b=__rt();fin();ms.push(__rt()-a);cpu.push(b-a)}}ms.sort((a,b)=>a-b);cpu.sort((a,b)=>a-b);const d={{}};for(const i in C)d[i]=+((C[i]-c0[i])/{k}).toFixed(1);const T=R.info;return {{draws:A.draws,tris:Math.round(A.tris/1000),soft_ms:+ms[{k}>>1].toFixed(0),programs:T.programs.length,geos:T.memory.geometries,texs:T.memory.textures,...d}}"""); OUT[n]=r; print(n,r); im=x.shot(f'/tmp/{tag}_{n}.jpg')
x.J("await HX.press('intro','Start exploring')"); l0=x.J("return __C.link")
for n,p,look,js in STOPS:
    if js: x.J(js); x.secs(3)
    x.J(f"GBG.vr.app.move.stand({p[0]},{p[2]})"); x.secs(.3); a=x.J("return __C.link")
    if look: x.J(f"HX.look({look},{p})")
    if n=='menu': x.J("GBG.vr.app.act('menu');__tick(13.89,3);HX.look(HX.v(0,0,0).setFromMatrixPosition(HX.panel('menu').node.matrixWorld))")
    x.secs(.3); x.J("window.__nodraw=false;__tick(13.89,2)"); b=x.J("return __C.link"); meas(n); OUT[n]['compiled_on_arrival']=b-a
x.J("GBG.vr.app.act('menuOff');GBG.vr.app.mode.actions.hood()"); x.secs(3)
for c in('mustang','brz'):
    a=x.J("return __C.link"); x.J(f"GBG.vr.app.mode.sit('{c}','L')"); x.secs(2.5); x.J("window.__nodraw=false;__dev.quaternion.set(0,0,0,1);HX.look(GBG.vr.app.head.p.clone().add(HX.v(.8,-.22,.02)))"); b=x.J("return __C.link"); meas('seat_'+c); OUT['seat_'+c]['compiled_on_arrival']=b-a
    if c=='mustang': x.J("GBG.vr.app.mode.actions.engine()"); x.secs(6); x.J("window.__nodraw=false"); meas('running'); x.J("GBG.vr.app.mode.actions.engine()"); x.secs(1.5)
    x.J("GBG.vr.app.mode.actions.out()"); x.secs(1.5)
print('log',x.J("return GBG.vr.app.log")); json.dump(OUT,open(f'/tmp/{tag}.json','w')); x.close()
