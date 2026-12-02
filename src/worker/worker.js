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

export default {
  async fetch(req, env, ctx) {
    const url = new URL(req.url), p = url.pathname;
    if (req.method === 'OPTIONS') return new Response(null, { headers: cors(req) });
    const cf = req.cf || {}, country = cf.country || 'XX';
    try {
      if (p === '/setup') { await env.DB.batch(SCHEMA.map(s => env.DB.prepare(s))); return json(req, { ok: true }); }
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
