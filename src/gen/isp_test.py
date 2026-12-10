"""Opens every ISP/CCTV tool with its default inputs and compares the page's answers with the independently computed test values."""
import asyncio, json, re, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
from tools import isp_cctv as IC
from playwright.async_api import async_playwright
B = 'http://localhost:8765'
def num(s):
    m = re.search(r'-?\d[\d,]*\.?\d*', s.replace('−', '-'))
    return float(m.group(0).replace(',', '')) if m else None
async def main():
    res, detail = {}, []
    async with async_playwright() as p:
        b = await p.chromium.launch(executable_path='/usr/bin/google-chrome', args=['--no-sandbox']); ctx = await b.new_context(viewport={'width': 1300, 'height': 900})
        await ctx.route(lambda u: not u.startswith('http://localhost'), lambda r: r.abort())
        pg = await ctx.new_page(); errs = []; pg.on('pageerror', lambda e: errs.append(str(e)[:160]))
        for r in IC.REG:
            errs.clear(); await pg.goto(f'{B}/{r["slug"]}/', wait_until='domcontentloaded'); await pg.wait_for_timeout(220)
            rows = await pg.evaluate("(()=>{const o=document.querySelector('#tool-out'),m={};if(!o)return m;const l=o.querySelector('.lbl'),b=o.querySelector('.big');if(l&&b)m[l.textContent.trim()]=b.textContent.trim();o.querySelectorAll('.r').forEach(x=>{m[x.querySelector('span').textContent.trim()]=x.querySelector('b').textContent.trim()});const e=o.querySelector('.err');if(e)m.__err=e.textContent;return m})()")
            ok = not errs and '__err' not in rows; why = list(errs) + ([rows['__err']] if '__err' in rows else [])
            for lab, exp in r['tv']:
                got = rows.get(lab)
                if got is None: ok = False; why.append(f'missing "{lab}"'); continue
                if isinstance(exp, str):
                    if exp not in got: ok = False; why.append(f'{lab}: got "{got}", expected "{exp}"')
                else:
                    g = num(got)
                    if g is None or abs(g - exp) > max(0.0051, abs(exp) * 0.0006): ok = False; why.append(f'{lab}: got "{got}", expected {exp}')
            # validation: an impossible value must give a message or an empty state, never a crash or NaN
            first = await pg.query_selector('#tool-in input[type=number]')
            if first:
                await first.fill('-5'); await pg.wait_for_timeout(120)
                txt = await pg.inner_text('#tool-out')
                if errs or 'NaN' in txt or 'undefined' in txt or '∞' in txt: ok = False; why.append('bad output for a negative input: ' + txt[:80].replace('\n', ' '))
                await first.fill(''); await pg.wait_for_timeout(100)
                txt = await pg.inner_text('#tool-out')
                if errs or 'NaN' in txt or 'undefined' in txt: ok = False; why.append('bad output for an empty input: ' + txt[:80].replace('\n', ' '))
                await pg.click('#t-reset')
            ov = await pg.evaluate('document.documentElement.scrollWidth>innerWidth+1')
            if ov: ok = False; why.append('horizontal overflow')
            res[r['slug']] = 'Passed' if ok else 'Failed'
            if not ok: detail.append((r['slug'], why))
        await b.close()
    (Path(__file__).parent / 'isp_tests.json').write_text(json.dumps(res, indent=1))
    print(sum(v == 'Passed' for v in res.values()), 'passed of', len(res))
    for s, w in detail: print('FAIL', s, '|', ' ; '.join(w)[:300])
asyncio.run(main())
