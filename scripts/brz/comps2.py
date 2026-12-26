import numpy as np
from scipy.sparse import coo_matrix; from scipy.sparse.csgraph import connected_components
Z=np.load('src.npz',allow_pickle=True); P,f,mi,g,names=Z['P'],Z['f'],Z['mi'],Z['g'],[str(x) for x in Z['names']]; n=g.max()+1
G={'gb_lamp':'grey','gb_light_grey':'grey','gb_trim':'black','gb_glass':'black','gb_tire':'wblk','gb_rim':'wblk'}; gr=np.array([G.get(m,m) for m in names])[mi]
lab=np.zeros(len(f),int); base=0
for k in np.unique(gr):
    ix=np.where(gr==k)[0]; s=g[ix]; e=np.concatenate([s[:,[0,1]],s[:,[1,2]]]); nc,l=connected_components(coo_matrix((np.ones(len(e)),(e[:,0],e[:,1])),shape=(n,n)),directed=False)
    _,q=np.unique(l[s[:,0]],return_inverse=True); q=q.ravel(); lab[ix]=base+q; base+=q.max()+1
# sort labels: by group then size for stable ids
np.save('lab.npy',lab); print(base)
