#!/usr/bin/env python3
"""Run before every push:  python3 scripts/stamp.py
Cloudflare lets browsers keep scripts and styles for four hours. This writes a fingerprint of each file into the pages, so a changed file is
fetched at once and an unchanged one is still reused. It edits the import map in garage.html and the ?v= on script and style tags."""
import glob, hashlib, json, os, re
os.chdir(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
h = lambda p: hashlib.sha256(open(p, 'rb').read()).hexdigest()[:8]
ver = lambda u: f"{u}?v={h('.' + u)}"
p = 'assets/js/site.js'; t = open(p).read(); n = re.sub(r"'(/assets/vendor/[^'?]+\.js)(?:\?v=\w+)?'", lambda q: "'" + ver(q[1]) + "'", t); n = n.replace("/\\.js$/", "/\\.js/")
if n != t: open(p, 'w').write(n)
s = open('garage.html').read(); m = re.search(r'<script type="importmap">(.*?)</script>', s, re.S); I = json.loads(m[1])['imports']
I = {k: ver(v.split('?')[0]) if v.startswith('/assets/vendor/') else v for k, v in I.items() if not k.startswith('/assets/js/')}
for f in sorted(glob.glob('assets/js/**/*.js', recursive=True)): I['/' + f] = ver('/' + f)
s = s[:m.start(1)] + '{"imports":{\n' + ',\n'.join(json.dumps(k) + ':' + json.dumps(v) for k, v in I.items()) + '}}' + s[m.end(1):]; open('garage.html', 'w').write(s)
for f in glob.glob('*.html') + glob.glob('partners/*.html'):
    t = open(f).read(); n = re.sub(r'((?:src|href)=")(/assets/(?:js|css|vendor)/[^"?]+\.(?:js|css))(?:\?v=[^"]*)?"', lambda q: q[1] + (ver(q[2]) if os.path.exists('.' + q[2]) else q[2]) + '"', t)
    if n != t: open(f, 'w').write(n); print('stamped', f)
