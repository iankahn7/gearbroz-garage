import re,subprocess
from build import *
def orig(f): return subprocess.check_output(['git','-C',R,'show',BASE+':'+f],text=True)
def swap_chrome(s,cur=''):
    s=re.sub(r'<header class="site-header">.*?</header>',lambda m:header(cur),s,flags=re.S)
    s=re.sub(r'<footer class="site-footer">.*?</footer>',lambda m:FOOT,s,flags=re.S)
    return s
def film(s,pre=''):
    s=s.replace('<script>window.GB_CONFIG',f'<link rel="stylesheet" href="/assets/css/studio.css?v={V}">\n{pre}<script>window.GB_CONFIG',1)
    s=re.sub(r'<script src="/assets/js/site.js[^"]*" defer></script>',lambda m:f'<script>document.documentElement.classList.add("js")</script>\n{m[0]}\n<script src="/assets/js/studio.js?v={V}" defer></script>',s,count=1)
    return s.replace('<body>','<body class="film">',1).replace('og-share.jpg','og-film.jpg')
def must(s,a,b,n=1):
    assert s.count(a)>=1,('MISSING',a[:90]); return s.replace(a,b)
def hero(h1,lead,ctas,clip,tall,alt,l='',r='',w=1600,h=900):
    nm=(f'<p class="st-name st-name-l" aria-hidden="true">{l}</p>' if l else '')+(f'<p class="st-name st-name-r" aria-hidden="true">{r}</p>' if r else '')
    return f'''<section class="st-hero" id="top">
  <div class="st-film clip" data-clip="{clip}" data-tall="{tall}" data-role="hero">
    <picture><source media="(max-width:760px)" srcset="/assets/film/{tall}.webp"><img src="/assets/film/{clip}.webp" alt="{alt}" width="{w}" height="{h}" fetchpriority="high"></picture>
  </div>
  {nm}
  <div class="st-hero-copy"><div class="st-wide">
    <h1 class="display">{h1}</h1>
    <div class="st-hero-row"><p>{lead}</p><div class="ctas">{ctas}</div></div>
  </div></div>
</section>'''
def pre(a,b): return f'<link rel="preload" as="image" href="/assets/film/{a}.webp" media="(min-width:761px)" fetchpriority="high">\n<link rel="preload" as="image" href="/assets/film/{b}.webp" media="(max-width:760px)" fetchpriority="high">\n'
def ask(k): return f'/portfolio?about={k}#plan'
END='''<section class="st-sec st-end" id="custom"><div class="st-wide"><h2 class="display chrome">{h}</h2><div class="st-end-row"><p>{p}</p><a class="btn btn-primary" href="{u}" data-track="end_growth_plan">{c}</a></div></div></section>'''

def home():
    s=swap_chrome(orig('index.html'),'/'); s=re.sub(r'<link rel="preload" as="image" media="\(max-width:640px\)" href="/assets/img/crew-duo-phone.*?>\n','',s); s=film(s,pre('s-third','hero-tall'))
    H=hero('<span class="chrome">Car content for the generation</span> <span class="chrome">that doesn\'t watch ads.</span>',
      'We film cars the way people want to see them, grow the audience that watches, and build the software that turns interest into inquiries. For dealerships and automotive brands.',
      '<a class="btn btn-primary" href="/portfolio#plan" data-track="hero_growth_plan">Build My Growth Plan</a><a class="btn btn-ghost" href="/portfolio" data-track="hero_explore_work">Explore Our Work</a>',
      's-third','hero-tall','Split screen: a white 2023 Subaru BRZ and a blue 2022 Mustang GT driving at night, filmed from behind with a 360° camera','2023 Subaru BRZ','2022 Ford Mustang GT')
    logos=re.search(r'<section class="trusted".*?</section>',s,re.S).group(0)
    body=f'''<main id="main">
{H}
{logos}
<section class="st-sec st-doors-sec"><div class="st-wide"><h2 class="display chrome">Where do you want to start?</h2></div>
  <div class="st-doors">
    <a href="/portfolio#dealerships" data-track="home_path_dealers"><div class="clip" data-clip="t-pov"><img src="/assets/film/t-pov.webp" alt="" width="810" height="1440" loading="lazy"></div><span><b class="display">Dealerships</b><em>Content that makes local buyers care about the vehicles on your lot, and a plan to turn views into inquiries.</em></span></a>
    <a href="/partners" data-track="home_path_partners"><div class="clip" data-clip="t-night"><img src="/assets/film/t-night.webp" alt="" width="810" height="1440" loading="lazy"></div><span><b class="display">Automotive brands</b><em>Your product filmed on our own Mustang GT and BRZ, and placed inside our 3D garage.</em></span></a>
    <a href="/garage" data-track="enter_garage"><div class="clip" data-clip="garage"><img src="/assets/film/garage.webp" alt="" width="1280" height="640" loading="lazy"></div><span><b class="display">The 3D garage</b><em>Open the doors, start the engines and take them apart, right in your browser.</em></span></a>
  </div></section>
<section class="st-sec day" id="how"><div class="st-wide">
  <div class="st-head"><h2 class="display">One plan, from the first look to the first inquiry.</h2><p>We start with your inventory or product, your market and what you're trying to sell. Then we make content for it, give the interest somewhere to go and report what happened.</p></div>
  <ol class="st-five"><li><b class="display">Discover</b><span>Audit your channels, inventory and market</span></li><li><b class="display">Strategize</b><span>A 90-day plan with clear objectives</span></li><li><b class="display">Create</b><span>POV drives, cold starts, stories, comparisons</span></li><li><b class="display">Convert</b><span>Landing pages, lead capture, interactive 3D</span></li><li><b class="display">Optimize</b><span>Weekly checks, monthly changes</span></li></ol>
  <a class="btn btn-primary" href="/portfolio#growth-plan" data-track="home_plan">See how the plan works</a>
</div></section>
<section class="st-sec st-crew"><div class="st-wide">
  <div class="st-crew-grid"><img src="/assets/img/crew-duo-1200.webp" srcset="/assets/img/crew-duo-720.webp 720w, /assets/img/crew-duo-1200.webp 1200w" sizes="(max-width:860px) 100vw, 46vw" alt="Gear Broz founders Ian and Andre with their Subaru BRZ and Mustang GT at sunset" width="1200" height="1600" loading="lazy">
    <div><h2 class="display chrome">Two brothers. Two different car cultures. One obsession.</h2>
      <dl><div><dt class="display">Ian</dt><dd>Software and growth engineer. Grew a VR music platform's Instagram from 3,000 to 34,600 followers in 2026, in work outside Gear Broz. Drives a 2022 Mustang GT Premium: 5.0L V8, Roush exhaust.</dd></div>
      <div><dt class="display">Andre</dt><dd>Mechanical engineer and Formula SAE alumnus. Drives a 2023 Subaru BRZ: 2.4L flat-four, carbon aero, a build in progress.</dd></div></dl>
      <a class="st-link" href="/portfolio#experience">Our experience</a></div></div>
</div></section>
{END.format(h='What would you like to sell more of?',p="Tell us about your dealership or product. We'll tell you where our creative and engineering would make the biggest difference.",u='/portfolio#plan',c='Request My Growth Plan')}
</main>'''
    s=re.sub(r'<main>.*?</main>',lambda m:body,s,flags=re.S)
    s=s.replace("GEAR BROZ is an automotive creative studio making Gen Z-native car content for brands, filmed on a real Mustang GT and Subaru BRZ. Explore our 3D garage.","GEAR BROZ films cars, grows audiences and builds interactive 3D software for dealerships and automotive brands. See the work and explore our 3D garage.")
    open(R+'index.html','w').write(s)

def strip_prices(s):
    s=s.replace(' From $1,250.','')
    s=re.sub(r'\s*<div class="price">.*?</div><div class="billing">.*?</div>','',s,flags=re.S)
    s=re.sub(r'(<th scope="col"[^>]*>[^<]*)<small>\$?[^<]*</small>',r'\1',s); s=re.sub(r'(<th scope="col"[^>]*>[^<]*)<small>From[^<]*</small>',r'\1',s)
    s=re.sub(r'(<a class="mini-pk"[^>]*>)<span class="hud">([^<]*)</span><b>.*?</b><span>',r'\1<b>\2</b><span>',s,flags=re.S)
    s=re.sub(r'/checkout\?pkg=([a-z-]+)',lambda m:ask('consulting' if m[1] in('strategy-call','audit','blueprint','advisory') else m[1]),s)
    return s
FAQPAY='<details><summary>How do we pay?</summary><p>You get a written proposal with the scope and price first. Once you approve it, you pay by invoice or secure Stripe checkout. Monthly work can be cancelled any time.</p></details>'
def faq(s): return re.sub(r'<details><summary>How do we pay\?</summary>.*?</details>',FAQPAY,s,flags=re.S)

def offers(rows):
    out='<ul class="st-offers">'
    for n,t,f,u,c,rec in rows:
        out+=f'<li{" class=rec" if rec else ""}><h3 class="display">{n}</h3><div><p class="t">{t}</p><p>{f}</p></div><div class="go"><a class="btn {"btn-primary" if rec else "btn-ghost"}" href="{u}" data-track="package_selected">{c}</a></div></li>'.replace('class=rec','class="rec"')
    return out+'</ul>'
def partners():
    o=orig('partners.html'); s=film(swap_chrome(o,'/partners'),pre('s-exterior','t-night'))
    s=strip_prices(faq(s))
    g=lambda rx:re.search(rx,s,re.S).group(0)
    H=hero('<span class="chrome">Your products. Our cars.</span> <span class="chrome">Content engineered to convert.</span>','Short-form films shot on our own Mustang GT and BRZ, plus clickable placement for your product inside our 3D garage. For parts, accessory, car care and automotive tech brands.',
      f'<a class="btn btn-primary" href="{ask("launch-pack")}" data-track="hero_growth_plan">Build My Growth Plan</a><a class="btn btn-ghost" href="#packages">See What You Get</a>','s-exterior','t-night','A blue Mustang GT and a white Subaru BRZ parked under gas station lights at night')
    logos=g(r'<section class="trusted trusted-inline".*?</section>').replace(' trusted-inline','')
    gp=g(r'<section id="garage" class="gp-sec">.*?</section>\s*<script>.*?</script>')
    gp=re.sub(r'<span class="hud">Interactive garage placement</span>','',gp); gp=re.sub(r'<div class="gchips">.*?</div>','<ul class="list"><li>Product displays on the garage floor and wall</li><li>Hotspots on our cars</li><li>Direct links and discount codes</li><li>Measured clicks</li></ul>',gp,flags=re.S)
    gp=gp.replace('aria-label="Open demo product: ','aria-label="Demo ').replace('<em>Demo</em>','<em>Demo</em> ').replace('<section id="garage" class="gp-sec">','<section id="garage" class="gp-sec st-sec">').replace('class="wrap"','class="st-wide"')
    cmp=g(r'<div class="cmp-wrap">.*?</table></div>').replace('<div class="cmp-wrap">','<div class="cmp-wrap" tabindex="0" role="region" aria-label="Package comparison">'); fq=g(r'<div class="faq">.*?</details></div>')
    rows=[('Creative Pilot','Test your product with car content.','Three videos, delivered within 14 days of your product arriving, with one revision each. Garage placement can be added.','/partners/creative-test','See the details',0),
      ('Growth Accelerator','Test angles. Find what converts.','Six videos, 90 days in the 3D garage, a strategy consultation and an engagement summary.','/partners/launch-pack','See the details',1),
      ('Brand Growth Partner','A content engine, every month.','Ten videos a month, ongoing premium garage placement, a monthly strategy call and monthly click reports.','/partners/monthly','See the details',0),
      ('Growth Division','A dedicated creative and growth team.','Custom production, branded showroom installs, negotiable category exclusivity and advanced reporting.',ask('division'),'Discuss your campaign',0),
      ('Garage only','Your product in the 3D garage, no videos needed.','Displays, car hotspots, branded installs and direct links.',ask('garage-partnership'),'Ask about placement',0)]
    body=f'''<main id="main">
{H}
{logos}
<section class="st-sec" id="services"><div class="st-wide">
  <div class="st-head"><h2 class="display chrome">Three ways we move your product.</h2><p>We film it on a car people stop scrolling for, give it a permanent place to be found, and plan what to test next.</p></div>
  <div class="st-three">
    <figure><div class="clip" data-clip="t-mustang-chase"><img src="/assets/film/t-mustang-chase.webp" alt="Mustang GT from behind on an empty road at night" width="810" height="1440" loading="lazy"></div><figcaption><h3 class="display">Short-form films</h3><p>Filmed and edited on our cars, ready for your own channels. Paid ad use can be licensed.</p></figcaption></figure>
    <figure><a class="clip still" href="#garage" aria-label="See garage placement"><img src="/assets/img/garage-placement-preview-900.webp" alt="Product displays inside the Gear Broz 3D garage" width="900" height="563" loading="lazy"></a><figcaption><h3 class="display">Garage placement</h3><p>Your product, clickable, inside a 3D garage people explore. It keeps working after the video posts.</p></figcaption></figure>
    <figure><div class="clip" data-clip="t-night"><img src="/assets/film/t-night.webp" alt="Mustang GT and BRZ at a gas station at night" width="810" height="1440" loading="lazy"></div><figcaption><h3 class="display">Growth strategy</h3><p>Hooks, testing and conversion planning from Ian, who grew a VR music platform's Instagram from 3,000 to 34,600 followers. <a href="/portfolio#experience">Read how we report that</a>.</p></figcaption></figure>
  </div>
  <p class="st-fine st-today">Gear Broz today: 400+ Instagram followers, 39,000 views in 30 days (Instagram Insights, Dec 6, 2026), 80.5% US audience. We're new, so you're buying finished creative for your own channels, not our reach.</p>
</div></section>
{gp}
<section class="st-sec day" id="packages"><div class="st-wide">
  <div class="st-head"><h2 class="display">Pick a starting point.</h2><p>Each one has a clear scope. You get a written proposal with the price before anything is booked.</p></div>
  {offers(rows)}
</div></section>
<section class="st-sec" id="compare"><div class="st-wide"><div class="st-head"><h2 class="display chrome">Side by side.</h2></div>{cmp}
  <p class="note">Paid ad usage and exclusivity are licensed separately. <a href="/terms">Terms</a></p></div></section>
<section class="st-sec st-answers"><div class="st-wide"><h2 class="display chrome">Quick answers.</h2>{fq}</div></section>
{END.format(h='Put your product on our builds.',p='Tell us what you sell and who should be buying it. We reply with a plan and a written proposal.',u=ask('launch-pack'),c='Build My Growth Plan')}
</main>'''
    s=re.sub(r'<main>.*?</main>',lambda m:body,s,flags=re.S)
    open(R+'partners.html','w').write(s)
def packages():
    for f,k,n in (('creative-test','creative-test','Creative Pilot'),('launch-pack','launch-pack','Growth Accelerator'),('monthly','monthly','Brand Growth Partner')):
        s=film(swap_chrome(orig(f'partners/{f}.html'),'/partners')).replace('<body class="film">','<body class="film flat">'); s=re.sub(r'(%s) · \$[\d,]+(/mo)? \|'%n,r'\1 |',s)
        s=re.sub(r'<a class="btn btn-ghost btn-block" style="margin-top:10px" href="mailto:[^"]*Invoice.*?</a>','',s,flags=re.S)
        s=re.sub(r'<div class="mbar"><div>.*?</div>',f'<div class="mbar"><div><b>{n}</b><span>Written proposal first</span></div>',s,flags=re.S)
        s=strip_prices(s); s=faq(s)
        s=re.sub(r'(<aside class="buybox"><span class="hud">[^<]*</span>)',r'\1<p style="margin:12px 0 0">Tell us about your product. You get a written proposal with the scope and price before anything is booked.</p>',s)
        s=re.sub(r'<p class="fine">.*?</p></aside>','</aside>',s,flags=re.S)
        s=s.replace('Billed $4,000 every month, starting on the day you subscribe','Billed monthly, starting on the day you subscribe')
        s=s.replace('so the price you see covers organic use only','so your proposal always says which use it covers')
        open(R+f'partners/{f}.html','w').write(s)
def consulting():
    s=film(swap_chrome(orig('consulting.html'),'/consulting')).replace('<body class="film">','<body class="film flat">')
    U=ask('consulting')
    rows=[('Strategy call','60 minutes with Ian on your content, ads or funnel.','We review your social accounts and landing page beforehand. You leave with a prioritized, written action list.',U,'Ask about a call',0),
      ('Audit','A full review of your content, ads and landing pages.','Hooks, ad creative, landing page and checkout, in a written report with fixes ranked by impact and a 45-minute walkthrough.',U,'Request an audit',1),
      ('Blueprint','A complete acquisition plan your team can run.','Everything in the audit, a 90-day content and creative testing plan, funnel and landing page plan, automation plan and two strategy calls.',U,'Request a blueprint',0),
      ('Advisory','Monthly support for teams running their own content.','Strategy calls, creative and campaign reviews, conversion recommendations and async support between calls.',U,'Ask about advisory',0)]
    body=f'''<main id="main">
<section class="st-sec st-top"><div class="st-wide st-ian">
  <div><h1 class="display chrome">Better content. Better ads. More customers.</h1>
    <p>For automotive companies that need stronger organic content, sharper ad creative, better landing pages or a more effective way to win customers. You work directly with Ian, a software and growth engineer.</p>
    <div class="ctas"><a class="btn btn-primary" href="{U}" data-track="hero_growth_plan">Build My Growth Plan</a><a class="btn btn-ghost" href="#offers">See the options</a></div></div>
  <img src="/assets/img/ian-mustang.webp" alt="Ian leaning on his blue Mustang GT at sunset" width="960" height="1200" fetchpriority="high">
</div></section>
<section class="st-sec day" id="offers"><div class="st-wide">
  <div class="st-head"><h2 class="display">Pick your depth.</h2><p>Tell us what you need. We reply with a written proposal, scope and price included.</p></div>
  {offers(rows)}
</div></section>
<section class="st-sec"><div class="st-wide">
  <div class="st-head"><h2 class="display chrome">When teams call us.</h2></div>
  <dl class="st-when"><div id="grow-your-audience"><dt class="display">Posts get views but no followers</dt><dd>Or no views at all. We look at the hook, the format and what each post gives people a reason to come back for.</dd></div>
  <div id="more-inquiries"><dt class="display">Views don't turn into inquiries</dt><dd>We follow the link the way a customer does, then build the page or form that should have been behind it.</dd></div>
  <div id="quote-tools"><dt class="display">You answer the same questions all day</dt><dd>A guided quote or request form collects the vehicle, the photos and the details before your team picks up the phone.</dd></div>
  <div id="virtual-showroom"><dt class="display">The car they want isn't on the floor</dt><dd>We can propose one model shoppers explore in 3D, with one clear way to ask about it. <a href="/garage">Our own garage</a> shows how it works today.</dd></div></dl>
</div></section>
<section class="st-sec st-exp-sec"><div class="st-wide"><p class="st-from display"><span>3,000</span> <span class="chrome">to 34,600</span></p>
  <div class="st-exp"><div class="st-exp-num"><p>Instagram followers on a VR music platform's account between February and December 2026, with about 3 million views a month. Also Ian's work: 1.4 million views in 30 days for his music brand WATERJON, and 764,000 views and 23,300 sends on one Gym Rave promo video.</p>
  <p class="st-fine" style="margin-top:16px">Founder-reported results from accounts Ian worked on outside Gear Broz. Past results don't guarantee future performance.</p></div></div></div></section>
{END.format(h="Tell us what isn't working.",p="Bring your account, your ads and your funnel. We'll tell you what we would fix first.",u=U,c='Build My Growth Plan')}
</main>'''
    s=re.sub(r'<main>.*?</main>',lambda m:body,s,flags=re.S)
    open(R+'consulting.html','w').write(s)
def rest():
    for f in ('shop.html','academy.html','terms.html','404.html','checkout.html','garage-sponsors.html'):
        o=orig(f)
        if '<header class="site-header">' in o: open(R+f,'w').write(swap_chrome(o.replace('Billed $4,000 every month, starting on the day you subscribe.','Billed monthly at the price in your approved proposal, starting on the day you subscribe.'),'')); None
        else: print('no header',f)
portfolio(); home(); partners(); packages(); consulting(); rest()
p=R+'assets/js/site.js'; s=orig('assets/js/site.js'); s=must(s,'a[href*="/consulting"]\')','a[href*="/consulting"],a[href*="/portfolio"]\')'); open(p,'w').write(s)
print('site built')
