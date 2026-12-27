import bpy,numpy as np,pickle
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath='/home/claude/cabin/car.glb'); D={}
for o in bpy.data.objects:
    if o.type!='MESH': continue
    me=o.data; me.calc_loop_triangles(); n=len(me.loop_triangles); W=np.array(o.matrix_world); co=np.zeros(len(me.vertices)*3); me.vertices.foreach_get('co',co); co=co.reshape(-1,3)@W[:3,:3].T+W[:3,3]; co=np.c_[co[:,0],co[:,2],-co[:,1]]
    t=np.zeros(n*3,np.int64); me.loop_triangles.foreach_get('vertices',t); l=np.zeros(n*3,np.int64); me.loop_triangles.foreach_get('loops',l); cn=np.zeros(len(me.loops)*3,np.float32); me.corner_normals.foreach_get('vector',cn); cn=cn.reshape(-1,3)@np.linalg.inv(W[:3,:3]); cn/=np.linalg.norm(cn,axis=1)[:,None]+1e-9; cn=np.c_[cn[:,0],cn[:,2],-cn[:,1]]
    mi=np.zeros(n,np.int32); me.loop_triangles.foreach_get('material_index',mi); uv=None
    if me.uv_layers: u=np.zeros(len(me.loops)*2,np.float32); me.uv_layers[0].data.foreach_get('uv',u); uv=u.reshape(-1,2)[l].reshape(-1,3,2)
    # position-welded components
    T=co[t].reshape(-1,3,3); q=np.round(T.reshape(-1,3)*2e4).astype(np.int64); _,g=np.unique(q,axis=0,return_inverse=True); g=g.ravel().reshape(-1,3)
    from scipy.sparse import coo_matrix; from scipy.sparse.csgraph import connected_components
    e=np.concatenate([g[:,[0,1]],g[:,[1,2]]]); nc,lb=connected_components(coo_matrix((np.ones(len(e)),(e[:,0],e[:,1])),shape=(g.max()+1,)*2),directed=False)
    D[o.name]=dict(T=T,N=cn[l].reshape(-1,3,3),mi=mi,mats=[m.name for m in me.materials],uv=uv,g=g,lab=lb[g[:,0]])
pickle.dump(D,open('car.pkl','wb'))
