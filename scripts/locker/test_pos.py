# where a cloth point is on screen and in the rack: [side, row, column]
POS = """([s,r,c])=>{const L=GBG.locker,S=L.S,id=S.P.id(s,r<0?S.P.R+r:r,c),x=L.view.stage.cloth.x,v=new GBG.THREE.Vector3(x[id*3],x[id*3+1],x[id*3+2]).applyMatrix4(S.rack.group.matrixWorld).project(GBG.camera);return [(v.x*.5+.5)*innerWidth,(-v.y*.5+.5)*innerHeight,x[id*3],x[id*3+1],x[id*3+2]]}"""
