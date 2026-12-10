/* NEXORA Tools — site features: dark mode, Urdu interface, Ctrl+K, install as app, share links, embed, print, feedback, tool requests, trending. */
(() => {
const N = window.NT, $ = N.$, $$ = N.$$, esc = N.esc, store = N.store, ROOT = document.body.dataset.root || '/', API = window.NT_API || '';
const page = document.body.dataset.tool || '';
const qs = new URLSearchParams(location.search);
const H = document.documentElement;

/* ---------- embed mode ---------- */
const EMBED = qs.has('embed');
if (EMBED) {
  H.classList.add('embed');
  const a = document.createElement('a'); a.className = 'embed-by'; a.href = location.origin + location.pathname; a.target = '_blank'; a.rel = 'noopener';
  a.innerHTML = `<img src="${ROOT}assets/nexora-logo.png" width="16" height="17" alt=""> Free tool by <b>NEXORA Tools</b>`; document.body.append(a);
}

/* ---------- theme ---------- */
const applyTheme = t => { H.dataset.theme = t; const m = document.querySelector('meta[name=theme-color]'); if (m) m.content = t === 'dark' ? '#0D0E18' : '#FFFFFF'; $$('.x-theme').forEach(b => { b.setAttribute('aria-pressed', t === 'dark'); b.title = t === 'dark' ? 'Switch To Light Mode' : 'Switch To Dark Mode'; }); };
let theme = qs.get('theme') || store.get('theme', 'light');
applyTheme(theme);

/* ---------- header controls ---------- */
const hd = $('.hd .hd-top') || $('.hd .wrap');
if (hd && !EMBED) {
  const box = document.createElement('div'); box.className = 'x-ctl';
  box.innerHTML = `<button class="x-btn x-install" hidden title="Install NEXORA Tools As An App" aria-label="Install as app"><svg viewBox="0 0 24 24" width="18" height="18" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round"><path d="M12 3v12m0 0-4.5-4.5M12 15l4.5-4.5M4 17v2a2 2 0 0 0 2 2h12a2 2 0 0 0 2-2v-2"/></svg><span>Install App</span></button>
<button class="x-btn x-theme" aria-label="Dark mode"><svg class="moon" viewBox="0 0 24 24" width="18" height="18" fill="currentColor"><path d="M21 12.8A9 9 0 1 1 11.2 3a7 7 0 0 0 9.8 9.8z"/></svg><svg class="sun" viewBox="0 0 24 24" width="18" height="18" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round"><circle cx="12" cy="12" r="4.5"/><path d="M12 2v2m0 16v2M4.9 4.9l1.4 1.4m11.4 11.4 1.4 1.4M2 12h2m16 0h2M4.9 19.1l1.4-1.4M17.7 6.3l1.4-1.4"/></svg></button>`;
  const bgr = hd.querySelector('.burger'); bgr ? hd.insertBefore(box, bgr) : hd.append(box);
  $('.x-theme').onclick = () => { theme = theme === 'dark' ? 'light' : 'dark'; store.set('theme', theme); applyTheme(theme); };
  applyTheme(theme);
  const k = $('.sbox kbd'); if (k) k.textContent = /Mac|iPhone|iPad/.test(navigator.platform) ? '⌘K' : 'Ctrl K';
}

/* ---------- sidebar (drawer on small screens) ---------- */
const bg = $('.burger');
const sbOpen = o => { document.body.classList.toggle('open-sb', o); bg && bg.setAttribute('aria-expanded', o); };
if (bg) bg.onclick = () => sbOpen(!document.body.classList.contains('open-sb'));
$('#scrim') && ($('#scrim').onclick = () => sbOpen(false));
document.addEventListener('keydown', e => { if (e.key === 'Escape') sbOpen(false); });
{ const cur = $('.sb [aria-current=page]'); if (cur && cur.offsetTop > innerHeight - 120) $('.sb').scrollTop = cur.offsetTop - 200; }

/* ---------- recently used (sidebar) ---------- */
{ const r = store.get('recent', []).slice(0, 5), box = $('#sb-recent');
  if (box && r.length) { box.hidden = false; $('#sb-recent-l').innerHTML = r.map(t => `<a class="sb-l" href="${ROOT}${t.u}"><i class="em s"><svg class="i"><use href="/assets/icons.svg?v=6.1.1#clock"/></svg></i><span>${esc(t.n)}</span></a>`).join(''); } }

/* ---------- surprise me ---------- */
$('#lucky') && ($('#lucky').onclick = async () => { try { const L = await fetch(ROOT + 'search.json').then(r => r.json()); const t = L[Math.floor(Math.random() * L.length)]; location.href = ROOT + t.u; } catch { location.href = ROOT + 'all/'; } });

/* ---------- favourites page ---------- */
if ($('#fav-grid')) {
  const cardH = t => `<a class="card" href="${ROOT}${t.u}"><span><b>${esc(t.n)}</b></span></a>`;
  const f = store.get('fav', []), r = store.get('recent', []);
  $('#fav-grid').innerHTML = f.map(cardH).join(''); $('#fav-none').hidden = !!f.length;
  $('#rec-grid').innerHTML = r.map(cardH).join(''); $('#rec-none').hidden = !!r.length;
}

/* ---------- back to top + reading progress + share ---------- */
{ const top = $('#top'), rp = $('#rp'); let tick = 0;
  const on = () => { tick = 0; const y = scrollY; top && top.classList.toggle('on', y > 700); if (rp) { const h = document.documentElement.scrollHeight - innerHeight; rp.style.width = (h > 0 ? Math.min(100, y / h * 100) : 0) + '%'; } };
  addEventListener('scroll', () => { if (!tick) tick = requestAnimationFrame(on); }, { passive: true });
  top && (top.onclick = () => scrollTo({ top: 0, behavior: 'smooth' })); }
document.addEventListener('click', e => { const b = e.target.closest('[data-share=copy]'); if (b) N.copy(location.href.split('#')[0], 'Link Copied'); });

/* ---------- ?q= search (sitelinks search box) ---------- */
const QQ = qs.get('q');
if (QQ) addEventListener('load', () => { const i = $('.hero .sbox input') || $('.sbox input'); if (i) { i.value = QQ; i.focus(); i.dispatchEvent(new Event('input', { bubbles: true })); } });

/* ---------- Ctrl+K quick search ---------- */
document.addEventListener('keydown', e => {
  if ((e.ctrlKey || e.metaKey) && e.key.toLowerCase() === 'k') { const i = $('.sbox input'); if (i) { e.preventDefault(); i.focus(); i.select();  } }
});

/* ---------- install as app (PWA) ---------- */
if ('serviceWorker' in navigator && location.protocol === 'https:') addEventListener('load', () => navigator.serviceWorker.register(ROOT + 'sw.js').catch(() => {}));
let deferred = null;
addEventListener('beforeinstallprompt', e => { e.preventDefault(); deferred = e; $$('.x-install').forEach(b => b.hidden = false); });
document.addEventListener('click', async e => { if (!e.target.closest('.x-install') || !deferred) return; deferred.prompt(); const r = await deferred.userChoice; if (r.outcome === 'accepted') N.toast('NEXORA Tools installed — open it from your home screen'); deferred = null; $$('.x-install').forEach(b => b.hidden = true); });
addEventListener('appinstalled', () => $$('.x-install').forEach(b => b.hidden = true));

/* ---------- modal helper ---------- */
const modal = (title, html) => {
  const d = document.createElement('dialog'); d.className = 'x-modal';
  d.innerHTML = `<form method="dialog" class="x-mh"><h2>${title}</h2><button class="x-x" aria-label="Close">✕</button></form><div class="x-mb">${html}</div>`;
  document.body.append(d); d.addEventListener('close', () => d.remove()); d.addEventListener('click', e => { if (e.target === d) d.close(); }); d.showModal(); return d;
};
const post = (path, body) => fetch(API + path, { method: 'POST', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify(body) }).then(r => r.json());

/* ---------- tool request ---------- */
const requestForm = (id) => `<form class="x-req" id="${id}"><label class="fld"><span>Which tool do you need?</span><textarea class="inp" name="tool" required minlength="3" maxlength="500" placeholder="For example: Convert HEIC photos to PDF in one go" style="min-height:90px"></textarea></label><label class="fld"><span>Your Email (Optional — We Will Tell You When It Is Live)</span><input class="inp" type="email" name="email" placeholder="you@example.com" autocomplete="email"></label><button class="btn" type="submit">Send Request</button><p class="small x-msg" aria-live="polite" style="margin-top:8px"></p></form>`;
const bindReq = f => f.addEventListener('submit', async e => {
  e.preventDefault(); const m = f.querySelector('.x-msg'), b = f.querySelector('button'); b.disabled = true; m.textContent = 'Sending…';
  try { const r = await post('/request', { tool: f.tool.value, email: f.email.value }); if (r.ok) { m.textContent = 'Thank you! Your request has reached our team.'; f.reset(); } else m.textContent = r.error || 'Could not send. Please try again.'; } catch { m.textContent = 'Could not send. Please check your connection.'; }
  b.disabled = false;
});
document.addEventListener('click', e => { const b = e.target.closest('[data-x-request]'); if (!b) return; e.preventDefault(); const d = modal('Request A Tool', `<p class="mute small" style="margin-bottom:12px">Tell us what you need — we build the most requested tools first, free for everyone.</p>${requestForm('x-req-m')}`); bindReq(d.querySelector('form.x-req')); });
$$('form.x-req').forEach(bindReq);

/* ---------- tool page action bar ---------- */
const tray = $('.tray') || $('#tool-in') || $('main .pane');
const thead = $('.thead');
if (page && thead && !EMBED) {
  const bar = document.createElement('div'); bar.className = 'x-actions';
  bar.innerHTML = `<button class="x-a" data-a="share" title="Copy a link that opens this tool with your current inputs"><svg viewBox="0 0 24 24" width="17" height="17" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round"><circle cx="18" cy="5" r="3"/><circle cx="6" cy="12" r="3"/><circle cx="18" cy="19" r="3"/><path d="m8.6 13.5 6.8 4M15.4 6.5l-6.8 4"/></svg>Share</button>
<button class="x-a" data-a="print" title="Print or save the result as PDF"><svg viewBox="0 0 24 24" width="17" height="17" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linejoin="round"><path d="M6 9V3h12v6M6 18H4a2 2 0 0 1-2-2v-5a2 2 0 0 1 2-2h16a2 2 0 0 1 2 2v5a2 2 0 0 1-2 2h-2"/><path d="M6 14h12v7H6z"/></svg>Print / PDF</button>
<button class="x-a" data-a="embed" title="Add this free tool to your website"><svg viewBox="0 0 24 24" width="17" height="17" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round"><path d="m16 18 6-6-6-6M8 6l-6 6 6 6"/></svg>Embed</button>
<button class="x-a" data-x-request title="Ask us to build a tool"><svg viewBox="0 0 24 24" width="17" height="17" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round"><path d="M12 5v14M5 12h14"/></svg>Request A Tool</button>`;
  thead.after(bar);
  bar.addEventListener('click', e => {
    const b = e.target.closest('[data-a]'); if (!b) return; const a = b.dataset.a;
    if (a === 'share') {
      const st = {}; $$('main input, main select, main textarea').forEach(el => { if (!el.id || el.closest('.sbox,.subscribe,.x-req,.x-fb') || el.type === 'file' || el.type === 'password') return; const v = el.type === 'checkbox' ? (el.checked ? 1 : 0) : el.value; if (String(v).length <= 2000) st[el.id] = v; });
      let u = location.origin + location.pathname;
      if (Object.keys(st).length) u += '#v=' + btoa(unescape(encodeURIComponent(JSON.stringify(st)))).replace(/=+$/, '');
      if (u.length > 6000) u = location.origin + location.pathname;
      if (navigator.share && matchMedia('(pointer:coarse)').matches) navigator.share({ title: document.body.dataset.name + ' — NEXORA Tools', url: u }).catch(() => {});
      else { N.copy(u); N.toast('Link copied — it opens this tool with your current inputs'); }
    } else if (a === 'print') window.print();
    else if (a === 'embed') {
      const url = location.origin + location.pathname + '?embed=1';
      const code = `<iframe src="${url}" width="100%" height="720" style="border:0;border-radius:16px;max-width:980px" loading="lazy" title="${esc(document.body.dataset.name)} by NEXORA Tools"></iframe>`;
      const d = modal('Embed This Tool', `<p class="mute small">Add <b>${esc(document.body.dataset.name)}</b> to your website or blog for free. Paste this code where you want it to appear.</p><div class="row" style="margin:12px 0"><label class="small row" style="gap:6px">Height <input class="inp" id="x-eh" type="number" value="720" step="20" style="width:100px"></label><label class="small row" style="gap:6px"><input type="checkbox" id="x-ed" style="width:18px;height:18px"> Dark theme</label></div><textarea class="inp" id="x-ec" readonly style="min-height:120px;font:13px/1.5 ui-monospace,monospace">${esc(code)}</textarea><button class="btn" id="x-ecp" style="margin-top:10px">Copy Embed Code</button>`);
      const upd = () => { d.querySelector('#x-ec').value = `<iframe src="${url}${d.querySelector('#x-ed').checked ? '&theme=dark' : ''}" width="100%" height="${+d.querySelector('#x-eh').value || 720}" style="border:0;border-radius:16px;max-width:980px" loading="lazy" title="${esc(document.body.dataset.name)} by NEXORA Tools"></iframe>`; };
      d.addEventListener('input', upd); d.querySelector('#x-ecp').onclick = () => { N.copy(d.querySelector('#x-ec').value); N.toast('Embed code copied'); };
    }
  });

  /* feedback (end of the tool area) */
  const fb = document.createElement('div'); fb.className = 'x-fb';
  const voted = store.get('fbv', {})[page];
  fb.innerHTML = `<span>Was this tool helpful?</span><button class="x-a" data-v="1" aria-pressed="${voted === 1}">👍 Yes</button><button class="x-a" data-v="-1" aria-pressed="${voted === -1}">👎 No</button><form class="x-fbn" hidden><input class="inp" name="note" maxlength="600" placeholder="Tell us what to improve (optional)"><button class="btn sm">Send</button></form><span class="small mute x-fbm"></span>`;
  const anchor = $('.guide') || $('main');
  anchor.before(fb);
  fb.addEventListener('click', async e => {
    const b = e.target.closest('[data-v]'); if (!b) return; const v = +b.dataset.v, m = store.get('fbv', {});
    if (m[page] === v) return; m[page] = v; store.set('fbv', m); $$('.x-fb [data-v]').forEach(x => x.setAttribute('aria-pressed', +x.dataset.v === v));
    post('/feedback', { t: '/' + page, v }).catch(() => {}); fb.querySelector('.x-fbn').hidden = false; fb.querySelector('.x-fbm').textContent = v > 0 ? 'Thanks! Glad it helped.' : 'Sorry about that — tell us what went wrong.'; fb.querySelector('.x-fbn input').focus();
  });
  fb.querySelector('.x-fbn').addEventListener('submit', e => { e.preventDefault(); const n = e.target.note.value.trim(); if (!n) return; post('/feedback', { t: '/' + page, v: 0, note: n }).catch(() => {}); e.target.hidden = true; fb.querySelector('.x-fbm').textContent = 'Thank you — your message has been sent to our team.'; });

  /* restore shared inputs */
  const hv = location.hash.match(/^#v=([\w+/-]+)/);
  if (hv) {
    let st = null; try { st = JSON.parse(decodeURIComponent(escape(atob(hv[1])))); } catch {}
    if (st) { const apply = (n) => { let ok = 0; for (const [id, v] of Object.entries(st)) { const el = document.getElementById(id); if (!el) continue; ok++; if (el.type === 'checkbox') el.checked = !!+v; else el.value = v; el.dispatchEvent(new Event('input', { bubbles: true })); el.dispatchEvent(new Event('change', { bubbles: true })); } if (!ok && n < 10) setTimeout(() => apply(n + 1), 250); };
      setTimeout(() => apply(0), 150); }
  }
}

/* ---------- trending (home) ---------- */
const tr = $('#trend');
if (tr && API) {
  Promise.all([fetch(API + '/trending').then(r => r.json()), fetch(ROOT + 'search.json').then(r => r.json())]).then(([t, idx]) => {
    const by = Object.fromEntries(idx.map(x => ['/' + x.u, x]));
    const list = (t.tools || []).map(x => by[x.p]).filter(Boolean).slice(0, 10);
    if (list.length < 3) return;
    tr.hidden = false;
    $('#trend-list').innerHTML = list.map((x, i) => `<a class="x-tr" href="${ROOT}${x.u}"><b>${i + 1}</b><span><span class="n">${esc(x.n)}</span><span class="small mute">${esc(x.cn)}</span></span><i style="background:var(--k-${x.c})"></i></a>`).join('');
  }).catch(() => {});
}

})();

/* relative "added" labels: stay correct between deploys */
(function () {
  const now = new Date(), day = d => Math.floor((d.getTime() + 5 * 36e5) / 864e5);
  document.querySelectorAll('.when[data-t]').forEach(el => {
    const d = new Date(el.dataset.t); if (isNaN(d)) return;
    const n = day(now) - day(d);
    if (n <= 0) el.textContent = 'Added Today'; else if (n === 1) el.textContent = 'Added Yesterday'; else if (n < 30) el.textContent = 'Added ' + n + ' Days Ago';
    if (n > 14) { const b = el.closest('.card'); b && b.querySelector('.new') && b.querySelector('.new').remove(); }
  });
})();
