"""Shared document-builder runtime: form on the left, live A4 paper on the right, PDF / PNG / Print export."""
import json
from tools._h import X

DOCJS = r"""
const P=NT;
const DOC=(spec)=>{
const KEY='doc.'+spec.key;let V=Object.assign({},Object.fromEntries(spec.fields.map(f=>[f[0],f[3]??''])),P.store.get(KEY,{}));let IT=spec.items?(P.store.get(KEY+'.it',null)||spec.items.rows.map(r=>r.slice())):null;
const fld=f=>{const[id,l,t,,o]=f;const v=V[id];if(t==='textarea')return`<label class="fld"><span>${l}</span><textarea class="inp prose" data-f="${id}" style="min-height:${o||80}px">${P.esc(v)}</textarea></label>`;if(t==='select')return`<label class="fld"><span>${l}</span><select class="inp" data-f="${id}">${o.map(x=>`<option ${x==v?'selected':''}>${x}</option>`).join('')}</select></label>`;if(t==='image')return`<label class="fld"><span>${l}</span><span class="row"><label class="btn ghost sm" style="cursor:pointer">Upload<input type="file" accept="image/*" data-img="${id}" hidden></label><button class="btn ghost sm" data-clr="${id}" type="button">Remove</button></span></label>`;if(t==='color')return`<label class="fld"><span>${l}</span><input class="inp" type="color" data-f="${id}" value="${v}" style="height:46px;padding:4px"></label>`;if(t==='check')return`<label class="row small" style="gap:8px;margin:6px 0 12px"><input type="checkbox" data-f="${id}" ${v?'checked':''} style="width:18px;height:18px">${l}</label>`;return`<label class="fld"><span>${l}</span><input class="inp" type="${t||'text'}" data-f="${id}" value="${P.esc(v)}"></label>`};
const grp=spec.groups||[['',spec.fields.map(f=>f[0])]];
P.$('#box').innerHTML=`<div class="dcg"><div class="dcf">${grp.map(([h,ids])=>`${h?`<h3 class="dch">${h}</h3>`:''}<div class="dcgrid">${ids.map(id=>fld(spec.fields.find(f=>f[0]===id))).join('')}</div>`).join('')}${spec.items?`<h3 class="dch">${spec.items.title||'Items'}</h3><div class="tbl"><table><thead><tr>${spec.items.cols.map(c=>`<th ${c[1]==='number'?'class=n':''}>${c[0]}</th>`).join('')}<th></th></tr></thead><tbody id="dit"></tbody></table></div><button class="btn ghost sm" id="dadd" type="button" style="margin-top:8px">+ Add Row</button>`:''}</div><div class="dcp"><div class="row dcb"><button class="btn" id="dpdf" type="button">Download PDF</button><button class="btn ghost" id="dpng" type="button">Download Image</button><button class="btn ghost" id="dprt" type="button">Print</button><button class="btn ghost" id="drst" type="button">Reset</button></div><div class="dcs" id="dcs"><div class="paper" id="paper" style="width:${spec.w||794}px;min-height:${spec.h||1123}px"></div></div></div></div><style>.dcg{display:grid;grid-template-columns:minmax(0,1fr) minmax(0,1.25fr);gap:22px;align-items:start}.dcgrid{display:grid;grid-template-columns:repeat(auto-fit,minmax(170px,1fr));gap:0 12px}.dch{font-size:15px;margin:14px 0 8px;color:var(--k)}.dcp{position:sticky;top:90px}.dcb{margin-bottom:10px}.dcs{overflow:clip;border-radius:14px;box-shadow:0 30px 60px -30px rgba(20,18,58,.35),0 0 0 1px var(--line);background:#fff}.paper{background:#fff;color:#14152A;transform-origin:0 0;font:14px/1.55 Manrope,Arial,sans-serif;position:relative;overflow:clip}.paper *{box-sizing:border-box}.paper table{width:100%;border-collapse:collapse}.paper td,.paper th{padding:9px 10px;text-align:left}.paper .n{text-align:right}.paper th{background:transparent!important;color:inherit!important;border:0!important;font-weight:800}@media(max-width:900px){.dcg{grid-template-columns:1fr}.dcp{position:static}}@media print{body *{visibility:hidden!important}#paper,#paper *{visibility:visible!important}#paper{position:fixed!important;left:0;top:0;transform:none!important}}${spec.css||''}</style>`;
const sc=()=>{const s=P.$('#dcs'),p=P.$('#paper');const k=Math.min(1,s.clientWidth/(spec.w||794));p.style.transform=`scale(${k})`;s.style.height=p.offsetHeight*k+'px'};
const n=v=>(+v||0).toLocaleString('en-US',{maximumFractionDigits:2});
const tot=()=>IT?IT.reduce((a,r)=>a+(spec.items.amount?spec.items.amount(r):0),0):0;
const paintIt=()=>{if(!IT)return;P.$('#dit').innerHTML=IT.map((r,i)=>`<tr>${spec.items.cols.map((c,k)=>c[1]==='calc'?`<td class="n"><b>${n(spec.items.amount(r))}</b></td>`:`<td><input class="inp" ${c[1]==='number'?'type=number step=any':''} data-i="${i}" data-k="${k}" value="${P.esc(r[k])}" style="${c[2]?'width:'+c[2]+'px':''}"></td>`).join('')}<td><button class="btn ghost sm" data-x="${i}" type="button" aria-label="Remove row">✕</button></td></tr>`).join('')};
const render=()=>{P.$('#paper').innerHTML=spec.render(V,IT,{n,esc:P.esc,tot:tot(),nl:s=>P.esc(s).replace(/\n/g,'<br>')});P.store.set(KEY,V);IT&&P.store.set(KEY+'.it',IT);sc()};
const box=P.$('#box');
box.addEventListener('input',e=>{const t=e.target;if(t.dataset.f){V[t.dataset.f]=t.type==='checkbox'?t.checked:t.value}else if(t.dataset.i!==undefined){const c=spec.items.cols[+t.dataset.k];IT[+t.dataset.i][+t.dataset.k]=c[1]==='number'?t.value:t.value;const cell=t.closest('tr').querySelector('td.n b');if(cell)cell.textContent=n(spec.items.amount(IT[+t.dataset.i]))}render()});
box.addEventListener('change',e=>{const t=e.target;if(t.dataset.img&&t.files[0]){const r=new FileReader();r.onload=()=>{V[t.dataset.img]=r.result;render()};r.readAsDataURL(t.files[0])}});
box.addEventListener('click',e=>{const x=e.target.closest('[data-x]');if(x){IT.splice(+x.dataset.x,1);paintIt();render()}const c=e.target.closest('[data-clr]');if(c){V[c.dataset.clr]='';render()}});
P.$('#dadd')&&(P.$('#dadd').onclick=()=>{IT.push(spec.items.blank.slice());paintIt();render()});
const fname=()=>(spec.file?spec.file(V):spec.key).replace(/[^\w.-]+/g,'-');
const bare=async f=>{const p=P.$('#paper'),t=p.style.transform;p.style.transform='none';try{await f(p)}finally{p.style.transform=t}};
P.$('#dpdf').onclick=()=>bare(p=>P.toPDF(p,fname()+'.pdf',{landscape:(spec.w||794)>(spec.h||1123),format:spec.format||'a4'}));
P.$('#dpng').onclick=()=>bare(p=>P.toPNG(p,fname()+'.png'));
P.$('#dprt').onclick=()=>print();
P.$('#drst').onclick=()=>{V=Object.fromEntries(spec.fields.map(f=>[f[0],f[3]??'']));IT=spec.items?spec.items.rows.map(r=>r.slice()):null;P.store.set(KEY,V);P.store.set(KEY+'.it',null);DOC(spec)};
addEventListener('resize',sc);paintIt();render();
};
"""

ONE = '<div class="pane" style="grid-column:1/-1" id="box"></div>'


def DOC(slug, name, cat, desc, spec_js, intro, steps, faq=(), pop=20, kw='', rel=(), libs=()):
    return X(slug, name, cat, desc, ONE, DOCJS + 'DOC(' + spec_js + ');', intro, steps, faq, pop, kw, libs=libs, rel=rel)
