/* NEXORA Tools — on-device background removal. Small U²-Netp model (4.6 MB) on ONNX Runtime Web, both served from this site and cached by the browser. */
window.NTBG = (() => {
  const base = new URL('.', document.currentScript.src).href;
  let sess, loading;
  const script = u => new Promise((ok, no) => { const s = document.createElement('script'); s.src = u; s.onload = ok; s.onerror = () => no(Error('load')); document.head.append(s); });
  async function net(u, on) {
    const r = await fetch(u); if (!r.ok) throw Error('fetch');
    const total = +r.headers.get('content-length') || 0;
    if (!r.body || !total) return new Uint8Array(await r.arrayBuffer());
    const rd = r.body.getReader(), parts = []; let n = 0;
    for (;;) { const { done, value } = await rd.read(); if (done) break; parts.push(value); n += value.length; on && on(Math.min(1, n / total)); }
    const out = new Uint8Array(n); let o = 0; for (const p of parts) { out.set(p, o); o += p.length; } return out;
  }
  /* kept in the browser's Cache Storage, so the files are fetched once and then open instantly, even offline */
  async function get(u, on) {
    let c = null; try { c = await caches.open('nt-bg-v1'); const hit = await c.match(u); if (hit) { on && on(1); return new Uint8Array(await hit.arrayBuffer()); } } catch {}
    const buf = await net(u, on);
    try { c && await c.put(u, new Response(buf, { headers: { 'Content-Type': 'application/octet-stream' } })); } catch {}
    return buf;
  }
  let say = null;
  function load(st) {
    if (st) say = st;
    if (sess) return Promise.resolve(sess);
    return loading = loading || (async () => {
      const pr = [0, 0], tell = () => say && say('Getting Ready… ' + Math.round((pr[0] * .3 + pr[1] * .7) * 100) + '%', .05 + (pr[0] * .3 + pr[1] * .7) * .5);
      tell();
      const [model, wasm] = await Promise.all([
        get(base + 'u2netp.onnx', p => { pr[0] = p; tell(); }),
        get(base + 'ort-wasm-simd.wasm', p => { pr[1] = p; tell(); }),
        window.ort ? 0 : script(base + 'ort.wasm.min.js')]);
      say && say('Starting…', .58);
      ort.env.wasm.wasmPaths = base; ort.env.wasm.numThreads = 1; ort.env.wasm.wasmBinary = wasm;
      sess = await ort.InferenceSession.create(model, { executionProviders: ['wasm'], graphOptimizationLevel: 'all' });
      return sess;
    })().catch(e => { loading = null; throw e; });
  }
  /* start fetching as soon as the page is open, so it is usually ready by the time a photo is chosen */
  const warm = () => { const c = navigator.connection; if (c && c.saveData) return; load().catch(() => {}); };
  if (document.readyState === 'complete') setTimeout(warm, 300); else addEventListener('load', () => setTimeout(warm, 300));
  const S = 320, MEAN = [.485, .456, .406], STD = [.229, .224, .225];
  async function mask(img, st) {
    const s = await load(st);
    st && st('Finding The Subject…', .65);
    const c = document.createElement('canvas'); c.width = c.height = S;
    const x = c.getContext('2d', { willReadFrequently: true }); x.drawImage(img, 0, 0, S, S);
    const d = x.getImageData(0, 0, S, S).data, f = new Float32Array(3 * S * S);
    let mx = 1; for (let i = 0; i < d.length; i += 4) mx = Math.max(mx, d[i], d[i + 1], d[i + 2]);
    for (let i = 0, p = 0; i < d.length; i += 4, p++) for (let ch = 0; ch < 3; ch++) f[ch * S * S + p] = (d[i + ch] / mx - MEAN[ch]) / STD[ch];
    const out = await s.run({ [s.inputNames[0]]: new ort.Tensor('float32', f, [1, 3, S, S]) });
    const o = out[s.outputNames[0]].data; let lo = Infinity, hi = -Infinity;
    for (let i = 0; i < S * S; i++) { if (o[i] < lo) lo = o[i]; if (o[i] > hi) hi = o[i]; }
    const m = document.createElement('canvas'); m.width = m.height = S;
    const mc = m.getContext('2d'), md = mc.createImageData(S, S), k = 1 / Math.max(1e-6, hi - lo);
    for (let i = 0; i < S * S; i++) {
      let a = (o[i] - lo) * k; a = a < .12 ? 0 : a > .88 ? 1 : (a - .12) / .76; a = a * a * (3 - 2 * a);   // firm up soft edges
      md.data[i * 4] = md.data[i * 4 + 1] = md.data[i * 4 + 2] = 255; md.data[i * 4 + 3] = Math.round(a * 255);
    }
    mc.putImageData(md, 0, 0); return m;
  }
  /* cutout(source, st) -> canvas at the photo's own size (long side capped at 3000 px) with a transparent background */
  async function cutout(src, st) {
    const img = (src instanceof Blob) ? await createImageBitmap(src) : src;
    const w0 = img.width || img.naturalWidth, h0 = img.height || img.naturalHeight, r = Math.min(1, 3000 / Math.max(w0, h0)), w = Math.round(w0 * r), h = Math.round(h0 * r);
    const m = await mask(img, st);
    st && st('Finishing…', .92);
    const c = document.createElement('canvas'); c.width = w; c.height = h; const x = c.getContext('2d');
    x.imageSmoothingQuality = 'high'; x.drawImage(m, 0, 0, w, h); x.globalCompositeOperation = 'source-in'; x.drawImage(img, 0, 0, w, h);
    st && st('Done', 1); return c;
  }
  const blob = async (src, st) => { const c = await cutout(src, st); return new Promise(ok => c.toBlob(ok, 'image/png')); };
  return { load, mask, cutout, blob };
})();
