# ray.py "eye>at" fov x,y ... (0..1 screen positions): what lies along each ray
import sys,json; from q import ask
e,t=sys.argv[1].split('>'); px=[list(map(float,a.split(','))) for a in sys.argv[3:]]
JS="""(()=>{const G=GBG,T=G.THREE,c=new T.PerspectiveCamera(FOV,1280/720,.02,50);c.position.set(EYE);c.lookAt(AT);c.updateMatrixWorld();c.updateProjectionMatrix();const r=new T.Raycaster();r.layers.enableAll();return PX.map(([x,y])=>{r.setFromCamera(new T.Vector2(x*2-1,1-y*2),c);return r.intersectObject(G.CARS.brz,true).slice(0,6).map(q=>q.object.name+'/'+q.object.material.name+'@'+q.point.toArray().map(v=>v.toFixed(3)))})})()"""
r=ask(dict(js=JS.replace('FOV',sys.argv[2]).replace('EYE',e).replace('AT',t).replace('PX',json.dumps(px)))); print(r.get('error','')); [print(p,h) for p,h in zip(px,r['r'])]
