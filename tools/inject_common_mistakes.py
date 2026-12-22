# -*- coding: utf-8 -*-
"""P2-4 为工程类工具页注入「常见错误与误用提示」（双语，每页 ≥3 条）。
幂等：已有 data-mistakes="1" 标记则跳过。
用法：python tools/inject_common_mistakes.py
"""
import io, glob, os, re

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
MARK = 'data-mistakes="1"'

# 通用型钢/工程误用条目（每条为中英对照）
GENERIC = [
    ("单位混淆：尺寸以 mm 输入，惯性矩结果以 cm⁴、抵抗矩以 cm³ 输出；跨单位代入会导致 10²～10⁴ 倍错误。",
     "Unit mix-up: dimensions are entered in mm while I is reported in cm⁴ and W in cm³; mixing units causes 10²–10⁴ times errors."),
    ("把理论重量当作结算重量：未计入尺寸负偏差、轧制圆角与镀锌层，采购结算应以质保书或过磅为准。",
     "Treating theoretical weight as settlement weight: tolerances, rolling fillets and zinc coating are excluded; use mill certificates or weighing."),
    ("将截面特性直接用于稳定验算：强度 σ≤f 合格不代表整体稳定合格，还须按 GB 50017—2017 验算长细比与 φ 稳定系数。",
     "Using section properties directly for stability: passing σ≤f does not guarantee buckling safety; check slenderness and φ per GB 50017-2017."),
]

SPECIFIC = {
    "engineering/unit-conversion": [
        ("应力单位 MPa 与 N/mm² 数值相同，但与 kN/m²、Pa 混用会造成 10³～10⁶ 倍误差。",
         "1 MPa = 1 N/mm²; confusing it with kN/m² or Pa causes 10³–10⁶ fold errors."),
        ("力矩单位 kN·m 与 N·m 相差 1000 倍，输入前先确认荷载与跨度单位。",
         "kN·m and N·m differ by 1000; confirm load and span units before entering."),
        ("温度、力与质量单位不可直接互换，kg 是质量、kN 是力，换算需乘以 g。",
         "Mass (kg) and force (kN) are not interchangeable; conversion requires multiplying by g."),
    ],
    "engineering/section-properties": [
        ("惯性矩 Ix 为强轴、Iy 为弱轴，截面旋转 90° 后不可沿用原轴名称。",
         "Ix is the strong axis and Iy the weak axis; do not reuse axis labels after rotating a section 90°."),
        ("薄壁开口截面抗扭刚度极低，不能用 Ix+Iy 代替扭转常数 It。",
         "Open thin-walled sections have very low torsional stiffness; Ix+Iy cannot replace the torsion constant It."),
        ("组合截面须用平行轴定理 I'=I+A·d² 移轴，漏算 A·d² 会严重低估惯性矩。",
         "Built-up sections require the parallel-axis theorem I'=I+A·d²; omitting A·d² severely underestimates I."),
    ],
    "engineering/simply-supported-beam": [
        ("均布荷载 q 单位为 kN/m、集中力 P 为 kN、跨度 L 为 m；勿把 mm 直接代入挠度公式。",
         "Use q in kN/m, P in kN and L in m; never substitute mm directly into the deflection formula."),
        ("挠度 f 计算需 E（钢约 206000 N/mm²）与 I（mm⁴）单位一致，或统一换算为 kN·m²。",
         "Deflection requires consistent E (≈206000 N/mm²) and I (mm⁴), or a consistent kN·m² system."),
        ("简支梁仅适用于两端铰接、无轴向约束的理想模型；连续梁、悬臂梁与固定端梁不可套用。",
         "The simply supported model assumes ideal pins at both ends; continuous, cantilever and fixed-ended beams cannot use these equations."),
        ("支座反力 RA+RB 应等于总竖向荷载，可用该平衡条件快速自查。",
         "Check RA+RB equals total vertical load as a quick equilibrium sanity check."),
    ],
    "engineering/stress-check": [
        ("轴心受压必须验算稳定 N/(φA)≤f，仅验算强度 N/A≤f 是不完整的。",
         "Axial compression must check stability N/(φA)≤f; strength N/A≤f alone is incomplete."),
        ("稳定系数 φ 按截面类别 a/b/c/d 与长细比 λ=l₀/i 查取，选错截面类别会高估承载力。",
         "The stability factor φ depends on section class a/b/c/d and slenderness λ=l₀/i; wrong class overestimates capacity."),
        ("计算长度 l₀ 不是几何长度：须结合支承条件取 μ·l（如两端铰 μ=1、悬臂 μ=2）。",
         "Effective length l₀ is not the geometric length: use μ·l per end conditions (μ=1 pinned-pinned, μ=2 cantilever)."),
        ("应力设计值 f 与钢材牌号和板厚有关，Q235 与 Q355 不可混用。",
         "Design strength f depends on steel grade and plate thickness; do not mix Q235 with Q355."),
    ],
    "engineering/radius-of-gyration-calculator": [
        ("回转半径 i=√(I/A) 必须取对应屈曲轴的 I（ix 用 Ix、iy 用 Iy），不可混用。",
         "Radius of gyration i=√(I/A) must use the I of the corresponding buckling axis (ix↔Ix, iy↔Iy)."),
        ("计算长度系数 μ 与支座约束相关，l₀=μ·l 不可直接取构件几何长度。",
         "Effective length l₀=μ·l depends on end restraint; do not simply use the geometric length."),
        ("容许长细比按压杆/拉杆、承重/非承重分别取值，见 GB 50017—2017 表 7.4.6。",
         "Allowable slenderness differs for compression/tension and load-bearing/bracing members; see GB 50017-2017 Table 7.4.6."),
    ],
    "engineering/geometric-construction-analysis": [
        ("W≤0 只是几何不变的必要条件；三铰共线或三链杆共点仍为瞬变体系。",
         "W≤0 is only necessary; collinear hinges or concurrent links still form an instantaneous mechanism."),
        ("复铰须折算为单铰数（连接 n 个刚片的复铰相当于 n−1 个单铰），否则 W 算错。",
         "A multiple hinge connecting n bodies counts as n−1 simple hinges; otherwise W is wrong."),
        ("数支座链杆时固定端提供 3 个约束、固定铰 2 个、活动铰 1 个。",
         "Support constraints: fixed end 3, pinned support 2, roller support 1."),
    ],
    "engineering/influence-line": [
        ("影响线横轴是单位荷载位置，内力图横轴是结构坐标，两者含义不同不可混读。",
         "The influence-line abscissa is the load position, not the structural coordinate of a force diagram."),
        ("剪力影响线在截面 C 处跃变 1，不能画成连续折线。",
         "The shear influence line jumps by 1 at section C; do not draw it as a continuous line."),
        ("均布活载只应布置在影响线同号区，正负区同时布满会相互抵消并低估极值。",
         "Uniform live load should cover only one sign region; loading both signs cancels and underestimates the extreme."),
    ],
}

# 9 个型钢截面计算器 + 3 张规格表 + 2 个材料页的针对性提示
SEC_SPECIFIC = {
    "geometry/h-beam-calculator": ("H 型钢 HW/HM/HN 系列区分翼缘宽厚，选型时勿把 HN 当作 HW 查表。", "Distinguish HW/HM/HN series by flange width; do not substitute HN for HW."),
    "geometry/i-beam-calculator": ("工字钢 a/b/c 型腹板与翼缘厚度不同，同名高度下截面特性差异明显。", "I-beam a/b/c variants have different web/flange thickness; properties differ at the same nominal depth."),
    "geometry/channel-calculator": ("槽钢单轴对称，形心不在腹板中面，且存在剪心偏移，受弯易伴扭转。", "Channels are singly symmetric: the centroid is off the web mid-plane and shear centre offset causes torsion under bending."),
    "geometry/angle-calculator": ("等边与不等边角钢均为单轴对称，强弱轴须按形心主轴 Iu/Iv 而非水平/竖直轴判定。", "Angles are singly symmetric; principal axes Iu/Iv, not horizontal/vertical axes, govern buckling."),
    "geometry/cshape-calculator": ("C 型钢卷边尺寸 c 与壁厚 t 直接影响惯性矩，勿用无卷边开口槽钢近似。", "Lip length c and wall thickness t strongly affect C-section inertia; do not approximate with unlipped channels."),
    "geometry/zshape-calculator": ("Z 型钢檩条需考虑屋面坡向与风吸力下的侧向约束，单靠强轴强度不足。", "Z-purlins need lateral restraint checks under wind uplift; strong-axis strength alone is insufficient."),
    "geometry/tube-calculator": ("圆管内径 d=D−2t，误把外径当内径会使面积与重量明显偏大。", "Inside diameter is d=D−2t; using D as d greatly overestimates area and weight."),
    "geometry/rect-tube-calculator": ("矩形管 B、H 方向不可颠倒，且弯角半径会减小有效面积。", "Do not swap B and H for rectangular tubes; corner radii reduce effective area."),
    "geometry/round-bar-calculator": ("圆钢直径 d 单位为 mm，理论重量 0.00617·d² kg/m 仅适用于 d 以 mm 计。", "Diameter d is in mm; m=0.00617·d² kg/m only holds when d is in mm."),
    "geometry/h-beam-size-list": ("△ 基准规格优先订货；非基准规格供货周期与价格可能不同。", "Rows marked △ are preferred sizes; non-baseline sizes may differ in availability and price."),
    "geometry/hk-beam-size-list": ("HK/HE 为欧标宽翼缘系列，与国标 HW 型号不可直接等价替换。", "HK/HE wide-flange sections are not directly interchangeable with Chinese HW designations."),
    "geometry/t-beam-size-list": ("剖分 T 型钢 Cx 为重心至翼缘外侧距离，与 H 型钢的 h/2 口径不同。", "For split T-sections Cx is measured from the outer flange face, unlike h/2 for symmetric H-beams."),
    "materials/steel-weight-lookup": ("总重 M = 单重 × 总长度；多根下料时勿漏乘根数，也勿把 m 与 mm 混算。", "Total M = unit weight × total length; do not omit piece count or mix m with mm."),
    "materials/steel-database": ("「标准表」与「理论计算」来源不同，理论计算值不适合直接作结算依据。", "'Standard table' and 'Calculated' rows have different provenance; calculated values are not for settlement."),
}

GENERIC_WEIGHT = [
    ("密度 7850 kg/m³ 适用于普通碳素钢；不锈钢（约 7930）与合金钢须改钢材密度 ρ。",
     "7850 kg/m³ applies to carbon steel; stainless steel (≈7930) and alloys require a different density ρ."),
    ("结果供方案比选与工程量估算，正式设计与结算须按现行规范并以质保书复核。",
     "Results are for scheme comparison and estimation; formal design and settlement require code compliance and mill certificates."),
]


def items_for(slug):
    if slug in SPECIFIC:
        lst = list(SPECIFIC[slug])
    elif slug in SEC_SPECIFIC:
        lst = [SEC_SPECIFIC[slug]]
        lst += list(GENERIC[:2])
    else:
        lst = []
    # 保证每页至少 3 条
    for it in GENERIC + GENERIC_WEIGHT:
        if len(lst) >= 3:
            break
        if it not in lst:
            lst.append(it)
    return lst[:5]


def esc(s):
    return (s or "").replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")


def slug_of(path):
    rel = os.path.relpath(path, ROOT).replace("\\", "/")
    if rel == "index.html":
        return "home"
    return rel[:-len("/index.html")] if rel.endswith("/index.html") else rel


def inject(path):
    slug = slug_of(path)
    items = items_for(slug)
    h = io.open(path, encoding="utf-8").read()
    if MARK in h or '<p class="doc-tip">' not in h:
        return False
    lis_zh = "".join("<li>%s</li>" % esc(z) for z, e in items)
    lis_en = "".join("<li>%s</li>" % esc(e) for z, e in items)
    sec_zh = ('<section class="doc-sec doc-mistakes" %s><h2 data-zh="常见错误与误用提示" data-en="Common mistakes &amp; misuse">'
              '常见错误与误用提示</h2><ul class="doc-vars">%s</ul></section>') % (MARK, lis_zh)
    sec_en = ('<section class="doc-sec doc-mistakes" %s><h2 data-zh="Common mistakes &amp; misuse" data-en="Common mistakes &amp; misuse">'
              'Common mistakes &amp; misuse</h2><ul class="doc-vars">%s</ul></section>') % (MARK, lis_en)
    parts = re.split(r'(<article class="tool-doc doc-lang-(?:zh|en)">)', h)
    out = [parts[0]]
    for i in range(1, len(parts), 2):
        tag, body = parts[i], parts[i + 1]
        sec = sec_zh if 'doc-lang-zh' in tag else sec_en
        # 插到该 article 的 doc-tip 之前
        if '<p class="doc-tip">' in body:
            body = body.replace('<p class="doc-tip">', sec + '\n  <p class="doc-tip">', 1)
        out.append(tag)
        out.append(body)
    io.open(path, "w", encoding="utf-8").write("".join(out))
    return True


if __name__ == "__main__":
    n = 0
    for p in glob.glob(os.path.join(ROOT, "**", "index.html"), recursive=True):
        if ".edgeone" in p or os.sep + "tools" + os.sep in p:
            continue
        slug = slug_of(p)
        if slug.startswith(("engineering", "materials", "geometry")) and slug not in ("engineering", "materials", "geometry"):
            if inject(p):
                n += 1
    print("注入常见错误提示:", n, "页")
