/* Unique Custom Upholstery: scroll-sewn needle and thread, opening sequence, quiet autoplay for films. */
(() => {
'use strict';
const root = document.documentElement, reduce = matchMedia('(prefers-reduced-motion: reduce)').matches;
const clamp = (x, a, b) => x < a ? a : x > b ? b : x;

/* ---------- a path that dives in and out of the page ---------- */
// knots: {x, y, hole, front}. A hole flips the path between above and below the surface; `front` lifts the next run over the content.
function makePath(k) {
  const X = [], Y = [], S = [], holes = []; let s = 0;
  const P = i => k[clamp(i, 0, k.length - 1)];
  for (let i = 0; i < k.length - 1; i++) {
    let p0 = P(i - 1), p1 = P(i), p2 = P(i + 1), p3 = P(i + 2);
    if (i === 0) p0 = { x: 2 * p1.x - p2.x, y: 2 * p1.y - p2.y };
    if (i === k.length - 2) p3 = { x: 2 * p2.x - p1.x, y: 2 * p2.y - p1.y };
    const d = (a, b) => Math.max(1e-3, Math.sqrt(Math.hypot(a.x - b.x, a.y - b.y)));
    const t1 = d(p0, p1), t2 = t1 + d(p1, p2), t3 = t2 + d(p2, p3);
    const n = Math.max(4, Math.ceil(Math.hypot(p2.x - p1.x, p2.y - p1.y) / 7));
    if (p1.hole) holes.push({ s, front: !!p1.front });
    for (let j = 0; j < n; j++) {
      const t = t1 + (t2 - t1) * j / n, L = (a, b, u, v) => [(v - t) / (v - u) * a[0] + (t - u) / (v - u) * b[0], (v - t) / (v - u) * a[1] + (t - u) / (v - u) * b[1]];
      const q0 = [p0.x, p0.y], q1 = [p1.x, p1.y], q2 = [p2.x, p2.y], q3 = [p3.x, p3.y];
      const a1 = L(q0, q1, 0, t1), a2 = L(q1, q2, t1, t2), a3 = L(q2, q3, t2, t3), b1 = L(a1, a2, 0, t2), b2 = L(a2, a3, t1, t3), c = L(b1, b2, t1, t2);
      if (X.length) s += Math.hypot(c[0] - X[X.length - 1], c[1] - Y[Y.length - 1]);
      X.push(c[0]); Y.push(c[1]); S.push(s);
      if (j === 0 && p1.hole) holes[holes.length - 1].s = s;
    }
  }
  const len = s, M = []; let m = -1e9; for (const y of Y) M.push(m = Math.max(m + .01, y));
  const runs = []; let a = 0, over = true, front = !!k[0].front;
  for (const h of holes) { runs.push({ a, b: h.s, over, front }); a = h.s; over = !over; front = h.front; }
  runs.push({ a, b: len + 1e4, over, front, open: true });
  const find = (A, v) => { let l = 0, h = A.length - 1; while (l < h) { const c = (l + h) >> 1; A[c] < v ? l = c + 1 : h = c; } return l; };
  const at = s => { const i = clamp(find(S, s), 1, S.length - 1), u = (s - S[i - 1]) / (S[i] - S[i - 1] || 1), w = s < 0 || s > len ? u : clamp(u, 0, 1); return [X[i - 1] + (X[i] - X[i - 1]) * w, Y[i - 1] + (Y[i] - Y[i - 1]) * w]; };
  return { len, runs, at, sForY: y => { const i = find(M, y); return S[i]; }, runAt: s => runs.find(r => s < r.b) || runs[runs.length - 1] };
}

/* ---------- drawing ---------- */
// How high a point floats above the page: zero at every hole, highest mid-run, settling flat once the needle has moved on.
function lift(r, s, tip) {
  const e = r.open ? Math.min(1, (s - r.a) / 160) : Math.sin(Math.PI * clamp((s - r.a) / (r.b - r.a), 0, 1));
  return Math.max(0, e) * Math.exp(-Math.max(0, tip - s) / 420);
}
function place(p, r, s, tip, t, k) {
  const h = lift(r, s, tip), [x, y] = p.at(s);
  const w = (Math.sin(t * .9 + s * .006) * 9 + Math.sin(t * .53 + s * .011) * 5) * k;
  return [x + w * h, y + (Math.cos(t * .7 + s * .008) * 6 - 12) * h * k, h];
}
function strokeRun(c, pts, dx, dy, lw, col) {
  c.beginPath(); pts.forEach((q, i) => { const x = q[0] + dx * q[2], y = q[1] + dy * q[2] + (dy ? 1.5 : 0); i ? c.lineTo(x, y) : c.moveTo(x, y); });
  c.lineWidth = lw; c.strokeStyle = col; c.stroke();
}
function hole(c, x, y, k) {
  c.fillStyle = 'rgba(255,255,255,.28)'; c.beginPath(); c.ellipse(x, y + 1.3 * k, 4.6 * k, 3.4 * k, 0, 0, 7); c.fill();
  c.fillStyle = 'rgba(4,9,14,.88)'; c.beginPath(); c.ellipse(x, y, 4 * k, 2.8 * k, 0, 0, 7); c.fill();
}
function draw(c, p, tip, t, o) { // o: {k, L, y0, y1, front}
  const { k, L } = o; c.lineCap = c.lineJoin = 'round';
  const eye = tip - L * .93;
  for (const r of p.runs) {
    if (r.a > tip) break;
    if (!!r.front !== !!o.front && r.over) continue;
    if (!r.over) {
      if (o.front) continue;
      // under the leather: a soft ridge where the needle travels
      const a = Math.max(r.a, tip - L), b = Math.min(r.b, tip); if (b - a < 6) continue;
      const pts = []; for (let s = a; s <= b; s += 8) { const q = p.at(s); pts.push([q[0], q[1], 0]); }
      const e = pts.length; c.save();
      for (const [dy, w, col] of [[3.5, 13, 'rgba(4,10,16,.10)'], [2.5, 7, 'rgba(4,10,16,.13)'], [-2, 6, 'rgba(255,255,255,.12)'], [-1.5, 2.5, 'rgba(255,255,255,.18)']]) {
        c.beginPath(); for (let i = 0; i < e; i++) { const q = pts[i]; i ? c.lineTo(q[0], q[1] + dy * k) : c.moveTo(q[0], q[1] + dy * k); } c.lineWidth = w * k; c.strokeStyle = col; c.stroke();
      }
      c.restore(); continue;
    }
    // holes at each end of the run
    if (r.a > 0) { const q = p.at(r.a); if (q[1] > o.y0 && q[1] < o.y1) hole(c, q[0], q[1], k); }
    if (!r.open && tip >= r.b) { const q = p.at(r.b); if (q[1] > o.y0 && q[1] < o.y1) hole(c, q[0], q[1], k); }
    // thread
    const b = Math.min(r.b, eye);
    if (b > r.a) {
      const pts = []; const n = Math.max(2, Math.ceil((b - r.a) / 9));
      let any = false; for (let i = 0; i <= n; i++) { const q = place(p, r, r.a + (b - r.a) * i / n, tip, t, k); pts.push(q); if (q[1] > o.y0 && q[1] < o.y1) any = true; }
      if (any) {
        strokeRun(c, pts, 10 * k, 24 * k, 3.4 * k, 'rgba(4,10,16,.26)');
        strokeRun(c, pts, 0, 0, 3.6 * k, '#7d5f2c'); strokeRun(c, pts, 0, 0, 2.5 * k, '#cfae70');
        c.setLineDash([3.2 * k, 4.2 * k]); c.save(); c.translate(-.5 * k, -.6 * k); strokeRun(c, pts, 0, 0, 1.2 * k, '#f6e5bd'); c.restore(); c.setLineDash([]);
      }
    }
    // needle
    const na = Math.max(r.a, tip - L), nb = Math.min(r.b, tip);
    if (nb - na > 1) {
      const N = Math.max(3, Math.ceil((nb - na) / 4)), q = [];
      for (let i = 0; i <= N; i++) { const s = na + (nb - na) * i / N, u = (tip - s) / L, z = place(p, r, s, tip, t, k); // u: 0 tip, 1 tail
        const w = (u < .5 ? 4.3 * Math.pow(u / .5, .62) : u < .8 ? 4.3 : u < .97 ? 4.3 + 1.1 * Math.sin((u - .8) / .17 * Math.PI) : 4.3 * Math.sqrt(Math.max(0, (1.001 - u) / .031))) * k * (1 + .22 * z[2]); q.push([z[0], z[1], z[2], w, u]); }
      const side = (i) => { const a = q[Math.max(0, i - 1)], b = q[Math.min(N, i + 1)], l = Math.hypot(b[0] - a[0], b[1] - a[1]) || 1; return [-(b[1] - a[1]) / l, (b[0] - a[0]) / l]; };
      const body = (f0, f1, dx, dy) => { c.beginPath(); for (let i = 0; i <= N; i++) { const n = side(i), z = q[i], x = z[0] + n[0] * z[3] * f0 + dx * z[2], y = z[1] + n[1] * z[3] * f0 + dy * z[2]; i ? c.lineTo(x, y) : c.moveTo(x, y); } for (let i = N; i >= 0; i--) { const n = side(i), z = q[i]; c.lineTo(z[0] + n[0] * z[3] * f1 + dx * z[2], z[1] + n[1] * z[3] * f1 + dy * z[2]); } c.closePath(); };
      c.fillStyle = 'rgba(4,10,16,.13)'; body(-1.9, 1.9, 15 * k, 34 * k); c.fill(); c.fillStyle = 'rgba(4,10,16,.2)'; body(-1.05, 1.05, 14 * k, 32 * k); c.fill();
      const A = q[0], B = q[N], g = (cs) => { const G = c.createLinearGradient(A[0], A[1], B[0] + .01, B[1] + .01); cs.forEach(([u, col]) => G.addColorStop(u, col)); return G; };
      const gl = .5 + .34 * Math.sin(t * .8 + tip * .004);
      c.fillStyle = '#3c454d'; body(-1, 1, 0, 0); c.fill();
      c.fillStyle = g([[0, '#a9b2b9'], [clamp(gl - .15, .01, .9), '#b9c1c7'], [clamp(gl, .02, .95), '#ffffff'], [clamp(gl + .15, .03, .99), '#b4bcc3'], [1, '#c8cfd4']]); body(-.8, .55, 0, 0); c.fill();
      c.fillStyle = 'rgba(255,255,255,.85)'; body(-.5, -.12, 0, 0); c.fill();
      const ey = q.filter(z => z[4] > .855 && z[4] < .955); // the eye, thread running through it
      if (ey.length > 2) { c.beginPath(); ey.forEach((z, i) => i ? c.lineTo(z[0], z[1]) : c.moveTo(z[0], z[1])); c.lineWidth = 3.1 * k; c.strokeStyle = '#141d25'; c.stroke(); if (r.a < eye) { const e2 = ey.filter(z => z[4] > .9); if (e2.length > 1) { c.beginPath(); e2.forEach((z, i) => i ? c.lineTo(z[0], z[1]) : c.moveTo(z[0], z[1])); c.lineWidth = 2.2 * k; c.strokeStyle = '#e2c99a'; c.stroke(); } } }
    }
  }
}

/* ---------- needle that sews the page as you scroll ---------- */
function sewPage() {
  const main = document.querySelector('main'); if (!main || main.children.length < 2) return;
  const PAD = 260, mk = z => { const c = document.createElement('canvas'); c.className = 'sew'; c.style.zIndex = z; c.setAttribute('aria-hidden', 'true'); document.body.appendChild(c); return c; };
  const cv = [mk(1), mk(10)], cx = cv.map(c => c.getContext('2d'));
  let W, V, D, k, L, dpr, path, tip = 0, y0, y1, shown = [1, 1], CH;
  function build() {
    W = root.clientWidth; V = innerHeight; D = document.body.offsetHeight; const small = W < 760;
    k = small ? .74 : clamp(W / 1440, .85, 1.25); L = small ? 112 : 196 * k;
    CH = Math.min(D, V + PAD * 2); dpr = Math.min(devicePixelRatio || 1, W * CH > 1.6e6 ? 1.5 : 2);
    cv.forEach(c => { const w = Math.round(W * dpr), h = Math.round(CH * dpr); if (c.width !== w || c.height !== h) { c.width = w; c.height = h; c.style.width = W + 'px'; c.style.height = CH + 'px'; } });
    const K = [], R = e => { const r = e.getBoundingClientRect(); return { x: r.left, y: r.top + scrollY, w: r.width, h: r.height }; };
    const add = (r, fx, fy, hole, front) => K.push({ x: r.x + r.w * fx, y: r.y + r.h * fy, hole, front });
    const q = s => { const e = main.querySelector(s); return e && R(e); };
    const hero = R(main.firstElementChild), last = R(main.lastElementChild);
    if (!small && q('.sw') && W > 1000) {
      add(hero, 1.05, .10); add(hero, .83, .20); add(hero, .70, .36); add(hero, .86, .56); add(hero, .74, .76, 1); add(hero, .62, .90, 1); 
      const cr = q('.craft'), sv = q('.craft .svc'), wk = q('.work'), gr = q('.work .reels'), sw = q('.cnc .sw'), vo = q('.voices'), hw = q('.how'), st = q('.how .steps');
      add(cr, .48, .07); add(cr, .515, .24); add(cr, .47, .50, 1);
      K.push({ x: sv.x - 40, y: sv.y + sv.h - 44, hole: 1, front: 1 }, { x: sv.x + sv.w * .17, y: sv.y + sv.h - 14 }, { x: sv.x + sv.w * .40, y: sv.y + sv.h + 50, hole: 1 });
      K.push({ x: W * .62, y: wk.y + 46, hole: 1 }, { x: W * .93, y: wk.y + wk.h * .14 }, { x: gr.x + gr.w + 40, y: gr.y + 40, hole: 1 });
      K.push({ x: gr.x + gr.w + 34, y: gr.y + gr.h * .36, hole: 1 }, { x: gr.x + gr.w * .66, y: gr.y + gr.h * .62 }, { x: gr.x - 30, y: gr.y + gr.h * .90, hole: 1 });
      K.push({ x: sw.x + sw.w * .28, y: sw.y - 34, hole: 1, front: 1 }, { x: sw.x + sw.w * .62, y: sw.y + sw.h * .20 }, { x: sw.x + sw.w * .50, y: sw.y + sw.h * .5, hole: 1 });
      K.push({ x: sw.x + sw.w * .40, y: sw.y + sw.h * .66, hole: 1, front: 1 }, { x: sw.x + sw.w * .62, y: sw.y + sw.h * .88 }, { x: sw.x + sw.w + 38, y: sw.y + sw.h + 34, hole: 1 });
      K.push({ x: W * .86, y: vo.y + 44, hole: 1 }, { x: W * .955, y: vo.y + vo.h * .42 }, { x: W * .93, y: vo.y + vo.h * .74, hole: 1 });
      K.push({ x: W * .70, y: hw.y + 46, hole: 1 }, { x: W * .86, y: hw.y + hw.h * .26 }, { x: W * .74, y: st.y - 22, hole: 1 });
      K.push({ x: W * .42, y: st.y + st.h + 34, hole: 1 });
    } else {
      // calmer weave down the page, always behind the words
      add(hero, 1.08, .10); add(hero, .80, small ? .16 : .24); add(hero, .88, small ? .34 : .5);
      const yA = hero.y + hero.h * .72, yB = last.y + last.h * .08, step = clamp(V * .46, 260, 460), n = Math.max(2, Math.round((yB - yA) / step));
      for (let i = 0; i < n; i++) { const y = yA + (yB - yA) * i / n, sd = i % 2 ? 1 : -1; K.push({ x: W * (.5 + sd * (small ? .462 : .43)), y, hole: 1 }); if (i % 2 === 0) continue; K.push({ x: W * (.5 + sd * .47), y: y + step * .3, hole: 1 }, { x: W * (.5 + sd * .30), y: y + step * .62 }); }
      if (K.filter(p => p.hole).length % 2) K.push({ x: W * .3, y: yB, hole: 1 });
    }
    if (main.querySelector('form')) { // contact page: stay in the margin, clear of the form
      K.length = 3; add(hero, .93, .84, 1); add(last, .955, .10, 1); add(last, .978, .34); add(last, .958, .62);
    } else {
    // finish: the thread rises beside the phone number
    add(last, small ? .16 : .20, .20, 1); const over = K.filter(p => p.hole).length % 2 === 0; if (!over) add(last, small ? .10 : .16, .30, 1);
    add(last, small ? .06 : .14, .48); add(last, small ? .30 : .30, .80); add(last, small ? .70 : .72, .90); add(last, .90, .62);
    }
    // keep y moving down the page until the final flourish
    for (let i = 1; i < K.length - 1; i++) if (K[i].y < K[i - 1].y + 12) K[i].y = K[i - 1].y + 12;
    path = makePath(K);
  }
  const goal = () => { const m = Math.max(1, D - V), p = clamp(scrollY / m, 0, 1); const a = V * (W < 760 ? .27 + .23 * clamp(scrollY / V, 0, 1) : .5);
    const s = path.sForY(a + scrollY + V * .12 * p); const e = clamp((p - .86) / .14, 0, 1); return s + (path.len - s) * e * e * (3 - 2 * e); };
  let T0 = performance.now(), last = T0, fr = 0, settled = 0;
  function frame(now) {
    requestAnimationFrame(frame);
    if (root.classList.contains('intro')) { last = now; return; }
    const dt = Math.min(.05, (now - last) / 1000), g = goal(), gap = g - tip;
    if (Math.abs(gap) < .5 && (fr++ & 1)) return; // half rate while it only hovers
    last = now; tip += gap * (1 - Math.exp(-dt * 4.2)); paint(now / 1000);
  }
  function paint(t) {
    const top = clamp(Math.round(scrollY) - PAD, 0, Math.max(0, D - CH));
    for (let i = 0; i < 2; i++) {
      const o = { k, L, y0: top - 60, y1: top + CH + 60, front: !!i }, on = !i || path.runs.some(r => r.front && r.over && r.a < tip && path.at(r.a)[1] < o.y1 + 400 && path.at(Math.min(r.b, path.len))[1] > o.y0 - 400);
      if (!on && !shown[i]) continue; shown[i] = on; const c = cx[i];
      c.setTransform(1, 0, 0, 1, 0, 0); c.clearRect(0, 0, cv[i].width, cv[i].height); if (!on) continue;
      cv[i].style.transform = `translateY(${top}px)`; c.setTransform(dpr, 0, 0, dpr, 0, -top * dpr); draw(c, path, tip, t, o);
    }
  }
  build(); tip = Math.max(0, goal() - 520);
  let q = 0; const re = () => { cancelAnimationFrame(q); q = requestAnimationFrame(() => { const h = document.body.offsetHeight; if (Math.abs(h - D) < 2 && root.clientWidth === W && Math.abs(innerHeight - V) < 120) return; const rel = goal() - tip; build(); tip = clamp(goal() - rel, 0, path.len); }); };
  new ResizeObserver(re).observe(document.body); addEventListener('resize', re);
  document.fonts && document.fonts.ready.then(() => { D = 0; re(); });
  if (reduce) { const still = () => { tip = goal(); paint(0); }; still(); addEventListener('scroll', still, { passive: true }); }
  else requestAnimationFrame(frame);
  window.__sew = { settle: () => { tip = goal(); paint(performance.now() / 1000); }, get path() { return path; }, get tip() { return tip; } };
}

/* ---------- opening sequence ---------- */
function intro() {
  const box = document.getElementById('opening'); if (!box || !root.classList.contains('intro')) return;
  const c = box.querySelector('canvas'), x = c.getContext('2d'), W = innerWidth, H = innerHeight, dpr = Math.min(devicePixelRatio || 1, 2);
  c.width = W * dpr; c.height = H * dpr;
  const k = clamp(W / 1200, .72, 1.35), L = 210 * k, mid = H / 2, st = clamp(W / 13, 46, 118), K = [];
  const n = Math.ceil((W + 200) / st); K.push({ x: -120, y: mid });
  for (let i = 0; i < n; i++) K.push({ x: i * st + (i % 2 ? st * -.24 : 0) + 8, y: mid + (i % 2 ? 1 : -1) * 1.2, hole: 1 });
  K.push({ x: W + 700, y: mid - 40 });
  const p = makePath(K); let t0 = 0, done = false; const DUR = 2050;
  const end = fast => { if (done) return; done = true; try { sessionStorage.setItem('ucuIntro', '1'); } catch (e) {} box.classList.add('part'); if (fast) box.classList.add('fast'); root.classList.add('opened');
    setTimeout(() => root.classList.remove('intro'), fast ? 250 : 520); setTimeout(() => box.remove(), fast ? 750 : 1500); ['wheel', 'touchmove', 'keydown'].forEach(e => removeEventListener(e, skip)); };
  const skip = () => end(true);
  const go = now => { if (!t0) { t0 = now; box.classList.add('go'); } const u = clamp((now - t0) / DUR, 0, 1), e = u < .5 ? 2 * u * u : 1 - Math.pow(-2 * u + 2, 2) / 2;
    x.setTransform(dpr, 0, 0, dpr, 0, 0); x.clearRect(0, 0, W, H); draw(x, p, e * (W + 120 + L * 1.3), now / 1000, { k, L, y0: -99, y1: H + 99, front: false });
    if (u < 1 && !done) requestAnimationFrame(go); else if (!done) setTimeout(end, 260); };
  box.addEventListener('click', skip); ['wheel', 'touchmove', 'keydown'].forEach(e => addEventListener(e, skip, { passive: true }));
  const start = () => requestAnimationFrame(go);
  document.fonts ? Promise.race([document.fonts.ready, new Promise(r => setTimeout(r, 700))]).then(start) : start();
}

/* ---------- films: play only while on screen ---------- */
function films() {
  const v = [...document.querySelectorAll('video[data-film]')]; if (!v.length || reduce) return;
  const io = new IntersectionObserver(es => es.forEach(e => { const f = e.target; if (e.isIntersecting) { if (!f.src) f.src = (innerWidth < 760 && f.dataset.small) || f.dataset.film; f.play().catch(() => {}); } else if (f.src) f.pause(); }), { rootMargin: '200px 0px' });
  v.forEach(f => { f.muted = true; f.addEventListener('playing', () => f.classList.add('on'), { once: true }); io.observe(f); });
}
intro(); films(); sewPage();
})();
