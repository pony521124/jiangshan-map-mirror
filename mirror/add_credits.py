#!/usr/bin/env python3
"""Inject a hidden 'about & credits' panel + small mirror attribution into atlas and world pages."""
from pathlib import Path
import shutil, time

STAMP = time.strftime('%Y%m%dT%H%M%Z')

COMMON_CSS = """
<style id="lm-credits-style">
#lnk-more-contact{display:none!important}
.lm-credit-chip{position:fixed;left:10px;bottom:8px;z-index:30;font:11px/1.4 -apple-system,BlinkMacSystemFont,"Segoe UI","PingFang SC","Microsoft YaHei",sans-serif;color:#7a6a4a;background:rgba(255,251,238,.82);border:1px solid rgba(190,170,120,.4);border-radius:999px;padding:3px 10px;text-decoration:none;opacity:.72;backdrop-filter:blur(4px)}
.lm-credit-chip:hover{opacity:1}
#lm-credits-dialog{border:0;border-radius:22px;padding:0;max-width:min(92vw,680px);width:680px;background:#fffdf7;color:#33270f;box-shadow:0 30px 90px rgba(60,40,0,.28)}
#lm-credits-dialog::backdrop{background:rgba(40,28,8,.42);backdrop-filter:blur(2px)}
#lm-credits-dialog .lmc-head{display:flex;align-items:center;justify-content:space-between;gap:12px;padding:20px 24px 14px;border-bottom:1px solid #f0e3c4;background:linear-gradient(135deg,#fff4cc,#fffdf7)}
#lm-credits-dialog .lmc-head h2{margin:0;font-size:19px;letter-spacing:.04em}
#lm-credits-dialog .lmc-close{border:0;background:#f7ecd0;color:#7a5a16;width:34px;height:34px;border-radius:50%;font-size:19px;line-height:1;cursor:pointer}
#lm-credits-dialog .lmc-body{padding:18px 24px 22px;max-height:min(72vh,620px);overflow:auto;font-size:13.5px;line-height:1.8}
#lm-credits-dialog h3{margin:18px 0 6px;font-size:14px;color:#8a5b00;letter-spacing:.06em}
#lm-credits-dialog h3:first-child{margin-top:0}
#lm-credits-dialog p{margin:6px 0}
#lm-credits-dialog ul{margin:6px 0;padding-left:20px}
#lm-credits-dialog li{margin:4px 0}
#lm-credits-dialog a{color:#a86a00;text-decoration:underline;text-underline-offset:2px}
#lm-credits-dialog .lmc-note{background:#fff7dd;border:1px solid #f0dfae;border-radius:12px;padding:10px 13px;color:#6b531c;font-size:12.5px}
#lm-credits-dialog .lmc-foot{margin-top:16px;padding-top:12px;border-top:1px solid #f0e3c4;color:#9b8555;font-size:12px}
@media (max-width:640px){#lm-credits-dialog{width:calc(100vw - 20px);border-radius:18px}#lm-credits-dialog .lmc-body{padding:14px 16px 18px;max-height:76vh}#lm-credits-dialog .lmc-head{padding:16px 16px 12px}.lm-credit-chip{font-size:10px;padding:2px 8px}}
</style>
"""

COMMON_JS = """
<script id="lm-credits-script">
(function(){
  function openCredits(ev){ if(ev) ev.preventDefault(); var d=document.getElementById('lm-credits-dialog'); if(!d) return; if(d.open) d.close(); else { try{ d.showModal(); }catch(e){ d.setAttribute('open',''); } } }
  document.addEventListener('click', function(ev){
    var t=ev.target.closest ? ev.target.closest('#lnk-more-credits, #lm-open-credits, .lm-credit-chip') : null;
    if(t){ openCredits(ev); }
  });
  document.addEventListener('keydown', function(ev){
    if(ev.key!=='Escape') return;
    var d=document.getElementById('lm-credits-dialog');
    if(d && d.open){ ev.preventDefault(); ev.stopPropagation(); d.close(); }
  }, true);
  var d=document.getElementById('lm-credits-dialog');
  if(d){ d.addEventListener('click', function(ev){ if(ev.target===d) d.close(); }); }
})();
</script>
"""

ATLAS_DIALOG = """
<dialog id="lm-credits-dialog" aria-labelledby="lmc-title">
  <div class="lmc-head"><h2 id="lmc-title">关于与致谢</h2><button class="lmc-close" type="button" aria-label="关闭" data-lmc-close>×</button></div>
  <div class="lmc-body">
    <p class="lmc-note">本站是家庭内部使用的非官方镜像，仅供家里小朋友学习历史使用，不收费，也不代表官方站点。</p>
    <h3>原项目与作者</h3>
    <ul>
      <li><strong>江山时序 Jiangshan Atlas</strong> — 作者 DeanChensj，交互式中国历史地图时间轴。</li>
      <li>开源协议：GNU GPL-3.0（代码与项目自行整理的数据）。</li>
      <li>原仓库：<a href="https://github.com/DeanChensj/jiangshan-map" target="_blank" rel="noopener noreferrer">github.com/DeanChensj/jiangshan-map</a></li>
      <li>官方站：<a href="https://deanchen.me/jiangshan-map/" target="_blank" rel="noopener noreferrer">deanchen.me/jiangshan-map</a></li>
    </ul>
    <h3>数据来源与许可</h3>
    <ul>
      <li>政权疆域轮廓以 aourednik/historical-basemaps（GPL-3.0）为起点，后依据史籍手工重绘。</li>
      <li>现代省界：DataV GeoAtlas（按原条款，本项目镜像不包含）。</li>
      <li>河流、湖泊、周边国家：公有领域数据；地形晕渲基于 AWS Terrain Tiles（SRTM / GMTED2010 / ETOPO1）。</li>
      <li>古琴录音：Wikimedia Commons（《流水》《平沙落雁》《阳关三叠》《醉渔唱晚》《酒狂》），公有领域。</li>
      <li>郡/州/府级边界源自 CHGIS V6 与 Robert M. Hartwell China Historical GIS，<strong>不适用 GPL-3.0、不得再分发</strong>，本家庭镜像已将其完整剥离，未包含在页面中。</li>
    </ul>
    <h3>本家庭镜像做了什么</h3>
    <ul>
      <li>使用上游 v1.7.0 版本，去掉不能再分发的郡/州/府边界图层和现代省界数据。</li>
      <li>关闭在线反馈接口，去掉外部字体/CDN 依赖，页面不被搜索引擎收录。</li>
      <li>增加家庭登录密码页、黄色开场动画和这个致谢面板。</li>
    </ul>
    <div class="lmc-foot">Copyright © 2026 DeanChensj。除注明例外，采用 GPL-3.0（见站点 LICENSE）。</div>
  </div>
</dialog>
<a class="lm-credit-chip" id="lm-open-credits" href="#about-credits">非官方家庭镜像 · 江山时序 v1.7.0 · 致谢</a>
"""

WORLD_DIALOG = """
<dialog id="lm-credits-dialog" aria-labelledby="lmc-title">
  <div class="lmc-head"><h2 id="lmc-title">关于与致谢</h2><button class="lmc-close" type="button" aria-label="关闭" data-lmc-close>×</button></div>
  <div class="lmc-body">
    <p class="lmc-note">本站是家庭内部使用的非官方镜像，仅供家里小朋友学习世界历史使用，不收费，也不代表官方站点。</p>
    <h3>原项目与作者</h3>
    <ul>
      <li><strong>江山时序 Jiangshan Atlas</strong> — 原作者 DeanChensj，交互式中国历史地图时间轴。</li>
      <li><strong>世界时序 · Jiangshan World Atlas</strong> — 世界历史扩展由 huang16s / Geeprox 等贡献者在原项目基础上二次开发；本镜像采用 Geeprox 的版本。</li>
      <li>开源协议：GNU GPL-3.0（代码与项目原创内容）。</li>
      <li>原仓库：<a href="https://github.com/DeanChensj/jiangshan-map" target="_blank" rel="noopener noreferrer">DeanChensj/jiangshan-map</a> · <a href="https://github.com/huang16s/jiangshan-map-world" target="_blank" rel="noopener noreferrer">huang16s/jiangshan-map-world</a> · <a href="https://github.com/Geeprox/jiangshan-map" target="_blank" rel="noopener noreferrer">Geeprox/jiangshan-map</a></li>
      <li>官方站：<a href="https://deanchen.me/jiangshan-map/" target="_blank" rel="noopener noreferrer">deanchen.me/jiangshan-map</a></li>
    </ul>
    <h3>数据、字体与许可</h3>
    <ul>
      <li>世界历史疆域：Seshat Cliopatria v0.2.1 / 5f433377（<a href="https://creativecommons.org/licenses/by/4.0/" target="_blank" rel="noopener noreferrer">CC BY 4.0</a>；数据论文 DOI: 10.1038/s41597-025-04516-9）。</li>
      <li>中国历史疆域、年表与原始疆域几何：沿用江山时序，GPL-3.0，署名 DeanChensj。</li>
      <li>现代陆地/海岸线参照：Natural Earth 1:110m / 1:50m（公有领域）。</li>
      <li>中文参考名称：Wikidata 标签快照（CC0）与常见译名整理。</li>
      <li>地图渲染库：D3 7.9.0（ISC 许可）；字体：Ma Shan Zheng（SIL OFL 1.1），本地子集随项目分发。</li>
      <li><strong>不含</strong>：CHGIS 郡/州/府级边界（仅学术非商业、不得再分发）与 DataV 现代省界数据。</li>
    </ul>
    <h3>本家庭镜像做了什么</h3>
    <ul>
      <li>使用 Geeprox 世界版（上游版本 ab7a71ff）并剥离受限图层、去掉现代省界与外部依赖。</li>
      <li>页面不被搜索引擎收录；中国地图链接指向较新的家庭镜像；增加家庭登录密码页与这个致谢面板。</li>
    </ul>
    <div class="lmc-foot">Copyright © 2026 DeanChensj、huang16s、Geeprox 及贡献者。代码采用 GPL-3.0；第三方数据与素材遵循各自许可，详见上方链接。</div>
  </div>
</dialog>
<a class="lm-credit-chip" id="lm-open-credits" href="#about-credits">非官方家庭镜像 · 世界时序 · 致谢</a>
"""

def add(path, dialog, extra_patch=None):
    p = Path(path)
    s = p.read_text()
    if 'id="lm-credits-dialog"' in s:
        print('already patched', path); return
    s = s.replace('</body>', COMMON_CSS + dialog + COMMON_JS + '\n</body>', 1)
    if extra_patch:
        s = extra_patch(s)
    p.write_text(s)
    print('patched', path)

# ---- atlas ----
atlas = Path('/opt/services/jiangshan-atlas/current/index.html')
shutil.copy2(atlas, f'/opt/services/jiangshan-atlas/backups/index-before-credits-{STAMP}.html')

def atlas_extra(s):
    # Hide the dead feedback/mailto entry and add our credits item in its place.
    s = s.replace('<style>', '<style>\n    #lnk-more-contact{display:none!important}', 1)
    anchor = '        <a id="lnk-more-guide"'
    item = '''        <button id="lnk-more-credits" class="more-pop-link" type="button" role="menuitem">
          <svg class="btn-svg" viewBox="0 0 16 16" width="14" height="14" aria-hidden="true"><circle cx="8" cy="8" r="6.2" fill="none" stroke="currentColor" stroke-width="1.35"/><path d="M8 4.6v.2M8 7.2v4.2" stroke="currentColor" stroke-width="1.5" stroke-linecap="round"/></svg>
          <span class="more-link-text"><span class="more-link-title">关于与致谢</span><span class="more-link-sub">开源项目、作者与数据来源</span></span>
        </button>
'''
    choose_item = '''        <a id="lnk-more-choose" class="more-pop-link" role="menuitem" href="/welcome.html">
          <svg class="btn-svg" viewBox="0 0 16 16" width="14" height="14" aria-hidden="true"><path d="M2.2 4.2 6 2.8l4 1.4 3.8-1.4v9L10 13.2 6 11.8l-3.8 1.4z" fill="none" stroke="currentColor" stroke-width="1.25" stroke-linejoin="round"/><path d="M6 2.8v9M10 4.2v9" fill="none" stroke="currentColor" stroke-width="1.2"/></svg>
          <span class="more-link-text"><span class="more-link-title">切换地图</span><span class="more-link-sub">世界时序 / 中国历史地图</span></span>
        </a>
'''
    if anchor in s:
        s = s.replace(anchor, choose_item + item + anchor, 1)
    return s

add(atlas, ATLAS_DIALOG, atlas_extra)

# ---- world ----
world = Path('/opt/services/jiangshan-world/current/world/index.html')
backup_dir = Path('/opt/services/jiangshan-world/backups'); backup_dir.mkdir(parents=True, exist_ok=True)
shutil.copy2(world, backup_dir / f'world-index-before-credits-{STAMP}.html')

def world_extra(s):
    btn = '<button id="lm-more-btn" type="button" aria-label="更多与致谢" title="关于与致谢" style="border:1px solid rgba(120,90,40,.28);background:rgba(255,252,242,.7);color:#5b4416;border-radius:999px;padding:4px 10px;font:inherit;cursor:pointer">⋯</button>'
    # Insert before </nav> of the world header (only the first world-nav)
    marker = '<a id="friday-link" href="/" hidden>← Friday</a></nav>'
    repl = '<a id="friday-link" href="/" hidden>← Friday</a>' + btn.replace('id="lm-more-btn"', 'id="lm-more-btn"') + '</nav>'
    if marker in s:
        s = s.replace(marker, repl, 1)
    navlink = '<a href="/welcome.html" title="回到地图选择页">选地图</a>'
    if '<a href="/welcome.html"' not in s:
        s = s.replace('<a id="china-link"', navlink + '<a id="china-link"', 1)
    # clicking the more button opens credits dialog
    script = """<script>(function(){var b=document.getElementById('lm-more-btn');var d=document.getElementById('lm-credits-dialog');if(b&&d){b.addEventListener('click',function(){(d.open?d.close():d.showModal());});}}())</script>"""
    s = s.replace('</body>', script + '</body>', 1)
    return s

add(world, WORLD_DIALOG, world_extra)

# close buttons in dialog need handler (common JS didn't bind data-lmc-close)
for path in ['/opt/services/jiangshan-atlas/current/index.html', '/opt/services/jiangshan-world/current/world/index.html']:
    p = Path(path); s = p.read_text()
    if 'data-lmc-close]' not in s:
        s = s.replace("if(d){ d.addEventListener('click', function(ev){ if(ev.target===d) d.close(); }); }",
                      "if(d){ d.addEventListener('click', function(ev){ if(ev.target===d || (ev.target.closest && ev.target.closest('[data-lmc-close]'))) d.close(); }); }")
        p.write_text(s)
print('done')
