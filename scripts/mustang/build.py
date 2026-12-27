import sys, bpy, time
bpy.ops.wm.read_factory_settings(use_empty=True)
from cab import *
import lib,cab
M=material
M('leather_white',(.72,.698,.662),0,.46); M('leather_perf',(.71,.688,.652),0,.52); M('leather_black',(.031,.031,.033),0,.48); M('plastic_black',(.034,.034,.036),0,.62); M('plastic_satin',(.040,.040,.043),0,.42)
M('satin',(.55,.555,.57),1,.30); M('chrome',(.80,.81,.83),1,.10); M('alu',(.50,.505,.515),1,.36); M('metal_dark',(.05,.05,.055),.8,.5); M('buckle_red',(.55,.02,.015),0,.45); M('red_ring',(.62,.03,.03),.5,.35)
M('stitch',(.62,.61,.59),0,.8); M('stitch_w',(.70,.68,.64),0,.8); M('stitch_k',(.16,.16,.165),0,.8); M('carpet',(.020,.020,.022),0,1); M('mat_blue',(.018,.095,.42),0,.55); M('headliner',(.045,.045,.048),0,.95)
M('felt',(.014,.014,.015),0,1); M('halo',(.02,.02,.022),0,.4); M('lamp_L',(.42,.42,.40),0,.3); M('lamp_R',(.42,.42,.40),0,.3); M('sill',(1,1,1),0,.5); M('tell',(.01,.01,.012),0,.3); M('info',(.01,.01,.012),0,.12); M('prnds',(.01,.01,.012),0,.12); M('sync',(.01,.01,.012),0,.12)
M('gloss',(.008,.008,.009),0,.12); M('screen',(.01,.01,.012),0,.10); M('face',(.012,.012,.013),0,.5); M('needle',(1,.16,.03),0,.4); M('decal',(1,1,1),0,.5); M('rubber',(.018,.018,.018),0,.75); M('lens',(.5,.5,.5),0,.02); M('webbing',(.03,.03,.032),0,.8); M('grille',(.028,.028,.03),0,.6); M('headliner_l',(.055,.055,.058),0,.9); M('lampw',(.36,.35,.33),0,.35); M('needle_dark',(.02,.02,.022),0,.45); M('hubcap',(.10,.10,.105),0,.4); M('dial',(.02,.02,.022),0,.5); M('panel',(.01,.01,.012),0,.12); M('mirror',(.85,.87,.9),1,.03)
lib.TILE.update(leather_white=.058,leather_perf=.048,leather_black=.065,plastic_black=.06,plastic_satin=.06,carpet=.12,mat_blue=.085,headliner=.10,alu=.25,stitch=.010,stitch_w=.010,stitch_k=.010,webbing=.02,grille=.02,headliner_l=.10)
parts=sys.argv[1].split(',') if len(sys.argv)>1 else ['seats']
t0=time.time()
if 'seats' in parts:
    import seats; seats.front_seat(.375,1); seats.front_seat(-.385,-1)
if 'dash' in parts: import dash; dash.build()
if 'wheel' in parts: import wheel; wheel.build()
if 'console' in parts: import console; console.build()
if 'shell' in parts: import shell; shell.build()
cab._flush(); tot=0
dg=bpy.context.evaluated_depsgraph_get()
for o in lib.OBJ: me=o.data; me.calc_loop_triangles(); tot+=len(me.loop_triangles)
print('nodes',len(NODE),'controls',len(CTL),'labels',len(LAB)); print('OBJECTS',len(lib.OBJ),'TRIS',tot,'t',round(time.time()-t0,1))
None

if 'export' in parts:
    import finish; finish.run()
