"""Printed markings for the BRZ cabin, drawn as vectors into one atlas. Each key matches a label() call; sizes come from the model."""
import cairocffi as cairo, numpy as np, json, math, cv2
from math import pi,sin,cos,radians as rad
W=(.86,.87,.89,1); RED=(.95,.10,.05,1); FN='Inter'
def face(c,b=True,fam=FN): c.select_font_face(fam,cairo.FONT_SLANT_NORMAL,cairo.FONT_WEIGHT_BOLD if b else cairo.FONT_WEIGHT_NORMAL)
def txt(c,s,x,y,size,col=W,al=.5,b=True,sx=1.,rot=0,fam=FN):
    c.save(); face(c,b,fam); c.set_font_size(size); c.set_source_rgba(*col); w=c.text_extents(s)[4]; cap=c.text_extents('H')[3]; c.translate(x,y); c.rotate(rad(rot)); c.scale(sx,1); c.move_to(-w*al,cap/2); c.show_text(s); c.restore()
def fit(c,s,x,y,w,size,**k):
    face(c,k.get('b',True)); c.set_font_size(size); e=c.text_extents(s)[4]; txt(c,s,x,y,size,sx=min(1,w/e),**k)
def L(c,P,w,col=W,close=False,cap=1):
    c.set_source_rgba(*col); c.set_line_width(w); c.set_line_cap(cairo.LINE_CAP_ROUND if cap else cairo.LINE_CAP_BUTT); c.set_line_join(cairo.LINE_JOIN_ROUND); c.new_path(); [c.line_to(*p) for p in P]; c.close_path() if close else None; c.stroke()
def F(c,P,col=W): c.set_source_rgba(*col); c.new_path(); [c.line_to(*p) for p in P]; c.close_path(); c.fill()
def C(c,x,y,r,w=0,col=W,a0=0,a1=2*pi):
    c.set_source_rgba(*col); c.new_path(); c.arc(x,y,r,a0,a1); 
    if w: c.set_line_width(w); c.set_line_cap(cairo.LINE_CAP_ROUND); c.stroke()
    else: c.fill()
def RR(c,x,y,w,h,r,lw=0,col=W):
    c.new_path(); c.arc(x+w-r,y+r,r,-pi/2,0); c.arc(x+w-r,y+h-r,r,0,pi/2); c.arc(x+r,y+h-r,r,pi/2,pi); c.arc(x+r,y+r,r,pi,1.5*pi); c.close_path(); c.set_source_rgba(*col); (c.set_line_width(lw),c.stroke()) if lw else c.fill()
# ---- icons. (cx,cy,s) = centre and height
def car_rear(c,x,y,s,col=W): # skidding car seen from behind
    F(c,[(x-.34*s,y-.02*s),(x-.24*s,y-.34*s),(x+.24*s,y-.34*s),(x+.34*s,y-.02*s),(x+.38*s,y+.02*s),(x+.38*s,y+.22*s),(x-.38*s,y+.22*s),(x-.38*s,y+.02*s)],col); c.save(); c.set_operator(cairo.OPERATOR_CLEAR); F(c,[(x-.22*s,y-.05*s),(x-.17*s,y-.25*s),(x+.17*s,y-.25*s),(x+.22*s,y-.05*s)]); C(c,x-.24*s,y+.09*s,.05*s); C(c,x+.24*s,y+.09*s,.05*s); c.restore(); [RR(c,x+q*.27*s-.05*s,y+.20*s,.10*s,.10*s,.02*s,0,col) for q in(-1,1)]
def skid(c,x,y,s,off=None,col=W):
    car_rear(c,x,y-.16*s,s*.78,col)
    for q in(-1,1): P=[(x+q*.16*s+.055*s*sin(t*1.0),y+.14*s+.030*s*t) for t in np.linspace(0,7,20)]; L(c,P,.055*s,col)
    if off: txt(c,off,x,y+.53*s,.26*s,col)
def triangle(c,x,y,s,col=RED): L(c,[(x,y-.46*s),(x+.52*s,y+.42*s),(x-.52*s,y+.42*s)],.075*s,col,True); L(c,[(x,y-.18*s),(x+.27*s,y+.27*s),(x-.27*s,y+.27*s)],.060*s,col,True)
def windshield(c,x,y,s,kind=0,col=W):
    w=.09*s
    if kind==0: P=[(x-.62*s,y-.30*s)]+[(x-.62*s+1.24*s*t,y-.30*s-.20*s*sin(pi*t)) for t in np.linspace(0,1,14)]+[(x+.44*s,y+.40*s)]+[(x+.44*s-.88*s*t,y+.40*s-.10*s*sin(pi*t)) for t in np.linspace(0,1,10)]; L(c,P,w,col,True)
    else: RR(c,x-.58*s,y-.44*s,1.16*s,.84*s,.08*s,w,col)
    for q in(-1,0,1): P=[(x+q*.24*s+.055*s*sin(t*5.2),y+.22*s-.44*s*t) for t in np.linspace(0,1,14)]; L(c,P,w*.8,col); F(c,[(x+q*.24*s-.10*s,y-.16*s),(x+q*.24*s-.02*s,y-.34*s),(x+q*.24*s+.08*s,y-.18*s)],col)
def car_side(c,x,y,s,col=W,trunk=False,lw=.07):
    P=[(-.72,.16),(-.72,-.02),(-.60,-.08),(-.36,-.11),(-.14,-.30),(.18,-.30),(.42,-.10),(.70,-.04),(.74,.16)]; L(c,[(x+a*s,y+b*s) for a,b in P],lw*s,col,True); [C(c,x+a*s,y+.17*s,.11*s,0,col) for a in(-.42,.44)]
    if trunk: L(c,[(x-.40*s,y-.13*s),(x-.66*s,y-.40*s)],lw*s*1.1,col)
def recirc(c,x,y,s): car_side(c,x,y,s*.92); L(c,[(x-.10*s+.20*s*cos(t),y+.03*s+.10*s*sin(t)) for t in np.linspace(-2.6,2.0,16)],.055*s); F(c,[(x-.34*s,y-.02*s),(x-.20*s,y-.12*s),(x-.18*s,y+.04*s)])
def phone(c,x,y,s,down,col=W):
    c.save(); c.translate(x,y); c.rotate(rad(0 if down else -42)); L(c,[(.42*s*cos(t),.10*s-.30*s*sin(t)) for t in np.linspace(.35,pi-.35,14)],.13*s,col,cap=0); [RR(c,q*.40*s-.11*s,.00*s-.02*s,.22*s,.17*s,.03*s,0,col) for q in(-1,1)]; c.restore()
def speaker(c,x,y,s,sign): F(c,[(x-.44*s,y-.13*s),(x-.26*s,y-.13*s),(x-.06*s,y-.32*s),(x-.06*s,y+.32*s),(x-.26*s,y+.13*s),(x-.44*s,y+.13*s)]); L(c,[(x+.10*s,y),(x+.46*s,y)],.10*s,cap=0); L(c,[(x+.28*s,y-.18*s),(x+.28*s,y+.18*s)],.10*s,cap=0) if sign>0 else None
def chev(c,x,y,s,a): 
    r=rad(a); R=lambda p,q:(x+p*cos(r)-q*sin(r),y+p*sin(r)+q*cos(r)); L(c,[R(-.30*s,.16*s),R(0,-.16*s),R(.30*s,.16*s)],.11*s)
def lamp(c,x,y,s,kind,col=W): # low / parking / high
    if kind=='low' or kind=='high': 
        c.set_source_rgba(*col); c.new_path(); c.arc(x+.02*s,y,.34*s,-pi/2,pi/2); c.line_to(x+.02*s,y-.34*s); c.set_line_width(.09*s); c.stroke()
        for q in(-.24,-.08,.08,.24): L(c,[(x-.16*s,y+q*s),(x-.52*s,y+q*s+(.10*s if kind=='low' else 0))],.075*s,col)
    if kind=='park':
        for q in(-1,1):
            c.set_source_rgba(*col); c.new_path(); (c.arc(x+q*.14*s,y,.22*s,-pi/2,pi/2) if q>0 else c.arc(x+q*.14*s,y,.22*s,pi/2,1.5*pi)); c.close_path(); c.set_line_width(.08*s); c.stroke(); [L(c,[(x+q*(.44)*s,y+a*.15*s),(x+q*.64*s,y+a*.24*s)],.07*s,col) for a in(-1,0,1)]
def sun(c,x,y,s,col=W): C(c,x,y,.17*s,.08*s,col); [L(c,[(x+.29*s*cos(t),y+.29*s*sin(t)),(x+.42*s*cos(t),y+.42*s*sin(t))],.08*s,col) for t in np.linspace(0,2*pi,8,endpoint=False)]
def wiper(c,x,y,s,col=W): 
    P=[(x-.55*s,y-.02*s)]+[(x-.55*s+1.10*s*t,y-.05*s-.24*s*sin(pi*t)) for t in np.linspace(0,1,12)]+[(x+.36*s,y+.36*s),(x-.36*s,y+.36*s)]; L(c,P,.075*s,col,True); L(c,[(x,y+.36*s),(x-.26*s,y-.02*s)],.075*s,col)
def washer(c,x,y,s,col=W): wiper(c,x,y+.10*s,s*.9,col); [C(c,x+a*s,y+b*s,.045*s,0,col) for a,b in((-.26,-.36),(-.12,-.42),(0,-.44),(.12,-.42),(.26,-.36))]
def lock(c,x,y,s,open_=False,col=W): RR(c,x-.24*s,y-.02*s,.48*s,.40*s,.05*s,0,col); c.set_source_rgba(*col); c.set_line_width(.085*s); c.new_path(); X=x+(.26*s if open_ else 0); c.arc(X,y-.12*s,.16*s,pi,2*pi); c.line_to(X+.16*s,y-.0*s); c.move_to(X-.16*s,y-.12*s); c.line_to(X-.16*s,y-(.05*s if open_ else 0)); c.stroke()
def cruise_i(c,x,y,s,col=W): C(c,x,y,.36*s,.08*s,col,rad(130),rad(410)); [L(c,[(x+.26*s*cos(t),y+.26*s*sin(t)),(x+.34*s*cos(t),y+.34*s*sin(t))],.05*s,col) for t in np.radians((150,190,230,270,310,350,390))]; L(c,[(x,y+.02*s),(x+.16*s,y-.16*s)],.08*s,col); L(c,[(x-.52*s,y-.40*s),(x-.34*s,y-.22*s)],.08*s,col)
def seat(c,x,y,s,col=W): F(c,[(x-.10*s,y-.42*s),(x+.08*s,y-.46*s),(x+.02*s,y+.10*s),(x+.40*s,y+.14*s),(x+.40*s,y+.32*s),(x-.14*s,y+.32*s)],col); [L(c,[(x+.16*s+q*.13*s+.03*s*sin(t*6),y-.02*s-.26*s*t) for t in np.linspace(0,1,10)],.05*s,col) for q in(0,1)]
def flag(c,x,y,s,col=W): 
    n=3; q=.12*s
    for i in range(4):
        for j in range(3):
            if (i+j)%2==0: F(c,[(x+i*q,y+j*q-i*.03*s),(x+(i+1)*q,y+j*q-(i+1)*.03*s),(x+(i+1)*q,y+(j+1)*q-(i+1)*.03*s),(x+i*q,y+(j+1)*q-i*.03*s)],col)
    L(c,[(x,y-.02*s),(x-.05*s,y+.62*s)],.05*s,col)
def tri(c,x,y,s,a,col=W): r=rad(a); R=lambda p,q:(x+p*cos(r)-q*sin(r),y+p*sin(r)+q*cos(r)); F(c,[R(-.30*s,.22*s),R(0,-.26*s),R(.30*s,.22*s)],col)
def window(c,x,y,s,col=W): L(c,[(x-.40*s,y+.32*s),(x-.40*s,y-.10*s),(x-.18*s,y-.36*s),(x+.42*s,y-.36*s),(x+.42*s,y+.32*s)],.08*s,col,True); L(c,[(x-.30*s,y+.26*s),(x+.32*s,y-.28*s)],.08*s,col); L(c,[(x-.26*s,y-.24*s),(x+.32*s,y+.26*s)],.08*s,col)
def dots(c,w,h,col=W):
    for i in range(6): k=.10+.10*i; RR(c,w*.5-w*k*.62,h*(.90-.155*i)-h*.055,w*k*1.24,h*.11,w*k*.3,0,col)
D={}
def key(n): 
    def r(f): D[n]=f; return f
    return r
for k,s in dict(hk_phone='PHONE',hk_apps='APPS',hk_radio='RADIO',u_auto='AUTO',u_onoff='ON/OFF',l_mode='MODE',l_sync='SYNC',sos='SOS').items(): D[k]=lambda c,w,h,s=s:fit(c,s,w/2,h*(.62 if s in('MODE','SYNC') else .5),w*.92,h*(.42 if len(s)>3 else .62) if s not in('MODE','SYNC') else h*.36,col=(.10,.10,.11,1) if s in('MODE','SYNC') else W)
DK=(.10,.10,.11,1)
D['volume']=lambda c,w,h:(fit(c,'VOLUME',w/2,h*.28,w*.95,h*.44),speaker(c,w*.16,h*.74,h*.44,0),fit(c,'PUSH',w*.62,h*.74,w*.5,h*.34,b=False))
D['tune']=lambda c,w,h:(fit(c,'TUNE',w/2,h*.28,w*.95,h*.44),fit(c,'HOLD: SOUND',w*.5,h*.74,w*.92,h*.32,b=False))
D['hk_home']=lambda c,w,h:(L(c,[(w*.5-h*.38,h*.50),(w*.5,h*.16),(w*.5+h*.38,h*.50)],h*.08),L(c,[(w*.5-h*.26,h*.46),(w*.5-h*.26,h*.84),(w*.5+h*.26,h*.84),(w*.5+h*.26,h*.46)],h*.08))
def seek(c,w,h,d): x=w/2; q=h*.30; [F(c,[(x+d*(o-.5)*q*1.5,h*.5-q),(x+d*(o+.5)*q*1.5,h*.5),(x+d*(o-.5)*q*1.5,h*.5+q)]) for o in(-.45,.55)]; L(c,[(x+d*q*1.75,h*.5-q),(x+d*q*1.75,h*.5+q)],h*.09,cap=0)
D['hk_seekup']=lambda c,w,h:seek(c,w,h,1); D['hk_seekdn']=lambda c,w,h:seek(c,w,h,-1)
D['nfc']=lambda c,w,h:(RR(c,w*.12,h*.12,w*.76,h*.76,w*.12,w*.07),txt(c,'N',w/2,h/2,h*.5))
D['hazard']=lambda c,w,h:triangle(c,w/2,h/2,h*.92)
D['u_ac']=lambda c,w,h:fit(c,'A/C',w*.55,h*.5,w*.4,h*.42); D['u_maxac']=lambda c,w,h:(fit(c,'MAX',w*.42,h*.54,w*.3,h*.27),fit(c,'A/C',w*.70,h*.5,w*.32,h*.42))
D['l_defrost']=lambda c,w,h:windshield(c,w/2,h*.62,h*.52,0,DK); D['l_reardef']=lambda c,w,h:(windshield(c,w*.33,h*.62,h*.40,1,DK),RR(c,w*.66,h*.46,w*.22,h*.30,h*.06,h*.05,DK)); 
def rc(c,w,h): global W; o=W; W=DK; 
def _rec(c,w,h): car_side(c,w/2,h*.62,h*.62,DK,lw=.08); L(c,[(w/2-.06*h+.13*h*cos(t),h*.63+.07*h*sin(t)) for t in np.linspace(-2.6,2.0,16)],.045*h,DK); F(c,[(w/2-.24*h,h*.60),(w/2-.13*h,h*.52),(w/2-.12*h,h*.65)],DK)
D['l_recirc']=_rec
D['start']=lambda c,w,h:[fit(c,s,w/2,h*y,w*.72,h*.125,col=(.95,.32,.20,1)) for s,y in(('ENGINE',.30),('START',.50),('STOP',.70))]
D['trip']=lambda c,w,h:[fit(c,s,w/2,h*y,w*.8,h*.30) for s,y in(('TRIP',.28),('RESET',.72))]
D['dimdots']=dots; 
def _dim(c,w,h): C(c,w*.42,h*.62,h*.34,h*.09,W,pi,2*pi); L(c,[(w*.42,h*.60),(w*.56,h*.34)],h*.09); sun(c,w*.80,h*.62,h*.55)
D['dimicon']=_dim
D['trunk']=lambda c,w,h:car_side(c,w/2,h*.60,h*1.15,trunk=True); D['hood']=lambda c,w,h:(car_side(c,w*.5,h*.62,h*.95),L(c,[(w*.72,h*.50),(w*.60,h*.16)],h*.08))
D['outlet12']=lambda c,w,h:fit(c,'12V 120W',w/2,h/2,w*.95,h*.62)
D['tpms']=lambda c,w,h:(C(c,w/2,h*.40,h*.24,h*.07,W,rad(130),rad(410)),L(c,[(w*.30,h*.62),(w*.70,h*.62)],h*.07),txt(c,'!',w/2,h*.40,h*.30),txt(c,'SET',w/2,h*.85,h*.20))
D['srs']=lambda c,w,h:[fit(c,s,w/2,h*y,w*.9,h*.40,col=(.09,.09,.095,1)) for s,y in(('SRS',.28),('AIRBAG',.74))]
D['padL']=lambda c,w,h:(speaker(c,w/2,h*.15,h*.155,1),speaker(c,w/2,h*.85,h*.155,-1),chev(c,w*.14,h/2,h*.16,-90),chev(c,w*.86,h/2,h*.16,90))
D['padR']=lambda c,w,h:(chev(c,w/2,h*.14,h*.16,0),chev(c,w/2,h*.86,h*.16,180),chev(c,w*.14,h/2,h*.16,-90),chev(c,w*.86,h/2,h*.16,90),C(c,w/2,h/2,h*.022))
D['pk_source']=lambda c,w,h:fit(c,'Source',w/2,h/2,w*.98,h*.46,rot=-48,b=False); D['pk_answer']=lambda c,w,h:phone(c,w/2,h/2,h*.92,False); D['pk_end']=lambda c,w,h:phone(c,w/2,h/2,h*.92,True)
D['pk_return']=lambda c,w,h:(L(c,[(w*.30,h*.36),(w*.60,h*.36)]+[(w*.60+h*.20*sin(t),h*.56-h*.20*cos(t)) for t in np.linspace(0,pi,10)]+[(w*.42,h*.76)],h*.09),F(c,[(w*.14,h*.36),(w*.34,h*.16),(w*.34,h*.56)]))
D['pk_voice']=lambda c,w,h:(L(c,[(w*.62,h*.14),(w*.52,h*.36),(w*.60,h*.46),(w*.52,h*.52),(w*.62,h*.62),(w*.60,h*.80),(w*.76,h*.84)],h*.08),[C(c,w*.46,h*.52,h*r,h*.065,W,rad(150),rad(210)) for r in(.16,.30,.44)])
def lightst(c,w,h): lamp(c,w*.44,h*.17,h*.30,'low'); lamp(c,w*.44,h*.45,h*.30,'park'); fit(c,'AUTO',w*.44,h*.70,w*.24,h*.17); fit(c,'OFF',w*.44,h*.92,w*.16,h*.15); sun(c,w*.70,h*.45,h*.40); lamp(c,w*.14,h*.20,h*.28,'high'); tri(c,w*.12,h*.56,h*.22,-90); tri(c,w*.19,h*.56,h*.22,90); L(c,[(w*.565,h*.08),(w*.565,h*.95)],h*.035)
D['lightst']=lightst
def wiperst(c,w,h): fit(c,'MIST',w*.16,h*.14,w*.20,h*.15); fit(c,'OFF',w*.16,h*.34,w*.16,h*.15); [L(c,[(w*.09,h*(.50+q*.05)),(w*.23,h*(.50+q*.05))],h*.03) for q in(0,1,2)]; fit(c,'LO',w*.16,h*.74,w*.13,h*.15); fit(c,'HI',w*.16,h*.92,w*.10,h*.15); wiper(c,w*.44,h*.46,h*.44); F(c,[(w*.62,h*.18),(w*.62,h*.84),(w*.66,h*.84)]); washer(c,w*.84,h*.48,h*.46)
D['wiperst']=wiperst
def cruise(c,w,h): fit(c,'CANCEL',w*.16,h*.5,h*.7,h*.17,rot=-90); fit(c,'+ RES',w*.47,h*.22,w*.32,h*.25); tri(c,w*.70,h*.22,h*.30,0); cruise_i(c,w*.52,h*.52,h*.27); tri(c,w*.70,h*.52,h*.24,-90); fit(c,'− SET',w*.47,h*.80,w*.32,h*.25); tri(c,w*.70,h*.80,h*.30,180); fit(c,'ON-OFF',w*.945,h*.5,h*.8,h*.16,rot=90)
D['cruise']=cruise
def pattern(c,w,h):
    K=(.07,.07,.075,1); x=[w*q for q in(.20,.40,.60,.80)]; yt,yb=h*.36,h*.64; [L(c,[(q,yt),(q,yb)],h*.035,K) for q in x[1:]]; L(c,[(x[0],yt),(x[0],h*.5),(x[3],h*.5)],h*.035,K); [txt(c,s,a,b,h*.19,K) for s,a,b in(('1',x[1],h*.24),('3',x[2],h*.24),('5',x[3],h*.24),('2',x[1],h*.77),('4',x[2],h*.77),('6',x[3],h*.77))]; C(c,x[0],h*.24,h*.115,h*.03,K); txt(c,'R',x[0],h*.24,h*.17,K)
D['pattern']=pattern
D['m_vscoff']=lambda c,w,h:skid(c,w/2,h*.40,h*.72,'OFF',DK)
def track(c,w,h): skid(c,w*.40,h*.27,h*.48,'OFF',DK); fit(c,'TRACK',w*.46,h*.80,w*.62,h*.20,col=DK); flag(c,w*.72,h*.44,h*.38,DK)
D['m_track']=track
D['heat']=lambda c,w,h:(txt(c,'HI',w/2,h*.13,h*.20),seat(c,w/2,h*.49,h*.40),txt(c,'LO',w/2,h*.88,h*.20))
def auxusb(c,w,h): fit(c,'AUX',w*.20,h*.5,w*.2,h*.62); L(c,[(w*.52,h*.5),(w*.72,h*.5)],h*.09); C(c,w*.52,h*.5,h*.14); F(c,[(w*.72,h*.30),(w*.78,h*.5),(w*.72,h*.70)]); L(c,[(w*.58,h*.5),(w*.62,h*.22),(w*.67,h*.22)],h*.07); L(c,[(w*.60,h*.5),(w*.64,h*.78),(w*.68,h*.78)],h*.07); fit(c,'2.1A',w*.90,h*.5,w*.18,h*.55)
D['auxusb']=auxusb; D['locktab']=lambda c,w,h:lock(c,w/2,h/2,h*.9)
def mlr(c,w,h): txt(c,'L',w*.17,h*.20,h*.13); txt(c,'R',w*.83,h*.20,h*.13)
D['mirrorlr']=mlr
D['doorlock']=lambda c,w,h:(lock(c,w*.25,h*.5,h*.86),lock(c,w*.74,h*.5,h*.86,True),L(c,[(w*.5,h*.15),(w*.5,h*.85)],h*.06))
D['winauto']=lambda c,w,h:fit(c,'AUTO',w/2,h/2,w*.9,h*.55); D['winlock']=lambda c,w,h:window(c,w/2,h/2,h*.95)
D['mapl']=lambda c,w,h:sun(c,w/2,h/2,h*.95,(.3,.3,.3,1)); D['info']=lambda c,w,h:(C(c,w/2,h/2,h*.42,h*.09),txt(c,'i',w/2,h/2,h*.55))
D['doorsw']=lambda c,w,h:[fit(c,s,w*x,h/2,w*.2,h*.72) for s,x in(('OFF',.17),('DOOR',.5),('ON',.83))]
D['airbag']=lambda c,w,h:(fit(c,'PASS AIR BAG',w*.27,h*.5,w*.45,h*.42),fit(c,'OFF',w*.66,h*.5,w*.14,h*.42,col=(.95,.55,.10,1)),fit(c,'ON',w*.86,h*.5,w*.12,h*.42,col=(.35,.36,.38,1)))
D['matbrz']=lambda c,w,h:fit(c,'BRZ',w/2,h/2,w*.96,h*.86,col=(.55,.56,.58,1))
def build(labels,out,size=2048):
    """labels: {key:(w,h)} in metres -> atlas png, uv dict (u0,v0,u1,v1) with v up"""
    items=[]; 
    for k,(w,h) in labels.items(): d=9000 if max(w,h)<.03 else (6500 if max(w,h)<.075 else 3600); items.append((k,max(24,int(w*d)),max(20,int(h*d))))
    items.sort(key=lambda t:-t[2]); x=y=8; row=0; pos={}
    for k,w,h in items:
        if x+w+8>size: x=8; y+=row+10; row=0
        pos[k]=(x,y,w,h); x+=w+10; row=max(row,h)
    H=1; 
    while H<y+row+8: H*=2
    s=cairo.ImageSurface(cairo.FORMAT_ARGB32,size,H); c=cairo.Context(s)
    for k,(x,y,w,h) in pos.items():
        c.save(); c.rectangle(x-3,y-3,w+6,h+6); c.clip(); c.push_group(); c.translate(x,y)
        if k in D: D[k](c,w,h)
        else: print('no artwork for',k)
        c.pop_group_to_source(); c.paint(); c.restore()
    a=np.frombuffer(s.get_data(),np.uint8).reshape(H,size,4).astype(np.float32); al=a[...,3:]; rgb=np.where(al>0,a[...,:3]*255/np.maximum(al,1),0)
    # bleed colour outwards so mipmaps do not darken edges
    m=(al[...,0]>8).astype(np.uint8); b=rgb.astype(np.uint8); 
    for _ in range(6): d=cv2.dilate(b,np.ones((3,3))); b=np.where(m[...,None]>0,b,d); m=cv2.dilate(m,np.ones((3,3)))
    im=np.dstack([b,a[...,3].astype(np.uint8)]); cv2.imwrite(out,im); print('atlas',size,H,len(pos)); return {k:[x/size,1-(y+h)/H,(x+w)/size,1-y/H] for k,(x,y,w,h) in pos.items()}
def suede():
    S=512; rng=np.random.default_rng(2); from scipy.ndimage import gaussian_filter as G; n=G(rng.normal(size=(S,S)),1.0,mode='wrap')*1.4+G(rng.normal(size=(S,S)),14,mode='wrap')*6; base=.78+.10*n; base=np.clip(base,.45,1); out=np.repeat((base*200)[...,None],3,2)
    P=8; st=S/P
    for i in range(P):
        for j in range(P):
            for ox,oy in((0,0),(.5,.5)): cv2.circle(out,(int((i+ox+.25)*st*16),int((j+oy+.25)*st*16)),int(4.6*16),(255,255,255),-1,cv2.LINE_AA,4)
    m=(out>250).all(2)[...,None]; a=np.where(m,255,out*.42).astype(np.uint8); cv2.imwrite('/tmp/suede_a.png',a)
if __name__=='__main__': suede()
