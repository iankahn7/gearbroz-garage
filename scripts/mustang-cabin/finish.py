"""labels, dial discs and needles -> join -> bake cabin light into vertex colours -> cabin_raw.glb + cabin.json"""
from lib import *
import lib, dash, json, time, os
J=json.load(open('/home/claude/cabin/dials.json')); CAL=J['cal']; UVR=J['uv']; U_=CAL['face']
def quad(name,fr,w,h,mat,r): return mesh(name,[fr.p(x*w/2,y*h/2,0) for x,y in((-1,-1),(1,-1),(1,1),(-1,1))],[(0,1,2,3)],mat,[(r[0],r[1]),(r[2],r[1]),(r[2],r[3]),(r[0],r[3])],None,180)
def disc(name,fr,rad_,mat,u0): 
    th=np.linspace(0,2*pi,64,endpoint=False); return mesh(name,[fr.p(rad_*cos(t),rad_*sin(t),0) for t in th],[tuple(range(64))],mat,[(u0+.25+.25*cos(t),.5+.5*sin(t)) for t in th],None,180)
def needle(fr,big):
    """drawn pointing at 12 o'clock; the lit insert's centreline is the frame's Y axis"""
    n0=len(OBJ); u=U_
    if big: a,b,t,w,r1,r2,z=.36*u,.925*u,-.40*u,.0019,.0092,.0052,.0068
    else: a,b,t,w,r1,r2,z=.185*u,.352*u,-.05*u,.0015,.0080,.0044,.0052
    f=fr.at(0,0,z); plate('n_lit',f.at(0,(a+b)/2,.0002),rpoly([(-w/2,-(b-a)/2),(w/2,-(b-a)/2),(w*.34,(b-a)/2),(-w*.34,(b-a)/2)],.0002,2),.0011,'needle',.0003,1)
    plate('n_drk',f,rpoly([(-w*.95,t),(w*.95,t),(w*.72,a),(w*.55,b*.985),(-w*.55,b*.985),(-w*.72,a)],[.001,.001,0,.0002,.0002,0],3),.0008,'needle_dark',.0002,1)
    if big: lathe('n_cw',f.at(0,t,-.0003),[(0,.0022),(.0022,.0020),(.0030,.0010),(.0030,0)],'needle_dark',18)
    lathe('n_hub',fr,[(r2,z+.0036),(r1*.86,z+.0030),(r1,z+.0014),(r1,.0006)],'needle_dark',36); lathe('n_cap',fr,[(0,z+.0046),(r2*.8,z+.0044),(r2,z+.0034)],'hubcap',28)
    o=OBJ[n0:]; del OBJ[n0:]; return o
def join(objs,name):
    dg=bpy.context.evaluated_depsgraph_get()
    for o in objs:
        if o.modifiers:
            me=bpy.data.meshes.new_from_object(o.evaluated_get(dg)); o.modifiers.clear(); o.data=me
    for o in bpy.context.selected_objects: o.select_set(False)
    for o in objs: o.select_set(True)
    bpy.context.view_layer.objects.active=objs[0]; bpy.ops.object.join(); o=bpy.context.view_layer.objects.active; o.name=name; o.data.name=name; return o
def orient(objs):
    """make every surface face the side it is seen from (votes from viewpoints around the cabin)"""
    from mathutils.bvhtree import BVHTree
    from mathutils import Vector
    Vv=[];F=[]
    for o in objs:
        b=len(Vv); Vv+=[v.co for v in o.data.vertices]; F+=[[b+i for i in p.vertices] for p in o.data.polygons]
    T=BVHTree.FromPolygons(Vv,F); EY=[Vector((x,-z,y)) for x in(-1.0,-.45,-.12,.18) for y in(.62,.9,1.12,1.24) for z in(-.62,-.385,-.12,.12,.375,.62)]+[Vector((x,-z,y)) for x in(-.6,.2) for y in(1.0,1.6) for z in(-1.6,1.6)]
    fl=[]; un=0
    for o in objs:
        P=o.data.polygons; st=max(1,len(P)//60); v=0; c=0
        for p in P[::st] if hasattr(P,'__getitem__') and False else [P[i] for i in range(0,len(P),st)]:
            for e in EY:
                d=e-p.center; L=d.length; d/=L; k=p.normal.dot(d)
                if abs(k)<.08: continue
                h=T.ray_cast(p.center+d*4e-4,d,L)
                if h[0] is None: v+=k; c+=1
        if c==0: un+=1
        if v<0:
            cn=[tuple(-x for x in n.vector) for n in o.data.corner_normals]; o.data.flip_normals(); fl.append(o.name)
    print('flipped',len(fl),'unseen',un,'of',len(objs))
def run():
    t0=time.time(); lab0=len(OBJ); C=lib.CL; meta=dict(needles={},cal=CAL)
    for key,fr,w,h,m in dash.LAB:
        if m=='dial': disc(key,fr,U_*.996,'dial',0 if key=='tach' else .5)
        elif key in('info','prnds'): quad(key,fr,w,h,'info',{'info':(0,.25,1,1),'prnds':(.1,.03,.9,.21)}[key])
        elif m=='panel': quad(key,fr,w,h,'panel',UVR[key])
        else: quad(key,fr,w,h,'decal',UVR[key])
    labs=OBJ[lab0:]; del OBJ[lab0:]; N={}
    for nm,sg,sub in(('tach',-1,0),('coolant',-1,1),('speed',1,0),('fuel',1,1)):
        f=C.at(sg*lib.RX,CAL['subY'] if sub else 0,lib.FACE_N); N[nm]=needle(f,not sub); meta['needles']['needle_'+nm]=dict(pivot=list(map(float,f.o)),axis=list(map(float,f.N)),up=list(map(float,f.Y)))
    lens=[o for o in OBJ if o.name.startswith('lens')]; body=[o for o in OBJ if not o.name.startswith('lens')]
    orient(body); orient(lens); main=join(body,'cabin'); lab=join(labs,'cabin_labels'); ln=join(lens,'cabin_lens'); nd=[join(v,'needle_'+k) for k,v in N.items()]; parts=[main,lab,ln]+nd
    main.data.validate(); print('joined',len(main.data.vertices),'verts',round(time.time()-t0,1)); lib.OBJ[:]=parts
    # ---- light bake: how much sky each vertex of the closed cabin really sees, with bounce
    before=set(bpy.data.objects); bpy.ops.import_scene.gltf(filepath='/home/claude/cabin/car.glb'); car=[o for o in bpy.data.objects if o not in before]
    for o in car:
        if o.type=='MESH' and any(k in o.name for k in('Window','Cube.002','Cube.003','Cube.004','Circle_Black','Wheel','Glass')): o.hide_render=True
    bpy.ops.mesh.primitive_plane_add(size=30); pl=bpy.context.object; m=bpy.data.materials.new('fl'); m.use_nodes=True; m.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value=(.10,.10,.11,1); pl.data.materials.append(m)
    sc=bpy.context.scene; sc.render.engine='CYCLES'; sc.cycles.samples=int(os.environ.get('SPP','160')); sc.cycles.max_bounces=5; sc.cycles.diffuse_bounces=5; sc.cycles.use_denoising=False; sc.cycles.sample_clamp_indirect=4
    w=bpy.data.worlds.new('w'); sc.world=w; w.use_nodes=True; w.node_tree.nodes['Background'].inputs[0].default_value=(1,1,1,1); w.node_tree.nodes['Background'].inputs[1].default_value=1
    for o in(lab,ln,*nd): o.visible_diffuse=False; o.visible_glossy=False
    b=sc.render.bake; b.target='VERTEX_COLORS'; b.use_pass_direct=True; b.use_pass_indirect=True; b.use_pass_color=False
    metals={m.name:m.node_tree.nodes['Principled BSDF'].inputs['Metallic'].default_value for m in MATS.values()}; cols={m.name:tuple(m.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value) for m in MATS.values()}
    for m in MATS.values(): 
        n=m.node_tree.nodes['Principled BSDF']; n.inputs['Metallic'].default_value=0; 
        if metals[m.name]>.5: c=n.inputs['Base Color'].default_value; n.inputs['Base Color'].default_value=(min(.6,c[0]),min(.6,c[1]),min(.6,c[2]),1)
    for o in parts:
        a=o.data.color_attributes.new('Col','FLOAT_COLOR','POINT'); o.data.color_attributes.active_color=a; 
        for q in bpy.context.selected_objects: q.select_set(False)
        o.select_set(True); bpy.context.view_layer.objects.active=o; bpy.ops.object.bake(type='DIFFUSE')
        v=np.zeros(len(o.data.vertices)*4,np.float32); a.data.foreach_get('color',v); v=v.reshape(-1,4); print(o.name,'light mean',v[:,:3].mean().round(3),'p5/p50/p95',np.percentile(v[:,1],(5,50,95)).round(3)); 
        ed=np.zeros(len(o.data.edges)*2,np.int64); o.data.edges.foreach_get('vertices',ed); ed=ed.reshape(-1,2)
        for _ in range(3 if o is main else 0):   # settle sampling noise without washing out contact shadows
            s_=np.zeros_like(v); c_=np.zeros(len(v)); np.add.at(s_,ed[:,0],v[ed[:,1]]); np.add.at(s_,ed[:,1],v[ed[:,0]]); np.add.at(c_,ed[:,0],1); np.add.at(c_,ed[:,1],1); v=.5*v+.5*s_/np.maximum(c_,1)[:,None]
        v[:,:3]=np.sqrt(np.clip(v[:,:3],0,1)); v[:,3]=1; a.data.foreach_set('color',v.ravel())
    for o in car+[pl]: bpy.data.objects.remove(o,do_unlink=True)
    for m in MATS.values(): n=m.node_tree.nodes['Principled BSDF']; n.inputs['Metallic'].default_value=metals[m.name]; n.inputs['Base Color'].default_value=cols[m.name]
    print('baked',round(time.time()-t0,1))
    for o in bpy.context.selected_objects: o.select_set(False)
    for o in parts: o.select_set(True)
    bpy.ops.export_scene.gltf(filepath='/home/claude/cabin/cabin_raw.glb',use_selection=True,export_apply=True,export_yup=True,export_materials='EXPORT',export_vertex_color='ACTIVE',export_all_vertex_colors=False,export_active_vertex_color_when_no_material=True,export_image_format='NONE',export_animations=False,export_skins=False,export_morph=False)
    json.dump(meta,open('/home/claude/cabin/cabin.json','w'),indent=1); bpy.ops.wm.save_as_mainfile(filepath='/home/claude/cabin/cabin_final.blend'); print('done',round(time.time()-t0,1))
