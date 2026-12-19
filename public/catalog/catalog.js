(function () {
  var KEY = 'astQuote';
  function load() { try { return JSON.parse(localStorage.getItem(KEY)) || []; } catch (e) { return []; } }
  function save(l) { try { localStorage.setItem(KEY, JSON.stringify(l)); } catch (e) {} badge(); }
  function badge() {
    var l = load(), n = l.reduce(function (s, i) { return s + (i.q || 1); }, 0), fab = document.getElementById('qfab');
    if (!fab) return;
    document.getElementById('qcount').textContent = n;
    fab.hidden = !l.length || location.pathname.indexOf('/catalog/quote') === 0;
  }
  function add(item) {
    var l = load(), f = l.filter(function (i) { return i.m === item.m && i.b === item.b && i.n === item.n; })[0];
    if (f) f.q = (f.q || 1) + 1; else { item.q = 1; l.push(item); }
    save(l);
  }
  function esc(s) { return String(s || '').replace(/[&<>"']/g, function (c) { return { '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c]; }); }

  // Add-to-quote buttons (also on search results, so delegate)
  document.addEventListener('click', function (e) {
    var b = e.target.closest && e.target.closest('.addq');
    if (!b) return;
    add({ n: b.getAttribute('data-n'), b: b.getAttribute('data-b'), m: b.getAttribute('data-m'), p: parseFloat(b.getAttribute('data-p')) || 0 });
    b.textContent = 'Added'; b.classList.add('done');
    setTimeout(function () { b.textContent = 'Add another'; }, 1200);
  });

  function money(v) { return v ? '$' + Number(v).toLocaleString('en-US', { minimumFractionDigits: 2, maximumFractionDigits: 2 }) : 'Quote'; }
  function row(n, b, m, p, extra) {
    return '<tr><td><span class="pn">' + esc(n) + '</span>' + (extra || '') + '</td><td>' + esc(b) + '</td><td class="sku">' + esc(m) + '</td><td class="price">' + money(p) + '</td><td><button type="button" class="addq" data-n="' + esc(n) + '" data-b="' + esc(b) + '" data-m="' + esc(m) + '" data-p="' + (p || '') + '">Add to quote</button></td></tr>';
  }

  // Filter on a category page
  var flt = document.getElementById('flt'), brand = document.getElementById('brand');
  if (flt) {
    var trs = [].slice.call(document.querySelectorAll('table.items tbody tr')), shown = document.getElementById('shown');
    var run = function () {
      var q = flt.value.toLowerCase().trim().split(/\s+/).filter(Boolean), bv = brand.value, n = 0;
      trs.forEach(function (tr) {
        var t = tr.textContent.toLowerCase(), ok = (!bv || tr.children[1].textContent === bv) && q.every(function (w) { return t.indexOf(w) >= 0; });
        tr.hidden = !ok; if (ok) n++;
      });
      shown.textContent = n + ' item' + (n === 1 ? '' : 's');
    };
    flt.addEventListener('input', run); brand.addEventListener('change', run);
  }

  // Search across the whole catalog
  var form = document.getElementById('csearch');
  if (form) {
    var input = document.getElementById('cq'), out = document.getElementById('cresults'), data = null;
    var search = function () {
      var q = input.value.toLowerCase().trim().split(/\s+/).filter(Boolean);
      if (!q.length) { out.innerHTML = ''; return; }
      var go = function () {
        var titles = data[data.length - 1], hits = [];
        for (var i = 0; i < data.length - 1 && hits.length < 200; i++) {
          var r = data[i], t = (r[0] + ' ' + r[1] + ' ' + r[2]).toLowerCase();
          if (q.every(function (w) { return t.indexOf(w) >= 0; })) hits.push(r);
        }
        out.innerHTML = hits.length
          ? '<p class="rcount">' + (hits.length === 200 ? '200+ matches, showing the first 200' : hits.length + ' match' + (hits.length === 1 ? '' : 'es')) + '</p><div class="tbl"><table class="items"><thead><tr><th>Product</th><th>Brand</th><th>Model / SKU</th><th class="price">Price</th><th><span class="sr">Quote</span></th></tr></thead><tbody>' +
            hits.map(function (r) { return row(r[0], r[1], r[2], r[4], ' <a class="incat" href="/catalog/' + r[3] + '/">' + esc(titles[r[3]]) + '</a>'); }).join('') + '</tbody></table></div>'
          : '<p class="rcount">No matches. <a href="/catalog/quote/">Send us the model or spec</a> and we will source it.</p>';
      };
      if (data) go(); else fetch('/catalog/items.json').then(function (r) { return r.json(); }).then(function (d) { data = d; go(); });
    };
    form.addEventListener('submit', function (e) { e.preventDefault(); search(); history.replaceState(null, '', '?q=' + encodeURIComponent(input.value)); });
    var q0 = new URLSearchParams(location.search).get('q');
    if (q0) { input.value = q0; search(); }
  }

  // Quote page
  var list = document.getElementById('qlist');
  if (list) {
    var draw = function () {
      var l = load();
      if (!l.length) { list.innerHTML = '<p class="empty">Your list is empty. <a href="/catalog/">Browse the catalog</a> and choose Add to quote.</p>'; return; }
      list.innerHTML = '<div class="tbl"><table class="items qitems"><thead><tr><th>Product</th><th>Model / SKU</th><th class="price">Price</th><th>Qty</th><th class="price">Total</th><th><span class="sr">Remove</span></th></tr></thead><tbody>' +
        l.map(function (i, k) { return '<tr><td><span class="pn">' + esc(i.n) + '</span><br><small>' + esc(i.b) + '</small></td><td class="sku">' + esc(i.m) + '</td><td class="price">' + money(i.p) + '</td><td><input type="number" min="1" value="' + (i.q || 1) + '" data-k="' + k + '" aria-label="Quantity for ' + esc(i.n) + '"></td><td class="price">' + (i.p ? money(i.p * (i.q || 1)) : 'Quote') + '</td><td><button type="button" class="rm" data-k="' + k + '">Remove</button></td></tr>'; }).join('') +
        '</tbody></table></div>' + (function () { var t = 0, all = true; l.forEach(function (i) { if (i.p) t += i.p * (i.q || 1); else all = false; }); return '<p class="qtotal">Estimated subtotal: <strong>' + money(t) + '</strong>' + (all ? '' : ' plus items priced on quote') + '. Shipping and tax added on your quote.</p>'; })();
    };
    list.addEventListener('change', function (e) { if (e.target.dataset.k != null) { var l = load(); l[e.target.dataset.k].q = Math.max(1, parseInt(e.target.value, 10) || 1); save(l); draw(); } });
    list.addEventListener('click', function (e) { if (e.target.classList.contains('rm')) { var l = load(); l.splice(+e.target.dataset.k, 1); save(l); draw(); } });
    draw();
    document.getElementById('qsend').addEventListener('submit', function (e) {
      e.preventDefault();
      var f = e.target, g = function (n) { return (f.elements[n].value || '').trim(); }, l = load();
      var lines = l.map(function (i) { return (i.q || 1) + ' x ' + i.n + ' (' + i.b + (i.m ? ', ' + i.m : '') + ')' + (i.p ? ' @ ' + money(i.p) : ''); });
      var body = ['Name: ' + g('name'), 'Organization: ' + g('org'), 'Email: ' + g('email'), 'Phone: ' + g('phone'), 'Sector: ' + g('sector'), 'TAA-compliant required: Yes', '', 'Items:'].concat(lines.length ? lines : ['(none listed)'], ['', 'Notes:', g('need')]).join('\n');
      location.href = 'mailto:info@americansoldiertech.com?subject=' + encodeURIComponent('TAA quote request' + (g('org') ? ' for ' + g('org') : '') + ' (' + l.length + ' items)') + '&body=' + encodeURIComponent(body);
    });
  }
  badge();
})();
