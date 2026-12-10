/* NEXORA Tools — optional accounts, the personal workspace and tool reviews. Every tool still works without signing in. */
(() => {
const N = window.NT; if (!N) return;
const $ = N.$, $$ = N.$$, esc = N.esc, store = N.store, toast = N.toast, ROOT = document.body.dataset.root || '/', API = window.NT_API || '';
const acct = () => store.get('acct', null);
const api = async (path, opt = {}) => {
  const a = acct(), h = {}; if (opt.body) h['Content-Type'] = 'application/json'; if (a) h.Authorization = 'Bearer ' + a.token;
  const r = await fetch(API + path, { method: opt.method || (opt.body ? 'POST' : 'GET'), headers: h, body: opt.body ? JSON.stringify(opt.body) : undefined });
  const d = await r.json().catch(() => ({}));
  if (r.status === 401 && a && !opt.keep) { store.set('acct', null); head(); }
  if (!r.ok) throw new Error(d.error || 'Something went wrong. Please try again.');
  return d;
};
const flag = c => /^[A-Z]{2}$/.test(c || '') && c !== 'XX' && c !== 'T1' ? `<img class="fl" src="https://flagcdn.com/24x18/${c.toLowerCase()}.png" srcset="https://flagcdn.com/48x36/${c.toLowerCase()}.png 2x" width="24" height="18" alt="" loading="lazy">` : '';
const icon = c => `<i class="em" aria-hidden="true"><svg class="i"><use href="/assets/icons.svg?v=6.3.0#${/^[a-z]{2,12}$/.test(c || '') ? c : 'gen'}"/></svg></i>`;
const stars = n => `<span class="stars" role="img" aria-label="${n} out of 5 stars">${'★'.repeat(Math.round(n))}<i>${'★'.repeat(5 - Math.round(n))}</i></span>`;

/* ---------- header button ---------- */
function head() {
  const b = $('#acct'); if (!b) return; const a = acct();
  b.href = ROOT + (a ? 'workspace/' : 'account/');
  b.innerHTML = a ? `<span class="ava">${esc((a.user.name || '?')[0].toUpperCase())}</span><span class="al">My Workspace</span>` : '<svg class="i"><use href="/assets/icons.svg?v=6.3.0#user"/></svg><span class="al">Sign In</span>';
  b.classList.toggle('in', !!a);
  const x = $('.x-ctl'); if (x && b.parentNode !== x) x.prepend(b);
}
head();

/* ---------- sync ---------- */
let syncT;
const say = s => $$('[data-sync]').forEach(e => { e.textContent = s; });
const adopt = (lists, ts) => { N.ws.save({ lists }, true); const w = store.get('ws'); w.ts = ts; store.set('ws', w); store.set('ws_sync', ts); };
const push = async () => { if (!acct()) return; try { say('Saving…'); const w = N.ws.get(), r = await api('/workspace', { method: 'PUT', body: { lists: w.lists } }); w.ts = r.ts; store.set('ws', w); store.set('ws_sync', r.ts); say('Saved To Your Account'); } catch (e) { say('Could Not Save. Will Try Again.'); } };
const merge = (a, b) => { const out = a.lists.map(l => ({ ...l, items: [...l.items] })); b.lists.forEach(l => { const m = out.find(x => x.id === l.id) || out.find(x => x.name === l.name); if (!m) { if (l.items.length) out.push(l); } else l.items.forEach(t => { if (!m.items.some(x => x.u === t.u)) m.items.push(t); }); }); return out; };
const pull = async first => {
  if (!acct()) return;
  try {
    const r = await api('/workspace'), loc = N.ws.get(), last = store.get('ws_sync', 0);
    if (!r.data) { if (loc.lists.some(l => l.items.length)) await push(); else store.set('ws_sync', 0); }
    else if (first) { N.ws.save({ lists: merge(r.data, loc) }, true); await push(); }
    else if (r.ts > last) { if (loc.ts > last) { N.ws.save({ lists: merge(r.data, loc) }, true); await push(); } else adopt(r.data.lists, r.ts); }
    else if (loc.ts > last) await push();
    store.set('ws_pull', Date.now()); document.dispatchEvent(new CustomEvent('nt:ws-pulled'));
  } catch (e) {}
};
document.addEventListener('nt:ws', () => { clearTimeout(syncT); if (acct()) syncT = setTimeout(push, 800); });
const signOut = async () => { try { await api('/auth/logout', { method: 'POST', keep: 1 }); } catch (e) {} store.set('acct', null); store.set('ws_sync', 0); head(); };

/* ---------- workspace page ---------- */
const app = $('#ws-app');
if (app) {
  let cur = store.get('ws_cur', ''), edit = false, index = null, drag = -1, armed = false;
  const W = () => N.ws.get(), L = w => w.lists.find(l => l.id === cur) || w.lists[0];
  const idx = async () => index || (index = await fetch(ROOT + 'search.json').then(r => r.json()).catch(() => []));
  app.innerHTML = `<div class="ws-acct" id="ws-acct"></div>
<div class="ws-add"><label class="sbox ws-s" for="ws-q"><svg class="i"><use href="/assets/icons.svg?v=6.3.0#grid"/></svg><input id="ws-q" type="search" placeholder="Add A Tool: Start Typing Its Name" autocomplete="off" aria-label="Add a tool to your workspace"><div class="sres" id="ws-r" role="listbox"></div></label></div>
<div class="ws-tabs" id="ws-tabs"></div>
<div class="ws-bar"><input class="inp" id="ws-f" type="search" placeholder="Filter This Collection" aria-label="Filter this collection"><span class="ws-sp"></span><button class="btn ghost sm" type="button" id="ws-edit">Arrange</button><button class="btn ghost sm" type="button" id="ws-ren">Rename</button><button class="btn ghost sm" type="button" id="ws-del">Delete Collection</button></div>
<form class="ws-ask" id="ws-ask" hidden><input class="inp" name="v" maxlength="40" required><button class="btn sm">Save</button><button class="btn ghost sm" type="button" id="ws-no">Cancel</button></form>
<div class="grid ws-grid" id="ws-grid"></div><p class="empty" id="ws-none" hidden></p>
<section class="sec"><h2>Recently Used</h2><p class="mute small" style="margin-top:4px">The last tools you opened on this device. Press Add to keep one in this collection.</p><div class="ws-rec" id="ws-rec"></div></section>
<section class="sec"><h2>Backup</h2><p class="mute small" style="margin-top:4px">Download your whole workspace as a file, or load one you saved earlier.</p><div class="row" style="margin-top:12px"><button class="btn ghost sm" type="button" id="ws-exp">Download Backup</button><label class="btn ghost sm" style="cursor:pointer">Load Backup<input type="file" id="ws-imp" accept="application/json,.json" hidden></label></div></section>`;
  const paint = () => {
    const w = W(), l = L(w), a = acct(); cur = l.id; store.set('ws_cur', cur);
    $('#ws-acct').innerHTML = a ? `<span class="ava">${esc((a.user.name || '?')[0].toUpperCase())}</span><span class="ws-who"><b>${esc(a.user.name)}’s Workspace</b><small data-sync>Saved To Your Account</small></span><a class="btn ghost sm" href="${ROOT}account/">Account</a>` : `<span class="ava"><svg class="i"><use href="/assets/icons.svg?v=6.3.0#user"/></svg></span><span class="ws-who"><b>Saved On This Device</b><small>Sign in free to open the same workspace on any phone or computer.</small></span><a class="btn sm" href="${ROOT}account/?next=workspace">Sign In Or Sign Up</a>`;
    $('#ws-tabs').innerHTML = w.lists.map(x => `<button type="button" class="chip${x.id === cur ? ' on' : ''}" data-l="${esc(x.id)}">${esc(x.name)}<small>${x.items.length}</small></button>`).join('') + '<button type="button" class="chip add" id="ws-new">+ New Collection</button>';
    const f = $('#ws-f').value.trim().toLowerCase(), items = l.items.map((t, i) => [t, i]).filter(x => !f || x[0].n.toLowerCase().includes(f));
    $('#ws-edit').textContent = edit ? 'Done' : 'Arrange'; $('#ws-edit').classList.toggle('on', edit); $('#ws-del').hidden = w.lists.length < 2; if (!armed) $('#ws-del').textContent = 'Delete Collection';
    const mv = w.lists.length > 1 ? i => `<select class="ws-mv" data-i="${i}" aria-label="Move to another collection"><option value="">Move To…</option>${w.lists.filter(x => x.id !== cur).map(x => `<option value="${esc(x.id)}">${esc(x.name)}</option>`).join('')}</select>` : () => '';
    $('#ws-grid').innerHTML = items.map(([t, i]) => edit ? `<div class="card ws-c ed" draggable="true" data-i="${i}">${icon(t.c)}<span><b>${esc(t.n)}</b><span class="ws-ctl"><button type="button" data-a="l" data-i="${i}" aria-label="Move earlier">←</button><button type="button" data-a="r" data-i="${i}" aria-label="Move later">→</button>${mv(i)}<button type="button" class="x" data-a="x" data-i="${i}" aria-label="Remove ${esc(t.n)}">Remove</button></span></span></div>` : `<a class="card ws-c" href="${ROOT}${esc(t.u)}">${icon(t.c)}<span><b>${esc(t.n)}</b></span></a>`).join('');
    const none = $('#ws-none'); none.hidden = !!items.length; none.textContent = l.items.length ? 'No tool in this collection matches that filter.' : 'This collection is empty. Type a tool name in the box above, or open any tool and press the star at the top.';
    const rec = store.get('recent', []);
    $('#ws-rec').innerHTML = rec.length ? rec.map((t, i) => `<span class="ws-r"><a href="${ROOT}${esc(t.u)}">${esc(t.n)}</a>${l.items.some(x => x.u === t.u) ? '<small>Added</small>' : `<button type="button" data-rec="${i}">Add</button>`}</span>`).join('') : '<p class="mute small">Tools you open will show up here.</p>';
  };
  const change = fn => { const w = W(); fn(w, L(w)); N.ws.save(w); paint(); };
  const ask = (label, val, cb) => { const f = $('#ws-ask'); f.hidden = false; f.v.placeholder = label; f.v.value = val; f.v.focus(); f.onsubmit = e => { e.preventDefault(); const v = f.v.value.replace(/[<>"&]/g, '').trim().slice(0, 40); if (v) cb(v); f.hidden = true; }; };
  $('#ws-no').onclick = () => { $('#ws-ask').hidden = true; };
  app.addEventListener('click', e => {
    const b = e.target.closest('button'); if (!b) return;
    if (b.dataset.l) { cur = b.dataset.l; armed = false; paint(); }
    else if (b.id === 'ws-new') ask('Name Of The New Collection', '', v => change(w => { const id = Math.random().toString(36).slice(2, 10); w.lists.push({ id, name: v, items: [] }); cur = id; }));
    else if (b.id === 'ws-ren') ask('Collection Name', L(W()).name, v => change((w, l) => { l.name = v; }));
    else if (b.id === 'ws-edit') { edit = !edit; paint(); }
    else if (b.id === 'ws-del') { if (!armed) { armed = true; b.textContent = 'Press Again To Delete'; setTimeout(() => { armed = false; paint(); }, 4000); } else { armed = false; change(w => { w.lists = w.lists.filter(x => x.id !== cur); cur = w.lists[0].id; }); } }
    else if (b.dataset.rec) { const t = store.get('recent', [])[+b.dataset.rec]; if (t) change((w, l) => { l.items.push(t); }); }
    else if (b.dataset.a) { const i = +b.dataset.i, a = b.dataset.a; change((w, l) => { if (a === 'x') l.items.splice(i, 1); else { const j = a === 'l' ? i - 1 : i + 1; if (j >= 0 && j < l.items.length) [l.items[i], l.items[j]] = [l.items[j], l.items[i]]; } }); }
    else if (b.id === 'ws-exp') N.download('nexora-tools-workspace.json', JSON.stringify({ app: 'NEXORA Tools Workspace', lists: W().lists }, null, 2), 'application/json');
  });
  app.addEventListener('change', e => {
    const s = e.target.closest('.ws-mv'); if (s && s.value) change((w, l) => { const t = l.items.splice(+s.dataset.i, 1)[0], d = w.lists.find(x => x.id === s.value); if (t && d && !d.items.some(x => x.u === t.u)) d.items.push(t); });
    if (e.target.id === 'ws-imp' && e.target.files[0]) e.target.files[0].text().then(tx => { const d = JSON.parse(tx); if (!Array.isArray(d.lists)) throw 0; const ok = d.lists.filter(l => l && Array.isArray(l.items)).map(l => ({ id: String(l.id || Math.random().toString(36).slice(2, 10)).replace(/[^a-z0-9]/gi, '').slice(0, 16), name: String(l.name || 'My Tools').replace(/[<>"&]/g, '').slice(0, 40), items: l.items.filter(t => t && /^[a-z0-9-]{1,90}\/$/.test(t.u)).map(t => ({ u: t.u, n: String(t.n || t.u).slice(0, 90), c: String(t.c || '').replace(/[^a-z]/g, '') })) })); change(w => { w.lists = merge(w, { lists: ok }); }); toast('Backup Loaded'); }).catch(() => toast('That File Is Not A Workspace Backup'));
  });
  $('#ws-f').addEventListener('input', paint);
  $('#ws-f').addEventListener('keydown', e => { if (e.key === 'Enter') { const a = $('#ws-grid a'); if (a) location.href = a.href; } });
  const g = $('#ws-grid');
  g.addEventListener('dragstart', e => { const c = e.target.closest('.ed'); if (c) { drag = +c.dataset.i; c.classList.add('drag'); e.dataTransfer.effectAllowed = 'move'; } });
  g.addEventListener('dragover', e => { if (drag >= 0) e.preventDefault(); });
  g.addEventListener('dragend', () => { drag = -1; $$('.drag', g).forEach(x => x.classList.remove('drag')); });
  g.addEventListener('drop', e => { const c = e.target.closest('.ed'); if (!c || drag < 0) return; e.preventDefault(); const to = +c.dataset.i, from = drag; drag = -1; if (to !== from) change((w, l) => { l.items.splice(to, 0, l.items.splice(from, 1)[0]); }); });
  /* add a tool by name */
  const q = $('#ws-q'), r = $('#ws-r'); let found = [];
  const find = async () => { const v = q.value.trim().toLowerCase(); if (!v) { r.classList.remove('on'); return; } const ws = v.split(/\s+/), all = await idx(); found = all.filter(t => { const n = t.n.toLowerCase(); return ws.every(x => n.includes(x)); }).sort((a, b) => (b.n.toLowerCase().startsWith(v) - a.n.toLowerCase().startsWith(v)) || a.n.length - b.n.length).slice(0, 8); r.innerHTML = found.length ? found.map((t, i) => `<a href="#" data-add="${i}" role="option"><b>${esc(t.n)}</b><span class="tag">${N.ws.has(t.u) ? 'In Workspace' : 'Add'}</span></a>`).join('') : '<div class="none">No tool has that name. Try a shorter word.</div>'; r.classList.add('on'); };
  const add = i => { const t = found[i]; if (!t) return; change((w, l) => { if (!l.items.some(x => x.u === t.u)) l.items.push({ u: t.u, n: t.n, c: t.c }); }); toast('Added To ' + L(W()).name); q.value = ''; r.classList.remove('on'); q.focus(); };
  q.addEventListener('input', find); q.addEventListener('focus', () => { idx(); });
  q.addEventListener('keydown', e => { if (e.key === 'Enter') { e.preventDefault(); add(0); } if (e.key === 'Escape') r.classList.remove('on'); });
  r.addEventListener('click', e => { const a = e.target.closest('[data-add]'); if (a) { e.preventDefault(); add(+a.dataset.add); } });
  document.addEventListener('click', e => { if (!e.target.closest('.ws-s')) r.classList.remove('on'); });
  document.addEventListener('nt:ws-pulled', paint);
  paint(); pull();
} else if (acct() && Date.now() - store.get('ws_pull', 0) > 3e5) pull().then(() => { const f = $('.fav'); if (f && document.body.dataset.tool) f.setAttribute('aria-pressed', N.ws.has(document.body.dataset.tool)); });

/* ---------- account page ---------- */
const ap = $('#acct-app');
if (ap) {
  const next = () => { const n = new URLSearchParams(location.search).get('next') || ''; return ROOT + (/^[a-z0-9-]{1,90}$/.test(n) && n !== 'workspace' ? n + '/#reviews' : 'workspace/'); };
  const pw = (id, label, ac) => `<label class="fld"><span>${label}</span><span class="pw"><input class="inp" id="${id}" name="${id}" type="password" autocomplete="${ac}" minlength="8" maxlength="128" required><button type="button" data-eye="${id}">Show</button></span></label>`;
  const busy = async (f, fn) => { const b = f.querySelector('button.btn:not([type=button])'), m = f.querySelector('.msg'), t = b.textContent; b.disabled = true; b.textContent = 'Please Wait…'; m.textContent = ''; m.className = 'msg'; try { await fn(); } catch (e) { m.textContent = e.message; m.className = 'msg err'; } b.disabled = false; b.textContent = t; };
  const paint = async () => {
    const a = acct();
    if (!a) {
      const up = location.hash === '#sign-up';
      ap.innerHTML = `<div class="au-card"><div class="au-tabs"><a href="#sign-in" class="${up ? '' : 'on'}">Sign In</a><a href="#sign-up" class="${up ? 'on' : ''}">Create Account</a></div>
<form id="au-f" novalidate>${up ? '<label class="fld"><span>Your Name</span><input class="inp" name="name" autocomplete="name" minlength="2" maxlength="40" required></label>' : ''}<label class="fld"><span>Email Address</span><input class="inp" name="email" type="email" autocomplete="email" required></label>${pw('password', 'Password', up ? 'new-password' : 'current-password')}${up ? '<p class="small mute">At least 8 characters. Your password is stored only as a salted hash, so nobody at NEXORA can read it.</p>' : ''}<p class="msg" role="alert"></p><button class="btn">${up ? 'Create My Free Account' : 'Sign In'}</button></form>
<p class="small mute au-alt">${up ? 'Already have an account? <a href="#sign-in">Sign In</a>' : 'New here? <a href="#sign-up">Create A Free Account</a>'}</p></div>
<ul class="au-why"><li><b>Your Own Workspace</b>Keep the tools you use every day in one place, grouped into collections.</li><li><b>The Same On Every Device</b>Sign in on your phone or another computer and your tools are already there.</li><li><b>Write Reviews</b>Rate tools and help other people pick the right one.</li><li><b>Still Optional</b>Every tool keeps working without an account, exactly as before.</li></ul>`;
      $('#au-f').onsubmit = e => { e.preventDefault(); const f = e.target; busy(f, async () => { const d = await api(up ? '/auth/signup' : '/auth/login', { body: { name: up ? f.name.value : undefined, email: f.email.value, password: f.password.value } }); store.set('acct', { token: d.token, user: d.user }); head(); await pull(true); location.href = next(); }); };
      return;
    }
    ap.innerHTML = '<p class="mute">Loading your account…</p>';
    let me; try { me = await api('/auth/me'); } catch (e) { if (!acct()) return paint(); ap.innerHTML = `<p class="empty">${esc(e.message)}</p>`; return; }
    store.set('acct', { token: a.token, user: me.user }); head();
    const n = (me.workspace ? me.workspace.data.lists : []).reduce((s, l) => s + l.items.length, 0);
    ap.innerHTML = `<div class="au-me"><span class="ava xl">${esc((me.user.name || '?')[0].toUpperCase())}</span><div><h2>${esc(me.user.name)}</h2><p class="mute">${esc(me.user.email)} · Member since ${new Date(me.user.since).toLocaleDateString('en-GB', { day: 'numeric', month: 'long', year: 'numeric' })}</p></div><span class="ws-sp"></span><a class="btn sm" href="${ROOT}workspace/">Open My Workspace</a><button class="btn ghost sm" type="button" id="au-out">Sign Out</button></div>
<div class="au-stats"><div><b>${n}</b><span>Tools In Your Workspace</span></div><div><b>${me.workspace ? me.workspace.data.lists.length : 0}</b><span>Collections</span></div><div><b>${me.reviews.length}</b><span>Reviews Written</span></div></div>
<div class="au-grid"><form class="au-card" id="au-n"><h3>Your Name</h3><p class="small mute">Shown next to the reviews you write.</p><label class="fld"><span>Name</span><input class="inp" name="name" value="${esc(me.user.name)}" minlength="2" maxlength="40" required></label><p class="msg" role="alert"></p><button class="btn sm">Save Name</button></form>
<form class="au-card" id="au-p"><h3>Change Password</h3><p class="small mute">You will be signed out on your other devices.</p>${pw('password', 'Current Password', 'current-password')}${pw('next', 'New Password', 'new-password')}<p class="msg" role="alert"></p><button class="btn sm">Change Password</button></form></div>
<div class="au-card"><h3>Your Reviews</h3>${me.reviews.length ? '<div class="au-rv">' + me.reviews.map(r => `<a href="${ROOT}${esc(r.path.slice(1))}#reviews"><b>${esc(r.path.slice(1, -1).replace(/-/g, ' ').replace(/\b\w/g, c => c.toUpperCase()))}</b>${stars(r.stars)}<span>${esc(r.body || 'Rating Only')}</span>${r.status ? '' : '<small>Hidden By A Moderator</small>'}</a>`).join('') + '</div>' : '<p class="mute small">You have not reviewed a tool yet. Open any tool and scroll to Ratings And Reviews.</p>'}</div>
<form class="au-card au-danger" id="au-d"><h3>Delete Account</h3><p class="small mute">This removes your account, your synced workspace and your reviews for good. Tools saved on this device stay on this device.</p>${pw('password', 'Password', 'current-password')}<p class="msg" role="alert"></p><button class="btn sm">Delete My Account</button></form>`;
    $('#au-out').onclick = async () => { await signOut(); toast('Signed Out'); paint(); };
    $('#au-n').onsubmit = e => { e.preventDefault(); const f = e.target; busy(f, async () => { const d = await api('/auth/profile', { body: { name: f.name.value } }); store.set('acct', { token: acct().token, user: d.user }); head(); toast('Name Saved'); paint(); }); };
    $('#au-p').onsubmit = e => { e.preventDefault(); const f = e.target; busy(f, async () => { const d = await api('/auth/password', { body: { password: f.password.value, next: f.next.value }, keep: 1 }); store.set('acct', { token: d.token, user: acct().user }); f.reset(); toast('Password Changed'); }); };
    $('#au-d').onsubmit = e => { e.preventDefault(); const f = e.target; busy(f, async () => { await api('/auth/delete', { body: { password: f.password.value }, keep: 1 }); store.set('acct', null); store.set('ws_sync', 0); head(); toast('Account Deleted'); paint(); }); };
  };
  ap.addEventListener('click', e => { const b = e.target.closest('[data-eye]'); if (b) { const i = b.previousElementSibling, on = i.type === 'password'; i.type = on ? 'text' : 'password'; b.textContent = on ? 'Hide' : 'Show'; } });
  addEventListener('hashchange', () => { if (!acct()) paint(); });
  paint();
}

/* ---------- ratings and reviews on a tool page ---------- */
const rv = $('#reviews');
if (rv && API && document.body.dataset.tool) {
  const path = '/' + document.body.dataset.tool, box = $('.rv-box', rv); let pick = 0;
  const when = ts => new Date(ts).toLocaleDateString('en-GB', { day: 'numeric', month: 'short', year: 'numeric' });
  const load = async () => {
    let d; try { d = await api('/reviews?path=' + encodeURIComponent(path)); } catch (e) { box.innerHTML = '<p class="mute small">Reviews could not be loaded right now.</p>'; return; }
    const a = acct(), mine = d.items.find(x => x.me), mx = Math.max(1, ...d.dist); pick = mine ? mine.stars : 0;
    const votes = (d.up || 0) + (d.down || 0), facts = [d.opens >= 20 ? `<span><b>${d.opens.toLocaleString('en-US')}</b> Opens In The Last 30 Days</span>` : '', votes >= 3 ? `<span><b>${Math.round(d.up / votes * 100)}%</b> Of ${votes.toLocaleString('en-US')} Visitors Found It Helpful</span>` : ''].join('');
    const th = $('.thead p'); if (th && d.opens >= 20 && !$('.used')) th.insertAdjacentHTML('afterend', `<p class="used"><svg class="i"><use href="/assets/icons.svg?v=6.3.0#trophy"/></svg>Opened ${d.opens.toLocaleString('en-US')} Times In The Last 30 Days</p>`);
    box.innerHTML = `<div class="rv-sum"><div class="rv-avg"><b>${d.count ? d.avg.toFixed(1) : '–'}</b>${stars(d.avg)}<small>${d.count ? d.count.toLocaleString('en-US') + (d.count === 1 ? ' Review' : ' Reviews') : 'No Reviews Yet'}</small></div><div class="rv-dist">${[5, 4, 3, 2, 1].map(s => `<div><span>${s} ★</span><i><u style="width:${d.dist[s - 1] / mx * 100}%"></u></i><span>${d.dist[s - 1]}</span></div>`).join('')}</div></div>${facts ? `<div class="rv-facts">${facts}</div>` : ''}
${a ? `<form class="rv-form" id="rv-f"><b>${mine ? 'Edit Your Review' : 'Rate This Tool'}</b><div class="rv-pick" role="radiogroup" aria-label="Your rating">${[1, 2, 3, 4, 5].map(s => `<button type="button" data-s="${s}" role="radio" aria-checked="${s === pick}" aria-label="${s} star${s > 1 ? 's' : ''}">★</button>`).join('')}</div><textarea class="inp" name="body" maxlength="800" placeholder="What did you use it for, and did it work well? (Optional)">${mine ? esc(mine.body) : ''}</textarea><p class="msg" role="alert"></p><div class="row"><button class="btn sm">${mine ? 'Update Review' : 'Post Review'}</button>${mine ? '<button class="btn ghost sm" type="button" id="rv-x">Delete My Review</button>' : ''}<span class="small mute">Posting as ${esc(a.user.name)}</span></div></form>` : `<div class="rv-form rv-out"><b>Used This Tool?</b><span class="mute">Sign in free to rate it and leave a review.</span><a class="btn sm" href="${ROOT}account/?next=${esc(document.body.dataset.tool.slice(0, -1))}">Sign In To Review</a></div>`}
<div class="rv-list">${d.items.map(x => `<article class="rv-it"><span class="ava">${esc((x.name || '?')[0].toUpperCase())}</span><div><p class="rv-h"><b>${esc(x.name)}</b>${flag(x.country)}${stars(x.stars)}<small>${when(x.ts)}</small>${x.me ? '<small class="tag">Your Review</small>' : ''}</p>${x.body ? `<p>${esc(x.body)}</p>` : ''}</div></article>`).join('') || '<p class="mute small">Be the first to review this tool.</p>'}</div>`;
    const f = $('#rv-f'); if (!f) return;
    const mark = n => $$('.rv-pick button', f).forEach(b => { b.classList.toggle('on', +b.dataset.s <= n); b.setAttribute('aria-checked', +b.dataset.s === pick); });
    mark(pick);
    $('.rv-pick', f).addEventListener('click', e => { const b = e.target.closest('button'); if (b) { pick = +b.dataset.s; mark(pick); } });
    $('.rv-pick', f).addEventListener('mouseover', e => { const b = e.target.closest('button'); if (b) mark(+b.dataset.s); });
    $('.rv-pick', f).addEventListener('mouseleave', () => mark(pick));
    f.onsubmit = async e => { e.preventDefault(); const m = $('.msg', f); m.className = 'msg'; if (!pick) { m.textContent = 'Please choose a star rating first.'; m.className = 'msg err'; return; } try { await api('/reviews', { body: { path, stars: pick, body: f.body.value } }); toast('Thank You For Your Review'); load(); } catch (er) { m.textContent = er.message; m.className = 'msg err'; if (!acct()) load(); } };
    const x = $('#rv-x'); if (x) x.onclick = async () => { try { await api('/reviews?path=' + encodeURIComponent(path), { method: 'DELETE' }); toast('Review Deleted'); load(); } catch (er) {} };
  };
  (window.requestIdleCallback || (f => setTimeout(f, 1200)))(load, { timeout: 2500 });
  /* after a real use of the tool (a copy or a download), invite a rating: once per tool, at most one invite a day */
  const tray = $('.tray');
  if (tray) tray.addEventListener('click', e => {
    const b = e.target.closest('button,a'); if (!b || !/copy|download|save|export/i.test(b.textContent + ' ' + (b.getAttribute('aria-label') || ''))) return;
    const seen = store.get('rate_seen', []), last = store.get('rate_last', 0); if (seen.includes(path) || Date.now() - last < 864e5 || $('.rate-ask')) return;
    store.set('rate_seen', seen.concat(path).slice(-300)); store.set('rate_last', Date.now());
    setTimeout(() => { const d = document.createElement('div'); d.className = 'rate-ask'; d.setAttribute('role', 'status'); d.innerHTML = '<span><b>Did This Tool Do The Job?</b><small>A quick rating helps other people choose.</small></span><a class="btn sm" href="#reviews">Rate It</a><button type="button" aria-label="Close">×</button>'; document.body.append(d); d.querySelector('a').onclick = () => d.remove(); d.querySelector('button').onclick = () => d.remove(); setTimeout(() => d.remove(), 15000); }, 1400);
  });
}
})();
