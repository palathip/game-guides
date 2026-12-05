/* Catalog pages (index.html, controllers/index.html): search + platform filter,
   per-card checklist progress, "continue" row from recently opened cards,
   "/" focuses search. Reads localStorage only; never writes checklist data.
   Progress counts keys "<data-key><item>" === "1", the same keys app.js writes. */
(() => {
  const $ = id => document.getElementById(id);
  const q = $('find'), list = $('guides'), none = $('none'), cnt = $('cnt'), chips = $('chips');
  if (!q || !list) return;
  const cards = [...list.querySelectorAll(':scope > a')];
  const RECENT = list.dataset.recent || '';
  const unit = list.dataset.unit || '';
  const n = t => t.normalize('NFC').toLowerCase();
  const hay = new Map(cards.map(a => [a, n((a.querySelector('.cb') || a).textContent + ' ' + (a.dataset.k || ''))]));
  const ls = {
    g(k) { try { return localStorage.getItem(k); } catch (e) { return null; } },
    s(k, v) { try { localStorage.setItem(k, v); } catch (e) {} }
  };

  /* Search + platform chips */
  const fx = q.parentElement.querySelector('.fx');
  if (fx) fx.addEventListener('click', () => { q.value = ''; apply(); q.focus(); });
  let pf = '', hasRecent = false;
  const apply = () => {
    const v = n(q.value.trim());
    let k = 0;
    for (const a of cards) {
      const okText = !v || hay.get(a).includes(v);
      const okPf = !pf || (' ' + (a.dataset.pf || '') + ' ').includes(' ' + pf + ' ');
      a.hidden = !(okText && okPf);
      if (!a.hidden) k++;
    }
    if (none) none.hidden = k > 0;
    if (cnt) cnt.textContent = k === cards.length ? `${cards.length} ${unit}` : `แสดง ${k} จาก ${cards.length} ${unit}`;
    q.closest('.findw')?.classList.toggle('has', !!q.value);
    if (fx) fx.hidden = !q.value;
    /* The recent row and its grid heading show only for the unfiltered catalog. */
    const r = $('recent'), h = $('allh'), plain = !v && !pf;
    if (r) r.hidden = !(hasRecent && plain);
    if (h) h.hidden = !(hasRecent && plain);
  };
  /* Count is announced only after the visitor filters, never on page load. */
  const live = () => { if (cnt && !cnt.hasAttribute('role')) { cnt.removeAttribute('aria-live'); cnt.setAttribute('role', 'status'); } };
  q.addEventListener('input', () => { live(); apply(); });
  q.addEventListener('keydown', e => { if (e.key === 'Escape') { q.value = ''; apply(); } });
  if (chips) chips.addEventListener('click', e => {
    const b = e.target.closest('button[data-pf]');
    if (!b) return;
    live();
    pf = b.dataset.pf;
    for (const c of chips.querySelectorAll('button[data-pf]')) c.setAttribute('aria-pressed', c === b ? 'true' : 'false');
    apply();
  });
  const reset = $('reset');
  if (reset) reset.addEventListener('click', () => {
    q.value = '';
    chips?.querySelector('button[data-pf=""]')?.click();
    apply();
    q.focus();
  });
  addEventListener('keydown', e => {
    if (e.key !== '/' || e.metaKey || e.ctrlKey || e.altKey) return;
    const t = e.target;
    if (t && (t.isContentEditable || /^(INPUT|TEXTAREA|SELECT)$/.test(t.tagName))) return;
    e.preventDefault();
    q.focus();
  });
  apply();

  /* Checklist progress per card */
  const keys = (() => { try { return Object.keys(localStorage); } catch (e) { return []; } })();
  const done = prefix => keys.reduce((s, k) => s + (k.startsWith(prefix) && ls.g(k) === '1' ? 1 : 0), 0);
  const prog = new Map();
  for (const a of cards) {
    const total = +a.dataset.total || 0, key = a.dataset.key, el = a.querySelector('.pg');
    if (!total || !key || !el) continue;
    const d = Math.min(done(key), total);
    prog.set(a, [d, total]);
    /* Cards with a HUD overline already show the checklist size there, so the footer always reads n/m. */
    el.querySelector('.pgt').textContent = d || a.querySelector('.cb .ov') ? `${d}/${total}` : `เช็กลิสต์ ${total}`;
    el.classList.toggle('on', d > 0);
    el.style.setProperty('--p', (d / total * 100).toFixed(1) + '%');
    el.querySelector('.sr').textContent = d ? `เก็บแล้ว ${d} จาก ${total} รายการ` : `เช็กลิสต์ ${total} รายการ`;
  }

  /* Recently opened (recorded on click from this page) */
  if (!RECENT) return;
  const bySlug = new Map(cards.map(a => [a.dataset.slug, a]));
  const read = () => {
    try {
      const r = JSON.parse(ls.g(RECENT) || '[]');
      return Array.isArray(r) ? r.filter(s => typeof s === 'string' && bySlug.has(s)) : [];
    } catch (e) { return []; }
  };
  list.addEventListener('click', e => {
    const a = e.target.closest('a[data-slug]');
    if (!a) return;
    ls.s(RECENT, JSON.stringify([a.dataset.slug, ...read().filter(s => s !== a.dataset.slug)].slice(0, 3)));
  });
  const box = $('recent'), row = $('rlist');
  const rec = read();
  if (!box || !row || !rec.length) return;
  for (const s of rec) {
    const a = bySlug.get(s), li = document.createElement('li'), l = document.createElement('a');
    l.href = a.getAttribute('href');
    l.dataset.slug = s;
    const img = a.querySelector('.cv img');
    const th = document.createElement('span');
    th.className = 'rth ' + ([...a.querySelector('.cv').classList].find(c => c.startsWith('cv-')) || '');
    th.setAttribute('aria-hidden', 'true');
    if (img) { const i = document.createElement('img'); i.src = img.getAttribute('src'); i.alt = ''; i.width = 160; i.height = 90; i.decoding = 'async'; th.append(i); }
    const tx = document.createElement('span');
    tx.className = 'rtx';
    const b = document.createElement('b');
    b.textContent = a.querySelector('.cb b').textContent;
    const m = document.createElement('span');
    m.className = 'rm';
    const p = prog.get(a);
    m.textContent = !p ? '' : p[0] ? `เก็บแล้ว ${p[0]}/${p[1]}` : `เช็กลิสต์ ${p[1]}`;
    tx.append(b, m);
    l.append(th, tx);
    li.append(l);
    row.append(li);
  }
  row.addEventListener('click', e => {
    const l = e.target.closest('a[data-slug]');
    if (l) ls.s(RECENT, JSON.stringify([l.dataset.slug, ...read().filter(s => s !== l.dataset.slug)].slice(0, 3)));
  });
  hasRecent = true;
  apply();
})();
