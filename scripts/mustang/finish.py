"""labels and screens -> per-node meshes -> baked window light -> cabin_raw.glb + cabin.json"""
from cab import *
import cab, json, time, os
from mathutils import Matrix,Vector
from mathutils.bvhtree import BVHTree
SCR={'info','prnds','sync'}
J=json.load(open('/home/claude/mus/dials.json')); CAL=J['cal']; UVR=J['uv']; U_=CAL['face']
def needle(fr,big):
    """drawn pointing at 12 o'clock; the lit insert's centreline is the frame's Y axis"""
    u=U_
    if big: a,b,t,w,r1,r2,z=.36*u,.925*u,-.40*u,.0019,.0092,.0052,.0068
    else: a,b,t,w,r1,r2,z=.185*u,.352*u,-.05*u,.0015,.0080,.0044,.0052
    f=fr.at(0,0,z); plate('n_lit',f.at(0,(a+b)/2,.0002),rpoly([(-w/2,-(b-a)/2),(w/2,-(b-a)/2),(w*.34,(b-a)/2),(-w*.34,(b-a)/2)],.0002,2),.0011,'needle',.0003,1)
    plate('n_drk',f,rpoly([(-w*.95,t),(w*.95,t),(w*.72,a),(w*.55,b*.985),(-w*.55,b*.985),(-w*.72,a)],[.001,.001,0,.0002,.0002,0],3),.0008,'needle_dark',.0002,1)
    if big: lathe('n_cw',f.at(0,t,-.0003),[(0,.0022),(.0022,.0020),(.0030,.0010),(.0030,0)],'needle_dark',18)
    lathe('n_hub',fr,[(r2,z+.0036),(r1*.86,z+.0030),(r1,z+.0014),(r1,.0006)],'needle_dark',36); lathe('n_cap',fr,[(0,z+.0046),(r2*.8,z+.0044),(r2,z+.0034)],'hubcap',28)

def join(objs,name):
    dg=bpy.context.evaluated_depsgraph_get()
    for o in objs:
        if o.modifiers: me=bpy.data.meshes.new_from_object(o.evaluated_get(dg)); o.modifiers.clear(); o.data=me
    for o in bpy.context.selected_objects: o.select_set(False)
    for o in objs: o.select_set(True)
    bpy.context.view_layer.objects.active=objs[0]
    if len(objs)>1: bpy.ops.object.join()
    o=bpy.context.view_layer.objects.active; o.name=name; o.data.name=name; return o
def orient(objs):
    """face every surface toward the side it is seen from (votes from viewpoints around the cabin and through the open doors)"""
    Vv=[];F=[]
    for o in objs: b=len(Vv); Vv+=[v.co for v in o.data.vertices]; F+=[[b+i for i in p.vertices] for p in o.data.polygons]
    T=BVHTree.FromPolygons(Vv,F); EY=[Vector((x,-z,y)) for x in(-1.0,-.60,-.28,.0,.22) for y in(.60,.85,1.05,1.16) for z in(-.62,-.385,-.12,.12,.366,.62)]+[Vector((x,-z,y)) for x in(-.6,.0,.35) for y in(.45,.9,1.5) for z in(-1.5,1.5)]+[Vector((.45,-z,y)) for y in(.35,.48) for z in(-.3,.3)]
    fl=un=0
    for o in objs:
        P=o.data.polygons; st=max(1,len(P)//60); v=c=0
        for p in [P[i] for i in range(0,len(P),st)]:
            for e in EY:
                d=e-p.center; L=d.length; d/=L; k=p.normal.dot(d)
                if abs(k)<.08: continue
                if T.ray_cast(p.center+d*4e-4,d,L)[0] is None: v+=k; c+=1
        un+=c==0
        if v<0: o.data.flip_normals(); fl+=1
    print('flipped',fl,'unseen',un,'of',len(objs))
def run():
    t0=time.time(); cab._flush(); C=lib.CL
    for nm,sg,sub in(('tach',-1,0),('coolant',-1,1),('speed',1,0),('fuel',1,1)):
        f=C.at(sg*lib.RX,CAL['subY'] if sub else 0,lib.FACE_N)
        with at_node('needle_'+nm,f.o,axis=f.N): needle(f,not sub)
    cab._flush(); body=list(OBJ); orient(body); labs=[]; scr={}; corners=[(-1,-1),(1,-1),(1,1),(-1,1)]
    for k,fr,w,h,m,nd in LAB:
        if m in('dial','tell'):
            th=np.linspace(0,2*pi,72,endpoint=False); u0=0 if k in('tach','tellL') else .5; r_=U_*.996; o=mesh('lab',[fr.p(r_*cos(t),r_*sin(t),0) for t in th],[tuple(range(72))],m,[(u0+.25+.25*cos(t),.5+.5*sin(t)) for t in th],None,180)
            if m=='tell': scr['dial'+k[-1]]=dict(w=2*U_,h=2*U_,o=[float(v) for v in fr.p(-U_,-U_,0)],X=[float(v) for v in fr.X],Y=[float(v) for v in fr.Y])
        else:
            u=UVR.get(k,(0,0,1,1)); o=mesh('lab',[fr.p(x*w/2,y*h/2,0) for x,y in corners],[(0,1,2,3)],m,[(u[0],u[1]),(u[2],u[1]),(u[2],u[3]),(u[0],u[3])],None,180)
            if m in SCR: scr[m]=dict(w=w,h=h,o=[float(v) for v in fr.p(-w/2,-h/2,0)],X=[float(v) for v in fr.X],Y=[float(v) for v in fr.Y])
        labs.append(o); OWN[o]=nd
    OBJ[:]=body+labs; cab._mark[0]=len(OBJ)
    from collections import defaultdict
    g=defaultdict(list)
    for o in OBJ: g[OWN.get(o,'cabin')].append(o)
    parts={}
    for nd,os_ in g.items(): parts[nd]=join(os_,nd)
    for o in parts.values(): o.data.validate(); print('  ',o.name,len(o.data.vertices),end='')
    print('\njoined',round(time.time()-t0,1))
    # ---- light bake: how much sky each vertex of the closed car sees, with bounce
    before=set(bpy.data.objects); bpy.ops.import_scene.gltf(filepath='/home/claude/cabin/car.glb'); car=[o for o in bpy.data.objects if o not in before]
    for o in car:
        if o.type=='MESH' and any(k in o.name for k in('Window','Cube.002','Cube.003','Cube.004','Circle_Black','Wheel','Glass','rUMPF.005')): o.hide_render=True
    bpy.ops.mesh.primitive_plane_add(size=30); pl=bpy.context.object; m=bpy.data.materials.new('fl'); m.use_nodes=True; m.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value=(.10,.10,.11,1); pl.data.materials.append(m)
    sc=bpy.context.scene; sc.render.engine='CYCLES'; sc.cycles.samples=int(os.environ.get('SPP','160')); sc.cycles.max_bounces=5; sc.cycles.diffuse_bounces=5; sc.cycles.use_denoising=False; sc.cycles.sample_clamp_indirect=4
    w=bpy.data.worlds.new('w'); sc.world=w; w.use_nodes=True; w.node_tree.nodes['Background'].inputs[0].default_value=(1,1,1,1); w.node_tree.nodes['Background'].inputs[1].default_value=1
    b=sc.render.bake; b.target='VERTEX_COLORS'; b.use_pass_direct=True; b.use_pass_indirect=True; b.use_pass_color=False
    P_=lambda m:m.node_tree.nodes['Principled BSDF']; metals={m.name:P_(m).inputs['Metallic'].default_value for m in MATS.values()}; cols={m.name:tuple(P_(m).inputs['Base Color'].default_value) for m in MATS.values()}
    for m in MATS.values():
        n=P_(m); n.inputs['Metallic'].default_value=0
        if metals[m.name]>.5: c=n.inputs['Base Color'].default_value; n.inputs['Base Color'].default_value=(min(.6,c[0]),min(.6,c[1]),min(.6,c[2]),1)
    # three separate answers per vertex: daylight through the glass, driver-side map light, passenger-side map light
    LMP={}
    for S_,z in(('L',-.040),('R',.040)):
        ld=bpy.data.lights.new('map'+S_,'AREA'); ld.shape='DISK'; ld.size=.045; ld.energy=0; lo=bpy.data.objects.new('map'+S_,ld); bpy.context.collection.objects.link(lo); lo.location=(-.045,-z,1.318); LMP[S_]=ld   # faces straight down by default
    AMB=[]
    for (x,y,z,e,r) in((.52,.655,-.385,.55,.05),(.52,.655,.385,.55,.05),(-.52,.36,-.36,.18,.04),(-.52,.36,.36,.18,.04),(.012,.530,.047,.020,.02),(-.087,.530,.047,.020,.02),(.22,.735,-.700,.050,.03),(.22,.735,.700,.050,.03)):
        ld=bpy.data.lights.new('amb','AREA' if y>.6 and abs(z)<.5 else 'POINT'); ld.energy=0
        if ld.type=='AREA': ld.shape='RECTANGLE'; ld.size=.05; ld.size_y=.24
        else: ld.shadow_soft_size=r
        lo=bpy.data.objects.new('amb',ld); bpy.context.collection.objects.link(lo); lo.location=(x,-z,y); AMB.append((ld,lo,e*(4 if ld.type=='AREA' else 1)))
    bg=w.node_tree.nodes['Background'].inputs[1]; ACC={nd:[] for nd in parts}
    def pass_(spp,sky,en):
        bg.default_value=sky
        for k,ld in LMP.items(): ld.energy=en.get(k,0)
        for ld,_,e in AMB: ld.energy=e if en.get('A') else 0
        for nd,o in parts.items():
            sc.cycles.samples=spp*(4 if nd.startswith('dpanel') else 2 if nd=='cabin' else 1)   # big flat trim shows noise first
            a=o.data.color_attributes.get('Col') or o.data.color_attributes.new('Col','FLOAT_COLOR','POINT'); o.data.color_attributes.active_color=a
            for q in bpy.context.selected_objects: q.select_set(False)
            o.select_set(True); bpy.context.view_layer.objects.active=o; bpy.ops.object.bake(type='DIFFUSE'); v=np.zeros(len(o.data.vertices)*4,np.float32); a.data.foreach_get('color',v); ACC[nd].append(v.reshape(-1,4)[:,:3].mean(1))
        print('pass',sky,en,round(time.time()-t0,1),flush=True)
    SPP=int(os.environ.get('SPP','160')); pass_(SPP,1,{}); pass_(max(16,SPP//2),0,{'L':3.2}); pass_(max(16,SPP//2),0,{'R':3.2}); pass_(max(16,SPP//2),0,{'A':1})
    for nd,o in parts.items():
        v=np.stack(ACC[nd],1); v[:,1:3]/=2.0; v[:,3]/=1.0; print(nd,'amb p50/p95/max',np.percentile(v[:,3],(50,95,100)).round(3),end=' ')
        ed=np.zeros(len(o.data.edges)*2,np.int64); o.data.edges.foreach_get('vertices',ed); ed=ed.reshape(-1,2)
        for _ in range(12 if nd.startswith('dpanel') else 5 if nd=='cabin' or 'seat' in nd or 'back' in nd else 3): s_=np.zeros_like(v); c_=np.zeros(len(v)); np.add.at(s_,ed[:,0],v[ed[:,1]]); np.add.at(s_,ed[:,1],v[ed[:,0]]); np.add.at(c_,ed[:,0],1); np.add.at(c_,ed[:,1],1); v=.5*v+.5*s_/np.maximum(c_,1)[:,None]
        v=np.sqrt(np.clip(v,0,1)); o.data.color_attributes['Col'].data.foreach_set('color',v.astype(np.float32).ravel())
    for k in LMP: bpy.data.objects.remove(bpy.data.objects['map'+k],do_unlink=True)
    for _,lo,_e in AMB: bpy.data.objects.remove(lo,do_unlink=True)
    for o in car+[pl]: bpy.data.objects.remove(o,do_unlink=True)
    for m in MATS.values(): n=P_(m); n.inputs['Metallic'].default_value=metals[m.name]; n.inputs['Base Color'].default_value=cols[m.name]
    print('baked',round(time.time()-t0,1))
    # ---- hierarchy
    E={}
    def ent(n):
        if n in E: return E[n]
        e=bpy.data.objects.new('n_'+n,None); bpy.context.collection.objects.link(e); p=PARENT.get(n) or (None if n=='cabin' or n.startswith('dpanel') else 'cabin'); q=NODE[n]; o_=(0,0,0)
        if p: ent(p); e.parent=E[p]; e.matrix_parent_inverse=Matrix.Identity(4); o_=NODE[p]
        e.location=(q[0]-o_[0],-(q[2]-o_[2]),q[1]-o_[1]); E[n]=e; return e
    for n in NODE: ent(n)
    for nd,o in parts.items(): o.parent=E[nd]; o.matrix_parent_inverse=Matrix.Identity(4); p=NODE[nd]; o.location=(-p[0],p[2],-p[1]); o.name='m_'+nd; o.data.name=nd
    for o in bpy.context.selected_objects: o.select_set(False)
    for o in list(E.values())+list(parts.values()): o.select_set(True)
    bpy.ops.export_scene.gltf(filepath='/home/claude/mus/cabin_raw.glb',use_selection=True,export_apply=False,export_yup=True,export_materials='EXPORT',export_vertex_color='ACTIVE',export_all_vertex_colors=False,export_active_vertex_color_when_no_material=True,export_image_format='NONE',export_animations=False,export_skins=False,export_morph=False)
    meta=dict(nodes={n:dict(p=[round(v,5) for v in NODE[n]],parent=PARENT.get(n),axis=AXIS.get(n)) for n in NODE},controls=CTL,screens=scr,cal=CAL); json.dump(meta,open('/home/claude/mus/cabin.json','w'),separators=(',',':'))
    bpy.ops.wm.save_as_mainfile(filepath='/home/claude/mus/cabin.blend'); print('done',round(time.time()-t0,1))
