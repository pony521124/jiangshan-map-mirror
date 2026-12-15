#!/usr/bin/env python3
"""Build a sanitized family mirror of Geeprox/jiangshan-map (world edition)."""
import json, re, shutil, sys
from pathlib import Path

SRC = Path('/opt/services/jiangshan-world/src')
OUT = Path(sys.argv[1] if len(sys.argv) > 1 else '/opt/services/jiangshan-world/releases/v1-world-20261215/site')
if OUT.exists():
    shutil.rmtree(OUT)
OUT.mkdir(parents=True)

COPY = ['index.html', 'css', 'js', 'assets', 'topics', 'world',
        'manifest.webmanifest', 'LICENSE', 'README.md', 'README_ZH.md', 'robots.txt']
for name in COPY:
    a = SRC / name
    if not a.exists():
        print('missing', name); continue
    if a.is_dir():
        shutil.copytree(a, OUT / name, dirs_exist_ok=True,
                        ignore=shutil.ignore_patterns('hero_demo_*.webp', 'preview_*.webp'))
    else:
        shutil.copy2(a, OUT / name)

# 1. Strip CHGIS prefecture features from the embedded China bundles.
removed = 0
for rel in ['js/atlas_boot.js', 'js/atlas_snapshots.js']:
    p = OUT / rel
    t = p.read_text()
    marker = 'const D = '
    start = t.index(marker) + len(marker)
    dec = json.JSONDecoder()
    d, n = dec.raw_decode(t[start:])
    assert set(d) == {'r', 'f', 'd'}, (rel, set(d))
    used = set()
    for key, v in d['d'].items():
        if isinstance(v, list):
            assert key == 'neighbors', (rel, key)
            used.update(v); continue
        removed += len(v.pop('prefectures', []))
        v.pop('prefRef', None)
        for k in ['polities', 'regions']:
            used.update(v.get(k, []))
    features = sorted(used)
    fi = {i: j for j, i in enumerate(features)}
    rings = set()
    def ring_ids(shape, cb):
        if '_p' in shape: shape['_p'] = [cb(x) for x in shape['_p']]
        if '_m' in shape: shape['_m'] = [[cb(x) for x in arr] for arr in shape['_m']]
    def collect(i):
        rings.add(i); return i
    d['f'] = [d['f'][i] for i in features]
    for f in d['f']:
        if f.get('shape'):
            ring_ids(f['shape'], collect)
    ids = sorted(rings)
    ri = {i: j for j, i in enumerate(ids)}
    d['r'] = [d['r'][i] for i in ids]
    for f in d['f']:
        if f.get('shape'):
            ring_ids(f['shape'], ri.__getitem__)
    for k, v in d['d'].items():
        if isinstance(v, list):
            d['d'][k] = [fi[i] for i in v]
        else:
            for name in ['polities', 'regions']:
                if name in v:
                    v[name] = [fi[i] for i in v[name]]
    p.write_text(t[:start] + json.dumps(d, ensure_ascii=False, separators=(',', ':')) + t[start + n:])
print('removed prefecture layer references:', removed)

# 2. Blank the DataV modern province outline layer (not redistributable here).
p = OUT / 'js/china_geo_data.js'
t = p.read_text()
lines = t.splitlines(keepends=True)
changed = False
for i, line in enumerate(lines):
    if line.lstrip().startswith('const P = '):
        lines[i] = '  const P = [];\n'
        changed = True
assert changed, 'const P line not found'
t = ''.join(lines).replace('window.PROVINCE_OUTLINES = P;', 'window.PROVINCE_OUTLINES = [];')
p.write_text(t)

# 3. Mirror marks, noindex, no-referrer.
comment = '<!-- 江山时序·世界时序 非官方家庭镜像；原项目 https://github.com/DeanChensj/jiangshan-map 与 https://github.com/Geeprox/jiangshan-map -->'
for rel in ['index.html', 'world/index.html']:
    p = OUT / rel
    s = p.read_text()
    if 'name="robots"' not in s:
        s = s.replace('<head>', '<head>\n  <meta name="robots" content="noindex, nofollow" />\n  <meta name="referrer" content="no-referrer" />', 1)
    if rel == 'index.html':
        s = s.replace('<body>', '<body>\n' + comment, 1)
    else:
        s = s.replace('<body', comment + '\n<body', 1) if '<body' in s else s
    p.write_text(s)

# 4. World page's "中国地图" link should point at our newer China mirror.
p = OUT / 'world/index.html'
s = p.read_text()
s = s.replace('id="china-link" href="../?year=741&amp;lang=zh"', 'id="china-link" href="https://atlas.lingyuemax.com/"')
p.write_text(s)

# 5. Remove external font/CDN remnants if present.
for p in OUT.rglob('*.html'):
    s = p.read_text(errors='replace')
    ns = re.sub(r'<link[^>]+(?:fonts\.googleapis\.com|fonts\.gstatic\.com|fonts\.loli\.net)[^>]*>', '', s)
    if ns != s:
        p.write_text(ns)
for p in [OUT / 'js/app.js']:
    if p.exists():
        s = p.read_text()
        p.write_text(s.replace('https://fonts.loli.net', '/jiangshan-fonts-disabled'))

(OUT / 'robots.txt').write_text('User-agent: *\nDisallow: /\n')
(OUT / 'version.json').write_text(json.dumps({
    'project': 'jiangshan-map-world',
    'upstream': 'Geeprox/jiangshan-map@ab7a71ff',
    'base_upstream': 'DeanChensj/jiangshan-map@c4afe439',
    'distribution': 'family-mirror',
    'excluded': ['CHGIS county prefecture boundaries', 'DataV modern province outlines'],
}, ensure_ascii=False) + '\n')
print('built', OUT, 'bytes', sum(f.stat().st_size for f in OUT.rglob('*') if f.is_file()))
