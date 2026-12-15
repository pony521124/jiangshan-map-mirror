# 江山时序 · 世界时序 家庭非官方镜像改动说明

本 Fork 基于 [Geeprox/jiangshan-map](https://github.com/Geeprox/jiangshan-map)（提交 `ab7a71ff`，GPL-3.0；其中国历史部分来自 [DeanChensj/jiangshan-map](https://github.com/DeanChensj/jiangshan-map)）。仅用于家庭非商业使用。

线上镜像：https://atlas.lingyuemax.com/world-atlas/world/ （需要家庭密码访问，非官方站点）
官方站：https://deanchen.me/jiangshan-map/

## 本镜像的改动（均由 `mirror/` 中的脚本生成）

1. `mirror/build_world.py`：从上游源码构建静态站点时：
   - 剥离 **CHGIS 郡/州/府边界**（不适用 GPL-3.0、不得再分发）与 DataV 现代省界数据；
   - 关闭原项目外部反馈/字体依赖，添加 `noindex` / `no-referrer` 与镜像来源说明；
   - 生成 `version.json` 记录上游版本。
2. `mirror/add_credits.py`：在世界时序页面右上角“…”菜单加入“关于与致谢”，列明原项目、作者、GPL-3.0 协议、Cliopatria（CC BY 4.0）、Natural Earth（公有领域）、Wikidata（CC0）、D3（ISC）、Ma Shan Zheng（SIL OFL 1.1）等来源与许可；并为两个页面加上“非官方家庭镜像”来源小标。

`mirror/add_credits.py` 同时把页面的“选地图”链接指向 `/welcome.html`（选择页源码在私有仓库 `lingyuemax-portal` 的 `login/gate/welcome.html`）。

`mirror/` 之外的文件保持上游版本原样。原项目的 LICENSE、README 与署名随仓库保留。
