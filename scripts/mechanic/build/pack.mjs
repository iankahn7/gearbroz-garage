// raw model -> quantized, meshopt-compressed model. ratio 1 keeps every triangle; less makes the lighter phone version.
import { NodeIO } from '/home/claude/garage/node_modules/@gltf-transform/core/dist/index.js';
import { ALL_EXTENSIONS } from '/home/claude/garage/node_modules/@gltf-transform/extensions/dist/index.js';
import { compactPrimitive, prune, reorder, meshopt } from '/home/claude/garage/node_modules/@gltf-transform/functions/dist/index.js';
import { MeshoptEncoder, MeshoptDecoder, MeshoptSimplifier } from '/home/claude/garage/node_modules/meshoptimizer/index.js';
import fs from 'node:fs';
await MeshoptEncoder.ready; await MeshoptSimplifier.ready; await MeshoptDecoder.ready;
const io=new NodeIO().registerExtensions(ALL_EXTENSIONS).registerDependencies({'meshopt.encoder':MeshoptEncoder,'meshopt.decoder':MeshoptDecoder});
const [,,src,dst,ratio='1',err='.004']=process.argv; const d=await io.read(src),R=d.getRoot(); let a=0,b=0;
for(const m of R.listMeshes())for(const q of m.listPrimitives()){ const I=new Uint32Array(q.getIndices().getArray()); a+=I.length/3; let out=I;
  if(+ratio<1&&I.length>900){ const P=q.getAttribute('POSITION').getArray(),N=q.getAttribute('NORMAL').getArray(); [out]=MeshoptSimplifier.simplifyWithAttributes(I,P,3,N,3,[.22,.22,.22],null,Math.floor(I.length*ratio/3)*3,+err,[]); q.setIndices(d.createAccessor().setType('SCALAR').setArray(out).setBuffer(R.listBuffers()[0])); compactPrimitive(q); }
  b+=out.length/3; }
await d.transform(prune({keepAttributes:true,keepLeaves:true}),reorder({encoder:MeshoptEncoder}),meshopt({encoder:MeshoptEncoder,level:'medium',quantizePosition:15,quantizeNormal:9}));
await io.write(dst,d); console.log(dst,a|0,'->',b|0,'tris',(fs.statSync(dst).size/1048576).toFixed(2)+' MB');
