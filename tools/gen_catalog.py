"""Build the TAA catalog pages for americansoldiertech.com/catalog/.

Input: research.json (rows of the "Product Research" tab of the AST Tech Catalog
Plan sheet; first row is the header). Only rows marked "TAA Compliant" are used.
Headsets and headphones are left out (they overlap TWT Audio's line).
Output: public/catalog/** (static pages, items.json, catalog.js) and catalog
entries for public/sitemap.xml.
"""
import html, json, os, re, sys, datetime

SRC = sys.argv[1] if len(sys.argv) > 1 else '/home/claude/taa/research.json'
ROOT = os.path.join(os.path.dirname(__file__), '..', 'public')
SITE = 'https://americansoldiertech.com'

GROUPS = [
    ('computing', 'Computing', 'Computers, monitors, storage, docks, printers and accessories.'),
    ('networking', 'Networking', 'Switches, access points, PoE and cabling.'),
    ('power', 'Power & charging', 'Charging carts, UPS and surge protection, chargers and cables.'),
    ('av', 'Classroom & AV', 'Displays, projectors, conferencing, microphones and classroom audio.'),
    ('mobile', 'Tablets & mobile', 'Tablet cases, stands, kiosks and screen protection.'),
    ('gaming', 'Gaming & streaming', 'Streaming gear, controllers, VR and gaming displays for esports programs.'),
]
# page slug, group, title, blurb, sub-categories from the sheet
PAGES = [
    ('computers', 'computing', 'Laptops, desktops & tablets', 'Rugged laptops, Chromebooks, desktops, tablets and calculators.',
     ['Rugged laptops', 'Laptops', 'Desktops & all-in-ones', 'Chromebooks', 'Tablets & pens', 'Tablets', 'Calculators', 'STEM & robotics']),
    ('monitors', 'computing', 'Monitors', 'Business and classroom monitors and monitor accessories.', ['Monitors', 'Monitor accessories']),
    ('storage-memory', 'computing', 'Storage & memory', 'SSDs, hard drives, encrypted drives, flash and RAM.', ['Storage', 'Memory', 'Secure storage']),
    ('docks-cables', 'computing', 'Docks, hubs & cables', 'Docking stations, hubs, adapters and KVM switches.', ['Docks & hubs', 'Cables & adapters', 'KVM & secure switching']),
    ('keyboards-mice', 'computing', 'Keyboards, mice & webcams', 'Keyboards, mice and webcams.', ['Keyboards & mice', 'Webcams']),
    ('printers', 'computing', 'Printers & scanners', 'Printers, label printers, scanners, supplies and 3D printers.', ['Printers & labels', 'Printers & scanners', 'Scanners', 'Printer supplies', '3D printing']),
    ('cases-bags', 'computing', 'Cases & bags', 'Chromebook and laptop cases, sleeves and bags.', ['Chromebook cases', 'Bags & cases', 'Laptop cases & sleeves', 'Chromebook accessories', 'Tablet accessories']),
    ('security-ergonomics', 'computing', 'Security, stands & ergonomics', 'Locks, privacy screens, stands and mounts.', ['Security & ergonomics', 'Privacy & security', 'Security & locks', 'Stands & mounts', 'Stands & ergonomics']),
    ('networking', 'networking', 'Networking', 'Switches, access points, PoE injectors and network cabling.', ['Networking', 'Switches', 'Cables@Networking', 'Wi-Fi']),
    ('charging-carts', 'power', 'Charging carts & stations', 'Device charging carts, lockers and stations for classrooms and offices.', ['Charging carts & stations', 'Charging stations', 'Charging carts']),
    ('ups-surge', 'power', 'UPS & surge protection', 'Battery backup and surge protection.', ['UPS & surge protection', 'UPS', 'Surge protectors']),
    ('chargers-cables', 'power', 'Chargers, power banks & cables', 'Wall, car and laptop chargers, power banks and charging cables.', ['Cables@Power & Charging', 'Wall & desk chargers', 'Car chargers', 'Laptop power adapters', 'Power banks', 'Laptop batteries', 'Wireless chargers', 'Chargers']),
    ('displays', 'av', 'Interactive & commercial displays', 'Interactive flat panels, commercial displays and digital signage.', ['Interactive displays', 'Commercial displays', 'Digital signage']),
    ('projectors', 'av', 'Projectors & screens', 'Projectors, replacement lamps, screens and accessories.', ['Projectors', 'Projector lamps', 'Projection screens', 'Projector accessories']),
    ('conferencing', 'av', 'Video conferencing', 'Conference cameras, PTZ cameras, speakerphones and room kits.', ['Video conferencing', 'Conferencing', 'PTZ cameras', 'Conference cameras', 'Speakerphones', 'Webcams, mics & lighting']),
    ('microphones', 'av', 'Microphones', 'Wireless, lavalier, handheld and conference microphones.', ['Microphones']),
    ('speakers', 'av', 'Speakers & classroom audio', 'Speakers, PA systems, soundbars and assistive listening.', ['Speakers', 'Speakers & PA', 'Soundbars', 'Classroom audio', 'Assistive listening']),
    ('document-cameras', 'av', 'Document cameras & presentation', 'Document cameras, presenters, wireless presentation and AV switching.', ['Document cameras', 'Presentation', 'Wireless presentation', 'Switching & extension', 'AV extenders & switches']),
    ('av-carts-mounts', 'av', 'AV carts & mounts', 'Carts, stands and mounts for displays and projectors.', ['Carts & stands', 'Mounts']),
    ('tablet-cases', 'mobile', 'Tablet cases & screen protection', 'Rugged tablet cases, screen protectors and styluses.', ['Tablet cases', 'Phone & tablet cases', 'Screen protectors', 'Styluses']),
    ('tablet-stands', 'mobile', 'Tablet stands & kiosks', 'Tablet stands, kiosks and enclosures.', ['Tablet stands & kiosks']),
    ('gaming', 'gaming', 'Gaming & streaming', 'Streaming gear, controllers, mouse pads, VR and gaming monitors.', ['Streaming gear', 'Mouse pads', 'Controllers', 'VR & AR', 'Gaming monitors', 'PC components', 'Gaming mice', 'Gaming PCs']),
]
SKIP = re.compile(r'headset|headphone|earbud', re.I)
# Brands Alan says are not TAA compliant, even when a GSA listing says otherwise.
EXCLUDE_BRANDS = re.compile(r'^acer\b', re.I)
# Not drop-shippable for a new reseller: AbilityOne-only, partner-certified channels,
# retailers rather than makers, or direct-from-manufacturer lines with no distributor drop-ship.
NO_DROPSHIP = re.compile(r'^(AbilityOne|Recycled Firefighter|Global Industrial|Kelly Computer Supply|Crestron|Barco|'
                         r'Cisco|Juniper|Fortinet|Extreme Networks|Harman / AMX|Steelcase|Jonti-Craft|H\. Wilson|'
                         r'AFC Industries|Bostontec|Micropac|PsyTechVR|Avocor|Toner Plastics|Saunders|Continuus|'
                         r'Prestige International|First Base|Durabook|Getac)\b', re.I)
# SKUs Alan says are not TAA compliant (Dec 18, 2026).
EXCLUDE_SKUS = {re.sub(r'[^a-z0-9]', '', x.lower()) for x in [
    'E607709', 'SM-X510NZAAXAR', 'SM-X510NZAEXAR', 'TI-84 PLUS', '84PL/TBL/1L1/A',
    'TEXNSPIRECX2CAS', 'TEXNSPIRECXII', '567012', 'ACK44827Z']}

esc = lambda s: html.escape(str(s if s is not None else ''), quote=True)


def model(v):
    if isinstance(v, float) and v.is_integer():
        v = int(v)
    return str(v or '').strip()


def load():
    rows = json.load(open(SRC))
    h = rows[0]
    items, skipped = [], 0
    lookup = {}
    for slug, g, title, blurb, subs in PAGES:
        for s in subs:
            lookup[s] = slug
    for r in rows[1:]:
        t = dict(zip(h, r))
        if t.get('TAA status') != 'TAA Compliant':
            continue
        sub, col = t['Sub-category'] or '', t['Store collection'] or ''
        if EXCLUDE_BRANDS.search(str(t['Brand / supplier'] or '')) or NO_DROPSHIP.search(str(t['Brand / supplier'] or '').strip()):
            continue
        if re.sub(r'[^a-z0-9]', '', model(t['Model / SKU']).lower()) in EXCLUDE_SKUS:
            continue
        if SKIP.search(sub) or SKIP.search(t['Product'] or ''):
            skipped += 1
            continue
        page = lookup.get(sub + '@' + col) or lookup.get(sub)
        if not page:
            raise SystemExit('unmapped: %r %r' % (col, sub))
        name = re.sub(r'\s+', ' ', str(t['Product'] or '')).strip()
        name = re.sub(r'\s*\((GSA price|GSA config)\)', '', name).strip()
        price = t.get('Lowest US price found')
        price = float(price) if isinstance(price, (int, float)) and price > 0 else None
        items.append({'n': name, 'b': str(t['Brand / supplier'] or '').strip(), 'm': model(t['Model / SKU']), 'p': page,
                      'c': price, 'w': str(t.get('Where found') or '')})
    # drop exact duplicates
    # Overnight overrides (current lowest public price, drop-ship check) from tools/pricing.json
    ov = {}
    pj = os.path.join(os.path.dirname(__file__), 'pricing.json')
    if os.path.exists(pj):
        ov = json.load(open(pj))
    norm = lambda x: re.sub(r'[^a-z0-9]', '', x.lower())
    # GSA contractors often list a product under their own prefixed SKU (VEW-, JAB-, TAA-).
    # Keep the manufacturer SKU and drop the prefixed copy when both exist.
    base = {(i['b'].lower(), norm(i['m'])) for i in items}
    unpre = lambda i: (lambda m: norm(m.group(1)) if m and (i['b'].lower(), norm(m.group(1))) in base else norm(i['m']))(re.match(r'^[A-Z]{2,4}-(.+)$', i['m']))
    minp = {}
    for i in items:
        if i['c']:
            k = (i['b'].lower(), unpre(i))
            minp[k] = min(minp.get(k, 1e12), i['c'])
    for i in items:
        i['c'] = minp.get((i['b'].lower(), unpre(i)), i['c'])
    seen, out = set(), []
    for i in items:
        m = re.match(r'^[A-Z]{2,4}-(.+)$', i['m'])
        if m and (i['b'].lower(), norm(m.group(1))) in base:
            continue
        k = (i['b'].lower(), norm(i['m']) or i['n'].lower())
        if k in seen:
            continue
        seen.add(k)
        o = ov.get(norm(i['m']))
        if o:
            if o.get('drop') is False:      # not available through drop-ship distribution
                continue
            if o.get('cost'):
                i['c'] = o['cost']
        # Sell price: 1% under the lowest public price found (Alan's rule; Amazon checked when available)
        if o and o.get('amazon'):
            i['c'] = min(i['c'] or 1e9, o['amazon'])
        i['s'] = round(i['c'] * 0.99, 2) if i.get('c') else None
        out.append(i)
    return out, skipped


def head(title, desc, canonical):
    return f'''<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{esc(title)}</title>
<meta name="description" content="{esc(desc)}">
<link rel="canonical" href="{canonical}">
<meta name="theme-color" content="#13294B">
<link rel="icon" href="/images/favicon.svg" type="image/svg+xml">
<link rel="apple-touch-icon" href="/images/apple-touch-icon.png">
<meta property="og:type" content="website">
<meta property="og:site_name" content="American Soldier Tech">
<meta property="og:title" content="{esc(title)}">
<meta property="og:description" content="{esc(desc)}">
<meta property="og:url" content="{canonical}">
<meta property="og:image" content="{SITE}/images/og-ast.jpg">
<link rel="stylesheet" href="/css/store.css?v=6">
<link rel="stylesheet" href="/catalog/catalog.css?v=3">
'''


def chrome(index_html):
    """Header and footer from the homepage, with in-page links pointed home."""
    a = index_html.index('<div class="util">')
    b = index_html.index('</header>') + len('</header>')
    hdr = index_html[a:b].replace('href="#quote"', 'href="/catalog/quote/"')
    c = index_html.index('<footer class="ftr">')
    d = index_html.index('</footer>') + len('</footer>')
    ftr = index_html[c:d].replace('href="#quote"', 'href="/catalog/quote/"')
    return hdr, ftr


def page(hdr, ftr, title, desc, canonical, crumbs, h1, intro, body, ld, img=None):
    return (head(title, desc, canonical) +
            f'<script type="application/ld+json">{json.dumps(ld).replace("</", "<\\/")}</script>\n</head>\n<body>\n' +
            hdr + '\n<main>\n' +
            f'<section class="cat-hero"><div class="wrap ch-grid"><div><nav class="crumbs" aria-label="Breadcrumb">{crumbs}</nav><h1>{esc(h1)}</h1><p>{intro}</p></div>' + (f'<img src="/images/tech/{img}.svg" alt="" width="400" height="300">' if img else '') + '</div></section>\n' +
            body + '\n</main>\n' + ftr +
            '\n<a class="qfab" href="/catalog/quote/" id="qfab" hidden>Quote list (<span id="qcount">0</span>)</a>\n'
            '<script src="/catalog/catalog.js?v=2" defer></script>\n'
            '<script>document.getElementById("yr").textContent=new Date().getFullYear();</script>\n</body>\n</html>\n')


NOTE = ('<p class="cat-note">Every item is TAA-compliant, listed on GSA Advantage and ships direct. '
        'Prices are 1% below the lowest public price we found. Volume pricing on request.</p>')
money = lambda v: f'${v:,.2f}' if v else 'Quote'


IMG = {'computers': 'laptop', 'monitors': 'display', 'storage-memory': 'storage', 'docks-cables': 'storage', 'keyboards-mice': 'peripherals',
       'printers': 'peripherals', 'cases-bags': 'security', 'security-ergonomics': 'security', 'networking': 'network', 'charging-carts': 'cart',
       'ups-surge': 'power', 'chargers-cables': 'power', 'displays': 'display', 'projectors': 'projector', 'conferencing': 'videobar',
       'microphones': 'mic', 'speakers': 'speaker', 'document-cameras': 'doccam', 'av-carts-mounts': 'cart', 'tablet-cases': 'rugged',
       'tablet-stands': 'rugged', 'gaming': 'peripherals'}


def main():
    items, skipped = load()
    index_html = open(os.path.join(ROOT, 'index.html')).read()
    hdr, ftr = chrome(index_html)
    base = os.path.join(ROOT, 'catalog')
    os.makedirs(base, exist_ok=True)
    bypage = {p[0]: [] for p in PAGES}
    for i in items:
        bypage[i['p']].append(i)
    for v in bypage.values():
        v.sort(key=lambda i: (i['b'].lower(), i['n'].lower()))
    gname = {g[0]: g[1] for g in GROUPS}
    urls = []

    # category pages
    for slug, g, title, blurb, subs in PAGES:
        lst = bypage[slug]
        if not lst:
            continue
        brands = sorted({i['b'] for i in lst if i['b']}, key=str.lower)
        rows = '\n'.join(
            f'<tr><td><span class="pn">{esc(i["n"])}</span></td><td>{esc(i["b"])}</td><td class="sku">{esc(i["m"])}</td><td class="price">{money(i["s"])}</td>'
            f'<td><button type="button" class="addq" data-n="{esc(i["n"])}" data-b="{esc(i["b"])}" data-m="{esc(i["m"])}" data-p="{i["s"] or ""}">Add to quote</button></td></tr>'
            for i in lst)
        opts = ''.join(f'<option>{esc(b)}</option>' for b in brands)
        body = (f'<section class="cat-list"><div class="wrap">{NOTE}'
                f'<div class="cat-tools"><label class="sr" for="flt">Filter this list</label><input id="flt" type="search" placeholder="Filter {len(lst)} items by name, brand or model">'
                f'<label class="sr" for="brand">Brand</label><select id="brand"><option value="">All brands</option>{opts}</select><span id="shown">{len(lst)} items</span></div>'
                f'<div class="tbl"><table class="items"><thead><tr><th>Product</th><th>Brand</th><th>Model / SKU</th><th class="price">Price</th><th><span class="sr">Quote</span></th></tr></thead><tbody>\n{rows}\n</tbody></table></div>'
                f'</div></section>')
        canonical = f'{SITE}/catalog/{slug}/'
        ld = {'@context': 'https://schema.org', '@graph': [
            {'@type': 'CollectionPage', 'name': f'TAA-compliant {title}', 'url': canonical, 'isPartOf': {'@id': f'{SITE}/#site'}},
            {'@type': 'BreadcrumbList', 'itemListElement': [
                {'@type': 'ListItem', 'position': 1, 'name': 'Home', 'item': f'{SITE}/'},
                {'@type': 'ListItem', 'position': 2, 'name': 'TAA catalog', 'item': f'{SITE}/catalog/'},
                {'@type': 'ListItem', 'position': 3, 'name': title, 'item': canonical}]},
            {'@type': 'ItemList', 'name': f'TAA-compliant {title}', 'numberOfItems': len(lst), 'itemListElement': [
                {'@type': 'ListItem', 'position': k + 1, 'item': {'@type': 'Product', 'name': i['n'], 'sku': i['m'], 'mpn': i['m'],
                 'brand': {'@type': 'Brand', 'name': i['b']},
                 **({'offers': {'@type': 'Offer', 'price': f"{i['s']:.2f}", 'priceCurrency': 'USD', 'url': canonical,
                                'seller': {'@id': f'{SITE}/#org'}}} if i['s'] else {})}}
                for k, i in enumerate(lst)]}]}
        out = page(hdr, ftr, f'TAA-Compliant {title} | AST LLC', f'{len(lst)} TAA-compliant {title.lower()} from {", ".join(brands[:4])} and more. Request a quote from veteran-owned AST LLC.',
                   canonical, f'<a href="/">Home</a> / <a href="/catalog/">TAA catalog</a> / <a href="/catalog/#{g}">{esc(gname[g])}</a>',
                   f'TAA-compliant {title.lower()}', f'{len(lst)} items from {len(brands)} brands, priced and ready to ship.', body, ld, IMG.get(slug))
        d = os.path.join(base, slug)
        os.makedirs(d, exist_ok=True)
        open(os.path.join(d, 'index.html'), 'w').write(out)
        urls.append(canonical)

    # index page
    secs = ''
    for g, gtitle, gblurb in GROUPS:
        tiles = ''.join(
            f'<li><a href="/catalog/{slug}/"><img src="/images/tech/{IMG.get(slug, "laptop")}.svg" alt="" width="400" height="300" loading="lazy"><strong>{esc(title)}</strong><span>{len(bypage[slug])} items</span></a></li>'
            for slug, gg, title, blurb, subs in PAGES if gg == g and bypage[slug])
        n = sum(len(bypage[p[0]]) for p in PAGES if p[1] == g)
        secs += f'<section class="cat-group" id="{g}"><div class="wrap"><div class="sec-head"><h2>{esc(gtitle)}</h2><span>{n} items</span></div><ul class="cat-grid pic">{tiles}</ul></div></section>\n'
    body = (f'<section class="cat-search"><div class="wrap">{NOTE}'
            f'<form class="csearch" id="csearch" role="search"><label class="sr" for="cq">Search the TAA catalog</label>'
            f'<input id="cq" name="q" type="search" placeholder="Search {len(items):,} items by product, brand or model"><button class="btn btn-primary" type="submit">Search</button></form>'
            f'<div id="cresults"></div></div></section>\n' + secs)
    canonical = f'{SITE}/catalog/'
    ld = {'@context': 'https://schema.org', '@graph': [
        {'@type': 'CollectionPage', 'name': 'TAA-compliant technology catalog', 'url': canonical, 'isPartOf': {'@id': f'{SITE}/#site'}, 'about': {'@id': f'{SITE}/#org'}},
        {'@type': 'ItemList', 'name': 'Catalog categories', 'itemListElement': [
            {'@type': 'ListItem', 'position': k + 1, 'name': p[2], 'url': f'{SITE}/catalog/{p[0]}/'} for k, p in enumerate([p for p in PAGES if bypage[p[0]]])]}]}
    out = page(hdr, ftr, 'TAA-Compliant Technology Catalog | AST LLC, Veteran-Owned',
               f'Browse {len(items):,} TAA-compliant technology products for government, education and business. Build a quote list and get itemized pricing from veteran-owned AST LLC.',
               canonical, '<a href="/">Home</a> / <span aria-current="page">TAA catalog</span>',
               'TAA-compliant technology catalog',
               f'{len(items):,} products, priced and shipped direct.', body, ld)
    open(os.path.join(base, 'index.html'), 'w').write(out)
    urls.insert(0, canonical)

    # quote page
    body = ('<section class="cat-list"><div class="wrap qwrap">'
            '<div><h2>Your quote list</h2><div id="qlist"><p class="empty">Your list is empty. <a href="/catalog/">Browse the catalog</a> and choose Add to quote.</p></div></div>'
            '<form class="qform" id="qsend"><h2>Send for pricing</h2>'
            '<div class="row2"><label>Name<input name="name" autocomplete="name" required></label><label>Organization<input name="org" autocomplete="organization"></label></div>'
            '<div class="row2"><label>Email<input name="email" type="email" autocomplete="email" required></label><label>Phone<input name="phone" type="tel" autocomplete="tel"></label></div>'
            '<label>Sector<select name="sector"><option>Business</option><option>Nonprofit</option><option>K-12 education</option><option>Higher education</option><option>Government</option></select></label>'
            '<label>Contract or notes<textarea name="need" rows="3" placeholder="Contract vehicle, delivery address, timeline, anything else"></textarea></label>'
            '<button class="btn btn-primary" type="submit">Email my quote request</button>'
            '<p class="fine">Opens your email app with your list filled in, addressed to info@americansoldiertech.com. Or call 1-727-900-1950.</p></form>'
            '</div></section>')
    out = page(hdr, ftr, 'Quote List | AST LLC TAA Catalog', 'Review your quote list and send it to AST LLC for itemized pricing.',
               f'{SITE}/catalog/quote/', '<a href="/">Home</a> / <a href="/catalog/">TAA catalog</a> / <span aria-current="page">Quote list</span>',
               'Your quote list', 'Set quantities, add your contact details and send. We reply with an itemized quote.', body,
               {'@context': 'https://schema.org', '@type': 'WebPage', 'name': 'Quote list', 'url': f'{SITE}/catalog/quote/'})
    out = out.replace('<meta name="description"', '<meta name="robots" content="noindex, follow">\n<meta name="description"', 1)
    os.makedirs(os.path.join(base, 'quote'), exist_ok=True)
    open(os.path.join(base, 'quote', 'index.html'), 'w').write(out)

    # search data
    titles = {p[0]: p[2] for p in PAGES}
    json.dump([[i['n'], i['b'], i['m'], i['p'], i['s']] for i in items] + [titles], open(os.path.join(base, 'items.json'), 'w'), separators=(',', ':'))

    # sitemap
    sm = os.path.join(ROOT, 'sitemap.xml')
    x = open(sm).read()
    x = re.sub(r'\s*<url><loc>https://americansoldiertech.com/catalog/[^<]*</loc>.*?</url>', '', x, flags=re.S)
    day = datetime.date.today().isoformat()
    add = ''.join(f'\n  <url><loc>{u}</loc><lastmod>{day}</lastmod><changefreq>weekly</changefreq><priority>{"0.8" if u.endswith("/catalog/") else "0.6"}</priority></url>' for u in urls)
    x = x.replace('</urlset>', add.lstrip('\n') + '\n</urlset>') if add else x
    open(sm, 'w').write(x)
    print(len(items), 'items;', skipped, 'headset items skipped;', len(urls), 'pages')
    for slug, g, title, blurb, subs in PAGES:
        print(f'  {slug}: {len(bypage[slug])}')


main()
