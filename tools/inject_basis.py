# -*- coding: utf-8 -*-
"""在工具页 doc-tip 前注入「计算依据与版本」区块（P1-1）。
幂等：已有 data-basis 标记则跳过。中英文两套，按路径映射差异化规范。
用法：python tools/inject_basis.py   （扫描全部 index.html）
"""
import io, os, glob, re

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
MARK = 'data-basis="1"'

# 路径 → (中文公式来源, 中文参考规范, 英文公式来源, 英文参考规范)
BASIS = {
    # 工程
    'engineering/simply-supported-beam': ('材料力学：等截面直梁、线弹性、小变形假设；静力平衡求 RA/RB，叠加原理处理 4 类荷载',
        'GB 50017—2017《钢结构设计标准》附录 B（挠度容许值）',
        'Mechanics of materials: prismatic beam, linear elasticity, small deflection; equilibrium for RA/RB and superposition for 4 load cases',
        'GB 50017-2017 Standard for Design of Steel Structures, Appendix B (deflection limits)'),
    'engineering/stress-check': ('材料力学：轴心受力 σ=N/A、受弯 σ=M/W；轴压稳定 N/(φA)≤f，φ 按 GB 50017 附录 D Perry-Robertson 型公式',
        'GB 50017—2017《钢结构设计标准》第 6.1、6.2、7.2 节及附录 D（轴心受压稳定系数 φ）',
        'Mechanics of materials: σ=N/A, σ=M/W and axial buckling N/(φA)≤f with φ from Perry-Robertson type formula',
        'GB 50017-2017, Clauses 6.1, 6.2, 7.2 and Appendix D (axial compression stability factor φ)'),
    'engineering/section-properties': ('截面几何：面积、惯性矩、抵抗矩、回转半径的标准定义与积分',
        'GB 50017—2017《钢结构设计标准》第 3.1 节及附录',
        'Section geometry: standard definitions and integrals of area, moments of inertia, modulus and radius of gyration',
        'GB 50017-2017, Clause 3.1 and appendices'),
    'engineering/unit-conversion': ('国际单位制（SI）换算关系及常用工程单位定义',
        '《国际单位制及其应用》GB 3100—1993 与 SI 单位换算惯例',
        'SI unit relations and common engineering unit definitions',
        'GB 3100-1993 (SI units and their application) and SI conversion conventions'),
    'engineering/radius-of-gyration-calculator': ('i=√(I/A)，长细比 λ=l₀/i',
        'GB 50017—2017《钢结构设计标准》第 7.4 节及表 7.4.6（容许长细比）',
        'i=√(I/A), slenderness λ=l₀/i',
        'GB 50017-2017, Clause 7.4 and Table 7.4.6 (allowable slenderness)'),
    # 材料
    'materials/steel-weight': ('m=ρ·V，钢密度取 7.85 g/cm³',
        'GB/T 11263—2024《热轧 H 型钢和剖分 T 型钢》及 GB/T 706 型钢标准',
        'm=ρ·V with steel density 7.85 g/cm³',
        'GB/T 11263-2024 and GB/T 706 steel section standards'),
    'materials/density-conversion': ('ρ=m/V，常见工程材料密度取值表',
        '常用工程材料密度手册值（常温下）',
        'ρ=m/V, density table of common engineering materials',
        'Handbook density values of common engineering materials at ambient temperature'),
    # 几何类
    'geometry': ('初等几何，公式为标准解析式',
        '初等几何学通用公式（无特定行业规范）',
        'Elementary geometry, standard analytical formulas',
        'General elementary geometry formulas (no specific industry code)'),
    # 型钢计算器
    'geometry/h-beam-calculator': ('截面特性多边形积分（含轧制圆角修正）',
        'GB/T 11263—2024《热轧 H 型钢和剖分 T 型钢》',
        'Polygon integration of section properties (rolling fillets included)',
        'GB/T 11263-2024 Hot-rolled H and split T sections'),
    'geometry/i-beam-calculator': ('截面特性多边形积分（含轧制圆角修正）',
        'GB/T 706—2016《热轧型钢》',
        'Polygon integration of section properties (rolling fillets included)',
        'GB/T 706-2016 Hot-rolled steel sections'),
    'geometry/channel-calculator': ('截面特性多边形积分（含轧制圆角修正）',
        'GB/T 706—2016《热轧型钢》（槽钢）',
        'Polygon integration of section properties (rolling fillets included)',
        'GB/T 706-2016 Hot-rolled steel sections (channels)'),
    'geometry/angle-calculator': ('截面特性多边形积分（含轧制圆角修正）',
        'GB/T 706—2016《热轧型钢》（角钢）',
        'Polygon integration of section properties (rolling fillets included)',
        'GB/T 706-2016 Hot-rolled steel sections (angles)'),
    'geometry/cshape-calculator': ('薄壁截面特性计算（含圆角）',
        'GB/T 2978—2013《冷弯型钢》',
        'Thin-walled section properties (fillets included)',
        'GB/T 2978-2013 Cold-formed steel sections'),
    'geometry/zshape-calculator': ('薄壁截面特性计算（含圆角）',
        'GB/T 2978—2013《冷弯型钢》',
        'Thin-walled section properties (fillets included)',
        'GB/T 2978-2013 Cold-formed steel sections'),
    'geometry/tube-calculator': ('圆环截面 A=π/4(D²−d²)，m=ρ·A',
        'GB/T 8162—2018《结构用无缝钢管》/ GB/T 3091 焊接钢管',
        'Annular section A=π/4(D²−d²), m=ρ·A',
        'GB/T 8162-2018 seamless steel tubes / GB/T 3091 welded tubes'),
    'geometry/rect-tube-calculator': ('矩形空心截面特性计算（含圆角）',
        'GB/T 6728—2017《结构用冷弯空心型钢》',
        'Rectangular hollow section properties (fillets included)',
        'GB/T 6728-2017 Cold-formed hollow steel sections'),
    'geometry/round-bar-calculator': ('圆截面 A=πd²/4，m=ρ·A',
        'GB/T 702—2017《热轧钢棒尺寸、外形、重量及允许偏差》',
        'Circular section A=πd²/4, m=ρ·A',
        'GB/T 702-2017 Hot-rolled steel bars'),
    # 型钢规格表
    'geometry/h-beam-size-list': ('型钢尺寸、截面面积、理论重量与截面特性（以标准表为准）',
        'GB/T 11263—2024《热轧 H 型钢和剖分 T 型钢》附录',
        'Section dimensions, area, weight and properties (per standard tables)',
        'GB/T 11263-2024, appendix'),
    'geometry/hk-beam-size-list': ('欧标宽翼缘型钢尺寸与截面特性',
        'EN 10034（热轧 H 型钢尺寸与截面特性）',
        'European wide-flange section dimensions and properties',
        'EN 10034 (structural steel I and H sections)'),
    'geometry/t-beam-size-list': ('剖分 T 型钢尺寸、截面特性与重心',
        'GB/T 11263—2024《热轧 H 型钢和剖分 T 型钢》',
        'Split T-section dimensions, properties and centroid',
        'GB/T 11263-2024 Hot-rolled H and split T sections'),
    # 新增页面（本轮任务书）
    'engineering/geometric-construction-analysis': ('结构力学平面体系几何组成分析：计算自由度 W=3m−(3g+2h+r)、W=2j−b−r 及两刚片/三刚片/二元体规则',
        '结构力学通用教材与 GB 50017—2017《钢结构设计标准》第 3 章（结构体系要求）',
        'Structural mechanics composition rules: W=3m−(3g+2h+r), W=2j−b−r and two-body / three-body / dyad rules',
        'Standard structural mechanics texts and GB 50017-2017, Clause 3 (structural system requirements)'),
    'engineering/influence-line': ('影响线定义、静定梁平衡方程与 Müller-Breslau 机动法',
        '结构力学通用教材（静定结构影响线）及 GB 50017—2017 附录 B',
        'Influence-line definition, determinate beam equilibrium and Müller-Breslau kinematic principle',
        'Standard structural mechanics texts (influence lines) and GB 50017-2017 Appendix B'),
    'materials/steel-weight-lookup': ('理论重量 m=ρ·A，钢密度 ρ=7850 kg/m³；GB/T 702、GB/T 706、GB/T 8162、GB/T 3091、GB/T 6728、GB/T 11263 公称尺寸',
        'GB/T 702—2017、GB/T 706—2016、GB/T 8162—2018、GB/T 3091—2015、GB/T 6728—2017、GB/T 11263—2024',
        'Theoretical weight m=ρ·A at ρ=7850 kg/m³ from nominal standard dimensions',
        'GB/T 702-2017, GB/T 706-2016, GB/T 8162-2018, GB/T 3091-2015, GB/T 6728-2017, GB/T 11263-2024'),
    'materials/steel-database': ('H/HK/T 型钢采用 GB/T 11263—2024 标准表原值；其余按国标公称尺寸与同源截面引擎/解析式计算（ρ=7850 kg/m³）',
        'GB/T 11263—2024、GB/T 706—2016、GB/T 702—2017、GB/T 8162—2018、GB/T 3091—2015、GB/T 6728—2017、GB/T 2978—2013、JG/T 137—2007、GB/T 709—2019、GB/T 3277—2013、GB/T 1499.2—2018、GB 2585—2021、GB/T 11264—2012、GB/T 20118—2017、YB/T 5055—2014',
        'H/HK/T rows verbatim from GB/T 11263-2024; other rows computed from nominal standard dimensions at ρ=7850 kg/m³',
        'GB/T 11263-2024, GB/T 706-2016, GB/T 702-2017, GB/T 8162-2018, GB/T 3091-2015, GB/T 6728-2017, GB/T 2978-2013, JG/T 137-2007, GB/T 709-2019, GB/T 3277-2013, GB/T 1499.2-2018, GB 2585-2021, GB/T 11264-2012, GB/T 20118-2017, YB/T 5055-2014'),
}

def get_basis(slug):
    if slug in BASIS:
        return BASIS[slug]
    b = slug.split('/')[0]
    if b in ('engineering','materials'):
        return BASIS.get(b, BASIS['geometry'])
    # 其余几何子页
    return BASIS['geometry']

def tz(v): return v.replace('&','&amp;').replace('<','&lt;').replace('>','&gt;').replace('"','&quot;')

def make_block(slug):
    src_z, code_z, src_e, code_e = get_basis(slug)
    z = ('<section class="doc-sec doc-basis" %s><h2>计算依据与版本</h2><ul class="doc-vars">'
         '<li><b>公式来源</b><span>%s</span></li>'
         '<li><b>参考规范</b><span>%s</span></li>'
         '<li><b>数据版本</b><span>型钢数据依据 GB/T 11263—2024，2026-12 校核</span></li>'
         '<li><b>适用范围</b><span>方案比选与快速校核；不替代施工图设计与正式计算书</span></li>'
         '<li><b>维护单位</b><span>聊城鑫垚建筑设计有限公司（鑫垚设计）</span></li>'
         '</ul></section>\n  ') % (MARK, tz(src_z), tz(code_z))
    e = ('<section class="doc-sec doc-basis" %s><h2>Basis &amp; Version</h2><ul class="doc-vars">'
         '<li><b>Source</b><span>%s</span></li>'
         '<li><b>Reference code</b><span>%s</span></li>'
         '<li><b>Data version</b><span>Steel data per GB/T 11263-2024, checked 2026-12</span></li>'
         '<li><b>Scope</b><span>Scheme comparison and quick checks; not a substitute for construction drawings or formal calculations</span></li>'
         '<li><b>Maintained by</b><span>Liaocheng Xinyao Architectural Design Co., Ltd.</span></li>'
         '</ul></section>\n  ') % (MARK, tz(src_e), tz(code_e))
    return z, e

def slug_of(path):
    rel = os.path.relpath(path, ROOT).replace('\\','/')
    if rel == 'index.html': return 'home'
    rel = rel[:-len('/index.html')] if rel.endswith('/index.html') else rel
    return rel

def process(path):
    h = io.open(path, encoding='utf-8').read()
    if MARK in h:
        return 0
    slug = slug_of(path)
    # 首页按中文“首页”处理，.engineering 等分组按各自
    if slug == 'home':
        z,e = make_block('geometry')
    else:
        z,e = make_block(slug)
    parts = h.split('<p class="doc-tip">')
    if len(parts) < 3:
        return 0
    out = parts[0]
    for i, seg in enumerate(parts[1:]):
        ins = z if i == 0 else e
        out += ins + '<p class="doc-tip">' + seg
    io.open(path, 'w', encoding='utf-8').write(out)
    return 1

if __name__ == '__main__':
    n = 0
    for p in glob.glob(os.path.join(ROOT, '**', 'index.html'), recursive=True):
        if '.edgeone' in p or os.sep+'tools'+os.sep in p:
            continue
        n += process(p)
    print('已注入依据区块页面数:', n)
