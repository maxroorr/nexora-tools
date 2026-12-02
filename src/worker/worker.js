// NEXORA Tools API — Cloudflare Worker + D1 (binding: DB)
// Endpoints:
//   POST /ping        {sid, path}  -> records a live presence heartbeat + daily visit; returns stats
//   GET  /stats                      -> {online, today, total, countries:[{c,n}], onlineCountries:[...]}
//   GET  /whoami                     -> visitor IP, country, city, region, ISP (ASN), timezone, lat/lon
//   POST /subscribe   {email}        -> stores newsletter subscriber
//   GET  /setup                      -> creates tables (idempotent)
const ALLOW = ['https://tools.nexorallc.co', 'http://tools.nexorallc.co', 'http://localhost:8000'];
const SCHEMA = [
  `CREATE TABLE IF NOT EXISTS presence (sid TEXT PRIMARY KEY, ts INTEGER, country TEXT, path TEXT)`,
  `CREATE TABLE IF NOT EXISTS visits (day TEXT, country TEXT, n INTEGER, PRIMARY KEY(day, country))`,
  `CREATE TABLE IF NOT EXISTS seen (sid TEXT, day TEXT, PRIMARY KEY(sid, day))`,
  `CREATE TABLE IF NOT EXISTS subscribers (email TEXT PRIMARY KEY, ts INTEGER, country TEXT)`,
];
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
  const esc = s => String(s).replace(/[&<>"]/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c]));
  const flag = c => c && c.length === 2 && c !== 'XX' ? String.fromCodePoint(...[...c].map(x => 127397 + x.charCodeAt(0))) : '';
  return page('NEXORA Tools Admin', `<div class="w"><div class="row" style="margin-top:0"><div><h1>NEXORA Tools Admin</h1><p class="m">Subscribers and live visitors for tools.nexorallc.co</p></div><a class="m" href="/admin/logout">Log Out</a></div><div class="g"><div class="c"><b>${rows.length}</b><span class="m">Email Subscribers</span></div><div class="c"><b>${st.online}</b><span class="m">Online Now</span></div><div class="c"><b>${st.today}</b><span class="m">Visitors Today</span></div><div class="c"><b>${st.total}</b><span class="m">Total Visitors</span></div></div><div class="c"><b style="font-size:18px">Top Countries</b><p>${st.countries.map(x => `${flag(x.c)} ${esc(x.c)}: ${x.n}`).join(' &nbsp;·&nbsp; ') || 'No visits yet'}</p></div><div class="row"><h2 style="margin:0">Subscribers</h2><span><input id="q" placeholder="Search Emails" oninput="for(const r of document.querySelectorAll('tbody tr'))r.hidden=!r.textContent.toLowerCase().includes(this.value.toLowerCase())"> <a class="btn" href="/admin/subscribers.csv">Download CSV</a></span></div><table><thead><tr><th>#</th><th>Email</th><th>Country</th><th>Subscribed</th></tr></thead><tbody>${rows.map((r, i) => `<tr><td>${rows.length - i}</td><td>${esc(r.email)}</td><td>${flag(r.country)} ${esc(r.country)}</td><td>${new Date(r.ts).toLocaleString('en-GB', { timeZone: 'Asia/Karachi' })}</td></tr>`).join('') || '<tr><td colspan="4" class="m">No subscribers yet.</td></tr>'}</tbody></table></div>`);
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
        if (ins.meta.changes) q.push(env.DB.prepare('INSERT INTO visits (day, country, n) VALUES (?, ?, 1) ON CONFLICT(day, country) DO UPDATE SET n = n + 1').bind(day, country));
        if (Math.random() < 0.02) { q.push(env.DB.prepare('DELETE FROM presence WHERE ts < ?').bind(now - 3600000)); q.push(env.DB.prepare('DELETE FROM seen WHERE day < ?').bind(day)); }
        await env.DB.batch(q);
        return json(req, await stats(env));
      }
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
