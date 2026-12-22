# -*- coding: utf-8 -*-
"""从 index.html 模板生成各工具的独立 URL 页面。
每个页面：独立 head meta、可见 H1、公式说明、算例；复用完整 app DOM 保证功能不破坏。
通过 body[data-sub] + CSS 只展示当前工具卡片；data-geo-item 用于几何子项预选。
"""
import os, re, json, io, sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, HERE)
import seo_common

BASE = "https://engcalculator.work"

with io.open(os.path.join(ROOT, "index.html"), encoding="utf-8") as f:
    home = f.read()

# 全站工具索引块（首页页脚内，供爬虫从任意子页走遍全站）；子页页脚保留该块
_m = re.search(r'<!-- site-index:start -->.*?<!-- site-index:end -->', home, flags=re.S)
SITE_INDEX = _m.group(0) if _m else ''
SUB_FOOTER = seo_common.sub_footer(SITE_INDEX)

with io.open(os.path.join(HERE, "geo_data.json"), encoding="utf-8") as f:
    geo = json.load(f)

# ---------- 工具定义 ----------
# view: 激活的视图; sub: 显示的卡片标识(相对视图内的卡片); path: URL 目录
TOOLS = [
    dict(path="scientific", view="view-sci", sub=None, nav="sci",
         name="科学计算器", kw="科学计算器,三角函数,反三角函数,对数计算,阶乘计算,DEG RAD",
         h1="在线科学计算器",
         desc="免费在线科学计算器，支持四则运算、括号、幂、阶乘、三角函数与反三角函数、对数、平方根，可切换角度制与弧度制，支持表达式历史与键盘输入，回车自动补全右括号。",
         lead="科学计算器支持完整表达式运算与常用科学函数，所有计算在本地浏览器完成，无需安装、无需注册。",
         formulas=[("四则与括号", "a + b、a − b、a × b、a ÷ b，支持括号优先级与隐式乘法，如 2(3+4)=14"),
                   ("幂与阶乘", "a^b 计算幂；n! 计算阶乘，如 5! = 120"),
                   ("三角函数", "sin、cos、tan 及反函数 arcsin、arccos、arctan，支持 DEG 角度制 / RAD 弧度制"),
                   ("对数与根式", "ln(x) 自然对数、log(x) 常用对数、√(x) 平方根，如 √(9) = 3")],
         example=[("输入表达式", "sin(30) + 2^3"), ("角度制", "DEG（30°）"),
                  ("计算", "sin(30°)=0.5，2^3=8"), ("结果", "0.5 + 8 = 8.5")],
         nameen="Scientific Calculator",
         h1en="Online Scientific Calculator",
         leaden="A full-expression scientific calculator: arithmetic, powers, factorials, trigonometric and inverse trigonometric functions, logarithms and square roots, with DEG/RAD switching, expression history and keyboard input. All calculations run locally in your browser.",
         formulasen=[("Arithmetic & brackets", "a + b, a − b, a × b, a ÷ b with standard precedence; implicit multiplication such as 2(3+4)=14"),
                     ("Powers & factorial", "a^b for powers; n! for factorial, e.g. 5! = 120"),
                     ("Trigonometric", "sin, cos, tan and inverses arcsin, arccos, arctan, with DEG / RAD switching"),
                     ("Logarithms & roots", "ln(x), log(x) and √(x), e.g. √(9) = 3")],
         exampleen=[("Expression", "sin(30) + 2^3"), ("Angle unit", "DEG (30°)"),
                    ("Compute", "sin(30°)=0.5, 2^3=8"), ("Result", "0.5 + 8 = 8.5")]),

    dict(path="engineering/unit-conversion", view="view-eng", sub="eng-unit", nav="eng",
         name="单位换算", kw="单位换算,长度换算,力换算,应力换算,力矩换算,质量换算,功与功率换算",
         h1="在线工程单位换算器",
         desc="免费在线工程单位换算工具，覆盖长度、力、应力、力矩、质量、功与功率等常用工程单位，输入数值即时换算，可连续换算。",
         lead="工程单位换算器覆盖常用力学与几何单位，修改数值即时换算，切换目标单位可把结果回填继续换算。",
         formulas=[("长度", "1 in = 25.4 mm，1 ft = 0.3048 m，1 m = 1000 mm"),
                   ("力", "1 kN = 1000 N，1 kgf = 9.80665 N"),
                   ("应力", "1 MPa = 1 N/mm² = 10⁶ Pa"),
                   ("力矩", "1 kN·m = 10⁶ N·mm"),
                   ("功与功率", "1 kW·h = 3.6×10⁶ J，1 kW = 1000 W")],
         example=[("原式", "12 in"), ("目标单位", "mm"),
                  ("换算", "12 × 25.4"), ("结果", "304.8 mm")],
         nameen="Unit Converter",
         h1en="Engineering Unit Converter",
         leaden="Convert between common engineering units for length, force, stress, moment, mass, work and power. Values convert instantly, and switching the target unit puts the result back into the input for chained conversions.",
         formulasen=[("Length", "1 in = 25.4 mm, 1 ft = 0.3048 m, 1 m = 1000 mm"),
                     ("Force", "1 kN = 1000 N, 1 kgf = 9.80665 N"),
                     ("Stress", "1 MPa = 1 N/mm² = 10⁶ Pa"),
                     ("Moment", "1 kN·m = 10⁶ N·mm"),
                     ("Work & power", "1 kW·h = 3.6×10⁶ J, 1 kW = 1000 W")],
         exampleen=[("Input", "12 in"), ("Target unit", "mm"),
                    ("Convert", "12 × 25.4"), ("Result", "304.8 mm")]),

    dict(path="engineering/section-properties", view="view-eng", sub="eng-sec", nav="eng",
         name="截面几何特性", kw="截面特性计算,惯性矩计算,截面模量,回转半径,矩形截面,圆形截面,环形截面",
         h1="截面几何特性计算器",
         desc="免费在线截面几何特性计算器，计算矩形、圆形、环形截面的面积、惯性矩、截面模量与回转半径，附计算公式与算例。",
         lead="截面几何特性计算器用于结构设计中常见截面的几何性质计算，结果可直接用于强度与刚度验算。",
         formulas=[("矩形截面", "A = b·h，I = b·h³/12，W = b·h²/6，i = √(I/A)"),
                   ("圆形截面", "A = πr²，I = πr⁴/4，W = πr³/4，i = r/2"),
                   ("环形截面", "A = π(R²−r²)，I = π(R⁴−r⁴)/4，W = I/R")],
         example=[("截面", "矩形 b=200 mm，h=400 mm"), ("面积 A", "200×400 = 80000 mm²"),
                  ("惯性矩 I", "200×400³/12 = 1.067×10⁹ mm⁴"),
                  ("截面模量 W", "200×400²/6 = 5.333×10⁶ mm³")],
         nameen="Section Properties",
         h1en="Section Properties Calculator",
         leaden="Geometric properties of common sections — area, second moment of area, section modulus and radius of gyration — ready to use in strength and stiffness checks.",
         formulasen=[("Rectangle", "A = b·h, I = b·h³/12, W = b·h²/6, i = √(I/A)"),
                     ("Circle", "A = πr², I = πr⁴/4, W = πr³/4, i = r/2"),
                     ("Annulus", "A = π(R²−r²), I = π(R⁴−r⁴)/4, W = I/R")],
         exampleen=[("Section", "Rectangle b=200 mm, h=400 mm"), ("Area A", "200×400 = 80,000 mm²"),
                    ("Moment I", "200×400³/12 = 1.067×10⁹ mm⁴"),
                    ("Modulus W", "200×400²/6 = 5.333×10⁶ mm³")]),

    dict(path="engineering/simply-supported-beam", view="view-eng", sub="eng-beam", nav="eng",
         name="简支梁均布荷载", kw="简支梁计算,均布荷载,弯矩计算,剪力计算,挠度计算,结构力学计算",
         h1="简支梁均布荷载计算器",
         desc="免费在线简支梁均布荷载计算器，输入均布荷载、跨度、弹性模量与惯性矩，即时计算最大弯矩、最大剪力与跨中挠度。",
         lead="简支梁均布荷载计算器用于快速估算梁在均布荷载作用下的内力与变形，挠度参考值按 L/400 估算。",
         formulas=[("最大弯矩", "M = q·L²/8"),
                   ("最大剪力", "V = q·L/2"),
                   ("跨中挠度", "f = 5q·L⁴/(384EI)"),
                   ("挠度限值", "[f] ≈ L/400（参考）")],
         example=[("输入", "q=10 kN/m，L=6 m，E=206 GPa，I=1×10⁸ mm⁴"),
                  ("最大弯矩", "10×6²/8 = 45 kN·m"),
                  ("最大剪力", "10×6/2 = 30 kN"),
                  ("跨中挠度", "8.192 mm（小于参考限值 L/400 = 15 mm）")],
         nameen="Simply Supported Beam",
         h1en="Simply Supported Beam Calculator (Uniform Load)",
         leaden="Estimate the internal forces and deflection of a simply supported beam under a uniformly distributed load; the reference deflection limit is L/400.",
         formulasen=[("Max moment", "M = q·L²/8"),
                     ("Max shear", "V = q·L/2"),
                     ("Mid-span deflection", "f = 5q·L⁴/(384EI)"),
                     ("Deflection limit", "[f] ≈ L/400 (reference)")],
         exampleen=[("Input", "q=10 kN/m, L=6 m, E=206 GPa, I=1×10⁸ mm⁴"),
                    ("Max moment", "10×6²/8 = 45 kN·m"),
                    ("Max shear", "10×6/2 = 30 kN"),
                    ("Deflection", "8.192 mm (below the L/400 = 15 mm reference limit)")]),

    dict(path="engineering/stress-check", view="view-eng", sub="eng-stress", nav="eng",
         name="应力验算", kw="应力验算,轴心受力,受弯应力,正应力计算,钢结构应力",
         h1="构件应力验算计算器",
         desc="免费在线应力验算工具，支持轴心受力 σ=N/A 与受弯 σ=M/W 两种工况，快速计算构件正应力，适用于钢结构与构件初步验算。",
         lead="应力验算器提供轴心受力与受弯两种基本工况的正应力计算，单位自动按 kN、mm 换算为 MPa。",
         formulas=[("轴心受力", "σ = N / A（N 为轴力，A 为截面积）"),
                   ("受弯应力", "σ = M / W（M 为弯矩，W 为截面模量）"),
                   ("单位换算", "1 kN = 1000 N，1 kN·m = 10⁶ N·mm，1 MPa = 1 N/mm²")],
         example=[("轴心受力", "N=100 kN，A=1000 mm²"),
                  ("轴心应力", "100000/1000 = 100 MPa"),
                  ("受弯应力", "M=50 kN·m，W=5×10⁵ mm³"),
                  ("受弯结果", "50×10⁶/5×10⁵ = 100 MPa")],
         nameen="Stress Check",
         h1en="Member Stress Check Calculator",
         leaden="Normal stress for two basic load cases — axial force σ=N/A and bending σ=M/W — with kN and mm automatically converted to MPa. Useful for preliminary steel member checks.",
         formulasen=[("Axial force", "σ = N / A (N = axial force, A = cross-sectional area)"),
                     ("Bending", "σ = M / W (M = bending moment, W = section modulus)"),
                     ("Unit conversion", "1 kN = 1000 N, 1 kN·m = 10⁶ N·mm, 1 MPa = 1 N/mm²")],
         exampleen=[("Axial", "N=100 kN, A=1000 mm²"),
                    ("Axial stress", "100000/1000 = 100 MPa"),
                    ("Bending", "M=50 kN·m, W=5×10⁵ mm³"),
                    ("Bending stress", "50×10⁶/5×10⁵ = 100 MPa")]),

    dict(path="materials/steel-weight", view="view-mat", sub="mat-steel", nav="mat",
         name="钢材理论重量", kw="钢材理论重量,钢板重量计算,钢筋重量,钢管重量,角钢重量,槽钢重量,工字钢重量",
         h1="钢材理论重量计算器",
         desc="免费在线钢材理论重量计算器，计算钢板、钢筋、钢管、角钢、槽钢、工字钢等常用钢材的理论重量，附计算公式与算例。",
         lead="钢材理论重量计算器按国家标准公称尺寸计算常用钢材每米或单件理论重量，适合材料计划与工程量估算。",
         formulas=[("钢板", "m = 7.85 × 厚度(mm) × 面积(m²) （kg）"),
                   ("钢筋", "m = 0.00617 × d² （kg/m，d 为直径 mm）"),
                   ("钢管", "m = 0.02466 × 壁厚 × (外径 − 壁厚) （kg/m）"),
                   ("钢材密度", "普通碳素钢取 7.85 g/cm³")],
         example=[("钢板", "厚 10 mm，面积 2 m²"),
                  ("计算", "7.85 × 10 × 2"),
                  ("结果", "157 kg"),
                  ("说明", "实际重量以质保书或过磅为准")],
         nameen="Steel Weight",
         h1en="Steel Theoretical Weight Calculator",
         leaden="Theoretical weight of common steel products — plates, bars, pipes, angles, channels and I-beams — from standard nominal sizes. Handy for material planning and quantity take-off.",
         formulasen=[("Plate", "m = 7.85 × thickness(mm) × area(m²) (kg)"),
                     ("Round bar", "m = 0.00617 × d² (kg/m, d = diameter in mm)"),
                     ("Steel pipe", "m = 0.02466 × wall thickness × (OD − wall thickness) (kg/m)"),
                     ("Steel density", "Ordinary carbon steel taken as 7.85 g/cm³")],
         exampleen=[("Plate", "10 mm thick, area 2 m²"),
                    ("Compute", "7.85 × 10 × 2"),
                    ("Result", "157 kg"),
                    ("Note", "Verify actual weight against the mill certificate or weighbridge")]),

    dict(path="materials/density-conversion", view="view-mat", sub="mat-dens", nav="mat",
         name="密度重量体积换算", kw="密度换算,重量体积换算,密度计算器,吨立方米,材料密度",
         h1="密度重量体积换算器",
         desc="免费在线密度重量体积换算工具，覆盖 12 种常见工程材料密度，支持由体积计算重量、由重量反算体积。",
         lead="密度换算器提供常见材料的参考密度，支持体积 ↔ 重量双向换算，密度单位为吨每立方米（t/m³）。",
         formulas=[("由体积算重量", "m = ρ × V（重量 = 密度 × 体积）"),
                   ("由重量算体积", "V = m / ρ（体积 = 重量 ÷ 密度）"),
                   ("单位", "ρ 为 t/m³，V 为 m³，m 为 t")],
         example=[("材料", "普通钢材 ρ = 7.85 t/m³"),
                  ("体积", "V = 2 m³"),
                  ("计算", "7.85 × 2"),
                  ("结果", "15.7 t")],
         nameen="Density–Weight–Volume Converter",
         h1en="Density, Weight & Volume Converter",
         leaden="Reference densities for common engineering materials with two-way volume ↔ weight conversion; density is entered in tonnes per cubic metre (t/m³).",
         formulasen=[("Weight from volume", "m = ρ × V (weight = density × volume)"),
                     ("Volume from weight", "V = m / ρ (volume = weight ÷ density)"),
                     ("Units", "ρ in t/m³, V in m³, m in t")],
         exampleen=[("Material", "Ordinary steel ρ = 7.85 t/m³"),
                    ("Volume", "V = 2 m³"),
                    ("Compute", "7.85 × 2"),
                    ("Result", "15.7 t")]),

    dict(path="geometry", view="view-geo", sub=None, nav="geo",
         name="几何计算器", kw="几何计算器,面积计算,体积计算,周长计算,圆锥圆台圆柱计算",
         h1="在线几何计算器",
         desc="免费在线几何计算器，包含 29 项常用几何面积、体积与周长计算，每项配参数标注示意图，覆盖圆锥、圆台、圆柱、棱柱、扇形、梯形、菱形等。",
         lead="几何计算器收录 29 项常用几何计算，输入参数即时给出结果，并在图形上标注参数位置，便于理解与核对。",
         formulas=[("圆锥表面积", "S = πr² + πr·l，l = √(r²+h²)"),
                   ("圆台体积", "V = ⅓πh(r² + rR + R²)"),
                   ("圆柱体积", "V = πr²h"),
                   ("梯形面积", "S = (a + b)·h / 2"),
                   ("三角形面积", "S = a·h / 2")],
         example=[("圆台体积", "r=60 mm，R=100 mm，h=200 mm"),
                  ("公式", "⅓π×200×(60²+60×100+100²)"),
                  ("结果", "约 4.105×10⁶ mm³"),
                  ("单位", "长度 mm，体积 mm³")],
         nameen="Geometry Calculator",
         h1en="Online Geometry Calculator",
         leaden="29 common geometry calculations in one place — enter the parameters for instant results, with each parameter's position marked on the diagram. Covers cones, frustums, cylinders, prisms, sectors, trapezoids, rhombi and more.",
         formulasen=[("Cone surface area", "S = πr² + πr·l, l = √(r²+h²)"),
                     ("Frustum volume", "V = ⅓πh(r² + rR + R²)"),
                     ("Cylinder volume", "V = πr²h"),
                     ("Trapezoid area", "S = (a + b)·h / 2"),
                     ("Triangle area", "S = a·h / 2")],
         exampleen=[("Frustum volume", "r=60 mm, R=100 mm, h=200 mm"),
                    ("Formula", "⅓π×200×(60²+60×100+100²)"),
                    ("Result", "≈ 4.105×10⁶ mm³"),
                    ("Units", "length mm, volume mm³")]),
]

GEO_SLUG = seo_common.GEO_SLUG

# ---------- i18n：zh/en 词条（供静态内容生成英文副本） ----------
def _load_i18n_blocks():
    txt = io.open(os.path.join(ROOT, "i18n.js"), encoding="utf-8").read()
    def block(name):
        m = re.search(r'(^|\n)\s*%s:\{(.*?)\n\s*\}' % re.escape(name), txt, re.S)
        return dict(re.findall(r'"([^"]+)"\s*:\s*"([^"]*)"', m.group(2))) if m else {}
    return block("zh"), block("en")

ZH_I18N, EN_I18N = _load_i18n_blocks()
ZH2EN = {ZH_I18N[k]: EN_I18N[k] for k in set(ZH_I18N) & set(EN_I18N)}

def en_of(zh_text):
    """中文文案 → 英文文案（含 geo 名称/字段/结果标签）；缺失返回 None"""
    return ZH2EN.get(zh_text)

def esc(s):
    return (s or "").replace("&","&amp;").replace("<","&lt;").replace(">","&gt;").replace('"',"&quot;")

def fmt_num(x):
    if isinstance(x, float):
        s = ("%.6f" % x).rstrip("0").rstrip(".")
        return s or "0"
    return str(x)

def fmt_eng(x, sig=6):
    """工程有效数字：默认 6 位，带千分位；极大/极小值用科学计数法。仅用于文档示例展示，不改变底层数值。"""
    if not isinstance(x, (int, float)):
        return str(x)
    if x == 0:
        return "0"
    import math
    a = abs(x)
    if a >= 1e7 or a < 1e-4:
        return ("%.3e" % x).replace("e+", "×10^").replace("e-", "×10^-")
    d = max(0, sig - int(math.floor(math.log10(a))) - 1)
    return format(round(x, d), ",.%df" % d).rstrip("0").rstrip(".") if d > 0 else format(int(round(x)), ",")

def sub_unit(value, unit):
    """体积/面积给次级单位换算，方便工程直接使用。"""
    if unit == "mm³":
        return "≈ %s L（1 L = 10⁶ mm³）" % fmt_eng(value / 1e6, 4)
    if unit == "mm²":
        return "≈ %s m²（1 m² = 10⁶ mm²）" % fmt_eng(value / 1e6, 4)
    return None

def build_article(h1, lead, formulas, example, crumbs, path,
                  h1_en=None, lead_en=None, formulas_en=None, example_en=None, crumbs_en=None):
    faqs = seo_common.build_faqs(formulas, example, formulas_en, example_en)
    links = seo_common.related_for(path)
    def _one(h1_, lead_, formulas_, example_, crumbs_, lang_cls):
        zh = lang_cls == "doc-lang-zh"
        crumb_html = " › ".join('<a href="%s">%s</a>' % (u, esc(n)) for n, u in crumbs_)
        # formulas_ 约定：首项为“名称+真公式”，其余项为“变量名+变量说明”。
        # 只有首项进入“计算公式”区，其余进入独立的“参数说明”区，杜绝把默认值当公式。
        frows = ("<li><b>%s</b><span>%s</span></li>" % (esc(formulas_[0][0]), esc(formulas_[0][1]))) if formulas_ else ""
        vrows = "".join("<li><b>%s</b><span>%s</span></li>" % (esc(k), esc(v)) for k, v in formulas_[1:])
        vars_sec = ('<section class="doc-sec"><h2>%s</h2><ul class="doc-vars">%s</ul></section>'
                    % ("参数说明" if zh else "Variables", vrows)) if vrows else ""
        erows = "".join("<tr><th>%s</th><td>%s</td></tr>" % (esc(k), esc(v)) for k, v in example_)
        tip = ("以上结果由本页计算器实时生成，修改参数即时重算。所有计算均在浏览器本地完成，数据不上传服务器。"
               + seo_common.DISCLAIMER_ZH
               if zh else
               "Results are generated live by the on-page calculator and update instantly as you change parameters. All calculations run locally in your browser — no data is uploaded. "
               + seo_common.DISCLAIMER_EN)
        sec_f = "计算公式" if zh else "Formulas"
        sec_e = "计算示例" if zh else "Worked example"
        return """<article class="tool-doc %(cls)s">
  <nav class="doc-crumb" aria-label="breadcrumb">%(crumb)s</nav>
  <h1>%(h1)s</h1>
  <p class="doc-lead">%(lead)s</p>
  <section class="doc-sec"><h2>%(secf)s</h2><ul class="doc-formulas">%(frows)s</ul></section>
  %(varssec)s
  <section class="doc-sec"><h2>%(sece)s</h2><table class="doc-example">%(erows)s</table></section>
  %(faq)s
  %(rel)s
  <p class="doc-tip">%(tip)s</p>
</article>""" % dict(cls=lang_cls, crumb=crumb_html, h1=esc(h1_), lead=esc(lead_),
                     secf=sec_f, sece=sec_e, frows=frows, varssec=vars_sec, erows=erows, tip=esc(tip),
                     faq=seo_common.faq_html(faqs, "zh" if zh else "en"),
                     rel=seo_common.related_html(links, "zh" if zh else "en"))
    zh_html = _one(h1, lead, formulas, example, crumbs, "doc-lang-zh")
    if not h1_en:
        return zh_html, faqs
    en_html = _one(h1_en, lead_en, formulas_en, example_en, crumbs_en, "doc-lang-en")
    return zh_html + "\n" + en_html, faqs

def inject_hub_links(article, hub_links):
    """分类页正文插入可点击的工具入口（真实 <a>，双语），避免只藏在页脚索引里。"""
    zh_items, en_items = hub_links
    def block(items, zh):
        lis = "".join('<li><a href="%s">%s</a><span>%s</span></li>' %
                      (esc(u), esc(n), esc(u)) for n, u in items)
        title = "本分类工具 · 点击进入独立页面" if zh else "Tools in this category · open the dedicated page"
        return ('<section class="doc-sec doc-hub-links"><h2>%s</h2><ul class="hub-links">%s</ul></section>'
                % (esc(title), lis))
    for cls, items, zh in (("doc-lang-zh", zh_items, True), ("doc-lang-en", en_items, False)):
        m = re.search(r'(<article class="tool-doc %s">.*?<p class="doc-lead">.*?</p>)' % cls, article, flags=re.S)
        if m:
            article = article[:m.end()] + block(items, zh) + article[m.end():]
    return article

def make_page(path, title, desc, keywords, h1, lead, formulas, example, active_view, sub, nav_active, crumbs,
              geo_item=None, h1_en=None, lead_en=None, formulas_en=None, example_en=None, crumbs_en=None,
              title_en=None, desc_en=None, hub_links=None):
    canonical = BASE + "/" + path + "/"
    article, faqs = build_article(h1, lead, formulas, example, crumbs, path,
                            h1_en=h1_en, lead_en=lead_en, formulas_en=formulas_en,
                            example_en=example_en, crumbs_en=crumbs_en)
    if hub_links:
        article = inject_hub_links(article, hub_links)
    title_en = title_en or ((h1_en or h1) + " - Engineering Calculator Toolbox")
    desc_en = desc_en or (lead_en or desc)
    # 替换 head 中的 SEO meta（用标记法）
    html = home
    # 先移除首页模板自带的说明文档区（中英两份），避免与子页文档区重复
    html = re.sub(r'\n\s*<article class="tool-doc[^"]*">.*?</article>', '', html, flags=re.S)
    html = re.sub(r"<title>.*?</title>", "<title>%s</title>" % esc(title), html, count=1, flags=re.S)
    html = re.sub(r'<meta name="description" content="[^"]*">', '<meta name="description" content="%s">' % esc(desc), html, count=1)
    html = re.sub(r'<meta name="keywords" content="[^"]*">', '<meta name="keywords" content="%s">' % esc(keywords), html, count=1)
    html = html.replace('<link rel="canonical" href="https://engcalculator.work/">',
                        '<link rel="canonical" href="%s">' % canonical, 1)
    html = re.sub(r'<meta property="og:title" content="[^"]*">', '<meta property="og:title" content="%s">' % esc(title), html, count=1)
    html = re.sub(r'<meta property="og:description" content="[^"]*">', '<meta property="og:description" content="%s">' % esc(desc), html, count=1)
    html = re.sub(r'<meta property="og:url" content="[^"]*">', '<meta property="og:url" content="%s">' % canonical, html, count=1)
    html = re.sub(r'<meta name="twitter:title" content="[^"]*">', '<meta name="twitter:title" content="%s">' % esc(title), html, count=1)
    html = re.sub(r'<meta name="twitter:description" content="[^"]*">', '<meta name="twitter:description" content="%s">' % esc(desc), html, count=1)
    # JSON-LD：替换整个块
    ld = seo_common.ld_graph(h1, canonical, desc, keywords, crumbs, faqs)
    ld_json = json.dumps(ld, ensure_ascii=False, indent=2)
    html = re.sub(r'<script type="application/ld\+json">.*?</script>',
                  '<script type="application/ld+json">\n%s\n</script>' % ld_json, html, count=1, flags=re.S)
    seo = seo_common.seo_json(title, desc, title_en, desc_en)
    html = re.sub(r'(<script type="application/json" id="seo-i18n">).*?(</script>)',
                  lambda m: m.group(1) + seo + m.group(2), html, count=1, flags=re.S)
    # 资源路径改绝对（子目录页面）
    html = html.replace('href="style.css"', 'href="/style.css"')
    html = html.replace('src="i18n.js"', 'src="/i18n.js"').replace('src="app.js"', 'src="/app.js"')
    html = html.replace('src="baidu-tongji.js"', 'src="/baidu-tongji.js"')
    # body 属性
    attrs = 'data-page="%s"' % path.replace('/','-')
    if sub: attrs += ' data-sub="%s"' % sub
    if geo_item: attrs += ' data-geo-item="%s"' % geo_item
    html = html.replace("<body>", "<body %s>" % attrs, 1)
    # 导航 active
    html = re.sub(r'class="nav-item( active)? nav-%s"' % nav_active, 'class="nav-item active nav-%s"' % nav_active, html, count=1)
    for other in ("sci","eng","mat","geo"):
        if other != nav_active:
            html = re.sub(r'class="nav-item active nav-%s"' % other, 'class="nav-item nav-%s"' % other, html, count=1)
    # 视图 active
    for v in ("view-sci","view-eng","view-mat","view-geo"):
        want = 'class="view active" id="%s"' % v if v == active_view else 'class="view" id="%s"' % v
        html = re.sub(r'class="view(?: active)?" id="%s"' % v, want, html, count=1)
    # 注入 article 到 main 内最后（计算器视图下方），让计算器功能优先展示
    html = html.replace('  </main>', '    ' + article + '\n  </main>', 1)
    # 子页页脚：保留全站工具索引（静态内链）+ 版权行，避免子页成为爬虫死胡同
    html = re.sub(r'<footer class="seo-content">.*?</footer>',
                  lambda m: SUB_FOOTER,
                  html, count=1, flags=re.S)
    # sr-only h1 去掉，避免与可见 H1 重复
    html = re.sub(r'<h1 class="sr-only">.*?</h1>\s*', '', html, count=1, flags=re.S)
    # 写文件
    target = os.path.join(ROOT, path, "index.html")
    os.makedirs(os.path.dirname(target), exist_ok=True)
    with io.open(target, "w", encoding="utf-8") as f:
        f.write(html)
    return target

count = 0
# 分类页：工程计算 / 材料计算
HUBS = [
    dict(path="engineering", view="view-eng", nav="eng", name="工程计算器",
         h1="工程计算器", desc="免费在线工程计算器，包含单位换算、截面几何特性、简支梁均布荷载与构件应力验算，附公式与算例。",
         kw="工程计算器,单位换算,截面特性,简支梁计算,应力验算",
         subs=[("单位换算","/engineering/unit-conversion/"),("截面几何特性","/engineering/section-properties/"),
               ("简支梁均布荷载","/engineering/simply-supported-beam/"),("应力验算","/engineering/stress-check/"),
               ("截面回转半径计算器","/engineering/radius-of-gyration-calculator/"),
               ("几何构造分析","/engineering/geometric-construction-analysis/"),
               ("影响线","/engineering/influence-line/")],
         nameen="Engineering Calculator", h1en="Engineering Calculator",
         leaden="This category contains: Unit Converter, Section Properties, Simply Supported Beam, Stress Check, Radius of Gyration, Geometric Construction Analysis and Influence Lines. Open a tool from the side navigation or from the list below.",
         subsen=["Unit Converter","Section Properties","Simply Supported Beam","Stress Check",
                 "Radius of Gyration","Geometric Analysis","Influence Lines"]),
    dict(path="materials", view="view-mat", nav="mat", name="材料计算器",
         h1="材料计算器", desc="免费在线材料计算器，包含钢材理论重量计算与密度重量体积换算，覆盖常用钢材与 12 种工程材料。",
         kw="材料计算器,钢材理论重量,密度换算,重量体积换算",
         subs=[("钢材理论重量","/materials/steel-weight/"),("密度重量体积换算","/materials/density-conversion/"),
               ("钢材理论重量速查","/materials/steel-weight-lookup/"),("国标型材大数据库","/materials/steel-database/")],
         nameen="Materials Calculator", h1en="Materials Calculator",
         leaden="This category contains: Steel Theoretical Weight, Density–Weight–Volume Converter, Steel Weight Quick Lookup and the Chinese Standard Steel Sections Database. Open a tool from the side navigation or from the list below.",
         subsen=["Steel Theoretical Weight","Density–Weight–Volume Converter","Steel Weight Lookup","Steel Sections Database"]),
]
for h in HUBS:
    # lead 改纯文本（原先嵌 <a> 会被 esc 转义成可见源码）
    links_plain = "、".join(n for n, u in h["subs"])
    lead = "本分类包含：" + links_plain + "。可通过左侧导航或下方全站索引进入对应工具页面。"
    formulas = [("分类工具", "、".join(n for n, u in h["subs"]))]
    example = [("使用说明", "选择上方任一工具进入独立页面"),("提示", "所有计算在本地浏览器完成，数据不上传")]
    leaden = h.get("leaden") or ("This category contains: " + "、".join(h.get("subsen", [])))
    formulasen = [("Tools in this category", ", ".join(h.get("subsen", [])))]
    exampleen = [("How to use", "Open any tool above for its dedicated page"),
                 ("Note", "All calculations run locally in your browser — no data is uploaded")]
    make_page(h["path"], h["h1"] + " - 工程计算工具箱", h["desc"], h["kw"],
              h["h1"], lead, formulas, example, h["view"], None, h["nav"],
              [("首页","/"),(h["name"],"/"+h["path"]+"/")],
              h1_en=h["h1en"], lead_en=leaden, formulas_en=formulasen, example_en=exampleen,
              crumbs_en=[("Home","/"),(h["nameen"],"/"+h["path"]+"/")],
              hub_links=(h["subs"], list(zip(h["subsen"], [u for _, u in h["subs"]]))))
    count += 1

for t in TOOLS:
    crumbs = [("首页", "/")]
    crumbs_en = [("Home", "/")]
    if "/" in t["path"]:
        cat, leaf = t["path"].split("/", 1)
        cat_name = {"engineering":"工程计算器","materials":"材料计算器"}[cat]
        crumbs.append((cat_name, "/" + cat + "/"))
        crumbs_en.append(({"engineering":"Engineering Calculator","materials":"Materials Calculator"}[cat], "/" + cat + "/"))
    crumbs.append((t["name"], "/" + t["path"] + "/"))
    crumbs_en.append((t.get("nameen", t["name"]), "/" + t["path"] + "/"))
    make_page(t["path"], t["h1"] + " - 工程计算工具箱", t["desc"], t["kw"],
              t["h1"], t["lead"], t["formulas"], t["example"],
              t["view"], t["sub"], t["nav"], crumbs,
              h1_en=t.get("h1en"), lead_en=t.get("leaden"),
              formulas_en=t.get("formulasen"), example_en=t.get("exampleen"),
              crumbs_en=crumbs_en)
    count += 1

# 几何 29 子项页面
LATIN = re.compile(r"[\u4e00-\u9fff（）]+")
for g in geo:
    slug = GEO_SLUG[g["id"]]
    path = "geometry/" + slug
    fields_txt = "、".join("%s=%s" % (re.sub(r"\s*\(.*?\)", "", ff["label"]), fmt_num(ff["value"])) for ff in g["fields"])
    res_txt = "；".join("%s = %s %s" % (r["label"], fmt_num(r["value"]), r["unit"]) for r in g["results"])
    # P0-2：公式区只放真公式；参数放入“参数说明”区（formulas 首项之后的元素）
    # P0-3：示例结果用工程有效数字 + 千分位 + 次级单位（数值不变，仅展示格式化）
    ex = [("代入", fields_txt)]
    for r in g["results"]:
        disp = "%s %s" % (fmt_eng(r["value"]), r["unit"])
        su = sub_unit(r["value"], r["unit"])
        if su:
            disp += "，" + su
        ex.append((r["label"], disp))
    ex.append(("说明", "以上为默认参数下的代入结果，修改参数即时重算"))
    formulas = [("计算公式", g["fx"])]
    for ff in g["fields"]:
        formulas.append((LATIN.sub("", ff["label"]).strip() or ff["label"],
                         "%s（单位见输入框，示例取 %s）" % (re.sub(r"\s*\(.*?\)", "", ff["label"]).strip(), fmt_num(ff["value"]))))
    base_name = g["name"][:-3] if g["name"].endswith("计算器") else g["name"]
    h1_zh = g["name"] if g["name"].endswith("计算器") else (g["name"] + "计算器")
    crumbs = [("首页","/"),("几何计算器","/geometry/"),(h1_zh,"/"+path+"/")]
    kw = "%s,%s计算,几何计算,在线计算器,%s公式" % (h1_zh, base_name, base_name)
    desc = "免费在线%s。公式：%s。输入参数即时计算并给出结果，附参数标注示意图与计算示例。" % (h1_zh, g["fx"])

    # ---- 英文副本（名称/字段/结果标签经 i18n zh→en 映射自动生成） ----
    name_en = en_of(g["name"]) or g["name"]
    name_en_base = re.sub(r"\s*calculator$", "", name_en, flags=re.I).strip() or name_en
    h1_en = name_en_base.title()
    if not h1_en.lower().endswith("calculator"):
        h1_en += " Calculator"
    lead_en = ("Online %s calculator: enter the parameters to get instant results, "
               "with the required parameters marked on the diagram. All calculations run locally in your browser." % name_en_base)
    fields_en_txt = ", ".join("%s = %s" % (en_of(ff["label"]) or ff["label"], fmt_num(ff["value"])) for ff in g["fields"])
    formulas_en = [("Formula", g["fx"])]
    for ff in g["fields"]:
        vname = en_of(ff["label"]) or LATIN.sub("", ff["label"]).strip() or ff["label"]
        key = re.sub(r"\s*\(.*?\)", "", vname).strip()
        formulas_en.append((key, "%s (see input field for unit; example: %s)" % (vname, fmt_num(ff["value"]))))
    ex_en = [("Substitute", fields_en_txt)]
    for r in g["results"]:
        disp = "%s %s" % (fmt_eng(r["value"]), r["unit"])
        su = sub_unit(r["value"], r["unit"])
        if su:
            disp += "; " + su
        ex_en.append((en_of(r["label"]) or r["label"], disp))
    ex_en.append(("Note", "Results above use the default parameters; they update instantly when you change inputs."))

    short_title = ("%s - 工程计算工具箱" % h1_zh) if len(h1_zh) >= 12 else ("%s | 公式与在线计算 - 工程计算工具箱" % h1_zh)
    make_page(path, short_title,
              desc, kw, h1_zh,
              "在线%s，输入参数即时得到计算结果，并在图形上标注所需参数的位置。" % h1_zh,
              formulas, ex, "view-geo", None, "geo", crumbs, geo_item=g["id"],
              h1_en=h1_en, lead_en=lead_en, formulas_en=formulas_en, example_en=ex_en,
              crumbs_en=[("Home","/"),("Geometry Calculator","/geometry/"),(name_en,"/"+path+"/")])
    count += 1

print("生成工具页面数:", count)
