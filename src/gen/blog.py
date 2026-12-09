"""Blog: tool how-to guides, category roundups and hand-written explainers. Every post links to the tools it mentions."""
import re, hashlib, datetime
import blog_data as D

BASE = datetime.date(2026, 12, 9)
DEF_STEPS = {'calc': ['Enter your numbers in the fields.', 'The answer updates instantly as you type.', 'Copy the result or change any value to compare.'],
             'text': ['Type or paste your text into the box.', 'Pick any options you need.', 'Copy or download the result.'],
             'unit': ['Type the value you want to convert.', 'Choose the units you are converting from and to.', 'Read the result, or open the full list to see every unit at once.'],
             'custom': ['Open the tool and add your file or details.', 'Adjust the options until the preview looks right.', 'Download or copy the result.']}

def slugify(s): return re.sub(r'[^a-z0-9]+', '-', s.lower().replace("'", '')).strip('-')[:70].strip('-')
def pick(items, n, seed):
    h = int(hashlib.md5(seed.encode()).hexdigest(), 16); L = list(items); out = []
    while L and len(out) < n: out.append(L.pop(h % len(L))); h //= 7
    return out
def first_sentence(s, lim=160):
    m = re.match(r'(.{40,%d}?[.!?])(\s|$)' % lim, s)
    return m.group(1) if m else s[:lim].rsplit(' ', 1)[0] + '.'


LEADS = {
 'PDF & Documents': ['Working with documents usually means one small job standing between you and sending the file. The {name} handles that job in the browser, so there is nothing to install and nothing to upload.', 'Most people need the {name} only a few times a year, which is exactly why a free tool that needs no account is the practical choice.'],
 'Images': ['A picture often needs one quick fix before it can be posted, printed or uploaded. The {name} does that fix on your own device in a few seconds.', 'You do not need a full photo editor for a single job. The {name} is built for one task and does it without sign-up or watermarks.'],
 'Maths & Study': ['Getting the method right matters as much as the answer. This guide explains what the {name} works out, the idea behind it and how to check the result yourself.', 'Whether it is homework, an exam or a real-world sum, the {name} gives the answer instantly and shows what it is based on.'],
 'Money': ['Small differences in a rate or a term add up to large amounts over time. The {name} lets you see the numbers before you commit.', 'Money decisions are easier when the figures are in front of you. The {name} turns a few inputs into a clear answer you can compare.'],
 'Health & Fitness': ['Health numbers are most useful as a guide to trends. The {name} gives you a quick estimate based on widely used formulas.', 'A few measurements can tell you a lot. The {name} turns them into a figure you can track over time.'],
 'Everyday': ['Some jobs come up again and again in daily life. The {name} is a quick way to get them done without hunting for an app.', 'The {name} is one of those small tools that saves a few minutes every time you need it.'],
 'Writing & Text': ['Cleaning up or checking text by hand is slow and easy to get wrong. The {name} does it in one step, in your browser.', 'Writers, students and marketers all run into the same small text chores. The {name} takes care of one of them instantly.'],
 'Developers': ['Developer chores are small but constant. The {name} runs in the browser, so your data never leaves your machine.', 'When you need a quick answer in the middle of a task, the {name} is faster than writing a script.'],
 'Video & Social': ['Creators spend more time on small production jobs than on the idea itself. The {name} removes one of those jobs.', 'A post or video does better when the details are right. The {name} helps with one of those details, for free.'],
 'Work & Business': ['Professional documents and business numbers do not need expensive software. The {name} gives you a clean result in minutes.', 'Small businesses and job seekers need the same tools as large companies. The {name} is free and needs no account.'],
 'Home & Building': ['Ordering the right quantity saves money and a second trip to the shop. The {name} works it out from a few measurements.', 'Before you buy materials or hire someone, the {name} gives you a figure to plan with.'],
 'Converters': ['Unit conversions come up in recipes, travel, shopping, school and work. This guide gives the formula, a worked example and a ready chart.', 'When two systems of measurement meet, a quick and exact conversion saves mistakes. Here is the formula, an example and a table of common values.'],
}
def auto_title(t):
    n = t['name']; c = t['cat']
    if n.endswith(' Converter') and ' To ' in n:
        x = n[:-10]
        return (f'How To Convert {x} At Today’s Exchange Rate' if c == 'finance' else f'How To Convert {x} Time (With Daylight Saving)' if c == 'date' else f'How To Convert {x}: Formula, Example And Chart')
    if n.endswith(' Calculator'): return f'How To Calculate {n[:-11]}: A Step-By-Step Guide'
    if n.endswith(' Maker'): return f'How To Make A {n[:-6]} Online For Free'
    if n.endswith(' Generator'): return f'{n}: How It Works And How To Use It'
    return f'How To Use The {n}: A Quick Guide'

def make(TOOLS, BY, CATS, e):
    posts = []; root = '../../'
    link = lambda t: f'<a href="{root}{t["slug"]}/">{e(t["name"])}</a>'
    def cta(t): return f'<div class="cta"><div><b>{e(t["name"])}</b><span>{e(t["desc"])}</span></div><a class="btn" href="{root}{t["slug"]}/">Open The Free Tool</a></div>'
    def faq_html(faq): return ''.join(f'<details class="faq"><summary>{e(q)}</summary><p>{e(a)}</p></details>' for q, a in faq)
    # ---- 1. tool guides ----
    def guide(t, title, lead, slug_):
        slug = t['slug']
        tag = D.TAG_OF.get(t['cat'], 'Everyday'); tips, bad = D.TIPS[tag]
        steps = t.get('steps') or DEF_STEPS.get(t.get('kind', 'calc'), DEF_STEPS['calc'])
        intro = t['intro'] if isinstance(t['intro'], list) else [t['intro']]
        rel = [BY[s] for s in t.get('rel', []) if s in BY]
        rel += [x for x in sorted((x for x in TOOLS if x['cat'] == t['cat'] and x is not t and x not in rel), key=lambda x: -x.get('pop', 0))][:5 - len(rel)]
        rel = rel[:5]
        faq = list(t.get('faq', []))[:4] + [(f'Is the {t["name"]} free?', 'Yes. It is free to use, with no sign-up and no limit on how often you use it.'), ('Do I need to install anything?', 'No. It runs in your browser on a phone, tablet or computer.')]
        more = ''.join(f'<p>{e(x)}</p>' for x in intro[1:2])
        html = (f'<p>{e(lead)}</p><p>This guide shows the quickest way to do it with the free {link(t)}, then covers the details that make the result better.</p>{cta(t)}'
                f'<h2>The Short Answer</h2><p>{e(t["desc"])} Open the tool, follow the steps below and you will have the result in under a minute. Nothing is uploaded to a server and there is no account to create.</p>'
                f'<h2>Step By Step</h2><ol>{"".join(f"<li>{e(s)}</li>" for s in steps)}</ol>'
                f'<h2>How It Works</h2><p>{e(intro[0])}</p>{more}' + (f'<p><b>Formula:</b> {e(t["formula"])}</p>' if t.get('formula') else '') + (t.get('extra', '') if t.get('kind') == 'unit' else '') +
                f'<h2>Tips For A Better Result</h2><ul>{"".join(f"<li>{e(x)}</li>" for x in pick(tips, 4, slug))}</ul>'
                f'<h2>Mistakes To Avoid</h2><ul>{"".join(f"<li>{e(x)}</li>" for x in pick(bad, 3, slug + "x"))}</ul>'
                f'<h2>Related Tools</h2><ul>{"".join(f"<li>{link(x)} — {e(x["desc"])}</li>" for x in rel)}</ul>'
                f'<h2>Frequently Asked Questions</h2>{faq_html(faq)}')
        return {'slug': slug_, 'title': title, 'tag': tag, 'html': html, 'faq': faq, 'tools': [slug] + [x['slug'] for x in rel], 'tool': slug, 'cat': t['cat']}
    done = set()
    for line in D.GUIDES.strip().split('\n'):
        if not line.strip(): continue
        slug, title, lead = [x.strip() for x in line.split('|', 2)]
        t = BY.get(slug)
        if not t: continue
        p = guide(t, title, lead, slugify(title)); p['desc'] = first_sentence(lead); p['hand'] = 1; posts.append(p); done.add(slug)
    auto = []
    for t in sorted(TOOLS, key=lambda t: -t.get('pop', 0)):
        if t['slug'] in done or t.get('nog'): continue
        tag = D.TAG_OF.get(t['cat'], 'Everyday'); L = LEADS[tag]
        lead = L[int(hashlib.md5(t['slug'].encode()).hexdigest(), 16) % len(L)].format(name=t['name'])
        p = guide(t, auto_title(t), lead, t['slug'] + '-guide')
        d = f'A step-by-step guide to the free {t["name"]}: what it does, how to use it and tips for an accurate result.'
        p['desc'] = d if len(d) <= 160 else f'How to use the free {t["name"]}, step by step, with tips for a better result.'
        auto.append(p)
    # ---- 2. hand-written explainers ----
    for title, desc, tools, body in D.EXPLAIN:
        out = []; ul = []
        def flush():
            if ul: out.append('<ul>' + ''.join(f'<li>{e(x)}</li>' for x in ul) + '</ul>'); ul.clear()
        for ln in body.strip().split('\n'):
            ln = ln.strip()
            if ln.startswith('- '): ul.append(ln[2:]); continue
            flush()
            if ln.startswith('## '): out.append(f'<h2>{e(ln[3:])}</h2>')
            elif ln: out.append(f'<p>{e(ln)}</p>')
        flush()
        ts = [BY[s] for s in tools if s in BY]
        if ts:
            out.insert(1, cta(ts[0]))
            out.append('<h2>Tools For This Topic</h2><ul>' + ''.join(f'<li>{link(x)} — {e(x["desc"])}</li>' for x in ts) + '</ul>')
        posts.append({'slug': slugify(title), 'title': title, 'desc': desc, 'tag': 'Explained', 'html': ''.join(out), 'tools': [x['slug'] for x in ts], 'hand': 1})
    # ---- 3. category roundups ----
    for k, v in CATS.items():
        ts = sorted((t for t in TOOLS if t['cat'] == k), key=lambda t: -t.get('pop', 0))[:10]
        if len(ts) < 5: continue
        n = sum(1 for t in TOOLS if t['cat'] == k)
        title = f'{len(ts)} Best Free {v[1]} Tools Online (No Sign-Up)'
        items = ''.join(f'<h3>{i + 1}. {link(t)}</h3><p>{e(t["desc"])} {e(first_sentence((t["intro"] if isinstance(t["intro"], list) else [t["intro"]])[0], 220))}</p>' for i, t in enumerate(ts))
        html = (f'<p>{e(v[2])} There are {n} free tools in this category on NEXORA Tools. These {len(ts)} are the ones people open most often, and each one works in your browser without an account.</p>'
                f'<h2>How We Chose</h2><p>The list is ordered by how often each tool is used. Every tool here is free, has no sign-up wall and processes your data on your own device.</p>'
                f'<h2>The List</h2>{items}<h2>See The Rest</h2><p>Browse all <a href="{root}{k}/">{n} {e(v[0])}</a>, or use the search box at the top of the page to jump straight to the one you need.</p>')
        posts.append({'slug': slugify(f'best free {v[1]} tools online'), 'title': title, 'desc': f'The {len(ts)} most used free {v[1].lower()} tools online, with what each one does. No sign-up, no downloads, and your files stay on your device.', 'tag': 'Best Tools', 'html': html, 'tools': [t['slug'] for t in ts[:6]], 'cat': k, 'hand': 1})
    posts.sort(key=lambda p: (0 if p['tag'] == 'Explained' else 2 if p['tag'] == 'Best Tools' else 1))
    seen = set(); out = []
    for i, p in enumerate(posts + auto):
        if p['slug'] in seen: continue
        seen.add(p['slug']); p['date'] = (BASE - datetime.timedelta(days=(i * 7) % 40)).isoformat(); out.append(p)
    return out
