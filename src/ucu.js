// Unique Custom Upholstery (Fernando's business): uniquecustomupholstery.net is the main address.
// The two .com domains, www and the old preview address redirect to it (301).
// The site's files live in public/ucu/.

export const UCU_PRIMARY = 'uniquecustomupholstery.net';
export const UCU_REDIRECT = new Set([
  'www.uniquecustomupholstery.net',
  'uniquemarineupholstery.com', 'www.uniquemarineupholstery.com',
  'tarponspringsupholstery.com', 'www.tarponspringsupholstery.com',
  'upholstery.americansoldiertech.com',
]);
const DIR = '/ucu';

export async function ucuRoute(request, env, url) {
  if (UCU_REDIRECT.has(url.hostname)) return Response.redirect(`https://${UCU_PRIMARY}${url.pathname}${url.search}`, 301);
  if (url.pathname === '/robots.txt') return new Response(`User-agent: *\nAllow: /\nSitemap: https://${UCU_PRIMARY}/sitemap.xml\n`, { headers: { 'content-type': 'text/plain; charset=utf-8' } });
  const u = new URL(url); u.pathname = DIR + url.pathname;
  let res = await env.ASSETS.fetch(new Request(u, request));
  if (res.status === 404) { const n = new URL(url); n.pathname = DIR + '/404.html'; const r = await env.ASSETS.fetch(n); res = new Response(r.body, { status: 404, headers: r.headers }) }
  // iPhones only play video from servers that answer byte-range requests.
  const range = /\.mp4$/.test(url.pathname) && res.status === 200 && /^bytes=(\d*)-(\d*)$/.exec(request.headers.get('Range') || '');
  if (range && (range[1] || range[2])) {
    const buf = await res.arrayBuffer(), n = buf.byteLength;
    const a = range[1] ? +range[1] : Math.max(0, n - +range[2]), b = range[1] && range[2] ? Math.min(+range[2], n - 1) : n - 1;
    const h = new Headers(res.headers); h.set('Accept-Ranges', 'bytes'); h.set('Cache-Control', 'public, max-age=86400');
    if (a >= n || a > b) { h.set('Content-Range', `bytes */${n}`); return new Response(null, { status: 416, headers: h }); }
    h.set('Content-Range', `bytes ${a}-${b}/${n}`); h.set('Content-Length', String(b - a + 1));
    return new Response(request.method === 'HEAD' ? null : buf.slice(a, b + 1), { status: 206, headers: h });
  }
  const out = new Response(res.body, res);
  if (/\.mp4$/.test(url.pathname) && res.status === 200) out.headers.set('Accept-Ranges', 'bytes');
  const loc = out.headers.get('Location');
  if (loc && loc.startsWith(DIR)) out.headers.set('Location', loc.slice(DIR.length) || '/');
  return out;
}
