import sys,bpy,time
bpy.ops.wm.read_factory_settings(use_empty=True)
from cab import *
import cab
M=material
for n,c,m,r in[('leather_black',(.030,.030,.032),0,.48),('leather_perf',(.030,.030,.032),0,.5),('suede',(.020,.020,.0225),0,.95),('suede_perf',(.020,.020,.0225),0,.95),('red',(.50,.018,.015),0,.5),('soft',(.033,.033,.035),0,.62),('plastic_black',(.030,.030,.032),0,.60),('plastic_satin',(.038,.038,.041),0,.42),('satin',(.52,.525,.54),1,.30),('satin_dk',(.24,.245,.26),1,.34),('chrome',(.80,.81,.83),1,.1),('alu',(.52,.525,.535),1,.36),('metal_dark',(.05,.05,.055),.8,.5),('panel_grey',(.085,.087,.092),.35,.42),('panel_silver',(.30,.305,.315),.75,.38),('knurl',(.16,.163,.17),.9,.38),('gloss',(.008,.008,.009),0,.12),('void',(.003,.003,.0035),0,.8),('grille',(.028,.028,.03),0,.6),('rubber',(.018,.018,.018),0,.75),('felt',(.014,.014,.015),0,1),('carpet',(.017,.017,.019),0,1),('floormat',(.022,.022,.024),0,1),('headliner',(.034,.034,.036),0,.95),('headliner_l',(.040,.040,.043),0,.95),('webbing',(.028,.028,.030),0,.8),('stitch_r',(.62,.03,.025),0,.7),('buckle_red',(.62,.04,.015),0,.45),('badge',(.015,.06,.30),.3,.25),('mirror',(.85,.87,.9),1,.03),('lamp_L',(.42,.42,.40),0,.3),('lamp_R',(.42,.42,.40),0,.3),('key_red',(.45,.02,.02),0,.4),('key_blue',(.02,.07,.38),0,.4),('decal',(1,1,1),0,.5),('decal_w',(.8,.8,.8),0,.5),('star',(.01,.01,.012),0,.1),('cluster',(.01,.01,.012),0,.1),('clim0',(.01,.01,.012),0,.1),('clim1',(.01,.01,.012),0,.1),('clim2',(.01,.01,.012),0,.1)]: M(n,c,m,r)
lib.TILE.update(leather_black=.065,leather_perf=.048,suede=.09,suede_perf=.060,red=.065,soft=.065,plastic_black=.06,plastic_satin=.06,panel_grey=.06,carpet=.12,floormat=.10,headliner=.10,headliner_l=.10,felt=.10,alu=.25,stitch_r=.0105,webbing=.02,grille=.02)
parts=sys.argv[1].split(','); t0=time.time(); import importlib
if 'dash' in parts: import dash; dash.build()
if 'wheel' in parts: import wheel; wheel.build()
if 'console' in parts:
    import console; console.build(); console.pedals()
if 'seats' in parts: import seats; seats.build()
if 'doors' in parts: import doors; doors.build()
if 'roof' in parts: import roof; roof.build()
cab._flush(); tot=0
for o in lib.OBJ: o.data.calc_loop_triangles(); tot+=len(o.data.loop_triangles)
print('OBJECTS',len(lib.OBJ),'TRIS',tot,'nodes',len(NODE),'controls',len(CTL),'labels',len(LAB),'t',round(time.time()-t0,1))
if 'export' in parts: import finish; finish.run()
elif len(sys.argv)>2:
    # quick preview with the shaded rasteriser
    from rast import render,tint,grid as G; tint(0); TT=[];NN=[];CC=[]
    dg=bpy.context.evaluated_depsgraph_get()
    for o in lib.OBJ:
        me=o.evaluated_get(dg).data if o.modifiers else o.data; me.calc_loop_triangles(); n=len(me.loop_triangles)
        if not n: continue
        v=np.zeros(len(me.vertices)*3); me.vertices.foreach_get('co',v); v=v.reshape(-1,3); v=np.stack([v[:,0],v[:,2],-v[:,1]],1); t=np.zeros(n*3,np.int64); me.loop_triangles.foreach_get('vertices',t); l=np.zeros(n*3,np.int64); me.loop_triangles.foreach_get('loops',l); cn=np.zeros(len(me.loops)*3,np.float32); me.corner_normals.foreach_get('vector',cn); cn=cn.reshape(-1,3); cn=np.stack([cn[:,0],cn[:,2],-cn[:,1]],1); mt=np.zeros(n,np.int32); me.loop_triangles.foreach_get('material_index',mt); mc=A([[.09**.5 if False else math.sqrt(max(c,.035)) for c in m.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value[:3]] for m in me.materials])
        TT.append(v[t].reshape(-1,3,3)); NN.append(cn[l].reshape(-1,3,3)); CC.append(mc[mt])
    TT,NN,CC=map(np.concatenate,(TT,NN,CC)); im=[]
    for c in sys.argv[3:]: pt,fv=c.split('@'); p,t=pt.split('>'); im.append(render(TT,CC*1.5,list(map(float,p.split(','))),list(map(float,t.split(','))),float(fv),960,600,NN)[0])
    G(im,2,sys.argv[2])
