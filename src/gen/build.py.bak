"""NEXORA Tools static site generator. python3 gen/build.py [outdir]"""
import json, html, importlib, pathlib, re, shutil, sys, datetime
H = pathlib.Path(__file__).parent
ROOTDIR = H.parent
OUT = pathlib.Path(sys.argv[1]) if len(sys.argv) > 1 else ROOTDIR / 'site'
SITE = 'https://tools.nexorallc.co'
ADS_CLIENT = ''          # e.g. 'ca-pub-1234567890123456' once AdSense approves the site
VER = '1.0.0'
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
  'life':    ('Everyday Utilities', 'Everyday', 'Timers, stopwatch, typing test, dice, coin flip and more.'),
}
MONO = {'calc': '%', 'finance': 'Rs', 'health': '♥', 'date': '31', 'units': '⇄', 'text': 'Aa', 'dev': '</>', 'image': '▣', 'pdf': 'PDF', 'gen': '✦', 'life': '◷'}

def load_tools():
    tools = []
    for f in sorted(p for p in (H / 'tools').glob('*.py') if not p.name.startswith('_')):
        m = importlib.import_module('tools.' + f.stem)
        tools += m.TOOLS
    seen = set()
    for t in tools:
        assert t['slug'] not in seen, 'duplicate slug ' + t['slug']; seen.add(t['slug'])
        assert t['cat'] in CATS, t['slug']
        for k in ('name', 'desc', 'intro'): assert t.get(k), f"{t['slug']} missing {k}"
    return tools

sys.path.insert(0, str(H))
TOOLS = load_tools()
BY = {t['slug']: t for t in TOOLS}

ICON_SEARCH = '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round"><circle cx="11" cy="11" r="7"/><path d="m20 20-3.5-3.5"/></svg>'
STAR = '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linejoin="round"><path d="M12 3l2.8 5.8 6.2.9-4.5 4.4 1 6.2L12 17.4 6.5 20.3l1-6.2L3 9.7l6.2-.9z"/></svg>'

def ico3d(cat):
    c = f'var(--k-{cat})'
    shapes = {
      'calc': f'<rect x="20" y="14" width="80" height="96" rx="18" fill="{c}" opacity=".9"/><rect x="32" y="26" width="56" height="20" rx="6" fill="#fff" opacity=".85"/>' + ''.join(f'<rect x="{32+j*20}" y="{56+i*18}" width="14" height="12" rx="4" fill="#fff" opacity=".7"/>' for i in range(3) for j in range(3)),
      'finance': f'<ellipse cx="60" cy="92" rx="38" ry="12" fill="{c}" opacity=".5"/><ellipse cx="60" cy="78" rx="38" ry="12" fill="{c}" opacity=".7"/><ellipse cx="60" cy="64" rx="38" ry="12" fill="{c}"/><ellipse cx="60" cy="60" rx="30" ry="8" fill="#fff" opacity=".35"/>',
      'health': f'<path d="M60 104C20 76 14 52 28 36c12-14 28-8 32 4 4-12 20-18 32-4 14 16 8 40-32 68z" fill="{c}"/><path d="M38 50c4-8 12-10 18-6" stroke="#fff" stroke-width="5" fill="none" stroke-linecap="round" opacity=".6"/>',
      'date': f'<rect x="18" y="24" width="84" height="80" rx="16" fill="{c}"/><rect x="18" y="24" width="84" height="22" rx="10" fill="#fff" opacity=".35"/><text x="60" y="88" text-anchor="middle" font-family="Sora" font-weight="700" font-size="34" fill="#fff">31</text>',
      'units': f'<circle cx="60" cy="60" r="42" fill="{c}"/><path d="M38 52h44l-10-10M82 68H38l10 10" stroke="#fff" stroke-width="7" fill="none" stroke-linecap="round" stroke-linejoin="round"/>',
      'text': f'<rect x="16" y="22" width="88" height="78" rx="16" fill="{c}"/><text x="60" y="78" text-anchor="middle" font-family="Sora" font-weight="700" font-size="40" fill="#fff">Aa</text>',
      'dev': f'<rect x="14" y="24" width="92" height="74" rx="14" fill="{c}"/><path d="M44 48 32 61l12 13M76 48l12 13-12 13M66 44 54 80" stroke="#fff" stroke-width="6" fill="none" stroke-linecap="round" stroke-linejoin="round"/>',
      'image': f'<rect x="16" y="22" width="88" height="76" rx="16" fill="{c}"/><circle cx="42" cy="46" r="9" fill="#fff" opacity=".8"/><path d="M22 92l28-30 18 18 12-12 22 24z" fill="#fff" opacity=".7"/>',
      'pdf': f'<path d="M28 14h44l22 22v70a6 6 0 0 1-6 6H28a6 6 0 0 1-6-6V20a6 6 0 0 1 6-6z" fill="{c}"/><path d="M72 14v22h22" fill="#fff" opacity=".4"/><text x="58" y="86" text-anchor="middle" font-family="Sora" font-weight="700" font-size="22" fill="#fff">PDF</text>',
      'gen': f'<path d="M60 12l12 34 36 2-28 22 10 34-30-20-30 20 10-34-28-22 36-2z" fill="{c}"/>',
      'life': f'<circle cx="60" cy="64" r="42" fill="{c}"/><circle cx="60" cy="64" r="32" fill="#fff" opacity=".3"/><path d="M60 42v24l14 10" stroke="#fff" stroke-width="7" fill="none" stroke-linecap="round"/><rect x="52" y="12" width="16" height="12" rx="4" fill="{c}"/>',
    }[cat]
    return f'<svg class="ico3d" viewBox="0 0 120 120" aria-hidden="true">{shapes}</svg>'

LOGO = '<img src="{r}assets/nexora-logo.png" alt="NEXORA" width="32" height="34" style="object-fit:contain">'

def head(title, desc, path, root, extra=''):
    canon = SITE + '/' + path
    ads = f'<script async src="https://pagead2.googlesyndication.com/pagead/js/adsbygoogle.js?client={ADS_CLIENT}" crossorigin="anonymous"></script>' if ADS_CLIENT else ''
    return f'''<!DOCTYPE html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>{e(title)}</title><meta name="description" content="{e(desc)}"><link rel="canonical" href="{canon}">
<meta property="og:type" content="website"><meta property="og:title" content="{e(title)}"><meta property="og:description" content="{e(desc)}"><meta property="og:url" content="{canon}"><meta property="og:site_name" content="NEXORA Tools"><meta property="og:image" content="{SITE}/assets/og.png"><meta name="twitter:card" content="summary_large_image">
<meta name="theme-color" content="#16161D"><link rel="icon" href="{root}assets/nexora-logo.png">
<link rel="preconnect" href="https://fonts.googleapis.com"><link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=DM+Sans:opsz,wght@9..40,400;9..40,500;9..40,600;9..40,700&family=Sora:wght@600;700&display=swap" rel="stylesheet">
<link rel="stylesheet" href="{root}assets/nt.css?v={VER}">{ads}{extra}</head>'''

def header(root, active=None):
    nav = ''.join(f'<a href="{root}{k}/" {"aria-current=page" if k == active else ""}>{e(v[1])}</a>' for k, v in CATS.items())
    return f'''<header class="hd"><div class="wrap"><a class="brand" href="{root}" aria-label="NEXORA Tools home">{LOGO.format(r=root)}<span>NEXORA Tools</span></a>
<div class="sbox" role="search">{ICON_SEARCH}<input type="search" placeholder="Search {len(TOOLS)}+ free tools…  ( / )" aria-label="Search tools" autocomplete="off"><div class="sres" role="listbox"></div></div></div>
<div class="wrap"><nav class="nav-cats" aria-label="Categories">{nav}</nav></div></header>'''

def footer(root):
    cols = ''.join(f'<div><h3>{e(v[1])}</h3><ul>' + ''.join(f'<li><a href="{root}{t["slug"]}/">{e(t["name"])}</a></li>' for t in sorted([t for t in TOOLS if t['cat'] == k], key=lambda t: -t.get('pop', 0))[:5]) + f'<li><a href="{root}{k}/">All {e(v[1])} Tools</a></li></ul></div>' for k, v in list(CATS.items()))
    return f'''<footer class="ft"><div class="wrap"><div class="cols">{cols}<div><h3>NEXORA Tools</h3><ul><li><a href="{root}about/">About</a></li><li><a href="{root}contact/">Contact</a></li><li><a href="{root}privacy/">Privacy Policy</a></li><li><a href="{root}terms/">Terms Of Use</a></li><li><a href="{root}sitemap.xml">Sitemap</a></li></ul></div></div>
<div class="bar"><span>© {datetime.date.today().year} NEXORA Tools. Free tools, no sign-up, your files never leave your device.</span><span>Made by <a href="https://www.linkedin.com/company/nexorallc-official" rel="noopener">NEXORA LLC</a></span></div></div></footer>'''

def ad(slot):
    if not ADS_CLIENT: return '<div class="ad-slot"></div>'
    return f'<div class="ad-slot"><ins class="adsbygoogle" style="display:block" data-ad-client="{ADS_CLIENT}" data-ad-slot="{slot}" data-ad-format="auto" data-full-width-responsive="true"></ins><script>(adsbygoogle=window.adsbygoogle||[]).push({{}});</script></div>'

def body(root, inner, attrs=''):
    return f'<body data-root="{root}" {attrs}>{inner}<script src="{root}assets/nt.js?v={VER}"></script>'

def card(t, root):
    return f'<a class="card" href="{root}{t["slug"]}/"><span class="bx" style="background:var(--c-{t["cat"]});color:var(--k-{t["cat"]})">{e(MONO[t["cat"]])}</span><span><b>{e(t["name"])}</b><span>{e(t["desc"])}</span></span></a>'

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
        tray = f'<div class="tray {"one" if t.get("one", True) else ""}" style="--cat:var(--c-{cat})">{t["html"]}</div>'
    else:
        tray = f'<div class="tray {"one" if t.get("one") else ""}" style="--cat:var(--c-{cat})"><div class="pane" id="tool-in"></div><div class="pane res" id="tool-out" aria-live="polite"></div></div>'
    libs = ''.join(f'<script src="{root}assets/lib/{l}"></script>' for l in t.get('libs', []))
    script = {'calc': f'NT.calc({t.get("cfg")});', 'text': f'NT.text({t.get("cfg")});', 'unit': f'NT.unit({t.get("cfg")});', 'custom': t.get('js', '')}[kind]
    steps = t.get('steps') or DEFAULT_STEPS.get(kind) or []
    intro = t['intro'] if isinstance(t['intro'], list) else [t['intro']]
    faq = t.get('faq', [])
    faq += [('Is this tool free?', f'Yes. {t["name"]} is completely free, with no sign-up and no limits.'), ('Is my data safe?', 'Yes. Everything runs inside your browser. Nothing you type or upload is sent to a server.')]
    ld = [{"@context": "https://schema.org", "@type": "WebApplication", "name": t['name'], "url": f"{SITE}/{t['slug']}/", "applicationCategory": "UtilitiesApplication", "operatingSystem": "Any", "offers": {"@type": "Offer", "price": "0", "priceCurrency": "USD"}, "description": t['desc'], "publisher": {"@type": "Organization", "name": "NEXORA LLC"}},
          {"@context": "https://schema.org", "@type": "BreadcrumbList", "itemListElement": [{"@type": "ListItem", "position": 1, "name": "NEXORA Tools", "item": SITE + '/'}, {"@type": "ListItem", "position": 2, "name": cn[0], "item": f"{SITE}/{cat}/"}, {"@type": "ListItem", "position": 3, "name": t['name'], "item": f"{SITE}/{t['slug']}/"}]},
          {"@context": "https://schema.org", "@type": "FAQPage", "mainEntity": [{"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a in faq]}]
    title = t.get('title') or f"{t['name']} – Free Online {('Calculator' if 'Calculator' not in t['name'] and cat in ('calc','finance','health') else 'Tool')} | NEXORA Tools"
    if 'Calculator' in t['name'] or 'Converter' in t['name'] or 'Generator' in t['name']: title = f"{t['name']} – Free & Instant | NEXORA Tools"
    inner = header(root, cat) + f'''<main class="wrap"><nav class="crumb" aria-label="Breadcrumb"><a href="{root}">Home</a><span>/</span><a href="{root}{cat}/">{e(cn[0])}</a><span>/</span><span>{e(t["name"])}</span></nav>
<div class="thead"><span class="bx" style="background:var(--c-{cat});color:var(--k-{cat})">{e(MONO[cat])}</span><div><h1>{e(t["name"])}</h1><p class="mute">{e(t["desc"])}</p></div><button class="fav" aria-label="Save to favourites" aria-pressed="false">{STAR}</button></div>
{tray}{ad("1111111111")}
<div class="guide"><article><h2>How To Use The {e(t["name"])}</h2><ol class="steps" style="--cat:var(--c-{cat})">{"".join(f"<li>{e(s)}</li>" for s in steps)}</ol>
<h2>About This Tool</h2>{"".join(f"<p>{e(p)}</p>" for p in intro)}
{f'<h2>Formula</h2><div class="formula">{e(t["formula"])}</div>' if t.get("formula") else ""}{t.get("extra","")}
<h2>Frequently Asked Questions</h2>{"".join(f'<details class="faq"><summary>{e(q)}</summary><p>{e(a)}</p></details>' for q, a in faq)}</article>
<aside class="side"><h3>Related Tools</h3>{"".join(card(x, root) for x in rel[:6])}</aside></div>{ad("2222222222")}</main>''' + footer(root)
    doc = head(title, t['desc'], t['slug'] + '/', root, f'<script type="application/ld+json">{json.dumps(ld)}</script>') + body(root, inner, f'data-tool="{t["slug"]}/" data-name="{e(t["name"])}" data-cat="{cat}"') + libs + f'<script>{script}</script></body></html>'
    return doc

def home():
    root = './'
    order = ['calc', 'finance', 'units', 'text', 'dev', 'date', 'health', 'image', 'pdf', 'gen', 'life']
    widths = {'calc': '', 'finance': '', 'units': 'w4', 'text': 'w4', 'dev': 'w4', 'date': 'w6', 'health': 'w3', 'image': 'w3', 'pdf': 'w3', 'gen': 'w3', 'life': 'w6'}
    tiles = ''
    for i, k in enumerate(order):
        ts = sorted([t for t in TOOLS if t['cat'] == k], key=lambda t: -t.get('pop', 0))
        tiles += f'<a class="tile t-cat {widths[k]}" style="--i:{i+1};background:var(--c-{k});color:var(--k-{k})" href="{k}/"><span class="small" style="font-weight:600">{len(ts)} tools</span><h2>{e(CATS[k][0])}</h2><p class="small" style="max-width:32ch;opacity:.85">{e(CATS[k][2])}</p><ul>{"".join(f"<li>{e(t['name'])}</li>" for t in ts[:3])}</ul>{ico3d(k)}</a>'
    pop = sorted(TOOLS, key=lambda t: -t.get('pop', 0))[:24]
    inner = header(root) + f'''<main class="wrap"><section class="hero"><div class="bento">
<div class="tile t-hero" style="--i:0"><div><p class="small" style="color:#9DB4FF;font-weight:600">Free · No Sign-Up · Works On Your Phone</p><h1 style="margin-top:10px">Every Everyday Tool You Need, In One Place.</h1><p class="mute" style="margin-top:12px;max-width:46ch">Calculators, converters, text, image and PDF tools that run right in your browser. Your files never leave your device.</p></div>
<div class="sbox" role="search">{ICON_SEARCH}<input type="search" placeholder="Try “BMI”, “merge PDF” or “kg to lbs”" aria-label="Search tools" autocomplete="off"><div class="sres" role="listbox"></div></div>
<div class="stats"><div><b class="num">{len(TOOLS)}+</b><span>Free tools</span></div><div><b>0</b><span>Sign-ups needed</span></div><div><b>100%</b><span>In-browser privacy</span></div></div></div>
{tiles}</div></section>
<section class="sec" id="mine" hidden><div class="sec-h"><h2>Your Tools</h2></div><div class="chips" id="mine-list"></div></section>
{ad("3333333333")}
<section class="sec"><div class="sec-h"><h2>Most Popular Tools</h2></div><div class="grid">{"".join(card(t, root) for t in pop)}</div></section>
<section class="sec"><div class="tile t-list"><h2>All {len(TOOLS)} Tools</h2>{"".join(f'<h3 style="margin-top:18px"><a href="{k}/" style="color:var(--k-{k});text-decoration:none">{e(v[0])}</a></h3><div class="chips" style="margin-top:10px">' + "".join(f'<a class="chip" href="{t["slug"]}/"><i style="background:var(--k-{k})"></i>{e(t["name"])}</a>' for t in sorted([t for t in TOOLS if t["cat"] == k], key=lambda t: t["name"])) + "</div>" for k, v in CATS.items())}</div></section></main>''' + footer(root)
    ld = {"@context": "https://schema.org", "@type": "WebSite", "name": "NEXORA Tools", "url": SITE + '/', "potentialAction": {"@type": "SearchAction", "target": SITE + "/?q={q}", "query-input": "required name=q"}}
    return head(f'NEXORA Tools – {len(TOOLS)}+ Free Online Tools, No Sign-Up', f'{len(TOOLS)}+ free online tools: calculators, unit converters, text, image, PDF and developer tools. Fast, private and free — no sign-up.', '', root, f'<script type="application/ld+json">{json.dumps(ld)}</script>') + body(root, inner) + '</body></html>'

def cat_page(k):
    root = '../'; v = CATS[k]; ts = sorted([t for t in TOOLS if t['cat'] == k], key=lambda t: -t.get('pop', 0))
    inner = header(root, k) + f'''<main class="wrap"><nav class="crumb"><a href="{root}">Home</a><span>/</span><span>{e(v[0])}</span></nav>
<div class="tile" style="background:var(--c-{k});color:var(--k-{k});margin:6px 0 24px;min-height:200px;justify-content:flex-end;padding:clamp(22px,4vw,40px)"><p class="small" style="font-weight:600">{len(ts)} free tools</p><h1>{e(v[0])}</h1><p style="max-width:52ch;opacity:.85">{e(v[2])} All free, no sign-up, and everything runs in your browser.</p>{ico3d(k)}</div>
<div class="grid">{"".join(card(t, root) for t in ts)}</div>{ad("4444444444")}</main>''' + footer(root)
    return head(f'{v[0]} – {len(ts)} Free Online Tools | NEXORA Tools', f'{len(ts)} free {v[0].lower()}: {v[2]} No sign-up needed.', k + '/', root) + body(root, inner) + '</body></html>'

PAGES = {
 'about': ('About NEXORA Tools', 'What NEXORA Tools is and who makes it.', [('Free Tools For Everyday Life', 'NEXORA Tools is a free collection of calculators, converters and utilities for school, work, money, health and home. Every tool opens instantly, works on phones and computers, and needs no account.'), ('Private By Design', 'Our tools run inside your browser. Text you type, numbers you enter and files you choose — images, PDFs, documents — are processed on your own device and are never uploaded to our servers.'), ('Who Makes It', 'NEXORA Tools is built and maintained by NEXORA LLC, a small software studio from Pakistan that builds websites, apps and business software. We add new tools every week based on what people search for.'), ('Accuracy', 'We test every tool, but results are for general information. For medical, legal, tax or financial decisions, please confirm with a qualified professional.')]),
 'privacy': ('Privacy Policy', 'How NEXORA Tools handles your data.', [('Summary', 'We do not ask you to sign up and we do not collect what you type into our tools. Files you open in our image, PDF and text tools are processed in your browser and never leave your device.'), ('Information Stored On Your Device', 'To make the site easier to use, your browser stores your favourite tools, recently used tools and the last values you typed into a tool (local storage). You can clear this at any time by clearing your browser data. It is never sent to us.'), ('Advertising', 'We show ads from Google AdSense to keep the tools free. Google and its partners may use cookies to show ads based on your visits to this and other websites. You can opt out of personalised advertising at https://adssettings.google.com. Learn how Google uses data at https://policies.google.com/technologies/partner-sites.'), ('Analytics And Logs', 'Our hosting provider may keep standard server logs (such as IP address, browser type and pages visited) for security and to keep the site running. We do not sell personal data.'), ('Children', 'Our tools are general-audience utilities and are not directed at children under 13.'), ('Contact', 'Questions about this policy: support@nexorallc.co.')]),
 'terms': ('Terms Of Use', 'The rules for using NEXORA Tools.', [('Use Of The Tools', 'You may use NEXORA Tools for free for personal and commercial work. Please do not attempt to disrupt the site or use it for anything unlawful.'), ('No Warranty', 'The tools are provided as they are. We work hard to keep them accurate, but we do not guarantee that every result is correct for your situation. Check important results independently, especially for health, legal, tax and financial matters.'), ('Your Files', 'Files you process stay on your device. You are responsible for having the right to use any file you open with our tools.'), ('Changes', 'We may update these terms and the tools at any time. Continued use means you accept the current version.'), ('Contact', 'support@nexorallc.co')]),
 'contact': ('Contact Us', 'Get in touch with the NEXORA Tools team.', [('Email', 'For feedback, bug reports or a tool you would like us to build, email support@nexorallc.co. We usually reply within two working days.'), ('Business', 'Need a custom calculator, website or app for your business? NEXORA LLC builds them. Visit https://www.nexorallc.co.')]),
}
def info_page(slug):
    root = '../'; title, desc, secs = PAGES[slug]
    inner = header(root) + f'<main class="wrap"><div class="prose-page"><h1>{e(title)}</h1><p class="mute" style="margin-top:8px">Last updated {datetime.date.today():%d %B %Y}</p>' + ''.join(f'<h2>{e(h)}</h2><p>{e(p)}</p>' for h, p in secs) + '</div></main>' + footer(root)
    return head(f'{title} | NEXORA Tools', desc, slug + '/', root) + body(root, inner) + '</body></html>'

def build():
    if OUT.exists():
        for p in OUT.iterdir():
            if p.name == '.git': continue
            shutil.rmtree(p) if p.is_dir() else p.unlink()
    OUT.mkdir(parents=True, exist_ok=True)
    shutil.copytree(ROOTDIR / 'static', OUT, dirs_exist_ok=True)
    w = lambda p, s: ((OUT / p).parent.mkdir(parents=True, exist_ok=True), (OUT / p).write_text(s))
    w('index.html', home())
    for k in CATS: w(f'{k}/index.html', cat_page(k))
    for t in TOOLS: w(f'{t["slug"]}/index.html', tool_page(t))
    for s in PAGES: w(f'{s}/index.html', info_page(s))
    w('404.html', head('Page Not Found | NEXORA Tools', 'This page does not exist.', '404', '/') .replace('href="/assets', 'href="/assets') + body('/', header('/') + '<main class="wrap"><div class="prose-page"><h1>We Could Not Find That Page</h1><p class="mute" style="margin-top:10px">Search above or go back to the <a href="/">home page</a> to see every tool.</p></div></main>' + footer('/')) + '</body></html>')
    w('search.json', json.dumps([{'n': t['name'], 'u': t['slug'] + '/', 'c': t['cat'], 'cn': CATS[t['cat']][1], 'k': t.get('kw', '') + ' ' + t['desc'], 'p': t.get('pop', 0)} for t in TOOLS], separators=(',', ':')))
    today = datetime.date.today().isoformat()
    urls = [''] + [k + '/' for k in CATS] + [t['slug'] + '/' for t in TOOLS] + [s + '/' for s in PAGES]
    w('sitemap.xml', '<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">' + ''.join(f'<url><loc>{SITE}/{u}</loc><lastmod>{today}</lastmod></url>' for u in urls) + '</urlset>')
    w('robots.txt', f'User-agent: *\nAllow: /\nSitemap: {SITE}/sitemap.xml\n')
    w('CNAME', 'tools.nexorallc.co\n')
    w('.nojekyll', '')
    if ADS_CLIENT: w('ads.txt', f'google.com, {ADS_CLIENT.replace("ca-", "")}, DIRECT, f08c47fec0942fa0\n')
    print(f'Built {len(TOOLS)} tools into {OUT}')
    from collections import Counter; print(dict(Counter(t['cat'] for t in TOOLS)))

if __name__ == '__main__': build()
