// assets/mustang.glb with real doors: moves the doors, handles, mirrors and side glass into hinged nodes (no geometry is changed), then adds frame.glb
import { NodeIO } from '/home/claude/garage/node_modules/@gltf-transform/core/dist/index.js';
import { ALL_EXTENSIONS } from '/home/claude/garage/node_modules/@gltf-transform/extensions/dist/index.js';
import { compactPrimitive, prune, dedup, reorder, weld, meshopt, quantize, mergeDocuments, unpartition } from '/home/claude/garage/node_modules/@gltf-transform/functions/dist/index.js';
import { MeshoptEncoder, MeshoptDecoder } from '/home/claude/garage/node_modules/meshoptimizer/index.js';
import fs from 'node:fs';
await MeshoptEncoder.ready; await MeshoptDecoder.ready;
const io=new NodeIO().registerExtensions(ALL_EXTENSIONS).registerDependencies({'meshopt.encoder':MeshoptEncoder,'meshopt.decoder':MeshoptDecoder});
const d=await io.read('mustang_src.glb'), R=d.getRoot(), scene=R.listScenes()[0], buf=R.listBuffers()[0];
const PIV={hood:[.630,.985,0],door_L:[.598,.5,-.888],door_R:[.598,.5,.888],glass_L:[-.18,1.0,-.80],glass_R:[-.18,1.0,.80],handle_L:[-.395,.823,-.985],handle_R:[-.395,.823,.985],mirror_L:[.33,.99,-.90],mirror_R:[.33,.99,.90],mglass_L:[.235,1.02,-1.03],mglass_R:[.235,1.02,1.03]}, PAR={glass_L:'door_L',glass_R:'door_R',handle_L:'door_L',handle_R:'door_R',mirror_L:'door_L',mirror_R:'door_R',mglass_L:'mirror_L',mglass_R:'mirror_R'}, N={};
for(const n in PIV){const p=PIV[n],q=PAR[n]?PIV[PAR[n]]:[0,0,0];N[n]=d.createNode(n).setTranslation(p.map((v,i)=>v-q[i]));(PAR[n]?N[PAR[n]]:scene).addChild(N[n]);}
function comps(node,prim){const m=node.getMatrix(),P=prim.getAttribute('POSITION'),I=prim.getIndices().getArray(),n=P.getCount(),e=[],W=new Float32Array(n*3),key=new Map(),rep=new Uint32Array(n);for(let i=0;i<n;i++){P.getElement(i,e);for(let k=0;k<3;k++)W[i*3+k]=m[k]*e[0]+m[4+k]*e[1]+m[8+k]*e[2]+m[12+k];const s=`${Math.round(W[i*3]*5e3)},${Math.round(W[i*3+1]*5e3)},${Math.round(W[i*3+2]*5e3)}`;if(!key.has(s))key.set(s,i);rep[i]=key.get(s);}
 const par=Uint32Array.from({length:n},(_,i)=>i),f=x=>{while(par[x]!==x){par[x]=par[par[x]];x=par[x];}return x;};for(let i=0;i<n;i++)par[f(i)]=f(rep[i]);for(let t=0;t<I.length;t+=3){par[f(I[t])]=f(I[t+1]);par[f(I[t+1])]=f(I[t+2]);}
 const C=new Map();for(let t=0;t<I.length;t+=3){const r=f(I[t]);let c=C.get(r);if(!c)C.set(r,c={t:[],lo:[9,9,9],hi:[-9,-9,-9]});c.t.push(I[t],I[t+1],I[t+2]);for(let j=0;j<3;j++)for(let k=0;k<3;k++){const v=W[I[t+j]*3+k];c.lo[k]=Math.min(c.lo[k],v);c.hi[k]=Math.max(c.hi[k],v);}}return {C:[...C.values()],W,I};}
let count=0; const world=n=>{let p=[0,0,0];for(let q=n;q;q=PAR[q]){const t=N[q].getTranslation();p=p.map((v,i)=>v+t[i]);}return p;};
function place(node,prim,idx,to,name){const q=prim.clone().setIndices(d.createAccessor().setType('SCALAR').setArray(new Uint32Array(idx)).setBuffer(buf)),m=d.createMesh(name).addPrimitive(q),w=world(to),t=node.getTranslation(),nn=d.createNode(name).setMesh(m).setTranslation(t.map((v,i)=>v-w[i])).setRotation(node.getRotation()).setScale(node.getScale());N[to].addChild(nn);count++;return q;}
const add=(a,b)=>{for(const v of b)a.push(v);};
const S=z=>z<0?'L':'R',split=(name,pickMat,f)=>{for(const node of R.listNodes()){const mesh=node.getMesh();if(!mesh||node.getName()!==name)continue;for(const prim of mesh.listPrimitives()){if(pickMat&&!pickMat.test(prim.getMaterial().getName()))continue;const {C,W,I}=comps(node,prim),keep=[],to={};for(const c of C){const r=f(c);if(typeof r==='string')add(to[r]??=[],c.t);else if(typeof r==='function'){for(let t=0;t<c.t.length;t+=3){const cc=[0,1,2].map(k=>(W[c.t[t]*3+k]+W[c.t[t+1]*3+k]+W[c.t[t+2]*3+k])/3),q=r(cc);(q?(to[q]??=[]):keep).push(c.t[t],c.t[t+1],c.t[t+2]);}}else add(keep,c.t);}
 for(const k in to){place(node,prim,to[k],k,name+'_'+k);console.log(name,prim.getMaterial().getName(),'->',k,to[k].length/3);} if(keep.length)prim.setIndices(d.createAccessor().setType('SCALAR').setArray(new Uint32Array(keep)).setBuffer(buf));else{mesh.removePrimitive(prim);console.log(name,'all moved');}}}};
const zc=c=>(c.lo[2]+c.hi[2])/2;
split('rUMPF.003_CarPaint2_0',null,c=>(c.hi[1]-c.lo[1]<.08?'handle_':'door_')+S(zc(c)));
split('rUMPF.001_WindowGlass_0',null,c=>Math.abs(zc(c))>.6&&c.hi[0]>.3?'glass_'+S(zc(c)):null);
split('rUMPF.009_Plastik_0',null,c=>c.hi[0]>.3?(p=>p[1]<(p[0]<.40?1.012:1.0)&&p[0]>-.70?'door_'+S(p[2]):null):null);
split('rUMPF.004_CarPaint2_0',/gb_paint/,c=>c.lo[0]>.15&&c.hi[0]<.5&&Math.abs(zc(c))>.9?'mirror_'+S(zc(c)):null);
// the hood: its own triangles, taken out of the paint mesh along the car's existing shut lines
{const H=JSON.parse(fs.readFileSync('hoodtri.json')),K=new Map(),k=(x,y,z)=>`${x},${y},${z}`,q=.002; for(const p of H){const c=p.map(v=>Math.round(v/q));const s=k(...c);(K.get(s)||K.set(s,[]).get(s)).push(p);} let hit=0;
 const isHood=p=>{const c=p.map(v=>Math.round(v/q));for(let a=-1;a<2;a++)for(let b=-1;b<2;b++)for(let e=-1;e<2;e++){const L=K.get(k(c[0]+a,c[1]+b,c[2]+e));if(L)for(const h of L)if(Math.abs(h[0]-p[0])+Math.abs(h[1]-p[1])+Math.abs(h[2]-p[2])<6e-5){hit++;return 'hood';}}return null;};
 split('rUMPF.004_CarPaint2_0',/gb_paint/,c=>isHood); console.log('hood triangles',hit,'of',H.length);}
split('Plane.007_Plastik_0',null,c=>'mirror_'+S(zc(c)));
split('Plane.009_Chrome_0',null,c=>'mglass_'+S(zc(c)));
// tail bars light one after another, so each bar gets its own material; front markers per side
{const mats=new Map(),alias=(p,name)=>{if(!mats.has(name))mats.set(name,p.getMaterial().clone().setName(name));p.setMaterial(mats.get(name));};
 const sep=(nm,f)=>{for(const node of R.listNodes()){if(node.getName()!==nm)continue;const mesh=node.getMesh();for(const prim of mesh.listPrimitives()){const {C}=comps(node,prim),to={};for(const c of C)add(to[f(c)]??=[],c.t);for(const k in to){const q=prim.clone().setIndices(d.createAccessor().setType('SCALAR').setArray(new Uint32Array(to[k])).setBuffer(buf));alias(q,k);mesh.addPrimitive(q);console.log(nm,k,to[k].length/3);}mesh.removePrimitive(prim);}}};
 sep('Light_Material.003_0',c=>{const z=Math.abs(zc(c));return 'gb_tail'+S(zc(c))+(z<.56?1:z<.69?2:3);}); sep('Light_Material.006_0',c=>'gb_amber'+S(zc(c)));}
for(const n of R.listNodes())if(n.getName()==='rUMPF.005_Plastik_0'){n.getMesh().dispose();n.dispose();}   // flat liner across the doorway: the jambs and the cabin replace it
for(const m of R.listMeshes()){if(!m.listPrimitives().length){for(const n of R.listNodes())if(n.getMesh()===m)n.dispose();m.dispose();}else for(const p of m.listPrimitives())compactPrimitive(p);}
{ // mirror faces get their own material name so they can show live reflections while someone is seated
  const g=d.createMaterial('gb_mirror').setMetallicFactor(1).setRoughnessFactor(.05).setBaseColorFactor([.8,.82,.85,1]);for(const n of R.listNodes())if(/^Plane\.009.*mglass/.test(n.getName()))n.getMesh().listPrimitives()[0].setMaterial(g);}
const fr=await io.read('frame.glb'); await fr.transform(weld(),quantize({quantizePosition:15,quantizeNormal:10})); for(const p of fr.getRoot().listMeshes().flatMap(m=>m.listPrimitives()))p.setAttribute('TEXCOORD_0',null);
mergeDocuments(d,fr); const s2=R.listScenes()[1]; for(const n of s2.listChildren()){s2.removeChild(n);const m=/^(door_[LR])_frame/.exec(n.getName());if(m){const w=world(m[1]);n.setTranslation(n.getTranslation().map((v,i)=>v-w[i]));N[m[1]].addChild(n);}else scene.addChild(n);} s2.dispose();
await d.transform(prune({keepAttributes:true,keepLeaves:true}),dedup({keepUniqueNames:true}),reorder({encoder:MeshoptEncoder}),unpartition()); 
await io.write(process.argv[2],d); let t=0;for(const m of R.listMeshes())for(const p of m.listPrimitives())t+=p.getIndices().getCount()/3;console.log('tris',t,'moved',count,fs.statSync(process.argv[2]).size);
