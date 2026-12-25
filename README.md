# 在线工程计算工具箱 · Engineering Calculator

> **🌐 在线使用：<https://engcalculator.work/>**
>
> 免费、免注册、打开即用 —— 面向建筑结构、工艺设计、机械与材料从业者的在线工程计算工具站。
> 全部计算在浏览器本地完成，不上传任何数据。

---

## 简介

**在线工程计算工具箱**（engcalculator.work）是一个纯静态、零依赖的网页版工程计算工具集合。
把日常设计里最常用的一大堆零散小工具——科学计算器、单位换算、截面特性、简支梁内力、
钢材理论重量、几何面积体积、型钢规格表——收进同一个站点，**一项功能一个独立网址**，
收藏夹、微信、图纸会审群里都能直接发链接。

针对国内工程习惯做了本地化：单位默认公制（mm / cm / m、kN、kg、MPa），
型钢规格严格对齐 **GB/T 11263—2024**，钢材密度按 **7.85 g/cm³** 计算，
界面支持中文 / English 切换。

| 项目 | 说明 |
| --- | --- |
| 在线地址 | <https://engcalculator.work/> |
| 站点规模 | 59 个页面（首页 + 栏目页 + 功能页 + 教学页 + 关于 / 隐私） |
| 开放数据 | [`data/steel-database.csv`](data/steel-database.csv) — 3664 行 / 25 类国标型材数据库 |
| 技术形态 | 纯静态 HTML / CSS / JavaScript，无框架、无构建、无后端 |
| 数据存储 | 无。所有计算在浏览器端实时完成 |
| 托管 | 腾讯云 EdgeOne Makers（全球边缘加速 + HTTPS） |
| 适配 | 桌面 / 平板 / 手机响应式，深色毛玻璃 UI |

---

## 功能一览

### 🧮 科学计算器 — [/scientific/](https://engcalculator.work/scientific/)
四则运算、括号、乘方、开方、阶乘、三角函数与反三角函数、自然对数与常用对数；
角度制 / 弧度制一键切换；支持键盘输入、回车自动补右括号、表达式历史。

### ⚙️ 工程计算器 — [/engineering/](https://engcalculator.work/engineering/)

| 工具 | 网址 | 说明 |
| --- | --- | --- |
| 单位换算 | `/engineering/unit-conversion/` | 长度、面积、体积、质量、力、压力、力矩等常用工程单位互转 |
| 截面几何特性 | `/engineering/section-properties/` | 矩形、圆形、圆环、工字形等截面的面积 A、惯性矩 I、抵抗矩 W、回转半径 i |
| 简支梁计算 | `/engineering/simply-supported-beam/` | 4 种荷载叠加、支座反力、剪力、弯矩、挠度 |
| 构件应力验算 | `/engineering/stress-check/` | 轴向应力、弯曲应力、长细比轴压稳定 φ（GB 50017—2017 附录 D） |
| 回转半径与长细比 | `/engineering/radius-of-gyration-calculator/` | 9 类截面回转半径、最小主轴回转半径、长细比验算与允许最大计算长度 |
| 几何构造分析（教学） | `/engineering/geometric-construction-analysis/` | 二元体、两刚片/三刚片规则图解 |
| 影响线（教学） | `/engineering/influence-line/` | 简支梁反力、弯矩、剪力影响线图解 |

### 📐 几何计算器 — [/geometry/](https://engcalculator.work/geometry/)

29 项常用几何量计算，每项配**参数标注示意图**，看清哪个是 r、哪个是 h 再填数：

- **平面图形**：正方形、矩形、三角形、平行四边形、梯形、菱形、圆、圆环、扇形
  —— 各自的面积与周长分项计算
- **立体图形**：正方体、长方体、圆柱、圆锥、圆台
  —— 表面积（含侧面积）、体积分项计算

> 顶部为**横向平铺按钮导航**，29 项一键切换，不需要下拉菜单翻找。

### 🧱 型钢规格表（GB/T 11263—2024）— 几何计算器栏目下

工程上真正会天天翻的三张表，全部做成可搜索的网页表格：

| 规格表 | 网址 | 数据行数 |
| --- | --- | --- |
| H 型钢截面公称尺寸、截面面积、理论重量及截面特性 | `/geometry/h-beam-size-list/` | 431 行（含 113 个 △ 基准规格） |
| HK 型钢截面公称尺寸、截面面积、理论重量及截面特性 | `/geometry/hk-beam-size-list/` | 378 行 |
| 剖分 T 型钢截面公称尺寸、截面面积、理论重量及截面特性 | `/geometry/t-beam-size-list/` | 80 行 |

共 **889 行**规格数据，列含：截面公称尺寸（H×B、t₁、t₂、r）、截面面积 A、
理论重量、惯性矩 Ix/Iy、截面模数 Wx/Wy、回转半径 ix/iy。
支持**关键字筛选**与**「只看 △ 基准规格」**开关，表头滚动吸顶，长表也不迷路。

### 🧪 材料计算器 — [/materials/](https://engcalculator.work/materials/)

| 工具 | 网址 | 说明 |
| --- | --- | --- |
| 钢材理论重量 | `/materials/steel-weight/` | 按规格与长度算钢材理论重量（密度 7.85 g/cm³） |
| 钢材重量速查 | `/materials/steel-weight-lookup/` | 9 大类常用规格线性重量、总重 / 吨 / 市斤 / 磅速查 |
| 国标型材数据库 | `/materials/steel-database/` | 25 类 3664 行型钢检索、收藏、单位切换与 CSV 导出 |
| 密度重量体积换算 | `/materials/density-conversion/` | 已知密度，在质量 / 体积 / 尺寸之间互算，内置 12 种常用工程材料 |

> 另含 9 个型钢截面计算器（H / 工字 / 槽 / 角 / C / Z / 圆管 / 矩形管 / 圆钢），支持移轴惯性矩与镀锌系数；结果可一键导出 A4 计算书，常用页附常见错误 FAQ。

---

## 📊 开放数据集：3664 行国标型材数据库

把全站最核心的型钢数据单独导出成一份 CSV，方便在 Excel、Python、CAD 二次开发或招投标清单中直接复用：

| 入口 | 地址 |
| --- | --- |
| **在线交互查询** | <https://engcalculator.work/materials/steel-database/> |
| **GitHub CSV 文件** | [`data/steel-database.csv`](data/steel-database.csv) |
| **Raw 直接下载** | <https://raw.githubusercontent.com/baizhengyong6-ui/jisuanqizaixian/main/data/steel-database.csv> |

- **规模**：25 个类别、**3664 行**规格（标准表原文 939 行 + 按国标公称尺寸理论计算 2725 行），编码 UTF-8 with BOM，Excel 双击不乱码。
- **覆盖类别**：热轧 H / HK / 剖分 T 型钢、工字钢、槽钢、等边/不等边角钢、C/Z 型钢、高频焊接薄壁 H 型钢、无缝/焊接钢管、方/矩形空心型钢、圆/方/扁/六角/八角钢、钢板与花纹板、带肋钢筋、钢轨、钢丝绳、矿用 U 型钢。
- **字段（18 列）**：类别代码、类别、型号、规格尺寸、执行标准、截面面积 A (cm²)、惯性矩 Ix/Iy (cm⁴)、回转半径 ix/iy (cm)、截面模数 Wx/Wy (cm³)、重心距 Cx/Cy (cm)、单位重量与单位、外表面积 (m²/m)、数据来源（标准表 / 理论计算）。
- **口径说明**：标注 `标准表` 的行直接取自 GB/T 11263—2024 等现行标准表原文；标注 `理论计算` 的行按国标公称尺寸，用与本站截面计算器同源的几何引擎计算（钢材密度 7850 kg/m³）。正式设计请以现行规范原文与注册工程师复核为准。

---

## 站点特点

- **一项功能一个独立网址**：`/geometry/cone-volume/` 这样的干净路径，方便分享、收藏、被搜索引擎收录。
- **计算过程透明**：每个计算器下方给出所用公式与一组代入算例，结果可手工复核。
- **无需安装、无需登录**：没有 App、没有注册、没有广告弹窗，手机浏览器同样可用。
- **完全离线可用**：断网状态下已缓存的页面照样能算（计算全部由本地 JS 完成）。
- **SEO 友好**：`sitemap.xml` 只列规范网址（不含 `?lang=`）、`robots.txt`、canonical、可见 H1、BreadcrumbList 与鑫垚设计的 Organization（含 logo）、FAQ、1200×630 `og-image.png`、`favicon.ico`、`apple-touch-icon.png`。界面多语言仍由浏览器切换，不生成单独收录页。
- **深色工业风 UI**：`#121622` 深色基底 + 蓝紫主色 + 毛玻璃面板，长时间盯屏幕不刺眼。

---

## 目录结构

```text
.
├── index.html                  # 首页（科学计算器 + 全站导航）
├── style.css                   # 全站样式（深色毛玻璃主题）
├── app.js                      # 计算逻辑、几何切换、多语言绑定
├── i18n.js                     # 中英文文案表
├── section-calc.js             # 9 类型钢截面几何引擎（含主轴惯性矩计算）
├── radius-calc.js              # 回转半径与长细比验算
├── steel-table.js              # 型钢规格表筛选（关键字 / △ 基准规格）
├── steel-db.js                 # 3664 行型材数据库检索 / 收藏 / 导出
├── weight-lookup.js            # 钢材重量速查
├── steel-database-data.js      # 站点用型材库数据（window.STEEL_DB）
├── weight-lookup-data.js       # 站点用速查子集
│
├── data/
│   └── steel-database.csv      # 3664 行国标型材数据库 CSV（开放数据集）
│
├── scientific/index.html       # 科学计算器
├── engineering/                # 工程计算器 + 教学页（7 项）
├── geometry/                   # 几何计算器（29 项 + 3 张型钢规格表 + 9 个截面计算器）
│   ├── index.html
│   ├── circle-area/            # 每项一个目录，内含 index.html
│   ├── h-beam-size-list/       # H 型钢规格表
│   ├── hk-beam-size-list/      # HK 型钢规格表
│   └── t-beam-size-list/       # 剖分 T 型钢规格表
├── materials/                  # 材料计算器与数据库（4 项）
│
├── tools/                      # 构建与数据脚本
│   ├── build_pages.py          # 由首页模板批量生成各功能页
│   ├── gen_steel_database.py   # 生成型材库 JS 数据（标准表 + 理论计算）
│   ├── export_steel_csv.py     # 从 JS 数据导出 data/steel-database.csv
│   ├── build_steel_db_pages.py # 生成数据库页与重量速查页
│   ├── build_teaching_pages.py # 生成几何构造分析 / 影响线教学页
│   ├── audit_entry_links.py    # 全站入口链接审计
│   ├── gen_sitemap.py          # 扫描目录自动生成 sitemap.xml
│   ├── parse_steel_data.py     # 解析型钢规格表源数据 → steel_data.json
│   ├── build_steel_pages.py    # 用 steel_data.json 生成 3 张规格表页面
│   ├── steel_data.json         # GB/T 11263—2024 规格数据（889 行）
│   └── sync_to_github.sh       # 一键提交并推送（自动走代理通道）
│
├── about/index.html            # 关于鑫垚设计
├── privacy/index.html          # 隐私说明（本地计算）
├── sitemap.xml / robots.txt / edgeone.json
├── favicon.ico / apple-touch-icon.png / og-image.png
├── <indexnow-key>.txt          # IndexNow 密钥文件（根目录）
└── google8f482ec99a122998.html # Google Search Console 验证文件
```

---

## 本地运行

不需要 Node、不需要构建，任意静态服务器即可：

```bash
git clone https://github.com/baizhengyong6-ui/jisuanqizaixian.git
cd jisuanqizaixian

# 任选其一
python -m http.server 8080
npx serve .
```

浏览器打开 <http://localhost:8080/>。

> 直接双击 `index.html` 也能用，但用本地服务器才与线上路径（`/geometry/...`）完全一致。

## 修改内容后重新生成页面

页面不是手写一堆重复 HTML，而是**模板 + 脚本生成**：

一键重建（推荐，顺序正确且全部幂等）：

```bash
python tools/rebuild_all.py
```

它会依次：重建功能页 / 型钢计算器 / 回转半径 / 型钢表 → 重写首页全站索引 →
后处理（注入「计算依据与版本」、删子页重复 site-index、删 meta keywords）→ 生成 sitemap。
`postbuild.py` 幂等，可单独重复运行，不会重复注入。

如需单独重建某一类：

```bash
python tools/build_pages.py            # 功能页 + 4 个分类页（同步导航/头部/页脚）
python tools/build_section_calc_pages.py  # 9 个型钢截面计算器
python tools/build_radius_page.py      # 回转半径计算器
python tools/build_steel_pages.py      # 3 张型钢规格表
python tools/build_steel_db_pages.py   # 型材数据库页 + 钢材重量速查页
python tools/build_teaching_pages.py   # 几何构造分析 / 影响线教学页
python tools/export_steel_csv.py       # 导出 data/steel-database.csv
python tools/build_site_index.py       # 首页全站索引
python tools/postbuild.py              # 后处理：依据区块 / 删子页索引 / 删 keywords
python tools/gen_sitemap.py            # sitemap.xml
```

注意：改了 `index.html` 模板后，`build_section_calc_pages.py` /
`build_radius_page.py` / `build_steel_pages.py` 用正则匹配 `<main class="main">`
与脚本引用（兼容 `id=` / `?v=` 版本号），无需改脚本即可继承模板改动。

## 部署

站点托管在腾讯云 EdgeOne Makers（项目名 `jisuanqizaixian`）：

```bash
edgeone makers deploy -n jisuanqizaixian
```

> 若报 `SAFE_DELETE_BULK_CONFIRM_REQUIRED`，先清空本地部署缓存目录 `.edgeone/assets` 再部署。

仓库根目录的 `edgeone.json` 会在下次部署时生效，不需要改 DNS：

- `/index.html`、`/<目录>/index.html` 301 到带结尾斜杠的规范路径（`/`、`/about/`、`/geometry/circle-area/` 等）。
- 静态 CSS / JS / 图片给出较长的 `Cache-Control`。HTML 仍由平台默认短缓存，避免改文案后长时间不更新。
- 不要加「所有路径都重写到 `/index.html`」的 SPA 规则，否则各工具网址会变回首页。
- 目录式页面（`path/index.html`）在 EdgeOne 上用 `/path/` 访问即可。不带斜杠的同一地址目前也会 200，和带斜杠内容重复；规范网址以各页 canonical（带斜杠）为准。若要在控制台再加「无斜杠 → 有斜杠」的 301，只针对不含文件后缀的路径，避免把 `/style.css` 重定向掉。
- HTML 响应头的 `Content-Type` 目前不带 `charset`。页面内已有 `<meta charset="UTF-8">`。若控制台允许按路径加响应头，可为 HTML 补上 `text/html; charset=utf-8`。`edgeone.json` 的 `source` 匹配的是请求路径，`/geometry/circle-area/` 对不上 `/*.html`，所以没有在配置里全局改写 Content-Type。

### 搜索引擎

部署后在各站长平台提交 `https://engcalculator.work/sitemap.xml`：

- Google Search Console（站点已有 `google8f482ec99a122998.html`）
- Bing Webmaster
- 百度搜索资源平台

### IndexNow

根目录有密钥文件 `<key>.txt`（内容就是密钥）。**本仓库不会在合并或构建时请求 IndexNow。** 确认线上能打开该文件后，再在本机执行：

```bash
python tools/notify_indexnow.py           # 只打印将提交的 URL
python tools/notify_indexnow.py --send    # 向 https://api.indexnow.org/indexnow 提交 sitemap 中的规范 URL
```

---

## 数据来源与免责

- 型钢截面数据依据 **GB/T 11263—2024《热轧 H 型钢和剖分 T 型钢》**、**GB/T 706—2016** 等现行标准整理：标准表原文 939 行，其余 2725 行按国标公称尺寸理论计算，共 **3664 行 / 25 类**（见 [`data/steel-database.csv`](data/steel-database.csv)）；标准表数据已逐行校验物理一致性（`A × 0.785 ≈ 理论重量`、`i = √(I/A)`、`W = I/(H/2)`）。
- 钢材理论重量按密度 **7.85 g/cm³** 计算；其他材料密度取常用工程推荐值。
- 本站计算结果供方案比选、估算与校核参考。**正式设计文件、施工图与报审计算书，请以现行规范原文及注册工程师复核结果为准。**

---

## 许可

页面代码可自由参考学习；站点内容与型钢数据结构 © 聊城鑫垚建筑设计有限公司。
规范数据版权归国家标准发布机构所有，本站仅为工程查阅便利而整理。

---

<p align="center">
  <a href="https://engcalculator.work/"><b>🌐 立即使用 · engcalculator.work</b></a>
  ·
  <a href="https://engcalculator.work/materials/steel-database/"><b>📊 在线查型材数据库</b></a>
  ·
  <a href="data/steel-database.csv"><b>⬇ 下载 3664 行 CSV</b></a>
</p>
