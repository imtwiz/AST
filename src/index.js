// Routes the hidden tool subdomain to its folder; everything else is the normal site.
const TOOL_HOST = 'unique.americansoldiertech.com';
const TOOL_DIR = '/stitch-x9q4';

export default {
  async fetch(request, env) {
    const url = new URL(request.url);

    if (url.hostname === TOOL_HOST) {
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

    // Keep the tool off the main domain.
    if (url.pathname === TOOL_DIR || url.pathname.startsWith(TOOL_DIR + '/')) {
      url.pathname = '/__not-found__';
      return env.ASSETS.fetch(new Request(url, request));
    }

    return env.ASSETS.fetch(request);
  },
};
