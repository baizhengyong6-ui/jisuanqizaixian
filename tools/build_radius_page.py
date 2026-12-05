# -*- coding: utf-8 -*-
"""生成“结构力学 · 截面回转半径计算器”页面（GB 50017-2017）。
路径：/engineering/radius-of-gyration-calculator/
复用 index.html 模板；body[data-mech=radius] 隐藏四视图，注入计算器组件 + 双语文档区。
"""
import os, re, io, sys, json

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, HERE)
import seo_common

BASE = "https://engcalculator.work"
PATH = "engineering/radius-of-gyration-calculator"
H1 = "结构力学截面回转半径计算器（GB 50017-2017）"
H1_EN = "Section Radius of Gyration Calculator (GB 50017-2017)"

with io.open(os.path.join(ROOT, "index.html"), encoding="utf-8") as f:
    home = f.read()


def esc(x):
    return (x or "").replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;").replace('"', "&quot;")


title = H1 + " - 工程计算工具箱"
canonical = BASE + "/" + PATH + "/"
desc = ("在线结构力学截面回转半径计算器，依据《钢结构设计标准》GB 50017-2017。"
        "内置 9 类型钢常用规格下拉选型，按 i=√(I/A) 计算回转半径 ix、iy 与最小回转半径 imin，"
        "输入计算长度 l₀ 后按 λ=l₀/i 求长细比 λx、λy、λmax，并与 GB 50017-2017 表 7.4.6/7.4.7 "
        "受压/受拉构件容许长细比 [λ] 自动对比，给出是否满足规范的判定。附截面示意与形心轴。")
desc_en = ("Online structural section radius-of-gyration calculator per GB 50017-2017. "
           "Pick from 9 steel section families, compute ix, iy and imin via i=√(I/A), enter effective "
           "lengths l₀ to get slenderness λ=l₀/i, and compare against the allowable slenderness limits "
           "of Tables 7.4.6/7.4.7 for compression/tension members with a pass/fail verdict.")
kw = ("回转半径计算器,截面回转半径,回转半径i,长细比计算器,长细比λ,容许长细比,GB50017-2017,"
      "钢结构设计标准,轴心受压构件,轴心受拉构件,ix,iy,imin,在线计算")
lead = ("选型钢规格或输入截面尺寸，按 i=√(I/A) 求回转半径 ix、iy 与最小值；再输入两个方向的计算长度 l₀，"
        "按 λ=l₀/i 得长细比，并按 GB 50017-2017 受压/受拉构件容许长细比自动判定是否满足。")
lead_en = ("Choose a steel section or enter dimensions to get ix, iy and imin via i=√(I/A); enter the "
           "effective lengths l₀ to obtain slenderness λ=l₀/i, with an automatic pass/fail check against "
           "the GB 50017-2017 allowable slenderness limits for compression/tension members.")

formulas = [
    ("回转半径", "i = √(I / A)：I 为截面惯性矩（mm⁴），A 为截面面积（mm²），i 单位为 mm，页面按 cm 显示"),
    ("最小回转半径", "imin = min(ix, iy)，单角钢等单轴对称截面按 GB 50017-2017 取最小回转半径验算"),
    ("长细比", "λ = l₀ / i，其中 l₀ = μ·l 为计算长度（μ 为计算长度系数，l 为几何长度）"),
    ("控制长细比", "λmax = max(λx, λy)，取两主轴方向长细比的较大值控制构件刚度"),
    ("容许长细比（受压）", "GB 50017-2017 表 7.4.6：柱、桁架杆件 150；一般支撑压杆 200；内力≤50% 承载力可取 200；≥60m 桁架弦杆/端压杆 120"),
    ("容许长细比（受拉）", "GB 50017-2017 表 7.4.7：桁架杆件（静力）350；吊车梁以下柱间支撑 300；其他拉杆/支撑/系杆 400；直接承受动力荷载 250"),
    ("判定", "λmax ≤ [λ] 满足刚度要求；λmax > [λ] 需增大截面回转半径（加大截面）或减小计算长度（增加侧向支撑）"),
]
formulas_en = [
    ("Radius of gyration", "i = √(I / A): I = second moment (mm⁴), A = area (mm²), i in mm (shown in cm)"),
    ("Minimum radius", "imin = min(ix, iy); singly symmetric sections such as single angles use imin per GB 50017-2017"),
    ("Slenderness", "λ = l₀ / i, where l₀ = μ·l is the effective length (μ = effective-length factor, l = physical length)"),
    ("Governing slenderness", "λmax = max(λx, λy) — the larger of the two principal-axis slenderness values governs stiffness"),
    ("Allowable λ (compression)", "GB 50017-2017 Table 7.4.6: columns/truss members 150; general bracing 200; force ≤50% capacity 200; ≥60m truss chord/end 120"),
    ("Allowable λ (tension)", "GB 50017-2017 Table 7.4.7: truss members (static) 350; column bracing 300; other ties/bracing 400; direct dynamic load 250"),
    ("Verdict", "λmax ≤ [λ] satisfies stiffness; λmax > [λ] calls for a larger radius (bigger section) or shorter effective length (more bracing)"),
]
example = [
    ("截面", "H 型钢 HN300×150×6.5×9：A≈46.40 cm²，Ix≈7129 cm⁴，Iy≈489 cm⁴"),
    ("回转半径", "ix=√(7129/46.40)≈12.4 cm，iy=√(489/46.40)≈3.25 cm，imin≈3.25 cm"),
    ("长细比", "若 l₀x=6000 mm、l₀y=3000 mm：λx=600/12.4≈48.4，λy=300/3.25≈92.3"),
    ("判定", "λmax≈92.3；按受压柱 [λ]=150，92.3≤150，满足 GB 50017-2017 限值"),
]
example_en = [
    ("Section", "H-beam HN300×150×6.5×9: A≈46.40 cm², Ix≈7129 cm⁴, Iy≈489 cm⁴"),
    ("Radii", "ix=√(7129/46.40)≈12.4 cm, iy=√(489/46.40)≈3.25 cm, imin≈3.25 cm"),
    ("Slenderness", "If l₀x=6000 mm, l₀y=3000 mm: λx=600/12.4≈48.4, λy=300/3.25≈92.3"),
    ("Verdict", "λmax≈92.3; for a compression column [λ]=150, 92.3≤150 — meets GB 50017-2017 limit"),
]
tip = ("容许长细比取值须结合构件受力性质、荷载类型与所在部位按 GB 50017-2017 第 7.4.6、7.4.7 条及表选用；"
       "本工具给出常用值并允许自定义 [λ]。回转半径与截面特性按典型圆角近似计算，与标准表略有差异，正式设计以规范表值为准。")

html = home
html = re.sub(r'\n\s*<article class="tool-doc[^"]*">.*?</article>', "", html, flags=re.S)
html = re.sub(r"<title>.*?</title>", "<title>%s</title>" % esc(title), html, count=1, flags=re.S)
html = re.sub(r'<meta name="description" content="[^"]*">', '<meta name="description" content="%s">' % esc(desc), html, count=1)
html = re.sub(r'<meta name="keywords" content="[^"]*">', '<meta name="keywords" content="%s">' % esc(kw), html, count=1)
html = html.replace('<link rel="canonical" href="https://engcalculator.work/">',
                    '<link rel="canonical" href="%s">' % canonical, 1)
html = re.sub(r'<meta property="og:title" content="[^"]*">', '<meta property="og:title" content="%s">' % esc(title), html, count=1)
html = re.sub(r'<meta property="og:description" content="[^"]*">', '<meta property="og:description" content="%s">' % esc(desc), html, count=1)
html = re.sub(r'<meta property="og:url" content="[^"]*">', '<meta property="og:url" content="%s">' % canonical, html, count=1)
html = re.sub(r'<meta name="twitter:title" content="[^"]*">', '<meta name="twitter:title" content="%s">' % esc(title), html, count=1)
html = re.sub(r'<meta name="twitter:description" content="[^"]*">',
              '<meta name="twitter:description" content="%s">' % esc(desc), html, count=1)
html = html.replace('href="style.css"', 'href="/style.css"')
html = html.replace('src="i18n.js"', 'src="/i18n.js"').replace('src="app.js"', 'src="/app.js"')
html = html.replace('src="baidu-tongji.js"', 'src="/baidu-tongji.js"')
html = html.replace("<body>", '<body data-page="%s" data-mech="radius">' % PATH.replace("/", "-"), 1)
# 导航 active：工程计算器
html = re.sub(r'class="nav-item( active)? nav-eng"', 'class="nav-item active nav-eng"', html, count=1)
for other in ("sci", "mat", "geo"):
    html = re.sub(r'class="nav-item active nav-%s"' % other, 'class="nav-item nav-%s"' % other, html, count=1)
# 隐藏四视图
html = html.replace('</head>', '<style>body[data-mech] .view{display:none!important;}</style>\n</head>', 1)

widget = """<article class="section-calc" id="radiusCalc">
  <div class="sc-head">
    <h2 data-zh="%(h1)s" data-en="%(h1_en)s">%(h1)s</h2>
    <p data-zh="%(lead)s" data-en="%(lead_en)s">%(lead)s</p>
  </div>
  <div class="rg-tabs" id="rgTypeTabs"></div>
  <div class="sc-toolbar">
    <label><span data-zh="常用规格" data-en="Standard size">常用规格</span>
      <select id="rgPreset" aria-label="preset"></select></label>
    <label class="sc-weld" id="rgRolledRow" style="display:none;"><input type="checkbox" id="rgRolled" checked>
      <span data-zh="计入轧制圆角" data-en="Include rolling fillets">计入轧制圆角</span></label>
    <span class="sc-actions"><button type="button" id="rgCopy"><span data-zh="复制结果" data-en="Copy results">复制结果</span></button></span>
  </div>
  <div class="sc-err" id="rgErr"></div>
  <div class="sc-grid">
    <div class="sc-panel">
      <h3 data-zh="截面参数与计算长度" data-en="Section &amp; effective lengths">截面参数与计算长度</h3>
      <div class="sc-fields" id="rgFields"></div>
      <div class="rg-len" style="margin-top:12px;">
        <div class="sc-field"><label for="rgL0x" data-zh="计算长度 l₀x（mm）" data-en="Effective length l₀x (mm)">计算长度 l₀x（mm）</label>
          <input id="rgL0x" type="number" value="6000" step="any" min="0" inputmode="decimal"></div>
        <div class="sc-field"><label for="rgL0y" data-zh="计算长度 l₀y（mm）" data-en="Effective length l₀y (mm)">计算长度 l₀y（mm）</label>
          <input id="rgL0y" type="number" value="3000" step="any" min="0" inputmode="decimal"></div>
      </div>
    </div>
    <div class="sc-panel sc-panel-fig">
      <h3 data-zh="截面示意（形心轴）" data-en="Section diagram (centroidal axes)">截面示意（形心轴）</h3>
      <div class="sc-fig"><svg id="rgSvg" viewBox="0 0 440 320" xmlns="http://www.w3.org/2000/svg" role="img" aria-label="section diagram"></svg></div>
    </div>
    <div class="sc-panel">
      <h3 data-zh="构件类别（GB 50017-2017）" data-en="Member category (GB 50017-2017)">构件类别（GB 50017-2017）</h3>
      <select id="rgCat" style="width:100%%;"></select>
      <div class="sc-field" style="margin-top:10px;"><label for="rgLam" data-zh="自定义容许长细比 [λ]（留空用上选值）" data-en="Custom allowable [λ] (blank = use above)">自定义容许长细比 [λ]（留空用上选值）</label>
        <input id="rgLam" type="number" step="any" min="0" placeholder="—" inputmode="decimal"></div>
      <div class="sc-results" id="rgResult" style="margin-top:12px;"></div>
    </div>
  </div>
</article>""" % dict(h1=esc(H1), h1_en=esc(H1_EN), lead=esc(lead), lead_en=esc(lead_en))

# 文档区（双语）
crumbs = [("首页", "/"), ("工程计算器", "/engineering/"), ("截面回转半径", "/" + PATH + "/")]
crumbs_en = [("Home", "/"), ("Engineering Calculator", "/engineering/"), ("Radius of Gyration", "/" + PATH + "/")]
crumb_html = " › ".join('<a href="%s">%s</a>' % (u, esc(n)) for n, u in crumbs)
crumb_html_en = " › ".join('<a href="%s">%s</a>' % (u, esc(n)) for n, u in crumbs_en)
f_html = "".join("<li><b>%s</b><span>%s</span></li>" % (esc(a), esc(b)) for a, b in formulas)
f_html_en = "".join("<li><b>%s</b><span>%s</span></li>" % (esc(a), esc(b)) for a, b in formulas_en)
e_html = "".join("<tr><th>%s</th><td>%s</td></tr>" % (esc(a), esc(b)) for a, b in example)
e_html_en = "".join("<tr><th>%s</th><td>%s</td></tr>" % (esc(a), esc(b)) for a, b in example_en)
faqs = seo_common.build_faqs(formulas, example, formulas_en, example_en)
links = seo_common.related_for(PATH)
tip_zh = tip + seo_common.DISCLAIMER_ZH
tip_en = tip + " " + seo_common.DISCLAIMER_EN
article = """<article class="tool-doc doc-lang-zh">
  <nav class="doc-crumb" aria-label="breadcrumb">%(crumb)s</nav>
  <h1>%(h1)s</h1>
  <p class="doc-lead">%(lead)s</p>
  <section class="doc-sec"><h2>计算公式与规范限值</h2><ul class="doc-formulas">%(f)s</ul></section>
  <section class="doc-sec"><h2>计算示例</h2><table class="doc-example">%(e)s</table></section>
  %(faq)s
  %(rel)s
  <p class="doc-tip">%(tip)s</p>
</article>
<article class="tool-doc doc-lang-en">
  <nav class="doc-crumb" aria-label="breadcrumb">%(crumb_en)s</nav>
  <h1>%(h1_en)s</h1>
  <p class="doc-lead">%(lead_en)s</p>
  <section class="doc-sec"><h2>Formulas &amp; code limits</h2><ul class="doc-formulas">%(f_en)s</ul></section>
  <section class="doc-sec"><h2>Worked example</h2><table class="doc-example">%(e_en)s</table></section>
  %(faq_en)s
  %(rel_en)s
  <p class="doc-tip">%(tip_en)s</p>
</article>""" % dict(crumb=crumb_html, crumb_en=crumb_html_en, h1=esc(H1), h1_en=esc(H1_EN),
                      lead=esc(lead), lead_en=esc(lead_en),
                      f=f_html, f_en=f_html_en, e=e_html, e_en=e_html_en,
                      faq=seo_common.faq_html(faqs, "zh"), faq_en=seo_common.faq_html(faqs, "en"),
                      rel=seo_common.related_html(links, "zh"), rel_en=seo_common.related_html(links, "en"),
                      tip=esc(tip_zh), tip_en=esc(tip_en))

ld = seo_common.ld_graph(H1, canonical, desc, kw, crumbs, faqs)
ld_json = json.dumps(ld, ensure_ascii=False, indent=2)
html = re.sub(r'<script type="application/ld\+json">.*?</script>',
              '<script type="application/ld+json">\n%s\n</script>' % ld_json, html, count=1, flags=re.S)
seo = seo_common.seo_json(title, desc, H1_EN + " - Engineering Calculator Toolbox", lead_en)
html = re.sub(r'(<script type="application/json" id="seo-i18n">).*?(</script>)',
              lambda m: m.group(1) + seo + m.group(2), html, count=1, flags=re.S)
site_m = re.search(r'<!-- site-index:start -->.*?<!-- site-index:end -->', home, flags=re.S)
if site_m:
    html = re.sub(r'<footer class="seo-content">.*?</footer>',
                  lambda m: seo_common.sub_footer(site_m.group(0)), html, count=1, flags=re.S)

html = html.replace('<main class="main">', '<main class="main">\n    ' + widget, 1)
html = html.replace('  </main>', '    ' + article + "\n  </main>", 1)
html = html.replace('<script src="/traffic.js"></script>',
                    '<script src="/section-calc.js"></script>\n<script src="/radius-calc.js"></script>\n<script src="/traffic.js"></script>', 1)
html = re.sub(r'<h1 class="sr-only">.*?</h1>\s*', '', html, count=1, flags=re.S)
target = os.path.join(ROOT, PATH, "index.html")
os.makedirs(os.path.dirname(target), exist_ok=True)
with io.open(target, "w", encoding="utf-8") as f:
    f.write(html)
print("生成页面:", target)
