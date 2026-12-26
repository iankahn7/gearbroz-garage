import { NodeIO, Logger } from '/home/claude/garage/node_modules/@gltf-transform/core/dist/index.js';
import { ALL_EXTENSIONS } from '/home/claude/garage/node_modules/@gltf-transform/extensions/dist/index.js';
import { joinPrimitives, compactPrimitive, weld, simplify, prune, dedup, quantize, reorder, meshopt } from '/home/claude/garage/node_modules/@gltf-transform/functions/dist/index.js';
import { MeshoptEncoder, MeshoptDecoder, MeshoptSimplifier } from '/home/claude/garage/node_modules/meshoptimizer/index.js';
await MeshoptEncoder.ready; await MeshoptSimplifier.ready; await MeshoptDecoder.ready;
const io=new NodeIO().registerExtensions(ALL_EXTENSIONS).registerDependencies({'meshopt.encoder':MeshoptEncoder,'meshopt.decoder':MeshoptDecoder});
const d=await io.read('/home/claude/brz/cabin_raw.glb'); const tri=()=>{let t=0,p=0;for(const m of d.getRoot().listMeshes())for(const q of m.listPrimitives()){t+=q.getIndices().getCount()/3;p++}return `${t|0} tris ${p} prims`}; console.log('in',tri());
await d.transform(weld());
for(const m of d.getRoot().listMeshes())for(const q of m.listPrimitives()){ // keep baked light gradients: simplification also weighs normals and vertex light
  const P=q.getAttribute('POSITION'),n=P.getCount(),N=q.getAttribute('NORMAL'),C=q.getAttribute('COLOR_0'),U=q.getAttribute('TEXCOORD_0'); const pos=new Float32Array(n*3),at=new Float32Array(n*8),e=[];
  for(let i=0;i<n;i++){P.getElement(i,e);pos.set(e.slice(0,3),i*3);N.getElement(i,e);at.set(e.slice(0,3),i*8);C.getElement(i,e);at.set(e.slice(0,3),i*8+3);U.getElement(i,e);at.set(e.slice(0,2),i*8+6);}
  const idx=new Uint32Array(q.getIndices().getArray()); if(idx.length<600||/chrome|satin$|needle|gloss|stitch/.test(q.getMaterial().getName()))continue; const [out]=MeshoptSimplifier.simplifyWithAttributes(idx,pos,3,at,8,[.35,.35,.35,.9,.9,.9,.02,.02],null,Math.floor(idx.length*(+(process.argv[2]||.6))/3)*3,+(process.argv[3]||.0007),[]);
  q.setIndices(d.createAccessor().setType('SCALAR').setArray(out).setBuffer(d.getRoot().listBuffers()[0]));
}
for(const m of d.getRoot().listMeshes())for(const q of m.listPrimitives())compactPrimitive(q);
await d.transform(prune({keepAttributes:true,keepLeaves:true}),dedup({keepUniqueNames:true}),weld());
 for(const m of d.getRoot().listMeshes())for(const q of m.listPrimitives())if(q.getIndices().getCount()/3>4000)console.log(' ',m.getName(),q.getMaterial().getName(),q.getIndices().getCount()/3|0,q.listSemantics().join());
// plain finishes share one material: each vertex carries a palette index instead, which keeps draw calls low
const PAL=['satin','satin_dk','chrome','metal_dark','panel_silver','panel_grey','knurl','gloss','void','rubber','buckle_red','badge','key_red','key_blue','decal_w','felt','headliner_l','plastic_satin','red','mirror'];
import fs from 'node:fs'; const pm=d.createMaterial('palette'),buf=d.getRoot().listBuffers()[0];
for(const m of d.getRoot().listMeshes()){ const L=m.listPrimitives().filter(q=>PAL.includes(q.getMaterial().getName())&&!(q.getMaterial().getName()==='mirror')); if(!L.length)continue;
  for(const q of L){const n=q.getAttribute('POSITION').getCount();q.setAttribute('TEXCOORD_0',null);q.setAttribute('_PAL',d.createAccessor().setType('SCALAR').setArray(new Float32Array(n).fill(PAL.indexOf(q.getMaterial().getName()))).setBuffer(buf));q.setMaterial(pm);}
  if(L.length>1){const j=joinPrimitives(L);for(const q of L){m.removePrimitive(q);q.dispose();}m.addPrimitive(j);} }
{const j=JSON.parse(fs.readFileSync('cabin.json'));j.palette=PAL;fs.writeFileSync('cabin.json',JSON.stringify(j));}
const box=new Map(); const prims=d.getRoot().listMeshes().flatMap(m=>m.listPrimitives());
for(const q of prims){const a=q.getAttribute('TEXCOORD_0'); if(!a)continue; const n=q.getMaterial().getName(); if(['cluster','star','clim0','clim1','clim2','decal'].includes(n))continue; const lo=a.getMinNormalized([]),hi=a.getMaxNormalized([]); const b=box.get(n)||[1e9,1e9,-1e9,-1e9]; box.set(n,[Math.min(b[0],lo[0]),Math.min(b[1],lo[1]),Math.max(b[2],hi[0]),Math.max(b[3],hi[1])]);}
for(const q of prims){const n=q.getMaterial().getName(),b=box.get(n); if(!b)continue; const a=q.getAttribute('TEXCOORD_0').clone(); const ox=Math.floor(b[0]),oy=Math.floor(b[1]),S=Math.ceil(Math.max(b[2]-ox,b[3]-oy)); for(let i=0;i<a.getCount();i++){const e=a.getElement(i,[]);a.setElement(i,[(e[0]-ox)/S,(e[1]-oy)/S]);} q.setAttribute('TEXCOORD_0',a); q.getMaterial().setExtras({uv:S});}
await d.transform(prune({keepAttributes:true,keepLeaves:true}),reorder({encoder:MeshoptEncoder}),quantize({quantizePosition:15,quantizeNormal:10,quantizeTexcoord:14,quantizeColor:8}),meshopt({encoder:MeshoptEncoder,level:'medium',quantizePosition:15,quantizeNormal:10,quantizeTexcoord:14}));
console.log('out',tri()); await io.write('/home/claude/gearbroz-garage/assets/brz-cabin.glb',d);
