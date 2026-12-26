import bpy,numpy as np
bpy.ops.wm.read_factory_settings(use_empty=True); bpy.ops.import_scene.gltf(filepath='/home/claude/garage/assets/brz_debug.glb')
o=[o for o in bpy.data.objects if o.type=='MESH'][0]; me=o.data; n=np.zeros(len(me.loops)*3,np.float32); me.corner_normals.foreach_get('vector',n); n=n.reshape(-1,3); n=np.stack([n[:,0],n[:,2],-n[:,1]],1).reshape(-1,3,3); np.save('srcn.npy',n); print(n.shape)
