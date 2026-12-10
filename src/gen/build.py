"""NEXORA Tools static site generator. python3 gen/build.py [outdir]"""
import json, html, importlib, pathlib, re, shutil, sys, datetime
sys.path.insert(0, str(pathlib.Path(__file__).parent))
from seo_copy import CAT_SEO
H = pathlib.Path(__file__).parent
ROOTDIR = H.parent
OUT = pathlib.Path(sys.argv[1]) if len(sys.argv) > 1 else ROOTDIR / 'site'
SITE = 'https://tools.nexorallc.co'
VER = '6.3.0'
e = lambda s: html.escape(str(s), quote=True)

CATS = {
  'calc':    ('Math Calculators', 'Math', 'Percentages, fractions, averages, equations and everyday maths.'),
  'finance': ('Finance Calculators', 'Finance', 'Loans, interest, savings, salary, tax and business numbers.'),
  'health':  ('Health & Fitness', 'Health', 'BMI, calories, water, sleep, pregnancy and fitness numbers.'),
  'date':    ('Date & Time', 'Date & Time', 'Age, date differences, time zones, countdowns and calendars.'),
  'units':   ('Unit Converters', 'Converters', 'Length, weight, temperature, area, volume, speed, data and more.'),
  'text':    ('Text Tools', 'Text', 'Count, clean, convert and format any text in one click.'),
  'dev':     ('Developer Tools', 'Developer', 'Format, encode, decode, hash and test code and data.'),
  'image':   ('Image Tools', 'Image', 'Resize, compress, crop and convert images in your browser.'),
  'pdf':     ('PDF Tools', 'PDF', 'Merge, split, rotate and create PDFs without uploading them.'),
  'gen':     ('Generators', 'Generators', 'Passwords, QR codes, barcodes, names, colours and random picks.'),
  'net':     ('Live & Network Tools', 'Live & Network', 'Internet speed test, IP lookup, live currency, crypto, weather and prayer times.'),
  'media':   ('Audio & Video Tools', 'Audio & Video', 'Convert, compress, trim and record video and audio right in your browser.'),
  'youtube': ('YouTube Creator Tools', 'YouTube', 'Tag extractor, money calculator, video data, thumbnails, titles and more for creators.'),
  'pro':     ('Pro Studio', 'Pro Studio', 'Premium-grade editors that others charge for: photo editor, magic eraser, video editor, vector tracer and more.'),
  'business':('Business Tools', 'Business', 'Quotations, receipts, salary slips, business cards, P&L, planners and e-commerce profit tools.'),
  'social':  ('Social Media Tools', 'Social Media', 'Instagram, TikTok, LinkedIn and X tools: captions, bios, grid splitters, engagement and more.'),
  'edu':     ('Education & Science', 'Education', 'Graphing, matrices, calculus, chemistry, physics, worksheets, flashcards and quizzes.'),
  'pk':      ('Islamic & Regional Tools', 'Islamic & Regional', 'Qibla direction, fasting timetable, Islamic calendar, inheritance shares and country-specific calculators.'),
  'life':    ('Everyday Utilities', 'Everyday', 'Timers, stopwatch, typing test, dice, coin flip and more.'),
  'office':  ('Office Suite', 'Office', 'Spreadsheets, slides, flowcharts, poster designer, document scanner, data analysis and PDF power tools.'),
  'games':   ('Games & Brain Training', 'Games', 'Chess against the computer, Sudoku, typing lessons and memory games.'),
  'seo':     ('SEO & Marketing Tools', 'SEO', 'Page speed, broken links, redirects, keyword ideas, SERP preview and schema markup.'),
  'career':  ('Career & Employment Tools', 'Career', 'ATS resume checker, mock interviews, aptitude and personality tests, job tracker and HR letters.'),
  'build':   ('Construction & Home Calculators', 'Construction', 'Paint, tiles, concrete, bricks, steel, solar, UPS, AC tonnage and home energy calculators.'),
  'isp':     ('ISP, Fiber & Network Tools', 'ISP & Network', 'GPON and EPON splitters, optical power budgets, fiber loss, OTDR, wireless links, VoIP, subnets and ISP business calculators.'),
  'cctv':    ('CCTV & Security Tools', 'CCTV', 'CCTV storage, bitrate, bandwidth, lens, field of view, DORI, PoE, voltage drop, RTSP addresses and installation quotes.'),
}
GROUPS = [
  ('ai', 'Pro & Office', 'Pro Studio editors and a full office suite — premium tools, free.', ['pro', 'office']),
  ('docs', 'PDF & Text', 'Edit, convert and clean documents and text.', ['pdf', 'text']),
  ('visual', 'Image & Video', 'Photo, video and audio editing in your browser.', ['image', 'media']),
  ('creator', 'Creators', 'Grow on YouTube, Instagram, TikTok and LinkedIn.', ['youtube', 'social']),
  ('numbers', 'Calculators', 'Maths, money, health, dates, units and construction.', ['calc', 'finance', 'health', 'date', 'units', 'build']),
  ('work', 'Business & Dev', 'Business documents, career tools, developer utilities, SEO and live data.', ['business', 'career', 'dev', 'seo', 'net', 'isp', 'cctv']),
  ('more', 'Learn & Everyday', 'Education, Islamic and regional tools, games and daily helpers.', ['edu', 'pk', 'games', 'gen', 'life']),
]
GROUP_OF = {c: g for g in GROUPS for c in g[3]}
MONO = {'isp': '≋', 'cctv': '◉', 'calc': '%', 'finance': '$', 'health': '♥', 'date': '31', 'units': '⇄', 'text': 'Aa', 'dev': '</>', 'image': '▣', 'pdf': 'PDF', 'gen': '✦', 'life': '◷', 'net': '⇅', 'media': '▶', 'youtube': '▶', 'pro': '★', 'business': 'B', 'social': '#', 'edu': 'E', 'pk': '☾', 'ai': 'AI', 'office': '▦', 'games': '♞', 'seo': '↗', 'build': '⌂', 'career': '✔'}

REGIONAL = re.compile(r'urdu|sindhi|pakistan|^pta-|pkr|marla|kanal|tola|maund|(^|-)pkt(-|$)|(^|-)ist(-|$)|^bps-|mdcat|cash-denomination|bank-profit-tax|property-transfer-tax|-inr|inr-|zakat|qibla|sehri|tasbeeh|islamic')

def load_tools():
    tools = []
    for f in sorted(p for p in (H / 'tools').glob('*.py') if not p.name.startswith('_')):
        m = importlib.import_module('tools.' + f.stem)
        tools += m.TOOLS
    MOVE = {s: 'seo' for s in ['website-seo-analyzer', 'website-technology-detector', 'meta-tag-generator', 'robots-txt-generator', 'keyword-density-checker', 'utm-builder', 'htaccess-redirect-generator', 'open-graph-preview-checker', 'ssl-certificate-checker', 'xml-sitemap-generator']}
    MOVE.update({x: 'pk' for x in ['pakistan-salary-tax-calculator', 'cash-denomination-counter', 'zakat-calculator', 'islamic-date-converter']})
    MOVE.update({'ai-image-generator': 'image', 'vocal-remover': 'media'})
    MOVE.update({x: 'career' for x in ['resume-builder', 'cover-letter-generator', 'resignation-letter-generator', 'experience-letter-generator', 'noc-letter-generator', 'linkedin-headline-generator', 'freelance-rate-calculator', 'take-home-salary-calculator', 'salary-increment-calculator', 'salary-to-hourly-calculator', 'hourly-to-salary-calculator', 'overtime-calculator', 'gratuity-provident-fund-calculator', 'typing-speed-test', 'typing-tutor']})
    for t in tools:
        if t['slug'] in MOVE: t['cat'] = MOVE[t['slug']]
        if REGIONAL.search(t['slug']): t['pop'] = min(t.get('pop', 0) or 0, 4)
    # ---- duplicate guard: same slug, same normalised name, or same unit pair is built only once ----
    REMOVED = {'photo-to-cartoon-ai-old', 'screen-recorder', 'days-until-calculator', 'installment-calculator', 'lump-sum-investment-calculator', 'selling-price-calculator', 'credit-card-payoff-calculator', 'photo-adjustments-editor', 'html-live-editor', 'duplicate-line-finder', 'how-many-days-old-calculator',  # same job as another tool
               'auto-subtitle-generator', 'audio-video-to-text', 'offline-ai-chat', 'chat-with-pdf', 'ai-photo-colorizer', 'ai-3d-photo', 'ai-image-caption-generator', 'ai-object-detector', 'natural-ai-voice-generator', 'duplicate-photo-finder', 'ai-sentiment-analyzer', 'ai-writing-assistant', 'ai-email-writer', 'video-background-changer', 'ai-image-upscaler', 'auto-face-blur',  # needed a large AI model download before first use
               'decimal-to-fraction-calculator', 'fraction-to-decimal-calculator', 'debt-to-income-ratio-calculator', 'kilometers-to-miles', 'microns-to-mm', 'gallons-to-oz',
               'date-add-subtract-calculator', 'steps-to-distance-calculator', 'time-to-decimal-calculator', 'budget-planner-50-30-20'}
    DISTINCT = {'torque-converter', 'torque-calculator', 'density-converter', 'density-calculator', 'acceleration-converter', 'acceleration-calculator', 'area-calculator', 'area-converter', 'volume-calculator', 'volume-converter', 'time-calculator', 'time-converter', 'length-converter', 'weight-converter', 'pressure-converter', 'fuel-economy-converter'}
    SYN = {'kilometers': 'km', 'kilometer': 'km', 'ounces': 'oz', 'ounce': 'oz', 'micrometers': 'microns', 'percent': 'percentage', 'pounds': 'lbs', 'photo': 'image', 'picture': 'image', 'jpeg': 'jpg', 'ratio': '', 'online': '', 'free': '', 'calculator': '', 'converter': '', 'generator': '', 'tool': '', 'maker': '', 'the': '', 'a': '', 'my': ''}
    def nkey(n):
        ws = [SYN.get(x, x) for x in re.findall(r'[a-z0-9]+', n.lower())]
        return ' '.join(x[:-1] if len(x) > 3 and x.endswith('s') and not x.endswith('ss') else x for x in ws if x)
    seen = set(); names = {}; pairs = {}; keep = []
    for t in tools:
        sl = t['slug']
        if sl in REMOVED: continue
        if sl in seen: print('skip duplicate', sl); continue
        if sl not in DISTINCT:
            k = nkey(t['name'])
            if k in names: print('skip duplicate name', sl, '==', names[k]); continue
            m = re.search(r'from:"([^"]*)",to:"([^"]*)"', t.get('cfg', '')) if t.get('kind') == 'unit' and '-to-' in sl else None
            if m:
                pk = (t['cfg'][:60], m.group(1), m.group(2))
                if pk in pairs: print('skip duplicate unit pair', sl, '==', pairs[pk]); continue
                pairs[pk] = sl
            names[k] = sl
        seen.add(sl); keep.append(t)
    tools = keep
    for t in tools:
        assert t['cat'] in CATS, t['slug']
        for k in ('name', 'desc', 'intro'): assert t.get(k), f"{t['slug']} missing {k}"
    return tools

sys.path.insert(0, str(H))
TOOLS = load_tools()
BY = {t['slug']: t for t in TOOLS}

# first-seen timestamps: a tool keeps the moment it first went live, new slugs get "now"
ADDF = H / 'added.json'
ADDED = json.loads(ADDF.read_text()) if ADDF.exists() else {}
_now = datetime.datetime.now(datetime.timezone.utc).replace(microsecond=0).isoformat()
for _t in TOOLS: ADDED.setdefault(_t['slug'], _now)
import os
if os.environ.get('NT_DEPLOY'): ADDF.write_text(json.dumps({k: ADDED[k] for k in sorted(ADDED)}, indent=0))  # test builds must not stamp go-live times
PKT = datetime.timezone(datetime.timedelta(hours=5))
def added_dt(t): return datetime.datetime.fromisoformat(ADDED[t['slug']]).astimezone(PKT)
_ord = {t['slug']: i for i, t in enumerate(TOOLS)}
def _newest():
    # newest batch first; inside a batch rotate through categories so the list shows variety
    batches = {}
    for t in TOOLS: batches.setdefault(ADDED[t['slug']], []).append(t)
    out = []
    for k in sorted(batches, key=lambda k: -datetime.datetime.fromisoformat(k).timestamp()):
        by = {}
        for t in sorted(batches[k], key=lambda t: (-t.get('pop', 0), _ord[t['slug']])): by.setdefault(t['cat'], []).append(t)
        qs = sorted(by.values(), key=lambda q: (q[0]['cat'] == 'units', -q[0].get('pop', 0)))
        while any(qs):
            for q in qs:
                if q: out.append(q.pop(0))
    return out
NEWEST = _newest()
def when(t):
    d = added_dt(t)
    return f'<span class="when" data-t="{d.isoformat()}">Added {d.day} {d:%b}</span>'
def new_card(t, root, i=0):
    return f'<a class="card ncard rv" style="--i:{i % 8}" href="{root}{t["slug"]}/">{ic(t["cat"])}<span><b>{e(t["name"])}</b><span class="d">{e(t["desc"])}</span><span class="nmeta"><i>{e(CATS[t["cat"]][1])}</i>{when(t)}</span></span><span class="new">New</span></a>'
def new_page():
    root = '../'; ts = NEWEST[:240]; groups = {}
    for t in ts: groups.setdefault(added_dt(t).date(), []).append(t)
    secs = ''.join(f'<section class="sec nday"><div class="sec-h"><div><h2>Added On {d.day} {d:%B %Y}</h2></div><span class="shelf-n">{len(g)} tools</span></div><div class="grid">' + ''.join(new_card(t, root, i) for i, t in enumerate(g)) + '</div></section>' for d, g in groups.items())
    ld = [{"@context": "https://schema.org", "@type": "CollectionPage", "name": "Newly Added Tools", "url": f"{SITE}/new/", "mainEntity": {"@type": "ItemList", "numberOfItems": len(ts), "itemListElement": [{"@type": "ListItem", "position": i + 1, "url": f"{SITE}/{t['slug']}/", "name": t['name']} for i, t in enumerate(ts[:100])]}},
          {"@context": "https://schema.org", "@type": "BreadcrumbList", "itemListElement": [{"@type": "ListItem", "position": 1, "name": "NEXORA Tools", "item": SITE + '/'}, {"@type": "ListItem", "position": 2, "name": "Newly Added Tools", "item": f"{SITE}/new/"}]}]
    inner = header(root) + f'<main class="wrap"><nav class="crumb" aria-label="Breadcrumb"><a href="{root}">Home</a> / <span>Newly Added</span></nav><section class="nhero"><span class="npill"><i></i>Updated Every Time We Ship</span><h1>Newly Added Tools</h1><p class="lead">The latest free tools to go live on NEXORA Tools, newest first. {len(TOOLS)} tools and counting — no sign-up, and everything runs in your browser.</p></section>{secs}<p class="mute" style="margin:26px 0 40px">Looking for something older? <a href="{root}#all">Browse All {len(TOOLS)} Tools</a>.</p></main>' + footer(root)
    return head('New Tools – Latest Free Online Tools Added | NEXORA Tools', f'See the newest free online tools added to NEXORA Tools: calculators, converters, PDF, image and AI tools, listed by the date they went live.', 'new/', root, ''.join(f'<script type="application/ld+json">{json.dumps(x, separators=(",", ":"))}</script>' for x in ld)) + body(root, inner) + '</body></html>'

ICON_SEARCH = '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round"><circle cx="11" cy="11" r="7"/><path d="m20 20-3.5-3.5"/></svg>'
STAR = '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linejoin="round"><path d="M12 3l2.8 5.8 6.2.9-4.5 4.4 1 6.2L12 17.4 6.5 20.3l1-6.2L3 9.7l6.2-.9z"/></svg>'

# Adsterra units (publisher account "nexoratools", site 6245158)
API = 'https://tools-api.nexorallc.co'
INDEXNOW = '6f3c1e9a8b2d4f7a9c0e5b1d3a7f2c84'
ADS = {'base': 'https://bauval.org/22/',
       'b728': {'k': 'fbd3af7e41a6933a4688d9493ed41710', 'w': 728, 'h': 90},
       'b320': {'k': 'b19f8f986f3d6a299be2ea5d40ba4e74', 'w': 320, 'h': 50},
       'b300': {'k': '85505872b5743e3e52b601b2a09dd48a', 'w': 300, 'h': 250}}
NATIVE = '<div class="nx-nt"><script async data-cfasync="false" src="https://bauval.org/21/55e7fddcb1fd33f93421b91bd8490cd6"></script><div id="container-55e7fddcb1fd33f93421b91bd8490cd6"></div></div>'
SOCIALBAR = '<script data-cfasync="false" src="https://bauval.org/14/2cac1128f5c9fa7020cbdf5e044421d7"></script>'

G = {  # white glyphs drawn on the clay icons (24x24, stroke)
 'calc': '<rect x="5" y="3" width="14" height="18" rx="3"/><path d="M8 7h8M8 12h.01M12 12h.01M16 12h.01M8 16h.01M12 16h.01M16 16h.01"/>',
 'finance': '<ellipse cx="12" cy="7" rx="7" ry="3"/><path d="M5 7v5c0 1.7 3.1 3 7 3s7-1.3 7-3V7M5 12v5c0 1.7 3.1 3 7 3s7-1.3 7-3v-5"/>',
 'health': '<path d="M12 20s-7-4.4-7-10a4 4 0 0 1 7-2.6A4 4 0 0 1 19 10c0 5.6-7 10-7 10z"/><path d="M8 12h2l1-2 2 4 1-2h2"/>',
 'date': '<rect x="4" y="5" width="16" height="15" rx="3"/><path d="M8 3v4M16 3v4M4 10h16M9 14h2v3"/>',
 'units': '<path d="M4 8h14l-3-3M20 16H6l3 3"/>',
 'text': '<path d="M5 6V4h14v2M12 4v16M9 20h6"/>',
 'dev': '<path d="m8 8-4 4 4 4M16 8l4 4-4 4M13.5 5l-3 14"/>',
 'image': '<rect x="3" y="5" width="18" height="14" rx="3"/><circle cx="9" cy="10" r="1.6"/><path d="m4 17 5-5 4 4 2-2 5 5"/>',
 'pdf': '<path d="M7 3h7l5 5v11a2 2 0 0 1-2 2H7a2 2 0 0 1-2-2V5a2 2 0 0 1 2-2z"/><path d="M14 3v5h5M8.5 13.5h7M8.5 17h5"/>',
 'gen': '<path d="M12 3v4M12 17v4M3 12h4M17 12h4M6 6l2.5 2.5M15.5 15.5 18 18M6 18l2.5-2.5M15.5 8.5 18 6"/>',
 'net': '<path d="M2.5 9a14 14 0 0 1 19 0M5.5 12.5a9.5 9.5 0 0 1 13 0M8.6 16a5 5 0 0 1 6.8 0"/><circle cx="12" cy="19.3" r="1.2"/>',
 'media': '<rect x="3" y="5" width="18" height="14" rx="3"/><path d="m10 9 5 3-5 3z"/>',
 'youtube': '<path d="M21.5 8.2a2.7 2.7 0 0 0-1.9-1.9C17.9 5.9 12 5.9 12 5.9s-5.9 0-7.6.4a2.7 2.7 0 0 0-1.9 1.9C2.1 9.9 2.1 12 2.1 12s0 2.1.4 3.8a2.7 2.7 0 0 0 1.9 1.9c1.7.4 7.6.4 7.6.4s5.9 0 7.6-.4a2.7 2.7 0 0 0 1.9-1.9c.4-1.7.4-3.8.4-3.8s0-2.1-.4-3.8z"/><path d="m10 9.3 5 2.7-5 2.7z" fill="currentColor"/>',
 'pro': '<path d="M12 3l2.6 5.6 6 .7-4.5 4.1 1.2 6L12 16.4 6.7 19.4l1.2-6L3.4 9.3l6-.7z"/><path d="M19 2.5v3M17.5 4h3"/>',
 'business': '<rect x="3" y="7" width="18" height="13" rx="3"/><path d="M9 7V5a2 2 0 0 1 2-2h2a2 2 0 0 1 2 2v2M3 12.5h18M11 12.5v2h2v-2"/>',
 'social': '<path d="M5 18.5 3.5 21l3-.8A9 9 0 1 0 5 18.5z"/><path d="M9.5 9h5M9 12h6M10 15h3"/>',
 'edu': '<path d="M2.5 9 12 4.5 21.5 9 12 13.5z"/><path d="M6.5 11v4.5c0 1.4 2.5 3 5.5 3s5.5-1.6 5.5-3V11M21.5 9v5"/>',
 'pk': '<path d="M15.5 3.5a8.5 8.5 0 1 0 5 13.3A7 7 0 1 1 15.5 3.5z"/><path d="m17 8.2.7 1.6 1.7.2-1.3 1.1.4 1.7-1.5-.9-1.5.9.4-1.7-1.3-1.1 1.7-.2z"/>',
 'life': '<circle cx="12" cy="13" r="7.5"/><path d="M12 9v4l2.5 2M10 2.5h4M18.5 5.5l1.5 1.5"/>',
 'ai': '<rect x="5" y="5" width="14" height="14" rx="3.5"/><path d="M9.5 15 11.5 9h1l2 6M10.2 13h3.6M9 2.5V5M15 2.5V5M9 19v2.5M15 19v2.5M2.5 9H5M2.5 15H5M19 9h2.5M19 15h2.5"/>',
 'office': '<rect x="3" y="4" width="18" height="16" rx="3"/><path d="M3 9h18M9 9v11M13 13h5M13 16.5h3"/>',
 'career': '<rect x="3" y="7.5" width="18" height="12.5" rx="3"/><path d="M9 7.5V6a2 2 0 0 1 2-2h2a2 2 0 0 1 2 2v1.5M3 13h18M10.5 13v1.5h3V13"/>',
 'build': '<path d="M3 20.5h18M5 20.5V10l7-5.5 7 5.5v10.5M9.5 20.5v-6h5v6M3 11l9-7 9 7"/>',
 'isp': '<path d="M3 17c5 0 5-10 10-10h8"/><path d="M3 12c4 0 5-2 8-2h10"/><path d="M3 7c5 0 5 10 10 10h8"/>',
 'cctv': '<path d="M4 9l12-3.5 2 6-12 3.5z"/><path d="M8.5 14.3V18H4"/><path d="M4 15.5V20.5"/><path d="M18.6 9.6l2.2-.6"/>',
 'seo': '<circle cx="10.5" cy="10.5" r="6.5"/><path d="m15.5 15.5 5 5M7.5 12.5l2-2.5 2 1.5 2.5-3.5"/>',
 'games': '<path d="M7 8h10a4.5 4.5 0 0 1 4.3 5.8l-1 3.2a2.4 2.4 0 0 1-4 .9L14.5 16h-5l-1.8 1.9a2.4 2.4 0 0 1-4-.9l-1-3.2A4.5 4.5 0 0 1 7 8z"/><path d="M8 11v3M6.5 12.5h3M15.5 12h.01M17.5 13.5h.01"/>',
}
def ic(cat, cls=''):
    return f'<span class="ic {cls}" data-c="{cat}" aria-hidden="true"><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.1" stroke-linecap="round" stroke-linejoin="round">{G[cat]}</svg></span>'

LOGO = '<img src="{r}assets/nexora-logo.png" alt="NEXORA" width="30" height="32">'

SUFFIXES = [' Free online — no sign-up, no limits.', ' Works on phone and computer.', ' 100% private: runs in your browser.']
def mdesc(d):
    d = d.strip()
    if not d.endswith(('.', '!', '?')): d += '.'
    for s in SUFFIXES:
        if len(d) + len(s) <= 158: d += s
    return d
def mtitle(t):
    if len(t) <= 62: return t
    for a, b in ((' – Free Online Calculator | NEXORA Tools', ' – Free Calculator | NEXORA Tools'), (' – Free Online Tool | NEXORA Tools', ' – Free Tool | NEXORA'), (' – Free & Instant | NEXORA Tools', ' | NEXORA Tools')):
        if t.endswith(a): t = t[:-len(a)] + b
        if len(t) <= 62: return t
    if ' | NEXORA' in t and len(t) > 62: t = t.split(' – ')[0].split(' | ')[0] + ' | NEXORA Tools'
    if len(t) > 65: t = t.split(' | ')[0].split(' (')[0] + ' | NEXORA Tools'
    return t
def head(title, desc, path, root, extra='', noindex=False):
    canon = SITE + '/' + path
    title = mtitle(title); desc = mdesc(desc)
    return f'''<!DOCTYPE html><html lang="en" class="no-js"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>{e(title)}</title><meta name="description" content="{e(desc)}"><link rel="canonical" href="{canon}"><meta name="robots" content="{"noindex, follow" if noindex else "index, follow, max-image-preview:large, max-snippet:-1"}"><meta name="twitter:title" content="{e(title)}"><meta name="twitter:description" content="{e(desc)}"><meta name="twitter:image" content="{SITE}/assets/og.png"><meta property="og:locale" content="en_US"><meta name="msvalidate.01" content="55722AFA9D18D21622BFC264E5945072">
<meta property="og:type" content="website"><meta property="og:title" content="{e(title)}"><meta property="og:description" content="{e(desc)}"><meta property="og:url" content="{canon}"><meta property="og:site_name" content="NEXORA Tools"><meta property="og:image" content="{SITE}/assets/og.png"><meta name="twitter:card" content="summary_large_image">
<meta name="theme-color" content="#F6F7FB"><link rel="icon" href="{root}assets/nexora-logo.png"><link rel="manifest" href="{root}manifest.webmanifest"><link rel="apple-touch-icon" href="{root}assets/icon-192.png"><meta name="apple-mobile-web-app-capable" content="yes">
<script>(function(){{try{{var q=new URLSearchParams(location.search).get('theme'),t=q||JSON.parse(localStorage.getItem('nt.theme')||'null')||(matchMedia('(prefers-color-scheme: dark)').matches?'dark':'light');document.documentElement.dataset.theme=t}}catch(e){{}}}})()</script>
<link rel="preconnect" href="https://fonts.googleapis.com"><link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Bricolage+Grotesque:opsz,wght@12..96,600;12..96,700;12..96,800&family=Manrope:wght@400;500;600;700;800&display=swap" rel="stylesheet" media="print" onload="this.media='all'">
<link rel="stylesheet" href="{root}assets/nt.css?v={VER}"><script>window.NT_ADS={json.dumps(ADS)};window.NT_API='{API}'</script>{extra}</head>'''

def _top(k, n=6):
    return sorted([t for t in TOOLS if t['cat'] == k], key=lambda t: -t.get('pop', 0))[:n]

def mega(root, active=None):
    out = ''
    ag = GROUP_OF.get(active, (None,))[0]
    for gid, label, gdesc, cats in GROUPS:
        tot = sum(1 for t in TOOLS if t['cat'] in cats)
        cols = ''.join(f'''<div class="mc" data-c="{k}"><a class="mc-h" href="{root}{k}/">{ic(k)}<span><b>{e(CATS[k][0])}</b><small>{sum(1 for t in TOOLS if t['cat'] == k)} tools</small></span></a><ul>{"".join(f'<li><a href="{root}{t["slug"]}/">{e(t["name"])}</a></li>' for t in _top(k, 5))}</ul><a class="mc-all" href="{root}{k}/">See All</a></div>''' for k in cats)
        out += f'''<div class="mg{' on' if gid == ag else ''}"><button class="mg-b" type="button" aria-expanded="false">{e(label)}<svg viewBox="0 0 24 24" width="14" height="14" fill="none" stroke="currentColor" stroke-width="2.6" stroke-linecap="round" stroke-linejoin="round"><path d="m6 9 6 6 6-6"/></svg></button><div class="mp"><div class="mp-in"><div class="mp-l"><b>{e(label)}</b><p>{e(gdesc)}</p><span>{tot} free tools</span></div><div class="mp-c" style="--n:{len(cats)}">{cols}</div></div></div></div>'''
    return out

def header(root, active=None):
    return f'''<header class="hd"><div class="wrap hd-top"><a class="brand" href="{root}" aria-label="NEXORA Tools home">{LOGO.format(r=root)}<span>NEXORA <em>Tools</em></span></a>
<div class="sbox" role="search">{ICON_SEARCH}<input type="search" placeholder="Search {len(TOOLS)}+ free tools" aria-label="Search tools" autocomplete="off"><kbd>/</kbd><div class="sres" role="listbox"></div></div><button class="burger" type="button" aria-label="Open menu" aria-expanded="false"><i></i><i></i><i></i></button></div>
<nav class="mnav" aria-label="Tool categories"><div class="wrap mnav-in">{mega(root, active)}<a class="mg-new" href="{root}new/"><i></i>New</a><a class="mg-all" href="{root}#all">All {len(TOOLS)} Tools</a></div></nav></header>'''

def footer(root):
    cols = ''.join(f'<div><h3>{e(label)}</h3><ul>' + ''.join(f'<li><a href="{root}{k}/">{e(CATS[k][0])}</a></li>' for k in gc) + '</ul></div>' for gid, label, gdesc, gc in GROUPS)
    return f'''<footer class="ft"><div class="wrap"><div class="top"><div><h2>{len(TOOLS)}+ Free Tools. Zero Sign-Ups. Always.</h2><p style="margin-top:10px">Get new tools in your inbox — one short email when we launch something useful. No spam, unsubscribe any time.</p></div>{SUB.replace("{{id}}","ft")}</div><p class="live-box ft-live" hidden><span class="dot"></span><b data-live="online">1</b> people using NEXORA Tools right now · <b data-live="total">0</b> visits so far</p><div class="cols">{cols}<div><h3>NEXORA Tools</h3><ul><li><a href="{root}about/">About</a></li><li><a href="{root}contact/">Contact</a></li><li><a href="{root}privacy/">Privacy Policy</a></li><li><a href="{root}terms/">Terms Of Use</a></li><li><a href="#" data-x-request>Request A Tool</a></li><li><a href="{root}sitemap.xml">Sitemap</a></li></ul></div></div>
<div class="bar"><span>© {datetime.date.today().year} NEXORA Tools. Free tools, no sign-up, your files never leave your device.</span><span>Made by <a href="https://www.linkedin.com/company/nexorallc-official" rel="noopener">NEXORA LLC</a></span></div></div></footer>'''

SUB = '''<form class="subscribe" novalidate><label class="sr" for="sub-{id}">Email Address</label><input id="sub-{id}" type="email" required placeholder="Your Email Address" autocomplete="email"><button class="btn" type="submit">Subscribe Free</button><p class="sub-msg small" aria-live="polite"></p></form>'''
def ad(kind='banner'):
    return '<div class="nx-sp" data-sp="box"></div>' if kind == 'box' else '<div class="nx-sp" data-sp="banner"></div>'

def body(root, inner, attrs=''):
    return f'<body data-root="{root}" {attrs}>{inner}<script src="{root}assets/nt.js?v={VER}"></script><script src="{root}assets/nt-x.js?v={VER}"></script><script src="{root}assets/nt-u.js?v={VER}" defer></script>{SOCIALBAR}'

def card(t, root, i=0, hot=False):
    return f'<a class="card rv" style="--i:{i % 8}" href="{root}{t["slug"]}/">{ic(t["cat"])}<span><b>{e(t["name"])}</b><span class="d">{e(t["desc"])}</span></span>{"<em class=hot>Popular</em>".replace("em class","span class").replace("</em>","</span>") if hot else ""}</a>'

DEFAULT_STEPS = {
  'calc': ['Enter your numbers in the fields.', 'The answer updates instantly as you type.', 'Copy the result or change any value to compare.'],
  'text': ['Type or paste your text into the box.', 'Pick any options you need.', 'Copy or download the result.'],
  'unit': ['Type the value you want to convert.', 'Choose the units you are converting from and to.', 'Read the result, or open the full list to see every unit at once.'],
}

def tool_page(t):
    root = '../'; cat = t['cat']; cn = CATS[cat]
    rel = [BY[s] for s in t.get('rel', []) if s in BY]
    rel += [x for x in sorted([x for x in TOOLS if x['cat'] == cat and x['slug'] != t['slug'] and x not in rel], key=lambda x: -x.get('pop', 0))][:8 - len(rel)]
    kind = t.get('kind', 'calc')
    if kind == 'custom':
        tray = f'<div class="tray {"one" if t.get("one", True) else ""}" data-c="{cat}">{t["html"]}</div>'
    else:
        tray = f'<div class="tray {"one" if t.get("one") else ""}" data-c="{cat}"><div class="pane" id="tool-in"></div><div class="pane res" id="tool-out" aria-live="polite"></div></div>'
    libs = ''.join(f'<script src="{root}assets/lib/{l}"></script>' for l in t.get('libs', []))
    script = {'calc': f'NT.calc({t.get("cfg")});', 'text': f'NT.text({t.get("cfg")});', 'unit': f'NT.unit({t.get("cfg")});', 'custom': t.get('js', '')}[kind]
    steps = t.get('steps') or DEFAULT_STEPS.get(kind) or []
    intro = t['intro'] if isinstance(t['intro'], list) else [t['intro']]
    faq = list(t.get('faq', []))
    faq += [('Is this tool free?', f'Yes. {t["name"]} is completely free, with no sign-up and no limits.'), ('Is my data safe?', 'Yes. Everything runs inside your browser. Nothing you type or upload is sent to a server.')]
    ld = [{"@context": "https://schema.org", "@type": "WebApplication", "name": t['name'], "url": f"{SITE}/{t['slug']}/", "applicationCategory": "UtilitiesApplication", "operatingSystem": "Any", "offers": {"@type": "Offer", "price": "0", "priceCurrency": "USD"}, "description": t['desc'], "publisher": {"@type": "Organization", "name": "NEXORA LLC"}},
          {"@context": "https://schema.org", "@type": "BreadcrumbList", "itemListElement": [{"@type": "ListItem", "position": 1, "name": "NEXORA Tools", "item": SITE + '/'}, {"@type": "ListItem", "position": 2, "name": cn[0], "item": f"{SITE}/{cat}/"}, {"@type": "ListItem", "position": 3, "name": t['name'], "item": f"{SITE}/{t['slug']}/"}]},
          {"@context": "https://schema.org", "@type": "FAQPage", "mainEntity": [{"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a in faq]}]
    title = t.get('title') or f"{t['name']} – Free Online {('Calculator' if 'Calculator' not in t['name'] and cat in ('calc','finance','health') else 'Tool')} | NEXORA Tools"
    if 'Calculator' in t['name'] or 'Converter' in t['name'] or 'Generator' in t['name']: title = f"{t['name']} – Free & Instant | NEXORA Tools"
    inner = header(root, cat) + f'''<main class="wrap"><nav class="crumb" aria-label="Breadcrumb"><a href="{root}">Home</a><span>/</span><a href="{root}{cat}/">{e(cn[0])}</a><span>/</span><span>{e(t["name"])}</span></nav>
<div class="thead">{ic(cat)}<div><h1>{e(t["name"])}</h1><p class="mute">{e(t["desc"])}</p></div><button class="fav" aria-label="Add to my workspace" title="Add To My Workspace" aria-pressed="false">{STAR}</button></div>
{tray}{ad()}
<div class="guide" data-c="{cat}"><article><h2>How To Use The {e(t["name"])}</h2><ol class="steps">{"".join(f"<li>{e(s)}</li>" for s in steps)}</ol>
<h2>About This Tool</h2>{"".join(f"<p>{e(p)}</p>" for p in intro)}
{f'<h2>Formula</h2><div class="formula">{e(t["formula"])}</div>' if t.get("formula") else ""}{t.get("extra","")}
{NATIVE}
<h2>Frequently Asked Questions</h2>{"".join(f'<details class="faq"><summary>{e(q)}</summary><p>{e(a)}</p></details>' for q, a in faq)}<section class="rev" id="reviews"><h2>Ratings And Reviews</h2><div class="rv-box"><p class="mute small">Loading reviews…</p></div></section></article>
<aside class="side"><h3>Related Tools</h3>{"".join(card(x, root, i) for i, x in enumerate(rel[:6]))}{ad("box")}</aside></div></main>''' + footer(root)
    doc = head(title, t['desc'], t['slug'] + '/', root, f'<script type="application/ld+json">{json.dumps(ld)}</script>') + body(root, inner, f'data-tool="{t["slug"]}/" data-name="{e(t["name"])}" data-cat="{cat}"') + libs + f'<script>{script}</script></body></html>'
    return doc

def home():
    root = './'
    order = ['pro', 'calc', 'finance', 'business', 'net', 'media', 'youtube', 'social', 'pdf', 'image', 'units', 'text', 'dev', 'edu', 'pk', 'date', 'health', 'gen', 'life']
    big = {'pro', 'calc', 'finance', 'business', 'net', 'media', 'youtube', 'social', 'pdf', 'image'}
    cats = ''
    for i, k in enumerate(order):
        ts = sorted([t for t in TOOLS if t['cat'] == k], key=lambda t: -t.get('pop', 0))
        cats += f'<a class="cat rv {"big" if k in big else ""}" style="--i:{i % 6}" data-c="{k}" href="{k}/"><span class="glare"></span><span class="blob"></span><span class="n">{len(ts)} Tools</span>{ic(k, "l")}<h3>{e(CATS[k][0])}</h3><p>{e(CATS[k][2])}</p><ul>{"".join(f"<li>{e(t['name'])}</li>" for t in ts[:3])}</ul></a>'
    pop = sorted(TOOLS, key=lambda t: -t.get('pop', 0))
    # constellation: 8 satellites around the NEXORA core
    sats_cfg = [('calc', 18, 22, 60), ('finance', 50, 8, -40), ('net', 82, 22, 50), ('pdf', 92, 55, -20), ('image', 78, 86, 70), ('text', 46, 94, -30), ('dev', 14, 80, 40), ('media', 6, 50, -50)]
    sats = ''.join(f'<a class="sat" href="{k}/" style="--x:{x}%;--y:{y}%;--z:{z}px;--t:{6 + i % 3}s;--dl:-{i * .7}s">{ic(k)}<small>{e(CATS[k][1])}</small></a>' for i, (k, x, y, z) in enumerate(sats_cfg))
    words = ['Calculate', 'Convert', 'Compress', 'Create', 'Count', 'Merge']
    rot = '<span class="rot">' + ''.join(f'<span class="{"on" if i == 0 else ""}">{w}</span>' for i, w in enumerate(words)) + '</span>'
    quick = ''.join(f'<a href="{s}/">{e(BY[s]["name"].replace(" Calculator","").replace(" Converter",""))}</a>' for s in ['bmi-calculator', 'merge-pdf', 'kg-to-lbs', 'image-compressor', 'qr-code-generator', 'age-calculator'] if s in BY)
    marq_items = ''.join(f'<a href="{t["slug"]}/">{ic(t["cat"])}{e(t["name"])}</a>' for t in pop[:22])
    feats = [('art-lock', '<i></i>', 'Private By Design', 'Your text, numbers, photos and PDFs are processed inside your own browser. Nothing is uploaded, ever.'),
             ('art-bolt', '<svg viewBox="0 0 24 24"><path d="M13 2 4 14h7l-1 8 9-12h-7z" fill="#FFB21E" stroke="#C47F00" stroke-width="1.2" stroke-linejoin="round"/></svg>', 'Instant Answers', 'Results update while you type. No buttons to hunt for, no waiting, no pop-up sign-up walls.'),
             ('art-phone', '<i></i>', 'Made For Your Phone', 'Every tool is built to work beautifully on a small screen, so the answer is always in your pocket.')]
    feat_html = ''.join(f'<div class="feat rv" style="--i:{i}"><div class="art {a}">{x}</div><h3>{h}</h3><p>{p}</p></div>' for i, (a, x, h, p) in enumerate(feats))
    tabs = '<button aria-pressed="true" data-cat="all">All</button>' + ''.join(f'<button aria-pressed="false" data-cat="{k}">{e(v[1])}</button>' for k, v in CATS.items())
    dirl = ''.join(f'<a href="{t["slug"]}/" data-c="{t["cat"]}"><i></i>{e(t["name"])}</a>' for t in sorted(TOOLS, key=lambda t: t['name']))
    shelves = ''
    for gid, label, gdesc, gc in GROUPS:
        tot = sum(1 for t in TOOLS if t['cat'] in gc)
        tiles = ''
        for k in gc:
            ts = _top(k, 4); n = sum(1 for t in TOOLS if t['cat'] == k)
            tiles += f'<div class="tile rv" data-c="{k}"><a class="tile-h" href="{k}/">{ic(k, "l")}<span><b>{e(CATS[k][0])}</b><small>{n} tools</small></span></a><p>{e(CATS[k][2])}</p><ul>{"".join(f'<li><a href="{t["slug"]}/">{e(t["name"])}</a></li>' for t in ts)}</ul><a class="tile-more" href="{k}/">Open {e(CATS[k][1])}</a></div>'
        shelves += f'<section class="sec shelf" id="g-{gid}"><div class="shelf-h rv"><div><h2>{e(label)}</h2><p class="mute">{e(gdesc)}</p></div><span class="shelf-n">{tot} tools</span></div><div class="tiles" style="--n:{len(gc)}">{tiles}</div></section>'
    bento = ''
    for i, (gid, label, gdesc, gc) in enumerate(GROUPS):
        tot = sum(1 for t in TOOLS if t['cat'] in gc)
        icons = ''.join(ic(k) for k in gc[:4])
        bento += f'<a class="bt bt-{gid}" href="#g-{gid}" style="--i:{i}" data-c="{gc[0]}"><span class="bt-ic">{icons}</span><b>{e(label)}</b><small>{tot} tools</small></a>'
    nf = NEWEST[0]; wk = sum(1 for t in TOOLS if ADDED[t['slug']] == ADDED[nf['slug']])
    newsec = f'''<section class="sec newsec" id="new"><div class="sec-h rv"><div><span class="npill"><i></i>{wk} Added In The Latest Update</span><h2>Newly Added</h2><p class="mute">Fresh tools that just went live. This list updates itself every time we ship something new.</p></div><a class="more" href="new/">See All New Tools</a></div>
<div class="ngrid"><a class="nfeat rv" data-c="{nf["cat"]}" href="{nf["slug"]}/"><span class="nf-top"><span class="nf-tag">Just Launched</span>{when(nf)}</span>{ic(nf["cat"], "l")}<b>{e(nf["name"])}</b><p>{e(nf["desc"])}</p><span class="nf-go">Open Tool</span></a>{"".join(new_card(t, root, i) for i, t in enumerate(NEWEST[1:9]))}</div></section>'''
    inner = header(root) + f'''<main><section class="hero3"><div class="h3-bg" aria-hidden="true"><i></i><i></i></div><div class="wrap h3-g">
<div class="h3-l"><span class="pill"><b>Free</b>{len(TOOLS)}+ tools · No sign-up · Files stay on your device</span><a class="npill nlink" href="#new"><i></i>{wk} Just Added</a>
<h1>Every Tool You Need.<br><span class="grad">One Clean Place.</span></h1>
<p class="lead">AI studio, office suite, PDF, image, video, calculators and creator tools — organised in seven simple sections and free forever.</p>
<div class="sbox" role="search">{ICON_SEARCH}<input type="search" placeholder="What do you want to do? Try Merge PDF, BMI or Remove Background" aria-label="Search tools" autocomplete="off"><kbd>/</kbd><div class="sres" role="listbox"></div></div>
<div class="quick"><span>Popular:</span>{quick}</div></div>
<div class="bento">{bento}</div>
</div></section>
<div class="marq" aria-label="Trending tools"><div class="tr">{marq_items}{marq_items}</div></div>
<div class="wrap">
<section class="sec" id="mine" hidden><div class="sec-h"><div><h2>Your Tools</h2><p class="mute">Your favourites and recently used tools, saved on this device.</p></div></div><div class="chips" id="mine-list"></div></section>
<section class="sec" id="trend" hidden><div class="sec-h"><div><h2>Trending This Week</h2><p class="mute">The tools people opened most in the last 7 days.</p></div></div><div id="trend-list"></div></section>
{newsec}
{shelves}
{ad()}
<section class="sec"><div class="sec-h rv"><div><h2>Most Popular Right Now</h2><p class="mute">The tools people open the most — one tap and you are in.</p></div><a class="more" href="#all">See All {len(TOOLS)} Tools</a></div><div class="grid">{"".join(card(t, root, i, i < 6) for i, t in enumerate(pop[:24]))}</div></section>
<section class="sec"><div class="sec-h rv"><div><h2>Why People Love NEXORA Tools</h2></div></div><div class="feats">{feat_html}</div></section>
<section class="sec live-box" hidden><div class="live rv"><div class="live-l"><span class="pill"><span class="dot"></span>Live Right Now</span><h2 style="margin-top:14px">People From Around The World Are Using These Tools</h2><div class="live-nums"><div><b data-live="online">1</b><span>Online Now</span></div><div><b data-live="today">0</b><span>Visitors Today</span></div><div><b data-live="total">0</b><span>Total Visitors</span></div></div><div class="live-now" data-live="now"></div></div><div class="live-r"><h3>Top Countries</h3><div class="ctrys" data-live="countries"></div></div></div></section>
<section class="sec"><div class="news rv"><div><h2>Get New Tools First</h2><p>We add new free tools every week. Leave your email and we will send you one short note when something useful launches.</p></div>{SUB.replace("{{id}}","home")}</div></section>
{NATIVE}
<section class="sec"><div class="req-sec rv"><div><h2>Need A Tool We Do Not Have?</h2><p class="mute" style="margin-top:8px">Tell us what you need. We read every request and build the most wanted tools first — free for everyone, with no sign-up.</p></div><form class="x-req" id="req-home"><label class="fld"><span>Which tool do you need?</span><textarea class="inp" name="tool" required minlength="3" maxlength="500" placeholder="For example: Convert HEIC photos to PDF in one go" style="min-height:90px"></textarea></label><label class="fld"><span>Your Email (Optional — We Will Tell You When It Is Live)</span><input class="inp" type="email" name="email" placeholder="you@example.com" autocomplete="email"></label><button class="btn" type="submit">Send Request</button><p class="small x-msg" aria-live="polite" style="margin-top:8px"></p></form></div></section>
<section class="sec" id="all"><div class="sec-h rv"><div><h2>Every Tool, A To Z</h2><p class="mute">Filter by category or type a few letters to find any of the {len(TOOLS)} tools.</p></div></div>
<div class="dir rv"><div class="dir-tabs" role="group" aria-label="Filter by category">{tabs}</div><input class="dir-filter" type="search" placeholder="Filter Tools" aria-label="Filter tools"><div class="dir-list">{dirl}</div></div></section>
</div></main>''' + footer(root)
    ld = [{"@context": "https://schema.org", "@type": "WebSite", "name": "NEXORA Tools", "alternateName": "NEXORA Free Online Tools", "url": SITE + '/', "inLanguage": "en", "publisher": {"@id": SITE + "/#org"}, "potentialAction": {"@type": "SearchAction", "target": {"@type": "EntryPoint", "urlTemplate": SITE + "/?q={q}"}, "query-input": "required name=q"}},
          {"@context": "https://schema.org", "@type": "Organization", "@id": SITE + "/#org", "name": "NEXORA LLC", "url": "https://www.nexorallc.co", "logo": SITE + "/assets/icon-512.png", "sameAs": ["https://www.linkedin.com/company/nexorallc-official", "https://www.instagram.com/nexorallcofficial", "https://github.com/maxroorr"]},
          {"@context": "https://schema.org", "@type": "ItemList", "name": "Most Popular Free Tools", "itemListElement": [{"@type": "ListItem", "position": i + 1, "url": f"{SITE}/{t['slug']}/", "name": t['name']} for i, t in enumerate(sorted(TOOLS, key=lambda x: -x.get('pop', 0))[:20])]}]
    return head(f'NEXORA Tools – {len(TOOLS)}+ Free Online Tools, No Sign-Up', f'{len(TOOLS)}+ free online tools in one place: AI tools, PDF converter, image editor, calculators, unit converters, video and SEO tools. Fast, private, no sign-up.', '', root, f'<script type="application/ld+json">{json.dumps(ld)}</script>') + body(root, inner) + '</body></html>'

def side_nav(root, active):
    out = ''
    for gid, label, gdesc, gc in GROUPS:
        out += f'<p class="sn-g">{e(label)}</p>' + ''.join(f'<a href="{root}{k}/" data-c="{k}"{" aria-current=page" if k == active else ""}>{ic(k)}<span>{e(CATS[k][1])}</span><small>{sum(1 for t in TOOLS if t["cat"] == k)}</small></a>' for k in gc)
    return f'<aside class="sn" aria-label="All categories"><div class="sn-in">{out}</div></aside>'

def cat_page(k):
    root = '../'; v = CATS[k]; ts = sorted([t for t in TOOLS if t['cat'] == k], key=lambda t: -t.get('pop', 0))
    g = GROUP_OF[k]
    paras, cfaq = CAT_SEO.get(k, ([v[2]], []))
    cseo = f'<section class="guide cseo" data-c="{k}"><article><h2>About Our Free {e(v[0])}</h2>' + ''.join(f'<p>{e(p)}</p>' for p in paras) + f'<h2>Most Popular {e(v[1])} Tools</h2><ul class="cpop">' + ''.join(f'<li><a href="{root}{t["slug"]}/">{e(t["name"])}</a> — {e(t["desc"])}</li>' for t in ts[:8]) + '</ul>' + (('<h2>Frequently Asked Questions</h2>' + ''.join(f'<details class="faq"><summary>{e(q)}</summary><p>{e(a)}</p></details>' for q, a in cfaq)) if cfaq else '') + '</article></section>'
    cld = [{"@context": "https://schema.org", "@type": "CollectionPage", "name": v[0], "url": f"{SITE}/{k}/", "description": v[2], "mainEntity": {"@type": "ItemList", "numberOfItems": len(ts), "itemListElement": [{"@type": "ListItem", "position": i + 1, "url": f"{SITE}/{t['slug']}/", "name": t['name']} for i, t in enumerate(ts)]}},
           {"@context": "https://schema.org", "@type": "BreadcrumbList", "itemListElement": [{"@type": "ListItem", "position": 1, "name": "NEXORA Tools", "item": SITE + '/'}, {"@type": "ListItem", "position": 2, "name": v[0], "item": f"{SITE}/{k}/"}]}]
    if cfaq: cld.append({"@context": "https://schema.org", "@type": "FAQPage", "mainEntity": [{"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a in cfaq]})
    sibs = ''.join(f'<a class="chip" href="{root}{c}/" data-c="{c}"{" aria-current=page" if c == k else ""}><i style="background:var(--g1-{c})"></i>{e(CATS[c][1])}</a>' for c in g[3])
    inner = header(root, k) + f'''<main class="wrap"><nav class="crumb" aria-label="Breadcrumb"><a href="{root}">Home</a><span>/</span><a href="{root}#g-{g[0]}">{e(g[1])}</a><span>/</span><span>{e(v[0])}</span></nav>
<div class="cl">{side_nav(root, k)}<div class="cl-main">
<div class="chero3" data-c="{k}">{ic(k, "xl")}<div><h1>{e(v[0])}</h1><p>{e(v[2])} All free, no sign-up, and everything runs in your browser.</p><div class="row" style="margin-top:12px"><span class="pill"><b>{len(ts)}</b>Free Tools</span></div></div></div>
<div class="cbar"><div class="chips sibs">{sibs}</div><div class="cf"><input class="inp" type="search" id="cfil" placeholder="Filter {len(ts)} {e(v[1])} tools" aria-label="Filter tools"><select class="inp" id="csort" aria-label="Sort tools"><option value="pop">Most Popular</option><option value="az">A To Z</option></select></div></div>
<div class="grid" id="cgrid">{"".join(card(t, root, i, i < 3) for i, t in enumerate(ts))}</div><p class="mute" id="cnone" hidden>No tools match that filter. Try another word, or <a href="#" data-x-request>request this tool</a>.</p>{ad()}{cseo}</div></div></main>''' + footer(root)
    js = "<script>(()=>{const g=document.getElementById('cgrid'),f=document.getElementById('cfil'),so=document.getElementById('csort'),orig=[...g.children];const run=()=>{const q=f.value.trim().toLowerCase();let L=orig.slice();if(so.value==='az')L.sort((a,b)=>a.querySelector('b').textContent.localeCompare(b.querySelector('b').textContent));let n=0;L.forEach(c=>{const ok=!q||c.textContent.toLowerCase().includes(q);c.hidden=!ok;n+=ok;g.append(c)});document.querySelectorAll('#cmore li').forEach(c=>{const ok=!q||c.textContent.toLowerCase().includes(q);c.hidden=!ok;n+=ok});document.getElementById('cnone').hidden=!!n};f.oninput=run;so.onchange=run})()</script>"
    return head(f'{len(ts)} Free {v[0]} Online | NEXORA Tools', f'{len(ts)} free {v[0].lower()}: {v[2]}', k + '/', root, f'<script type="application/ld+json">{json.dumps(cld)}</script>') + body(root, inner) + js + '</body></html>'

PAGES = {
 'about': ('About NEXORA Tools', 'What NEXORA Tools is and who makes it.', [('Free Tools For Everyday Life', 'NEXORA Tools is a free collection of calculators, converters and utilities for school, work, money, health and home. Every tool opens instantly, works on phones and computers, and needs no account.'), ('Private By Design', 'Our tools run inside your browser. Text you type, numbers you enter and files you choose — images, PDFs, documents — are processed on your own device and are never uploaded to our servers.'), ('Who Makes It', 'NEXORA Tools is built and maintained by NEXORA LLC, a small software studio that builds websites, apps and business software. We add new tools every week based on what people search for.'), ('Accuracy', 'We test every tool, but results are for general information. For medical, legal, tax or financial decisions, please confirm with a qualified professional.')]),
 'privacy': ('Privacy Policy', 'How NEXORA Tools handles your data.', [('Summary', 'You never need an account to use a tool, and we do not collect what you type into our tools. Files you open in our image, PDF and text tools are processed in your browser and never leave your device.'), ('Information Stored On Your Device', 'To make the site easier to use, your browser stores your favourite tools, recently used tools and the last values you typed into a tool (local storage). You can clear this at any time by clearing your browser data. It is never sent to us.'), ('Optional Accounts', 'You can create a free account to keep your workspace of saved tools on every device and to write reviews. If you do, we store your name, your email address, a salted hash of your password (never the password itself), the list of tools in your workspace, the reviews you write and the country you signed up from. We use this only to run those features and we do not sell it. You can change your name or password, delete any review, or delete the whole account with everything attached to it at any time from the Account page.'), ('Reviews', 'Reviews you post are public and are shown with your name and country flag. Please do not put personal information in a review. We may hide reviews that are abusive, misleading or spam.'), ('Advertising', 'We show ads from our advertising partner Adsterra to keep the tools free. Adsterra and its advertisers may use cookies or similar technologies to show and measure ads. You can block or delete cookies in your browser settings at any time. The Adsterra privacy policy is at https://adsterra.com/privacy-policy/.'), ('Analytics And Logs', 'Our hosting provider may keep standard server logs (such as IP address, browser type and pages visited) for security and to keep the site running. We do not sell personal data.'), ('Children', 'Our tools are general-audience utilities and are not directed at children under 13.'), ('Contact', 'Questions about this policy: support@nexorallc.co.')]),
 'terms': ('Terms Of Use', 'The rules for using NEXORA Tools.', [('Use Of The Tools', 'You may use NEXORA Tools for free for personal and commercial work. Please do not attempt to disrupt the site or use it for anything unlawful.'), ('No Warranty', 'The tools are provided as they are. We work hard to keep them accurate, but we do not guarantee that every result is correct for your situation. Check important results independently, especially for health, legal, tax and financial matters.'), ('Your Files', 'Files you process stay on your device. You are responsible for having the right to use any file you open with our tools.'), ('Changes', 'We may update these terms and the tools at any time. Continued use means you accept the current version.'), ('Contact', 'support@nexorallc.co')]),
 'contact': ('Contact Us', 'Get in touch with the NEXORA Tools team.', [('Email', 'For feedback, bug reports or a tool you would like us to build, email support@nexorallc.co. We usually reply within two working days.'), ('Business', 'Need a custom calculator, website or app for your business? NEXORA LLC builds them. Visit https://www.nexorallc.co.')]),
}
def info_page(slug):
    root = '../'; title, desc, secs = PAGES[slug]
    inner = header(root) + f'<main class="wrap"><div class="prose-page"><h1>{e(title)}</h1><p class="mute" style="margin-top:8px">Last updated {datetime.date.today():%d %B %Y}</p>' + ''.join(f'<h2>{e(h)}</h2><p>{e(p)}</p>' for h, p in secs) + '</div></main>' + footer(root)
    return head(f'{title} | NEXORA Tools', desc, slug + '/', root) + body(root, inner) + '</body></html>'

SW = """// NEXORA Tools service worker: works offline for pages and tools you have opened before.
const C = 'nt-__VER__';
self.addEventListener('install', e => { e.waitUntil(caches.open(C).then(c => c.addAll(['/', '/assets/nt.css?v=__VER__', '/assets/nt.js?v=__VER__', '/assets/nt-x.js?v=__VER__', '/assets/nt-u.js?v=__VER__', '/assets/icons.svg?v=__VER__', '/assets/nexora-logo.png', '/search.json'])).then(() => self.skipWaiting())); });
self.addEventListener('activate', e => { e.waitUntil(caches.keys().then(k => Promise.all(k.filter(x => x !== C).map(x => caches.delete(x)))).then(() => self.clients.claim())); });
self.addEventListener('fetch', e => {
  const r = e.request, u = new URL(r.url);
  if (r.method !== 'GET' || u.origin !== location.origin) return;
  if (r.mode === 'navigate' || u.pathname.endsWith('.json')) {
    e.respondWith(fetch(r).then(res => { const cp = res.clone(); caches.open(C).then(c => c.put(r, cp)); return res; }).catch(() => caches.match(r).then(m => m || caches.match('/'))));
    return;
  }
  if (u.pathname.startsWith('/assets/')) {
    e.respondWith(caches.match(r).then(m => m || fetch(r).then(res => { if (res.ok && !u.pathname.includes('/lib/opencv') && !u.pathname.includes('ffmpeg')) { const cp = res.clone(); caches.open(C).then(c => c.put(r, cp)); } return res; })));
  }
});
"""

# ======================= v5 theme: workspace shell (sidebar + boxes), five colours =======================
EMO = {'pdf': '<svg class=i><use href=/assets/icons.svg#pdf /></svg>', 'image': '<svg class=i><use href=/assets/icons.svg#image /></svg>', 'calc': '<svg class=i><use href=/assets/icons.svg#calc /></svg>', 'finance': '<svg class=i><use href=/assets/icons.svg#finance /></svg>', 'units': '<svg class=i><use href=/assets/icons.svg#units /></svg>', 'text': '<svg class=i><use href=/assets/icons.svg#text /></svg>', 'media': '<svg class=i><use href=/assets/icons.svg#media /></svg>', 'dev': '<svg class=i><use href=/assets/icons.svg#dev /></svg>', 'health': '<svg class=i><use href=/assets/icons.svg#health /></svg>', 'date': '<svg class=i><use href=/assets/icons.svg#date /></svg>', 'business': '<svg class=i><use href=/assets/icons.svg#business /></svg>', 'career': '<svg class=i><use href=/assets/icons.svg#career /></svg>', 'edu': '<svg class=i><use href=/assets/icons.svg#edu /></svg>', 'gen': '<svg class=i><use href=/assets/icons.svg#gen /></svg>', 'seo': '<svg class=i><use href=/assets/icons.svg#seo /></svg>',
       'youtube': '<svg class=i><use href=/assets/icons.svg#youtube /></svg>', 'social': '<svg class=i><use href=/assets/icons.svg#social /></svg>', 'build': '<svg class=i><use href=/assets/icons.svg#build /></svg>', 'office': '<svg class=i><use href=/assets/icons.svg#office /></svg>', 'pro': '<svg class=i><use href=/assets/icons.svg#star /></svg>', 'net': '<svg class=i><use href=/assets/icons.svg#net /></svg>', 'life': '<svg class=i><use href=/assets/icons.svg#life /></svg>', 'games': '<svg class=i><use href=/assets/icons.svg#games /></svg>', 'pk': '<svg class=i><use href=/assets/icons.svg#pk /></svg>'}
EMO.update({k: f'<svg class=i><use href=/assets/icons.svg#{k} /></svg>' for k in ('isp', 'cctv')})
HOME_ORDER = ['pdf', 'image', 'calc', 'finance', 'units', 'text', 'media', 'dev', 'isp', 'cctv', 'health', 'date', 'business', 'career', 'edu', 'gen', 'seo', 'youtube', 'social', 'build', 'office', 'pro', 'net', 'life', 'games', 'pk']
CORD = [c for c in HOME_ORDER if c in CATS] + [c for c in CATS if c not in HOME_ORDER]
def ic(cat, cls=''):
    return f'<i class="em {cls}{" c2" if CORD.index(cat) % 2 else ""}" aria-hidden="true">{EMO.get(cat, "<svg class=i><use href=/assets/icons.svg#gen /></svg>")}</i>'
def _n(k): return sum(1 for t in TOOLS if t['cat'] == k)

_head_old = head
SPEC = '<script type="speculationrules">{"prefetch":[{"where":{"and":[{"href_matches":"/*"},{"not":{"href_matches":"/assets/*"}}]},"eagerness":"moderate"}]}</script>'
def head(title, desc, path, root, extra='', noindex=False):
    h = _head_old(title, desc, path, root, extra, noindex)
    h = re.sub(r'<link rel="preconnect" href="https://fonts\.googleapis\.com">.*?onload="this\.media=\'all\'">\n?', '', h, flags=re.S)
    h = h.replace("||(matchMedia('(prefers-color-scheme: dark)').matches?'dark':'light')", "||'light'").replace('content="#F6F7FB"', 'content="#FFFFFF"')
    return h.replace('</head>', SPEC + '</head>')

def header(root, active=None):
    if active and active != 'home' and not active.endswith('/'): active += '/'
    L = lambda u, em, l, x='': f'<a class="sb-l" href="{root}{u}"{" aria-current=page" if active == (u or "home") else ""}><i class="em s">{em}</i><span>{l}</span>{x}</a>'
    cats = ''.join(L(k + '/', EMO.get(k, '<svg class=i><use href=/assets/icons.svg#gen /></svg>'), e(CATS[k][1]), f'<small>{_n(k)}</small>') for k in CORD)
    return f'''<aside class="sb" id="sb" aria-label="Site navigation"><a class="brand" href="{root}" aria-label="NEXORA Tools home">{LOGO.format(r=root)}<span>NEXORA <em>Tools</em></span></a>
{L('', '<svg class=i><use href=/assets/icons.svg#home /></svg>', 'Home')}{L('all/', '<svg class=i><use href=/assets/icons.svg#grid /></svg>', 'All Tools', f'<small>{len(TOOLS):,}</small>')}{L('new/', '<svg class=i><use href=/assets/icons.svg#new /></svg>', 'Newly Added')}{L('workspace/', '<svg class=i><use href=/assets/icons.svg#board /></svg>', 'My Workspace')}{L('kits/', '<svg class=i><use href=/assets/icons.svg#kits /></svg>', 'Toolkits')}{L('blog/', '<svg class=i><use href=/assets/icons.svg#news /></svg>', 'Blog')}<button class="sb-l" type="button" id="lucky"><i class="em s"><svg class=i><use href=/assets/icons.svg#dice /></svg></i><span>Surprise Me</span></button>
<div id="sb-recent" hidden><p class="sb-h">Recently Used</p><div id="sb-recent-l"></div></div>
<p class="sb-h">Categories</p>{cats}</aside><div class="scrim" id="scrim"></div>
<div class="pg"><header class="hd"><div class="hd-top"><button class="burger" type="button" aria-label="Open menu" aria-expanded="false" aria-controls="sb"><i></i><i></i><i></i></button><a class="brand" href="{root}" aria-label="NEXORA Tools home">{LOGO.format(r=root)}</a>
<div class="sbox" role="search">{ICON_SEARCH}<input type="search" placeholder="Search {len(TOOLS):,} free tools" aria-label="Search tools" autocomplete="off"><kbd>/</kbd><div class="sres" role="listbox"></div></div><a class="acct" id="acct" href="{root}account/"><svg class=i><use href=/assets/icons.svg#user /></svg><span class="al">Sign In</span></a></div></header>'''

def footer(root):
    cols = ''.join(f'<div><h3>{e(label)}</h3><ul>' + ''.join(f'<li><a href="{root}{k}/">{e(CATS[k][1])}</a></li>' for k in gc) + '</ul></div>' for gid, label, gdesc, gc in GROUPS)
    return f'''<footer class="ft"><div class="wrap"><p class="live-box ft-live" hidden><span class="dot"></span><b data-live="online">1</b> people using NEXORA Tools right now · <b data-live="total">0</b> visits so far</p><div class="cols">{cols}<div><h3>NEXORA Tools</h3><ul><li><a href="{root}all/">All Tools A–Z</a></li><li><a href="{root}new/">Newly Added</a></li><li><a href="{root}kits/">Toolkits</a></li><li><a href="{root}isp-cctv-tools/">ISP, Fiber And CCTV Tools</a></li><li><a href="{root}workspace/">My Workspace</a></li><li><a href="{root}account/">Sign In</a></li><li><a href="{root}blog/">Blog</a></li><li><a href="{root}about/">About</a></li><li><a href="{root}contact/">Contact</a></li><li><a href="{root}privacy/">Privacy Policy</a></li><li><a href="{root}terms/">Terms Of Use</a></li><li><a href="#" data-x-request>Request A Tool</a></li></ul></div></div>
<div class="bar"><span>© {datetime.date.today().year} NEXORA Tools. Free tools, no sign-up, your files never leave your device.</span><span>Made by <a href="https://www.linkedin.com/company/nexorallc-official" rel="noopener">NEXORA LLC</a></span></div></div></footer><button id="top" type="button" aria-label="Back to top">↑</button></div>'''

import ticons as _ti
def tile(t, root, hot=False):
    return f'<a class="tl" href="{root}{t["slug"]}/" title="{e(t["desc"])}"><i class="em{" c2" if CORD.index(t["cat"]) % 2 else ""}{" hot" if hot else ""}" aria-hidden="true"><svg class=i><use href=/assets/icons.svg#{_ti.icon_of(t["slug"], t["cat"])} /></svg></i><b>{e(t["name"])}</b></a>'
def card(t, root, i=0, hot=False): return tile(t, root, hot)
def new_card(t, root, i=0): return tile(t, root)
def panel(n, title, href, count, tiles, more='', wide=False):
    return f'<div class="pn{" w" if wide else ""}"><div class="pn-h"><span class="pn-n">{n:02d}</span>' + (f'<a href="{href}">{e(title)}</a>' if href else f'<b>{e(title)}</b>') + f'<small>{count}</small></div><div class="tls">{tiles}</div>' + (f'<a class="pn-m" href="{href}">{e(more)}</a>' if more else '') + '</div>'

# ---------------- blog ----------------
import blog as _blog
BLOG = _blog.make(TOOLS, BY, CATS, e)
POST_OF = {p['tool']: p for p in BLOG if p.get('tool')}
TAGS = []
for _p in BLOG:
    if _p['tag'] not in TAGS: TAGS.append(_p['tag'])
TAG_EMO = {'Explained': '<svg class=i><use href=/assets/icons.svg#bulb /></svg>', 'Best Tools': '<svg class=i><use href=/assets/icons.svg#trophy /></svg>', 'PDF & Documents': '<svg class=i><use href=/assets/icons.svg#pdf /></svg>', 'Images': '<svg class=i><use href=/assets/icons.svg#image /></svg>', 'Maths & Study': '<svg class=i><use href=/assets/icons.svg#calc /></svg>', 'Money': '<svg class=i><use href=/assets/icons.svg#finance /></svg>', 'Health & Fitness': '<svg class=i><use href=/assets/icons.svg#health /></svg>', 'Everyday': '<svg class=i><use href=/assets/icons.svg#life /></svg>', 'Writing & Text': '<svg class=i><use href=/assets/icons.svg#text /></svg>', 'Developers': '<svg class=i><use href=/assets/icons.svg#dev /></svg>', 'Video & Social': '<svg class=i><use href=/assets/icons.svg#media /></svg>', 'Work & Business': '<svg class=i><use href=/assets/icons.svg#business /></svg>', 'Home & Building': '<svg class=i><use href=/assets/icons.svg#build /></svg>', 'Converters': '<svg class=i><use href=/assets/icons.svg#units /></svg>'}
def tslug(tg): return re.sub(r'[^a-z0-9]+', '-', tg.lower()).strip('-')
def pemo(p): return EMO.get(p.get('cat'), TAG_EMO.get(p['tag'], '<svg class=i><use href=/assets/icons.svg#news /></svg>'))
def post_card(p, root, row=False):
    return f'<a class="post{" row" if row else ""}" href="{root}blog/{p["slug"]}/"><span class="cv c{TAGS.index(p["tag"]) % 3 + 1}">{pemo(p)}</span><span class="bd">' + ('' if row else f'<small>{e(p["tag"])}</small>') + f'<b>{e(p["title"])}</b>' + ('' if row else f'<span class="ds">{e(p["desc"])}</span>') + '</span></a>'
def _crumbs(items): return {"@context": "https://schema.org", "@type": "BreadcrumbList", "itemListElement": [{"@type": "ListItem", "position": i + 1, "name": n, "item": u} for i, (n, u) in enumerate(items)]}
def _ldj(ld): return ''.join(f'<script type="application/ld+json">{json.dumps(x, separators=(",", ":"))}</script>' for x in ld)
TORDER = ['PDF & Documents', 'Images', 'Video & Social', 'Writing & Text', 'Money', 'Maths & Study', 'Health & Fitness', 'Work & Business', 'Developers', 'Home & Building', 'Everyday', 'Converters']
def _tposts(tg): return [p for p in BLOG if p['tag'] == tg]
def blog_index():
    root = '../'
    ex = [p for p in BLOG if p['tag'] == 'Explained']; best = [p for p in BLOG if p['tag'] == 'Best Tools']
    topics = [t for t in TORDER if t in TAGS] + [t for t in TAGS if t not in TORDER and t not in ('Explained', 'Best Tools')]
    boxes = ''.join(f'<div class="catb tbox"><a class="catb-h" href="topic/{tslug(tg)}/"><i class="em{" c2" if i % 2 else ""}">{TAG_EMO.get(tg, "")}</i><span><b>{e(tg)}</b><small>{len(_tposts(tg)):,} guides</small></span></a><ul>' + ''.join(f'<li><a href="{p["slug"]}/">{e(p["title"])}</a></li>' for p in _tposts(tg)[:5]) + f'</ul><a class="all" href="topic/{tslug(tg)}/">See All {len(_tposts(tg)):,} Guides</a></div>' for i, tg in enumerate(topics))
    ld = [{"@context": "https://schema.org", "@type": "Blog", "name": "NEXORA Tools Blog", "url": f"{SITE}/blog/", "blogPost": [{"@type": "BlogPosting", "headline": p['title'], "url": f"{SITE}/blog/{p['slug']}/"} for p in (ex + best)[:50]]}, _crumbs([("NEXORA Tools", SITE + '/'), ("Blog", f"{SITE}/blog/")])]
    inner = header(root, 'blog/') + f'''<main class="wrap">{ad()}<nav class="crumb" aria-label="Breadcrumb"><a href="{root}">Home</a><span>/</span><span>Blog</span></nav><div class="phead"><i class="em l">{TAG_EMO["Explained"]}</i><div><h1>NEXORA Tools Blog</h1><p>{len(BLOG):,} practical guides, sorted by topic: a how-to for every tool on the site, plus plain-English explainers of the ideas behind the numbers.</p></div></div>
<section class="sec" style="padding-top:6px"><div class="sec-h"><div><h2>Start Here</h2><p class="mute">Plain-English explainers of the ideas people ask about most.</p></div><a class="more" href="topic/explained/">See All {len(ex)} Explainers</a></div><div class="feat">{"".join(post_card(p, root) for p in ex[:6])}</div></section>
<section class="sec"><div class="sec-h"><div><h2>Browse Guides By Topic</h2><p class="mute">{len(topics)} topics. Open one to see every guide in it, grouped and searchable.</p></div></div><div class="cats">{boxes}</div></section>
{ad()}
<section class="sec"><div class="sec-h"><div><h2>Best Free Tools, Ranked</h2><p class="mute">The most used tools in each category, with what each one does.</p></div><a class="more" href="topic/best-tools/">See All {len(best)} Lists</a></div><div class="posts">{"".join(post_card(p, root, True) for p in best[:12])}</div></section>
<section class="sec"><div class="sec-h"><div><h2>Most Read How-To Guides</h2><p class="mute">Step-by-step guides for the jobs people do every day.</p></div></div><div class="posts">{"".join(post_card(p, root, True) for p in [p for p in BLOG if p.get("hand") and p.get("tool")][:18])}</div></section>{ad()}</main>''' + footer(root)
    return head('Blog – How-To Guides For Free Online Tools | NEXORA Tools', f'{len(BLOG):,} practical how-to guides sorted by topic: PDF, images, calculators, unit conversion, money, health, text and developer tools explained in plain English.', 'blog/', root, _ldj(ld)) + body(root, inner) + '</body></html>'
def blog_topic(tg):
    root = '../../../'; ps = _tposts(tg)
    top = ''.join(post_card(p, root) for p in ps[:6])
    cats = []
    for p in ps:
        c = p.get('cat')
        if c and c not in cats: cats.append(c)
    key = lambda p: (BY[p['tool']]['name'] if p.get('tool') in BY else p['title'])
    groups = {}
    if len(cats) > 1 and tg != 'Best Tools':
        for p in ps: groups.setdefault(CATS[p['cat']][0] if p.get('cat') in CATS else 'More', []).append(p)
    elif len(ps) > 40:
        for p in sorted(ps, key=lambda p: key(p).lower()):
            ch = key(p)[0].upper(); groups.setdefault(ch if ch.isalpha() else '0–9', []).append(p)
    else: groups = {'All Guides': ps}
    jump = ''.join(f'<a class="chip" href="#g{i}">{e(g)}</a>' for i, g in enumerate(groups)) if len(groups) > 1 else ''
    secs = ''.join(f'<section class="grp" id="g{i}"><h2>{e(g)}<small>{len(L)} guides</small></h2><ul class="links2">' + ''.join(f'<li><a href="{root}blog/{p["slug"]}/">{e(p["title"])}</a></li>' for p in L) + '</ul></section>' for i, (g, L) in enumerate(groups.items()))
    u = f"{SITE}/blog/topic/{tslug(tg)}/"
    ld = [{"@context": "https://schema.org", "@type": "CollectionPage", "name": f"{tg} Guides", "url": u}, _crumbs([("NEXORA Tools", SITE + '/'), ("Blog", f"{SITE}/blog/"), (tg, u)])]
    others = ''.join(f'<a class="chip" href="{root}blog/topic/{tslug(t2)}/"><i>{TAG_EMO.get(t2, "")}</i>{e(t2)}</a>' for t2 in TAGS if t2 != tg)
    inner = header(root, 'blog/') + f'''<main class="wrap">{ad()}<nav class="crumb" aria-label="Breadcrumb"><a href="{root}">Home</a><span>/</span><a href="{root}blog/">Blog</a><span>/</span><span>{e(tg)}</span></nav><div class="phead"><i class="em l">{TAG_EMO.get(tg, "")}</i><div><h1>{e(tg)} Guides</h1><p>{len(ps):,} step-by-step guides in this topic. Each one links to a free tool that does the job in your browser.</p></div></div>
<div class="sec-h" style="margin-top:6px"><h2>Popular In This Topic</h2></div><div class="feat">{top}</div>{ad()}
<section class="sec"><div class="sec-h"><div><h2>All {e(tg)} Guides</h2></div></div><div class="cbar"><input class="inp" type="search" id="tfil" placeholder="Filter {len(ps):,} guides" aria-label="Filter guides"></div><div class="chips">{jump}</div>{secs}<p class="empty" id="tnone" hidden style="margin-top:16px">No guides match that filter.</p></section>
<section class="sec"><h2>Other Topics</h2><div class="chips" style="margin-top:12px">{others}</div></section></main>''' + footer(root)
    js = "<script>(()=>{const f=document.getElementById('tfil'),G=[...document.querySelectorAll('.grp')];f.oninput=()=>{const q=f.value.trim().toLowerCase();let n=0;G.forEach(g=>{let k=0;g.querySelectorAll('li').forEach(li=>{const ok=!q||li.textContent.toLowerCase().includes(q);li.hidden=!ok;k+=ok});g.hidden=!k;n+=k});document.getElementById('tnone').hidden=!!n}})()</script>"
    return head(f'{tg} Guides – {len(ps):,} How-To Articles | NEXORA Tools', f'{len(ps):,} free step-by-step {tg.lower()} guides from NEXORA Tools, each with a free online tool that does the job in your browser.', f'blog/topic/{tslug(tg)}/', root, _ldj(ld)) + body(root, inner) + js + '</body></html>'
def blog_post(p):
    root = '../../'; u = f"{SITE}/blog/{p['slug']}/"
    rel = [x for x in BLOG if x['tag'] == p['tag'] and x is not p and x.get('cat') == p.get('cat')][:4] or [x for x in BLOG if x['tag'] == p['tag'] and x is not p][:4]
    tools = [BY[s] for s in p.get('tools', []) if s in BY][:5]
    ld = [{"@context": "https://schema.org", "@type": "BlogPosting", "headline": p['title'], "description": p['desc'], "url": u, "mainEntityOfPage": u, "datePublished": p['date'], "dateModified": p['date'], "inLanguage": "en", "author": {"@type": "Organization", "name": "NEXORA Tools", "url": SITE + '/'}, "publisher": {"@type": "Organization", "name": "NEXORA LLC", "logo": {"@type": "ImageObject", "url": SITE + "/assets/icon-512.png"}}, "image": SITE + "/assets/og.png"},
          _crumbs([("NEXORA Tools", SITE + '/'), ("Blog", f"{SITE}/blog/"), (p['tag'], f"{SITE}/blog/topic/{tslug(p['tag'])}/"), (p['title'], u)])]
    if p.get('faq'): ld.append({"@context": "https://schema.org", "@type": "FAQPage", "mainEntity": [{"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a in p['faq']]})
    d = datetime.date.fromisoformat(p['date'])
    hs = []
    def _h(m):
        hs.append(m.group(1)); return f'<h2 id="s{len(hs)}">{m.group(1)}</h2>'
    body_html = re.sub(r'<h2>(.*?)</h2>', _h, p['html'])
    toc = '<nav class="toc" aria-label="Contents"><b>On This Page</b><ol>' + ''.join(f'<li><a href="#s{i + 1}">{h}</a></li>' for i, h in enumerate(hs)) + '</ol></nav>' if len(hs) > 2 else ''
    k = body_html.find('<h2 id="s1">')
    if k > 0: body_html = body_html[:k] + toc + body_html[k:]
    k3 = body_html.find('<h2 id="s4">')
    if k3 > 0: body_html = body_html[:k3] + ad() + body_html[k3:]
    share = f'<div class="shr"><b class="small">Share This Guide:</b><button class="chip" type="button" data-share="copy"><svg class=i><use href=/assets/icons.svg#link /></svg> Copy Link</button><a class="chip" target="_blank" rel="noopener" href="https://wa.me/?text={quote(p["title"] + " " + u)}">WhatsApp</a><a class="chip" target="_blank" rel="noopener" href="https://twitter.com/intent/tweet?text={quote(p["title"])}&url={quote(u)}">X</a><a class="chip" target="_blank" rel="noopener" href="https://www.linkedin.com/sharing/share-offsite/?url={quote(u)}">LinkedIn</a><a class="chip" target="_blank" rel="noopener" href="https://www.facebook.com/sharer/sharer.php?u={quote(u)}">Facebook</a></div>'
    side = ('<h3>Tools In This Guide</h3>' + ''.join(card(t, root) for t in tools) if tools else '') + ad('box') + ('<h3 style="margin-top:10px">Related Guides</h3>' + ''.join(post_card(x, root) for x in rel) if rel else '')
    words = len(re.sub(r"<[^>]+>", " ", p["html"]).split())
    inner = header(root, 'blog/') + f'''<div id="rp"></div><main class="wrap">{ad()}<nav class="crumb" aria-label="Breadcrumb"><a href="{root}">Home</a><span>/</span><a href="{root}blog/">Blog</a><span>/</span><a href="{root}blog/topic/{tslug(p["tag"])}/">{e(p["tag"])}</a></nav>
<div class="guide" style="padding-top:8px"><article class="art"><div class="cover">{pemo(p)}</div><h1>{e(p["title"])}</h1><p class="meta">{e(p["tag"])} · Updated {d.day} {d:%B %Y} · {max(1, round(words / 200))} min read</p>{body_html}{share}{NATIVE}{ad()}</article><aside class="side">{side}</aside></div></main>''' + footer(root)
    doc = head(p['title'] + ' | NEXORA Tools', p['desc'], f"blog/{p['slug']}/", root, _ldj(ld)) + body(root, inner) + '</body></html>'
    return doc.replace('<meta property="og:type" content="website">', '<meta property="og:type" content="article">')
from urllib.parse import quote

# ---------------- toolkits (curated sets) ----------------
KITS = [
 ('student', '<svg class=i><use href=/assets/icons.svg#edu /></svg>', 'Student Toolkit', 'Everything for assignments, revision and exams in one place.', ['word-counter', 'citation-generator', 'gpa-calculator', 'grade-calculator', 'percentage-calculator', 'scientific-calculator', 'flashcard-maker', 'study-plan-generator', 'pomodoro-timer', 'grammar-checker', 'text-summarizer', 'merge-pdf', 'compress-pdf', 'assignment-cover-page-maker', 'graphing-calculator', 'periodic-table']),
 ('freelancer', '<svg class=i><use href=/assets/icons.svg#business /></svg>', 'Freelancer Toolkit', 'Quote, invoice, track time and get paid without paying for software.', ['invoice-generator', 'quotation-generator', 'freelance-rate-calculator', 'receipt-maker', 'time-card-calculator', 'currency-converter', 'sign-pdf', 'business-card-maker', 'email-signature-generator', 'expense-tracker', 'profit-margin-calculator', 'meeting-planner', 'word-to-pdf', 'logo-maker']),
 ('job-seeker', '<svg class=i><use href=/assets/icons.svg#career /></svg>', 'Job Seeker Toolkit', 'From the first resume draft to the salary conversation.', ['resume-builder', 'ats-resume-checker', 'cover-letter-generator', 'resume-bullet-improver', 'linkedin-headline-generator', 'mock-interview-practice', 'aptitude-test-practice', 'job-application-tracker', 'salary-negotiation-email-generator', 'take-home-salary-calculator', 'salary-to-hourly-calculator', 'typing-speed-test', 'passport-photo-maker', 'compress-pdf']),
 ('creator', '<svg class=i><use href=/assets/icons.svg#media /></svg>', 'Content Creator Toolkit', 'Plan, make and publish videos and posts faster.', ['youtube-title-analyzer', 'youtube-tag-generator', 'youtube-thumbnail-maker', 'youtube-description-generator', 'instagram-caption-generator', 'hashtag-counter-analyzer', 'content-calendar-planner', 'trim-video', 'compress-video', 'video-to-gif', 'teleprompter', 'screen-webcam-recorder', 'social-media-image-resizer', 'reel-cover-maker', 'youtube-money-calculator']),
 ('developer', '<svg class=i><use href=/assets/icons.svg#dev /></svg>', 'Developer Toolkit', 'The small utilities you reach for every day, with nothing sent to a server.', ['json-formatter', 'regex-tester', 'base64-encode-decode', 'url-encode-decode', 'jwt-decoder', 'hash-generator', 'uuid-generator', 'unix-timestamp-converter', 'cron-expression-builder', 'sql-formatter', 'code-playground', 'color-converter', 'css-gradient-generator', 'text-diff-checker', 'api-tester', 'subnet-calculator']),
 ('small-business', '<svg class=i><use href=/assets/icons.svg#office /></svg>', 'Small Business Toolkit', 'Paperwork, pricing and planning for shops and startups.', ['invoice-generator', 'receipt-maker', 'quotation-generator', 'purchase-order-generator', 'salary-slip-generator', 'profit-and-loss-statement', 'break-even-calculator', 'markup-calculator', 'vat-calculator', 'price-tag-label-maker', 'qr-code-generator', 'barcode-generator', 'business-card-maker', 'letterhead-maker', 'cash-flow-forecast', 'swot-analysis-maker']),
 ('home-and-diy', '<svg class=i><use href=/assets/icons.svg#build /></svg>', 'Home And DIY Toolkit', 'Measure, estimate and order the right amount for any home project.', ['paint-calculator', 'tile-calculator', 'flooring-calculator', 'concrete-calculator', 'brick-calculator', 'wallpaper-calculator', 'room-area-calculator', 'stair-calculator', 'fence-calculator', 'electricity-bill-calculator', 'appliance-energy-cost-calculator', 'solar-system-size-calculator', 'on-screen-ruler', 'length-converter']),
 ('health-and-fitness', '<svg class=i><use href=/assets/icons.svg#health /></svg>', 'Health And Fitness Toolkit', 'Track the numbers behind weight, food, sleep and training.', ['bmi-calculator', 'calorie-calculator', 'tdee-calculator', 'macro-calculator', 'body-fat-calculator', 'water-intake-calculator', 'sleep-calculator', 'heart-rate-zone-calculator', 'pace-calculator', 'one-rep-max-calculator', 'protein-intake-calculator', 'ideal-weight-calculator', 'interval-timer', 'habit-tracker']),
 ('money', '<svg class=i><use href=/assets/icons.svg#finance /></svg>', 'Personal Finance Toolkit', 'Borrow, save and invest with the numbers in front of you.', ['budget-calculator', 'expense-tracker', 'loan-emi-calculator', 'mortgage-calculator', 'compound-interest-calculator', 'savings-goal-calculator', 'retirement-calculator', 'net-worth-calculator', 'debt-payoff-planner', 'credit-card-interest-calculator', 'inflation-calculator', 'emergency-fund-calculator', 'currency-converter', 'rent-vs-buy-calculator']),
 ('pdf', '<svg class=i><use href=/assets/icons.svg#pdf /></svg>', 'PDF Toolkit', 'Every common PDF job, done in the browser without uploading your files.', ['merge-pdf', 'split-pdf', 'compress-pdf', 'pdf-to-jpg', 'jpg-to-pdf', 'pdf-to-word', 'word-to-pdf', 'sign-pdf', 'rotate-pdf', 'delete-pdf-pages', 'organize-pdf-pages', 'watermark-pdf', 'add-page-numbers-to-pdf', 'redact-pdf', 'pdf-to-text', 'pdf-password-protect-unlock']),
]
def kits_index():
    root = '../'
    cards = ''.join(f'<a class="catb" href="{k}/" style="text-decoration:none;color:inherit"><span class="catb-h"><i class="em">{em}</i><span><b>{e(n)}</b><small>{sum(1 for s in ts if s in BY)} tools</small></span></span><p style="padding:12px 14px;font-size:14.5px;color:var(--mute)">{e(d)}</p></a>' for k, em, n, d, ts in KITS)
    inner = header(root, 'kits/') + f'<main class="wrap">{ad()}<nav class="crumb" aria-label="Breadcrumb"><a href="{root}">Home</a><span>/</span><span>Toolkits</span></nav><div class="phead"><i class="em l"><svg class=i><use href=/assets/icons.svg#kits /></svg></i><div><h1>Toolkits</h1><p>Hand-picked sets of free tools for a job, a role or a project. Open a kit and everything you need is on one page.</p></div></div><div class="cats">{cards}</div></main>' + footer(root)
    return head('Toolkits – Curated Sets Of Free Online Tools | NEXORA Tools', 'Hand-picked toolkits of free online tools for students, freelancers, job seekers, creators, developers, small businesses and home projects.', 'kits/', root) + body(root, inner) + '</body></html>'
def kit_page(k, em, n, d, ts):
    root = '../../'; tl = [BY[s] for s in ts if s in BY]; u = f'{SITE}/kits/{k}/'
    ld = [{"@context": "https://schema.org", "@type": "CollectionPage", "name": n, "url": u, "description": d, "mainEntity": {"@type": "ItemList", "itemListElement": [{"@type": "ListItem", "position": i + 1, "url": f"{SITE}/{t['slug']}/", "name": t['name']} for i, t in enumerate(tl)]}}, _crumbs([("NEXORA Tools", SITE + '/'), ("Toolkits", f"{SITE}/kits/"), (n, u)])]
    others = ''.join(f'<a class="chip" href="{root}kits/{k2}/"><i>{e2}</i>{e(n2)}</a>' for k2, e2, n2, d2, t2 in KITS if k2 != k)
    inner = header(root, 'kits/') + f'<main class="wrap">{ad()}<nav class="crumb" aria-label="Breadcrumb"><a href="{root}">Home</a><span>/</span><a href="{root}kits/">Toolkits</a><span>/</span><span>{e(n)}</span></nav><div class="phead"><i class="em l">{em}</i><div><h1>{e(n)}</h1><p>{e(d)} {len(tl)} free tools, no sign-up.</p></div></div><div class="grid">{"".join(card(t, root) for t in tl)}</div>{ad()}<section class="sec"><h2>More Toolkits</h2><div class="chips" style="margin-top:12px">{others}</div></section></main>' + footer(root)
    return head(f'{n} – {len(tl)} Free Online Tools In One Place | NEXORA Tools', f'{n}: {d} {len(tl)} free online tools in one place, no sign-up.', f'kits/{k}/', root, _ldj(ld)) + body(root, inner) + '</body></html>'

UICONS = {'user': '<circle cx="12" cy="8" r="4"/><path d="M4 20.5c1.2-3.6 4.2-5.5 8-5.5s6.8 1.9 8 5.5"/>', 'board': '<rect x="3" y="4" width="18" height="16" rx="2.5"/><path d="M3 9h18M9 9v11"/>'}
def isp_portal():
    from tools import isp_cctv as IC
    import json as _j, csv as _csv, io as _io
    root = '../'; tests = {}
    from pathlib import Path as _P
    tp = _P(__file__).parent / 'isp_tests.json'
    if tp.exists(): tests = _j.loads(tp.read_text())
    by = {}
    for r in IC.REG:
        if r['slug'] in BY: by.setdefault(r['section'], []).append(BY[r['slug']])
    reg = []
    for r in IC.REG:
        if r['slug'] not in BY: continue
        t = BY[r['slug']]
        reg.append({'name': t['name'], 'category': r['category'], 'section': r['section'], 'url': f'{SITE}/{t["slug"]}/', 'description': t['desc'], 'seo_title': f'{t["name"]} – Free Online Tool | NEXORA Tools', 'keywords': t.get('kw', ''), 'result_type': r['kind'], 'implementation_status': 'Published', 'test_status': tests.get(r['slug'], 'Not Run'), 'test_values': [[a, b] for a, b in r['tv']]})
    for sec, slugs in IC.EXISTING.items():
        for sl in slugs:
            if sl in BY:
                t = BY[sl]; by.setdefault(sec, []).append(t)
                reg.append({'name': t['name'], 'category': IC.SECTIONS[sec], 'section': sec, 'url': f'{SITE}/{sl}/', 'description': t['desc'], 'seo_title': f'{t["name"]} – Free Online Tool | NEXORA Tools', 'keywords': t.get('kw', ''), 'result_type': 'Existing Tool', 'implementation_status': 'Published', 'test_status': 'Earlier Release', 'test_values': []})
    reg.sort(key=lambda x: (x['section'], x['name']))
    buf = _io.StringIO(); wr = _csv.writer(buf); wr.writerow(['Section', 'Category', 'Name', 'URL', 'Description', 'Result Type', 'Implementation Status', 'Test Status'])
    for x in reg: wr.writerow([x['section'], x['category'], x['name'], x['url'], x['description'], x['result_type'], x['implementation_status'], x['test_status']])
    n = sum(len(v) for v in by.values()); passed = sum(1 for x in reg if x['test_status'] == 'Passed')
    panels = ''.join(panel(sec, IC.SECTIONS[sec], '', f'{len(by.get(sec, []))} Tools', ''.join(tile(t, root) for t in sorted(by.get(sec, []), key=lambda t: -t.get('pop', 0))), wide=True) for sec in sorted(IC.SECTIONS))
    ld = _j.dumps({'@context': 'https://schema.org', '@type': 'CollectionPage', 'name': 'ISP, Fiber Optic And CCTV Tools', 'url': f'{SITE}/isp-cctv-tools/', 'description': f'{n} free calculators and utilities for internet providers, network engineers, FTTH technicians and CCTV installers.', 'hasPart': [{'@type': 'WebApplication', 'name': x['name'], 'url': x['url'], 'applicationCategory': 'UtilitiesApplication', 'operatingSystem': 'Any', 'offers': {'@type': 'Offer', 'price': '0', 'priceCurrency': 'USD'}} for x in reg]})
    inner = header(root, 'isp-cctv-tools/') + f'<main class="wrap">{ad()}<nav class="crumb" aria-label="Breadcrumb"><a href="{root}">Home</a><span>/</span><span>ISP, Fiber And CCTV Tools</span></nav><div class="phead"><i class="em l"><svg class=i><use href=/assets/icons.svg#isp /></svg></i><div><h1>ISP, Fiber Optic And CCTV Tools</h1><p>{n} free tools for internet providers, network engineers, FTTH technicians, CCTV installers and security companies. Every calculator shows its formula and a worked example, and says clearly whether a figure is calculated, typical or measured.</p></div></div><div class="row" style="margin:0 0 18px"><a class="btn sm" href="{root}isp/">All ISP And Network Tools</a><a class="btn ghost sm" href="{root}cctv/">All CCTV Tools</a><a class="btn ghost sm" href="registry.csv" download>Download The Tool Registry (CSV)</a></div><div class="pns all">{panels}</div><section class="sec"><h2>How These Tools Are Checked</h2><p class="mute" style="max-width:74ch;line-height:1.6;margin-top:8px">Each new calculator in this collection carries a worked example whose answer was computed separately from the page, and an automated test opens the page and compares the two. {passed} of the {len(IC.REG)} new tools pass that check in this release. Live tools such as the Internet Speed Test measure your own connection; everything labelled a calculator is a design estimate and should be confirmed with an instrument on site.</p></section>{ad()}</main><script type="application/ld+json">{ld}</script>' + footer(root)
    page = head(f'ISP, Fiber Optic And CCTV Tools – {n} Free Calculators | NEXORA Tools', 'Free GPON and EPON splitter, optical power budget, fiber loss, PoE, CCTV storage, bitrate, lens and DORI calculators for ISPs, network engineers and installers.', 'isp-cctv-tools/', root) + body(root, inner) + '</body></html>'
    return page, _j.dumps({'generated_for': SITE, 'tools': reg}, indent=1, ensure_ascii=False), buf.getvalue()

def workspace_page():
    root = '../'
    inner = header(root, 'workspace/') + f'<main class="wrap"><nav class="crumb" aria-label="Breadcrumb"><a href="{root}">Home</a><span>/</span><span>My Workspace</span></nav><div class="phead"><i class="em l"><svg class=i><use href=/assets/icons.svg#board /></svg></i><div><h1>My Workspace</h1><p>Your own dashboard of tools. Add the ones you use every day, group them into collections and open any of them in one click.</p></div></div><div id="ws-app"><p class="mute">Loading your workspace…</p></div><noscript><p class="empty">Your workspace needs JavaScript to be turned on.</p></noscript></main>' + footer(root)
    return head('My Workspace – Your Own Dashboard Of Tools | NEXORA Tools', 'Build your own dashboard of NEXORA Tools: save the tools you use every day, group them into collections and sync them to every device.', 'workspace/', root, noindex=True) + body(root, inner) + '</body></html>'
def account_page():
    root = '../'
    inner = header(root, 'account/') + f'<main class="wrap"><nav class="crumb" aria-label="Breadcrumb"><a href="{root}">Home</a><span>/</span><span>Account</span></nav><div class="phead"><i class="em l"><svg class=i><use href=/assets/icons.svg#user /></svg></i><div><h1>Your Account</h1><p>A free account keeps your workspace on every device and lets you review tools. Every tool still works without one.</p></div></div><div id="acct-app"><p class="mute">Loading…</p></div><noscript><p class="empty">Signing in needs JavaScript to be turned on.</p></noscript></main>' + footer(root)
    return head('Sign In Or Create A Free Account | NEXORA Tools', 'Sign in to NEXORA Tools or create a free account to sync your personal workspace of tools and write reviews.', 'account/', root, noindex=True) + body(root, inner) + '</body></html>'

def fav_page():
    root = '../'
    inner = header(root, 'favourites/') + f'<main class="wrap"><nav class="crumb" aria-label="Breadcrumb"><a href="{root}">Home</a><span>/</span><span>My Favourites</span></nav><div class="phead"><i class="em l"><svg class=i><use href=/assets/icons.svg#star /></svg></i><div><h1>My Favourites</h1><p>Tools you starred and tools you used recently. Saved on this device only — no account needed.</p></div></div><section class="sec" style="padding-top:8px"><h2>Favourites</h2><div class="grid" id="fav-grid" style="margin-top:12px"></div><p class="empty" id="fav-none">No favourites yet. Open any tool and press the star at the top to save it here.</p></section><section class="sec"><h2>Recently Used</h2><div class="grid" id="rec-grid" style="margin-top:12px"></div><p class="empty" id="rec-none">Tools you open will appear here.</p></section>{ad()}</main>' + footer(root)
    return head('My Favourites – Saved And Recent Tools | NEXORA Tools', 'Your starred and recently used NEXORA Tools, saved privately on this device.', 'favourites/', root, noindex=True) + body(root, inner) + '</body></html>'

_tool_old = tool_page
def tool_page(t):
    doc = _tool_old(t)
    p = POST_OF.get(t['slug'])
    if p: doc = doc.replace('<h2>Frequently Asked Questions</h2>', f'<a class="glink" href="../blog/{p["slug"]}/"><i class="em"><svg class=i><use href=/assets/icons.svg#book /></svg></i><span><b>Read The Full Guide</b><small>{e(p["title"])}</small></span></a><h2>Frequently Asked Questions</h2>', 1)
    return doc.replace('<main class="wrap"><nav class="crumb"', f'<main class="wrap">{ad()}<nav class="crumb"', 1)

def home():
    root = './'
    pop = sorted(TOOLS, key=lambda t: -t.get('pop', 0))
    quick = ''.join(f'<a class="chip" href="{s}/">{e(BY[s]["name"])}</a>' for s in ['merge-pdf', 'image-compressor', 'bmi-calculator', 'qr-code-generator', 'word-counter', 'age-calculator', 'kg-to-lbs', 'loan-emi-calculator'] if s in BY)
    cats = ''.join(f'<div class="catb"><a class="catb-h" href="{k}/">{ic(k)}<span><b>{e(CATS[k][0])}</b><small>{_n(k)} tools</small></span></a><ul>{"".join(f"""<li><a href="{t['slug']}/">{e(t['name'])}</a></li>""" for t in _top(k, 4))}</ul></div>' for k in CORD)
    tod = [{'u': t['slug'] + '/', 'n': t['name'], 'd': t['desc'], 'e': EMO.get(t['cat'], '<svg class=i><use href=/assets/icons.svg#gen /></svg>')} for t in pop[:60]]
    t0 = pop[0]
    kits = ''.join(f'<a class="chip" href="kits/{k}/"><i>{em}</i>{e(n)}</a>' for k, em, n, d, ts in KITS)
    inner = header(root, 'home') + f'''<main><section class="hero"><div class="wrap"><h1>{len(TOOLS):,} Free Tools, <em>One Workspace</em></h1>
<p class="lead">PDF, image, video and text tools, plus calculators and converters for every job. No sign-up, no downloads, no waiting.</p>
<div class="sbox" role="search">{ICON_SEARCH}<input type="search" placeholder="What do you need? Try merge pdf, bmi or kg to lbs" aria-label="Search tools" autocomplete="off"><div class="sres" role="listbox"></div></div>
<div class="quick">{quick}</div>
<ul class="facts"><li>Free Forever</li><li>No Account Needed</li><li>Files Stay On Your Device</li><li>Works On Phone And Computer</li></ul></div></section>
<div class="wrap">{ad()}
<section class="sec" id="mine" hidden><div class="sec-h"><div><h2>Your Workspace</h2><p class="mute">The tools you saved and the ones you used recently.</p></div><a class="more" href="workspace/">Open My Workspace</a></div><div class="chips" id="mine-list"></div></section>
<section class="sec"><a class="tod" id="tod" href="{t0["slug"]}/" style="text-decoration:none;color:inherit"><i class="em l" id="tod-e">{EMO.get(t0["cat"], "<svg class=i><use href=/assets/icons.svg#gen /></svg>")}</i><span><small>Tool Of The Day</small><b id="tod-n">{e(t0["name"])}</b><p id="tod-d">{e(t0["desc"])}</p></span><span class="btn">Open Tool</span></a><script>(()=>{{const L={json.dumps(tod, separators=(",", ":"))},t=L[Math.floor(Date.now()/864e5)%L.length],a=document.getElementById('tod');a.href=t.u;document.getElementById('tod-e').innerHTML=t.e;document.getElementById('tod-n').textContent=t.n;document.getElementById('tod-d').textContent=t.d}})()</script></section>
<section class="sec" id="categories"><div class="sec-h"><div><h2>Every Tool, By Category</h2><p class="mute">{len(CATS)} categories, {len(TOOLS):,} tools. Pick one and it opens straight away.</p></div><a class="more" href="all/">See All Tools A–Z</a></div><div class="pns">{panel(1, "Most Popular", "", "Opened The Most", "".join(tile(t, root, i < 4) for i, t in enumerate(pop[:26])), wide=True)}{"".join(panel(n + 2, CATS[k][0], k + "/", f"{_n(k):,}", "".join(tile(t, root) for t in _top(k, 8)), f"See All {_n(k):,} {CATS[k][1]} Tools") for n, k in enumerate(CORD))}</div></section>
{ad()}
<section class="sec" id="trend" hidden><div class="sec-h"><div><h2>Trending This Week</h2><p class="mute">Opened most in the last 7 days.</p></div></div><div id="trend-list"></div></section>
<section class="sec"><div class="sec-h"><div><h2>Toolkits</h2><p class="mute">Hand-picked sets for a job or a role.</p></div><a class="more" href="kits/">See All Toolkits</a></div><div class="chips">{kits}</div></section>
<section class="sec" id="new"><div class="sec-h"><div><h2>Newly Added</h2><p class="mute">Fresh tools that just went live.</p></div><a class="more" href="new/">See All New Tools</a></div><div class="grid">{"".join(new_card(t, root) for t in NEWEST[:16])}</div></section>
{NATIVE}
<section class="sec"><div class="sec-h"><div><h2>From The Blog</h2><p class="mute">Short, practical guides that show you how to get a job done.</p></div><a class="more" href="blog/">Read All {len(BLOG):,} Guides</a></div><div class="posts">{"".join(post_card(p, root) for p in BLOG[:6])}</div></section>
<section class="sec"><div class="band"><div><h2>Get New Tools First</h2><p class="mute" style="margin-top:6px">One short email when something useful launches. No spam, unsubscribe any time.</p></div>{SUB.replace("{{id}}","home")}</div></section>
<section class="sec"><div class="band"><div><h2>Need A Tool We Do Not Have?</h2><p class="mute" style="margin-top:6px">Tell us what you need. We build the most requested tools first — free for everyone.</p></div><form class="x-req" id="req-home"><label class="fld"><span>Which Tool Do You Need?</span><textarea class="inp" name="tool" required minlength="3" maxlength="500" placeholder="For example: Convert HEIC photos to PDF in one go" style="min-height:80px"></textarea></label><label class="fld"><span>Your Email (Optional)</span><input class="inp" type="email" name="email" placeholder="you@example.com" autocomplete="email"></label><button class="btn" type="submit">Send Request</button><p class="small x-msg" aria-live="polite" style="margin-top:8px"></p></form></div></section>
{ad()}</div></main>''' + footer(root)
    ld = [{"@context": "https://schema.org", "@type": "WebSite", "name": "NEXORA Tools", "alternateName": "NEXORA Free Online Tools", "url": SITE + '/', "inLanguage": "en", "publisher": {"@id": SITE + "/#org"}, "potentialAction": {"@type": "SearchAction", "target": {"@type": "EntryPoint", "urlTemplate": SITE + "/?q={q}"}, "query-input": "required name=q"}},
          {"@context": "https://schema.org", "@type": "Organization", "@id": SITE + "/#org", "name": "NEXORA LLC", "url": "https://www.nexorallc.co", "logo": SITE + "/assets/icon-512.png", "sameAs": ["https://www.linkedin.com/company/nexorallc-official", "https://www.instagram.com/nexorallcofficial", "https://github.com/maxroorr"]},
          {"@context": "https://schema.org", "@type": "ItemList", "name": "Most Popular Free Tools", "itemListElement": [{"@type": "ListItem", "position": i + 1, "url": f"{SITE}/{t['slug']}/", "name": t['name']} for i, t in enumerate(pop[:20])]}]
    return head(f'NEXORA Tools – {len(TOOLS):,} Free Online Tools, No Sign-Up', f'{len(TOOLS):,} free online tools in one place: PDF converter, image editor, calculators, unit converters, video, text and SEO tools. Fast, private, no sign-up.', '', root, _ldj(ld)) + body(root, inner) + '</body></html>'

def cat_page(k):
    root = '../'; v = CATS[k]; ts = sorted([t for t in TOOLS if t['cat'] == k], key=lambda t: -t.get('pop', 0))
    paras, cfaq = CAT_SEO.get(k, ([v[2]], []))
    rp = next((p for p in BLOG if p['tag'] == 'Best Tools' and p.get('cat') == k), None)
    cseo = f'<section class="guide cseo"><article><h2>About Our Free {e(v[0])}</h2>' + ''.join(f'<p>{e(p)}</p>' for p in paras) + f'<h2>Most Popular {e(v[1])} Tools</h2><ul class="cpop">' + ''.join(f'<li><a href="{root}{t["slug"]}/">{e(t["name"])}</a> — {e(t["desc"])}</li>' for t in ts[:8]) + '</ul>' + (f'<a class="glink" href="{root}blog/{rp["slug"]}/"><i class="em"><svg class=i><use href=/assets/icons.svg#book /></svg></i><span><b>Read The Guide</b><small>{e(rp["title"])}</small></span></a>' if rp else '') + (('<h2>Frequently Asked Questions</h2>' + ''.join(f'<details class="faq"><summary>{e(q)}</summary><p>{e(a)}</p></details>' for q, a in cfaq)) if cfaq else '') + '</article><aside class="side">' + ad('box') + '</aside></section>'
    cld = [{"@context": "https://schema.org", "@type": "CollectionPage", "name": v[0], "url": f"{SITE}/{k}/", "description": v[2], "mainEntity": {"@type": "ItemList", "numberOfItems": len(ts), "itemListElement": [{"@type": "ListItem", "position": i + 1, "url": f"{SITE}/{t['slug']}/", "name": t['name']} for i, t in enumerate(ts[:100])]}}, _crumbs([("NEXORA Tools", SITE + '/'), (v[0], f"{SITE}/{k}/")])]
    if cfaq: cld.append({"@context": "https://schema.org", "@type": "FAQPage", "mainEntity": [{"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a in cfaq]})
    cards = [card(t, root, i, i < 3) for i, t in enumerate(ts)]
    inner = header(root, k + '/') + f'''<main class="wrap">{ad()}<nav class="crumb" aria-label="Breadcrumb"><a href="{root}">Home</a><span>/</span><span>{e(v[0])}</span></nav>
<div class="phead">{ic(k, "l")}<div><h1>{e(v[0])}</h1><p>{e(v[2])} {len(ts)} free tools, no sign-up, and everything runs in your browser.</p></div></div>
<div class="cbar"><input class="inp" type="search" id="cfil" placeholder="Filter {len(ts)} {e(v[1])} tools" aria-label="Filter tools"><select class="inp" id="csort" aria-label="Sort tools"><option value="pop">Most Popular</option><option value="az">A To Z</option></select></div>
<div class="grid" id="cgrid">{"".join(cards[:96])}</div>{('<section class="grp"><h2>More ' + e(v[1]) + ' Tools<small>' + str(len(ts) - 96) + ' more, A to Z</small></h2><ul class="links" id="cmore">' + "".join(f'<li><a href="{root}{t["slug"]}/">{e(t["name"])}</a></li>' for t in sorted(ts[96:], key=lambda t: t["name"])) + '</ul></section>') if len(ts) > 96 else ""}<p class="empty" id="cnone" hidden>No tools match that filter. Try another word, or <a href="#" data-x-request>request this tool</a>.</p>{ad()}{cseo}</main>''' + footer(root)
    js = "<script>(()=>{const g=document.getElementById('cgrid'),f=document.getElementById('cfil'),so=document.getElementById('csort'),orig=[...g.children];const run=()=>{const q=f.value.trim().toLowerCase();let L=orig.slice();if(so.value==='az')L.sort((a,b)=>a.querySelector('b').textContent.localeCompare(b.querySelector('b').textContent));let n=0;L.forEach(c=>{const ok=!q||c.textContent.toLowerCase().includes(q);c.hidden=!ok;n+=ok;g.append(c)});document.querySelectorAll('#cmore li').forEach(c=>{const ok=!q||c.textContent.toLowerCase().includes(q);c.hidden=!ok;n+=ok});document.getElementById('cnone').hidden=!!n};f.oninput=run;so.onchange=run})()</script>"
    return head(f'{len(ts)} Free {v[0]} Online | NEXORA Tools', f'{len(ts)} free {v[0].lower()}: {v[2]}', k + '/', root, _ldj(cld)) + body(root, inner) + js + '</body></html>'

def new_page():
    root = '../'; ts = NEWEST[:200]; groups = {}
    for t in ts: groups.setdefault(added_dt(t).date(), []).append(t)
    secs = ''.join(f'<section class="sec"><div class="sec-h"><div><h2>Added On {d.day} {d:%B %Y}</h2></div><span class="mute small">{len(g)} tools</span></div><div class="grid">' + ''.join(new_card(t, root) for t in g) + '</div></section>' for d, g in groups.items())
    ld = [{"@context": "https://schema.org", "@type": "CollectionPage", "name": "Newly Added Tools", "url": f"{SITE}/new/"}, _crumbs([("NEXORA Tools", SITE + '/'), ("Newly Added Tools", f"{SITE}/new/")])]
    inner = header(root, 'new/') + f'<main class="wrap">{ad()}<nav class="crumb" aria-label="Breadcrumb"><a href="{root}">Home</a><span>/</span><span>Newly Added</span></nav><div class="phead"><i class="em l"><svg class=i><use href=/assets/icons.svg#new /></svg></i><div><h1>Newly Added Tools</h1><p>The latest free tools to go live on NEXORA Tools, newest first. {len(TOOLS):,} tools and counting.</p></div></div>{secs}<p class="mute" style="margin-top:26px">Looking for something older? <a href="{root}all/">Browse All {len(TOOLS):,} Tools</a>.</p></main>' + footer(root)
    return head('New Tools – Latest Free Online Tools Added | NEXORA Tools', 'See the newest free online tools added to NEXORA Tools: calculators, converters, PDF, image and text tools, listed by the date they went live.', 'new/', root, _ldj(ld)) + body(root, inner) + '</body></html>'

def all_page():
    root = '../'; by = {}
    for t in sorted(TOOLS, key=lambda t: t['name'].lower()):
        c = t['name'][0].upper(); by.setdefault(c if c.isalpha() else '0–9', []).append(t)
    keys = sorted(by, key=lambda c: (c != '0–9', c))
    nav = ''.join(f'<a href="#az-{i}">{c}</a>' for i, c in enumerate(keys))
    secs = ''.join(f'<section class="az" id="az-{i}"><h2>{c}</h2><ul class="links">' + ''.join(f'<li><a href="{root}{t["slug"]}/">{e(t["name"])}</a></li>' for t in by[c]) + '</ul></section>' for i, c in enumerate(keys))
    inner = header(root, 'all/') + f'<main class="wrap">{ad()}<nav class="crumb" aria-label="Breadcrumb"><a href="{root}">Home</a><span>/</span><span>All Tools</span></nav><div class="phead"><i class="em l"><svg class=i><use href=/assets/icons.svg#grid /></svg></i><div><h1>All {len(TOOLS):,} Free Tools, A To Z</h1><p>Every tool on NEXORA Tools in one alphabetical list. Use the search box above to jump straight to the one you need.</p><div class="azn">{nav}</div></div></div>{secs}{ad()}</main>' + footer(root)
    return head(f'All {len(TOOLS):,} Free Online Tools A–Z | NEXORA Tools', f'The full A to Z list of {len(TOOLS):,} free online tools on NEXORA Tools: calculators, converters, PDF, image, video, text and developer tools.', 'all/', root) + body(root, inner) + '</body></html>'


XICONS = {'home': '<path d="M3 11 12 3l9 8"/><path d="M5 10v10h14V10"/><path d="M10 20v-6h4v6"/>', 'grid': '<rect x="3" y="3" width="7" height="7" rx="1.5"/><rect x="14" y="3" width="7" height="7" rx="1.5"/><rect x="3" y="14" width="7" height="7" rx="1.5"/><rect x="14" y="14" width="7" height="7" rx="1.5"/>', 'new': '<circle cx="12" cy="12" r="9"/><path d="M12 8v8M8 12h8"/>', 'star': '<path d="M12 3l2.8 5.8 6.2.9-4.5 4.4 1 6.2L12 17.4 6.5 20.3l1-6.2L3 9.7l6.2-.9z"/>', 'kits': '<path d="m12 3 9 5-9 5-9-5z"/><path d="m3 13 9 5 9-5"/><path d="m3 17.5 9 5 9-5" opacity=".001"/>', 'news': '<rect x="3" y="4" width="18" height="16" rx="2"/><path d="M7 8h6M7 12h10M7 16h10"/>', 'dice': '<rect x="3" y="3" width="18" height="18" rx="4"/><path d="M8 8h.01M16 8h.01M12 12h.01M8 16h.01M16 16h.01"/>', 'bulb': '<path d="M9 18h6M10 21h4"/><path d="M12 3a6 6 0 0 0-3.5 10.9c.6.5 1 1.2 1 2.1h5c0-.9.4-1.6 1-2.1A6 6 0 0 0 12 3z"/>', 'trophy': '<path d="M8 4h8v6a4 4 0 0 1-8 0z"/><path d="M8 6H5a3 3 0 0 0 3 4M16 6h3a3 3 0 0 1-3 4M12 14v4M8 20h8"/>', 'book': '<path d="M4 5a2 2 0 0 1 2-2h13v16H6a2 2 0 0 0-2 2z"/><path d="M4 19V5M9 8h6"/>', 'link': '<path d="M10 14a4 4 0 0 0 5.7 0l3-3a4 4 0 0 0-5.7-5.7l-1 1"/><path d="M14 10a4 4 0 0 0-5.7 0l-3 3a4 4 0 0 0 5.7 5.7l1-1"/>', 'clock': '<circle cx="12" cy="12" r="9"/><path d="M12 7v5l3 2"/>'}

MOVED = {'salami-register': 'wedding-gift-money-tracker/', 'dihari-hazri-register': 'daily-wage-attendance-register/', 'doodh-bill-register': 'milk-delivery-bill-tracker/', 'bijli-meter-diary': 'electricity-meter-reading-tracker/', 'dawat-deg-planner': 'party-food-quantity-calculator/', 'pakistani-name-spelling-variants': 'name-spelling-variants-generator/', 'screen-recorder': 'screen-webcam-recorder/', 'days-until-calculator': 'date-difference-calculator/', 'installment-calculator': 'loan-emi-calculator/', 'lump-sum-investment-calculator': 'compound-interest-calculator/', 'selling-price-calculator': 'markup-calculator/', 'credit-card-payoff-calculator': 'credit-card-interest-calculator/', 'photo-adjustments-editor': 'photo-filter-editor/', 'html-live-editor': 'code-playground/', 'duplicate-line-finder': 'remove-duplicate-lines/', 'how-many-days-old-calculator': 'age-calculator/', 'decimal-to-fraction-calculator': 'fraction-calculator/', 'fraction-to-decimal-calculator': 'fraction-calculator/', 'debt-to-income-ratio-calculator': 'debt-to-income-calculator/', 'kilometers-to-miles': 'km-to-miles/', 'microns-to-mm': 'micrometers-to-mm/', 'date-add-subtract-calculator': 'date-difference-calculator/', 'steps-to-distance-calculator': 'steps-to-km-calculator/', 'time-to-decimal-calculator': 'time-calculator/', 'budget-planner-50-30-20': 'budget-calculator/', 'gallons-to-oz': 'volume-converter/', 'ai-photo-colorizer': 'image/', 'ai-3d-photo': 'image/', 'ai-image-caption-generator': 'image/', 'ai-object-detector': 'image/', 'duplicate-photo-finder': 'image/', 'ai-image-upscaler': 'image-upscaler/', 'auto-face-blur': 'image/', 'auto-subtitle-generator': 'media/', 'audio-video-to-text': 'media/', 'natural-ai-voice-generator': 'media/', 'video-background-changer': 'media/', 'offline-ai-chat': 'text/', 'chat-with-pdf': 'pdf/', 'ai-writing-assistant': 'text/', 'ai-email-writer': 'text/', 'ai-sentiment-analyzer': 'text/', 'ai': ''}

def build():
    if OUT.exists():
        for p in OUT.iterdir():
            if p.name == '.git': continue
            shutil.rmtree(p) if p.is_dir() else p.unlink()
    OUT.mkdir(parents=True, exist_ok=True)
    shutil.copytree(ROOTDIR / 'static', OUT, dirs_exist_ok=True)
    # the icon sprite is cached hard by browsers and the service worker, so its address carries the version
    w = lambda p, s: ((OUT / p).parent.mkdir(parents=True, exist_ok=True), (OUT / p).write_text(s.replace('/assets/icons.svg#', f'/assets/icons.svg?v={VER}#') if p.endswith('.html') else s))
    for jf in ('nt.js', 'nt-x.js', 'nt-u.js'):
        jp = OUT / 'assets' / jf; jp.write_text(jp.read_text().replace('/assets/icons.svg#', f'/assets/icons.svg?v={VER}#'))
    w('assets/icons.svg', '<svg xmlns="http://www.w3.org/2000/svg">' + ''.join(f'<symbol id="{k}" viewBox="0 0 24 24">{v}</symbol>' for k, v in {**G, **XICONS, **UICONS, **{'t-' + k: v for k, v in _ti.T.items()}}.items()) + '</svg>')
    w('index.html', home())
    for k in CATS: w(f'{k}/index.html', cat_page(k))
    for t in TOOLS: w(f'{t["slug"]}/index.html', tool_page(t))
    for s in PAGES: w(f'{s}/index.html', info_page(s))
    # removed or renamed pages keep working: an instant redirect to the closest live page
    for old, new in MOVED.items():
        tgt = new if new in ('', ) or new.rstrip('/') in CATS or new.rstrip('/') in BY else None
        if tgt is None or old.rstrip('/') in BY or old.rstrip('/') in CATS: continue
        u = SITE + '/' + tgt
        w(f'{old}/index.html', f'<!DOCTYPE html><html lang="en"><head><meta charset="utf-8"><title>Moved | NEXORA Tools</title><link rel="canonical" href="{u}"><meta http-equiv="refresh" content="0;url={u}"><meta name="robots" content="noindex, follow"></head><body><p>This page has moved to <a href="{u}">{u}</a>.</p><script>location.replace("{u}")</script></body></html>')
    w('new/index.html', new_page())
    w('all/index.html', all_page())
    _pg, _rj, _rc = isp_portal(); w('isp-cctv-tools/index.html', _pg); w('isp-cctv-tools/registry.json', _rj); w('isp-cctv-tools/registry.csv', _rc)
    w('workspace/index.html', workspace_page()); w('account/index.html', account_page())
    w('favourites/index.html', f'<!DOCTYPE html><html lang="en"><head><meta charset="utf-8"><title>Moved | NEXORA Tools</title><link rel="canonical" href="{SITE}/workspace/"><meta http-equiv="refresh" content="0;url={SITE}/workspace/"><meta name="robots" content="noindex, follow"></head><body><p>Your favourites now live in <a href="{SITE}/workspace/">My Workspace</a>.</p></body></html>'); w('kits/index.html', kits_index())
    for kk in KITS: w(f'kits/{kk[0]}/index.html', kit_page(*kk))
    if BLOG:
        w('blog/index.html', blog_index())
        for tg in TAGS: w(f'blog/topic/{tslug(tg)}/index.html', blog_topic(tg))
        for p in BLOG: w(f'blog/{p["slug"]}/index.html', blog_post(p))
    w('404.html', head('Page Not Found | NEXORA Tools', 'This page does not exist.', '404', '/', noindex=True) .replace('href="/assets', 'href="/assets') + body('/', header('/') + '<main class="wrap"><div class="prose-page"><h1>We Could Not Find That Page</h1><p class="mute" style="margin-top:10px">Search above or go back to the <a href="/">home page</a> to see every tool.</p></div></main>' + footer('/')) + '</body></html>')
    w('search.json', json.dumps([{'n': t['name'], 'u': t['slug'] + '/', 'c': t['cat'], 'cn': CATS[t['cat']][1], 'k': t.get('kw', '') + ' ' + t['desc'], 'p': t.get('pop', 0)} for t in TOOLS], separators=(',', ':')))
    today = datetime.date.today().isoformat()
    urls = ['', 'new/', 'all/', 'kits/', 'isp-cctv-tools/'] + [f'kits/{kk[0]}/' for kk in KITS] + ([f'blog/topic/{tslug(tg)}/' for tg in TAGS] if BLOG else []) + (['blog/'] + [f'blog/{p["slug"]}/' for p in BLOG] if BLOG else []) + [k + '/' for k in CATS] + [t['slug'] + '/' for t in TOOLS] + [s + '/' for s in PAGES]
    import hashlib
    LMF = ROOTDIR / 'gen' / 'lastmod.json'
    LM = json.loads(LMF.read_text()) if LMF.exists() else {}
    sig = {'': ','.join(sorted(t['slug'] for t in TOOLS))}
    for k in CATS: sig[k + '/'] = ','.join(t['slug'] for t in TOOLS if t['cat'] == k) + json.dumps(CAT_SEO.get(k, ''))
    for t in TOOLS: sig[t['slug'] + '/'] = json.dumps({x: t.get(x) for x in ('name', 'desc', 'intro', 'faq', 'steps', 'js', 'cfg', 'html')}, sort_keys=True, default=str)
    for p2 in PAGES: sig[p2 + '/'] = json.dumps(PAGES[p2])
    sig['new/'] = ','.join(t['slug'] for t in NEWEST[:240])
    for p2 in BLOG: sig[f'blog/{p2["slug"]}/'] = p2['title'] + p2['html']
    sig['blog/'] = ','.join(p2['slug'] for p2 in BLOG); sig['all/'] = sig['']
    for u in urls:
        h = hashlib.sha1(sig.get(u, u).encode()).hexdigest()[:12]
        if LM.get(u, [None])[0] != h: LM[u] = [h, today]
    LMF.write_text(json.dumps(LM, indent=0, sort_keys=True))
    pri = lambda u: '1.0' if u == '' else '0.8' if u.rstrip('/') in CATS or u in ('new/', 'blog/', 'all/', 'kits/') or u.startswith('kits/') else '0.5' if u.startswith('blog/') else '0.4' if u.rstrip('/') in PAGES else '0.7'
    w('sitemap.xml', '<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">' + ''.join(f'<url><loc>{SITE}/{u}</loc><lastmod>{LM[u][1]}</lastmod><priority>{pri(u)}</priority></url>' for u in urls) + '</urlset>')
    # smaller sitemap files + an index (the single big file stays for anything already pointing at it)
    _ent = lambda u: f'<url><loc>{SITE}/{u}</loc><lastmod>{LM[u][1]}</lastmod><priority>{pri(u)}</priority></url>'
    _tool = {t['slug'] + '/' for t in TOOLS}
    parts = {'pages': [u for u in urls if u not in _tool and not (u.startswith('blog/') and u.count('/') == 2 and not u.startswith('blog/topic/'))]}
    _tl = [u for u in urls if u in _tool]; _bl = [u for u in urls if u not in _tool and u not in parts['pages']]
    for i in range(0, len(_tl), 1500): parts[f'tools-{i // 1500 + 1}'] = _tl[i:i + 1500]
    for i in range(0, len(_bl), 1500): parts[f'blog-{i // 1500 + 1}'] = _bl[i:i + 1500]
    for k2, L in parts.items(): w(f'sitemap-{k2}.xml', '<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemaps/0.9">'.replace('schemas/sitemaps/', 'schemas/sitemap/') + ''.join(_ent(u) for u in L) + '</urlset>')
    w('sitemap-index.xml', '<?xml version="1.0" encoding="UTF-8"?>\n<sitemapindex xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">' + ''.join(f'<sitemap><loc>{SITE}/sitemap-{k2}.xml</loc><lastmod>{today}</lastmod></sitemap>' for k2 in parts) + '</sitemapindex>')
    assert sum(len(L) for L in parts.values()) == len(urls)
    w(INDEXNOW + '.txt', INDEXNOW)
    llms = [f'# NEXORA Tools', '', f'> {len(TOOLS)}+ free online tools by NEXORA LLC. Every tool runs in the browser, needs no sign-up and keeps files on the user’s device.', '', 'Site: ' + SITE + '/', '']
    for gid, label, gdesc, gc in GROUPS:
        llms.append(f'## {label}'); llms.append(gdesc); llms.append('')
        for k in gc:
            llms.append(f'### [{CATS[k][0]}]({SITE}/{k}/)'); llms.append(CATS[k][2])
            llms += [f'- [{t["name"]}]({SITE}/{t["slug"]}/): {t["desc"]}' for t in sorted([t for t in TOOLS if t['cat'] == k], key=lambda x: -x.get('pop', 0))]
            llms.append('')
    w('llms.txt', '\n'.join(llms))
    w('manifest.webmanifest', json.dumps({'name': 'NEXORA Tools — Free Online Tools', 'short_name': 'NEXORA Tools', 'description': f'{len(TOOLS)}+ free online tools. No sign-up.', 'start_url': '/?source=pwa', 'scope': '/', 'display': 'standalone', 'background_color': '#FFFFFF', 'theme_color': '#0A58F5', 'icons': [{'src': '/assets/icon-192.png', 'sizes': '192x192', 'type': 'image/png', 'purpose': 'any maskable'}, {'src': '/assets/icon-512.png', 'sizes': '512x512', 'type': 'image/png', 'purpose': 'any maskable'}], 'shortcuts': [{'name': BY[s2]['name'], 'url': f'/{s2}/'} for s2 in ['merge-pdf', 'image-compressor', 'photo-editor-pro', 'bmi-calculator'] if s2 in BY]}))
    w('sw.js', SW.replace('__VER__', VER))
    w('robots.txt', f'User-agent: *\nAllow: /\nSitemap: {SITE}/sitemap-index.xml\nSitemap: {SITE}/sitemap.xml\n')
    w('CNAME', 'tools.nexorallc.co\n')
    w('.nojekyll', '')
    print(f'Built {len(TOOLS)} tools into {OUT}')
    from collections import Counter; print(dict(Counter(t['cat'] for t in TOOLS)))

if __name__ == '__main__': build()
