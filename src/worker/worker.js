// NEXORA Tools API — Cloudflare Worker + D1 (binding: DB)
// Endpoints:
//   POST /ping        {sid, path}  -> records a live presence heartbeat + daily visit; returns stats
//   GET  /stats                      -> {online, today, total, countries:[{c,n}], onlineCountries:[...]}
//   GET  /whoami                     -> visitor IP, country, city, region, ISP (ASN), timezone, lat/lon
//   POST /subscribe   {email}        -> stores newsletter subscriber
//   GET  /trending                  -> most used tools in the last 7 days
//   POST /feedback    {t, v, note}  -> 👍/👎 per tool
//   POST /request     {tool, email} -> tool request from visitors
//   GET  /fetch?url=                -> page HTML + headers + timing (SEO analyzer, tech detector)
//   GET  /ssl?host=                 -> SSL certificate details (via certificate transparency logs)
//   GET  /og?url=                   -> Open Graph / Twitter meta of a public page
//   GET  /setup                      -> creates tables (idempotent)
const ALLOW = ['https://tools.nexorallc.co', 'http://tools.nexorallc.co', 'http://localhost:8000', 'http://localhost:8765'];
const SCHEMA = [
  `CREATE TABLE IF NOT EXISTS presence (sid TEXT PRIMARY KEY, ts INTEGER, country TEXT, path TEXT)`,
  `CREATE TABLE IF NOT EXISTS visits (day TEXT, country TEXT, n INTEGER, PRIMARY KEY(day, country))`,
  `CREATE TABLE IF NOT EXISTS seen (sid TEXT, day TEXT, PRIMARY KEY(sid, day))`,
  `CREATE TABLE IF NOT EXISTS subscribers (email TEXT PRIMARY KEY, ts INTEGER, country TEXT)`,
];
const EXTRA = [
  `CREATE TABLE IF NOT EXISTS toolhits (day TEXT, path TEXT, n INTEGER, PRIMARY KEY(day, path))`,
  `CREATE TABLE IF NOT EXISTS feedback (path TEXT PRIMARY KEY, up INTEGER DEFAULT 0, down INTEGER DEFAULT 0)`,
  `CREATE TABLE IF NOT EXISTS feedback_notes (ts INTEGER, path TEXT, v INTEGER, note TEXT, country TEXT)`,
  `CREATE TABLE IF NOT EXISTS requests (ts INTEGER, tool TEXT, email TEXT, country TEXT)`,
];
let extraReady = false;
const ensure = async (env) => { if (!extraReady) { await env.DB.batch([...EXTRA, ...UX].map(s => env.DB.prepare(s))); extraReady = true; try { await env.DB.batch(INDEXES.map(s => env.DB.prepare(s))); } catch (e) {} } };
const cors = (req) => {
  const o = req.headers.get('Origin') || '';
  return { 'Access-Control-Allow-Origin': ALLOW.includes(o) ? o : ALLOW[0], 'Access-Control-Allow-Methods': 'GET,POST,PUT,DELETE,OPTIONS', 'Access-Control-Allow-Headers': 'Content-Type, Authorization', 'Access-Control-Max-Age': '86400', 'Vary': 'Origin' };
};
const json = (req, d, s = 200) => new Response(JSON.stringify(d), { status: s, headers: { 'Content-Type': 'application/json', 'Cache-Control': 'no-store', ...cors(req) } });

async function stats(env) {
  const now = Date.now(), day = new Date().toISOString().slice(0, 10);
  const [on, oc, td, tt, cs] = await env.DB.batch([
    env.DB.prepare('SELECT COUNT(*) n FROM presence WHERE ts > ?').bind(now - 75000),
    env.DB.prepare('SELECT country c, COUNT(*) n FROM presence WHERE ts > ? GROUP BY country ORDER BY n DESC LIMIT 10').bind(now - 75000),
    env.DB.prepare('SELECT COALESCE(SUM(n),0) n FROM visits WHERE day = ?').bind(day),
    env.DB.prepare('SELECT COALESCE(SUM(n),0) n FROM visits'),
    env.DB.prepare('SELECT country c, SUM(n) n FROM visits GROUP BY country ORDER BY n DESC LIMIT 12'),
  ]);
  return { online: Math.max(1, on.results[0].n), today: td.results[0].n, total: tt.results[0].n, onlineCountries: oc.results, countries: cs.results };
}


import { EmailMessage } from 'cloudflare:email';
const OWNER = 'masroorshahani@gmail.com';
const FROM = 'tools@nexorallc.co';
const rnd = () => [...crypto.getRandomValues(new Uint8Array(24))].map(x => x.toString(16).padStart(2, '0')).join('');
const page = (title, body) => new Response(`<!DOCTYPE html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><meta name="robots" content="noindex"><title>${title}</title><style>body{margin:0;font:15px/1.5 system-ui,sans-serif;background:#F6F7FB;color:#0E1020}.w{max-width:1000px;margin:0 auto;padding:28px 18px}h1{margin:0 0 4px;font-size:28px}.m{color:#5B6075}.g{display:grid;grid-template-columns:repeat(auto-fit,minmax(170px,1fr));gap:12px;margin:22px 0}.c{background:#fff;border:1px solid #E4E6EF;border-radius:18px;padding:16px}.c b{display:block;font-size:30px}.row{display:flex;justify-content:space-between;align-items:center;gap:12px;flex-wrap:wrap;margin:26px 0 10px}.btn{background:#5B3DF5;color:#fff;text-decoration:none;font-weight:700;padding:12px 20px;border-radius:12px;border:0;font-size:15px;cursor:pointer}input{height:40px;border:1px solid #E4E6EF;border-radius:10px;padding:0 12px;min-width:240px}table{width:100%;border-collapse:collapse;background:#fff;border-radius:16px;overflow:hidden;border:1px solid #E4E6EF}th,td{text-align:left;padding:10px 14px;border-bottom:1px solid #EEF0F7}th{background:#EEF0F7}.box{max-width:440px;margin:12vh auto;background:#fff;border:1px solid #E4E6EF;border-radius:22px;padding:30px;text-align:center}</style></head><body>${body}</body></html>`, { headers: { 'Content-Type': 'text/html; charset=utf-8', 'Cache-Control': 'no-store', 'X-Robots-Tag': 'noindex', 'Referrer-Policy': 'no-referrer' } });
const cookieOf = req => ((req.headers.get('Cookie') || '').match(/(?:^|;\s*)nxadm=([a-f0-9]{48})/) || [])[1];

async function admin(req, env, p, url) {
  await env.DB.batch([env.DB.prepare('CREATE TABLE IF NOT EXISTS admin_tokens (token TEXT PRIMARY KEY, kind TEXT, exp INTEGER)'), env.DB.prepare('DELETE FROM admin_tokens WHERE exp < ?').bind(Date.now())]);
  // 1) request a login link (only ever sent to the owner's inbox)
  if (p === '/admin/send' && req.method === 'POST') {
    const recent = await env.DB.prepare("SELECT COUNT(*) n FROM admin_tokens WHERE kind = 'link' AND exp > ?").bind(Date.now() + 14 * 60000).first();
    if (recent.n < 1) {
      const t = rnd();
      await env.DB.prepare("INSERT INTO admin_tokens (token, kind, exp) VALUES (?, 'link', ?)").bind(t, Date.now() + 15 * 60000).run();
      const link = `${url.origin}/admin/login?t=${t}`;
      const raw = [`From: NEXORA Tools <${FROM}>`, `To: ${OWNER}`, 'Subject: Your NEXORA Tools admin login link', `Message-ID: <${rnd()}@nexorallc.co>`, `Date: ${new Date().toUTCString()}`, 'MIME-Version: 1.0', 'Content-Type: text/plain; charset=utf-8', '', 'Click this link to open the NEXORA Tools admin page:', '', link, '', 'The link works once and expires in 15 minutes.', 'If you did not request it, ignore this email.'].join('\r\n');
      await env.MAILER.send(new EmailMessage(FROM, OWNER, raw));
    }
    return page('Check Your Email', `<div class="box"><h1>Check Your Email</h1><p class="m">If a login was requested, a link has been sent to the owner’s inbox. It expires in 15 minutes.</p></div>`);
  }
  // 2) open the link -> 7-day session cookie
  if (p === '/admin/login') {
    const t = (url.searchParams.get('t') || '').slice(0, 48);
    const ok = /^[a-f0-9]{48}$/.test(t) && await env.DB.prepare("DELETE FROM admin_tokens WHERE token = ? AND kind = 'link' AND exp > ? RETURNING token").bind(t, Date.now()).first();
    if (!ok) return page('Link Expired', `<div class="box"><h1>Link Expired</h1><p class="m">This login link was already used or has expired.</p><p><a class="btn" href="/admin">Get A New Link</a></p></div>`);
    const s = rnd();
    await env.DB.prepare("INSERT INTO admin_tokens (token, kind, exp) VALUES (?, 'session', ?)").bind(s, Date.now() + 7 * 864e5).run();
    return new Response(null, { status: 302, headers: { Location: '/admin', 'Set-Cookie': `nxadm=${s}; Path=/admin; Max-Age=604800; HttpOnly; Secure; SameSite=Lax` } });
  }
  const sess = cookieOf(req);
  const valid = sess && await env.DB.prepare("SELECT token FROM admin_tokens WHERE token = ? AND kind = 'session' AND exp > ?").bind(sess, Date.now()).first();
  if (p === '/admin/logout') { if (sess) await env.DB.prepare('DELETE FROM admin_tokens WHERE token = ?').bind(sess).run(); return new Response(null, { status: 302, headers: { Location: '/admin', 'Set-Cookie': 'nxadm=; Path=/admin; Max-Age=0; HttpOnly; Secure; SameSite=Lax' } }); }
  if (!valid) return page('NEXORA Tools Admin', `<div class="box"><h1>NEXORA Tools Admin</h1><p class="m">Press the button and a secure login link will be emailed to the owner’s inbox.</p><form method="POST" action="/admin/send"><button class="btn">Email Me A Login Link</button></form></div>`);
  return dashboard(req, env, p, url);
}

// ================= accounts, workspaces, reviews, analytics =================
const UX = [
  `CREATE TABLE IF NOT EXISTS users (id INTEGER PRIMARY KEY AUTOINCREMENT, email TEXT UNIQUE, name TEXT, salt TEXT, hash TEXT, ts INTEGER, country TEXT, last INTEGER, banned INTEGER DEFAULT 0)`,
  `CREATE TABLE IF NOT EXISTS sessions (token TEXT PRIMARY KEY, uid INTEGER, exp INTEGER)`,
  `CREATE TABLE IF NOT EXISTS workspace (uid INTEGER PRIMARY KEY, data TEXT, ts INTEGER)`,
  `CREATE TABLE IF NOT EXISTS reviews (id INTEGER PRIMARY KEY AUTOINCREMENT, path TEXT, uid INTEGER, name TEXT, stars INTEGER, body TEXT, ts INTEGER, country TEXT, status INTEGER DEFAULT 1, UNIQUE(path, uid))`,
  `CREATE INDEX IF NOT EXISTS reviews_path ON reviews (path, status, ts)`,
  `CREATE TABLE IF NOT EXISTS authlog (ip TEXT, kind TEXT, ts INTEGER)`,
  `CREATE TABLE IF NOT EXISTS agg (day TEXT, k TEXT, v TEXT, n INTEGER, PRIMARY KEY(day, k, v))`,];
const INDEXES = [`CREATE INDEX IF NOT EXISTS toolhits_path ON toolhits (path, day)`, `CREATE INDEX IF NOT EXISTS presence_ts ON presence (ts)`];
// the free database plan allows a fixed number of row reads a day, so anything shown to every visitor is worked out at most once a minute
let statsMemo = null, statsAt = 0;
const statsCached = async env => { if (statsMemo && Date.now() - statsAt < 60000) return statsMemo; statsMemo = await stats(env); statsAt = Date.now(); return statsMemo; };
const EMPTY_STATS = { online: 1, today: 0, total: 0, onlineCountries: [], countries: [] };
const edge = async (req, key, ttl, make) => { const c = caches.default, k = new Request('https://cache.nexora/' + key), hit = await c.match(k); let body = hit ? await hit.text() : null; if (body == null) { body = JSON.stringify(await make()); await c.put(k, new Response(body, { headers: { 'Content-Type': 'application/json', 'Cache-Control': 'public, max-age=' + ttl } })); } return new Response(body, { headers: { 'Content-Type': 'application/json', 'Cache-Control': 'public, max-age=60', ...cors(req) } }); };
const hex = b => [...new Uint8Array(b)].map(x => x.toString(16).padStart(2, '0')).join('');
const sha = async s => hex(await crypto.subtle.digest('SHA-256', new TextEncoder().encode(s)));
const pbk = async (pw, salt) => { const k = await crypto.subtle.importKey('raw', new TextEncoder().encode(pw), 'PBKDF2', false, ['deriveBits']); return hex(await crypto.subtle.deriveBits({ name: 'PBKDF2', hash: 'SHA-256', salt: new TextEncoder().encode(salt), iterations: 100000 }, k, 256)); };
const same = (a, b) => { if (a.length !== b.length) return false; let d = 0; for (let i = 0; i < a.length; i++) d |= a.charCodeAt(i) ^ b.charCodeAt(i); return d === 0; };
const bearer = req => ((req.headers.get('Authorization') || '').match(/^Bearer ([a-f0-9]{48})$/) || [])[1];
const userOf = async (req, env) => { const t = bearer(req); if (!t) return null; return env.DB.prepare('SELECT u.id, u.email, u.name, u.ts, u.banned, u.salt, u.hash FROM sessions s JOIN users u ON u.id = s.uid WHERE s.token = ? AND s.exp > ?').bind(await sha(t), Date.now()).first(); };
const limited = async (env, ip, kind, max, ms) => (await env.DB.prepare('SELECT COUNT(*) n FROM authlog WHERE ip = ? AND kind = ? AND ts > ?').bind(ip, kind, Date.now() - ms).first()).n >= max;
const logTry = (env, ip, kind) => env.DB.prepare('INSERT INTO authlog (ip, kind, ts) VALUES (?, ?, ?)').bind(ip, kind, Date.now()).run();
const newSession = async (env, uid) => { const t = rnd(); await env.DB.prepare('INSERT INTO sessions (token, uid, exp) VALUES (?, ?, ?)').bind(await sha(t), uid, Date.now() + 90 * 864e5).run(); return t; };
const cleanName = s => String(s || '').replace(/[<>"&\u0000-\u001f]/g, '').replace(/\s+/g, ' ').trim().slice(0, 40);
const EMAIL = /^[^\s@]{1,64}@[^\s@]{1,190}\.[a-z]{2,24}$/;
const pub = u => ({ id: u.id, name: u.name, email: u.email, since: u.ts });
const bump = (env, day, k, v) => env.DB.prepare('INSERT INTO agg (day, k, v, n) VALUES (?, ?, ?, 1) ON CONFLICT(day, k, v) DO UPDATE SET n = n + 1').bind(day, k, String(v).slice(0, 80));
// automated traffic is counted apart from real visitors: crawler user agents and requests that come from data-centre networks
const BOT_UA = /bot|crawl|spider|slurp|headless|lighthouse|pagespeed|preview|monitor|scan|python|curl|wget|httpclient|okhttp|axios|go-http/i;
const BOT_NET = /microsoft|google llc|amazon|digitalocean|ovh|hetzner|alibaba|tencent|oracle|linode|contabo|datacamp|m247|leaseweb|vultr|choopa|scaleway|huawei cloud|bytedance|yandex|baidu/i;
const uaOf = ua => {
  ua = ua || '';
  const dev = /iPad|Tablet|Android(?!.*Mobile)/i.test(ua) ? 'Tablet' : /Mobi|iPhone|Android/i.test(ua) ? 'Mobile' : 'Desktop';
  const br = /Edg\//.test(ua) ? 'Edge' : /OPR\/|Opera/.test(ua) ? 'Opera' : /SamsungBrowser/.test(ua) ? 'Samsung Internet' : /Firefox\/|FxiOS/.test(ua) ? 'Firefox' : /Chrome\/|CriOS/.test(ua) ? 'Chrome' : /Safari\//.test(ua) ? 'Safari' : 'Other';
  const os = /Windows/.test(ua) ? 'Windows' : /Android/.test(ua) ? 'Android' : /iPhone|iPad|iPod/.test(ua) ? 'iOS' : /Mac OS X/.test(ua) ? 'macOS' : /CrOS/.test(ua) ? 'ChromeOS' : /Linux/.test(ua) ? 'Linux' : 'Other';
  return { dev, br, os };
};
const refOf = r => {
  r = String(r || '').toLowerCase().replace(/^www\./, '');
  if (!/^[a-z0-9.-]{3,80}$/.test(r) || r.endsWith('nexorallc.co')) return 'Direct';
  for (const [re, n] of [[/(^|\.)google\./, 'Google'], [/bing\.com$/, 'Bing'], [/yahoo\./, 'Yahoo'], [/duckduckgo/, 'DuckDuckGo'], [/yandex\./, 'Yandex'], [/baidu\./, 'Baidu'], [/facebook\.com$|fb\.com$/, 'Facebook'], [/instagram\.com$/, 'Instagram'], [/^t\.co$|twitter\.com$|^x\.com$/, 'X (Twitter)'], [/youtube\.com$|youtu\.be$/, 'YouTube'], [/linkedin\.com$|lnkd\.in$/, 'LinkedIn'], [/pinterest\./, 'Pinterest'], [/reddit\.com$/, 'Reddit'], [/whatsapp\.com$/, 'WhatsApp'], [/chatgpt\.com$|openai\.com$/, 'ChatGPT'], [/perplexity\.ai$/, 'Perplexity'], [/claude\.ai$/, 'Claude'], [/github\./, 'GitHub']]) if (re.test(r)) return n;
  return r;
};

async function auth(req, env, p, country) {
  await ensure(env);
  const ip = req.headers.get('CF-Connecting-IP') || '0', b = req.method === 'POST' ? await req.json().catch(() => ({})) : {};
  if (p === '/auth/signup' && req.method === 'POST') {
    const name = cleanName(b.name), email = String(b.email || '').trim().toLowerCase().slice(0, 200), pw = String(b.password || '');
    if (name.length < 2) return json(req, { error: 'Please enter your name (at least 2 characters).' }, 400);
    if (!EMAIL.test(email)) return json(req, { error: 'Please enter a valid email address.' }, 400);
    if (pw.length < 8 || pw.length > 128) return json(req, { error: 'Your password must be 8 to 128 characters long.' }, 400);
    if (await limited(env, ip, 'signup', 5, 864e5)) return json(req, { error: 'Too many new accounts from this network today. Please try again tomorrow.' }, 429);
    const salt = rnd(), hash = await pbk(pw, salt);
    const r = await env.DB.prepare('INSERT OR IGNORE INTO users (email, name, salt, hash, ts, country, last) VALUES (?, ?, ?, ?, ?, ?, ?)').bind(email, name, salt, hash, Date.now(), country, Date.now()).run();
    if (!r.meta.changes) return json(req, { error: 'An account with this email already exists. Please sign in instead.' }, 409);
    await logTry(env, ip, 'signup');
    const u = await env.DB.prepare('SELECT id, email, name, ts FROM users WHERE email = ?').bind(email).first();
    return json(req, { ok: true, token: await newSession(env, u.id), user: pub(u) });
  }
  if (p === '/auth/login' && req.method === 'POST') {
    if (await limited(env, ip, 'login', 10, 6e5)) return json(req, { error: 'Too many attempts. Please wait ten minutes and try again.' }, 429);
    const email = String(b.email || '').trim().toLowerCase().slice(0, 200), pw = String(b.password || '').slice(0, 128);
    const u = await env.DB.prepare('SELECT id, email, name, ts, salt, hash, banned FROM users WHERE email = ?').bind(email).first();
    const h = await pbk(pw, u ? u.salt : 'no-such-user');
    if (!u || !same(h, u.hash)) { await logTry(env, ip, 'login'); return json(req, { error: 'The email or password is incorrect.' }, 401); }
    if (u.banned) return json(req, { error: 'This account has been suspended.' }, 403);
    await env.DB.prepare('UPDATE users SET last = ? WHERE id = ?').bind(Date.now(), u.id).run();
    return json(req, { ok: true, token: await newSession(env, u.id), user: pub(u) });
  }
  const u = await userOf(req, env);
  if (!u) return json(req, { error: 'Please sign in.' }, 401);
  if (p === '/auth/me') {
    const [w, rv] = await env.DB.batch([env.DB.prepare('SELECT data, ts FROM workspace WHERE uid = ?').bind(u.id), env.DB.prepare('SELECT path, stars, body, ts, status FROM reviews WHERE uid = ? ORDER BY ts DESC LIMIT 100').bind(u.id)]);
    return json(req, { user: pub(u), workspace: w.results[0] ? { data: JSON.parse(w.results[0].data), ts: w.results[0].ts } : null, reviews: rv.results });
  }
  if (req.method !== 'POST') return json(req, { error: 'Not found' }, 404);
  if (p === '/auth/logout') { await env.DB.prepare('DELETE FROM sessions WHERE token = ?').bind(await sha(bearer(req))).run(); return json(req, { ok: true }); }
  if (p === '/auth/profile') {
    const name = cleanName(b.name); if (name.length < 2) return json(req, { error: 'Please enter your name (at least 2 characters).' }, 400);
    await env.DB.batch([env.DB.prepare('UPDATE users SET name = ? WHERE id = ?').bind(name, u.id), env.DB.prepare('UPDATE reviews SET name = ? WHERE uid = ?').bind(name, u.id)]);
    return json(req, { ok: true, user: pub({ ...u, name }) });
  }
  if (p === '/auth/password' || p === '/auth/delete') {
    if (await limited(env, ip, 'login', 10, 6e5)) return json(req, { error: 'Too many attempts. Please wait ten minutes and try again.' }, 429);
    if (!same(await pbk(String(b.password || '').slice(0, 128), u.salt), u.hash)) { await logTry(env, ip, 'login'); return json(req, { error: 'Your current password is incorrect.' }, 401); }
    if (p === '/auth/delete') {
      await env.DB.batch(['DELETE FROM sessions WHERE uid = ?', 'DELETE FROM workspace WHERE uid = ?', 'DELETE FROM reviews WHERE uid = ?', 'DELETE FROM users WHERE id = ?'].map(s => env.DB.prepare(s).bind(u.id)));
      return json(req, { ok: true });
    }
    const pw = String(b.next || ''); if (pw.length < 8 || pw.length > 128) return json(req, { error: 'Your new password must be 8 to 128 characters long.' }, 400);
    const salt = rnd();
    await env.DB.batch([env.DB.prepare('UPDATE users SET salt = ?, hash = ? WHERE id = ?').bind(salt, await pbk(pw, salt), u.id), env.DB.prepare('DELETE FROM sessions WHERE uid = ?').bind(u.id)]);
    return json(req, { ok: true, token: await newSession(env, u.id) });
  }
  return json(req, { error: 'Not found' }, 404);
}

async function workspace(req, env) {
  await ensure(env);
  const u = await userOf(req, env); if (!u) return json(req, { error: 'Please sign in.' }, 401);
  if (req.method === 'PUT') {
    const b = await req.json().catch(() => null);
    if (!b || !Array.isArray(b.lists)) return json(req, { error: 'Bad workspace' }, 400);
    const lists = b.lists.slice(0, 30).map(l => ({ id: String(l.id || '').replace(/[^a-z0-9]/gi, '').slice(0, 16) || rnd().slice(0, 8), name: cleanName(l.name) || 'My Tools', items: (Array.isArray(l.items) ? l.items : []).filter(t => t && /^[a-z0-9-]{1,90}\/$/.test(t.u)).slice(0, 300).map(t => ({ u: t.u, n: cleanName(String(t.n || '').slice(0, 90)) || t.u, c: String(t.c || '').replace(/[^a-z]/g, '').slice(0, 16) })) }));
    const data = JSON.stringify({ lists }); if (data.length > 200000) return json(req, { error: 'Your workspace is too large.' }, 413);
    const ts = Date.now();
    await env.DB.prepare('INSERT INTO workspace (uid, data, ts) VALUES (?, ?, ?) ON CONFLICT(uid) DO UPDATE SET data = excluded.data, ts = excluded.ts').bind(u.id, data, ts).run();
    return json(req, { ok: true, ts });
  }
  const w = await env.DB.prepare('SELECT data, ts FROM workspace WHERE uid = ?').bind(u.id).first();
  return json(req, w ? { data: JSON.parse(w.data), ts: w.ts } : { data: null, ts: 0 });
}

async function reviews(req, env, url, country) {
  await ensure(env);
  const path = String(url.searchParams.get('path') || '').slice(0, 120);
  if (req.method === 'GET') {
    if (!/^\/[a-z0-9-]+\/$/.test(path)) return json(req, { error: 'Bad tool' }, 400);
    const read = async me => {
    const [d, it, op, fbk] = await env.DB.batch([env.DB.prepare('SELECT stars s, COUNT(*) n FROM reviews WHERE path = ? AND status = 1 GROUP BY stars').bind(path), env.DB.prepare('SELECT id, uid, name, stars, body, ts, country FROM reviews WHERE path = ? AND status = 1 ORDER BY ts DESC LIMIT 40').bind(path), env.DB.prepare('SELECT COALESCE(SUM(n), 0) n FROM toolhits WHERE path = ? AND day >= ?').bind(path, new Date(Date.now() - 29 * 864e5).toISOString().slice(0, 10)), env.DB.prepare('SELECT up, down FROM feedback WHERE path = ?').bind(path)]);
    const dist = [0, 0, 0, 0, 0]; let count = 0, sum = 0; d.results.forEach(x => { dist[x.s - 1] = x.n; count += x.n; sum += x.n * x.s; });
      return { opens: op.results[0].n, up: fbk.results[0] ? fbk.results[0].up : 0, down: fbk.results[0] ? fbk.results[0].down : 0, count, avg: count ? Math.round(sum / count * 10) / 10 : 0, dist, items: it.results.map(r => ({ name: r.name, stars: r.stars, body: r.body, ts: r.ts, country: r.country, me: !!me && me.id === r.uid })) };
    };
    if (!bearer(req)) return edge(req, 'reviews' + path, 300, () => read(null));
    await ensure(env); return json(req, await read(await userOf(req, env)));
  }
  const u = await userOf(req, env); if (!u) return json(req, { error: 'Please sign in to write a review.' }, 401);
  if (u.banned) return json(req, { error: 'This account has been suspended.' }, 403);
  if (req.method === 'DELETE') { if (/^\/[a-z0-9-]+\/$/.test(path)) { await env.DB.prepare('DELETE FROM reviews WHERE path = ? AND uid = ?').bind(path, u.id).run(); await caches.default.delete(new Request('https://cache.nexora/reviews' + path)); } return json(req, { ok: true }); }
  if (req.method !== 'POST') return json(req, { error: 'Not found' }, 404);
  const b = await req.json().catch(() => ({})), pth = String(b.path || '').slice(0, 120), stars = Math.round(+b.stars), body = String(b.body || '').replace(/[\u0000-\u0008\u000b-\u001f<>]/g, '').trim().slice(0, 800);
  if (!/^\/[a-z0-9-]+\/$/.test(pth)) return json(req, { error: 'Bad tool' }, 400);
  if (!(stars >= 1 && stars <= 5)) return json(req, { error: 'Please choose a star rating from 1 to 5.' }, 400);
  if (/https?:\/\/|www\.|\b[a-z0-9-]+\.(com|net|org|io|co|xyz|ru|cn|info|biz)\b/i.test(body)) return json(req, { error: 'Links are not allowed in reviews.' }, 400);
  const ip = req.headers.get('CF-Connecting-IP') || '0';
  if (await limited(env, ip, 'review', 12, 36e5)) return json(req, { error: 'You are posting reviews too quickly. Please try again later.' }, 429);
  await env.DB.batch([env.DB.prepare('INSERT INTO reviews (path, uid, name, stars, body, ts, country, status) VALUES (?, ?, ?, ?, ?, ?, ?, 1) ON CONFLICT(path, uid) DO UPDATE SET stars = excluded.stars, body = excluded.body, ts = excluded.ts, name = excluded.name, status = 1').bind(pth, u.id, u.name, stars, body, Date.now(), country), env.DB.prepare("INSERT INTO authlog (ip, kind, ts) VALUES (?, 'review', ?)").bind(ip, Date.now())]);
  await caches.default.delete(new Request('https://cache.nexora/reviews' + pth));
  return json(req, { ok: true });
}

// ================= admin dashboard =================
const E = s => String(s == null ? '' : s).replace(/[&<>"]/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c]));
const FL = c => /^[A-Z]{2}$/.test(c || '') && c !== 'XX' && c !== 'T1' ? `<img class="fl" src="https://flagcdn.com/24x18/${c.toLowerCase()}.png" srcset="https://flagcdn.com/48x36/${c.toLowerCase()}.png 2x" width="24" height="18" alt="" loading="lazy">` : '<span class="fl fx"></span>';
const CN = c => `<span class="cn">${FL(c)}<span data-cc="${E(c)}">${c === 'XX' || !c ? 'Unknown' : c === 'T1' ? 'Tor Network' : E(c)}</span></span>`;
const WHEN = ts => ts ? new Date(ts).toLocaleString('en-GB', { timeZone: 'Asia/Karachi', day: '2-digit', month: 'short', year: 'numeric', hour: '2-digit', minute: '2-digit' }) : '—';
const NUM = n => Number(n || 0).toLocaleString('en-US');
const STARS = n => '<span class="st">' + '★'.repeat(n) + '<i>' + '★'.repeat(5 - n) + '</i></span>';
const csvOut = (name, head, rows) => new Response('﻿' + [head, ...rows].map(r => r.map(x => { x = String(x == null ? '' : x); if (/^[=+\-@]/.test(x)) x = "'" + x; return /[",\n]/.test(x) ? '"' + x.replace(/"/g, '""') + '"' : x; }).join(',')).join('\n'), { headers: { 'Content-Type': 'text/csv; charset=utf-8', 'Content-Disposition': `attachment; filename="nexora-tools-${name}.csv"`, 'Cache-Control': 'no-store' } });
const ADMIN_CSS = `:root{--ink:#1F1D1A;--paper:#fff;--sand:#F6F5F1;--blue:#2B6FF3;--coral:#FF6A4D;--line:#E7E4DC;--mute:#6F6B63}*{box-sizing:border-box}body{margin:0;font:14.5px/1.5 system-ui,-apple-system,"Segoe UI",Roboto,sans-serif;background:var(--sand);color:var(--ink)}a{color:var(--blue);text-decoration:none}a:hover{text-decoration:underline}
.sd{position:fixed;inset:0 auto 0 0;width:232px;background:var(--paper);border-right:1px solid var(--line);padding:18px 12px;overflow:auto;display:flex;flex-direction:column;gap:2px}.sd h1{font-size:17px;margin:0 8px 2px;letter-spacing:-.01em}.sd h1 em{font-style:normal;color:var(--blue)}.sd p{margin:0 8px 14px;color:var(--mute);font-size:12.5px}.sd a.t{display:flex;justify-content:space-between;align-items:center;padding:9px 12px;border-radius:10px;color:var(--ink);font-weight:600}.sd a.t:hover{background:var(--sand);text-decoration:none}.sd a.t.on{background:var(--ink);color:#fff}.sd a.t small{font-weight:600;opacity:.65}.sd .sp{flex:1}.sd .lo{color:var(--mute);padding:9px 12px}
.mn{margin-left:232px;padding:22px 26px 80px;max-width:1280px}.top{display:flex;justify-content:space-between;align-items:center;gap:14px;flex-wrap:wrap;margin-bottom:18px}.top h2{margin:0;font-size:24px;letter-spacing:-.02em}.top .m{margin:2px 0 0}.rg{display:flex;background:var(--paper);border:1px solid var(--line);border-radius:12px;padding:3px}.rg a{padding:7px 13px;border-radius:9px;color:var(--ink);font-weight:600;font-size:13px}.rg a.on{background:var(--blue);color:#fff}.rg a:hover{text-decoration:none}
.m{color:var(--mute)}.g{display:grid;grid-template-columns:repeat(auto-fill,minmax(178px,1fr));gap:12px;margin-bottom:14px}.k{background:var(--paper);border:1px solid var(--line);border-radius:16px;padding:15px 16px}.k span{color:var(--mute);font-size:12.5px;font-weight:600;display:block}.k b{display:block;font-size:27px;letter-spacing:-.02em;margin:2px 0;font-variant-numeric:tabular-nums}.k i{font-style:normal;font-size:12.5px;font-weight:700}.k b span{display:inline;font:inherit;color:inherit}.up{color:var(--blue)}.dn{color:var(--coral)}.fl0{color:var(--mute)}
.c{background:var(--paper);border:1px solid var(--line);border-radius:16px;padding:18px;margin-bottom:14px}.c h3{margin:0 0 4px;font-size:16px}.c>.m{margin:0 0 12px;font-size:13px}.two{display:grid;grid-template-columns:1fr 1fr;gap:14px}.two>.c{margin-bottom:0}.two{margin-bottom:14px}
.ch{display:flex;align-items:flex-end;gap:3px;height:170px}.ch div{flex:1;min-width:2px;background:var(--blue);border-radius:4px 4px 0 0;position:relative}.ch div:hover{background:var(--ink)}.ch div:hover::after{content:attr(data-t);position:absolute;bottom:100%;left:50%;transform:translateX(-50%);background:var(--ink);color:#fff;font-size:12px;font-weight:600;padding:4px 8px;border-radius:7px;white-space:nowrap;margin-bottom:6px;z-index:5}.ch.co div{background:var(--coral)}.ax{display:flex;justify-content:space-between;color:var(--mute);font-size:12px;margin-top:6px}
.rk{display:grid;gap:7px}.rk div{display:grid;grid-template-columns:minmax(0,1fr) auto;gap:10px;align-items:center;position:relative;padding:7px 10px;border-radius:9px;overflow:hidden}.rk div::before{content:"";position:absolute;inset:0 auto 0 0;width:var(--w);background:#EAF1FE;border-radius:9px}.rk div>*{position:relative}.rk b{font-variant-numeric:tabular-nums}.rk small{color:var(--mute);font-weight:600;margin-left:6px}.rk span{overflow:hidden;text-overflow:ellipsis;white-space:nowrap}
.fl{width:24px;height:18px;border-radius:3px;box-shadow:0 0 0 1px rgba(31,29,26,.12);vertical-align:-3px;margin-right:8px;object-fit:cover;display:inline-block}.fx{background:var(--line)}.cn{white-space:nowrap}
table{width:100%;border-collapse:collapse}th,td{text-align:left;padding:10px 12px;border-bottom:1px solid var(--line);vertical-align:top}th{font-size:12.5px;color:var(--mute);font-weight:700;background:var(--sand);position:sticky;top:0;cursor:pointer;white-space:nowrap}tr:last-child td{border-bottom:0}.tw{overflow:auto;max-height:640px;border:1px solid var(--line);border-radius:12px}td.n,th.n{text-align:right;font-variant-numeric:tabular-nums}
.bar{display:flex;gap:10px;align-items:center;flex-wrap:wrap;margin-bottom:12px}input.q{height:38px;border:1px solid var(--line);border-radius:10px;padding:0 12px;min-width:230px;font:inherit;background:var(--paper)}.btn{display:inline-block;background:var(--ink);color:#fff;font-weight:700;padding:9px 14px;border-radius:10px;border:0;font:inherit;font-weight:700;cursor:pointer;font-size:13px}.btn:hover{text-decoration:none;background:var(--blue)}.btn.s{background:var(--sand);color:var(--ink);border:1px solid var(--line);padding:5px 10px;font-size:12.5px}.btn.s:hover{background:var(--line)}.btn.d{background:var(--paper);color:var(--coral);border:1px solid var(--line);padding:5px 10px;font-size:12.5px}.btn.d:hover{background:var(--coral);color:#fff}form.i{display:inline}
.st{color:var(--coral);letter-spacing:1px;white-space:nowrap}.st i{color:var(--line);font-style:normal}.tag{display:inline-block;font-size:12px;font-weight:700;padding:2px 8px;border-radius:99px;background:#EAF1FE;color:var(--blue)}.tag.r{background:#FFE9E4;color:#C8391D}.dot{display:inline-block;width:9px;height:9px;border-radius:50%;background:var(--blue);margin-right:6px;animation:p 1.6s infinite}@keyframes p{50%{opacity:.35}}
.lv{display:grid;gap:6px}.lv div{display:flex;justify-content:space-between;gap:10px;padding:8px 10px;border-radius:9px;background:var(--sand)}.sec{display:none}.sec.on{display:block}.dist{display:grid;grid-template-columns:repeat(auto-fit,minmax(110px,1fr));gap:8px}
@media(max-width:900px){.sd{position:static;width:auto;flex-direction:row;overflow:auto;border-right:0;border-bottom:1px solid var(--line);padding:10px}.sd{align-items:center}.sd h1,.sd p,.sd .sp{display:none}.sd a.t{white-space:nowrap;gap:8px}.mn{margin-left:0;padding:16px 14px 60px}.two{grid-template-columns:1fr}}`;
const ADMIN_JS = `(function(){var D;try{D=new Intl.DisplayNames(['en'],{type:'region'})}catch(e){}
function names(r){(r||document).querySelectorAll('[data-cc]').forEach(function(e){var c=e.getAttribute('data-cc');if(D&&/^[A-Z]{2}$/.test(c)&&c!=='XX'&&c!=='T1'){try{e.textContent=D.of(c)}catch(x){}}})}names();
function show(){var h=(location.hash||'#overview').slice(1);if(!document.getElementById(h))h='overview';document.querySelectorAll('.sec').forEach(function(s){s.classList.toggle('on',s.id===h)});document.querySelectorAll('.sd a.t').forEach(function(a){a.classList.toggle('on',a.getAttribute('href')==='#'+h)});document.querySelectorAll('.rg a').forEach(function(a){a.hash=h});document.querySelectorAll('input[name=back]').forEach(function(i){i.value=h});scrollTo(0,0)}
addEventListener('hashchange',show);show();
document.querySelectorAll('input.q').forEach(function(i){i.addEventListener('input',function(){var v=i.value.toLowerCase(),t=document.getElementById(i.getAttribute('data-for'));t.querySelectorAll('tbody tr').forEach(function(r){r.hidden=r.textContent.toLowerCase().indexOf(v)<0})})});
document.querySelectorAll('th').forEach(function(th){th.addEventListener('click',function(){var tb=th.closest('table').tBodies[0],i=[].indexOf.call(th.parentNode.children,th),d=th.dataset.d==='1'?-1:1;th.dataset.d=d===1?'1':'0';[].slice.call(tb.rows).sort(function(a,b){var x=a.cells[i]?a.cells[i].getAttribute('data-v')||a.cells[i].textContent:'',y=b.cells[i]?b.cells[i].getAttribute('data-v')||b.cells[i].textContent:'',nx=parseFloat(x.replace(/,/g,'')),ny=parseFloat(y.replace(/,/g,''));return(isNaN(nx)||isNaN(ny)?x.localeCompare(y):nx-ny)*d}).forEach(function(r){tb.appendChild(r)})})});
document.querySelectorAll('form[data-ask]').forEach(function(f){f.addEventListener('submit',function(e){if(!confirm(f.getAttribute('data-ask')))e.preventDefault()})});
function esc(s){return String(s).replace(/[&<>"]/g,function(c){return{'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}[c]})}
function fl(c){return /^[A-Z]{2}$/.test(c)&&c!=='XX'&&c!=='T1'?'<img class="fl" src="https://flagcdn.com/24x18/'+c.toLowerCase()+'.png" width="24" height="18" alt="">':'<span class="fl fx"></span>'}
function live(){fetch('/admin/live.json',{credentials:'same-origin'}).then(function(r){return r.json()}).then(function(d){document.querySelectorAll('[data-live=on]').forEach(function(e){e.textContent=d.online});document.querySelectorAll('[data-live=today]').forEach(function(e){e.textContent=d.today.toLocaleString('en-US')});var b=document.getElementById('lv');if(b){b.innerHTML=d.list.length?d.list.map(function(x){return '<div><span><span class="cn">'+fl(x.c)+'<span data-cc="'+esc(x.c)+'">'+esc(x.c)+'</span></span> &nbsp; <a target="_blank" href="https://tools.nexorallc.co'+esc(x.p)+'">'+esc(x.p)+'</a></span><span class="m">'+x.ago+'s ago</span></div>'}).join(''):'<p class="m">Nobody is online at this moment.</p>';names(b)}}).catch(function(){})}
setInterval(function(){if(!document.hidden)live()},15000)})();`;

async function dashboard(req, env, p, url) {
  await ensure(env);
  const now = Date.now(), iso = d => new Date(now - d * 864e5).toISOString().slice(0, 10), today = iso(0);
  const D = [7, 30, 90, 365].includes(+url.searchParams.get('d')) ? +url.searchParams.get('d') : 30;
  const since = iso(D - 1), prev = iso(2 * D - 1);
  const P = (sql, ...b) => env.DB.prepare(sql).bind(...b);
  if (p === '/admin/act' && req.method === 'POST') {
    if ((req.headers.get('Origin') || url.origin) !== url.origin) return new Response('Forbidden', { status: 403 });
    const f = await req.formData(), kind = String(f.get('kind') || ''), id = String(f.get('id') || '').slice(0, 200), n = parseInt(id, 10) || 0, back = String(f.get('back') || 'overview').replace(/[^a-z]/g, '');
    const run = { 'rv-hide': () => [P('UPDATE reviews SET status = 0 WHERE id = ?', n)], 'rv-show': () => [P('UPDATE reviews SET status = 1 WHERE id = ?', n)], 'rv-del': () => [P('DELETE FROM reviews WHERE id = ?', n)], 'u-ban': () => [P('UPDATE users SET banned = 1 WHERE id = ?', n), P('DELETE FROM sessions WHERE uid = ?', n), P('UPDATE reviews SET status = 0 WHERE uid = ?', n)], 'u-unban': () => [P('UPDATE users SET banned = 0 WHERE id = ?', n)], 'u-del': () => [P('DELETE FROM sessions WHERE uid = ?', n), P('DELETE FROM workspace WHERE uid = ?', n), P('DELETE FROM reviews WHERE uid = ?', n), P('DELETE FROM users WHERE id = ?', n)], 'rq-del': () => [P('DELETE FROM requests WHERE rowid = ?', n)], 'fn-del': () => [P('DELETE FROM feedback_notes WHERE rowid = ?', n)], 'sub-del': () => [P('DELETE FROM subscribers WHERE email = ?', id)] }[kind];
    if (kind.startsWith('rv-')) { const r = await P('SELECT path FROM reviews WHERE id = ?', n).first(); if (r) await caches.default.delete(new Request('https://cache.nexora/reviews' + r.path)); }
    if (run) await env.DB.batch(run());
    return new Response(null, { status: 303, headers: { Location: `/admin?d=${D}#${back}` } });
  }
  if (p === '/admin/live.json') {
    const [l, t] = await env.DB.batch([P('SELECT path p, country c, ts FROM presence WHERE ts > ? ORDER BY ts DESC LIMIT 100', now - 75000), P('SELECT COALESCE(SUM(n),0) n FROM visits WHERE day = ?', today)]);
    return new Response(JSON.stringify({ online: l.results.length, today: t.results[0].n, list: l.results.map(x => ({ p: x.p, c: x.c, ago: Math.max(0, Math.round((now - x.ts) / 1000)) })) }), { headers: { 'Content-Type': 'application/json', 'Cache-Control': 'no-store' } });
  }
  if (p.startsWith('/admin/export/') || p === '/admin/subscribers.csv') {
    const k = p === '/admin/subscribers.csv' ? 'subscribers' : p.slice(14).replace('.csv', ''), T = ts => new Date(ts).toISOString().replace('T', ' ').slice(0, 19);
    const q = async (sql, ...b) => (await P(sql, ...b).all()).results;
    if (k === 'subscribers') return csvOut(k, ['Email', 'Subscribed At (UTC)', 'Country'], (await q('SELECT email, ts, country FROM subscribers ORDER BY ts DESC')).map(r => [r.email, T(r.ts), r.country]));
    if (k === 'users') return csvOut(k, ['ID', 'Name', 'Email', 'Country', 'Joined (UTC)', 'Last Sign In (UTC)', 'Suspended'], (await q('SELECT id, name, email, country, ts, last, banned FROM users ORDER BY ts DESC')).map(r => [r.id, r.name, r.email, r.country, T(r.ts), T(r.last || r.ts), r.banned ? 'Yes' : 'No']));
    if (k === 'reviews') return csvOut(k, ['Tool', 'Name', 'Stars', 'Review', 'Country', 'Date (UTC)', 'Visible'], (await q('SELECT path, name, stars, body, country, ts, status FROM reviews ORDER BY ts DESC')).map(r => [r.path, r.name, r.stars, r.body, r.country, T(r.ts), r.status ? 'Yes' : 'No']));
    if (k === 'countries') return csvOut(k, ['Country', 'Visitors'], (await q('SELECT country c, SUM(n) n FROM visits WHERE day >= ? GROUP BY country ORDER BY n DESC', since)).map(r => [r.c, r.n]));
    if (k === 'pages') return csvOut(k, ['Page', 'Opens'], (await q('SELECT path p, SUM(n) n FROM toolhits WHERE day >= ? GROUP BY path ORDER BY n DESC LIMIT 5000', since)).map(r => [r.p, r.n]));
    if (k === 'days') return csvOut(k, ['Day', 'Visitors'], (await q('SELECT day d, SUM(n) n FROM visits GROUP BY day ORDER BY day')).map(r => [r.d, r.n]));
    if (k === 'searches') return csvOut(k, ['Search', 'Found Results', 'Times'], (await q("SELECT k, v, SUM(n) n FROM agg WHERE day >= ? AND k IN ('q','q0') GROUP BY k, v ORDER BY n DESC LIMIT 5000", since)).map(r => [r.v, r.k === 'q' ? 'Yes' : 'No', r.n]));
    if (k === 'requests') return csvOut(k, ['Requested Tool', 'Email', 'Country', 'Date (UTC)'], (await q('SELECT tool, email, country, ts FROM requests ORDER BY ts DESC')).map(r => [r.tool, r.email, r.country, T(r.ts)]));
    return new Response('Not found', { status: 404 });
  }
  const R = (await env.DB.batch([
    P('SELECT day d, SUM(n) n FROM visits WHERE day >= ? GROUP BY day ORDER BY day', prev),
    P('SELECT day d, SUM(n) n FROM toolhits WHERE day >= ? GROUP BY day ORDER BY day', prev),
    P('SELECT country c, SUM(n) n FROM visits WHERE day >= ? GROUP BY country ORDER BY n DESC', since),
    P('SELECT country c, SUM(n) n FROM visits WHERE day = ? GROUP BY country ORDER BY n DESC', today),
    P('SELECT path p, country c, ts FROM presence WHERE ts > ? ORDER BY ts DESC LIMIT 100', now - 75000),
    P("SELECT path p, SUM(n) n FROM toolhits WHERE day >= ? AND path NOT LIKE '/blog/%' GROUP BY path ORDER BY n DESC LIMIT 60", since),
    P("SELECT path p, SUM(n) n FROM toolhits WHERE day >= ? AND path LIKE '/blog/%' GROUP BY path ORDER BY n DESC LIMIT 40", since),
    P("SELECT k, v, SUM(n) n FROM agg WHERE day >= ? AND k IN ('dev','br','os','ref','hr','bot') GROUP BY k, v ORDER BY n DESC", since),
    P("SELECT v, SUM(n) n FROM agg WHERE day >= ? AND k = 'q' GROUP BY v ORDER BY n DESC LIMIT 60", since),
    P("SELECT v, SUM(n) n FROM agg WHERE day >= ? AND k = 'q0' GROUP BY v ORDER BY n DESC LIMIT 60", since),
    P('SELECT u.id, u.email, u.name, u.ts, u.country, u.last, u.banned, (SELECT COUNT(*) FROM reviews r WHERE r.uid = u.id) rv, (SELECT LENGTH(data) FROM workspace w WHERE w.uid = u.id) ws FROM users u ORDER BY u.ts DESC LIMIT 500'),
    P("SELECT substr(datetime(ts / 1000, 'unixepoch'), 1, 10) d, COUNT(*) n FROM users WHERE ts >= ? GROUP BY d ORDER BY d", now - 2 * D * 864e5),
    P('SELECT r.id, r.path, r.name, r.stars, r.body, r.ts, r.country, r.status, u.email FROM reviews r LEFT JOIN users u ON u.id = r.uid ORDER BY r.ts DESC LIMIT 300'),
    P('SELECT COUNT(*) n, COALESCE(AVG(stars), 0) a FROM reviews WHERE status = 1'),
    P('SELECT email, ts, country FROM subscribers ORDER BY ts DESC'),
    P('SELECT rowid id, ts, tool, email, country FROM requests ORDER BY ts DESC LIMIT 300'),
    P('SELECT path, up, down FROM feedback ORDER BY (up + down) DESC LIMIT 80'),
    P('SELECT rowid id, ts, path, v, note, country FROM feedback_notes ORDER BY ts DESC LIMIT 150'),
    P('SELECT (SELECT COALESCE(SUM(n), 0) FROM visits) v, (SELECT COUNT(*) FROM users) u, (SELECT COUNT(*) FROM workspace) w, (SELECT COALESCE(SUM(n), 0) FROM toolhits) h, (SELECT COUNT(DISTINCT country) FROM visits) c, (SELECT COUNT(DISTINCT path) FROM toolhits WHERE day >= ?) dp', since),
    P('SELECT path p, COUNT(*) n, AVG(stars) a FROM reviews WHERE status = 1 GROUP BY path ORDER BY n DESC LIMIT 40'),
    P('SELECT country c, SUM(n) n FROM visits GROUP BY country ORDER BY n DESC'),
  ])).map(x => x.results);
  const [dv, dh, cs, ct, live, tp, tb, ag, qs, q0, us, su, rv, rs, subs, rq, fb, fn, tot, rp, ca] = R, T = tot[0];
  const split = rows => { let a = 0, b = 0; rows.forEach(x => { if (x.d >= since) a += x.n; else b += x.n; }); return [a, b]; };
  const [v1, v0] = split(dv), [h1, h0] = split(dh), [s1, s0] = split(su);
  const delta = (a, b) => b ? `<i class="${a >= b ? 'up' : 'dn'}">${a >= b ? '▲' : '▼'} ${Math.abs(Math.round((a - b) / b * 100))}%</i> <span style="display:inline;font-weight:500">vs previous ${D} days</span>` : '<i class="fl0">No earlier data</i>';
  const kpi = (l, v, x = '') => `<div class="k"><span>${l}</span><b>${v}</b>${x}</div>`;
  const series = rows => { const m = new Map(rows.map(x => [x.d, x.n])); if (D > 90) { const o = new Map(); for (let i = D - 1; i >= 0; i--) { const d = iso(i), k = d.slice(0, 7); o.set(k, (o.get(k) || 0) + (m.get(d) || 0)); } return [...o].map(([d, n]) => ({ d, n })); } const o = []; for (let i = D - 1; i >= 0; i--) { const d = iso(i); o.push({ d, n: m.get(d) || 0 }); } return o; };
  const chart = (rows, cls = '') => { const mx = Math.max(1, ...rows.map(x => x.n)); return `<div class="ch ${cls}">${rows.map(x => `<div data-t="${E(x.d)}: ${NUM(x.n)}" style="height:${Math.max(1.5, x.n / mx * 100)}%"></div>`).join('')}</div><div class="ax"><span>${E(rows[0] ? rows[0].d : '')}</span><span>Peak: ${NUM(mx)}</span><span>${E(rows.length ? rows[rows.length - 1].d : '')}</span></div>`; };
  const rank = (rows, label, empty = 'No data yet.', lim = 12) => { const sum = rows.reduce((a, x) => a + x.n, 0) || 1, mx = Math.max(1, ...rows.map(x => x.n)); return rows.length ? `<div class="rk">${rows.slice(0, lim).map(x => `<div style="--w:${Math.round(x.n / mx * 100)}%"><span>${label(x)}</span><b>${NUM(x.n)}<small>${(x.n / sum * 100).toFixed(1)}%</small></b></div>`).join('')}</div>` : `<p class="m">${empty}</p>`; };
  const of = k => ag.filter(x => x.k === k).map(x => ({ v: x.v, n: x.n }));
  const hrs = (() => { const m = new Map(of('hr').map(x => [x.v, x.n])); return [...Array(24)].map((_, i) => ({ d: String(i).padStart(2, '0') + ':00', n: m.get(String(i).padStart(2, '0')) || 0 })); })();
  const best = series(dv).reduce((a, x) => x.n > a.n ? x : a, { d: '—', n: 0 });
  const link = pth => `<a target="_blank" href="https://tools.nexorallc.co${E(pth)}">${E(pth)}</a>`;
  const act = (kind, id, label, cls = 's', ask = '') => `<form class="i" method="POST" action="/admin/act?d=${D}"${ask ? ` data-ask="${E(ask)}"` : ''}><input type="hidden" name="kind" value="${kind}"><input type="hidden" name="id" value="${E(id)}"><input type="hidden" name="back" value=""><button class="btn ${cls}">${label}</button></form>`;
  const table = (id, heads, rows, empty) => `<div class="tw"><table id="${id}"><thead><tr>${heads.map(h => `<th${h.endsWith('#') ? ' class="n"' : ''}>${h.replace('#', '')}</th>`).join('')}</tr></thead><tbody>${rows.join('') || `<tr><td colspan="${heads.length}" class="m">${empty}</td></tr>`}</tbody></table></div>`;
  const tools = (id, key) => `<div class="bar"><input class="q" data-for="${id}" placeholder="Filter This Table">${key ? `<a class="btn" href="/admin/export/${key}.csv?d=${D}">Download CSV</a>` : ''}</div>`;
  const pending = rv.filter(x => !x.status).length;
  const tabs = [['overview', 'Overview', ''], ['live', 'Live Now', live.length], ['audience', 'Audience', cs.length], ['content', 'Pages And Tools', ''], ['searches', 'Site Searches', qs.length + q0.length], ['users', 'Users', T.u], ['reviews', 'Reviews', rv.length], ['subscribers', 'Subscribers', subs.length], ['requests', 'Tool Requests', rq.length], ['feedback', 'Feedback', fn.length], ['exports', 'Exports', '']];
  const body = `<nav class="sd"><h1>NEXORA <em>Tools</em></h1><p>Admin Dashboard</p>${tabs.map(t => `<a class="t" href="#${t[0]}"><span>${t[1]}</span><small>${t[2] === '' ? '' : NUM(t[2])}</small></a>`).join('')}<span class="sp"></span><a class="lo" target="_blank" href="https://tools.nexorallc.co/">Open Website ↗</a><a class="lo" href="/admin/logout">Log Out</a></nav>
<main class="mn"><div class="top"><div><h2>Dashboard</h2><p class="m">${E(since)} to ${E(today)} · Times shown in Pakistan time</p></div><div class="rg">${[7, 30, 90, 365].map(d => `<a class="${d === D ? 'on' : ''}" href="/admin?d=${d}">${d === 365 ? '12 Months' : d + ' Days'}</a>`).join('')}</div></div>

<section class="sec" id="overview"><div class="g">${kpi('<span class="dot"></span>Online Now', `<span data-live="on">${live.length}</span>`)}${kpi('Visitors Today', `<span data-live="today">${NUM(ct.reduce((a, x) => a + x.n, 0))}</span>`)}${kpi(`Visitors (${D} Days)`, NUM(v1), delta(v1, v0))}${kpi(`Page Opens (${D} Days)`, NUM(h1), delta(h1, h0))}${kpi('Pages Per Visitor', v1 ? (h1 / v1).toFixed(1) : '0')}${kpi('Average Visitors Per Day', NUM(Math.round(v1 / D)))}${kpi('Best Day', NUM(best.n), `<i class="fl0">${E(best.d)}</i>`)}${kpi('Countries Reached', NUM(T.c))}${kpi(`New Users (${D} Days)`, NUM(s1), delta(s1, s0))}${kpi('Registered Users', NUM(T.u))}${kpi('Saved Workspaces', NUM(T.w))}${kpi('Reviews', NUM(rs[0].n), `<i class="fl0">${rs[0].n ? rs[0].a.toFixed(1) + ' ★ average' : 'No reviews yet'}</i>`)}${kpi('Email Subscribers', NUM(subs.length))}${kpi('Different Pages Opened', NUM(T.dp))}${kpi(`Bot Visits Filtered (${D} Days)`, NUM(of('bot').reduce((x, y) => x + y.n, 0)), '<i class="fl0">Not counted as visitors</i>')}${kpi('All-Time Visitors', NUM(T.v))}${kpi('All-Time Page Opens', NUM(T.h))}</div>
<div class="c"><h3>Visitors ${D > 90 ? 'Per Month' : 'Per Day'}</h3><p class="m">Unique visitors. Hover a bar to see the exact number.</p>${chart(series(dv))}</div>
<div class="two"><div class="c"><h3>Page Opens ${D > 90 ? 'Per Month' : 'Per Day'}</h3><p class="m">Every tool, blog post and listing page that was opened.</p>${chart(series(dh), 'co')}</div><div class="c"><h3>Busiest Hours</h3><p class="m">Page opens by hour of the day, Pakistan time.</p>${chart(hrs)}</div></div>
<div class="two"><div class="c"><h3>Top Countries</h3><p class="m">Last ${D} days.</p>${rank(cs, x => CN(x.c), 'No visits yet.', 8)}</div><div class="c"><h3>Top Pages</h3><p class="m">Last ${D} days.</p>${rank(tp, x => link(x.p), 'No page opens yet.', 8)}</div></div></section>

<section class="sec" id="live"><div class="g">${kpi('<span class="dot"></span>Online Now', `<span data-live="on">${live.length}</span>`)}${kpi('Visitors Today', `<span data-live="today">${NUM(ct.reduce((a, x) => a + x.n, 0))}</span>`)}${kpi('Countries Today', NUM(ct.length))}</div><div class="c"><h3>Who Is On The Site Right Now</h3><p class="m">Refreshes by itself every 15 seconds.</p><div class="lv" id="lv">${live.map(x => `<div><span>${CN(x.c)} &nbsp; ${link(x.p)}</span><span class="m">${Math.max(0, Math.round((now - x.ts) / 1000))}s ago</span></div>`).join('') || '<p class="m">Nobody is online at this moment.</p>'}</div></div><div class="c"><h3>Countries Today</h3><p class="m">Unique visitors since midnight UTC.</p>${rank(ct, x => CN(x.c), 'No visits yet today.', 30)}</div></section>

<section class="sec" id="audience"><div class="two"><div class="c"><h3>Devices</h3><p class="m">Counted once per visitor per day.</p>${rank(of('dev'), x => E(x.v), 'Collecting data. This fills in as visitors arrive.')}</div><div class="c"><h3>Where Visitors Come From</h3><p class="m">The site that sent each visitor.</p>${rank(of('ref'), x => E(x.v), 'Collecting data. This fills in as visitors arrive.')}</div></div><div class="two"><div class="c"><h3>Browsers</h3><p class="m">Last ${D} days.</p>${rank(of('br'), x => E(x.v), 'Collecting data.')}</div><div class="c"><h3>Operating Systems</h3><p class="m">Last ${D} days.</p>${rank(of('os'), x => E(x.v), 'Collecting data.')}</div></div>
<div class="c"><h3>Filtered Bots And Data Centres</h3><p class="m">Page opens from crawlers and server networks. These are kept out of every visitor number from now on.</p>${rank(of('bot'), x => E(x.v), 'No automated traffic recorded yet.', 15)}</div><div class="c"><h3>All Countries</h3><p class="m">Visitors in the last ${D} days, with all-time totals.</p>${tools('t-c', 'countries')}${(() => { const all = new Map(ca.map(x => [x.c, x.n])), td = new Map(ct.map(x => [x.c, x.n])), sum = cs.reduce((a, x) => a + x.n, 0) || 1; return table('t-c', ['Country', 'Code', `Visitors (${D} Days)#`, 'Share#', 'Today#', 'All Time#'], cs.map(x => `<tr><td>${CN(x.c)}</td><td>${E(x.c)}</td><td class="n">${NUM(x.n)}</td><td class="n">${(x.n / sum * 100).toFixed(1)}%</td><td class="n">${NUM(td.get(x.c) || 0)}</td><td class="n">${NUM(all.get(x.c) || 0)}</td></tr>`), 'No visits yet.'); })()}</div></section>

<section class="sec" id="content"><div class="c"><h3>Most Opened Tools And Pages</h3><p class="m">Last ${D} days.</p>${tools('t-p', 'pages')}${table('t-p', ['Page', 'Opens#'], tp.map(r => `<tr><td>${link(r.p)}</td><td class="n">${NUM(r.n)}</td></tr>`), 'No data yet.')}</div><div class="c"><h3>Most Read Blog Posts</h3><p class="m">Last ${D} days.</p>${table('t-b', ['Post', 'Opens#'], tb.map(r => `<tr><td>${link(r.p)}</td><td class="n">${NUM(r.n)}</td></tr>`), 'No data yet.')}</div><div class="c"><h3>Best Reviewed Tools</h3><p class="m">Tools with the most published reviews.</p>${table('t-rp', ['Tool', 'Reviews#', 'Average#'], rp.map(r => `<tr><td>${link(r.p)}</td><td class="n">${r.n}</td><td class="n">${r.a.toFixed(1)}</td></tr>`), 'No reviews yet.')}</div></section>

<section class="sec" id="searches"><div class="two"><div class="c"><h3>What Visitors Search For</h3><p class="m">Searches typed in the site search box that found a tool.</p>${rank(qs.map(x => ({ v: x.v, n: x.n })), x => E(x.v), 'No searches recorded yet.', 60)}</div><div class="c"><h3>Searches With No Result</h3><p class="m">Tools people looked for and did not find. Good ideas for what to build next.</p>${rank(q0.map(x => ({ v: x.v, n: x.n })), x => E(x.v), 'No missed searches yet.', 60)}</div></div><a class="btn" href="/admin/export/searches.csv?d=${D}">Download CSV</a></section>

<section class="sec" id="users"><div class="g">${kpi('Registered Users', NUM(T.u))}${kpi(`New (${D} Days)`, NUM(s1), delta(s1, s0))}${kpi('Saved Workspaces', NUM(T.w))}${kpi('Suspended', NUM(us.filter(x => x.banned).length))}</div><div class="c"><h3>New Users Per Day</h3><p class="m">Accounts created on the website.</p>${chart(series(su))}</div><div class="c"><h3>Users</h3><p class="m">The newest 500 accounts. Passwords are stored only as salted hashes and cannot be read by anyone.</p>${tools('t-u', 'users')}${table('t-u', ['Name', 'Email', 'Country', 'Joined', 'Last Sign In', 'Reviews#', 'Workspace', 'Actions'], us.map(r => `<tr><td>${E(r.name)}${r.banned ? ' <span class="tag r">Suspended</span>' : ''}</td><td>${E(r.email)}</td><td>${CN(r.country)}</td><td data-v="${r.ts}">${WHEN(r.ts)}</td><td data-v="${r.last || 0}">${WHEN(r.last)}</td><td class="n">${r.rv}</td><td>${r.ws ? '<span class="tag">Saved</span>' : '—'}</td><td>${r.banned ? act('u-unban', r.id, 'Restore') : act('u-ban', r.id, 'Suspend', 's', 'Suspend this user and hide their reviews?')} ${act('u-del', r.id, 'Delete', 'd', 'Delete this account, its workspace and its reviews for good?')}</td></tr>`), 'No users have signed up yet.')}</div></section>

<section class="sec" id="reviews"><div class="g">${kpi('Published Reviews', NUM(rs[0].n))}${kpi('Average Rating', rs[0].n ? rs[0].a.toFixed(2) + ' ★' : '—')}${kpi('Hidden Reviews', NUM(pending))}</div><div class="c"><h3>Reviews</h3><p class="m">The newest 300 reviews. Hide a review to take it off the website without deleting it.</p>${tools('t-r', 'reviews')}${table('t-r', ['Tool', 'Rating', 'Review', 'By', 'Country', 'Date', 'Actions'], rv.map(r => `<tr><td>${link(r.path)}</td><td data-v="${r.stars}">${STARS(r.stars)}</td><td>${E(r.body) || '<span class="m">Rating only</span>'}${r.status ? '' : ' <span class="tag r">Hidden</span>'}</td><td>${E(r.name)}<br><span class="m">${E(r.email || '')}</span></td><td>${CN(r.country)}</td><td data-v="${r.ts}">${WHEN(r.ts)}</td><td>${r.status ? act('rv-hide', r.id, 'Hide') : act('rv-show', r.id, 'Show')} ${act('rv-del', r.id, 'Delete', 'd', 'Delete this review for good?')}</td></tr>`), 'No reviews yet.')}</div></section>

<section class="sec" id="subscribers"><div class="c"><h3>Email Subscribers</h3><p class="m">People who asked to hear about new tools.</p>${tools('t-s', 'subscribers')}${table('t-s', ['Email', 'Country', 'Subscribed', 'Actions'], subs.map(r => `<tr><td>${E(r.email)}</td><td>${CN(r.country)}</td><td data-v="${r.ts}">${WHEN(r.ts)}</td><td>${act('sub-del', r.email, 'Remove', 'd', 'Remove this subscriber?')}</td></tr>`), 'No subscribers yet.')}</div></section>

<section class="sec" id="requests"><div class="c"><h3>Tool Requests</h3><p class="m">Tools that visitors asked for.</p>${tools('t-q', 'requests')}${table('t-q', ['Requested Tool', 'Email', 'Country', 'Date', 'Actions'], rq.map(r => `<tr><td>${E(r.tool)}</td><td>${E(r.email || '—')}</td><td>${CN(r.country)}</td><td data-v="${r.ts}">${WHEN(r.ts)}</td><td>${act('rq-del', r.id, 'Done', 's', 'Mark this request as done and remove it?')}</td></tr>`), 'No requests yet.')}</div></section>

<section class="sec" id="feedback"><div class="c"><h3>Helpful Or Not</h3><p class="m">Thumbs up and thumbs down per tool.</p>${table('t-f', ['Tool', 'Helpful#', 'Not Helpful#', 'Score#'], fb.map(r => `<tr><td>${link(r.path)}</td><td class="n">${r.up}</td><td class="n">${r.down}</td><td class="n">${Math.round(r.up / Math.max(1, r.up + r.down) * 100)}%</td></tr>`), 'No ratings yet.')}</div><div class="c"><h3>Feedback Messages</h3><p class="m">Notes visitors left after rating a tool.</p>${tools('t-n', '')}${table('t-n', ['Tool', 'Rating', 'Message', 'Country', 'Date', 'Actions'], fn.map(r => `<tr><td>${link(r.path)}</td><td>${r.v > 0 ? '<span class="tag">Helpful</span>' : r.v < 0 ? '<span class="tag r">Not Helpful</span>' : '—'}</td><td>${E(r.note)}</td><td>${CN(r.country)}</td><td data-v="${r.ts}">${WHEN(r.ts)}</td><td>${act('fn-del', r.id, 'Remove', 'd', 'Remove this message?')}</td></tr>`), 'No messages yet.')}</div></section>

<section class="sec" id="exports"><div class="c"><h3>Download Your Data</h3><p class="m">CSV files open in Excel and Google Sheets. Range-based files use the ${D}-day range chosen above.</p><div class="dist">${[['days', 'Visitors Per Day'], ['countries', 'Countries'], ['pages', 'Pages And Tools'], ['searches', 'Site Searches'], ['users', 'Users'], ['reviews', 'Reviews'], ['subscribers', 'Subscribers'], ['requests', 'Tool Requests']].map(x => `<a class="btn" style="text-align:center" href="/admin/export/${x[0]}.csv?d=${D}">${x[1]}</a>`).join('')}</div></div></section></main><script>${ADMIN_JS}</script>`;
  return new Response(`<!DOCTYPE html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><meta name="robots" content="noindex"><title>NEXORA Tools Admin</title><link rel="preconnect" href="https://flagcdn.com"><style>${ADMIN_CSS}</style></head><body>${body}</body></html>`, { headers: { 'Content-Type': 'text/html; charset=utf-8', 'Cache-Control': 'no-store', 'X-Robots-Tag': 'noindex', 'Referrer-Policy': 'no-referrer', 'X-Frame-Options': 'DENY' } });
}


// ---- YouTube public data (tag extractor, video data viewer, channel ID finder) ----
async function yt(req, url) {
  const q = (url.searchParams.get('q') || '').trim().slice(0, 300);
  const cache = caches.default, key = new Request('https://cache.nexora/yt?' + encodeURIComponent(q));
  const hit = await cache.match(key); if (hit) { const r = new Response(hit.body, hit); Object.entries(cors(req)).forEach(([k, v]) => r.headers.set(k, v)); return r; }
  const H = { 'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/130 Safari/537.36', 'Accept-Language': 'en-US,en;q=0.9', 'Cookie': 'CONSENT=YES+1' };
  const vid = (q.match(/(?:v=|youtu\.be\/|shorts\/|embed\/|live\/)([\w-]{11})/) || q.match(/^([\w-]{11})$/) || [])[1];
  let out;
  if (vid) {
    const grab = (html, name) => { const i = html.indexOf(name); if (i < 0) return null; let j = html.indexOf('{', i), d = 0, str = false, esc = false; for (let k = j; k < html.length; k++) { const c = html[k]; if (str) { if (esc) esc = false; else if (c === '\\') esc = true; else if (c === '"') str = false; continue; } if (c === '"') str = true; else if (c === '{') d++; else if (c === '}' && --d === 0) { try { return JSON.parse(html.slice(j, k + 1)); } catch { return null; } } } return null; };
    const r1 = await fetch('https://www.youtube.com/watch?v=' + vid + '&hl=en&bpctr=9999999999&has_verified=1', { headers: H });
    const html = await r1.text();
    let d = grab(html, 'ytInitialPlayerResponse') || {};
    if (!d.videoDetails) {
      for (const client of [{ clientName: 'WEB', clientVersion: '2.20241126.01.00' }, { clientName: 'ANDROID', clientVersion: '19.44.38', androidSdkVersion: 34 }, { clientName: 'TVHTML5_SIMPLY_EMBEDDED_PLAYER', clientVersion: '2.0' }]) {
        try { const r = await fetch('https://www.youtube.com/youtubei/v1/player?prettyPrint=false', { method: 'POST', headers: { 'Content-Type': 'application/json', 'User-Agent': H['User-Agent'] }, body: JSON.stringify({ context: { client: { ...client, hl: 'en', gl: 'US' } }, videoId: vid }) }); const j = await r.json(); if (j.videoDetails) { d = { ...j, microformat: d.microformat || j.microformat }; break; } } catch {}
      }
    }
    let v = d.videoDetails || {}; const mf = (d.microformat || {}).playerMicroformatRenderer || {};
    const meta = re => (html.match(re) || [])[1] || '';
    if (!v.title) {
      const o = await fetch('https://www.youtube.com/oembed?format=json&url=' + encodeURIComponent('https://www.youtube.com/watch?v=' + vid)).then(r => r.ok ? r.json() : null).catch(() => null);
      if (!o) return json(req, { error: 'Video not found or not public.', debug: url.searchParams.has('debug') ? { status: r1.status, len: html.length, head: html.slice(0, 300) } : undefined }, 404);
      const kw = meta(/<meta name="keywords" content="([^"]*)"/);
      v = { title: o.title, author: o.author_name, channelId: meta(/"channelId":"(UC[\w-]{22})"/) || meta(/"externalChannelId":"(UC[\w-]{22})"/), keywords: kw ? kw.split(', ') : [], viewCount: meta(/"viewCount":"(\d+)"/) || meta(/<meta itemprop="interactionCount" content="(\d+)"/), lengthSeconds: meta(/"lengthSeconds":"(\d+)"/), shortDescription: meta(/<meta name="description" content="([^"]*)"/) };
    }
    const likes = (html.match(/"label":"([\d,.]+[KMB]?) likes"/) || html.match(/like this video along with ([\d,]+) other/) || [])[1] || '';
    out = { type: 'video', id: vid, title: v.title, channel: v.author, channelId: v.channelId, tags: v.keywords || [], views: +v.viewCount || 0, lengthSeconds: +v.lengthSeconds || 0, description: v.shortDescription || '', isLive: !!v.isLiveContent, category: mf.category || meta(/"category":"([^"]+)"/), uploadDate: mf.uploadDate || mf.publishDate || meta(/<meta itemprop="uploadDate" content="([^"]+)"/) || meta(/"uploadDate":"([^"]+)"/), isFamilySafe: mf.isFamilySafe, availableCountries: (mf.availableCountries || []).length, likes, thumbnails: (v.thumbnail || {}).thumbnails || [] };
  } else {
    let u = q;
    if (/^@[\w.-]+$/.test(q)) u = 'https://www.youtube.com/' + q;
    else if (/^UC[\w-]{22}$/.test(q)) u = 'https://www.youtube.com/channel/' + q;
    else if (!/^https?:\/\/(www\.|m\.)?youtube\.com\//.test(q)) u = 'https://www.youtube.com/@' + q.replace(/^@/, '').replace(/\s+/g, '');
    const html = await (await fetch(u + (u.includes('?') ? '&' : '?') + 'hl=en', { headers: H })).text();
    const id = (html.match(/"externalId":"(UC[\w-]{22})"/) || html.match(/"channelId":"(UC[\w-]{22})"/) || [])[1];
    if (!id) return json(req, { error: 'Channel not found.' }, 404);
    const g = re => (html.match(re) || [])[1] || '';
    out = { type: 'channel', channelId: id, title: g(/<meta property="og:title" content="([^"]*)"/), description: g(/<meta property="og:description" content="([^"]*)"/), avatar: g(/<meta property="og:image" content="([^"]*)"/), handle: g(/"canonicalBaseUrl":"\/(@[^"]+)"/), subscribers: g(/"subscriberCountText":\{[^}]*?"simpleText":"([^"]+)"/) || g(/([\d.,]+[KMB]? subscribers)/), videos: g(/([\d,]+ videos)/), keywords: g(/"keywords":"([^"]*)"/), url: 'https://www.youtube.com/channel/' + id };
  }
  const res = json(req, out);
  const store = new Response(res.clone().body, res); store.headers.set('Cache-Control', 'public, max-age=3600');
  await cache.put(key, store);
  return res;
}

// ---- shared safe page fetcher ----
const safeURL = (u) => { u = String(u || '').trim(); if (!/^https?:\/\//i.test(u)) u = 'https://' + u; const t = new URL(u); if (!/^https?:$/.test(t.protocol) || /^(localhost|127\.|10\.|192\.168\.|169\.254\.|0\.|\[)/.test(t.hostname) || /^172\.(1[6-9]|2\d|3[01])\./.test(t.hostname) || t.hostname.endsWith('.local') || !t.hostname.includes('.')) throw Error('Only public websites can be checked.'); return t; };
async function fetchPage(req, url) {
  let t; try { t = safeURL(url.searchParams.get('url')); } catch (e) { return json(req, { error: e.message || 'Please enter a valid URL.' }, 400); }
  const UA = { 'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/130 Safari/537.36 NEXORA-Tools', 'Accept': 'text/html,application/xhtml+xml', 'Accept-Language': 'en-US,en;q=0.9' };
  const t0 = Date.now(); let r;
  try { r = await fetch(t.href, { headers: UA, redirect: 'follow', signal: AbortSignal.timeout(12000) }); } catch { return json(req, { error: 'Could not reach that website (it did not answer in time).' }, 502); }
  const ms = Date.now() - t0; const buf = await r.arrayBuffer(); const html = new TextDecoder().decode(buf.slice(0, 1500000));
  const headers = {}; r.headers.forEach((v, k) => headers[k] = v);
  const out = { url: r.url, requested: t.href, status: r.status, ms, bytes: buf.byteLength, headers, html, redirected: r.url !== t.href };
  if (url.searchParams.has('extra')) {
    const o = new URL(r.url).origin;
    const [rb, sm, http] = await Promise.all([
      fetch(o + '/robots.txt', { headers: UA, signal: AbortSignal.timeout(10000) }).then(async x => ({ status: x.status, text: x.ok ? (await x.text()).slice(0, 5000) : '' })).catch(() => ({ status: 0, text: '' })),
      fetch(o + '/sitemap.xml', { headers: UA, method: 'GET', signal: AbortSignal.timeout(10000) }).then(x => x.status).catch(() => 0),
      fetch('http://' + new URL(r.url).host + '/', { headers: UA, redirect: 'manual', signal: AbortSignal.timeout(10000) }).then(x => ({ status: x.status, location: x.headers.get('location') || '' })).catch(() => ({ status: 0 })),
    ]);
    Object.assign(out, { robots: rb, sitemapStatus: sm, httpRedirect: http });
  }
  return json(req, out);
}
async function sslInfo(req, url) {
  let host = String(url.searchParams.get('host') || '').trim().replace(/^https?:\/\//i, '').replace(/[\/:?#].*$/, '').toLowerCase();
  try { safeURL(host); } catch (e) { return json(req, { error: e.message }, 400); }
  const UA = { 'User-Agent': 'NEXORA-Tools-SSL-Checker' };
  const t0 = Date.now();
  const live = await fetch('https://' + host + '/', { headers: UA, redirect: 'manual', signal: AbortSignal.timeout(10000) }).then(x => ({ ok: true, status: x.status, hsts: x.headers.get('strict-transport-security') || '', server: x.headers.get('server') || '', ms: Date.now() - t0 })).catch(e => ({ ok: false, error: String(e && e.message || e) }));
  const http = await fetch('http://' + host + '/', { headers: UA, redirect: 'manual', signal: AbortSignal.timeout(10000) }).then(x => ({ status: x.status, location: x.headers.get('location') || '' })).catch(() => ({ status: 0 }));
  let certs = [];
  try {
    const base = host.split('.').slice(-2).join('.');
    const r = await fetch('https://crt.sh/?q=' + encodeURIComponent(host) + '&output=json&exclude=expired', { headers: UA, cf: { cacheTtl: 3600 }, signal: AbortSignal.timeout(15000) });
    if (r.ok) certs = await r.json();
    if (!certs.length && base !== host) { const r2 = await fetch('https://crt.sh/?q=' + encodeURIComponent('*.' + base) + '&output=json&exclude=expired', { headers: UA, signal: AbortSignal.timeout(10000) }); if (r2.ok) certs = await r2.json(); }
  } catch {}
  const now = Date.now();
  const match = n => n.split('\n').some(x => x === host || (x.startsWith('*.') && host.endsWith(x.slice(1)) && host.split('.').length === x.split('.').length));
  const valid = certs.filter(c => match(c.name_value || '') && Date.parse(c.not_after + 'Z') > now && Date.parse(c.not_before + 'Z') < now).sort((a, b) => Date.parse(b.not_before) - Date.parse(a.not_before));
  const c = valid[0];
  const cert = c ? { issuer: c.issuer_name, commonName: c.common_name, names: [...new Set(valid.slice(0, 3).flatMap(x => x.name_value.split('\n')))].slice(0, 40), validFrom: c.not_before + 'Z', validTo: c.not_after + 'Z', serial: c.serial_number, id: c.id } : null;
  return json(req, { host, live, http, cert, found: valid.length });
}

// ---- SEO tools: redirect chain, bulk status, broken links, keyword suggestions ----
async function redirects(req, url) {
  let t; try { t = safeURL(url.searchParams.get('url')); } catch (e) { return json(req, { error: e.message }, 400); }
  const hops = []; let cur = t.href;
  for (let i = 0; i < 12; i++) {
    const t0 = Date.now(); let r;
    try { r = await fetch(cur, { redirect: 'manual', headers: { 'User-Agent': 'Mozilla/5.0 (compatible; NEXORA-Tools-Redirect-Checker)' }, signal: AbortSignal.timeout(10000) }); } catch { hops.push({ url: cur, status: 0, error: 'No response' }); break; }
    const loc = r.headers.get('location');
    hops.push({ url: cur, status: r.status, ms: Date.now() - t0, location: loc || '', server: r.headers.get('server') || '' });
    if (r.status >= 300 && r.status < 400 && loc) { try { cur = new URL(loc, cur).href; safeURL(cur); } catch { break; } } else break;
  }
  return json(req, { hops });
}
async function bulkStatus(req) {
  const b = await req.json().catch(() => ({}));
  const list = [...new Set((b.urls || []).map(String).map(s => s.trim()).filter(Boolean))].slice(0, 100);
  const one = async (u) => { let t; try { t = safeURL(u); } catch (e) { return { url: u, status: 0, error: e.message }; } const t0 = Date.now(); try { let r = await fetch(t.href, { method: 'HEAD', redirect: 'manual', headers: { 'User-Agent': 'Mozilla/5.0 (compatible; NEXORA-Tools-Status-Checker)' }, signal: AbortSignal.timeout(10000) }); if (r.status === 405 || r.status === 501) r = await fetch(t.href, { redirect: 'manual', signal: AbortSignal.timeout(10000) }); return { url: t.href, status: r.status, ms: Date.now() - t0, location: r.headers.get('location') || '' }; } catch { return { url: t.href, status: 0, error: 'No response' }; } };
  const out = []; for (let i = 0; i < list.length; i += 10) out.push(...await Promise.all(list.slice(i, i + 10).map(one)));
  return json(req, { results: out });
}
async function brokenLinks(req, url) {
  let t; try { t = safeURL(url.searchParams.get('url')); } catch (e) { return json(req, { error: e.message }, 400); }
  let r; try { r = await fetch(t.href, { headers: { 'User-Agent': 'Mozilla/5.0 (compatible; NEXORA-Tools-Link-Checker)' }, signal: AbortSignal.timeout(12000) }); } catch { return json(req, { error: 'Could not reach that page.' }, 502); }
  const html = (await r.text()).slice(0, 1500000), base = r.url;
  const found = new Map();
  for (const m of html.matchAll(/<(a|img|link|script|iframe|source)\b[^>]*?\s(?:href|src)\s*=\s*["']([^"'#]+)[^"']*["'][^>]*>/gi)) {
    const tag = m[1].toLowerCase(); let u; try { u = new URL(m[2].trim(), base); } catch { continue; }
    if (!/^https?:$/.test(u.protocol)) continue; u.hash = '';
    const text = tag === 'a' ? (html.slice(m.index + m[0].length, m.index + m[0].length + 200).split(/<\/a>/i)[0].replace(/<[^>]+>/g, '').trim().slice(0, 80)) : tag;
    if (!found.has(u.href)) found.set(u.href, { url: u.href, tag, text, internal: u.host === new URL(base).host });
  }
  const off = Math.max(0, +url.searchParams.get('offset') || 0), capN = Math.min(found.size, 180);
  const links = [...found.values()].slice(off, Math.min(off + 44, capN));  // a Worker may make 50 subrequests per call, so the page asks in batches
  const check = async (l) => { const t0 = Date.now(); try { let x = await fetch(l.url, { method: 'HEAD', redirect: 'follow', headers: { 'User-Agent': 'Mozilla/5.0 (compatible; NEXORA-Tools-Link-Checker)' }, signal: AbortSignal.timeout(8000) }); if ([403, 405, 501].includes(x.status)) x = await fetch(l.url, { redirect: 'follow', headers: { 'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 Chrome/130 Safari/537.36' }, signal: AbortSignal.timeout(8000) }); return { ...l, status: x.status, ms: Date.now() - t0, final: x.url !== l.url ? x.url : '' }; } catch { return { ...l, status: 0, ms: Date.now() - t0 }; } };
  const out = []; for (let i = 0; i < links.length; i += 6) out.push(...await Promise.all(links.slice(i, i + 6).map(check)));
  return json(req, { page: base, total: found.size, checked: out.length, links: out, next: off + 44 < capN ? off + 44 : null });
}
async function suggest(req, url) {
  const q = String(url.searchParams.get('q') || '').trim().slice(0, 120); if (!q) return json(req, { error: 'Type a keyword.' }, 400);
  const src = url.searchParams.get('src') === 'yt' ? 'yt' : 'web', hl = (url.searchParams.get('hl') || 'en').slice(0, 5), gl = (url.searchParams.get('gl') || 'us').slice(0, 2);
  const deep = url.searchParams.has('deep');
  const one = async (term) => { try { const r = await fetch(`https://suggestqueries.google.com/complete/search?client=firefox&hl=${hl}&gl=${gl}&q=${encodeURIComponent(term)}${src === 'yt' ? '&ds=yt' : ''}`, { headers: { 'User-Agent': 'Mozilla/5.0' }, cf: { cacheTtl: 86400 }, signal: AbortSignal.timeout(6000) }); const j = JSON.parse(new TextDecoder('utf-8').decode(await r.arrayBuffer())); return j[1] || []; } catch { return []; } };
  const groups = { '': await one(q) };
  if (deep) {
    const mods = [...'abcdefghijklmnopqrstuvwxyz'].map(c => q + ' ' + c).concat(['how ' + q, 'what ' + q, 'why ' + q, 'best ' + q, q + ' for', q + ' vs', q + ' near me', q + ' free', q + ' online']);
    for (let i = 0; i < mods.length; i += 9) { const r = await Promise.all(mods.slice(i, i + 9).map(one)); r.forEach((x, k) => groups[mods[i + k]] = x); }
  }
  const all = [...new Set(Object.values(groups).flat())];
  return new Response(JSON.stringify({ q, src, groups, all }), { headers: { 'Content-Type': 'application/json', 'Cache-Control': 'public, max-age=3600', ...cors(req) } });
}

// ---- Open Graph preview checker ----
async function og(req, url) {
  let u = (url.searchParams.get('url') || '').trim();
  if (!/^https?:\/\//i.test(u)) u = 'https://' + u;
  let t; try { t = new URL(u); } catch { return json(req, { error: 'Please enter a valid URL.' }, 400); }
  if (/^(localhost|127\.|10\.|192\.168\.|169\.254\.|0\.)/.test(t.hostname) || t.hostname.endsWith('.local')) return json(req, { error: 'Only public websites can be checked.' }, 400);
  let r; try { r = await fetch(t.href, { headers: { 'User-Agent': 'Mozilla/5.0 (compatible; facebookexternalhit/1.1; NEXORA-Tools-OG-Checker)', 'Accept': 'text/html' }, redirect: 'follow', cf: { cacheTtl: 300 }, signal: AbortSignal.timeout(12000) }); } catch { return json(req, { error: 'Could not reach that website (it did not answer in time).' }, 502); }
  const html = (await r.text()).slice(0, 400000);
  const dec = s => s.replace(/&amp;/g, '&').replace(/&quot;/g, '"').replace(/&#39;|&#x27;/g, "'").replace(/&lt;/g, '<').replace(/&gt;/g, '>');
  const metas = {}; for (const m of html.matchAll(/<meta\s[^>]*>/gi)) { const tag = m[0]; const k = (tag.match(/(?:property|name|itemprop)\s*=\s*["']([^"']+)["']/i) || [])[1]; const v = (tag.match(/content\s*=\s*"([^"]*)"/i) || tag.match(/content\s*=\s*'([^']*)'/i) || [])[1]; if (k && v !== undefined && !(k.toLowerCase() in metas)) metas[k.toLowerCase()] = dec(v.trim()); }
  const abs = v => { try { return v ? new URL(v, r.url).href : ''; } catch { return v; } };
  const title = dec(((html.match(/<title[^>]*>([\s\S]*?)<\/title>/i) || [])[1] || '').trim());
  const icon = abs((html.match(/<link[^>]+rel=["'][^"']*icon[^"']*["'][^>]*href=["']([^"']+)["']/i) || [])[1] || '/favicon.ico');
  return json(req, { url: r.url, status: r.status, title, description: metas['description'] || '', ogTitle: metas['og:title'] || '', ogDescription: metas['og:description'] || '', ogImage: abs(metas['og:image'] || metas['og:image:url'] || ''), ogSite: metas['og:site_name'] || '', ogType: metas['og:type'] || '', ogUrl: metas['og:url'] || '', twitterCard: metas['twitter:card'] || '', twitterTitle: metas['twitter:title'] || '', twitterDescription: metas['twitter:description'] || '', twitterImage: abs(metas['twitter:image'] || metas['twitter:image:src'] || ''), themeColor: metas['theme-color'] || '', icon, all: metas });
}

export default {
  async fetch(req, env, ctx) {
    const url = new URL(req.url), p = url.pathname;
    if (req.method === 'OPTIONS') return new Response(null, { headers: cors(req) });
    const cf = req.cf || {}, country = cf.country || 'XX';
    try {
      if (p === '/admin' || p.startsWith('/admin/')) return await admin(req, env, p, url);
      if (p === '/setup' && url.hostname.endsWith('.workers.dev')) { await env.DB.batch(SCHEMA.map(s => env.DB.prepare(s))); return json(req, { ok: true }); }
      if (p === '/yt') return await yt(req, url);
      if (p.startsWith('/auth/')) return await auth(req, env, p, country);
      if (p === '/workspace') return await workspace(req, env);
      if (p === '/reviews') return await reviews(req, env, url, country);
      if (p === '/q' && req.method === 'POST') {
        const b = await req.json().catch(() => ({})), q = String(b.q || '').toLowerCase().replace(/\s+/g, ' ').trim();
        if (/^[\p{L}\p{N} %$.+#&'-]{3,60}$/u.test(q)) { await ensure(env); await bump(env, new Date().toISOString().slice(0, 10), b.n > 0 ? 'q' : 'q0', q).run(); }
        return json(req, { ok: true });
      }
      if (p === '/whoami') {
        return json(req, { ip: req.headers.get('CF-Connecting-IP'), country, city: cf.city || '', region: cf.region || '', postal: cf.postalCode || '', continent: cf.continent || '', lat: cf.latitude || '', lon: cf.longitude || '', timezone: cf.timezone || '', asn: cf.asn || '', isp: cf.asOrganization || '', colo: cf.colo || '', http: cf.httpProtocol || '', tls: cf.tlsVersion || '', ua: req.headers.get('User-Agent') || '' });
      }
      if (p === '/ping' && req.method === 'POST') {
        const b = await req.json().catch(() => ({}));
        const sid = String(b.sid || '').slice(0, 40); if (!/^[a-z0-9]{8,40}$/i.test(sid)) return json(req, { error: 'bad sid' }, 400);
        const now = Date.now(), day = new Date().toISOString().slice(0, 10);
        if (BOT_UA.test(req.headers.get('User-Agent') || '') || BOT_NET.test(cf.asOrganization || '')) { if (b.first) { await ensure(env); await bump(env, day, 'bot', cf.asOrganization || 'Unknown Network').run(); } return json(req, statsMemo || EMPTY_STATS); }
        const ins = await env.DB.prepare('INSERT OR IGNORE INTO seen (sid, day) VALUES (?, ?)').bind(sid, day).run();
        const q = [env.DB.prepare('INSERT INTO presence (sid, ts, country, path) VALUES (?, ?, ?, ?) ON CONFLICT(sid) DO UPDATE SET ts = excluded.ts, path = excluded.path').bind(sid, now, country, String(b.path || '/').slice(0, 120))];
        const tp = String(b.path || '/').slice(0, 120);
        await ensure(env);
        if (b.first && b.track && /^\/([a-z0-9-]+(\/[a-z0-9-]+){0,2}\/)?$/.test(tp)) { q.push(bump(env, day, 'hr', String((new Date().getUTCHours() + 5) % 24).padStart(2, '0'))); q.push(env.DB.prepare('INSERT INTO toolhits (day, path, n) VALUES (?, ?, 1) ON CONFLICT(day, path) DO UPDATE SET n = n + 1').bind(day, tp)); }
        if (ins.meta.changes) { q.push(env.DB.prepare('INSERT INTO visits (day, country, n) VALUES (?, ?, 1) ON CONFLICT(day, country) DO UPDATE SET n = n + 1').bind(day, country)); const ua = uaOf(req.headers.get('User-Agent')); q.push(bump(env, day, 'dev', ua.dev), bump(env, day, 'br', ua.br), bump(env, day, 'os', ua.os), bump(env, day, 'ref', refOf(b.ref))); }
        if (Math.random() < 0.01) { q.push(env.DB.prepare('DELETE FROM authlog WHERE ts < ?').bind(now - 2 * 864e5)); q.push(env.DB.prepare('DELETE FROM sessions WHERE exp < ?').bind(now)); }
        if (Math.random() < 0.02) { q.push(env.DB.prepare('DELETE FROM presence WHERE ts < ?').bind(now - 3600000)); q.push(env.DB.prepare('DELETE FROM seen WHERE day < ?').bind(day)); }
        await env.DB.batch(q);
        return json(req, await statsCached(env));
      }
      if (p === '/trending') return await edge(req, 'trending', 900, async () => {
        await ensure(env);
        const since = new Date(Date.now() - 7 * 864e5).toISOString().slice(0, 10);
        return { tools: (await env.DB.prepare('SELECT path p, SUM(n) n FROM toolhits WHERE day >= ? GROUP BY path ORDER BY n DESC LIMIT 12').bind(since).all()).results };
      });
      if (p === '/feedback' && req.method === 'POST') {
        await ensure(env);
        const b = await req.json().catch(() => ({}));
        const path = String(b.t || '').slice(0, 120), v = b.v === 1 ? 1 : b.v === -1 ? -1 : 0, note = String(b.note || '').trim().slice(0, 600);
        if (!/^\/[a-z0-9-]+\/$/.test(path)) return json(req, { error: 'Bad tool' }, 400);
        const q = [];
        if (v) q.push(env.DB.prepare(`INSERT INTO feedback (path, up, down) VALUES (?, ?, ?) ON CONFLICT(path) DO UPDATE SET ${v > 0 ? 'up = up + 1' : 'down = down + 1'}`).bind(path, v > 0 ? 1 : 0, v < 0 ? 1 : 0));
        if (note) q.push(env.DB.prepare('INSERT INTO feedback_notes (ts, path, v, note, country) VALUES (?, ?, ?, ?, ?)').bind(Date.now(), path, v, note, country));
        if (q.length) await env.DB.batch(q);
        return json(req, { ok: true });
      }
      if (p === '/request' && req.method === 'POST') {
        await ensure(env);
        const b = await req.json().catch(() => ({}));
        const tool = String(b.tool || '').trim().slice(0, 500), email = String(b.email || '').trim().toLowerCase().slice(0, 200);
        if (tool.length < 3) return json(req, { error: 'Please describe the tool you need.' }, 400);
        if (email && !/^[^\s@]{1,64}@[^\s@]{1,190}\.[a-z]{2,24}$/.test(email)) return json(req, { error: 'Please enter a valid email address or leave it empty.' }, 400);
        await env.DB.prepare('INSERT INTO requests (ts, tool, email, country) VALUES (?, ?, ?, ?)').bind(Date.now(), tool, email, country).run();
        return json(req, { ok: true });
      }
      if (p === '/og') return await og(req, url);
      if (p === '/fetch') return await fetchPage(req, url);
      if (p === '/ssl') return await sslInfo(req, url);
      if (p === '/redirects') return await redirects(req, url);
      if (p === '/status' && req.method === 'POST') return await bulkStatus(req);
      if (p === '/links') return await brokenLinks(req, url);
      if (p === '/suggest') return await suggest(req, url);
      if (p === '/stats') return json(req, await statsCached(env));
      if (p === '/subscribe' && req.method === 'POST') {
        const b = await req.json().catch(() => ({}));
        const email = String(b.email || '').trim().toLowerCase();
        if (!/^[^\s@]{1,64}@[^\s@]{1,190}\.[a-z]{2,24}$/.test(email)) return json(req, { error: 'Please enter a valid email address.' }, 400);
        const r = await env.DB.prepare('INSERT OR IGNORE INTO subscribers (email, ts, country) VALUES (?, ?, ?)').bind(email, Date.now(), country).run();
        return json(req, { ok: true, already: !r.meta.changes });
      }
      return json(req, { name: 'NEXORA Tools API', ok: true });
    } catch (e) {
      const m = String(e && e.message || '');
      return json(req, { error: /exceed|limit|quota/i.test(m) ? 'The service is very busy right now. Please try again in a few hours.' : 'Server error', code: /exceed|limit|quota/i.test(m) ? 'db_limit' : /D1|SQLITE/i.test(m) ? 'db' : 'other' }, 500);
    }
  },
};
