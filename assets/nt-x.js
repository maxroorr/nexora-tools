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
const applyTheme = t => { H.dataset.theme = t; const m = document.querySelector('meta[name=theme-color]'); if (m) m.content = t === 'dark' ? '#0D0E18' : '#F6F7FB'; $$('.x-theme').forEach(b => { b.setAttribute('aria-pressed', t === 'dark'); b.title = t === 'dark' ? 'Switch To Light Mode' : 'Switch To Dark Mode'; }); };
let theme = qs.get('theme') || store.get('theme', matchMedia('(prefers-color-scheme: dark)').matches ? 'dark' : 'light');
applyTheme(theme);

/* ---------- header controls ---------- */
const hd = $('.hd .hd-top') || $('.hd .wrap');
if (hd && !EMBED) {
  const box = document.createElement('div'); box.className = 'x-ctl';
  box.innerHTML = `<button class="x-btn x-install" hidden title="Install NEXORA Tools As An App" aria-label="Install as app"><svg viewBox="0 0 24 24" width="18" height="18" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round"><path d="M12 3v12m0 0-4.5-4.5M12 15l4.5-4.5M4 17v2a2 2 0 0 0 2 2h12a2 2 0 0 0 2-2v-2"/></svg><span>Install App</span></button>
<button class="x-btn x-lang" title="اردو / English" aria-label="Switch language">اردو</button>
<button class="x-btn x-theme" aria-label="Dark mode"><svg class="moon" viewBox="0 0 24 24" width="18" height="18" fill="currentColor"><path d="M21 12.8A9 9 0 1 1 11.2 3a7 7 0 0 0 9.8 9.8z"/></svg><svg class="sun" viewBox="0 0 24 24" width="18" height="18" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round"><circle cx="12" cy="12" r="4.5"/><path d="M12 2v2m0 16v2M4.9 4.9l1.4 1.4m11.4 11.4 1.4 1.4M2 12h2m16 0h2M4.9 19.1l1.4-1.4M17.7 6.3l1.4-1.4"/></svg></button>`;
  const bgr = hd.querySelector('.burger'); bgr ? hd.insertBefore(box, bgr) : hd.append(box);
  $('.x-theme').onclick = () => { theme = theme === 'dark' ? 'light' : 'dark'; store.set('theme', theme); applyTheme(theme); };
  applyTheme(theme);
  const k = $('.sbox kbd'); if (k) k.textContent = /Mac|iPhone|iPad/.test(navigator.platform) ? '⌘K' : 'Ctrl K';
}

/* ---------- mega menu + mobile drawer ---------- */
const hdr = $('.hd');
if (hdr) {
  const bg = $('.burger'); if (bg) bg.onclick = () => { const o = hdr.classList.toggle('open'); bg.setAttribute('aria-expanded', o); document.body.style.overflow = o ? 'hidden' : ''; };
  $$('.mg-b').forEach(b => b.addEventListener('click', e => { const g = b.parentElement, o = !g.classList.contains('open'); $$('.mg.open').forEach(x => { x.classList.remove('open'); x.querySelector('.mg-b').setAttribute('aria-expanded', false); }); if (o) { g.classList.add('open'); b.setAttribute('aria-expanded', true); } }));
  document.addEventListener('click', e => { if (!e.target.closest('.mg')) $$('.mg.open').forEach(x => x.classList.remove('open')); });
  document.addEventListener('keydown', e => { if (e.key === 'Escape') { $$('.mg.open').forEach(x => x.classList.remove('open')); hdr.classList.remove('open'); document.body.style.overflow = ''; } });
}

/* ---------- ?q= search (sitelinks search box) ---------- */
const QQ = qs.get('q');
if (QQ) addEventListener('load', () => { const i = $('.hero3 .sbox input') || $('.sbox input'); if (i) { i.value = QQ; i.focus(); i.dispatchEvent(new Event('input', { bubbles: true })); } });

/* ---------- Ctrl+K quick search ---------- */
document.addEventListener('keydown', e => {
  if ((e.ctrlKey || e.metaKey) && e.key.toLowerCase() === 'k') { const i = $('.sbox input'); if (i) { e.preventDefault(); i.focus(); i.select(); window.scrollTo({ top: 0, behavior: 'smooth' }); } }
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

/* ---------- Urdu interface ---------- */
const UR = {
  'Math Calculators': 'میتھ کیلکولیٹرز', 'Finance Calculators': 'فنانس کیلکولیٹرز', 'Health & Fitness': 'صحت اور فٹنس', 'Date & Time': 'تاریخ اور وقت', 'Unit Converters': 'یونٹ کنورٹرز', 'Text Tools': 'ٹیکسٹ ٹولز', 'Developer Tools': 'ڈیولپر ٹولز', 'Image Tools': 'تصویر ٹولز', 'PDF Tools': 'پی ڈی ایف ٹولز', 'Generators': 'جنریٹرز', 'Live & Network Tools': 'لائیو اور نیٹ ورک ٹولز', 'Audio & Video Tools': 'آڈیو اور ویڈیو ٹولز', 'YouTube Creator Tools': 'یوٹیوب کریئیٹر ٹولز', 'Pro Studio': 'پرو اسٹوڈیو', 'Business Tools': 'بزنس ٹولز', 'Social Media Tools': 'سوشل میڈیا ٹولز', 'Education & Science': 'تعلیم اور سائنس', 'Pakistan & Islamic Tools': 'پاکستان اور اسلامی ٹولز', 'Everyday Utilities': 'روزمرہ ٹولز',
  'Math': 'میتھ', 'Finance': 'فنانس', 'Health': 'صحت', 'Converters': 'کنورٹرز', 'Text': 'ٹیکسٹ', 'Developer': 'ڈیولپر', 'Image': 'تصویر', 'PDF': 'پی ڈی ایف', 'Live & Network': 'لائیو اور نیٹ ورک', 'Audio & Video': 'آڈیو اور ویڈیو', 'YouTube': 'یوٹیوب', 'Business': 'بزنس', 'Social Media': 'سوشل میڈیا', 'Education': 'تعلیم', 'Pakistan & Islamic': 'پاکستان اور اسلامی', 'Everyday': 'روزمرہ',
  'AI & Pro': 'اے آئی اور پرو', 'SEO & Marketing Tools': 'ایس ای او اور مارکیٹنگ ٹولز', 'SEO': 'ایس ای او', 'Career & Employment Tools': 'کیریئر اور ملازمت کے ٹولز', 'Career': 'کیریئر', 'Construction & Home Calculators': 'تعمیرات اور گھر کے کیلکولیٹرز', 'Construction': 'تعمیرات', 'PDF & Text': 'پی ڈی ایف اور ٹیکسٹ', 'Image & Video': 'تصویر اور ویڈیو', 'Creators': 'کریئیٹرز', 'Calculators': 'کیلکولیٹرز', 'Business & Dev': 'بزنس اور ڈیولپر', 'Learn & Everyday': 'تعلیم اور روزمرہ', 'AI Studio': 'اے آئی اسٹوڈیو', 'Office Suite': 'آفس سویٹ', 'Office': 'آفس', 'Games & Brain Training': 'گیمز اور دماغی تربیت', 'Games': 'گیمز', 'See All': 'سب دیکھیں', 'Newly Added': 'نئے شامل کردہ', 'Newly Added Tools': 'نئے شامل کردہ ٹولز', 'See All New Tools': 'تمام نئے ٹولز دیکھیں', 'New': 'نیا', 'Just Launched': 'ابھی لانچ ہوا', 'Open Tool': 'ٹول کھولیں', 'Most Popular': 'سب سے مقبول', 'A To Z': 'الف سے ی',
  'Your Tools': 'آپ کے ٹولز', 'Pick A Toolbox': 'ٹول باکس منتخب کریں', 'Most Popular Right Now': 'اس وقت سب سے مقبول', 'Trending This Week': 'اس ہفتے ٹرینڈنگ', 'Why People Love NEXORA Tools': 'لوگ نیکسورا ٹولز کیوں پسند کرتے ہیں', 'Get New Tools First': 'نئے ٹولز سب سے پہلے حاصل کریں', 'Every Tool, A To Z': 'تمام ٹولز، الف سے ی تک', 'Request A Tool': 'ٹول کی درخواست کریں', 'Need A Tool We Do Not Have?': 'کوئی ٹول چاہیے جو یہاں نہیں ہے؟',
  'About This Tool': 'اس ٹول کے بارے میں', 'Frequently Asked Questions': 'عام سوالات', 'Related Tools': 'متعلقہ ٹولز', 'Formula': 'فارمولا', 'Home': 'ہوم', 'Favourites': 'پسندیدہ', 'Recently Used': 'حال ہی میں استعمال شدہ',
  'Subscribe Free': 'مفت سبسکرائب کریں', 'Copy': 'کاپی', 'Convert': 'تبدیل کریں', 'Download': 'ڈاؤن لوڈ', 'Reset': 'ری سیٹ', 'Clear': 'صاف کریں', 'Print': 'پرنٹ', 'Upload': 'اپ لوڈ', 'Remove': 'ہٹائیں', 'Start': 'شروع', 'Stop': 'روکیں', 'Generate': 'بنائیں', 'Calculate': 'حساب لگائیں', 'Copy Result': 'نتیجہ کاپی کریں', 'Download PDF': 'پی ڈی ایف ڈاؤن لوڈ', 'Download PNG': 'پی این جی ڈاؤن لوڈ', 'Download Image': 'تصویر ڈاؤن لوڈ', 'Choose A File': 'فائل منتخب کریں', 'Choose Files': 'فائلیں منتخب کریں', 'Choose Another': 'دوسری منتخب کریں', 'Undo': 'واپس', 'Pause': 'وقفہ', 'Play': 'چلائیں', 'Send Request': 'درخواست بھیجیں', 'Send': 'بھیجیں',
  'Share': 'شیئر', 'Print / PDF': 'پرنٹ / پی ڈی ایف', 'Embed': 'ایمبیڈ', 'Was this tool helpful?': 'کیا یہ ٹول مددگار تھا؟', '👍 Yes': '👍 جی ہاں', '👎 No': '👎 نہیں', 'Install App': 'ایپ انسٹال کریں',
  'About': 'ہمارے بارے میں', 'Contact': 'رابطہ', 'Privacy Policy': 'پرائیویسی پالیسی', 'Terms Of Use': 'استعمال کی شرائط', 'Sitemap': 'سائٹ میپ', 'Filter Tools': 'ٹولز فلٹر کریں', 'All': 'سب',
  'or drag and drop here. Files stay on your device — nothing is uploaded.': 'یا یہاں ڈریگ کریں۔ فائلیں آپ کے ڈیوائس پر رہتی ہیں — کچھ بھی اپ لوڈ نہیں ہوتا۔',
  'Your favourites and recently used tools, saved on this device.': 'آپ کے پسندیدہ اور حال ہی میں استعمال شدہ ٹولز، اسی ڈیوائس پر محفوظ۔',
  'The tools people opened most in the last 7 days.': 'پچھلے 7 دنوں میں سب سے زیادہ کھولے گئے ٹولز۔',
};
const PAT = [[/^How To Use The (.+)$/, 'استعمال کا طریقہ: $1'], [/^All (.+) Tools$/, 'تمام $1 ٹولز'], [/^(\d+) Tools$/, '$1 ٹولز'], [/^(\d+) tools$/, '$1 ٹولز'], [/^Open (.+)$/, '$1 کھولیں'], [/^Search ([\d,]+)\+ free tools$/, '$1+ مفت ٹولز تلاش کریں']];
let lang = store.get('lang', 'en');
const orig = new WeakMap(), origPh = new WeakMap();
const tr2 = s => { const t = s.trim(); if (!t) return null; if (UR[t]) return s.replace(t, UR[t]); for (const [re, r] of PAT) if (re.test(t)) { const v = t.replace(re, r).replace(/\$1/g, ''); const m = t.match(re); return s.replace(t, v.replace(m[1], UR[m[1]] || m[1])); } return null; };
const walk = (root) => {
  const w = document.createTreeWalker(root, NodeFilter.SHOW_TEXT, { acceptNode: n => n.parentElement && !n.parentElement.closest('script,style,textarea,.x-modal pre,code,.paper,#doc,#ed,[contenteditable]') ? NodeFilter.FILTER_ACCEPT : NodeFilter.FILTER_REJECT });
  const L = []; while (w.nextNode()) L.push(w.currentNode);
  L.forEach(n => { const v = tr2(n.nodeValue); if (v) { if (!orig.has(n)) orig.set(n, n.nodeValue); n.nodeValue = v; n.parentElement.classList.add('ur'); } });
  root.querySelectorAll && root.querySelectorAll('input[placeholder]').forEach(i => { const v = tr2(i.placeholder); if (v) { origPh.set(i, i.placeholder); i.placeholder = v; } });
};
let obs = null;
const setLang = l => {
  lang = l; store.set('lang', l); H.lang = l === 'ur' ? 'ur' : 'en'; H.classList.toggle('lang-ur', l === 'ur');
  $$('.x-lang').forEach(b => b.textContent = l === 'ur' ? 'English' : 'اردو');
  if (l === 'ur') {
    if (!document.getElementById('x-ur-font')) { const k = document.createElement('link'); k.id = 'x-ur-font'; k.rel = 'stylesheet'; k.href = 'https://fonts.googleapis.com/css2?family=Noto+Nastaliq+Urdu:wght@500;700&display=swap'; document.head.append(k); }
    walk(document.body);
    obs = obs || new MutationObserver(ms => { if (lang !== 'ur') return; ms.forEach(m => m.addedNodes.forEach(n => { if (n.nodeType === 1 && !n.closest('.paper,#doc,#ed,[contenteditable]')) walk(n); })); });
    obs.observe(document.body, { childList: true, subtree: true });
  } else {
    obs && obs.disconnect();
    const w = document.createTreeWalker(document.body, NodeFilter.SHOW_TEXT); while (w.nextNode()) { const n = w.currentNode; if (orig.has(n)) { n.nodeValue = orig.get(n); n.parentElement && n.parentElement.classList.remove('ur'); } }
    $$('input[placeholder]').forEach(i => { if (origPh.has(i)) i.placeholder = origPh.get(i); });
  }
};
document.addEventListener('click', e => { if (e.target.closest('.x-lang')) setLang(lang === 'ur' ? 'en' : 'ur'); });
if (lang === 'ur') setLang('ur');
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
