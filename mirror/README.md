# 江山时序 · 家庭非官方镜像改动说明

本 Fork 基于 [DeanChensj/jiangshan-map](https://github.com/DeanChensj/jiangshan-map) v1.7.0（GPL-3.0），仅用于家庭非商业使用。

线上镜像：https://atlas.lingyuemax.com/ （需要家庭密码访问，非官方站点）
官方站：https://deanchen.me/jiangshan-map/

## 本镜像的改动（均由 `mirror/` 中的脚本生成）

1. `mirror/builder.py`：从上游源码构建静态站点时：
   - 剥离 **CHGIS 郡/州/府边界** 图层（该图层不适用 GPL-3.0，不得再分发）；
   - 剥离 DataV 现代省界轮廓数据；
   - 关闭原项目在线反馈接口；
   - 添加 `noindex` / `no-referrer`，增加镜像来源注释与 `version.json`；
   - 去掉外部字体 CDN 依赖。
2. `mirror/add_credits.py`：在页面“…”菜单增加“关于与致谢”面板与页面角落的来源小标，列明原作者、协议、数据来源与我们的改动；隐藏失效的反馈入口。

`mirror/add_credits.py` 同时把…菜单的“切换地图”指向 `/welcome.html`（选择页源码在私有仓库 `lingyuemax-portal` 的 `login/gate/welcome.html`）。

`mirror/` 之外的文件保持上游 v1.7.0 原样。原项目的 LICENSE、README 与署名随仓库保留。
