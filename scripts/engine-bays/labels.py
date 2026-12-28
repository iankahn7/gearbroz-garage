"""printed labels for both bays: one atlas per car (premultiplied art -> straight alpha webp) + rectangles"""
import cairocffi as C, numpy as np, json, math, sys
from PIL import Image
S=1024; PAD=6
class Sheet:
    def __init__(s): s.sf=C.ImageSurface(C.FORMAT_ARGB32,S,S); s.c=C.Context(s.sf); s.x=PAD; s.y=PAD; s.h=0; s.r={}
    def cell(s,k,w,h):
        if s.x+w+PAD>S: s.x=PAD; s.y+=s.h+PAD*2; s.h=0
        x,y=s.x,s.y; s.x+=w+PAD*2; s.h=max(s.h,h); assert s.y+h<S,k; s.r[k]=(x/S,1-(y+h)/S,(x+w)/S,1-y/S); c=s.c; c.save(); c.translate(x,y); c.rectangle(-PAD+1,-PAD+1,w+2*PAD-2,h+2*PAD-2); c.clip(); return c,w,h
    def end(s): s.c.restore()
    def save(s,path):
        a=np.frombuffer(s.sf.get_data(),np.uint8).reshape(S,S,4).astype(np.float32); al=a[...,3:4]; rgb=np.where(al>0,a[...,:3]*255/np.maximum(al,1),0)[...,::-1]
        # bleed colour under transparent texels so edges stay clean when minified
        from scipy.ndimage import distance_transform_edt
        i=distance_transform_edt(al[...,0]<8,return_distances=False,return_indices=True); rgb=rgb[tuple(i)]; Image.fromarray(np.dstack([np.clip(rgb,0,255),al[...,0]]).astype(np.uint8)).save(path,quality=90,method=6,exact=True); print(path,'used to y',s.y+s.h)
def rr(c,x,y,w,h,r): c.new_sub_path(); c.arc(x+w-r,y+r,r,-math.pi/2,0); c.arc(x+w-r,y+h-r,r,0,math.pi/2); c.arc(x+r,y+h-r,r,math.pi/2,math.pi); c.arc(x+r,y+r,r,math.pi,1.5*math.pi); c.close_path()
def txt(c,t,x,y,size,col,face='Liberation Sans',bold=True,ital=False,sx=1.,al='c',tr=0,max_w=None):
    c.save(); c.select_font_face(face,C.FONT_SLANT_ITALIC if ital else C.FONT_SLANT_NORMAL,C.FONT_WEIGHT_BOLD if bold else C.FONT_WEIGHT_NORMAL); c.set_font_size(size); w=sum(c.text_extents(q)[4]+tr for q in t)-tr
    if max_w and w*sx>max_w: sx=max_w/w
    c.translate(x,y); c.scale(sx,1); X={'c':-w/2,'l':0,'r':-w}[al]; c.set_source_rgba(*col)
    for q in t: c.move_to(X,0); c.show_text(q); X+=c.text_extents(q)[4]+tr
    c.restore()
Y=(.96,.80,.08,1); W=(.93,.93,.92,1); K=(.05,.05,.055,1); R=(.80,.05,.05,1)
def tri(c,x,y,s,col,lw):
    c.set_source_rgba(*col); c.set_line_width(lw); c.set_line_join(C.LINE_JOIN_ROUND); c.move_to(x,y-s*.55); c.line_to(x+s*.6,y+s*.45); c.line_to(x-s*.6,y+s*.45); c.close_path(); c.stroke(); txt(c,'!',x,y+s*.33,s*.72,col)
def drop(c,x,y,s,col):
    c.set_source_rgba(*col); c.move_to(x,y-s*.6); c.curve_to(x+s*.12,y-s*.2,x+s*.36,y,x+s*.36,y+s*.24); c.arc(x,y+s*.24,s*.36,0,math.pi); c.curve_to(x-s*.36,y,x-s*.12,y-s*.2,x,y-s*.6); c.fill()
def rot_text(c,t,cx,cy,r,size,col,a0,span):
    n=len(t)
    for i,ch in enumerate(t): a=a0+span*(i-(n-1)/2)/max(1,n-1); c.save(); c.translate(cx+r*math.sin(a),cy-r*math.cos(a)); c.rotate(a); txt(c,ch,0,size*.35,size,col); c.restore()
def mustang():
    s=Sheet()
    c,w,h=s.cell('badge50',600,160)     # numerals on the silver plate; the plate itself is metal in the model
    c.save(); c.set_line_width(24); c.set_line_cap(C.LINE_CAP_BUTT); c.set_line_join(C.LINE_JOIN_ROUND); c.set_source_rgba(.045,.045,.05,1)
    c.move_to(262,38); c.line_to(104,38); c.line_to(96,74); c.line_to(228,74); c.curve_to(262,74,262,122,224,122); c.line_to(76,122); c.stroke()
    rr(c,338,38,184,84,34); c.stroke(); c.restore(); c.set_source_rgba(.78,.04,.06,1); c.arc(298,116,15,0,7); c.fill(); s.end()
    c,w,h=s.cell('oilcap',200,200); c.set_source_rgba(*Y); c.set_line_width(7)       # oil can symbol and two arrows
    for a in(0,math.pi): c.new_sub_path(); c.arc(100,100,74,a+.35,a+1.45); c.stroke()
    drop(c,150,86,26,Y); rr(c,62,92,56,30,6); c.fill(); c.move_to(116,98); c.line_to(142,84); c.line_to(146,92); c.line_to(116,114); c.close_path(); c.fill(); c.set_line_width(6); c.move_to(80,92); c.line_to(80,80); c.move_to(68,80); c.line_to(94,80); c.stroke(); s.end()
    c,w,h=s.cell('coolcap',240,240); tri(c,82,84,44,Y,6); c.set_source_rgba(*Y); c.set_line_width(6)
    c.new_sub_path(); c.arc(160,84,20,0,7); c.stroke()
    for k in range(3): c.move_to(147+13*k,116); c.curve_to(141+13*k,124,153+13*k,130,147+13*k,138); c.stroke()
    txt(c,'ENGINE COOLANT',120,172,21,Y); txt(c,'DO NOT OPEN HOT',120,196,17,Y); s.end()
    c,w,h=s.cell('fuselab',420,60); txt(c,'POWER DISTRIBUTION BOX',210,40,26,(.34,.34,.35,1),tr=3,max_w=400); s.end()
    c,w,h=s.cell('brakecap',240,240); c.set_source_rgba(*Y); c.arc(120,120,104,0,7); c.fill(); c.set_source_rgba(*K); c.arc(120,120,92,0,7); c.set_line_width(3); c.stroke()
    c.set_line_width(8); c.arc(120,96,24,0,7); c.stroke(); txt(c,'!',120,109,36,K)
    for sg in(0,math.pi): c.new_sub_path(); c.arc(120,96,37,sg-.7,sg+.7); c.stroke()
    txt(c,'BRAKE FLUID',120,164,20,K); txt(c,'DOT 4',120,186,17,K); s.end()
    c,w,h=s.cell('washercap',200,200); c.set_source_rgba(.72,.82,1,.85); c.set_line_width(7); c.move_to(48,128); c.curve_to(60,84,140,84,152,128); c.line_to(134,134); c.curve_to(124,112,76,112,66,134); c.close_path(); c.stroke()
    for k in(-1,0,1): c.move_to(100+k*8,86); c.curve_to(100+k*14,66,100+k*24,58,100+k*34,60); c.stroke()
    s.end()
    c,w,h=s.cell('warnicons',360,200); G=(.012,.012,.013,.95); tri(c,60,54,46,G,6); c.set_source_rgba(*G); c.set_line_width(6)
    for k in range(6): c.save(); c.translate(168,54); c.rotate(k*math.pi/3); c.move_to(0,0); c.curve_to(10,-14,20,-20,8,-34); c.curve_to(-2,-24,-4,-12,0,0); c.stroke(); c.restore()
    rr(c,34,112,52,56,8); c.stroke(); c.move_to(48,112); c.line_to(48,168); c.move_to(62,112); c.line_to(62,168); c.stroke(); 
    for q in(150,196):
        for y_ in(128,158): c.new_sub_path(); c.arc(q,y_,12,0,7); c.stroke()
    tri(c,292,54,46,G,6); drop(c,292,140,60,G); s.end()
    s.save('out/m-labels.webp'); json.dump(s.r,open('out/m-labels.json','w'))
def lines(c,x,y,w,h,n,col,seed=1):
    """small print too fine to read at this size, drawn as short word-like bars"""
    import random; r=random.Random(seed); c.set_source_rgba(*col); dy=h/n
    for i in range(n):
        X=x; e=x+w*(1 if i<n-1 else .55)
        while X<e-4: L=min(r.uniform(6,26),e-X); c.rectangle(X,y+i*dy,L,dy*.42); X+=L+5
    c.fill()
def brz():
    global S; S=1200; s=Sheet(); D=(.055,.055,.06,1)
    c,w,h=s.cell('d4s',440,320); txt(c,'TOYOTA',220,46,40,(.19,.19,.20,1),sx=1.12,tr=1); 
    txt(c,'D-4S',220,128,72,W,sx=1.35,tr=1); c.set_source_rgba(*W); rr(c,14,150,412,82,4); c.fill(); txt(c,'BOXER',220,217,76,D,sx=1.42,tr=2,max_w=392); txt(c,'SUBARU',220,296,42,(.19,.19,.20,1),sx=1.5,tr=1); s.end()
    c,w,h=s.cell('filter',460,90); c.set_source_rgba(.035,.035,.04,1); c.rectangle(0,0,460,90); c.fill(); txt(c,'OIL FILTER',14,40,30,(.72,.72,.72,1),al='l'); lines(c,14,54,300,28,3,(.45,.45,.46,1),3); c.set_source_rgba(.6,.6,.6,1); c.set_line_width(3); c.arc(410,45,26,0,7); c.stroke(); c.move_to(396,31); c.line_to(424,59); c.move_to(424,31); c.line_to(396,59); c.stroke(); s.end()
    c,w,h=s.cell('oilcap',200,200); c.set_source_rgba(*D); rr(c,58,96,52,28,5); c.fill(); c.move_to(108,102); c.line_to(140,88); c.line_to(144,96); c.line_to(108,118); c.close_path(); c.fill(); c.set_line_width(6); c.move_to(76,96); c.line_to(76,84); c.move_to(64,84); c.line_to(90,84); c.stroke(); drop(c,152,104,22,D); txt(c,'ENGINE OIL',100,158,22,D); txt(c,'0W-20',100,62,26,D); s.end()
    c,w,h=s.cell('radcap',240,240); c.set_source_rgba(.88,.27,.03,1); c.arc(120,120,112,0,7); c.fill(); txt(c,'CAUTION',120,84,26,D); tri(c,120,116,30,D,4); lines(c,46,140,148,60,6,D,5); s.end()
    c,w,h=s.cell('coolcap',240,240); c.set_source_rgba(*D); c.set_line_width(6); c.new_sub_path(); c.arc(120,96,30,0,7); c.stroke()
    for k in range(3): c.move_to(104+16*k,140); c.curve_to(98+16*k,150,110+16*k,156,104+16*k,166); c.stroke()
    txt(c,'COOLANT',120,196,24,D); s.end()
    c,w,h=s.cell('ylabel',420,204); c.set_source_rgba(.96,.68,.05,1); rr(c,0,0,420,204,8); c.fill(); c.set_source_rgba(*D); c.rectangle(0,0,420,46); c.fill(); tri(c,34,26,24,Y,3); txt(c,'CAUTION',150,35,30,Y,al='c'); txt(c,'ATTENTION',306,35,30,Y,al='c'); lines(c,16,62,388,128,9,D,8); s.end()
    c,w,h=s.cell('battw',300,196); c.set_source_rgba(*W); rr(c,0,0,300,196,8); c.fill(); lines(c,16,18,268,160,10,(.25,.25,.27,1),11); s.end()
    c,w,h=s.cell('batty',360,168); c.set_source_rgba(.96,.74,.05,1); rr(c,0,0,360,168,8); c.fill(); txt(c,'DANGER',180,36,30,D); lines(c,18,52,324,104,8,D,14); s.end()
    c,w,h=s.cell('brakecap',240,240); c.set_source_rgba(*D); c.set_line_width(8); c.new_sub_path(); c.arc(120,92,26,0,7); c.stroke(); txt(c,'!',120,106,38,D)
    for sg in(0,math.pi): c.new_sub_path(); c.arc(120,92,40,sg-.7,sg+.7); c.stroke()
    txt(c,'BRAKE FLUID',120,166,25,D); txt(c,'DOT 3',120,194,24,D); s.end()
    c,w,h=s.cell('washercap',240,240); c.set_source_rgba(*D); c.set_line_width(8); c.move_to(58,154); c.curve_to(72,104,168,104,182,154); c.line_to(160,162); c.curve_to(150,138,90,138,80,162); c.close_path(); c.stroke()
    for k in(-1,0,1): c.move_to(120+k*10,106); c.curve_to(120+k*16,82,120+k*28,70,120+k*42,74); c.stroke()
    s.end()
    c,w,h=s.cell('hood1',208,344); c.set_source_rgba(.90,.90,.89,1); rr(c,0,0,208,344,6); c.fill(); c.set_source_rgba(.95,.70,.05,1); c.rectangle(0,0,208,44); c.fill(); txt(c,'WARNING',116,33,28,D); tri(c,28,24,22,D,3); lines(c,14,62,180,260,17,(.22,.22,.24,1),21); s.end()
    c,w,h=s.cell('hood2',208,240); c.set_source_rgba(.90,.90,.89,1); rr(c,0,0,208,240,6); c.fill(); txt(c,'EMISSION CONTROL',104,28,17,D); lines(c,14,42,180,180,12,(.22,.22,.24,1),25); s.end()
    s.save('out/b-labels.webp'); json.dump(s.r,open('out/b-labels.json','w'))
if __name__=='__main__': (brz if len(sys.argv)>1 and sys.argv[1]=='b' else mustang)()
