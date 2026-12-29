import re,glob,io
R='/home/claude/gearbroz-garage/'
main=open('/home/claude/pf/main.html').read().replace('<!--FORM-->',open('/home/claude/pf/form.html').read())
import subprocess
BASE='b9961ec'  # the live site these pages were rebuilt from
old=subprocess.check_output(['git','-C',R,'show',BASE+':portfolio.html'],text=True)
V='0'  # scripts/stamp.py writes the real fingerprints
def head(title,desc,extra='',page='/portfolio'):
    h=old[:old.index('<body>')]
    h=re.sub(r'<title>.*?</title>',f'<title>{title}</title>',h)
    h=re.sub(r'(<meta property="og:title" content=")[^"]*',r'\g<1>'+title,h)
    h=re.sub(r'(<meta (?:name="description"|property="og:description") content=")[^"]*',r'\g<1>'+desc,h)
    h=h.replace('og-share.jpg','og-film.jpg')
    h=h.replace('<script>window.GB_CONFIG',f'<link rel="stylesheet" href="/assets/css/studio.css?v={V}">\n{extra}<script>window.GB_CONFIG')
    h=re.sub(r'<script src="/assets/js/site.js[^"]*" defer></script>',lambda m:f'<script>document.documentElement.classList.add("js")</script>\n{m[0]}\n<script src="/assets/js/studio.js?v={V}" defer></script>',h)
    return h
def header(cur='',plan='/portfolio#plan'):
    L=[('/partners','Work with us',''),('/portfolio','Our work',''),('/consulting','Consulting',''),('/garage','The garage',' class="garage-link"')]
    a=''.join(f'<a href="{h}"{c}{" aria-current=page" if h==cur else ""}>{t}</a>'.replace('aria-current=page','aria-current="page"') for h,t,c in L); b=''.join(f'<a href="{h}">{t}</a>' for h,t,c in L)
    cta=f'<a class="btn btn-primary" href="{plan}" data-track="nav_growth_plan">Build my growth plan</a>'
    return f'''<header class="site-header"><div class="wrap">
  <a class="logo" href="/"><img src="/assets/img/gb-logo.png" alt="" width="41" height="24"><span class="chrome">GEAR BROZ</span></a>
  <nav class="nav" aria-label="Main">
    {a}
    {cta}
  </nav>
  <details class="menu"><summary>Menu</summary><div class="menu-panel">
    {b}
    {cta}</div></details>
</div></header>'''
FOOT='''<footer class="site-footer"><div class="wrap">
  <div class="foot-grid">
    <div><a class="logo" href="/" style="margin-bottom:10px"><img src="/assets/img/gb-logo.png" alt="" width="41" height="24"><span class="chrome">GEAR BROZ</span></a>
      <p>Automotive film, growth and technology studio. Albuquerque, NM.</p><a href="mailto:gearbrozofficial@gmail.com">gearbrozofficial@gmail.com</a></div>
    <div><h2>Work with us</h2><a href="/portfolio#dealerships">Dealerships</a><a href="/partners">Automotive brands</a><a href="/consulting">Growth consulting</a><a href="/portfolio#plan">Build my growth plan</a></div>
    <div><h2>Studio</h2><a href="/portfolio">Our work</a><a href="/garage">The garage</a><a href="/shop">Gear we use</a><a href="/academy">Academy</a></div>
    <div><h2>More</h2><a href="https://www.instagram.com/gearbrozofficial/" rel="noopener" target="_blank">Instagram</a><a href="/terms">Service terms</a>
      <a href="mailto:gearbrozofficial@gmail.com?subject=Product%20partnership%20inquiry" data-track="product_partnership_inquiry">Product partnerships</a></div>
  </div>
  <div class="foot-bottom"><span>© 2026 GEAR BROZ. Independent studio.</span><span>Two brothers. Two builds. No finish line.</span></div>
</div></footer>'''
PRE='<link rel="preload" as="image" href="/assets/film/hero-wide.webp" media="(min-width:761px)" fetchpriority="high">\n<link rel="preload" as="image" href="/assets/film/hero-tall.webp" media="(max-width:760px)" fetchpriority="high">\n'
def portfolio():
    t='Our work | GEAR BROZ automotive film, growth and technology'
    ds='POV films, organic growth strategy and interactive 3D software for dealerships and automotive brands. See the work and request a growth plan.'
    s=head(t,ds,PRE)+'<body class="film">\n'+header('/portfolio','#plan')+'\n'+main+FOOT+'\n<div class="st-bar" data-bar><a class="btn btn-primary" href="#plan" data-track="bar_growth_plan">Build My Growth Plan</a></div>\n</body>\n</html>\n'
    open(R+'portfolio.html','w').write(s)
if __name__=='__main__': portfolio(); print('built')
