"""Drives the garage the way a visitor would: real mouse, touch and keyboard events, stepped time.
Needs the local rig in /home/claude/ign (gi.py) and garage-capture.html. python3 scripts/ignition/test_ui.py [desktop|phone]"""
import sys, time; sys.path.insert(0, '/home/claude/ign'); from gi import *
n = bad = 0
def ok(c, m):
    global n, bad; n += 1
    if not c: bad += 1; print('FAIL', m, flush=True)
def st(r, i='mustang'): return r.J("const I=GBG.ign,e=I.E.%s,c=(e.id==='brz'?GBG.brz:GBG.mus)?.car;return {s:e.state,rpm:e.rpm,kind:e.kind,cool:e.coolant,cap:e.cap,ready:e.ready,plate:e.plate,held:e.held,ign:c?.S.ign,srpm:c?.S.rpm,cam:I.camera,path:!!I.path,count:I.V.count,ctx:I.A.ctx?.state,level:I.A.level(),loops:I.A.voices[e.id]?.loops.length||0,shots:I.A.voices[e.id]?.shots.size||0,ui:document.querySelector('.ig').className,mode:GBG.mus?.explorer?.mode}" % i)
def box(r, q): b = r.pg.locator(q).bounding_box(); return b['x'] + b['width'] / 2, b['y'] + b['height'] / 2, b
def desktop():
    r = Rig(1280, 720); pg = r.pg; J = r.J; J("GBG.ign.A.volume('master',.5)")
    x, y, b = box(r, '.ig-btn'); ok(abs(b['width'] - 112) < 2, 'round button size'); pg.mouse.move(x, y); pg.mouse.down(); ok(pg.locator('.ig-btn.down').count() == 1, 'the cap goes down'); pg.mouse.up(); r.pg.wait_for_timeout(1200); r.run(.3); s = st(r); ok(s['s'] == 'key', 'ignition on first: ' + s['s']); ok(s['ign'] == 'on', 'dash wakes: ' + str(s['ign'])); r.run(.6); s = st(r); ok(s['s'] == 'crank' and s['rpm'] > 100, 'cranks ' + s['s']); r.run(4); r.pg.wait_for_timeout(500); s = st(r); ok(s['s'] == 'run' and s['kind'] == 'cold', 'cold start runs'); ok(s['ign'] == 'run' and abs(s['srpm'] - s['rpm']) < 60, 'cabin agrees'); ok(s['ctx'] == 'running' and s['level'] > .002, f"sound is playing {s['level']:.4f}"); ok(pg.locator('.ig-btn b').inner_text().upper() == 'STOP', 'button says stop'); r.pg.wait_for_timeout(3000); r.run(.2); s = st(r); ok(s['loops'] >= 18, f"the full set of sounds joins in, loops {s['loops']}")
    # pedal
    x, y, b = box(r, '.ig-rev'); pg.mouse.move(b['x'] + b['width'] * .85, y); pg.mouse.down(); r.run(1.2); s = st(r); ok(s['plate'] > .9, f"pedal down {s['plate']:.2f}"); ok(s['rpm'] > 1900 and s['rpm'] < s['cap'] + 250, f"cold rev held at {s['rpm']:.0f}"); ok('held to' in pg.locator('.ig-temp small').inner_text().lower(), 'says it is held'); pg.mouse.move(b['x'] + b['width'] * .1, y); r.run(.4); ok(st(r)['plate'] < .4, 'sliding back eases the pedal'); pg.mouse.up(); r.run(.3); ok(st(r)['plate'] < .02, 'letting go lets go')
    pg.click('.ig-temp small button'); r.run(2.5); s = st(r); ok(s['ready'], 'warm-up skipped'); ok(s['rpm'] < 800, f"warm idle {s['rpm']:.0f}")
    pg.mouse.click(640, 120); pg.keyboard.down(' '); r.run(1.2); s = st(r); ok(s['rpm'] > 3800 and s['rpm'] < 4600, f"space bar revs to {s['rpm']:.0f}"); pg.keyboard.up(' '); r.run(3); ok(st(r)['rpm'] < 800, 'falls back')
    # weather
    c0 = st(r)['cool']; pg.click('.ig-row.on [data-p=wx]'); pg.click('.ig-pop [data-wx="85"]'); r.run(2); s = st(r); ok(abs(s['cool'] - c0) < 4, 'weather does not touch the engine'); ok('85°F' in pg.locator('.ig-row.on [data-p=wx]').inner_text(), '85°F shown'); r.run(14); ok(st(r)['count'] < 40, f"summer air shows no plume {st(r)['count']}"); pg.click('.ig-pop [data-u=C]'); r.run(.1); ok('29°C' in pg.locator('.ig-row.on [data-p=wx]').inner_text(), 'Celsius ' + pg.locator('.ig-row.on [data-p=wx]').inner_text()); pg.click('.ig-pop [data-u=F]'); pg.click('.ig-pop [data-wx="15"]'); r.run(2); ok(st(r)['count'] > 20, 'winter plume is back')
    # volume
    pg.click('.ig-row.on [data-p=vol]'); J("const i=document.querySelector('.ig-pop [data-v=exhaust]');i.value=.3;i.dispatchEvent(new Event('input',{bubbles:true}))"); ok(abs(J("return GBG.ign.A.vol.exhaust") - .3) < .01, 'exhaust volume'); pg.click('.ig-pop [data-a=mute]'); ok(J("return GBG.ign.A.muted"), 'mute'); pg.click('.ig-pop [data-a=mute]'); J("GBG.ign.A.volume('exhaust',1)")
    # cameras
    pg.click('.ig-row.on [data-p=cam]')
    for k, far in (('rear34', 5), ('rear', 5), ('tip', 1.6), ('ground', 3)):
        pg.click(f'.ig-pop [data-cam={k}]'); r.pg.wait_for_timeout(300); r.run(2.2); d = J("const p=GBG.camera.position,t=GBG.controls.target;return [p.x,p.y,p.z,p.distanceTo(t)]"); ok(d[0] < -2.4 and d[3] < far + 1.2, f'{k} camera at {[round(v, 2) for v in d]}'); ok(not st(r)['path'], k + ' arrives')
    pg.click('.ig-pop [data-cam=orbit]'); r.pg.wait_for_timeout(300); r.run(.5); pg.mouse.move(500, 300); pg.mouse.down(); pg.mouse.move(560, 310, steps=4); pg.mouse.up(); r.run(.2); ok(not st(r)['path'] and st(r)['cam'] == 'free', 'a drag takes the camera at once')
    # stop, warm restart
    pg.click('.ig-btn'); r.run(1.2); s = st(r); ok(s['s'] == 'off' and s['ign'] == 'off', 'stops'); r.run(9); s = st(r); ok(s['count'] < 25, f"plume fades after shutdown {s['count']}"); ok(s['loops'] == 0, 'no loops left running'); pg.click('.ig-btn'); r.pg.wait_for_timeout(300); r.run(5); s = st(r); ok(s['kind'] == 'warm' and s['rpm'] < 800, 'warm restart')
    # replay cold
    pg.click('.ig-row.on [data-a=cold]')
    for _ in range(14): r.run(.35); r.pg.wait_for_timeout(90)
    r.run(4); s = st(r); ok(s['kind'] == 'cold' and s['s'] == 'run' and s['cool'] < 25, f"cold replay {s['kind']} {s['cool']:.0f}")
    # over the engine with it running
    J("GBG.ign.go('bay')"); 
    for _ in range(40):
        r.run(.3); r.pg.wait_for_timeout(120)
        if st(r)['mode'] == 'bay': break
    r.run(1.5); s = st(r); ok(s['mode'] == 'bay' and s['s'] == 'run', f"hood open, engine running ({s['mode']}, {s['s']})"); k = [abs(v) for v in J("const U=GBG.mus.explorer.hood.mats.U.uShk.value,o=[];for(let i=0;i<30;i++){__q.step(16.67,1,false);o.push(U.x)}return o")]; ok(max(k) > 1e-4, 'the engine rocks on its mounts'); ok(pg.locator('.ig').is_visible() and J("return +getComputedStyle(document.querySelector('.ig')).opacity") > .5, 'controls stay over the bay')
    r.page('/home/claude/ign/a/t_bay.jpg'); J("GBG.ign.go('seat')")
    for _ in range(80):
        r.run(.3); r.pg.wait_for_timeout(80)
        if st(r)['mode'] == 'seat': break
    r.run(1); s = st(r); ok(s['mode'] == 'seat', 'driver seat ' + str(s['mode'])); r.page('/home/claude/ign/a/t_seat.jpg'); J("GBG.mus.car.do('stop')"); r.run(1.5); ok(st(r)['s'] == 'off', 'the button in the car stops it'); J("GBG.mus.car.do('startSeq')"); r.run(8); s = st(r); ok(s['s'] == 'run' and s['ign'] == 'run', 'the button in the car starts it'); g = J("return GBG.mus.car.S.rpm"); ok(abs(g - s['rpm']) < 60, 'cluster shows the same speed'); J("GBG.mus.explorer.exit()")
    for _ in range(60):
        r.run(.3); r.pg.wait_for_timeout(60)
        if st(r)['mode'] == 'orbit': break
    ok(st(r)['mode'] == 'orbit', 'out again')
    # other car
    pg.click('#select [data-mode=brz]'); r.run(1.5); ok(st(r)['s'] == 'off', 'leaving the Mustang shuts it down'); 
    for _ in range(14): r.run(.4); r.pg.wait_for_timeout(150)
    pg.click('.ig-btn'); r.pg.wait_for_timeout(1500); r.run(7); s = st(r, 'brz'); ok(s['s'] == 'run' and s['rpm'] > 1500 and s['ign'] == 'run', f"BRZ cold idle {s['rpm']:.0f} {s['ign']}"); ok(s['level'] > .001, 'BRZ is heard'); ok(st(r)['loops'] == 0, 'Mustang is silent')
    # watch cold start
    pg.click('.ig-row.on [data-p=cam]'); pg.click('.ig-pop [data-a=watch]')
    for _ in range(30): r.run(.2); r.pg.wait_for_timeout(80)
    s = st(r, 'brz'); ok(s['cam'] == 'watch' and s['s'] in ('flare', 'run', 'crank') and s['cool'] < 10, f"watch cold start {s['cam']} {s['s']} {s['cool']:.0f}"); x0 = J("return GBG.camera.position.z"); r.run(6); ok(abs(J("return GBG.camera.position.z") - x0) > .4, 'camera drifts round')
    pg.mouse.move(420, 300); pg.mouse.down(); pg.mouse.move(470, 300, steps=3); pg.mouse.up(); ok(not st(r, 'brz')['path'], 'and gives way to a drag')
    # many starts leave nothing behind
    for _ in range(8): J("GBG.ign.E.brz.stop()"); r.run(1.1); J("GBG.ign.E.brz.start({skipKey:true})"); r.run(1.6); r.pg.wait_for_timeout(120)
    s = st(r, 'brz'); r.pg.wait_for_timeout(3000); s = st(r, 'brz'); ok(s['loops'] < 45 and s['shots'] < 8, f"after 8 restarts: loops {s['loops']}, one-shots {s['shots']}"); ok(s['count'] <= 760, 'puffs are pooled')
    # nothing plays from a hidden tab
    J("Object.defineProperty(document,'hidden',{value:true,configurable:true});document.dispatchEvent(new Event('visibilitychange'))"); r.pg.wait_for_timeout(400); ok(st(r)['ctx'] == 'suspended', 'silent when hidden'); J("Object.defineProperty(document,'hidden',{value:false,configurable:true});document.dispatchEvent(new Event('visibilitychange'))"); r.pg.wait_for_timeout(400); ok(st(r)['ctx'] == 'running', 'back when shown')
    battle(r); J("document.querySelector('#select [data-mode=mustang]').click()"); 
    for _ in range(12): r.run(.4); r.pg.wait_for_timeout(100)
    J("GBG.ign.E.mustang.start({skipKey:true})"); r.run(3); J("document.querySelector('#mechBtn').click()"); r.run(.4); r.pg.wait_for_timeout(500); r.run(.4); ok(st(r)['s'] == 'off', 'the transform switches the engine off first')
    r.close(); return r
def battle(r):
    J, pg = r.J, r.pg; pg.click('#select [data-mode=both]')
    for _ in range(14): r.run(.4); r.pg.wait_for_timeout(150)
    pg.click('.eb-open button'); r.run(2.4); ok(J("return GBG.ign.camera") == 'battle', 'battle view'); pg.click('[data-b=start]'); [r.pg.wait_for_timeout(300) for _ in range(30) if st(r)['s'] == 'off' or st(r, 'brz')['s'] == 'off']; r.run(6); a, b = st(r), st(r, 'brz'); ok(a['s'] == b['s'] == 'run', f"both run {a['s']} {b['s']}"); J("GBG.ign.E.mustang.warmUp();GBG.ign.E.brz.warmUp()"); r.run(3)
    x, y, q = box(r, '[data-car=mustang] .ig-rev'); pg.mouse.move(q['x'] + q['width'] * .85, y); pg.mouse.down(); r.run(1.2); a, b = st(r), st(r, 'brz'); ok(a['rpm'] > 3800 and b['rpm'] < 900, f"only the Mustang revs {a['rpm']:.0f} {b['rpm']:.0f}"); pg.mouse.up(); r.run(3); x, y, q = box(r, '[data-b=rev]'); pg.mouse.move(x, y); pg.mouse.down(); r.run(1.3); a, b = st(r), st(r, 'brz'); ok(a['rpm'] > 3800 and b['rpm'] > 5500, f"rev both {a['rpm']:.0f} {b['rpm']:.0f}"); pg.mouse.up(); r.run(3)
    pg.click('[data-l=brz]'); r.run(.1); ok(J("return GBG.ign.A.solo") == 'brz', 'listen to one'); pg.click('[data-l=""]'); 
    if pg.locator('.eb-fold').is_visible(): pg.click('.eb-fold')
    pg.click('.vote [data-v=mustang]'); ok('no totals' in pg.locator('.eb-m p').inner_text(), 'no invented totals'); ok(pg.locator('[data-g="0"]').is_disabled(), 'natural loudness waits for recordings')
    pg.click('[data-car=brz] .ig-btn'); r.run(1.5); ok(st(r, 'brz')['s'] == 'off' and st(r)['s'] == 'run', 'each stops on its own'); r.page('/home/claude/ign/a/t_battle.jpg')
    pg.click('[data-x=clean]'); w, h = r.w, r.h; pg.mouse.move(w * .8, h * .6); pg.mouse.down(); r.pg.wait_for_timeout(200); r.run(.8); ok(st(r)['rpm'] > 1500, 'clean view: hold the right half to rev the Mustang'); pg.mouse.up(); r.pg.wait_for_timeout(500); pg.mouse.dblclick(w * .5, h * .5); ok(J("return document.querySelector('.eb-clean').hidden"), 'double tap brings the controls back'); pg.click('[data-x=out]'); r.run(2.5); ok(st(r)['s'] == 'off', 'leaving stops both')
def phone():
    # a true mobile page: there the browser takes a finger away from the page unless the pad says it wants to keep it
    r = Rig(390, 844); c = r.b.new_context(viewport=dict(width=390, height=844), has_touch=True, is_mobile=True); r.pg.close(); pg = r.pg = c.new_page(); pg.set_default_timeout(90000); pg.on('pageerror', lambda e: r.er.append(str(e)[:300])); pg.route('**/*', route); pg.goto('http://dev.local/garage-capture.html?internal=1'); pg.wait_for_function("!document.getElementById('loader')&&window.GBG"); pg.evaluate("window.__manual=true"); pg.wait_for_function("GBG.mus&&GBG.ign"); r.car('mustang'); pg.set_default_timeout(9000); J = r.J; x, y, b = box(r, '.ig-btn'); ok(b['width'] >= 80, 'thumb-size button'); ok(b['x'] + b['width'] <= 390 and b['y'] > 422, 'lower right corner'); pg.click('.ig-btn'); [r.pg.wait_for_timeout(300) for _ in range(30) if st(r)['s'] == 'off']; r.run(5.5); s = st(r); ok(s['s'] == 'run', 'starts on a phone ' + s['s'])
    cd = pg.context.new_cdp_session(pg); x, y, b = box(r, '.ig-rev'); ok(b['height'] >= 50, 'rev pad height'); T = lambda t, px=None: cd.send('Input.dispatchTouchEvent', dict(type=t, touchPoints=[] if px is None else [dict(x=px, y=y)])); T('touchStart', b['x'] + b['width'] * .8); r.run(1); s = st(r); ok(s['plate'] > .8, f"touch and hold {s['plate']:.2f}"); T('touchMove', b['x'] + b['width'] * .15); r.run(.4); s = st(r)['plate']; ok(.05 < s < .5, f'slide to ease off, still held {s:.2f}'); T('touchEnd'); r.run(.4); ok(st(r)['plate'] < .03, 'lift to let go'); ok(J("return document.documentElement.scrollWidth<=innerWidth"), 'nothing sticks out sideways'); battle(r); r.close(); return r
which = sys.argv[1:] or ['desktop', 'phone']; errs = []
for w in which: errs += dict(desktop=desktop, phone=phone)[w]().er
ok(not errs, f'page errors: {errs[:4]}'); print(f'{n - bad} of {n} checks passed'); sys.exit(1 if bad else 0)
