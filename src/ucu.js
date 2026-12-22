// Unique Custom Upholstery (Fernando's business): uniquecustomupholstery.net
// The two .com domains (and the old preview address) redirect to the .net.
// Photos and videos come from the shop's own Instagram posts: /api/ingest copies a post's media into KV
// (only for the posts listed in IG_POSTS), and /media/... serves them with range support for video.

export const UCU_PRIMARY = 'uniquecustomupholstery.net';
export const UCU_REDIRECT = new Set([
  'www.uniquecustomupholstery.net',
  'uniquemarineupholstery.com', 'www.uniquemarineupholstery.com',
  'tarponspringsupholstery.com', 'www.tarponspringsupholstery.com',
  'upholstery.americansoldiertech.com',
]);
const DIR = '/ucu';

// Posts from instagram.com/uniquecustomupholstery that the site may copy.
export const IG_POSTS = [
  'DfXrgeapAUo', 'DZFW7vgElsx', 'DVcHjYGja3t', 'DVcGwaxjemH', 'DVYrn9pDb5m', 'DS7qBJEE5Lm',
  'DLFhvvIsfoE', 'DKZtO8yR4uj', 'DJ4-r_MyLBm', 'DIoVLsjsEbJ', 'DIoUu7rsoYa', 'DIm4VILsKQ1',
];

const UA = 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0 Safari/537.36';
const json = (o, s = 200) => new Response(JSON.stringify(o, null, 1), { status: s, headers: { 'content-type': 'application/json; charset=utf-8', 'cache-control': 'no-store' } });

function grab(t, key) {
  const re = new RegExp(key + '\\\\*"\\s*:\\s*\\\\*"(https:[^"]+?)\\\\*"', 'g');
  const out = []; let m;
  while ((m = re.exec(t))) out.push(m[1].replace(/\\+\//g, '/').replace(/\\+u0026/g, '&'));
  const seen = new Set();
  return out.filter(u => { const k = u.split('?')[0].split('/').pop(); if (seen.has(k)) return false; seen.add(k); return true; });
}

async function ingest(env, code, force) {
  if (!IG_POSTS.includes(code)) return { code, error: 'not on the list' };
  if (!force) { const have = await env.UCU_MEDIA.get('idx:' + code, 'json'); if (have) return { code, cached: true, ...have }; }
  const r = await fetch(`https://www.instagram.com/p/${code}/embed/captioned/`, { headers: { 'user-agent': UA, 'accept-language': 'en-US' } });
  if (!r.ok) return { code, error: 'embed ' + r.status };
  const t = await r.text();
  const videos = grab(t, 'video_url'), images = grab(t, 'display_url');
  const cap = (t.match(/class="Caption"[^>]*>([\s\S]*?)<\/div>/) || [])[1] || '';
  const caption = cap.replace(/<a[^>]*class="CaptionUsername"[\s\S]*?<\/a>/, '').replace(/<br\s*\/?>/g, ' ').replace(/<[^>]+>/g, '').replace(/&#039;/g, "'").replace(/&amp;/g, '&').replace(/&quot;/g, '"').replace(/\s+/g, ' ').trim().slice(0, 400);
  const put = async (u, key) => {
    const m = await fetch(u, { headers: { 'user-agent': UA, referer: 'https://www.instagram.com/' } });
    if (!m.ok) return null;
    const buf = await m.arrayBuffer();
    if (buf.byteLength > 24 * 1024 * 1024) return null;
    const ct = m.headers.get('content-type') || (key.endsWith('.mp4') ? 'video/mp4' : 'image/jpeg');
    await env.UCU_MEDIA.put('m/' + key, buf, { metadata: { ct, size: buf.byteLength } });
    return '/media/' + key;
  };
  const item = { code, type: videos.length ? 'video' : 'image', video: null, poster: null, images: [], caption, at: Date.now() };
  if (videos.length) item.video = await put(videos[0], `${code}.mp4`);
  const imgs = images.slice(0, 10);
  for (let i = 0; i < imgs.length; i++) { const k = await put(imgs[i], `${code}-${i}.jpg`); if (k) item.images.push(k) }
  item.poster = item.images[0] || null;
  if (!item.video && !item.images.length) return { code, error: 'no media found', videos: videos.length, images: images.length, len: t.length, title: (t.match(/<title>([^<]*)/) || [])[1], keys: ['video_url', 'display_url', 'contextJSON', 'EmbeddedMedia', 'login'].map(k => k + ':' + (t.split(k).length - 1)).join(' ') };
  await env.UCU_MEDIA.put('idx:' + code, JSON.stringify(item));
  return item;
}

async function media(request, env, key) {
  const { value, metadata } = await env.UCU_MEDIA.getWithMetadata('m/' + key, 'arrayBuffer');
  if (!value) return new Response('Not found', { status: 404 });
  const size = value.byteLength, ct = (metadata && metadata.ct) || 'application/octet-stream';
  const base = { 'content-type': ct, 'accept-ranges': 'bytes', 'cache-control': 'public, max-age=31536000, immutable' };
  const range = request.headers.get('range');
  const m = range && range.match(/bytes=(\d*)-(\d*)/);
  if (m) {
    let start = m[1] === '' ? size - Number(m[2]) : Number(m[1]);
    let end = m[1] !== '' && m[2] !== '' ? Number(m[2]) : size - 1;
    start = Math.max(0, start); end = Math.min(size - 1, end);
    if (start > end) return new Response(null, { status: 416, headers: { 'content-range': `bytes */${size}` } });
    return new Response(value.slice(start, end + 1), { status: 206, headers: { ...base, 'content-range': `bytes ${start}-${end}/${size}`, 'content-length': String(end - start + 1) } });
  }
  return new Response(value, { headers: { ...base, 'content-length': String(size) } });
}

export async function ucuRoute(request, env, url) {
  if (UCU_REDIRECT.has(url.hostname)) return Response.redirect(`https://${UCU_PRIMARY}${url.pathname}${url.search}`, 301);
  const p = url.pathname;
  if (p.startsWith('/media/')) return media(request, env, decodeURIComponent(p.slice(7)));
  if (p === '/api/portfolio') {
    const list = await env.UCU_MEDIA.list({ prefix: 'idx:' });
    const items = (await Promise.all(list.keys.map(k => env.UCU_MEDIA.get(k.name, 'json')))).filter(Boolean);
    items.sort((a, b) => IG_POSTS.indexOf(a.code) - IG_POSTS.indexOf(b.code));
    return new Response(JSON.stringify(items), { headers: { 'content-type': 'application/json', 'cache-control': 'public, max-age=300' } });
  }
  if (p === '/api/ingest') {
    const codes = url.searchParams.get('code') === 'all' ? IG_POSTS : [url.searchParams.get('code')];
    const force = url.searchParams.has('force'), out = [];
    for (const c of codes) { try { out.push(await ingest(env, c, force)) } catch (e) { out.push({ code: c, error: String(e).slice(0, 200) }) } }
    return json(out);
  }
  if (p === '/robots.txt') return new Response(`User-agent: *\nAllow: /\nSitemap: https://${UCU_PRIMARY}/sitemap.xml\n`, { headers: { 'content-type': 'text/plain; charset=utf-8' } });
  const u = new URL(url); u.pathname = DIR + p;
  const res = await env.ASSETS.fetch(new Request(u, request));
  const out = new Response(res.body, res);
  const loc = out.headers.get('Location');
  if (loc && loc.startsWith(DIR)) out.headers.set('Location', loc.slice(DIR.length) || '/');
  return out;
}
