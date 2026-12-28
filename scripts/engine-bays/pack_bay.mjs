import { NodeIO } from '/home/claude/garage/node_modules/@gltf-transform/core/dist/index.js';
import { ALL_EXTENSIONS } from '/home/claude/garage/node_modules/@gltf-transform/extensions/dist/index.js';
import { compactPrimitive, weld, prune, dedup, quantize, reorder, meshopt } from '/home/claude/garage/node_modules/@gltf-transform/functions/dist/index.js';
import { MeshoptEncoder, MeshoptDecoder, MeshoptSimplifier } from '/home/claude/garage/node_modules/meshoptimizer/index.js';
import fs from 'node:fs';
await MeshoptEncoder.ready; await MeshoptSimplifier.ready; await MeshoptDecoder.ready;
const io=new NodeIO().registerExtensions(ALL_EXTENSIONS).registerDependencies({'meshopt.encoder':MeshoptEncoder,'meshopt.decoder':MeshoptDecoder});
const [,,src,dst,ratio='.45',err='.0006']=process.argv; const d=await io.read(src); const R=d.getRoot(); const tri=()=>{let t=0,p=0;for(const m of R.listMeshes())for(const q of m.listPrimitives()){t+=q.getIndices().getCount()/3;p++}return `${t|0} tris ${p} prims`}; console.log('in',tri());
for(const m of R.listMeshes())for(const q of m.listPrimitives()){ const nm=q.getMaterial().getName(); if(/decal|window/.test(nm))continue;
  const P=q.getAttribute('POSITION'),n=P.getCount(),N=q.getAttribute('NORMAL').getArray(),C=q.getAttribute('COLOR_0').getArray(),pos=P.getArray(),at=new Float32Array(n*6);
  for(let i=0;i<n;i++){at.set([N[i*3],N[i*3+1],N[i*3+2],C[i*4],C[i*4+1],C[i*4+2]],i*6);}
  const idx=new Uint32Array(q.getIndices().getArray()),r=/paint/.test(nm)?.62:/bottle/.test(nm)?.6:+ratio; const [out,e]=MeshoptSimplifier.simplifyWithAttributes(idx,pos,3,at,6,[.30,.30,.30,.55,.55,.55],null,Math.floor(idx.length*r/3)*3,+err,[]);
  q.setIndices(d.createAccessor().setType('SCALAR').setArray(out).setBuffer(R.listBuffers()[0])); console.log(m.getName(),nm,idx.length/3,'->',out.length/3,'err',e.toFixed(5)); }
for(const m of R.listMeshes())for(const q of m.listPrimitives())compactPrimitive(q);
await d.transform(prune({keepAttributes:true,keepLeaves:true}),dedup({keepUniqueNames:true}),reorder({encoder:MeshoptEncoder}),quantize({quantizePosition:15,quantizeNormal:10,quantizeTexcoord:14,quantizeColor:8,pattern:/^(POSITION|NORMAL|TEXCOORD_0|COLOR_0)$/}),meshopt({encoder:MeshoptEncoder,level:'medium',quantizePosition:15,quantizeNormal:10,quantizeTexcoord:14}));
await io.write(dst,d); console.log('out',tri(),(fs.statSync(dst).size/1048576).toFixed(2)+' MB');
