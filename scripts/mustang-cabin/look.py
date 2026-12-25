# neutral-light Cycles stills: look.py out.png W H spp  "px,py,pz>tx,ty,tz@fov" ...
import bpy,sys,math
from mathutils import Vector
bpy.ops.wm.open_mainfile(filepath='/home/claude/cabin/cabin_wip.blend')
import os
for o in bpy.data.objects:
    if any(o.name.startswith(k) for k in os.environ.get('HIDE','~').split(',')): o.hide_render=True

sc=bpy.context.scene; sc.render.engine='CYCLES'; sc.cycles.samples=int(sys.argv[4]); sc.cycles.use_denoising=True; sc.cycles.max_bounces=4; W,H=int(sys.argv[2]),int(sys.argv[3]); sc.render.resolution_x=W; sc.render.resolution_y=H; sc.view_settings.view_transform='AgX'
w=bpy.data.worlds.new('w'); sc.world=w; w.use_nodes=True; bg=w.node_tree.nodes['Background']; bg.inputs[0].default_value=(.75,.8,.88,1); bg.inputs[1].default_value=.9
l=bpy.data.lights.new('a','AREA'); l.energy=60; l.size=2; o=bpy.data.objects.new('a',l); sc.collection.objects.link(o); o.location=(1.2,-2.2,3); o.rotation_euler=(Vector((0,0,.6))-o.location).to_track_quat('-Z','Y').to_euler()
c=bpy.data.cameras.new('c'); c.clip_start=.02; co=bpy.data.objects.new('c',c); sc.collection.objects.link(co); sc.camera=co
B=lambda s:Vector((lambda x,y,z:(x,-z,y))(*map(float,s.split(','))))
for i,a in enumerate(sys.argv[5:]):
    pt,f=a.split('@'); p,t=pt.split('>'); p,t=B(p),B(t); co.location=p; co.rotation_euler=(t-p).to_track_quat('-Z','Y').to_euler(); c.angle=math.radians(float(f)); c.sensor_fit='VERTICAL'
    sc.render.filepath=f'{sys.argv[1]}_{i}.png'; bpy.ops.render.render(write_still=True)
