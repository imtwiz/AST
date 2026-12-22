import { shopRoute, sitemap, homeRoute } from './shop.js';

const APPAREL_LIVE = false;
// Routes the hidden tool subdomain to its folder and serves its save-history API.
// Everything else is the normal americansoldiertech.com site.
import { DurableObject } from 'cloudflare:workers';

const TOOL_HOST = 'unique.americansoldiertech.com';
// Unique Custom Upholstery business site (Fernando). Preview host now; add uniquecustomupholstery.com here once its DNS is on Cloudflare.
const UCU_HOSTS = ['upholstery.americansoldiertech.com'];
const UCU_DIR = '/ucu';
const TOOL_DIR = '/stitch-x9q4';
const MAX_BODY = 400000; // bytes per saved record
const MAX_ROWS = 2000;   // oldest records are trimmed past this

// One small SQLite database (a Durable Object) holds every saved DXF/PLT record.
export class StitchHistory extends DurableObject {
  constructor(ctx, env) {
    super(ctx, env);
    this.sql = ctx.storage.sql;
    this.sql.exec('CREATE TABLE IF NOT EXISTS history (id TEXT PRIMARY KEY, t INTEGER NOT NULL, rec TEXT NOT NULL)');
    this.sql.exec('CREATE INDEX IF NOT EXISTS history_t ON history (t DESC)');
  }
  list(limit = 300) {
    return this.sql.exec('SELECT rec FROM history ORDER BY t DESC LIMIT ?', limit).toArray().map(r => JSON.parse(r.rec));
  }
  add(rec) {
    this.sql.exec('INSERT OR REPLACE INTO history (id, t, rec) VALUES (?, ?, ?)', rec.id, rec.t, JSON.stringify(rec));
    this.sql.exec('DELETE FROM history WHERE id NOT IN (SELECT id FROM history ORDER BY t DESC LIMIT ?)', MAX_ROWS);
    return true;
  }
  remove(id) {
    this.sql.exec('DELETE FROM history WHERE id = ?', id);
    return true;
  }
}

const json = (data, status = 200) => new Response(JSON.stringify(data), {
  status, headers: { 'content-type': 'application/json; charset=utf-8', 'cache-control': 'no-store', 'X-Robots-Tag': 'noindex, nofollow' },
});

function clean(r) {
  const s = (v, n) => (typeof v === 'string' ? v.slice(0, n) : '');
  const n = v => (Number.isFinite(+v) ? +v : 0);
  return {
    id: s(r.id, 40).replace(/[^a-z0-9]/gi, '') || Date.now().toString(36),
    t: n(r.t) || Date.now(), fmt: r.fmt === 'plt' ? 'plt' : 'dxf',
    file: s(r.file, 160), title: s(r.title, 120), name: s(r.name, 120),
    stitches: n(r.stitches), seam: n(r.seam), w: n(r.w), h: n(r.h), startAt: n(r.startAt),
    field: s(r.field, 20), state: s(r.state, MAX_BODY),
  };
}

async function historyApi(request, env, url) {
  const db = env.HISTORY.get(env.HISTORY.idFromName('main'));
  if (request.method === 'GET') return json(await db.list());
  const origin = request.headers.get('Origin');
  if (origin && origin !== 'https://' + TOOL_HOST) return json({ error: 'forbidden' }, 403);
  if (request.method === 'POST') {
    const len = +(request.headers.get('content-length') || 0);
    if (len > MAX_BODY + 4000) return json({ error: 'too large' }, 413);
    let body; try { body = await request.json(); } catch { return json({ error: 'bad json' }, 400); }
    if (!body || typeof body !== 'object' || !body.file) return json({ error: 'missing file' }, 400);
    await db.add(clean(body));
    return json({ ok: true }, 201);
  }
  if (request.method === 'DELETE') {
    const id = (url.searchParams.get('id') || '').replace(/[^a-z0-9]/gi, '');
    if (!id) return json({ error: 'missing id' }, 400);
    await db.remove(id);
    return json({ ok: true });
  }
  return json({ error: 'method not allowed' }, 405);
}

export default {
  async fetch(request, env, ctx) {
    const url = new URL(request.url);

    if (UCU_HOSTS.includes(url.hostname)) {
      if (url.pathname === '/robots.txt') return new Response('User-agent: *\nDisallow: /\n', { headers: { 'content-type': 'text/plain; charset=utf-8' } });
      url.pathname = UCU_DIR + url.pathname;
      const res = await env.ASSETS.fetch(new Request(url, request));
      const out = new Response(res.body, res);
      const loc = out.headers.get('Location');
      if (loc && loc.startsWith(UCU_DIR)) out.headers.set('Location', loc.slice(UCU_DIR.length) || '/');
      out.headers.set('X-Robots-Tag', 'noindex, nofollow'); // preview address only
      return out;
    }

    if (url.hostname === TOOL_HOST) {
      if (url.pathname === '/api/history') return historyApi(request, env, url);
      if (url.pathname === '/robots.txt') {
        return new Response('User-agent: *\nDisallow: /\n', { headers: { 'content-type': 'text/plain; charset=utf-8' } });
      }
      url.pathname = TOOL_DIR + url.pathname;
      const res = await env.ASSETS.fetch(new Request(url, request));
      const out = new Response(res.body, res);
      const loc = out.headers.get('Location');
      if (loc && loc.startsWith(TOOL_DIR)) out.headers.set('Location', loc.slice(TOOL_DIR.length) || '/');
      out.headers.set('X-Robots-Tag', 'noindex, nofollow');
      return out;
    }

    // Keep the tool and the upholstery site off the main domain.
    if (url.pathname === TOOL_DIR || url.pathname.startsWith(TOOL_DIR + '/') || url.pathname === UCU_DIR || url.pathname.startsWith(UCU_DIR + '/')) {
      url.pathname = '/__not-found__';
      return env.ASSETS.fetch(new Request(url, request));
    }

    // Apparel is hidden for now (Dec 2026): the homepage is served as-is, the
    // sitemap is the static file, and /shop/ pages go to the TAA catalog.
    // Set APPAREL_LIVE to true to bring the shop pages back (src/shop.js).
    if (APPAREL_LIVE) {
      if ((url.pathname === '/' || url.pathname === '/index.html') && request.method === 'GET') {
        try { return await homeRoute(request, env, ctx, url); } catch (e) { return env.ASSETS.fetch(request); }
      }
      if (url.pathname === '/sitemap.xml') {
        try { return await sitemap(request, env); } catch (e) { return env.ASSETS.fetch(request); }
      }
    }

    if (url.pathname === '/shop' || url.pathname.startsWith('/shop/')) {
      if (!APPAREL_LIVE) return Response.redirect(`${url.origin}/catalog/`, 302);
      try {
        const res = await shopRoute(request, env, ctx, url);
        if (res) return res;
      } catch (e) {
        return Response.redirect('https://shop.americansoldiertech.com/', 302);
      }
    }

    return env.ASSETS.fetch(request);
  },
};
