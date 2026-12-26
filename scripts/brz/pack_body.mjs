import { NodeIO } from '/home/claude/garage/node_modules/@gltf-transform/core/dist/index.js';
import { ALL_EXTENSIONS } from '/home/claude/garage/node_modules/@gltf-transform/extensions/dist/index.js';
import { compactPrimitive, weld, prune, dedup, reorder, meshopt } from '/home/claude/garage/node_modules/@gltf-transform/functions/dist/index.js';
import { MeshoptEncoder, MeshoptDecoder, MeshoptSimplifier } from '/home/claude/garage/node_modules/meshoptimizer/index.js';
await MeshoptEncoder.ready; await MeshoptSimplifier.ready; await MeshoptDecoder.ready;
const io=new NodeIO().registerExtensions(ALL_EXTENSIONS).registerDependencies({'meshopt.encoder':MeshoptEncoder,'meshopt.decoder':MeshoptDecoder});
const d=await io.read('body_raw.glb'); const tri=()=>{let t=0,p=0;for(const m of d.getRoot().listMeshes())for(const q of m.listPrimitives()){t+=q.getIndices().getCount()/3;p++}return `${t|0} tris ${p} prims`}; console.log('in',tri());
const UV=/carbon|tip/; for(const m of d.getRoot().listMeshes())for(const q of m.listPrimitives())if(!UV.test(q.getMaterial().getName())){const u=q.getAttribute('TEXCOORD_0');q.setAttribute('TEXCOORD_0',null);}
await d.transform(weld());
const R={gb_rim:.42,gb_light_grey:.4,gb_lampdark:.45,gb_lamp:.5,gb_taildark:.3,gb_reverse:.35,gb_disc:.4,gb_caliper:.4,gb_trim:.45,gb_paint:.62,gb_metal:.45,gb_tire:.5,gb_badge:.6,gb_taillight:.5,gb_under:.6,gb_lining:.5,gb_glass:.7};
for(const m of d.getRoot().listMeshes())for(const q of m.listPrimitives()){
  const P=q.getAttribute('POSITION'),n=P.getCount(),N=q.getAttribute('NORMAL'),e=[],nm=q.getMaterial().getName(); const pos=new Float32Array(n*3),at=new Float32Array(n*3);
  for(let i=0;i<n;i++){P.getElement(i,e);pos.set(e.slice(0,3),i*3);N.getElement(i,e);at.set(e.slice(0,3),i*3);}
  const idx=new Uint32Array(q.getIndices().getArray()); if(idx.length<600||/carbon|tip|steel|jamb|seal|plate/.test(nm))continue; const r=R[nm]||.6; const [out]=MeshoptSimplifier.simplifyWithAttributes(idx,pos,3,at,3,[.4,.4,.4],null,Math.floor(idx.length*r/3)*3,.0009,[]);
  q.setIndices(d.createAccessor().setType('SCALAR').setArray(out).setBuffer(d.getRoot().listBuffers()[0])); }
for(const m of d.getRoot().listMeshes())for(const q of m.listPrimitives())compactPrimitive(q);
await d.transform(prune({keepAttributes:true,keepLeaves:true}),dedup({keepUniqueNames:true}),weld()); console.log('out',tri());
for(const m of d.getRoot().listMeshes())for(const q of m.listPrimitives())if(/carbon/.test(q.getMaterial().getName())){ // weave coordinates: shift by whole tiles, store /256
  const a=q.getAttribute('TEXCOORD_0').clone(),lo=a.getMin([]); for(let i=0;i<a.getCount();i++){const e=a.getElement(i,[]);a.setElement(i,[(e[0]-Math.floor(lo[0]))/256,(e[1]-Math.floor(lo[1]))/256]);} q.setAttribute('TEXCOORD_0',a);}
await d.transform(prune({keepAttributes:true,keepLeaves:true}),reorder({encoder:MeshoptEncoder}),meshopt({encoder:MeshoptEncoder,level:'medium',quantizePosition:15,quantizeNormal:10,quantizeTexcoord:14}));
await io.write('/home/claude/gearbroz-garage/assets/brz.glb',d); for(const n of d.getRoot().listNodes())console.log(n.getName(),n.getMesh()?.listPrimitives().length||0,n.getTranslation().map(x=>+x.toFixed(3)).join());
