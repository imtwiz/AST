// Shop pages for americansoldiertech.com/shop/.
// Products come live from the Shopify store (public products.json), cached at the edge,
// and are rendered on the server so search engines see every product.

import MODELS from '../public/models.json';

const STORE = 'https://shop.americansoldiertech.com';
const SITE = 'https://americansoldiertech.com';
const TTL = 600; // seconds

// slug, Shopify handle, name, H1, intro, season window (MM-DD to MM-DD, null = all year)
export const COLLECTIONS = [
  { slug: 'valentines-day', handle: 'military-valentines-day-shirts', name: "Valentine's Day", h1: "Military Valentine's Day shirts", intro: "Matching couples tees, military spouse designs and IT couple sets for the soldier, sailor, airman or veteran you love. Order by February 2 for Valentine's delivery.", from: '12-11', to: '02-14' },
  { slug: 'st-patricks-day', handle: 'military-st-patricks-day-shirts', name: "St. Patrick's Day", h1: "Military St. Patrick's Day shirts", intro: "Pinch-proof OD green humor for troops and veterans who have worn green since day one. Order by March 5 for St. Patrick's Day delivery.", from: '01-25', to: '03-17' },
  { slug: 'easter', handle: 'military-easter-shirts', name: 'Easter', h1: 'Military Easter shirts', intro: 'Easter tees for military families, from the egg hunt to Sunday dinner. Order by March 16 for Easter delivery.', from: '02-14', to: '03-28' },
  { slug: 'mothers-day', handle: 'military-mom-mothers-day-shirts', name: "Mother's Day", h1: "Military mom Mother's Day shirts", intro: "Proud Soldier, Sailor, Leatherneck, Coastie, Airman and Guardian mom designs, plus tees for veteran moms. Order by April 27 for Mother's Day delivery.", from: '03-28', to: '05-09' },
  { slug: 'memorial-day', handle: 'memorial-day-remembrance-shirts', name: 'Memorial Day', h1: 'Memorial Day remembrance shirts', intro: 'Tees that honor the fallen and keep their names alive. Order by May 19 for Memorial Day delivery.', from: '04-19', to: '05-31' },
  { slug: 'fathers-day', handle: 'military-dad-fathers-day-shirts', name: "Father's Day", h1: "Military dad Father's Day shirts", intro: "Soldier Dad, Sailor Dad, retired veteran dads and Rank: Dad designs. Order by June 8 for Father's Day delivery.", from: '05-09', to: '06-20' },
  { slug: 'fourth-of-july', handle: 'patriotic-fourth-of-july-military-shirts', name: 'Fourth of July', h1: 'Patriotic Fourth of July military shirts', intro: 'Tees for the cookout and the parade, honoring the ones who keep the fireworks possible. Order by June 22 for July 4th delivery.', from: '05-23', to: '07-04' },
  { slug: 'branch-birthdays', handle: 'military-branch-birthday-shirts', name: 'Branch birthdays', h1: 'Military branch birthday shirts', intro: 'Celebrate the Soldier, Sailor, Leatherneck, Coastie, Airman and Guardian birthdays with designs for every branch.', from: null, to: null },
  { slug: 'halloween', handle: 'funny-military-halloween-shirts', name: 'Halloween', h1: 'Funny military Halloween shirts', intro: 'Last-minute costumes and boot camp humor for anyone who already survived the scariest drill sergeant. Order by October 19 for Halloween delivery.', from: '09-19', to: '10-31' },
  { slug: 'veterans-day', handle: 'veterans-day-shirts', name: 'Veterans Day', h1: 'Veterans Day shirts', intro: 'Wear it on November 11 and every day after to honor those who served. Order by October 29 for Veterans Day delivery.', from: '09-29', to: '11-11' },
  { slug: 'thanksgiving', handle: 'military-thanksgiving-shirts', name: 'Thanksgiving', h1: 'Military Thanksgiving shirts', intro: 'Tees for the table, the parade and the second helping. Order by November 13 for Thanksgiving delivery.', from: '10-14', to: '11-26' },
  { slug: 'christmas', handle: 'military-and-veteran-christmas-shirts', name: 'Christmas', h1: 'Military and veteran Christmas shirts', intro: 'Christmas gifts that skip the tinsel and keep the standard. Order by December 10 for Christmas delivery.', from: '11-01', to: '12-10' },
  { slug: 'new-year', handle: '2027-new-year-military-and-it-shirts', name: 'New Year', h1: 'New Year military and IT shirts', intro: 'Start the year with the same discipline that got you through the last one.', from: '12-01', to: '01-05' },
  { slug: 'fishing', handle: 'funny-veteran-fishing-shirts', name: 'Fishing', h1: 'Funny veteran fishing shirts', intro: 'Fishing humor for veterans and IT pros. A good gift for Father’s Day, retirement or the next trip out.', from: null, to: null },
  { slug: 'it-and-veteran', handle: 'it-veteran-tees', name: 'IT & veteran tees', h1: 'IT and veteran tees', intro: 'Our core line for veterans, military families, cadets and IT professionals.', from: null, to: null },
  { slug: 'rivalry', handle: 'rivalry-tees', name: 'Rivalry tees', h1: 'Service academy rivalry tees', intro: 'House-divided and game-day designs for the big rivalry.', from: null, to: null },
];

const esc = (s) => String(s ?? '').replace(/[&<>"']/g, (c) => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c]));

// Same rule as the Shopify theme: a model (person) appears once per page.
// models.json maps each tee (by title slug) to the person modeling it; when that
// person is already on the page, the card shows the tee's product shot instead
// (Printful adds it as the last photo).
const slugOf = (t) => String(t || '').toLowerCase().replace(/['\u2019]/g, '').replace(/[^a-z0-9]+/g, '-').replace(/^-|-$/g, '');

function dedupe(list, used) {
  return list.map((p) => {
    const m = MODELS[slugOf(p.title)];
    if (!m) return p;
    if (used.has(m.k) && p.shot) return { ...p, image: p.shot };
    used.add(m.k);
    return p;
  });
}

function inSeason(c, now) {
  if (!c.from) return false;
  const md = (now.getUTCMonth() + 1) * 100 + now.getUTCDate();
  const v = (s) => parseInt(s.replace('-', ''), 10);
  const a = v(c.from), b = v(c.to);
  return a <= b ? md >= a && md <= b : md >= a || md <= b;
}

function img(src, w) {
  if (!src) return '';
  return src + (src.includes('?') ? '&' : '?') + 'width=' + w;
}

async function getJSON(url) {
  const res = await fetch(url, { cf: { cacheTtl: TTL, cacheEverything: true }, headers: { 'user-agent': 'AST-site/1.0' } });
  if (!res.ok) throw new Error('shop ' + res.status);
  return res.json();
}

function trim(list) {
  return (list || []).map((p) => {
    const prices = (p.variants || []).map((v) => parseFloat(v.price)).filter((n) => !isNaN(n));
    return {
      title: p.title,
      handle: p.handle,
      price: prices.length ? Math.min(...prices) : null,
      image: (p.images && p.images[0] && p.images[0].src) || '',
      shot: (p.images && p.images.length > 1 && p.images[p.images.length - 1].src) || '',
      created: p.created_at || '',
    };
  });
}

async function collectionProducts(handle) {
  try {
    const j = await getJSON(`${STORE}/collections/${handle}/products.json?limit=250`);
    return trim(j.products);
  } catch (e) {
    return null;
  }
}

async function newest(n) {
  try {
    const j = await getJSON(`${STORE}/products.json?limit=250`);
    return trim(j.products).sort((a, b) => (a.created < b.created ? 1 : -1)).slice(0, n);
  } catch (e) {
    return [];
  }
}

function card(p, eager) {
  const url = `${STORE}/products/${encodeURIComponent(p.handle)}`;
  const price = p.price != null ? `From $${p.price.toFixed(2)}` : '';
  return `<li class="pc"><a href="${url}"><span class="ph"><img src="${esc(img(p.image, 600))}" srcset="${esc(img(p.image, 400))} 400w, ${esc(img(p.image, 600))} 600w, ${esc(img(p.image, 900))} 900w" sizes="(max-width:600px) 50vw, (max-width:1000px) 33vw, 280px" width="600" height="600" alt="${esc(p.title)}${p.image === p.shot ? '' : ' on model'}" loading="${eager ? 'eager' : 'lazy'}" decoding="async"></span><span class="pt">${esc(p.title)}</span><span class="pp">${price}</span></a></li>`;
}

function grid(list, eagerCount = 4) {
  return `<ul class="pgrid">${list.map((p, i) => card(p, i < eagerCount)).join('')}</ul>`;
}

function itemList(name, url, list) {
  return {
    '@type': 'ItemList',
    name,
    url,
    numberOfItems: list.length,
    itemListElement: list.slice(0, 100).map((p, i) => ({ '@type': 'ListItem', position: i + 1, url: `${STORE}/products/${p.handle}`, name: p.title })),
  };
}

function fill(tpl, vars) {
  return tpl.replace(/\{\{(\w+)\}\}/g, (_, k) => (k in vars ? vars[k] : ''));
}

async function template(env, request) {
  const u = new URL(request.url);
  u.pathname = '/shop/template.html';
  const res = await env.ASSETS.fetch(new Request(u, { method: 'GET' }));
  return res.text();
}

async function landing(env, request) {
  const now = new Date();
  const lists = await Promise.all(COLLECTIONS.map((c) => collectionProducts(c.handle)));
  const live = COLLECTIONS.map((c, i) => ({ ...c, items: lists[i] || [] })).filter((c) => c.items.length);
  const season = live.filter((c) => inSeason(c, now));
  const fresh = await newest(12);
  const used = new Set();

  let body = '';
  for (const c of season) {
    body += `<section class="sblock season" aria-labelledby="s-${c.slug}"><div class="wrap"><div class="shead"><p class="eyebrow">IN SEASON</p><h2 id="s-${c.slug}">${esc(c.h1)}</h2><p>${esc(c.intro)}</p></div>${grid(dedupe(c.items.slice(0, 8), used))}<p class="more"><a class="btn btn-red" href="/shop/${c.slug}/">See all ${c.items.length} ${esc(c.name)} tees</a></p></div></section>`;
  }
  body += `<section class="sblock" aria-labelledby="cols-h"><div class="wrap"><div class="shead"><h2 id="cols-h">Shop by collection</h2></div><ul class="cgrid">${live
    .map((c) => `<li><a href="/shop/${c.slug}/"><span class="ph"><img src="${esc(img(dedupe([c.items[0]], used)[0].image, 500))}" width="500" height="500" alt="${esc(c.name)} collection" loading="lazy" decoding="async"></span><span class="ct">${esc(c.name)}</span><span class="cn">${c.items.length} ${c.items.length === 1 ? 'design' : 'designs'}</span></a></li>`)
    .join('')}</ul></div></section>`;
  if (fresh.length) {
    body += `<section class="sblock alt" aria-labelledby="new-h"><div class="wrap"><div class="shead"><h2 id="new-h">New arrivals</h2></div>${grid(dedupe(fresh, used), 0)}<p class="more"><a class="btn btn-navy" href="${STORE}/collections/all">Shop the full catalog</a></p></div></section>`;
  }

  const ld = {
    '@context': 'https://schema.org',
    '@graph': [
      { '@type': 'CollectionPage', '@id': `${SITE}/shop/#webpage`, url: `${SITE}/shop/`, name: 'Military, Veteran & IT Apparel | American Soldier Tech Shop', isPartOf: { '@id': `${SITE}/#site` }, about: { '@id': `${SITE}/#org` }, inLanguage: 'en-US' },
      { '@type': 'BreadcrumbList', itemListElement: [{ '@type': 'ListItem', position: 1, name: 'Home', item: `${SITE}/` }, { '@type': 'ListItem', position: 2, name: 'Shop', item: `${SITE}/shop/` }] },
      { '@type': 'ItemList', name: 'Shop collections', itemListElement: live.map((c, i) => ({ '@type': 'ListItem', position: i + 1, name: c.name, url: `${SITE}/shop/${c.slug}/` })) },
    ],
  };

  return fill(await template(env, request), {
    title: 'Military, Veteran &amp; IT Apparel | American Soldier Tech Shop',
    desc: 'Veteran-owned apparel for military families, veterans and IT pros: holiday tees, military couples sets, branch birthday and fishing shirts. Printed in the USA, XS to 5XL.',
    canonical: `${SITE}/shop/`,
    robots: 'index, follow, max-image-preview:large',
    ogimage: season[0] ? esc(img(season[0].items[0].image, 1200)) : `${SITE}/images/og-ast.jpg`,
    crumbs: '<a href="/">Home</a> / <span aria-current="page">Shop</span>',
    eyebrow: 'VETERAN-OWNED APPAREL',
    h1: 'Tees for the ones who serve and the families behind them',
    intro: 'Rugged, made-to-order designs for veterans, military families, cadets and IT professionals. Printed in the USA on soft Bella+Canvas tees, sizes XS to 5XL.',
    body,
    ld: JSON.stringify(ld).replace(/</g, '\\u003c'),
  });
}

async function collectionPage(env, request, c) {
  const items = dedupe((await collectionProducts(c.handle)) || [], new Set());
  const body = items.length
    ? `<section class="sblock"><div class="wrap">${grid(items, 8)}<p class="more"><a class="btn btn-navy" href="${STORE}/collections/${c.handle}">Open in the shop</a></p></div></section>`
    : `<section class="sblock"><div class="wrap"><p class="empty">New ${esc(c.name)} designs are on the way. <a href="/shop/">Browse the other collections</a> in the meantime.</p></div></section>`;
  const others = COLLECTIONS.filter((x) => x.slug !== c.slug).map((x) => `<a href="/shop/${x.slug}/">${esc(x.name)}</a>`).join(' · ');
  const ld = {
    '@context': 'https://schema.org',
    '@graph': [
      { '@type': 'CollectionPage', '@id': `${SITE}/shop/${c.slug}/#webpage`, url: `${SITE}/shop/${c.slug}/`, name: c.h1, description: c.intro, isPartOf: { '@id': `${SITE}/#site` }, inLanguage: 'en-US' },
      { '@type': 'BreadcrumbList', itemListElement: [{ '@type': 'ListItem', position: 1, name: 'Home', item: `${SITE}/` }, { '@type': 'ListItem', position: 2, name: 'Shop', item: `${SITE}/shop/` }, { '@type': 'ListItem', position: 3, name: c.name, item: `${SITE}/shop/${c.slug}/` }] },
      itemList(c.h1, `${SITE}/shop/${c.slug}/`, items),
    ],
  };
  return fill(await template(env, request), {
    title: esc(c.h1.charAt(0).toUpperCase() + c.h1.slice(1)) + ' | American Soldier Tech',
    desc: esc((c.intro + ' Veteran-owned, printed in the USA, XS to 5XL.').slice(0, 158)),
    canonical: `${SITE}/shop/${c.slug}/`,
    robots: items.length ? 'index, follow, max-image-preview:large' : 'noindex, follow',
    ogimage: items[0] ? esc(img(items[0].image, 1200)) : `${SITE}/images/og-ast.jpg`,
    crumbs: `<a href="/">Home</a> / <a href="/shop/">Shop</a> / <span aria-current="page">${esc(c.name)}</span>`,
    eyebrow: items.length ? `${items.length} ${items.length === 1 ? 'DESIGN' : 'DESIGNS'}` : 'COMING SOON',
    h1: esc(c.h1),
    intro: esc(c.intro),
    body: body + `<section class="sblock alt"><div class="wrap"><p class="others"><strong>More collections:</strong> ${others}</p></div></section>`,
    ld: JSON.stringify(ld).replace(/</g, '\\u003c'),
  });
}

export async function shopRoute(request, env, ctx, url) {
  const p = url.pathname;
  if (p === '/shop') return Response.redirect(`${url.origin}/shop/`, 301);
  if (p === '/shop/template.html') return new Response('Not found', { status: 404 });
  const m = p.match(/^\/shop\/([a-z0-9-]+)\/?$/);
  let c = null;
  if (m) {
    c = COLLECTIONS.find((x) => x.slug === m[1]);
    if (!c) return null; // fall through to static assets / 404
    if (!p.endsWith('/')) return Response.redirect(`${url.origin}/shop/${c.slug}/`, 301);
  } else if (p !== '/shop/') {
    return null;
  }

  const cache = caches.default;
  const key = new Request(`${url.origin}${p}`, { method: 'GET' });
  if (request.method === 'GET') {
    const hit = await cache.match(key);
    if (hit) return hit;
  }
  const html = c ? await collectionPage(env, request, c) : await landing(env, request);
  const res = new Response(html, {
    headers: {
      'content-type': 'text/html; charset=utf-8',
      'cache-control': `public, max-age=300, s-maxage=${TTL}`,
      'x-content-type-options': 'nosniff',
      'referrer-policy': 'strict-origin-when-cross-origin',
    },
  });
  if (request.method === 'GET' && ctx) ctx.waitUntil(cache.put(key, res.clone()));
  return res;
}

// Adds /shop/ and every shop collection that has products to the static sitemap.
export async function sitemap(request, env) {
  const res = await env.ASSETS.fetch(request);
  if (!res.ok) return res;
  let xml = await res.text();
  const lists = await Promise.all(COLLECTIONS.map((c) => collectionProducts(c.handle)));
  const day = new Date().toISOString().slice(0, 10);
  const rows = [`  <url><loc>${SITE}/shop/</loc><lastmod>${day}</lastmod><changefreq>daily</changefreq><priority>0.8</priority></url>`];
  COLLECTIONS.forEach((c, i) => {
    if (lists[i] && lists[i].length) rows.push(`  <url><loc>${SITE}/shop/${c.slug}/</loc><lastmod>${day}</lastmod><changefreq>daily</changefreq><priority>0.7</priority></url>`);
  });
  xml = xml.replace('</urlset>', rows.join('\n') + '\n</urlset>');
  return new Response(xml, { headers: { 'content-type': 'application/xml; charset=utf-8', 'cache-control': 'public, max-age=3600' } });
}

// Homepage: swap the static featured-apparel fallback for live products
// (the in-season collection first, then the newest designs).
export async function homeRoute(request, env, ctx, url) {
  const cache = caches.default;
  const key = new Request(`${url.origin}/__home_v2`, { method: 'GET' });
  const hit = await cache.match(key);
  if (hit) return hit;
  const res = await env.ASSETS.fetch(request);
  if (!res.ok || !(res.headers.get('content-type') || '').includes('text/html')) return res;
  let html = await res.text();
  const now = new Date();
  let items = [];
  for (const c of COLLECTIONS.filter((x) => inSeason(x, now))) {
    const list = await collectionProducts(c.handle);
    if (list && list.length) { items = list; break; }
  }
  if (items.length < 8) items = items.concat((await newest(12)).filter((p) => !items.some((q) => q.handle === p.handle)));
  items = dedupe(items.slice(0, 8), new Set());
  if (items.length >= 4) {
    const cards = items.map((p, i) => {
      const u = `${STORE}/products/${encodeURIComponent(p.handle)}`;
      const price = p.price != null ? `<small>From</small> $${p.price.toFixed(2)}` : '';
      return `<li class="pc"><a href="${u}"><span class="ph"><img src="${esc(img(p.image, 500))}" srcset="${esc(img(p.image, 400))} 400w, ${esc(img(p.image, 600))} 600w" sizes="(max-width:640px) 50vw, 300px" width="500" height="500" alt="${esc(p.title)}${p.image === p.shot ? '' : ' on model'}" loading="lazy" decoding="async"></span><span class="pt">${esc(p.title)}</span><span class="pp">${price}</span></a></li>`;
    }).join('');
    html = html.replace(/<!--FEATURED-->[\s\S]*?<!--\/FEATURED-->/, `<!--FEATURED--><ul class="pgrid">${cards}</ul><!--/FEATURED-->`);
  }
  const out = new Response(html, { headers: { 'content-type': 'text/html; charset=utf-8', 'cache-control': 'public, max-age=300', 'x-content-type-options': 'nosniff', 'referrer-policy': 'strict-origin-when-cross-origin' } });
  if (ctx) ctx.waitUntil(cache.put(key, out.clone()));
  return out;
}
