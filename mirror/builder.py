from pathlib import Path
import json,re,hashlib,shutil
src=Path('/tmp/atlas-work')
out=Path('/tmp/atlas-release')
out.mkdir(exist_ok=True)
for p in ['index.html','manifest.webmanifest','favicon.ico','LICENSE','README_ZH.md','README.md','css','js','assets']:
 a=src/p
 if a.is_dir(): shutil.copytree(a,out/p,dirs_exist_ok=True,ignore=shutil.ignore_patterns('hero_demo_*.webp','preview_*.webp'))
 elif a.exists(): shutil.copy2(a,out/p)
dec=json.JSONDecoder()
removed=0
for p in [out/'js/atlas_boot.js',out/'js/atlas_snapshots.js',*sorted((out/'js/snapshots').glob('*.js'))]:
 t=p.read_text(); start=t.index('const D = ')+len('const D = ')
 d,n=dec.raw_decode(t[start:])
 assert set(d)=={'r','f','d'}
 used=set()
 for key,v in d['d'].items():
  if isinstance(v,list):
   assert key=='neighbors'
   used.update(v); continue
  removed+=len(v.pop('prefectures',[]))
  v.pop('prefRef',None)
  for k in ['polities','regions']: used.update(v.get(k,[]))
 features=sorted(used); fi={i:j for j,i in enumerate(features)}; rings=set()
 def ring_ids(shape,cb):
  if '_p' in shape: shape['_p']=[cb(x) for x in shape['_p']]
  if '_m' in shape: shape['_m']=[[cb(x) for x in a] for a in shape['_m']]
 def collect(i):rings.add(i);return i
 d['f']=[d['f'][i] for i in features]
 for f in d['f']:
  if f.get('shape'):ring_ids(f['shape'],collect)
 ids=sorted(rings);ri={i:j for j,i in enumerate(ids)};d['r']=[d['r'][i] for i in ids]
 for f in d['f']:
  if f.get('shape'):ring_ids(f['shape'],ri.__getitem__)
 for k,v in d['d'].items():
  if isinstance(v,list):d['d'][k]=[fi[i] for i in v]
  else:
   for name in ['polities','regions']:
    if name in v:v[name]=[fi[i] for i in v[name]]
 p.write_text(t[:start]+json.dumps(d,ensure_ascii=False,separators=(',',':'))+t[start+n:])
p=out/'js/china_geo_data.js';t=p.read_text()
a,b=t.index('  const ARCS'),t.index('  const HR =')
t=t[:a]+'  window.PROVINCE_OUTLINES = [];\n'+t[b:]
p.write_text(t)
p=out/'index.html'; t=p.read_text()
t=re.sub(r'^.*<link data-font-href=.*\n','',t,flags=re.M)
t=t.replace('<head>','<head>\n  <meta name="robots" content="noindex, nofollow" />\n  <meta name="referrer" content="no-referrer" />',1)
t=t.replace('<body>','<body>\n<!-- 江山时序非官方镜像，源项目 https://github.com/DeanChensj/jiangshan-map -->',1)
t=re.sub(r'(<label class="layer-chip">)(<input type="checkbox" id="chk-provinces" checked)',r'\1\2 disabled',t)
p.write_text(t)
p=out/'js/atlas_feedback.js'
p.write_text(p.read_text().replace("https://feedback.deanchen.me","/jiangshan-feedback-disabled"))
(out/'robots.txt').write_text('User-agent: *\nDisallow: /\n')
(out/'version.json').write_text(json.dumps({'project':'jiangshan-map','upstream':'v1.7.0','distribution':'family-mirror','excluded':['CHGIS county prefecture boundaries','DataV modern province outlines'],'upstream_archive_sha256':'72594554e146539558226065c0d835c52fa206b53180977a373275d18e9496f0'},ensure_ascii=False)+'\n')
print('removed layer references',removed,'release bytes',sum(p.stat().st_size for p in out.rglob('*') if p.is_file()))
import subprocess
subprocess.run(['node','scripts/build_seo_topics.js','--html-only'],cwd=src,check=True)
shutil.copytree(src/'topics',out/'topics',dirs_exist_ok=True)
for p in (out/'topics').glob('*.html'):
 s=p.read_text()
 s=re.sub(r'<link[^>]+(?:fonts\.googleapis\.com|fonts\.gstatic\.com|fonts\.loli\.net)[^>]*>', '', s)
 p.write_text(s)
p=out/'js/app.js'; s=p.read_text(); p.write_text(s.replace('https://fonts.loli.net','/jiangshan-fonts-disabled'))
print('release with articles bytes',sum(p.stat().st_size for p in out.rglob('*') if p.is_file()))
