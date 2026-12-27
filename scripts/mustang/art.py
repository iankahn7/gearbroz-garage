"""Vector artwork for the Mustang cabin (all drawn with cairo paths and type): gauge faces, icon/label atlas, tiling surface maps.
Dial calibration lives here once and is shared by the printed ticks and the needles (see dials.json)."""
import cairocffi as cairo, numpy as np, json, math, cv2, os, sys
from math import pi, sin, cos, radians as rad
OUT='/home/claude/mus/tex/'; os.makedirs(OUT,exist_ok=True)
CAL=dict(tach=dict(v0=0,v1=8000,a0=-120,a1=120),speed=dict(v0=0,v1=160,a0=-120,a1=120),coolant=dict(v0=0,v1=1,a0=-138,a1=-222),fuel=dict(v0=0,v1=1,a0=-134,a1=-226),subY=-.0286,face=.0497)
# angles are clock degrees (0 = 12 o'clock, clockwise positive); the small gauges sweep across the bottom, C/E on the left
ang=lambda d,v:CAL[d]['a0']+(CAL[d]['a1']-CAL[d]['a0'])*(v-CAL[d]['v0'])/(CAL[d]['v1']-CAL[d]['v0'])
W=(1,1,1); FN='Montserrat'
def surf(w,h): s=cairo.ImageSurface(cairo.FORMAT_ARGB32,w,h); return s,cairo.Context(s)
def arr(s): a=np.frombuffer(s.get_data(),np.uint8).reshape(s.get_height(),s.get_width(),4).copy(); return a   # BGRA premultiplied
def face(c,fam,b): c.select_font_face(fam,cairo.FONT_SLANT_NORMAL,cairo.FONT_WEIGHT_BOLD if b else cairo.FONT_WEIGHT_NORMAL)
def txt(c,s,x,y,size,col=W,al=.5,fam=FN,b=True,sx=1,track=0):
    c.save(); face(c,fam,b); c.set_font_size(size); c.set_source_rgba(*col); ws=[c.text_extents(ch)[4]+track*size for ch in s] if track else None; e=c.text_extents(s); w=(sum(ws)-track*size) if track else e[4]; cap=c.text_extents('H')[3]
    c.translate(x,y); c.scale(sx,1); px=-w*al
    if track:
        for ch,a in zip(s,ws): c.move_to(px,cap/2); c.show_text(ch); px+=a
    else: c.move_to(px,cap/2); c.show_text(s)
    c.restore()
def arc_txt(c,s,cx,cy,r,size,col=W,track=.02,mid=0,fam=FN,b=True):
    face(c,fam,b); c.set_font_size(size); ws=[c.text_extents(ch)[4]+track*size for ch in s]; a=rad(mid)-sum(ws)/2/r; c.set_source_rgba(*col)
    for ch,w in zip(s,ws): t=a+w/2/r; c.save(); c.translate(cx+r*sin(t),cy-r*cos(t)); c.rotate(t); c.move_to(-w/2+track*size/2,0); c.show_text(ch); c.restore(); a+=w/r
def tick(c,cx,cy,a,r0,r1,w,col=W): t=rad(a); c.set_source_rgba(*col); c.set_line_width(w); c.set_line_cap(cairo.LINE_CAP_BUTT); c.move_to(cx+r0*sin(t),cy-r0*cos(t)); c.line_to(cx+r1*sin(t),cy-r1*cos(t)); c.stroke()
def dial(kind,N=1280):
    s,c=surf(N,N); C=N/2; U=N/2; SY=C-U*CAL['subY']/CAL['face']; g=cairo.RadialGradient(C,C,U*.1,C,C,U); g.add_color_stop_rgb(0,.030,.031,.034); g.add_color_stop_rgb(1,.016,.016,.018); c.set_source(g); c.paint(); w=(.94,.95,.97)
    if kind=='tach':
        for q in range(0,33):
            v=q*250; a=ang('tach',v)
            if v>7000 and v<8000: continue
            if q%4==0: tick(c,C,C,a,U*.805,U*.940,U*.0215,w)
            elif q%2==0: tick(c,C,C,a,U*.832,U*.940,U*.0165,w)
            else: tick(c,C,C,a,U*.868,U*.940,U*.0135,w)
        # hatched high-rpm sector, clipped diagonal bars
        c.save(); a0,a1=rad(ang('tach',7180)-90),rad(ang('tach',7930)-90); c.new_path(); c.arc(C,C,U*.955,a0,a1); c.arc_negative(C,C,U*.800,a1,a0); c.close_path(); c.clip(); c.set_source_rgb(*w); c.set_line_width(U*.021)
        for k in range(-40,60): o=k*U*.046; c.move_to(C+U*.6,C-U*.2+o); c.line_to(C+U*1.1,C-U*.2+o-U*.5*.80); c.stroke()
        c.restore()
        for i in range(9): t=rad(ang('tach',i*1000)); r=U*(.700 if i in(0,8) else .715); txt(c,str(i),C+r*sin(t),C-r*cos(t),U*.150,w)
        arc_txt(c,'REVOLUTIONS PER MINUTE',C,C,U*.560,U*.071,w,.015,2); txt(c,'x 1000',C,C-U*.505,U*.066,w)
    else:
        for q in range(0,33):
            v=q*5; a=ang('speed',v); L=(.808,.0215) if q%4==0 else ((.836,.0165) if q%2==0 else (.872,.0135)); tick(c,C,C,a,U*L[0],U*.940,U*L[1],w)
        for i in range(9):
            v=i*20; t=rad(ang('speed',v)); r=U*(.715 if v in(80,60) else .690 if v in(20,40) else .705 if v==0 else .655 if v in(120,140,160) else .690); txt(c,str(v),C+r*sin(t),C-r*cos(t),U*.128,w)
        t=rad(ang('speed',5.5)); txt(c,'MPH',C+U*.575*sin(t),C-U*.575*cos(t),U*.062,w)
        arc_txt(c,'GROUND SPEED',C,C,U*.545,U*.072,w,.02); k=(.74,.75,.78)
        for j in range(0,27):
            a=ang('speed',j*10/1.609344)
            if j<2: continue
            tick(c,C,C,a,U*(.335 if j%2==0 else .350),U*.378,U*.0085,k)
        for v in range(20,261,20): t=rad(ang('speed',v/1.609344)); txt(c,str(v),C+U*.455*sin(t),C-U*.455*cos(t),U*.066,k,b=False)
        txt(c,'km/h',C,C-U*.285,U*.066,k,b=False)
    # small gauge
    nm='coolant' if kind=='tach' else 'fuel'; n=4; 
    for q in range(n+1):
        a=ang(nm,q/n); e=q in(0,n); m=q==2; tick(c,C,SY,a,U*(.300 if e or m else .322),U*.375,U*(.018 if e or m else .013),w)
    if kind=='tach':
        a0,a1=rad(ang(nm,1)-90),rad(ang(nm,0)-90); c.set_source_rgb(*w); c.set_line_width(U*.011); c.new_path(); c.arc(C,SY,U*.369,a0,a1); c.stroke()
    for v,l in((0,'CE'[kind!='tach']),(1,'HF'[kind!='tach'])): t=rad(ang(nm,v)+(9 if v==0 else -9)*1); r=U*.455; txt(c,l,C+r*sin(t),SY-r*cos(t),U*.098,w)
    if kind=='tach': coolant_icon(c,C+U*.305,SY+U*.050,U*.115,w)
    else: pump(c,C-U*.270,SY+U*.050,U*.120,w,True)
    a=arr(s); cv2.imwrite(OUT+f'_{kind}.png',a[...,:3]); return a[...,:3]
def coolant_icon(c,x,y,s,col):
    c.save(); c.translate(x,y); c.scale(s,s); c.set_source_rgba(*col); c.set_line_width(.10); c.set_line_cap(cairo.LINE_CAP_ROUND); c.rectangle(-.07,-.62,.14,.72); c.fill(); c.arc(0,.16,.15,0,2*pi); c.fill()
    for i in range(3): c.move_to(.07,-.52+i*.17); c.line_to(.28,-.52+i*.17); c.stroke()
    for yy in(.18,.44):
        for sg in((-1,1) if yy<.3 else (0,)):
            x0=-.62 if sg<0 else (.24 if sg>0 else -.45); L=.40 if sg else .90; c.move_to(x0,yy)
            for k in range(1,17): u=k/16; c.line_to(x0+L*u,yy-.055*sin(u*2*pi*(1 if sg else 2)))
            c.stroke()
    c.restore()
def pump(c,x,y,s,col,arrow=False):
    c.save(); c.translate(x,y); c.scale(s,s); c.set_source_rgba(*col); c.rectangle(-.36,-.5,.56,.92); c.fill(); c.rectangle(-.44,.40,.72,.12); c.fill(); c.save(); c.set_operator(cairo.OPERATOR_OVER); c.set_source_rgb(.02,.02,.022); c.rectangle(-.26,-.40,.36,.26); c.fill(); c.restore()
    c.set_source_rgba(*col); c.set_line_width(.09); c.move_to(.20,-.02); c.curve_to(.36,-.02,.30,.30,.40,.30); c.curve_to(.52,.30,.50,.10,.50,-.12); c.line_to(.32,-.36); c.stroke()
    if arrow: c.move_to(-.60,-.24); c.line_to(-.60,.24); c.line_to(-.92,0); c.close_path(); c.fill()
    c.restore()
# ---------------------------------------------------------------- label atlas (millimetre coordinates, y down, origin at label centre)
RED=(.95,.13,.10); BLU=(.16,.38,1); INK=(.045,.045,.05); AMB=(1,.55,.08)
def ln(c,pts,w,col=W,close=False): c.set_source_rgba(*col); c.set_line_width(w); c.set_line_cap(cairo.LINE_CAP_ROUND); c.set_line_join(cairo.LINE_JOIN_ROUND); c.new_path(); [c.line_to(*p) for p in pts]; (c.close_path() if close else None); c.stroke()
def fl(c,pts,col=W): c.set_source_rgba(*col); c.new_path(); [c.line_to(*p) for p in pts]; c.close_path(); c.fill()
def circ(c,x,y,r,w=0,col=W,a0=0,a1=360): c.set_source_rgba(*col); c.new_path(); c.arc(x,y,r,rad(a0),rad(a1)); (c.set_line_width(w),c.stroke()) if w else c.fill()
def power(c,x,y,r,col=W): circ(c,x,y,r,.34,col,-55,235); ln(c,[(x,y-r*1.25),(x,y-.1*r)],.34,col)
def prevnext(c,x,y,d,s=1.5):
    ln(c,[(x+d*s*.95,y-s*.85),(x+d*s*.95,y+s*.85)],.34); ln(c,[(x-d*s*.75,y-s*.85),(x+d*s*.55,y),(x-d*s*.75,y+s*.85)],.32,W,True)
def seat(c,x,y,s,col,cool=False,m=1):
    c.save(); c.translate(x,y); c.scale(m*s,s); ln(c,[(-.75,-.85),(-.45,.45),(.55,.45),(.95,.40)],.26,col); ln(c,[(-.40,-.75),(-.18,.05),(.85,.05)],.20,col)
    for k in range(3):
        if cool: cx=.02+k*.38; ln(c,[(cx-.13,-.45),(cx+.13,-.20)],.09,col); ln(c,[(cx+.13,-.45),(cx-.13,-.20)],.09,col)
        else: cx=.02+k*.38; ln(c,[(cx,-.20),(cx+.10,-.36),(cx-.06,-.54),(cx+.05,-.72)],.12,col)
    c.restore()
def defrost(c,x,y,s,rear=False):
    c.save(); c.translate(x,y); c.scale(s,s)
    if rear: c.set_source_rgba(*W); c.set_line_width(.17); c.rectangle(-1,-.62,2,1.15); c.stroke()
    else: c.set_source_rgba(*W); c.set_line_width(.17); c.new_path(); c.move_to(-.78,.55); c.line_to(-1.08,-.38); c.curve_to(-.5,-.72,.5,-.72,1.08,-.38); c.line_to(.78,.55); c.close_path(); c.stroke()
    for k in(-.45,0,.45): ln(c,[(k,.95),(k+.13,.62),(k-.13,.30),(k,-.05)],.14); fl(c,[(k-.16,-.02),(k+.16,-.02),(k,-.30)])
    c.restore()
def fanico(c,x,y,s,col=W):
    c.save(); c.translate(x,y); c.scale(s,s)
    for k in range(4): c.save(); c.rotate(k*pi/2+.3); c.set_source_rgba(*col); c.new_path(); c.move_to(0,0); c.curve_to(-.55,-.35,-.35,-1.05,.08,-1.0); c.curve_to(.50,-.95,.36,-.45,0,0); c.fill(); c.restore()
    c.restore()
def recirc(c,x,y,s): 
    ln(c,[(x-2.2*s,y+.5*s),(x-2.1*s,y-.05*s),(x-1.2*s,y-.25*s),(x-.6*s,y-.85*s),(x+.6*s,y-.85*s),(x+1.25*s,y-.2*s),(x+2.1*s,y),(x+2.2*s,y+.5*s)],.30,W,True); circ(c,x-1.25*s,y+.5*s,.38*s); circ(c,x+1.25*s,y+.5*s,.38*s); ln(c,[(x-.5*s,y+.12*s),(x-.45*s,y-.4*s),(x+.45*s,y-.4*s),(x+.45*s,y+.0*s)],.22); fl(c,[(x+.1*s,y-.05*s),(x+.8*s,y-.05*s),(x+.45*s,y+.30*s)])
def L_climate(c):
    for sg in(-1,1):
        seat(c,sg*88,-9.6,2.9,RED,False,1); seat(c,sg*83,10.0,2.9,BLU,True,1); 
        for y0 in(-9.6,10):
            for k in range(3): c.set_source_rgba(.35,.35,.37); c.rectangle(sg*72-1.1,y0-3.6+k*3,2.2,1.4); c.set_line_width(.25); c.stroke()
        c.set_source_rgb(*RED); c.rectangle(sg*62-.75,-15,1.5,13.5); c.fill(); c.set_source_rgb(*BLU); c.rectangle(sg*62-.75,1.5,1.5,13.5); c.fill()
    txt(c,'MAX',-32.5,-12.6,3.5); defrost(c,-24,-12.8,2.3); power(c,0,-12.8,2.0); txt(c,'MAX A/C',27.8,-12.6,3.4)
    defrost(c,-27.8,0,2.5); txt(c,'A/C',27.8,0,3.6); txt(c,'R',-31.5,12.6,3.6); defrost(c,-26.5,12.7,2.2,True); recirc(c,0,12.6,1.7); txt(c,'AUTO',27.8,12.6,3.6)
    for x in(-39.5,39.5):
        for y in(-12.6,0,12.6): c.set_source_rgb(.30,.24,.12); c.rectangle(x-1,y-.5,2,1); c.fill()
def L_audio(c): prevnext(c,-29,-6.6,-1); prevnext(c,29,-6.6,1); fl(c,[(-31.6,5.0),(-31.6,8.2),(-28.9,6.6)]); ln(c,[(-27.4,5.1),(-27.4,8.1)],.5); ln(c,[(-25.9,5.1),(-25.9,8.1)],.5); power(c,0,0,2.5); [ (ln(c,[(26.4,5.2+k*1.4),(31.6,5.2+k*1.4)],.32),circ(c,28+1.9*(k%2),5.2+k*1.4,.62)) for k in range(3)]
def L_start(c):
    for s,y,z in(('ENGINE',-2.7,3.3),('START',1.2,3.3),('STOP',5.1,3.3)): txt(c,s,0,y,z,(.60,.05,.05))
    c.set_source_rgb(.10,.30,.14); c.new_path(); c.save(); c.translate(0,-7.2); c.scale(2.4,.8); c.arc(0,0,1,0,2*pi); c.restore(); c.fill()
def car_skid(c,x,y,s,col): ln(c,[(x-1.5*s,y),(x-1.1*s,y-1.3*s),(x+1.1*s,y-1.3*s),(x+1.5*s,y),(x+1.5*s,y+.7*s),(x-1.5*s,y+.7*s)],.34,col,True); [ln(c,[(x+k*s,y+1.1*s),(x+(k+.5)*s,y+1.7*s),(x+(k-.1)*s,y+2.3*s),(x+(k+.4)*s,y+2.8*s)],.40,col) for k in(-1.2,.7)]
def swheel(c,x,y,r,col): circ(c,x,y,r,.5,col); ln(c,[(x-r,y),(x+r,y)],.5,col); ln(c,[(x,y),(x,y+r)],.5,col); circ(c,x,y,r*.3,0,col)
def L_light(c):
    for a,k in((-112,'o'),(-68,'p'),(0,'h'),(62,'A')): pass
def beam(c,x,y,s,m=1):
    c.save(); c.translate(x,y); c.scale(s*m,s); c.set_source_rgba(*W); c.new_path(); c.arc_negative(0,0,.8,pi/2,-pi/2); c.set_line_width(.18); c.close_path() if False else None; c.line_to(.35,-.8); c.curve_to(.8,-.4,.8,.4,.35,.8); c.close_path(); c.stroke(); [ln(c,[(1.05,-.65+k*.43),(1.85,-.65+k*.43)],.16) for k in range(4)]; c.restore()
def L_lightbtns(c):
    beam(c,-31.4,0,2.3,-1); ln(c,[(-36.6,-3.2),(-34.2,3.2)],.45)
    for y,s_ in((-10.5,1.25),(10.5,.8)): circ(c,33.5,y,1.5*s_,.45); [ln(c,[(33.5+2.2*s_*cos(a),y+2.2*s_*sin(a)),(33.5+3.3*s_*cos(a),y+3.3*s_*sin(a))],.45) for a in np.linspace(0,2*pi,8,endpoint=False)]
def L_lightsw(c): circ(c,0,0,14.5,.25,(.35,.35,.37)); beam(c,0,3,3.2)
def L_plaque(c):
    p=cv2.imread('/home/claude/mus/pony.png',cv2.IMREAD_UNCHANGED); m=p[...,3]; h,w=m.shape; q=np.zeros((h,w,4),np.uint8); q[...,3]=m; q[...,:3]=(m[...,None]*.86).astype(np.uint8); s=cairo.ImageSurface.create_for_data(bytearray(q.tobytes()),cairo.FORMAT_ARGB32,w,h); c.save(); k=22/w; c.translate(-31,-4.2); c.scale(k,k); c.set_source_surface(s); c.paint(); c.restore(); g=(.84,.84,.86)
    txt(c,'MUSTANG',11.5,-3.2,5.0,g,track=.10); txt(c,'SINCE 1964',11.5,4.2,3.0,g,track=.12)
def L_gate(c): [txt(c,l,0,-40+20*i,7.2,AMB if False else (.86,.87,.89)) for i,l in enumerate('PRNDS')]
def L_wL(c): 
    txt(c,'+',0,-10.2,5.2); ln(c,[(-1.5,10),(1.5,10)],.55); prevnext(c,-18.7,0,-1,1.35); prevnext(c,18.7,0,1,1.35); s=1.3; fl(c,[(-3*s,-.9*s),(-1.7*s,-.9*s),(-.2*s,-2.1*s),(-.2*s,2.1*s),(-1.7*s,.9*s),(-3*s,.9*s)]); ln(c,[(1.0*s,-1*s),(3*s,1*s)],.5); ln(c,[(3*s,-1*s),(1.0*s,1*s)],.5)
def L_wR(c): txt(c,'OK',0,0,4.6); [fl(c,[(x+dx*1.6-dy*1.5,y+dy*1.6-dx*1.5),(x+dx*1.6+dy*1.5,y+dy*1.6+dx*1.5),(x+dx*3.2-dx*1.0,y+dy*3.2-dy*1.0)]) if False else fl(c,[(x-dy*1.7-dx*.8,y-dx*1.7-dy*.8),(x+dy*1.7-dx*.8,y+dx*1.7-dy*.8),(x+dx*1.2,y+dy*1.2)]) for x,y,dx,dy in((0,-10.2,0,-1),(0,10.2,0,1),(-18.7,0,-1,0),(18.7,0,1,0))]
def quad(i,m): X=[(-17.3,-15.5),(5.9,-14.0),(-9.8,6.2),(11.5,7.7)][i]; return (X[0]*m,X[1])
PODC=[((536,463),(573,465)),((545,487),(581,488))]
def pod(i,m): p=[PODC[0][0],PODC[0][1],PODC[1][0],PODC[1][1]][i]; return ((p[0]-560)*.7*m,(p[1]-475)*.7)
def L_cruise(c): 
    x,y=pod(0,1); txt(c,'SET',x,y-1.9,2.9); txt(c,'+',x,y+2.2,4); x,y=pod(1,1); txt(c,'RES CNCL',x,y,2.35,sx=.92); x,y=pod(2,1); txt(c,'SET',x,y-1.9,2.9); ln(c,[(x-1.2,y+2.4),(x+1.2,y+2.4)],.5); x,y=pod(3,1); txt(c,'ON OFF',x,y,2.5,sx=.95)
def handset(c,x,y,r): c.set_source_rgba(*W); c.set_line_width(1.15); c.set_line_cap(cairo.LINE_CAP_ROUND); c.new_path(); c.arc(x+1.2,y-1.2,r,rad(70),rad(200)); c.stroke()
def L_voice(c):
    x,y=pod(1,-1); handset(c,x,y,3.0); x,y=pod(0,-1); circ(c,x-2.6,y-.6,.95); [circ(c,x-1.2,y-.6,r,.42,W,-46,46) for r in(1.9,3.2,4.4)]; x,y=pod(3,-1); c.save(); c.translate(x,y); c.rotate(rad(135)); c.scale(.92,.92); handset(c,-1.2,1.2,2.8); c.restore(); x,y=pod(2,-1); txt(c,'M',x,y,3.6)
def L_mpad(c): [fl(c,[(dx*11.2,dy*11.2),(dx*8.2-dy*1.9,dy*8.2-dx*1.9),(dx*8.2+dy*1.9,dy*8.2+dx*1.9)]) for dx,dy in((1,0),(-1,0),(0,1),(0,-1))]
def L_trunk(c): ln(c,[(-6,1.6),(-5.6,-.4),(-2.4,-.8),(-.6,-2.6),(2.4,-2.6),(3.6,-1)],.55); ln(c,[(-6,1.6),(5.8,1.6),(5.8,-.6),(3.6,-.9)],.55); circ(c,-3.4,1.7,1.0); circ(c,3.2,1.7,1.0); ln(c,[(3.7,-1.2),(6.4,-4.2)],.7)
def L_hood(c): ln(c,[(-11,3),(-10,-.6),(-4,-1.4),(-1,-4.6),(5,-4.6),(9,-1),(11,0),(11,3)],.8,W,True); ln(c,[(-10,-1.4),(-4.6,-6.2)],1.0); circ(c,-6,3,1.7); circ(c,6.4,3,1.7)
def L_winsw(c): ln(c,[(-5,2.2),(-3.4,-2.2),(3.4,-2.2),(5,2.2)],.5,W,True)
def L_lumbar(c): ln(c,[(-2,-6),(-1,0),(1,4),(5,4.4)],1.1); fl(c,[(-4.4,-1),(-4.4,3),(-6.6,1)]); fl(c,[(3,-1.6),(3,1.8),(5.2,.1)])
def L_sill(c):
    txt(c,'MUSTANG',0,0,17,(.97,.98,1),track=.34)
def L_turn(c): fl(c,[(-9,0),(-5.6,-2.4),(-5.6,-1),(-2.8,-1),(-2.8,1),(-5.6,1),(-5.6,2.4)]); beam(c,5,0,1.9,-1)
def L_wiper(c): c.set_source_rgba(*W); c.set_line_width(.45); c.new_path(); c.arc(-4,4,6.5,rad(215),rad(325)); c.stroke(); ln(c,[(-4,4),(-1,-2)],.6); txt(c,'OFF',7,0,3.4)
def L_mode(c): txt(c,'MODE',0,-.3,3.9,INK)
LABELS=dict(climate=(208,40,L_climate),fan=(27,12.8,lambda c:(ln(c,[(-10.5,0),(-7.2,0)],.55),fanico(c,0,0,2.9),ln(c,[(7.2,0),(10.5,0)],.55),ln(c,[(8.85,-1.65),(8.85,1.65)],.55))),audio=(94,26.2,L_audio),vol=(24,12,lambda c:txt(c,'VOL',0,0,5.6)),tune=(24,12,lambda c:txt(c,'TUNE',0,0,5.4)),
 start=(21.5,21.5,L_start),hazard=(17,8.5,lambda c:(ln(c,[(0,-3.0),(3.4,2.7),(-3.4,2.7)],.75,RED,True),ln(c,[(0,-.9),(1.25,1.4),(-1.25,1.4)],.5,RED,True))),tcoff=(17,8.5,lambda c:(car_skid(c,-4.2,-1.2,1.25,INK),txt(c,'OFF',3.6,-.2,3.8,INK))),steer=(17,8.5,lambda c:swheel(c,0,-.2,2.9,INK)),mode=(17,8.5,L_mode),
 usb=(10,5,lambda c:(ln(c,[(-3.4,0),(3.0,0)],.4),circ(c,-3.4,0,.75),fl(c,[(2.8,-.7),(2.8,.7),(4.0,0)]),ln(c,[(-1.6,0),(-.4,-1.4),(1.0,-1.4)],.35),ln(c,[(-.8,0),(.4,1.4),(1.6,1.4)],.35),circ(c,1.2,-1.4,.5))),
 wheelL=(47,28,L_wL),wheelR=(47,28,L_wR),cruise=(60,36,L_cruise),voice=(60,36,L_voice),airbag=(20,4.5,lambda c:txt(c,'SRS AIRBAG',0,0,2.6,(.42,.42,.44))),turn=(30,11,L_turn),wiper=(30,11,L_wiper),minus=(10,10,lambda c:ln(c,[(-3,0),(3,0)],1.1)),plus=(10,10,lambda c:(ln(c,[(-3,0),(3,0)],1.1),ln(c,[(0,-3),(0,3)],1.1))),
 gate=(18,100,L_gate),pm=(18,13,lambda c:(txt(c,'+',4.5,0,6),ln(c,[(-6,0),(-3,0)],.7))),trunk=(18,12,L_trunk),hood=(30,16,L_hood),winsw=(14,8,L_winsw),mpad=(28,28,L_mpad),selL=(9,9,lambda c:txt(c,'L',0,0,5.4)),selR=(9,9,lambda c:txt(c,'R',0,0,5.4)),lumbar=(18,18,L_lumbar),sill=(300,30,L_sill),lock=(12,30,lambda c:[(c.set_source_rgba(*W),c.rectangle(-2,y-.6,4,3.2),c.fill(),circ(c,o,y-.8,1.35,.5,W,180,360)) for y,o in((-7.5,0),(7.0,1.8))]),plaque=(66,21.5,L_plaque),lightsw=(32,32,L_lightsw),lightbtns=(84,44,L_lightbtns))
def sync(c,w,h):
    g=cairo.LinearGradient(0,-h/2,0,h/2); g.add_color_stop_rgb(0,.010,.045,.20); g.add_color_stop_rgb(.45,.018,.09,.40); g.add_color_stop_rgb(1,.012,.05,.24); c.set_source(g); c.rectangle(-w/2,-h/2,w,h); c.fill(); c.set_source_rgba(0,0,0,.42); c.rectangle(-w/2,-h/2,w,11.5); c.fill()
    F='Inter'; txt(c,'Audio',-80,-46.6,5.0,W,0,F,False); txt(c,'12:00',0,-46.6,5.0,W,.5,F,False); 
    txt(c,'Sources',-79,-33,4.6,(.70,.82,1),0,F,False)
    for i,(l,k) in enumerate((('AM',0),('FM',0),('USB',1),('Bluetooth',2))):
        x=-64.5+i*43; c.set_source_rgba(.20,.42,.95,.34 if i!=1 else .72); c.save(); r=2; c.new_path(); 
        for a,b,t in((x+18.6,-25,-90),(x+18.6,14,0),(x-18.6,14,90),(x-18.6,-25,180)): c.arc(a-(r if a>x else -r),b+(r if b<0 else -r),r,rad(t),rad(t+90))
        c.close_path(); c.fill(); c.restore()
        if k==0: ln(c,[(x,-13),(x,1)],.7); [circ(c,x,-13,q,.6,W,a,a+80) for q in(3,5.4) for a in(-40,140)]; circ(c,x,-13,1.1)
        elif k==1: ln(c,[(x,-15),(x,1)],.7); fl(c,[(x-1.6,-14.4),(x+1.6,-14.4),(x,-17.4)]); circ(c,x,1.6,1.3); ln(c,[(x,-3),(x-3.6,-6),(x-3.6,-9)],.6); ln(c,[(x,-5.5),(x+3.6,-8),(x+3.6,-11)],.6); circ(c,x-3.6,-9.4,1.0); c.rectangle(x+2.6,-12.4,2,2); c.fill()
        else: ln(c,[(x-3.4,-11.5),(x+3.4,-3.5),(x,0),(x,-15),(x+3.4,-11.5),(x-3.4,-3.5)],.7)
        txt(c,l,x,8.4,4.2,W,.5,F,False)
    c.set_source_rgba(0,0,0,.45); c.rectangle(-w/2,h/2-20,w,20); c.fill()
    for i,l in enumerate(('Audio','Climate','Phone','Apps','Settings')):
        x=-69.6+i*34.8
        if i==0: c.set_source_rgba(.22,.50,1,.85); c.rectangle(x-17.4,h/2-20,34.8,20); c.fill()
        y=h/2-12.6
        if i==0: ln(c,[(x-1.6,y+2),(x-1.6,y-2.6),(x+2,y-3.2),(x+2,y+1.4)],.6); circ(c,x-2.4,y+2,1); circ(c,x+1.2,y+1.4,1)
        elif i==1: ln(c,[(x,y-3),(x,y+1)],.7); circ(c,x,y+2,1.2)
        elif i==2: c.set_source_rgba(*W); c.set_line_width(1.1); c.new_path(); c.arc(x+1.2,y-1.2,3,rad(70),rad(200)); c.stroke()
        elif i==3: [(c.rectangle(x-2.8+a*2.2,y-2.8+b*2.2,1.5,1.5),c.fill()) for a in range(3) for b in range(3)]
        else: circ(c,x,y,1.7,.7); [ln(c,[(x+2.4*cos(a),y+2.4*sin(a)),(x+3.2*cos(a),y+3.2*sin(a))],.8) for a in np.linspace(0,2*pi,8,endpoint=False)]
        txt(c,l,x,h/2-4.6,3.3,W,.5,F,False)
KS=dict(sill=3.4,sync=7.2,gate=6,lightbtns=5.5,lightsw=6,cruise=7,voice=7,wheelL=7,wheelR=7,turn=6,wiper=6,plus=5,minus=5,lock=5,pm=6,plaque=7.5)
def atlas(N=2048):
    s,c=surf(N,N); it=[(n,w,h,f) for n,(w,h,f) in LABELS.items()]; it.sort(key=lambda t:-t[2]*KS.get(t[0],8.4)); x=y=8; row=0; R={}
    for n,w,h,f in it:
        k=KS.get(n,8.4)
        W_,H_=int(math.ceil(w*k)),int(math.ceil(h*k))
        if x+W_+8>N: x=8; y+=row+10; row=0
        c.save(); c.rectangle(x,y,W_,H_); c.clip(); c.translate(x+W_/2,y+H_/2); c.scale(k,k); f(c); c.restore(); R[n]=[x/N,1-(y+H_)/N,(x+W_)/N,1-y/N]; x+=W_+10; row=max(row,H_)
    print('atlas used',y+row,'of',N); a=arr(s).astype(np.float32); al=a[...,3:4]; rgb=np.where(al>0,a[...,:3]*255/np.maximum(al,1),0); 
    # bleed colour into the transparent border so mip levels stay clean
    m=(al[...,0]>8).astype(np.uint8); blur=cv2.GaussianBlur(a[...,:3],(0,0),6); bw=cv2.GaussianBlur(al,(0,0),6); fill=blur*255/np.maximum(bw[...,None],1e-3); rgb=np.where(m[...,None]>0,rgb,np.clip(fill,0,255)); out=np.concatenate([rgb,al],2).clip(0,255).astype(np.uint8); cv2.imwrite(OUT+'ui.webp',out,[cv2.IMWRITE_WEBP_QUALITY,92]); cv2.imwrite(OUT+'_ui.png',out); return R
# ---------------------------------------------------------------- tiling surface maps
def periodic_noise(n,scale,seed): 
    r=np.random.default_rng(seed); f=np.fft.fft2(r.standard_normal((n,n))); k=np.fft.fftfreq(n)*n; K=np.hypot(*np.meshgrid(k,k)); x=np.fft.ifft2(f*np.exp(-((K-scale)/(scale*.35))**2)).real; return x/x.std()
def nmap(h,st): 
    dx=(np.roll(h,-1,1)-np.roll(h,1,1))*st; dy=(np.roll(h,-1,0)-np.roll(h,1,0))*st; n=np.stack([-dx,dy,np.ones_like(h)],-1); n/=np.linalg.norm(n,axis=2)[...,None]; return ((n*.5+.5)*255+.5).clip(0,255).astype(np.uint8)
def save(n,rgb,q=88): cv2.imwrite(OUT+n+'.webp',rgb[...,::-1] if rgb.ndim==3 else rgb,[cv2.IMWRITE_WEBP_QUALITY,q])
def cells(n,count,seed): # periodic worley F2-F1: leather pebbles
    r=np.random.default_rng(seed); p=r.random((count,2))*n; q=np.concatenate([p+np.array([a,b])*n for a in(-1,0,1) for b in(-1,0,1)]); from scipy.spatial import cKDTree; yy,xx=np.mgrid[0:n,0:n]; d,_=cKDTree(q).query(np.stack([yy.ravel(),xx.ravel()],1),k=2); return ((d[:,1]-d[:,0]).reshape(n,n))
def surfaces():
    n=512; F=cells(n,2600,3); g=1-np.exp(-F/2.2); g=g+.18*periodic_noise(n,6,4); save('leather_n',nmap(g,1.15)); lf=1-.10*np.exp(-F/1.6); 
    # perforated: 5 mm staggered pitch on a 48 mm tile
    F2=cells(n,620,8); h=(1-np.exp(-F2/4.5))*.55; yy,xx=np.mgrid[0:n,0:n]; P=n/12.; d=np.full((n,n),1e9)
    for a in range(-1,14):
        for b in range(-1,27): cx=(a+(b%2)*.5)*P; cy=b*P/2; d=np.minimum(d,np.hypot(xx-cx,yy-cy))
    hole=1/(1+np.exp((d-7.0)/1.1)); dim=np.exp(-((d-7)/5.5).clip(0)**2); h=h*(1-hole)-hole*3.2-dim*.7; save('perf_n',nmap(h,1.0)); al=1-.93*hole-.10*dim*(1-hole); save('perf_a',np.repeat((al*255).clip(0,255).astype(np.uint8)[...,None],3,2))
    m=256; save('plastic_n',nmap(1-np.exp(-cells(m,1500,5)/1.6)+.25*periodic_noise(m,30,6),.8)); 
    r=np.random.default_rng(1); s=r.standard_normal((n,n)); from scipy.ndimage import gaussian_filter1d as gf; s=gf(s,46,axis=1,mode='wrap'); s=s/s.std(); s2=gf(r.standard_normal((n,n)),9,axis=1,mode='wrap'); s=s+.4*s2/s2.std(); save('brush_n',nmap(gf(s,.6,axis=0,mode='wrap'),.10)); save('brush_r',np.repeat((168+26*s).clip(60,255).astype(np.uint8)[...,None],3,2))
    c=periodic_noise(m,60,9)+.8*periodic_noise(m,34,10); save('carpet_n',nmap(c,.55)); save('carpet_a',np.repeat((190+22*c).clip(60,255).astype(np.uint8)[...,None],3,2))
    # diamond quilt: 2x2 diamonds per 85 mm tile, stitched valleys, leatherette grain on the pillows
    u=(xx+yy)/n*2; v=(xx-yy)/n*2; du=abs(u-np.round(u)); dv=abs(v-np.round(v)); q=np.minimum(du,dv); pil=np.abs(np.sin(pi*u)*np.sin(pi*v))**.55; hq=pil*30+(1-np.exp(-F/2.2))*.6; al=(.50+.50*np.clip(q/.10,0,1)**.6); dash_=((np.where(du<dv,v,u)*13)%1<.62)&(q<.0105); hq=hq+dash_*1.6; ns=cv2.GaussianBlur(np.tile(hq,(3,3)).astype(np.float32),(0,0),.8)[n:2*n,n:2*n]; save('quilt_n',nmap(ns,.62)); a=np.stack([al*(.80+.0*al)]*3,-1); a[dash_]=1.9*.5; save('quilt_a',(a*255).clip(0,255).astype(np.uint8))
    # one saddle stitch per 10 mm... two per tile
    W_,H_=128,48; yy,xx=np.mgrid[0:H_,0:W_]; a=np.zeros((H_,W_)); hh=np.zeros((H_,W_)); 
    for cx in(32,96): t=(xx-cx)*.10; dd=np.hypot(np.maximum(abs(xx-cx)-15,0),(yy-24-t)); a=np.maximum(a,1/(1+np.exp((dd-9.5)/.9))); hh=np.maximum(hh,np.sqrt(np.clip(1-(dd/11)**2,0,1))*(1+.10*np.sin((xx+yy*1.4)*.9)))
    sh=.62+.38*hh; out=np.dstack([sh*255]*3+[a*255]).clip(0,255).astype(np.uint8); cv2.imwrite(OUT+'stitch.webp',out,[cv2.IMWRITE_WEBP_QUALITY,95])
    d=np.full((m,m),1e9); P=m/8; yy,xx=np.mgrid[0:m,0:m]
    for a_ in range(-1,10):
        for b in range(-1,10): d=np.minimum(d,np.hypot(xx-(a_+(b%2)*.5)*P,yy-b*P))
    save('grille_a',np.repeat(((1-.9/(1+np.exp((d-9)/1.2)))*255).astype(np.uint8)[...,None],3,2))
if __name__=='__main__':
    t,s=dial('tach'),dial('speed'); cv2.imwrite(OUT+'dials.webp',np.concatenate([t,s],1),[cv2.IMWRITE_WEBP_QUALITY,93]); R=atlas(); json.dump(dict(cal=CAL,uv=R),open('/home/claude/mus/dials.json','w')); surfaces(); print(os.popen('ls -la '+OUT).read())
