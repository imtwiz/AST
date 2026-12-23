"""Builds the Unique Custom Upholstery site (public/ucu) — uniquecustomupholstery.net."""
import os, json, re, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import ucu_es
OUT = os.path.join(os.path.dirname(__file__), '..', 'public', 'ucu')
SITE = 'https://uniquecustomupholstery.net'
PHONE, TEL = '727-916-1620', '+17279161620'
IG = 'https://www.instagram.com/uniquecustomupholstery/'
# Instagram posts from the shop's account: (code, kind)
# Ranked most-liked first; upholstery work only (non-upholstery posts screened out). Format: code:p|r
POSTS = [(l.split(':')[0], 'reel' if l.strip().endswith(':r') else 'p') for l in open(os.path.join(os.path.dirname(__file__), 'ucu_posts.txt')) if l.strip()]
PER = 18
# Intro video clips: drop .mp4 files in public/ucu/video/ and list them here (played in order, looping)
INTRO = [f for f in sorted(os.listdir(os.path.join(OUT, 'video'))) if f.endswith('.mp4')] if os.path.isdir(os.path.join(OUT, 'video')) else []

# Real job clips for the front page: drop .mp4 files (vertical, under ~20 MB) in public/ucu/work/ and rebuild; the first three
# replace the Instagram embeds with autoplaying video. A same-named .jpg is used as the poster.
CLIPS = [f for f in sorted(os.listdir(os.path.join(OUT, 'work'))) if f.endswith('.mp4')][:3] if os.path.isdir(os.path.join(OUT, 'work')) else []

FONTS = '<link rel="preconnect" href="https://fonts.googleapis.com"><link rel="preconnect" href="https://fonts.gstatic.com" crossorigin><link href="https://fonts.googleapis.com/css2?family=Cormorant+Garamond:ital,wght@0,500;0,600;1,500&family=Manrope:wght@400;500;600&display=swap" rel="stylesheet">'
ICON = "data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 32 32'%3E%3Crect width='32' height='32' fill='%230a141e'/%3E%3Cpath d='M16 4 28 16 16 28 4 16Z' fill='none' stroke='%23c9a96e' stroke-width='1.6' stroke-dasharray='2.6 2'/%3E%3C/svg%3E"
LD = {"@context":"https://schema.org","@type":"LocalBusiness","@id":SITE+"/#biz","name":"Unique Custom Upholstery","url":SITE+"/","telephone":"+1-727-916-1620",
      "description":"Luxury custom marine upholstery, automotive interiors, CNC sewing, quilting and embroidery in Tarpon Springs, Florida.",
      "address":{"@type":"PostalAddress","addressLocality":"Tarpon Springs","addressRegion":"FL","postalCode":"34689","addressCountry":"US"},
      "areaServed":["Tarpon Springs","Tampa Bay","Pinellas County","Pasco County","Florida"],"sameAs":[IG]}
MARK = '<svg class="mk" viewBox="0 0 42 42" aria-hidden="true"><path d="M21 2 40 21 21 40 2 21Z" fill="none" stroke="#c9a96e" stroke-width="1.2"/><path d="M21 9 33 21 21 33 9 21Z" fill="none" stroke="#c9a96e" stroke-width="1.2" stroke-dasharray="2.4 2"/><circle cx="21" cy="21" r="2.2" fill="#c9a96e"/></svg>'

def quilt(id_, opacity=1):
    """Dark tufted diamond leather, drawn (no photo)."""
    return f'''<svg class="bg" viewBox="0 0 1600 1000" preserveAspectRatio="xMidYMid slice" aria-hidden="true" style="opacity:{opacity}"><defs>
<radialGradient id="{id_}p" cx="42%" cy="36%" r="72%"><stop offset="0" stop-color="#22394d"/><stop offset=".6" stop-color="#132636"/><stop offset="1" stop-color="#0a141e"/></radialGradient>
<pattern id="{id_}" width="140" height="140" patternUnits="userSpaceOnUse"><rect width="140" height="140" fill="#0a141e"/><path d="M70 3 137 70 70 137 3 70Z" fill="url(#{id_}p)"/>
<path d="M0 0 140 140M140 0 0 140" stroke="#050b11" stroke-width="5"/><path d="M0 0 140 140M140 0 0 140" stroke="#c9a96e" stroke-width="1.3" stroke-dasharray="6 6" opacity=".55"/>
<circle cx="70" cy="0" r="4.5" fill="#04090e"/><circle cx="0" cy="70" r="4.5" fill="#04090e"/><circle cx="140" cy="70" r="4.5" fill="#04090e"/><circle cx="70" cy="140" r="4.5" fill="#04090e"/></pattern></defs>
<rect width="1600" height="1000" fill="url(#{id_})"/><path class="stitch" d="M700 1000 1600 100" stroke="#e2c99a" stroke-width="2.4" fill="none"/></svg>'''

def head(title, desc, path, extra=''):
    return f'''<!DOCTYPE html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>{title}</title><meta name="description" content="{desc}"><link rel="canonical" href="{SITE}{path}">%%ALT%%
<meta property="og:title" content="{title}"><meta property="og:description" content="{desc}"><meta property="og:type" content="website"><meta property="og:url" content="{SITE}{path}">
{FONTS}<link rel="stylesheet" href="/site.css?v=3"><link rel="icon" href="{ICON}">
<script type="application/ld+json">{json.dumps(LD)}</script>{extra}</head><body>'''

def nav(cur):
    items = [('/', 'Home'), ('/portfolio/', 'Portfolio'), ('/contact/', 'Pricing & contact')]
    links = ''.join(f'<a href="{h}"{" aria-current=page" if h == cur else ""}>{t}</a>' for h, t in items)
    return f'''<header class="top" id="top"><div class="wrap"><a class="brand" href="/">{MARK}<span><b>Unique Custom Upholstery</b><small>Marine · Automotive · Tarpon Springs</small></span></a>
<nav class="menu" aria-label="Main">{links}%%LANG%%<a class="ph" href="tel:{TEL}">{PHONE}</a></nav></div></header>'''

FOOT = f'''<footer><div class="wrap"><div><a class="brand" href="/" style="margin-bottom:18px">{MARK}<span><b>Unique Custom Upholstery</b><small>Tarpon Springs, Florida</small></span></a>
<p style="max-width:40ch;margin-top:18px">Custom marine upholstery, automotive interiors, CNC sewing, quilting and embroidery.</p></div>
<div><h4>Visit</h4><a href="/portfolio/">Portfolio</a><a href="/contact/">Pricing & contact</a><a href="{IG}" rel="noopener">Instagram</a></div>
<div><h4>Call or text</h4><a href="tel:{TEL}">{PHONE}</a><span>Tarpon Springs, FL 34689</span></div>
<div class="legal"><span>© <span class="yr">2026</span> Unique Custom Upholstery</span><span>uniquecustomupholstery.net</span></div></div></footer>
<script>document.querySelectorAll('.yr').forEach(e=>e.textContent=new Date().getFullYear());const t=document.getElementById('top');const f=()=>t.classList.toggle('solid',scrollY>40);addEventListener('scroll',f,{{passive:true}});f();</script><script defer src="/motion.js?v=2"></script>'''

def embed(code, kind):
    u = f'https://www.instagram.com/{kind}/{code}/'
    return f'<blockquote class="instagram-media" data-kind="{kind}" data-instgrm-permalink="{u}" data-instgrm-version="14"><a class="ph-card" href="{u}" rel="noopener">View on Instagram</a></blockquote>'
EMBED_JS = '<script async src="https://www.instagram.com/embed.js"></script>'

def save(rel, html):
    p = os.path.join(OUT, rel); os.makedirs(os.path.dirname(p), exist_ok=True); open(p, 'w').write(html)
def write(rel, html):
    """Writes the English page and, for real pages, its Spanish twin under /es/."""
    if not rel.endswith('index.html'):
        return save(rel, html.replace('%%ALT%%', '').replace('%%LANG%%', '<a class="lang" href="/es/" hreflang="es" lang="es">Español</a>'))
    path = '/' + rel[:-10]
    alt = f'<link rel="alternate" hreflang="en" href="{SITE}{path}"><link rel="alternate" hreflang="es" href="{SITE}/es{path}"><link rel="alternate" hreflang="x-default" href="{SITE}{path}">'
    save(rel, html.replace('%%ALT%%', alt).replace('%%LANG%%', f'<a class="lang" href="/es{path}" hreflang="es" lang="es">Español</a>'))
    es = ucu_es.page(html.replace('%%ALT%%', '').replace('%%LANG%%', '<a class="lang" data-en>English</a>'))
    es = es.replace(f'<link rel="canonical" href="{SITE}{path}">', f'<link rel="canonical" href="{SITE}/es{path}">' + alt).replace(f'property="og:url" content="{SITE}{path}"', f'property="og:url" content="{SITE}/es{path}"')
    save('es/' + rel, es.replace('<a class="lang" data-en>', f'<a class="lang" href="{path}" hreflang="en" lang="en">'))

# ---------- home ----------
vid = ''
if INTRO:
    vid = f'<video id="intro" muted playsinline autoplay preload="auto" poster="" aria-hidden="true"><source src="/video/{INTRO[0]}" type="video/mp4"></video>'
# Stitch-pattern films are rendered samples (tools/ucu_film/leather.c), not photos of customer jobs.
def film(name, small='', cls=''):
    return f'<video data-film="/film/{name}.mp4"' + (f' data-small="/film/{small}.mp4"' if small else '') + (f' class="{cls}"' if cls else '') + f' poster="/film/{name}.jpg" muted loop playsinline preload="none" aria-hidden="true" tabindex="-1"></video>'
SW = [('Diamond', 'diamond'), ('Honeycomb', 'honeycomb'), ('Channel', 'channel'), ('Double diamond', 'double-diamond')]
sw = ''.join(f'<figure>{film(f)}<figcaption>{n}</figcaption></figure>' for n, f in SW)
REELS = [p for p in POSTS if p[1] == 'reel'][:3]
def clip(f):
    j = f[:-4] + '.jpg'; po = f' poster="/work/{j}"' if os.path.exists(os.path.join(OUT, 'work', j)) else ''
    return f'<div class="reel"><video data-film="/work/{f}"{po} muted loop playsinline preload="none" aria-label="Recent work from the shop"></video></div>'
reels = ''.join(map(clip, CLIPS)) if CLIPS else ''.join(f'<div class="reel">{embed(c, k)}</div>' for c, k in REELS)
# Real Google reviews, short excerpts copied word for word (checked 2026-12-22). Links go to the reviewer's own post where Google gives one,
# otherwise to the page showing it. Leave out reviews by family.
PLACE = 'ChIJJYVC1JuNwogRQGSNn-wdv8s'
G_ALL = 'https://www.google.com/maps/place/Unique+Custom+Upholstery/@28.1671585,-82.7666868,17z/data=!4m8!3m7!1s0x88c28d9bd4428525:0xcbbf1dec9f8d6440!8m2!3d28.1671585!4d-82.7666868!9m1!1b1!16s%2Fg%2F11s5zgm21s'
BOATWORK = 'https://boatwork.co/pro/unique-custom-upholstery/'
def gpost(uid): return f'https://www.google.com/maps/contrib/{uid}/place/{PLACE}/'
REVIEWS = [('Dustin T.', '“Excellent service and the best custom interior hands down.”', gpost('106616229601731089645'), 'Read on Google'),
           ('Alexandra S.', '“It came out 10 times better than I could’ve imagined.”', BOATWORK + '#reviews', 'Read on Boatwork'),
           ('Cj P.', '“If you want it done perfectly, come see Fernando. Great prices and perfect work.”', gpost('104145734121375503865'), 'Read on Google'),
           ('Chris B.', '“Fernando is a true professional! He guided me through the process…”', G_ALL, 'Read on Google'),
           ('Hector G.', '“…help to select the perfect color and design for my boat.”', G_ALL, 'Read on Google'),
           ('Brice A.', '“…marine upholstery that I thought was too far gone everything came out phenomenal…”', BOATWORK + '#reviews', 'Read on Boatwork')]
STARS = '<span class="stars" role="img" aria-label="Rated 5 out of 5">★★★★★</span>'
voices = ''.join(f'<figure class="rv">{STARS}<blockquote>{q}</blockquote><figcaption><b>{n}</b><span>Google review</span><a href="{u}" target="_blank" rel="noopener">{l}</a></figcaption></figure>' for n, q, u, l in REVIEWS)
OPEN_HEAD = """<script>try{if(!matchMedia('(prefers-reduced-motion: reduce)').matches&&!sessionStorage.getItem('ucuIntro')&&!location.hash){document.documentElement.classList.add('intro');setTimeout(function(){document.documentElement.classList.remove('intro')},7000)}}catch(e){}</script>"""
OPENING = '<div id="opening" aria-hidden="true"><div class="half a"><div class="t"><span>Unique</span></div></div><div class="half b"><div class="t"><span>Custom Upholstery</span></div><div class="p">Tarpon Springs · Florida</div></div><canvas></canvas><button type="button" tabindex="-1">Skip</button></div>'
home = head('Unique Custom Upholstery · Luxury Marine Upholstery · Tarpon Springs, FL',
  'Luxury custom marine upholstery, automotive interiors, CNC quilting and embroidery in Tarpon Springs, Florida. Call or text 727-916-1620 for pricing.', '/', OPEN_HEAD) + OPENING + nav('/') + f'''
<main>
<section class="hero" aria-label="Unique Custom Upholstery">
  {'' if INTRO else film('hero', 'hero-m', 'film')}
  {vid}
  <div class="in"><div class="wrap">
    <p class="kicker">Tarpon Springs · Florida</p>
    <h1 style="margin-top:18px">Marine interiors, <i>made to measure.</i></h1>
    <p>Custom seats, cushions and quilted panels for boats and cars, cut, stitched and fitted in our Tarpon Springs shop.</p>
    <div class="ctas"><a class="btn btn-gold" href="/contact/">Request pricing</a><a class="btn btn-line" href="/portfolio/">View the portfolio</a></div>
  </div></div>
  <span class="scroll">Scroll</span>
</section>

<section class="craft">
  <div class="wrap">
    <div class="split">
      <div><p class="kicker">The craft</p><h2 style="margin-top:16px">Comfort you can see. <i>Quality you can feel.</i></h2></div>
      <div><p class="lede">From a single helm seat to a complete interior, every piece is patterned to your boat, sewn in marine-grade materials and finished with precise CNC stitching that stays straight, even and true.</p>
      <div class="rule"></div><a class="btn btn-dark" href="/portfolio/">See recent work</a></div>
    </div>
    <div class="svc">
      <article><span class="n">01</span><h3>Marine upholstery</h3><p>Helm and captain's chairs, bench and leaning-post seats, sun pads, bolsters, coaming pads and cushions in marine-grade vinyl.</p></article>
      <article><span class="n">02</span><h3>Automotive & carts</h3><p>Car, truck and golf-cart seats, door panels and inserts, stitched to match the factory look or your own.</p></article>
      <article><span class="n">03</span><h3>CNC quilting & embroidery</h3><p>Diamond, honeycomb and channel quilting by CNC machine, plus names and logos stitched right into the seat.</p></article>
    </div>
  </div>
</section>

<section class="dark work">
  <div class="wrap">
    <div class="split"><div><p class="kicker">Our best work</p><h2 style="margin-top:16px">Fresh from <i>the shop.</i></h2></div>
      <div><p class="lede">Our most-liked videos, straight from our Instagram.</p><div class="rule"></div><a class="btn btn-line" href="/portfolio/">Full portfolio</a></div></div>
    <div class="reels">{reels}</div>
  </div>
</section>

<section class="ivory cnc">
  <div class="wrap split">
    <div class="sw" aria-hidden="true">{sw}</div>
    <div><p class="kicker">CNC sewing service</p><h2 style="margin-top:16px">Perfect quilting, <i>panel after panel.</i></h2>
      <p class="lede">Our large-format CNC template machine sews panels up to 59 × 39 inches, so every stitch is the same length and every line lands where it should, from the first panel to the last. We also sew for other upholstery shops and makers.</p>
      <div class="stats"><div><b>59 × 39″</b><span>Panel size</span></div><div><b>CNC</b><span>Precision stitching</span></div><div><b>Marine</b><span>Grade materials</span></div><div><b>Custom</b><span>Every pattern</span></div></div>
    </div>
  </div>
</section>

<section class="dark voices" id="reviews">
  <div class="wrap">
    <div class="split"><div><p class="kicker">Reviews</p><h2 style="margin-top:16px">What customers <i>say about the work.</i></h2></div>
      <div class="score"><b>5.0</b><div>{STARS}<span>13 reviews on Google, December 2026</span></div></div></div>
    <p class="lede">Every one of our Google reviews is five stars. Here are a few of them in the customers’ own words.</p>
    <div class="rvs">{voices}</div>
    <div class="ctas rvc"><a class="btn btn-gold" href="{G_ALL}" target="_blank" rel="noopener">Read all Google reviews</a><a class="btn btn-line" href="{BOATWORK}" target="_blank" rel="noopener">See us on Boatwork</a></div>
  </div>
</section>

<section class="how">
  <div class="wrap"><p class="kicker">How it works</p><h2 style="margin-top:16px">From first photo <i>to final fit.</i></h2>
    <ol class="steps">
      <li><span class="n">I</span><b>Send a photo</b><span>Text us your seat or panel and what you'd like done.</span></li>
      <li><span class="n">II</span><b>Get your price</b><span>We quote the work, materials and timing.</span></li>
      <li><span class="n">III</span><b>Choose the details</b><span>Vinyl, color, thread and stitch pattern.</span></li>
      <li><span class="n">IV</span><b>Crafted in our shop</b><span>Patterned, cut, CNC-stitched and sewn in our shop.</span></li>
    </ol></div>
</section>

<section class="cta"><div class="wrap"><p class="kicker">Pricing</p><h2>Let's make your boat <i>unique.</i></h2>
  <p>Every job is custom, so pricing starts with a quick photo and a few details.</p>
  <a class="big-phone" href="tel:{TEL}">{PHONE}</a>
  <div class="ctas" style="margin-top:34px"><a class="btn btn-gold" href="/contact/">Request pricing</a><a class="btn btn-line" href="sms:{TEL}">Text a photo</a></div></div></section>
</main>''' + FOOT + ('' if CLIPS else EMBED_JS)
if INTRO:
    home += '<script>(()=>{const v=document.getElementById("intro");if(!v)return;const L=' + json.dumps(['/video/'+f for f in INTRO]) + ';let i=0;v.addEventListener("playing",()=>v.classList.add("on"));v.addEventListener("ended",()=>{i=(i+1)%L.length;v.src=L[i];v.play().catch(()=>{})});v.addEventListener("error",()=>v.remove());if(matchMedia("(prefers-reduced-motion: reduce)").matches)v.removeAttribute("autoplay");if(L.length===1)v.loop=true;})()</script>'
home += '</body></html>'
write('index.html', home)

# ---------- portfolio (18 per page, most popular first) ----------
NPG = (len(POSTS) + PER - 1) // PER
def purl(n): return '/portfolio/' if n == 1 else f'/portfolio/{n}/'
def pager(n):
    win = sorted({1, NPG, *range(max(1, n-2), min(NPG, n+2)+1)})
    out, last = [], 0
    for i in win:
        if i - last > 1: out.append('<span class="gap">…</span>')
        out.append(f'<a href="{purl(i)}"' + (' aria-current="page"' if i == n else '') + f'>{i}</a>'); last = i
    prev = f'<a class="pn" href="{purl(n-1)}" rel="prev">← Previous</a>' if n > 1 else '<span class="pn off">← Prev</span>'
    nxt = f'<a class="pn" href="{purl(n+1)}" rel="next">More work →</a>' if n < NPG else '<span class="pn off">Next →</span>'
    return f'<nav class="pager" aria-label="Portfolio pages">{prev}<div class="nums">{"".join(out)}</div>{nxt}</nav>'
for n in range(1, NPG+1):
    chunk = POSTS[(n-1)*PER:n*PER]
    t = 'Portfolio' + ('' if n == 1 else f' · Page {n}')
    port = head(f'{t} · Unique Custom Upholstery · Tarpon Springs, FL', 'Custom marine and automotive upholstery, CNC quilting and embroidery from Unique Custom Upholstery in Tarpon Springs, Florida.' + ('' if n == 1 else f' Page {n} of {NPG}.'), purl(n)) + nav('/portfolio/') + f'''
<main><section class="phero">{quilt('pq', .6)}<div class="wrap"><p class="kicker">Portfolio{'' if n == 1 else f' · Page {n} of {NPG}'}</p><h1>{'Our work' if n == 1 else 'More of our work'}</h1><p>{'Our most popular projects first: seats, cushions, panels and quilting, straight from our Instagram.' if n == 1 else 'Seats, cushions, panels and quilting from our shop, straight from our Instagram.'}</p></div></section>
<section class="ivory"><div class="wrap">
  <div class="tabs" role="group" aria-label="Show"><button aria-pressed="true" data-f="all">All</button><button aria-pressed="false" data-f="p">Photos</button><button aria-pressed="false" data-f="reel">Videos</button></div>
  <div class="grid3" id="pf">{''.join(embed(c,k) for c,k in chunk)}</div>
  {pager(n)}
  <p style="text-align:center;margin-top:40px"><a class="btn btn-dark" href="{IG}" rel="noopener">Follow on Instagram · @uniquecustomupholstery</a></p>
</div></section>
<section class="cta"><div class="wrap"><p class="kicker">Like what you see?</p><h2>Get pricing <i>for your project.</i></h2><p>Send a photo and a few details and we'll get back to you.</p><div class="ctas"><a class="btn btn-gold" href="/contact/">Request pricing</a><a class="btn btn-line" href="tel:{TEL}">Call {PHONE}</a></div></div></section></main>''' + FOOT + EMBED_JS + '''
<script>document.querySelectorAll('.tabs button').forEach(b=>b.onclick=()=>{document.querySelectorAll('.tabs button').forEach(x=>x.setAttribute('aria-pressed',x===b));const f=b.dataset.f;
document.querySelectorAll('#pf>*').forEach(el=>{const k=el.dataset.kind||((el.getAttribute('src')||el.getAttribute('data-instgrm-permalink')||'').includes('/reel/')?'reel':'p');el.style.display=(f==='all'||k===f)?'':'none'})});</script></body></html>'''
    write(('portfolio/index.html' if n == 1 else f'portfolio/{n}/index.html'), port)

# ---------- contact / pricing ----------
contact = head('Pricing & Contact · Unique Custom Upholstery · 727-916-1620', 'Request pricing for custom marine or automotive upholstery, CNC quilting or embroidery. Call or text Unique Custom Upholstery at 727-916-1620.', '/contact/') + nav('/contact/') + f'''
<main><section class="phero">{quilt('cq', .6)}<div class="wrap"><p class="kicker">Pricing & contact</p><h1>Request pricing</h1><p>Every project is custom. Tell us what you have in mind and send a photo, and we'll come back with a price.</p>
<a class="big-phone" href="tel:{TEL}" style="margin-top:26px">{PHONE}</a></div></section>
<section><div class="wrap split" style="align-items:start">
  <form class="form" id="q" novalidate>
    <label>Your name<input name="name" autocomplete="name" required></label>
    <label>Phone<input name="phone" type="tel" autocomplete="tel" required></label>
    <label>Project<select name="type"><option>Boat seats & cushions</option><option>Complete boat interior</option><option>Car or truck seats</option><option>Golf-cart seats</option><option>CNC quilting / sewing service</option><option>Embroidery</option><option>Something else</option></select></label>
    <label>Boat or vehicle<input name="what" placeholder="e.g. 2019 Sea Hunt 25"></label>
    <label class="full">What would you like done?<textarea name="details" placeholder="Number of seats or cushions, colors, stitch pattern (diamond, channel…), timing"></textarea></label>
    <div class="full" style="display:flex;gap:14px;flex-wrap:wrap"><button class="btn btn-dark" type="submit">Text my request</button><a class="btn btn-gold" href="tel:{TEL}">Call {PHONE}</a></div>
    <p class="full note">"Text my request" opens a text message to {PHONE} with your details filled in, so you can attach photos before you send it. On a computer, copy the message below and text it, or give us a call.</p>
    <div class="full msg" id="msg"></div>
  </form>
  <aside class="side"><p class="kicker">Reach us</p>
    <div><small>Call or text</small><a href="tel:{TEL}">{PHONE}</a></div>
    <div><small>Location</small><span>Tarpon Springs, FL 34689</span></div>
    <div><small>Instagram</small><a href="{IG}" rel="noopener">@uniquecustomupholstery</a></div>
    <div style="border:0"><small>Tip</small><span style="font-size:16px;color:#c9d1d8">Photos of the old seat from the front, side and underneath help us price it fast.</span></div>
  </aside>
</div></section></main>''' + FOOT + f'''
<script>document.getElementById('q').addEventListener('submit',e=>{{e.preventDefault();const f=new FormData(e.target);const g=k=>(f.get(k)||'').toString().trim();
if(!g('name')||!g('phone')){{alert('Please add your name and phone number.');return}}
const t=`Pricing request (website)\\nName: ${{g('name')}}\\nPhone: ${{g('phone')}}\\nProject: ${{g('type')}}${{g('what')?'\\nBoat/vehicle: '+g('what'):''}}${{g('details')?'\\nDetails: '+g('details'):''}}`;
const m=document.getElementById('msg');m.textContent=t;m.style.display='block';
const sep=/iPhone|iPad|Mac/.test(navigator.userAgent)?'&':'?';location.href='sms:{TEL}'+sep+'body='+encodeURIComponent(t)}});</script></body></html>'''
write('contact/index.html', contact)

write('sitemap.xml', '<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">' + ''.join(f'<url><loc>{SITE}{p}</loc></url>' for q in ['/', *[purl(i) for i in range(1, NPG+1)], '/contact/'] for p in (q, '/es' + q)) + '</urlset>\n')
nf = head('Page not found · Unique Custom Upholstery', 'Page not found.', '/404') + nav('') + f'<main><section class="phero" style="min-height:70vh">{quilt("nq",.6)}<div class="wrap"><p class="kicker">404</p><h1>Page not found</h1><p><a class="btn btn-gold" href="/" style="margin-top:20px">Back home</a></p></div></section></main>' + FOOT + '</body></html>'
write('404.html', nf)
print('built', 'intro clips:', INTRO)
if ucu_es.missing: sys.exit('No Spanish for:\n' + '\n'.join(sorted(ucu_es.missing)))
