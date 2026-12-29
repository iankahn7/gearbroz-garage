"""One continuous take of the hero interaction on the real page, drawn picture by picture (30 a second).   python3 scripts/locker/record.py out_dir
The white dot is added for the recording so the hand can be followed. It is not part of the site."""
import math, os, subprocess, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); from rig import Rig
from test_pos import POS
out = sys.argv[1]; os.makedirs(out, exist_ok=True); r = Rig(); n = 0; m = [640, 420]; mark = []
r.ev("(()=>{const d=document.createElement('div');d.id='rec';d.style.cssText='position:fixed;z-index:99;width:22px;height:22px;margin:-11px;border-radius:50%;background:rgba(255,255,255,.85);box-shadow:0 0 0 3px rgba(0,0,0,.35);pointer-events:none';document.body.append(d)})()")
def pic(k=1):
    global n
    for _ in range(k): r.step(1); r.step(1, True); r.ev(f"document.querySelector('#rec').style.cssText+=';left:{m[0]}px;top:{m[1]}px'"); r.pg.screenshot(path=f'{out}/f{n:05d}.jpg', type='jpeg', quality=90, timeout=90000); n += 1
def to(x, y, k, ease=True):
    a = list(m)
    for i in range(1, k + 1): t = i / k; t = t * t * (3 - 2 * t) if ease else t; m[0] = a[0] + (x - a[0]) * t; m[1] = a[1] + (y - a[1]) * t; r.pg.mouse.move(*m); pic()
def tug(leg, side):
    a = r.ev(POS, leg); to(a[0], a[1], 14); r.pg.mouse.down(); r.ev("document.querySelector('#rec').style.transform='scale(.75)'"); mark.append((n, 'lift')); to(a[0] + side * 14, a[1] - 103, 34); pic(24); r.pg.mouse.up(); r.ev("document.querySelector('#rec').style.transform=''"); mark.append((n, 'release')); pic(66)
def spin(dx, k): r.pg.mouse.down(); to(m[0] + dx, m[1], k); r.pg.mouse.up()
pic(20); p = r.ev("(()=>{const v=new GBG.THREE.Vector3(0,1.25,0).applyMatrix4(GBG.locker.group.matrixWorld).project(GBG.camera);return [(v.x*.5+.5)*innerWidth,(-v.y*.5+.5)*innerHeight]})()"); to(*p, 18); r.pg.evaluate("GBG.locker.view||import('/assets/js/locker/view.js')"); r.pg.mouse.down(); r.pg.mouse.up()
r.pg.wait_for_timeout(60)
for _ in range(400):
    if r.phase(): break
    r.pg.wait_for_timeout(50)
pic(4)
for _ in range(400): # the denim is prepared while the camera glides. Waiting for it is real time here, not picture time
    if r.phase() == 'jeans': break
    r.pg.wait_for_timeout(100); pic(1 if r.phase() == 'enter' and _ < 45 else 0)
pic(95); to(1010, 330, 12); spin(-460, 40); pic(20); to(1010, 330, 12); spin(-470, 40); pic(45)
r.pg.keyboard.press('f'); pic(20); mark.append((n, 'zoom'))
b = r.ev("(()=>{const b=document.querySelector('.lk [data-a=detail]').getBoundingClientRect();return [b.x+b.width/2,b.y+b.height/2]})()"); to(*b, 12); r.pg.mouse.down(); r.pg.mouse.up(); pic(50)
pic(34); r.pg.keyboard.press('f'); pic(46); tug([0, -2, 5], 1); to(1010, 330, 12); spin(-470, 26); pic(70); r.pg.keyboard.press('f'); pic(75); tug([1, -2, 5], -1); to(1010, 300, 12); r.pg.mouse.down(); to(640, 300, 9, False); to(1000, 300, 9, False); r.pg.mouse.up(); pic(110)
print(n, mark, r.err, r.log); r.close(); subprocess.run(['ffmpeg', '-loglevel', 'error', '-y', '-framerate', '30', '-i', f'{out}/f%05d.jpg', '-c:v', 'libx264', '-crf', '18', '-pix_fmt', 'yuv420p', '-movflags', '+faststart', f'{out}/locker-demo.mp4'], check=True)
