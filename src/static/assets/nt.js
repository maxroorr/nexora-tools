/* NEXORA Tools engine: search, favourites, recents, and the calculator / text / unit runtimes. No login, everything runs in the browser. */
(() => {
const $ = (s, r = document) => r.querySelector(s), $$ = (s, r = document) => [...r.querySelectorAll(s)];
const esc = s => String(s ?? '').replace(/[&<>"']/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c]));
const ROOT = document.body.dataset.root || './';
const store = { get(k, d) { try { const v = localStorage.getItem('nt.' + k); return v ? JSON.parse(v) : d; } catch { return d; } }, set(k, v) { try { localStorage.setItem('nt.' + k, JSON.stringify(v)); } catch { } } };
function fmt(n, d = 4) {
  if (n === '' || n === null || n === undefined || Number.isNaN(n)) return '—';
  if (typeof n !== 'number') return String(n);
  if (!isFinite(n)) return '∞';
  const a = Math.abs(n);
  if (a !== 0 && (a >= 1e15 || a < 1e-6)) return n.toExponential(Math.min(d, 6)).replace('e+', ' × 10^').replace('e-', ' × 10^-');
  return n.toLocaleString('en-US', { maximumFractionDigits: d });
}
const money = (n, c = '') => { if (!isFinite(n)) return '—'; const r = Math.round(n * 100) / 100; return (c ? c + ' ' : '') + r.toLocaleString('en-US', { minimumFractionDigits: Number.isInteger(r) ? 0 : 2, maximumFractionDigits: 2 }); };
let tt; function toast(m) { $('.toast')?.remove(); const d = document.createElement('div'); d.className = 'toast'; d.setAttribute('role', 'status'); d.textContent = m; document.body.append(d); clearTimeout(tt); tt = setTimeout(() => d.remove(), 2200); }
async function copy(t, m = 'Copied') { try { await navigator.clipboard.writeText(t); toast(m); } catch { const a = document.createElement('textarea'); a.value = t; document.body.append(a); a.select(); try { document.execCommand('copy'); toast(m); } catch { toast('Select and copy the text'); } a.remove(); } }
function download(name, data, type = 'text/plain') { const b = data instanceof Blob ? data : new Blob([data], { type }); const u = URL.createObjectURL(b); const a = document.createElement('a'); a.href = u; a.download = name; document.body.append(a); a.click(); a.remove(); setTimeout(() => URL.revokeObjectURL(u), 4000); }
const ICON = { copy: '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><rect x="9" y="9" width="12" height="12" rx="2"/><path d="M5 15V5a2 2 0 0 1 2-2h10"/></svg>', dl: '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M12 3v12M7 10l5 5 5-5M5 21h14"/></svg>', reset: '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round"><path d="M3 12a9 9 0 1 0 3-6.7L3 8M3 3v5h5"/></svg>', swap: '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M7 4v16M3 8l4-4 4 4M17 20V4M13 16l4 4 4-4"/></svg>' };

/* ---------- search ---------- */
let IDX = null;
async function index() { if (IDX) return IDX; try { IDX = await fetch(ROOT + 'search.json').then(r => r.json()); } catch { IDX = []; } return IDX; }
function score(t, q) {
  const n = t.n.toLowerCase(), k = (t.k || '').toLowerCase(); let s = 0;
  for (const w of q.split(/\s+/).filter(Boolean)) {
    if (n === w) s += 100; else if (n.startsWith(w)) s += 40; else if (new RegExp('\\b' + w.replace(/[^\w]/g, '')).test(n)) s += 25; else if (n.includes(w)) s += 12; else if (k.includes(w)) s += 6; else return 0;
  }
  return s + (t.p || 0);
}
function bindSearch(box) {
  const inp = $('input', box), res = $('.sres', box); let sel = -1, items = [];
  const close = () => { res.classList.remove('on'); sel = -1; };
  const paint = async () => {
    const q = inp.value.trim().toLowerCase(); if (!q) return close();
    const idx = await index(); items = idx.map(t => [score(t, q), t]).filter(x => x[0] > 0).sort((a, b) => b[0] - a[0]).slice(0, 9).map(x => x[1]);
    res.innerHTML = items.length ? items.map((t, i) => `<a href="${ROOT}${t.u}" role="option" aria-selected="${i === sel}"><b>${esc(t.n)}</b><span class="tag" data-c="${t.c}" style="background:var(--c);color:var(--k)">${esc(t.cn)}</span></a>`).join('') : `<div class="none">No tool matches “${esc(inp.value)}”. Try a shorter word.</div>`;
    res.classList.add('on');
  };
  inp.addEventListener('input', () => { sel = -1; paint(); });
  inp.addEventListener('focus', () => { index(); if (inp.value) paint(); });
  inp.addEventListener('keydown', e => {
    if (e.key === 'ArrowDown') { sel = Math.min(items.length - 1, sel + 1); paint(); e.preventDefault(); }
    else if (e.key === 'ArrowUp') { sel = Math.max(0, sel - 1); paint(); e.preventDefault(); }
    else if (e.key === 'Enter') { const t = items[Math.max(0, sel)]; if (t) location.href = ROOT + t.u; }
    else if (e.key === 'Escape') { close(); inp.blur(); }
  });
  document.addEventListener('click', e => { if (!box.contains(e.target)) close(); });
}
$$('.sbox').forEach(bindSearch);
document.addEventListener('keydown', e => { if (e.key === '/' && !/INPUT|TEXTAREA|SELECT/.test(document.activeElement.tagName)) { const i = $('.sbox input'); if (i) { e.preventDefault(); i.focus(); } } });

/* ---------- recents + favourites ---------- */
const page = document.body.dataset.tool ? { u: document.body.dataset.tool, n: document.body.dataset.name, c: document.body.dataset.cat } : null;
if (page) { const r = store.get('recent', []).filter(x => x.u !== page.u); r.unshift(page); store.set('recent', r.slice(0, 12)); }
const fav = $('.fav');
if (fav && page) {
  const on = () => store.get('fav', []).some(x => x.u === page.u);
  fav.setAttribute('aria-pressed', on());
  fav.onclick = () => { let f = store.get('fav', []); if (on()) f = f.filter(x => x.u !== page.u); else f.unshift(page); store.set('fav', f); fav.setAttribute('aria-pressed', on()); toast(on() ? 'Saved to your favourites' : 'Removed from favourites'); };
}
const mine = $('#mine');
if (mine) {
  const f = store.get('fav', []), r = store.get('recent', []);
  const list = (a) => a.map(t => `<a class="chip" href="${ROOT}${t.u}"><i style="background:var(--k-${t.c})"></i>${esc(t.n)}</a>`).join('');
  if (f.length || r.length) { mine.hidden = false; $('#mine-list').innerHTML = (f.length ? `<p class="small mute" style="width:100%">Favourites</p>${list(f)}` : '') + (r.length ? `<p class="small mute" style="width:100%;margin-top:6px">Recently Used</p>${list(r.slice(0, 8))}` : ''); }
}

/* ---------- shared bits for tools ---------- */
const flash = el => { el.classList.remove('flash'); void el.offsetWidth; el.classList.add('flash'); };
function outRows(rows) {
  return rows.map((r, i) => i === 0 && r[2] !== 'row' ? `<p class="lbl">${esc(r[0])}</p><p class="big num">${esc(r[1])}</p>${r[2] && r[2] !== 'row' ? `<p class="small mute" style="margin-top:4px">${esc(r[2])}</p>` : ''}<div style="height:10px"></div>` : `<div class="r" style="--i:${i}"><span class="mute">${esc(r[0])}</span><b>${esc(r[1])}</b></div>`).join('');
}
function remember(id, v) { if (!page) return; const m = store.get('inp', {}); m[page.u] = { ...(m[page.u] || {}), [id]: v }; store.set('inp', m); }
function recalled(id) { if (!page) return undefined; return (store.get('inp', {})[page.u] || {})[id]; }

/* calculator runtime: cfg = {inputs:[{id,label,type,value,options,unit,step,min,hint}], run(v) -> [[label,value,note?],...]} */
function calc(cfg) {
  const host = $('#tool-in'), out = $('#tool-out');
  host.innerHTML = cfg.inputs.map(f => {
    const val = recalled(f.id) ?? f.value ?? '';
    let ctl;
    if (f.type === 'select') ctl = `<select class="inp" id="f-${f.id}">${f.options.map(o => { const [v, l] = Array.isArray(o) ? o : [o, o]; return `<option value="${esc(v)}" ${String(v) === String(val) ? 'selected' : ''}>${esc(l)}</option>`; }).join('')}</select>`;
    else if (f.type === 'textarea') ctl = `<textarea class="inp prose" id="f-${f.id}" rows="4" placeholder="${esc(f.ph || '')}">${esc(val)}</textarea>`;
    else ctl = `<input class="inp" id="f-${f.id}" type="${f.type || 'number'}" ${f.type === 'text' || f.type === 'date' || f.type === 'time' || f.type === 'datetime-local' ? '' : 'inputmode="decimal"'} step="${f.step ?? 'any'}" ${f.min !== undefined ? `min="${f.min}"` : ''} value="${esc(val)}" placeholder="${esc(f.ph || '')}">`;
    const unit = f.units ? `<select class="inp unit" id="u-${f.id}" aria-label="${esc(f.label)} unit">${f.units.map(u => `<option ${String(recalled('u-' + f.id) ?? f.unit) === u ? 'selected' : ''}>${u}</option>`).join('')}</select>` : f.unit ? `<span class="inp unit" style="display:grid;place-items:center;background:var(--soft);border-color:var(--soft)">${esc(f.unit)}</span>` : '';
    return `<label class="fld"><span>${esc(f.label)}</span>${unit ? `<div class="inrow">${ctl}${unit}</div>` : ctl}${f.hint ? `<p class="tiny mute" style="margin-top:5px">${esc(f.hint)}</p>` : ''}</label>`;
  }).join('') + `<div class="row" style="margin-top:4px"><button class="btn ghost sm" type="button" id="t-reset">${ICON.reset} Reset</button></div>`;
  const read = () => { const v = {}; cfg.inputs.forEach(f => { const el = $('#f-' + f.id); v[f.id] = (f.type || 'number') === 'number' ? (el.value === '' ? NaN : parseFloat(el.value)) : el.value; if (f.units) v[f.id + '_u'] = $('#u-' + f.id).value; }); return v; };
  const run = () => {
    let rows; try { rows = cfg.run(read()); } catch (e) { out.innerHTML = `<p class="lbl">Result</p><p class="err">${esc(e.message)}</p>`; return; }
    if (!rows || !rows.length) { out.innerHTML = `<p class="lbl">Result</p><p class="mute" style="margin-top:6px">${esc(cfg.empty || 'Fill in the fields to see the result.')}</p>`; return; }
    out.innerHTML = outRows(rows) + `<div class="row" style="margin-top:14px"><button class="btn sm" type="button" id="t-copy">${ICON.copy} Copy Result</button></div>`;
    flash(out); $('#t-copy').onclick = () => copy(rows.map(r => r[0] + ': ' + r[1]).join('\n'), 'Result copied');
  };
  host.addEventListener('input', e => { const id = e.target.id.replace(/^[fu]-/, ''); remember(e.target.id.startsWith('u-') ? 'u-' + id : id, e.target.value); run(); });
  host.addEventListener('change', run);
  $('#t-reset').onclick = () => { const m = store.get('inp', {}); delete m[page?.u]; store.set('inp', m); cfg.inputs.forEach(f => { const el = $('#f-' + f.id); el.value = f.value ?? ''; if (f.units) $('#u-' + f.id).value = f.unit; }); run(); };
  run();
}

/* text runtime: cfg = {opts:[{id,label,type:'check'|'select'|'text'|'number',value,options}], run(text,o) -> string | {out, stats:[[label,value]]}, ph, outLabel, live, noOutput} */
function text(cfg) {
  const host = $('#tool-in'), out = $('#tool-out');
  const opts = (cfg.opts || []).map(o => o.type === 'check' ? `<label class="row small" style="gap:8px;cursor:pointer"><input type="checkbox" id="o-${o.id}" ${o.value ? 'checked' : ''} style="width:18px;height:18px;accent-color:var(--blue)">${esc(o.label)}</label>`
    : o.type === 'select' ? `<label class="small" style="display:flex;gap:8px;align-items:center">${esc(o.label)} <select class="inp" style="height:40px;width:auto" id="o-${o.id}">${o.options.map(x => { const [v, l] = Array.isArray(x) ? x : [x, x]; return `<option value="${esc(v)}" ${v === o.value ? 'selected' : ''}>${esc(l)}</option>`; }).join('')}</select></label>`
    : `<label class="small" style="display:flex;gap:8px;align-items:center">${esc(o.label)} <input class="inp" style="height:40px;width:${o.type === 'number' ? '90px' : '160px'}" id="o-${o.id}" type="${o.type === 'number' ? 'number' : 'text'}" value="${esc(o.value ?? '')}"></label>`).join('');
  host.innerHTML = `<label class="fld"><span>${esc(cfg.inLabel || 'Your Text')}</span><textarea class="inp ${cfg.mono ? '' : 'prose'}" id="t-in" placeholder="${esc(cfg.ph || 'Type or paste your text here…')}" spellcheck="false">${esc(recalled('t-in') ?? cfg.sample ?? '')}</textarea></label>
    ${opts ? `<div class="row" style="gap:14px;margin-bottom:12px">${opts}</div>` : ''}
    <div class="row"><button class="btn ghost sm" type="button" id="t-clear">${ICON.reset} Clear</button><label class="btn ghost sm" style="cursor:pointer">${ICON.dl} Open File<input type="file" accept=".txt,.csv,.json,.md,.html,.xml,.js,.css,text/*" id="t-file" hidden></label></div>`;
  const read = () => { const o = {}; (cfg.opts || []).forEach(x => { const el = $('#o-' + x.id); o[x.id] = x.type === 'check' ? el.checked : x.type === 'number' ? parseFloat(el.value) : el.value; }); return o; };
  let seq = 0;
  const run = async () => {
    const t = $('#t-in').value, my = ++seq; let r;
    try { r = await cfg.run(t, read()); } catch (e) { if (my === seq) out.innerHTML = `<p class="err">${esc(e.message)}</p>`; return; }
    if (my !== seq) return;
    if (typeof r === 'string') r = { out: r };
    const stats = r.stats ? `<div class="stat-row" style="margin-bottom:${cfg.noOutput ? 0 : 14}px">${r.stats.map(([l, v]) => `<div class="stat"><b class="num">${esc(v)}</b><span>${esc(l)}</span></div>`).join('')}</div>` : '';
    out.innerHTML = stats + (cfg.noOutput ? '' : `<label class="fld" style="margin:0"><span>${esc(cfg.outLabel || 'Result')}</span><textarea class="inp ${cfg.mono ? '' : 'prose'}" id="t-out" readonly spellcheck="false">${esc(r.out ?? '')}</textarea></label>
      <div class="row" style="margin-top:12px"><button class="btn sm" type="button" id="t-copy">${ICON.copy} Copy</button><button class="btn ghost sm" type="button" id="t-dl">${ICON.dl} Download</button></div>`) + (r.html || '');
    if (!cfg.noOutput) { $('#t-copy').onclick = () => copy($('#t-out').value); $('#t-dl').onclick = () => download((cfg.file || 'result') + '.txt', $('#t-out').value); }
  };
  let deb; host.addEventListener('input', e => { if (e.target.id === 't-in') remember('t-in', e.target.value.slice(0, 20000)); clearTimeout(deb); deb = setTimeout(run, 120); });
  host.addEventListener('change', run);
  $('#t-clear').onclick = () => { $('#t-in').value = ''; remember('t-in', ''); run(); $('#t-in').focus(); };
  $('#t-file').onchange = async e => { const f = e.target.files[0]; if (!f) return; $('#t-in').value = await f.text(); run(); };
  run();
}

/* unit runtime: cfg = {units:[[key,label,factor|{to,from}]], from, to, digits} */
function unit(cfg) {
  const host = $('#tool-in'), out = $('#tool-out');
  const U = Object.fromEntries(cfg.units.map(u => [u[0], u]));
  const toBase = (v, k) => typeof U[k][2] === 'number' ? v * U[k][2] : U[k][2].to(v);
  const fromBase = (v, k) => typeof U[k][2] === 'number' ? v / U[k][2] : U[k][2].from(v);
  const sel = (id, v) => `<select class="inp" id="${id}">${cfg.units.map(u => `<option value="${u[0]}" ${u[0] === v ? 'selected' : ''}>${esc(u[1])}</option>`).join('')}</select>`;
  host.innerHTML = `<label class="fld"><span>Value</span><input class="inp" id="u-v" type="number" inputmode="decimal" step="any" value="${esc(recalled('u-v') ?? cfg.value ?? 1)}" style="font-size:22px;height:58px"></label>
    <div style="display:grid;grid-template-columns:minmax(0,1fr) auto minmax(0,1fr);gap:8px;align-items:end"><label class="fld" style="margin:0"><span>From</span>${sel('u-f', recalled('u-f') ?? cfg.from)}</label>
    <button class="btn ghost" type="button" id="u-sw" aria-label="Swap units" style="width:48px;padding:0">${ICON.swap}</button><label class="fld" style="margin:0"><span>To</span>${sel('u-t', recalled('u-t') ?? cfg.to)}</label></div>`;
  const run = () => {
    const v = parseFloat($('#u-v').value), f = $('#u-f').value, t = $('#u-t').value;
    if (Number.isNaN(v)) { out.innerHTML = '<p class="mute">Enter a value to convert.</p>'; return; }
    const r = fromBase(toBase(v, f), t), one = fromBase(toBase(1, f), t);
    const all = cfg.units.filter(u => u[0] !== f).map(u => [u[1], fmt(fromBase(toBase(v, f), u[0]), cfg.digits ?? 6)]);
    out.innerHTML = `<p class="lbl">${esc(fmt(v, 8))} ${esc(U[f][1])} equals</p><p class="big num">${esc(fmt(r, cfg.digits ?? 6))}</p><p class="small mute">${esc(U[t][1])}</p>
      <p class="small mute" style="margin-top:8px">1 ${esc(U[f][1])} = ${esc(fmt(one, 8))} ${esc(U[t][1])}</p>
      <div class="row" style="margin:14px 0"><button class="btn sm" type="button" id="t-copy">${ICON.copy} Copy</button></div>
      <details><summary class="small" style="cursor:pointer;font-weight:600">See ${esc(fmt(v, 8))} ${esc(U[f][1])} in every unit</summary><div style="margin-top:8px">${all.map(r => `<div class="r" style="display:flex;justify-content:space-between;padding:7px 0;border-bottom:1px dashed var(--line);font-size:14.5px"><span class="mute">${esc(r[0])}</span><b class="num">${esc(r[1])}</b></div>`).join('')}</div></details>`;
    flash(out); $('#t-copy').onclick = () => copy(fmt(r, cfg.digits ?? 6).replace(/,/g, ''), 'Copied');
  };
  host.addEventListener('input', e => { remember(e.target.id, e.target.value); run(); });
  $('#u-sw').onclick = () => { const a = $('#u-f').value; $('#u-f').value = $('#u-t').value; $('#u-t').value = a; remember('u-f', $('#u-f').value); remember('u-t', $('#u-t').value); run(); };
  run();
}

/* file helper for image/pdf tools */
function fileDrop(el, accept, onFiles, multiple) {
  el.innerHTML = `<label class="drop" style="display:block;position:relative"><input type="file" accept="${accept}" ${multiple ? 'multiple' : ''}><b style="font:600 18px Bricolage Grotesque">Choose ${multiple ? 'Files' : 'A File'}</b><p class="small mute" style="margin-top:6px">or drag and drop here. Files stay on your device — nothing is uploaded.</p></label>`;
  const d = $('.drop', el), i = $('input', el);
  i.onchange = () => i.files.length && onFiles([...i.files]);
  ['dragenter', 'dragover'].forEach(ev => d.addEventListener(ev, e => { e.preventDefault(); d.classList.add('over'); }));
  ['dragleave', 'drop'].forEach(ev => d.addEventListener(ev, e => { e.preventDefault(); d.classList.remove('over'); }));
  d.addEventListener('drop', e => { const f = [...e.dataTransfer.files]; if (f.length) onFiles(multiple ? f : [f[0]]); });
}
const loadImg = f => new Promise((res, rej) => { const i = new Image(); i.onload = () => res(i); i.onerror = () => rej(new Error('This file is not an image we can read.')); i.src = URL.createObjectURL(f); });
const canvasBlob = (c, type = 'image/png', q = .92) => new Promise(r => c.toBlob(r, type, q));
const kb = b => b > 1048576 ? (b / 1048576).toFixed(2) + ' MB' : Math.max(1, Math.round(b / 1024)) + ' KB';


/* image runtime: cfg = {controls:[{id,label,type:'number'|'range'|'select'|'check'|'text'|'color',value,min,max,step,options}], process(img,o,file) -> canvas | {canvas, extra}, type:'image/png'|..|'keep', quality id, suffix, multi} */
function img(cfg) {
  const host = $('#tool-in'), out = $('#tool-out'); let file = null, image = null, url = null;
  const ctl = (cfg.controls || []).map(c => c.type === 'check' ? `<label class="row small" style="gap:8px;cursor:pointer;margin-bottom:10px"><input type="checkbox" id="c-${c.id}" ${c.value ? 'checked' : ''} style="width:18px;height:18px;accent-color:var(--blue)">${esc(c.label)}</label>`
    : c.type === 'select' ? `<label class="fld"><span>${esc(c.label)}</span><select class="inp" id="c-${c.id}">${c.options.map(x => { const [v, l] = Array.isArray(x) ? x : [x, x]; return `<option value="${esc(v)}" ${v == c.value ? 'selected' : ''}>${esc(l)}</option>`; }).join('')}</select></label>`
    : c.type === 'range' ? `<label class="fld"><span>${esc(c.label)}: <b id="v-${c.id}">${c.value}</b>${esc(c.unit || '')}</span><input type="range" id="c-${c.id}" min="${c.min}" max="${c.max}" step="${c.step || 1}" value="${c.value}" style="width:100%;accent-color:var(--blue)"></label>`
    : `<label class="fld"><span>${esc(c.label)}</span><input class="inp" id="c-${c.id}" type="${c.type || 'number'}" value="${esc(c.value ?? '')}" ${c.min !== undefined ? `min="${c.min}"` : ''}></label>`).join('');
  host.innerHTML = `<div id="dz"></div><div id="ctl" style="margin-top:16px" hidden>${ctl}</div>`;
  out.innerHTML = `<p class="mute">Your result will appear here.</p>`;
  const read = () => { const o = {}; (cfg.controls || []).forEach(c => { const el = $('#c-' + c.id); o[c.id] = c.type === 'check' ? el.checked : (c.type === 'number' || c.type === 'range') ? parseFloat(el.value) : el.value; }); return o; };
  const run = async () => {
    if (!image) return; const o = read();
    (cfg.controls || []).forEach(c => { if (c.type === 'range') $('#v-' + c.id).textContent = o[c.id]; });
    let r; try { r = await cfg.process(image, o, file); } catch (e) { out.innerHTML = `<p class="err">${esc(e.message)}</p>`; return; }
    if (!r) return; const cv = r.canvas || r;
    const type = (o.fmt || cfg.type) === 'keep' ? (file.type === 'image/jpeg' ? 'image/jpeg' : file.type === 'image/webp' ? 'image/webp' : 'image/png') : (o.fmt || cfg.type || 'image/png');
    const blob = await canvasBlob(cv, type, o.q !== undefined ? o.q / 100 : .92); if (url) URL.revokeObjectURL(url); url = URL.createObjectURL(blob);
    const ext = { 'image/png': 'png', 'image/jpeg': 'jpg', 'image/webp': 'webp' }[type] || 'png';
    const name = file.name.replace(/\.[^.]+$/, '') + (cfg.suffix || '') + '.' + ext;
    out.innerHTML = `<img class="preview" src="${url}" alt="Result preview" style="max-height:420px">
      <div class="stat-row" style="margin-top:12px"><div class="stat"><b class="num">${cv.width} × ${cv.height}</b><span>Pixels</span></div><div class="stat"><b class="num">${kb(blob.size)}</b><span>New size</span></div><div class="stat"><b class="num">${kb(file.size)}</b><span>Original</span></div></div>${r.extra || ''}
      <div class="row" style="margin-top:14px"><button class="btn" id="i-dl">${ICON.dl} Download ${ext.toUpperCase()}</button><button class="btn ghost" id="i-new">Choose Another</button><label class="btn ghost" style="cursor:pointer" title="Apply the same settings to many images and download a ZIP">⚡ Batch Process Many Images<input type="file" id="i-batch" accept="${cfg.accept || 'image/*'}" multiple hidden></label></div><p class="small mute" id="i-bst" style="margin-top:8px"></p>`;
    $('#i-dl').onclick = () => download(name, blob); $('#i-new').onclick = () => $('#dz input').click();
    $('#i-batch').onchange = async e => {
      const fs = [...e.target.files]; if (!fs.length) return; const st = $('#i-bst'), res = [], used = {};
      for (const [k, f] of fs.entries()) {
        st.textContent = `Processing ${k + 1} of ${fs.length}: ${f.name}`;
        try { const im = await loadImg(f); const rr = await cfg.process(im, read(), f); if (!rr) continue; const c2 = rr.canvas || rr;
          const t2 = (o.fmt || cfg.type) === 'keep' ? (f.type === 'image/jpeg' ? 'image/jpeg' : f.type === 'image/webp' ? 'image/webp' : 'image/png') : (o.fmt || cfg.type || 'image/png');
          let nm = f.name.replace(/\.[^.]+$/, '') + (cfg.suffix || '') + '.' + ({ 'image/png': 'png', 'image/jpeg': 'jpg', 'image/webp': 'webp' }[t2] || 'png');
          if (used[nm]) nm = nm.replace(/(\.[^.]+)$/, `-${k + 1}$1`); used[nm] = 1;
          res.push({ name: nm, blob: await canvasBlob(c2, t2, o.q !== undefined ? o.q / 100 : .92) }); } catch (err) { }
      }
      st.textContent = `Done — ${res.length} of ${fs.length} images processed.`; if (res.length) zip(res, (cfg.suffix || '-batch').replace(/^-/, '') + '-images.zip'); e.target.value = '';
    };
  };
  fileDrop($('#dz'), cfg.accept || 'image/*', async f => { file = f[0]; try { image = await loadImg(file); } catch (e) { out.innerHTML = `<p class="err">${esc(e.message)}</p>`; return; } $('#ctl').hidden = false; cfg.onload && cfg.onload(image, read()); $('#dz .drop b').textContent = file.name; run(); });
  host.addEventListener('input', () => run()); host.addEventListener('change', e => { if (e.target.type !== 'file') run(); });
}
const canvasOf = (w, h) => { const c = document.createElement('canvas'); c.width = Math.max(1, Math.round(w)); c.height = Math.max(1, Math.round(h)); return c; };


const libP = {};
function lib(...names) { return Promise.all(names.map(n => libP[n] || (libP[n] = new Promise((res, rej) => { const s = document.createElement('script'); s.src = ROOT + 'assets/lib/' + n; s.onload = res; s.onerror = () => { delete libP[n]; rej(new Error('Could not load ' + n)); }; document.head.append(s); })))); }
async function snap(el, scale = 2) { await lib('html2canvas.min.js'); return html2canvas(el, { scale, backgroundColor: '#ffffff', useCORS: true, logging: false }); }
async function toPNG(el, name = 'download.png') { const c = await snap(el); download(name, await canvasBlob(c)); toast('Image downloaded'); }
async function toPDF(el, name = 'document.pdf', opt = {}) {
  await lib('jspdf.umd.min.js'); const c = await snap(el, opt.scale || 2); const { jsPDF } = window.jspdf;
  const land = opt.landscape ?? c.width > c.height * 1.15; const pdf = new jsPDF({ orientation: land ? 'l' : 'p', unit: 'pt', format: opt.format || 'a4' });
  const W = pdf.internal.pageSize.getWidth(), H = pdf.internal.pageSize.getHeight(), m = opt.margin ?? 0, w = W - 2 * m, ph = c.width * (H - 2 * m) / w;
  for (let y = 0, i = 0; y < c.height; y += ph, i++) { const part = canvasOf(c.width, Math.min(ph, c.height - y)); part.getContext('2d').drawImage(c, 0, -y); if (i) pdf.addPage(); pdf.addImage(part.toDataURL('image/jpeg', .95), 'JPEG', m, m, w, part.height * w / c.width); }
  pdf.save(name); toast('PDF downloaded');
}
async function zip(files, name = 'files.zip') { await lib('fflate.js'); const o = {}; for (const f of files) o[f.name] = [new Uint8Array(await f.blob.arrayBuffer()), { level: 0 }]; download(name, new Blob([fflate.zipSync(o)], { type: 'application/zip' })); toast('ZIP downloaded'); }
window.NT = { zip, lib, snap, toPNG, toPDF, img, canvasOf, $, $$, esc, fmt, money, toast, copy, download, calc, text, unit, fileDrop, loadImg, canvasBlob, kb, store, ICON, flash };
})();

/* ---------- motion + ads (NEXORA Tools FX) ---------- */
(() => {
  const $$ = (s, r = document) => [...r.querySelectorAll(s)];
  const RM = matchMedia('(prefers-reduced-motion: reduce)').matches;
  document.documentElement.classList.remove('no-js');
  // ripple
  document.addEventListener('pointerdown', e => {
    const b = e.target.closest('.btn'); if (!b || RM) return;
    const r = b.getBoundingClientRect(), s = Math.max(r.width, r.height), i = document.createElement('span');
    i.className = 'rip'; i.style.cssText = `width:${s}px;height:${s}px;left:${e.clientX - r.left - s / 2}px;top:${e.clientY - r.top - s / 2}px`;
    b.appendChild(i); setTimeout(() => i.remove(), 650);
  });
  // reveal on scroll
  const io = 'IntersectionObserver' in window ? new IntersectionObserver(es => es.forEach(x => { if (x.isIntersecting) { x.target.classList.add('in'); io.unobserve(x.target); } }), { rootMargin: '0px 0px -8% 0px' }) : null;
  $$('.rv').forEach(el => io ? io.observe(el) : el.classList.add('in'));
  // tilt cards
  if (!RM && matchMedia('(hover:hover)').matches) $$('.cat').forEach(c => {
    c.addEventListener('pointermove', e => { const r = c.getBoundingClientRect(), x = (e.clientX - r.left) / r.width, y = (e.clientY - r.top) / r.height; c.style.transform = `perspective(900px) rotateX(${(.5 - y) * 9}deg) rotateY(${(x - .5) * 11}deg) translateY(-4px)`; c.style.setProperty('--mx', x * 100 + '%'); c.style.setProperty('--my', y * 100 + '%'); });
    c.addEventListener('pointerleave', () => { c.style.transform = ''; });
  });
  // hero constellation parallax
  const stage = document.querySelector('.stage .orbit');
  if (stage && !RM) {
    let tx = 0, ty = 0, cx = 0, cy = 0, t0 = performance.now();
    addEventListener('pointermove', e => { tx = (e.clientX / innerWidth - .5); ty = (e.clientY / innerHeight - .5); }, { passive: true });
    const loop = t => { cx += (tx - cx) * .06; cy += (ty - cy) * .06; const a = Math.sin((t - t0) / 4000) * 4; stage.style.transform = `rotateX(${8 - cy * 14}deg) rotateY(${cx * 22 + a}deg)`; requestAnimationFrame(loop); };
    requestAnimationFrame(loop);
  }
  // rotating word
  $$('.rot').forEach(r => {
    const w = $$('span', r); if (w.length < 2 || RM) return; let i = 0;
    setInterval(() => { const a = w[i]; a.classList.remove('on'); a.classList.add('out'); setTimeout(() => a.classList.remove('out'), 600); i = (i + 1) % w.length; w[i].classList.add('on'); }, 2300);
  });
  // count up
  $$('[data-count]').forEach(el => {
    const end = +el.dataset.count, suf = el.dataset.suf || ''; if (RM) { el.textContent = end + suf; return; }
    const go = () => { const t0 = performance.now(); const f = t => { const k = Math.min(1, (t - t0) / 1400), e = 1 - Math.pow(1 - k, 3); el.textContent = Math.round(end * e) + suf; if (k < 1) requestAnimationFrame(f); }; requestAnimationFrame(f); };
    io ? new IntersectionObserver((es, o) => es.forEach(x => { if (x.isIntersecting) { go(); o.disconnect(); } })).observe(el) : go();
  });
  // directory tabs + filter
  const dir = document.querySelector('.dir');
  if (dir) {
    const links = $$('.dir-list a', dir), inp = dir.querySelector('.dir-filter'); let cat = 'all';
    const apply = () => { const q = (inp.value || '').toLowerCase().trim(); links.forEach(a => a.hidden = !((cat === 'all' || a.dataset.c === cat) && (!q || a.textContent.toLowerCase().includes(q)))); };
    dir.querySelector('.dir-tabs').addEventListener('click', e => { const b = e.target.closest('button'); if (!b) return; cat = b.dataset.cat; $$('.dir-tabs button', dir).forEach(x => x.setAttribute('aria-pressed', x === b)); apply(); });
    inp.addEventListener('input', apply);
  }
  // Adsterra banners (each in its own frame so units never clash)
  const AD = window.NT_ADS; if (!AD) return;
  const banner = (slot) => {
    const w = slot.clientWidth || innerWidth;
    const u = slot.dataset.sp === 'box' ? AD.b300 : (w >= 740 ? AD.b728 : AD.b320);
    if (!u) return;
    const f = document.createElement('iframe');
    f.width = u.w; f.height = u.h; f.loading = 'lazy'; f.title = 'Advertisement'; f.setAttribute('scrolling', 'no');
    f.srcdoc = `<!DOCTYPE html><html><body style="margin:0"><script>atOptions={'key':'${u.k}','format':'iframe','height':${u.h},'width':${u.w},'params':{}};<\/script><script src="${AD.base}${u.k}"><\/script></body></html>`;
    slot.appendChild(f);
  };
  const slots = $$('.nx-sp[data-sp]');
  const lazy = 'IntersectionObserver' in window ? new IntersectionObserver(es => es.forEach(x => { if (x.isIntersecting) { banner(x.target); lazy.unobserve(x.target); } }), { rootMargin: '300px' }) : null;
  slots.forEach(s => lazy ? lazy.observe(s) : banner(s));
})();

/* ---------- live visitors + newsletter (NEXORA Tools API) ---------- */
(() => {
  const API = window.NT_API; if (!API) return;
  const $$ = (s) => [...document.querySelectorAll(s)];
  const flag = c => (!c || c.length !== 2 || c === 'XX' || c === 'T1') ? '<span class="fl">🌐</span>' : `<img class="fl" src="https://flagcdn.com/w40/${c.toLowerCase()}.png" width="22" height="16" alt="" loading="lazy">`;
  let names; try { names = new Intl.DisplayNames(['en'], { type: 'region' }); } catch {}
  const cname = c => { try { return names ? names.of(c) : c; } catch { return c; } };
  const fmt = n => Number(n || 0).toLocaleString('en-US');
  let sid = ''; try { sid = sessionStorage.getItem('nt_sid') || ''; if (!sid) { sid = (crypto.randomUUID ? crypto.randomUUID() : Math.random().toString(36).slice(2) + Date.now().toString(36)).replace(/-/g, '').slice(0, 24); sessionStorage.setItem('nt_sid', sid); } } catch { sid = Math.random().toString(36).slice(2, 14) + 'x'; }
  const paint = d => {
    if (!d || d.error) return;
    $$('[data-live=online]').forEach(e => e.textContent = fmt(d.online));
    $$('[data-live=today]').forEach(e => e.textContent = fmt(d.today));
    $$('[data-live=total]').forEach(e => e.textContent = fmt(d.total));
    $$('[data-live=countries]').forEach(e => { const list = (d.countries || []).filter(x => x.c); e.innerHTML = list.length ? list.map(x => `<span class="ctry" title="${cname(x.c)}">${flag(x.c)} <b>${cname(x.c)}</b> ${fmt(x.n)}</span>`).join('') : '<span class="mute small">Counting visitors…</span>'; });
    $$('[data-live=now]').forEach(e => { e.innerHTML = (d.onlineCountries || []).map(x => `<span class="ctry">${flag(x.c)} ${fmt(x.n)}</span>`).join(''); });
    $$('.live-box').forEach(b => b.hidden = false);
  };
  const ping = () => { if (document.hidden) return; fetch(API + '/ping', { method: 'POST', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify({ sid, path: location.pathname, tool: !!document.body.dataset.tool }) }).then(r => r.json()).then(paint).catch(() => {}); };
  ping(); setInterval(ping, 60000); document.addEventListener('visibilitychange', () => { if (!document.hidden) ping(); });
  document.addEventListener('submit', async e => {
    const f = e.target.closest('.subscribe'); if (!f) return; e.preventDefault();
    const inp = f.querySelector('input[type=email]'), btn = f.querySelector('button'), msg = f.querySelector('.sub-msg');
    btn.disabled = true; msg.textContent = 'Subscribing…';
    try {
      const r = await fetch(API + '/subscribe', { method: 'POST', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify({ email: inp.value }) });
      const d = await r.json();
      if (d.ok) { msg.textContent = d.already ? 'You are already subscribed. Thank you!' : 'You are subscribed! New tools will land in your inbox.'; f.classList.add('done'); inp.value = ''; }
      else msg.textContent = d.error || 'Something went wrong. Please try again.';
    } catch { msg.textContent = 'Could not connect. Please try again in a moment.'; }
    btn.disabled = false;
  });
})();
