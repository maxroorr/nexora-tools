import json
def I(id, label, value='', type='number', **kw):
    d = {'id': id, 'label': label, 'value': value, 'type': type}; d.update(kw); return d
def S(id, label, options, value=None, **kw):
    return I(id, label, value if value is not None else (options[0][0] if isinstance(options[0], (list, tuple)) else options[0]), 'select', options=options, **kw)
def C(slug, name, cat, desc, inputs, run, intro, faq=(), formula='', pop=0, kw='', steps=None, one=False, rel=(), extra='', empty=None):
    cfg = '{inputs:' + json.dumps(inputs) + ',run:' + run + (',empty:' + json.dumps(empty) if empty else '') + '}'
    t = {'slug': slug, 'name': name, 'cat': cat, 'kind': 'calc', 'desc': desc, 'cfg': cfg, 'intro': intro, 'faq': list(faq), 'formula': formula, 'pop': pop, 'kw': kw, 'one': one, 'rel': list(rel), 'extra': extra}
    if steps: t['steps'] = steps
    return t
def T(slug, name, cat, desc, run, intro, opts=(), faq=(), pop=0, kw='', mono=False, sample='', noOutput=False, outLabel=None, inLabel=None, ph=None, file=None, steps=None, rel=()):
    o = {'opts': list(opts), 'mono': mono, 'sample': sample, 'noOutput': noOutput}
    if outLabel: o['outLabel'] = outLabel
    if inLabel: o['inLabel'] = inLabel
    if ph: o['ph'] = ph
    if file: o['file'] = file
    cfg = json.dumps(o)[:-1] + ',run:' + run + '}'
    t = {'slug': slug, 'name': name, 'cat': cat, 'kind': 'text', 'desc': desc, 'cfg': cfg, 'intro': intro, 'faq': list(faq), 'pop': pop, 'kw': kw, 'rel': list(rel), 'one': noOutput is False and False}
    if steps: t['steps'] = steps
    return t
def X(slug, name, cat, desc, html, js, intro, steps, faq=(), pop=0, kw='', libs=(), rel=(), one=True):
    return {'slug': slug, 'name': name, 'cat': cat, 'kind': 'custom', 'desc': desc, 'html': html, 'js': js, 'intro': intro, 'steps': steps, 'faq': list(faq), 'pop': pop, 'kw': kw, 'libs': list(libs), 'rel': list(rel), 'one': one}
