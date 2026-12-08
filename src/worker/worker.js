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
const ALLOW = ['https://tools.nexorallc.co', 'http://tools.nexorallc.co', 'http://localhost:8000'];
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
const ensure = async (env) => { if (!extraReady) { await env.DB.batch(EXTRA.map(s => env.DB.prepare(s))); extraReady = true; } };
const cors = (req) => {
  const o = req.headers.get('Origin') || '';
  return { 'Access-Control-Allow-Origin': ALLOW.includes(o) ? o : ALLOW[0], 'Access-Control-Allow-Methods': 'GET,POST,OPTIONS', 'Access-Control-Allow-Headers': 'Content-Type', 'Vary': 'Origin' };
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
  const rows = (await env.DB.prepare('SELECT email, ts, country FROM subscribers ORDER BY ts DESC').all()).results;
  if (p === '/admin/subscribers.csv') {
    const csv = 'Email,Subscribed At (UTC),Country\n' + rows.map(r => `${r.email},${new Date(r.ts).toISOString().replace('T', ' ').slice(0, 19)},${r.country}`).join('\n');
    return new Response(csv, { headers: { 'Content-Type': 'text/csv', 'Content-Disposition': 'attachment; filename="nexora-tools-subscribers.csv"', 'Cache-Control': 'no-store' } });
  }
  const st = await stats(env);
  await ensure(env);
  const since = new Date(Date.now() - 7 * 864e5).toISOString().slice(0, 10);
  const since30 = new Date(Date.now() - 30 * 864e5).toISOString().slice(0, 10);
  const [rq, fb, fn, th, dv, t30, b30, ct, live, ph] = (await env.DB.batch([
    env.DB.prepare('SELECT ts, tool, email, country FROM requests ORDER BY ts DESC LIMIT 300'),
    env.DB.prepare('SELECT path, up, down FROM feedback ORDER BY (up + down) DESC LIMIT 60'),
    env.DB.prepare('SELECT ts, path, v, note, country FROM feedback_notes ORDER BY ts DESC LIMIT 100'),
    env.DB.prepare("SELECT path p, SUM(n) n FROM toolhits WHERE day >= ? AND path NOT LIKE '/blog/%' GROUP BY path ORDER BY n DESC LIMIT 25").bind(since),
    env.DB.prepare('SELECT day d, SUM(n) n FROM visits WHERE day >= ? GROUP BY day ORDER BY day').bind(since30),
    env.DB.prepare("SELECT path p, SUM(n) n FROM toolhits WHERE day >= ? AND path NOT LIKE '/blog/%' GROUP BY path ORDER BY n DESC LIMIT 40").bind(since30),
    env.DB.prepare("SELECT path p, SUM(n) n FROM toolhits WHERE day >= ? AND path LIKE '/blog/%' GROUP BY path ORDER BY n DESC LIMIT 25").bind(since30),
    env.DB.prepare('SELECT country c, SUM(n) n FROM visits WHERE day = ? GROUP BY country ORDER BY n DESC LIMIT 12').bind(new Date().toISOString().slice(0, 10)),
    env.DB.prepare('SELECT path p, country c FROM presence WHERE ts > ? ORDER BY ts DESC LIMIT 40').bind(Date.now() - 75000),
    env.DB.prepare('SELECT COALESCE(SUM(n),0) n FROM toolhits WHERE day >= ?').bind(since30),
  ])).map(x => x.results);
  const mx = Math.max(1, ...dv.map(x => x.n)), v7 = dv.slice(-7).reduce((a, x) => a + x.n, 0), v30 = dv.reduce((a, x) => a + x.n, 0);
  const tbl = (rows, h1) => `<table><thead><tr><th>${h1}</th><th>Opens</th></tr></thead><tbody>${rows.map(r => `<tr><td><a href="https://tools.nexorallc.co${esc(r.p)}" target="_blank">${esc(r.p)}</a></td><td>${r.n}</td></tr>`).join('') || '<tr><td colspan="2" class="m">No data yet.</td></tr>'}</tbody></table>`;
  const esc = s => String(s).replace(/[&<>"]/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c]));
  const flag = c => c && c.length === 2 && c !== 'XX' ? String.fromCodePoint(...[...c].map(x => 127397 + x.charCodeAt(0))) : '';
  return page('NEXORA Tools Admin', `<div class="w"><div class="row" style="margin-top:0"><div><h1>NEXORA Tools Admin</h1><p class="m">Subscribers, tool requests, ratings and live visitors for tools.nexorallc.co</p></div><a class="m" href="/admin/logout">Log Out</a></div><div class="g"><div class="c"><b>${rows.length}</b><span class="m">Email Subscribers</span></div><div class="c"><b>${st.online}</b><span class="m">Online Now</span></div><div class="c"><b>${st.today}</b><span class="m">Visitors Today</span></div><div class="c"><b>${st.total}</b><span class="m">Total Visitors</span></div><div class="c"><b>${v7}</b><span class="m">Visitors (7 Days)</span></div><div class="c"><b>${v30}</b><span class="m">Visitors (30 Days)</span></div><div class="c"><b>${ph[0] ? ph[0].n : 0}</b><span class="m">Page Opens (30 Days)</span></div></div><div class="c"><b style="font-size:18px">Visitors Per Day (Last 30 Days)</b><div style="display:flex;align-items:flex-end;gap:3px;height:140px;margin-top:12px">${dv.map(x => `<div title="${x.d}: ${x.n}" style="flex:1;background:#2B6FF3;border-radius:4px 4px 0 0;height:${Math.max(2, Math.round(x.n / mx * 100))}%"></div>`).join('') || '<span class="m">No visits yet.</span>'}</div><p class="m" style="margin:6px 0 0;display:flex;justify-content:space-between"><span>${dv[0] ? dv[0].d : ''}</span><span>${dv.length ? dv[dv.length - 1].d : ''}</span></p></div><div class="c" style="margin-top:12px"><b style="font-size:18px">Online Right Now</b><p>${live.map(x => `${flag(x.c)} ${esc(x.p)}`).join(' &nbsp;·&nbsp; ') || 'Nobody online at this moment.'}</p></div><div class="c" style="margin-top:12px"><b style="font-size:18px">Countries Today</b><p>${ct.map(x => `${flag(x.c)} ${esc(x.c)}: ${x.n}`).join(' &nbsp;·&nbsp; ') || 'No visits yet today'}</p></div><div class="c"><b style="font-size:18px">Top Countries</b><p>${st.countries.map(x => `${flag(x.c)} ${esc(x.c)}: ${x.n}`).join(' &nbsp;·&nbsp; ') || 'No visits yet'}</p></div><div class="row"><h2 style="margin:0">Subscribers</h2><span><input id="q" placeholder="Search Emails" oninput="for(const r of document.querySelectorAll('tbody tr'))r.hidden=!r.textContent.toLowerCase().includes(this.value.toLowerCase())"> <a class="btn" href="/admin/subscribers.csv">Download CSV</a></span></div><table><thead><tr><th>#</th><th>Email</th><th>Country</th><th>Subscribed</th></tr></thead><tbody>${rows.map((r, i) => `<tr><td>${rows.length - i}</td><td>${esc(r.email)}</td><td>${flag(r.country)} ${esc(r.country)}</td><td>${new Date(r.ts).toLocaleString('en-GB', { timeZone: 'Asia/Karachi' })}</td></tr>`).join('') || '<tr><td colspan="4" class="m">No subscribers yet.</td></tr>'}</tbody></table>
<h2>Tool Requests</h2><table><thead><tr><th>Requested Tool</th><th>Email</th><th>Country</th><th>Date</th></tr></thead><tbody>${rq.map(r => `<tr><td>${esc(r.tool)}</td><td>${esc(r.email || '—')}</td><td>${flag(r.country)} ${esc(r.country)}</td><td>${new Date(r.ts).toLocaleString('en-GB', { timeZone: 'Asia/Karachi' })}</td></tr>`).join('') || '<tr><td colspan="4" class="m">No requests yet.</td></tr>'}</tbody></table>
<h2>Most Opened Pages (Last 30 Days)</h2>${tbl(t30, 'Page')}<h2>Most Read Blog Posts (Last 30 Days)</h2>${tbl(b30, 'Post')}<h2>Most Used Tools (Last 7 Days)</h2><table><thead><tr><th>Tool</th><th>Opens</th></tr></thead><tbody>${th.map(r => `<tr><td><a href="https://tools.nexorallc.co${esc(r.p)}" target="_blank">${esc(r.p)}</a></td><td>${r.n}</td></tr>`).join('') || '<tr><td colspan="2" class="m">No data yet.</td></tr>'}</tbody></table>
<h2>Tool Ratings</h2><table><thead><tr><th>Tool</th><th>👍 Helpful</th><th>👎 Not Helpful</th></tr></thead><tbody>${fb.map(r => `<tr><td>${esc(r.path)}</td><td>${r.up}</td><td>${r.down}</td></tr>`).join('') || '<tr><td colspan="3" class="m">No ratings yet.</td></tr>'}</tbody></table>
<h2>Feedback Messages</h2><table><thead><tr><th>Tool</th><th>Rating</th><th>Message</th><th>Date</th></tr></thead><tbody>${fn.map(r => `<tr><td>${esc(r.path)}</td><td>${r.v > 0 ? '👍' : r.v < 0 ? '👎' : '—'}</td><td>${esc(r.note)}</td><td>${new Date(r.ts).toLocaleString('en-GB', { timeZone: 'Asia/Karachi' })}</td></tr>`).join('') || '<tr><td colspan="4" class="m">No messages yet.</td></tr>'}</tbody></table></div>`);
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
      if (p === '/admin' || p.startsWith('/admin/')) return admin(req, env, p, url);
      if (p === '/setup' && url.hostname.endsWith('.workers.dev')) { await env.DB.batch(SCHEMA.map(s => env.DB.prepare(s))); return json(req, { ok: true }); }
      if (p === '/yt') return yt(req, url);
      if (p === '/whoami') {
        return json(req, { ip: req.headers.get('CF-Connecting-IP'), country, city: cf.city || '', region: cf.region || '', postal: cf.postalCode || '', continent: cf.continent || '', lat: cf.latitude || '', lon: cf.longitude || '', timezone: cf.timezone || '', asn: cf.asn || '', isp: cf.asOrganization || '', colo: cf.colo || '', http: cf.httpProtocol || '', tls: cf.tlsVersion || '', ua: req.headers.get('User-Agent') || '' });
      }
      if (p === '/ping' && req.method === 'POST') {
        const b = await req.json().catch(() => ({}));
        const sid = String(b.sid || '').slice(0, 40); if (!/^[a-z0-9]{8,40}$/i.test(sid)) return json(req, { error: 'bad sid' }, 400);
        const now = Date.now(), day = new Date().toISOString().slice(0, 10);
        const ins = await env.DB.prepare('INSERT OR IGNORE INTO seen (sid, day) VALUES (?, ?)').bind(sid, day).run();
        const q = [env.DB.prepare('INSERT INTO presence (sid, ts, country, path) VALUES (?, ?, ?, ?) ON CONFLICT(sid) DO UPDATE SET ts = excluded.ts, path = excluded.path').bind(sid, now, country, String(b.path || '/').slice(0, 120))];
        const tp = String(b.path || '/').slice(0, 120);
        if ((b.tool && /^\/[a-z0-9-]+\/$/.test(tp)) || (b.track && /^\/[a-z0-9-]+(\/[a-z0-9-]+){0,2}\/$/.test(tp))) { await ensure(env); q.push(env.DB.prepare('INSERT INTO toolhits (day, path, n) VALUES (?, ?, 1) ON CONFLICT(day, path) DO UPDATE SET n = n + 1').bind(day, tp)); }
        if (ins.meta.changes) q.push(env.DB.prepare('INSERT INTO visits (day, country, n) VALUES (?, ?, 1) ON CONFLICT(day, country) DO UPDATE SET n = n + 1').bind(day, country));
        if (Math.random() < 0.02) { q.push(env.DB.prepare('DELETE FROM presence WHERE ts < ?').bind(now - 3600000)); q.push(env.DB.prepare('DELETE FROM seen WHERE day < ?').bind(day)); }
        await env.DB.batch(q);
        return json(req, await stats(env));
      }
      if (p === '/trending') {
        await ensure(env);
        const since = new Date(Date.now() - 7 * 864e5).toISOString().slice(0, 10);
        const r = (await env.DB.prepare('SELECT path p, SUM(n) n FROM toolhits WHERE day >= ? GROUP BY path ORDER BY n DESC LIMIT 12').bind(since).all()).results;
        return new Response(JSON.stringify({ tools: r }), { headers: { 'Content-Type': 'application/json', 'Cache-Control': 'public, max-age=600', ...cors(req) } });
      }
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
      if (p === '/og') return og(req, url);
      if (p === '/fetch') return fetchPage(req, url);
      if (p === '/ssl') return sslInfo(req, url);
      if (p === '/redirects') return redirects(req, url);
      if (p === '/status' && req.method === 'POST') return bulkStatus(req);
      if (p === '/links') return brokenLinks(req, url);
      if (p === '/suggest') return suggest(req, url);
      if (p === '/stats') return json(req, await stats(env));
      if (p === '/subscribe' && req.method === 'POST') {
        const b = await req.json().catch(() => ({}));
        const email = String(b.email || '').trim().toLowerCase();
        if (!/^[^\s@]{1,64}@[^\s@]{1,190}\.[a-z]{2,24}$/.test(email)) return json(req, { error: 'Please enter a valid email address.' }, 400);
        const r = await env.DB.prepare('INSERT OR IGNORE INTO subscribers (email, ts, country) VALUES (?, ?, ?)').bind(email, Date.now(), country).run();
        return json(req, { ok: true, already: !r.meta.changes });
      }
      return json(req, { name: 'NEXORA Tools API', ok: true });
    } catch (e) {
      return json(req, { error: 'Server error' }, 500);
    }
  },
};
