# -*- coding: utf-8 -*-
"""生成两个结构力学静态教学页（双语 + SVG 图例）：
  /engineering/geometric-construction-analysis/  几何构造分析与静定结构判别
  /engineering/influence-line/                   简支梁影响线与最不利荷载位置
复用 index.html 模板，接入 postbuild 依据区块、FAQ、相关链接与 sitemap。
"""
import io, json, os, re, sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, HERE)
import seo_common
from build_steel_db_pages import shell, esc, doc_pair

# ---------- P1-3 SVG 图例 ----------
def svg_geo():
    def t(zh, en):
        return '<text data-zh="%s" data-en="%s">%s</text>' % (esc(zh), esc(en), esc(zh))
    def wrap(title_zh, title_en, body):
        return ('<figure class="teach-fig"><svg viewBox="0 0 300 150" xmlns="http://www.w3.org/2000/svg" role="img">'
                '<title data-zh="%s" data-en="%s">%s</title>%s</svg>'
                '<figcaption data-zh="%s" data-en="%s">%s</figcaption></figure>') % (
                    esc(title_zh), esc(title_en), esc(title_zh), body,
                    esc(title_zh), esc(title_en), esc(title_zh))
    # 1 两刚片三链杆（不交于一点）→ 几何不变
    f1 = wrap("三链杆不共点：几何不变", "Three links not concurrent: stable",
        '<rect x="40" y="20" width="60" height="110" fill="none" stroke="#6f9dff" stroke-width="2"/>'
        '<rect x="200" y="20" width="60" height="110" fill="none" stroke="#6f9dff" stroke-width="2"/>'
        '<line x1="100" y1="45" x2="200" y2="35" stroke="#f59e0b" stroke-width="2"/>'
        '<line x1="100" y1="80" x2="200" y2="80" stroke="#f59e0b" stroke-width="2"/>'
        '<line x1="100" y1="115" x2="200" y2="125" stroke="#f59e0b" stroke-width="2"/>'
        + '<text x="52" y="80" data-zh="刚片 I" data-en="Body I">刚片 I</text>'
        + '<text x="212" y="80" data-zh="刚片 II" data-en="Body II">刚片 II</text>')
    # 2 三链杆交于一点 → 瞬变
    f2 = wrap("三链杆交于一点：瞬变体系", "Three concurrent links: instantaneous mechanism",
        '<rect x="40" y="20" width="60" height="110" fill="none" stroke="#6f9dff" stroke-width="2"/>'
        '<rect x="200" y="20" width="60" height="110" fill="none" stroke="#6f9dff" stroke-width="2"/>'
        '<line x1="100" y1="40" x2="200" y2="75" stroke="#f87171" stroke-width="2"/>'
        '<line x1="100" y1="75" x2="200" y2="75" stroke="#f87171" stroke-width="2"/>'
        '<line x1="100" y1="110" x2="200" y2="75" stroke="#f87171" stroke-width="2"/>'
        '<circle cx="150" cy="75" r="4" fill="#f87171"/>'
        '<text x="52" y="80" data-zh="刚片 I" data-en="Body I">刚片 I</text>'
        '<text x="212" y="80" data-zh="刚片 II" data-en="Body II">刚片 II</text>'
        '<text x="136" y="60" data-zh="共点 O" data-en="Point O">共点 O</text>')
    # 3 三刚片三铰不共线 → 几何不变
    f3 = wrap("三刚片三铰不共线：几何不变", "Three non-collinear hinges: stable",
        '<polygon points="150,20 60,125 240,125" fill="none" stroke="#6f9dff" stroke-width="2"/>'
        '<circle cx="150" cy="20" r="5" fill="#f59e0b"/><circle cx="60" cy="125" r="5" fill="#f59e0b"/><circle cx="240" cy="125" r="5" fill="#f59e0b"/>'
        '<text x="140" y="12" data-zh="铰 A" data-en="Hinge A">铰 A</text>'
        '<text x="30" y="142" data-zh="铰 B" data-en="Hinge B">铰 B</text>'
        '<text x="235" y="142" data-zh="铰 C" data-en="Hinge C">铰 C</text>')
    # 4 三铰共线 → 瞬变
    f4 = wrap("三铰共线：瞬变体系", "Three collinear hinges: instantaneous mechanism",
        '<line x1="40" y1="85" x2="260" y2="85" stroke="#cbd5e1" stroke-width="1" stroke-dasharray="4 4"/>'
        '<path d="M 60 85 Q 105 25 150 85 Q 195 25 240 85" fill="none" stroke="#f87171" stroke-width="2"/>'
        '<circle cx="60" cy="85" r="5" fill="#f59e0b"/><circle cx="150" cy="85" r="5" fill="#f59e0b"/><circle cx="240" cy="85" r="5" fill="#f59e0b"/>'
        '<text x="138" y="105" data-zh="三铰共线" data-en="Collinear hinges">三铰共线</text>')
    return '<div class="teach-figs">' + f1 + f2 + f3 + f4 + '</div>'


def svg_influence():
    def t(x, y, zh, en):
        return '<text x="%g" y="%g" data-zh="%s" data-en="%s">%s</text>' % (x, y, esc(zh), esc(en), esc(zh))
    def ax():
        return ('<line x1="30" y1="115" x2="270" y2="115" stroke="#cbd5e1" stroke-width="1.5"/>'
                '<line x1="30" y1="115" x2="30" y2="20" stroke="#cbd5e1" stroke-width="1.5"/>'
                '<circle cx="30" cy="115" r="4" fill="#6f9dff"/><circle cx="270" cy="115" r="4" fill="#6f9dff"/>'
                + t(18, 132, "A", "A") + t(262, 132, "B", "B") + t(130, 132, "L", "L"))
    def wrap(title_zh, title_en, body):
        return ('<figure class="teach-fig"><svg viewBox="0 0 300 155" xmlns="http://www.w3.org/2000/svg" role="img">'
                '<title data-zh="%s" data-en="%s">%s</title>%s</svg>'
                '<figcaption data-zh="%s" data-en="%s">%s</figcaption></figure>') % (
                    esc(title_zh), esc(title_en), esc(title_zh), body, esc(title_zh), esc(title_en), esc(title_zh))
    f1 = wrap("支座反力 RA 影响线", "Influence line for reaction RA",
              ax() + '<polygon points="30,30 270,115" fill="rgba(111,157,255,.2)" stroke="#6f9dff" stroke-width="2.5"/>'
              + t(38, 26, "1", "1") + t(96, 75, "(L−x)/L", "(L−x)/L"))
    f2 = wrap("支座反力 RB 影响线", "Influence line for reaction RB",
              ax() + '<polygon points="30,115 270,30" fill="rgba(111,157,255,.2)" stroke="#6f9dff" stroke-width="2.5"/>'
              + t(256, 26, "1", "1") + t(140, 75, "x/L", "x/L"))
    f3 = wrap("截面 C 剪力 VC 影响线", "Influence line for shear at section C",
              ax() + '<polygon points="30,115 120,35 120,115" fill="rgba(248,113,113,.2)" stroke="#f87171" stroke-width="2"/>'
              + '<polygon points="120,115 120,20 270,115" fill="rgba(111,157,255,.2)" stroke="#6f9dff" stroke-width="2"/>'
              + '<line x1="120" y1="18" x2="120" y2="120" stroke="#f59e0b" stroke-width="1" stroke-dasharray="3 3"/>'
              + t(112, 148, "C", "C") + t(35, 92, "−a/L", "−a/L") + t(200, 92, "b/L", "b/L"))
    f4 = wrap("截面 C 弯矩 MC 影响线", "Influence line for moment at section C",
              ax() + '<polygon points="30,115 120,35 270,115" fill="rgba(111,157,255,.22)" stroke="#6f9dff" stroke-width="2.5"/>'
              + '<line x1="120" y1="18" x2="120" y2="120" stroke="#f59e0b" stroke-width="1" stroke-dasharray="3 3"/>'
              + t(112, 148, "C", "C") + t(125, 30, "ab/L", "ab/L") + t(60, 140, "a", "a") + t(185, 140, "b", "b"))
    return '<div class="teach-figs">' + f1 + f2 + f3 + f4 + '</div>'


def build_geo_page():
    path = "engineering/geometric-construction-analysis"
    title = "几何构造分析与静定结构判别 | 自由度 W 公式 - 工程计算工具箱"
    desc = "结构力学几何构造分析教学：平面体系计算自由度 W=3m−(3g+2h+r)、桁架 W=2j−b−r，两刚片/三刚片/二元体规则，几何不变、常变与瞬变体系判别图例与算例。"
    h1 = "几何构造分析与静定结构判别"
    h1_en = "Geometric Construction Analysis & Static Determinacy"
    lead = "用计算自由度与组成规则判断平面杆系是否几何不变、有无多余约束，避免把瞬变体系误当作可承载结构。适用于结构力学习题与方案初步核查。"
    lead_en = "Determine whether a plane bar system is geometrically stable, statically determinate or an instantaneous mechanism using degrees of freedom and composition rules."
    formulas_zh = ("<ul class=\"doc-formulas\">"
                   "<li><b>刚片体系计算自由度</b><span>W = 3m − (3g + 2h + r)</span></li>"
                   "<li><b>铰结链杆（桁架）体系</b><span>W = 2j − b − r</span></li>"
                   "<li><b>超静定次数</b><span>n = −W（几何不变体系）</span></li>"
                   "</ul><ul class=\"doc-vars\">"
                   "<li><b>m</b><span>刚片数（含地基可作一刚片）</span></li>"
                   "<li><b>g</b><span>单刚结数（每个刚结提供 3 个约束）</span></li>"
                   "<li><b>h</b><span>单铰数（每个单铰提供 2 个约束；复铰折算为单铰数）</span></li>"
                   "<li><b>r</b><span>支座链杆数（固定铰 2、活动铰 1、固定端 3）</span></li>"
                   "<li><b>j / b</b><span>桁架结点数 / 链杆（杆件）数</span></li>"
                   "</ul>")
    formulas_en = ("<ul class=\"doc-formulas\">"
                   "<li><b>Rigid-body system DOF</b><span>W = 3m − (3g + 2h + r)</span></li>"
                   "<li><b>Pin-jointed truss DOF</b><span>W = 2j − b − r</span></li>"
                   "<li><b>Degree of static indeterminacy</b><span>n = −W (for stable systems)</span></li>"
                   "</ul><ul class=\"doc-vars\">"
                   "<li><b>m</b><span>Number of rigid bodies</span></li>"
                   "<li><b>g</b><span>Rigid joints (3 constraints each)</span></li>"
                   "<li><b>h</b><span>Simple hinges (2 constraints each; multiple hinges converted)</span></li>"
                   "<li><b>r</b><span>Support links (pin 2, roller 1, fixed 3)</span></li>"
                   "<li><b>j / b</b><span>Truss joints / members</span></li>"
                   "</ul>")
    rules_zh = ("<ol class=\"teach-steps\">"
                "<li><b>先算 W：</b>W &gt; 0 必为几何可变；W ≤ 0 只是几何不变的必要条件，还须做构造分析。</li>"
                "<li><b>两刚片规则：</b>两刚片用不交于一点也不全平行的三根链杆相联，组成无多余约束的几何不变体系；若三杆交于一点或全平行，则为瞬变。</li>"
                "<li><b>三刚片规则：</b>三刚片用不在同一直线上的三个铰两两相联，组成无多余约束的几何不变体系；三铰共线为瞬变。</li>"
                "<li><b>二元体规则：</b>在体系上增加或拆除二元体（两根不共线链杆联结一个新结点），不改变原体系几何组成性质。</li>"
                "<li><b>多余约束：</b>若 W &lt; 0 且体系几何不变，则多余约束数 = −W，为超静定结构。</li></ol>")
    rules_en = ("<ol class=\"teach-steps\">"
                "<li><b>Compute W first:</b> W &gt; 0 always means a mechanism; W ≤ 0 is only necessary, not sufficient.</li>"
                "<li><b>Two-body rule:</b> Two rigid bodies connected by three links that are neither concurrent nor all parallel form a stable system with no redundant constraint.</li>"
                "<li><b>Three-body rule:</b> Three rigid bodies joined pairwise by three hinges not on one straight line form a stable system; collinear hinges give an instantaneous mechanism.</li>"
                "<li><b>Dyad rule:</b> Adding or removing a dyad (a new joint with two non-collinear links) does not change geometric stability.</li>"
                "<li><b>Redundancy:</b> If W &lt; 0 and stable, the number of redundant constraints is −W (statically indeterminate).</li></ol>")
    ex_zh = ("<table class=\"doc-example\"><thead><tr><th>算例</th><th>计算过程</th><th>结论</th></tr></thead><tbody>"
             "<tr><td>简支梁（1 刚片 + 固定铰 2 + 活动铰 1）</td><td>W = 3×1 − 3 = 0</td><td>几何不变、无多余约束（静定）</td></tr>"
             "<tr><td>三铰拱（2 刚片 + 1 内铰 + 2 固定铰）</td><td>W = 3×2 − (2 + 4) = 0，三铰不共线</td><td>几何不变、静定</td></tr>"
             "<tr><td>5 结点 7 杆桁架 + 3 支座链杆</td><td>W = 2×5 − 7 − 3 = 0</td><td>需再核查三角形构造，满足则静定</td></tr>"
             "<tr><td>三链杆交于一点的两刚片</td><td>W = 0，但三杆共点</td><td>瞬变体系，不能作为结构</td></tr></tbody></table>")
    ex_en = ("<table class=\"doc-example\"><thead><tr><th>Example</th><th>Calculation</th><th>Conclusion</th></tr></thead><tbody>"
             "<tr><td>Simply supported beam (1 body, pin 2 + roller 1)</td><td>W = 3×1 − 3 = 0</td><td>Stable, determinate</td></tr>"
             "<tr><td>Three-hinged arch (2 bodies, 1 internal hinge, 2 pins)</td><td>W = 3×2 − (2 + 4) = 0, hinges non-collinear</td><td>Stable, determinate</td></tr>"
             "<tr><td>Truss: 5 joints, 7 members, 3 support links</td><td>W = 2×5 − 7 − 3 = 0</td><td>Determinate if triangulated</td></tr>"
             "<tr><td>Two bodies with three concurrent links</td><td>W = 0 but links concurrent</td><td>Instantaneous mechanism</td></tr></tbody></table>")
    sections_zh = [("计算自由度与符号", formulas_zh), ("判别规则", rules_zh),
                   ("几何不变 / 瞬变图例", svg_geo()), ("算例", ex_zh)]
    sections_en = [("Degrees of freedom & symbols", formulas_en), ("Composition rules", rules_en),
                   ("Stable vs instantaneous mechanisms", svg_geo()), ("Worked examples", ex_en)]
    faqs = [("W=0 是否一定几何不变？", "不一定。W≤0 只是必要条件；若三铰共线、三链杆交于一点或全平行，W 仍为 0，但属于瞬变体系，需按组成规则进一步判别。",
             "Does W=0 guarantee stability?", "No. W≤0 is only necessary; collinear hinges or concurrent/parallel links give W=0 yet form an instantaneous mechanism."),
            ("地基如何计入刚片数？", "通常把地基单独视为一个刚片，或与支承结构合并计数；只要 m、g、h、r 口径前后一致，W 结果相同。",
             "How is the ground counted?", "Treat the ground as one rigid body, consistently across m, g, h and r; W is invariant under a consistent convention."),
            ("瞬变体系为什么不能作结构？", "瞬变体系在微小荷载下即产生有限位移或极大的内力，几何形状不稳定，不能承载。",
             "Why are instantaneous mechanisms unusable?", "They undergo finite displacement or unbounded internal force under infinitesimal load and cannot carry load.")]
    crumbs = [("首页", "/"), ("工程计算器", "/engineering/"), ("几何构造分析", "/" + path + "/")]
    crumbs_en = [("Home", "/"), ("Engineering Calculator", "/engineering/"), ("Geometric Analysis", "/" + path + "/")]
    widget = '<article class="teach-hero"><h2 data-zh="一图看懂：W ≤ 0 只是必要条件" data-en="Key idea: W ≤ 0 is only necessary">一图看懂：W ≤ 0 只是必要条件</h2><p data-zh="先看自由度，再用两刚片/三刚片/二元体规则逐层组装，最后排除三铰共线与三链杆共点的瞬变情形。" data-en="Compute W first, then assemble by the two-body / three-body / dyad rules, and finally rule out collinear hinges and concurrent links.">先看自由度，再用两刚片/三刚片/二元体规则逐层组装，最后排除三铰共线与三链杆共点的瞬变情形。</p>' + svg_geo() + '</article>'
    article = doc_pair(h1, lead, h1_en, lead_en, crumbs, crumbs_en, sections_zh, sections_en, faqs,
                       seo_common.related_for(path),
                       "依据结构力学平面体系几何组成分析通用规则（计算自由度 W=3m−(3g+2h+r)、W=2j−b−r；两刚片、三刚片与二元体规则）。",
                       "Based on standard structural mechanics composition rules for plane systems (W=3m−(3g+2h+r), W=2j−b−r; two-body, three-body and dyad rules).")
    return shell(path, title, desc, h1, h1_en, lead, lead_en, widget, article, crumbs, crumbs_en, faqs,
                 "几何构造分析,计算自由度,静定结构判别,瞬变体系,两刚片规则,三刚片规则,二元体,结构力学", "")


def build_influence_page():
    path = "engineering/influence-line"
    title = "简支梁影响线 | 反力/剪力/弯矩与最不利荷载 - 工程计算工具箱"
    desc = "结构力学影响线教学：简支梁支座反力 RA/RB、任意截面剪力 VC 与弯矩 MC 的影响线公式与 SVG 图，机动法（Müller-Breslau）原理、最不利荷载位置判别与算例。"
    h1 = "简支梁影响线与最不利荷载位置"
    h1_en = "Influence Lines of Simply Supported Beams"
    lead = "单位移动荷载 P=1 沿梁移动时，反力、剪力、弯矩随位置变化的图形与公式；用于确定移动荷载（车辆、吊车）的最不利布置。"
    lead_en = "Influence lines and equations for reactions, shear and bending moment under a unit moving load P=1, used to locate the worst-case position of moving loads."
    formulas_zh = ("<ul class=\"doc-formulas\">"
                   "<li><b>RA 影响线</b><span>y = (L − x) / L（左端 1，右端 0）</span></li>"
                   "<li><b>RB 影响线</b><span>y = x / L（左端 0，右端 1）</span></li>"
                   "<li><b>截面 C 弯矩 MC</b><span>峰值 = a·b / L（荷载位于 C 点时）</span></li>"
                   "<li><b>截面 C 剪力 VC（左侧）</b><span>荷载在 C 左：−(L−x)/L；在 C 右：x/L（在 C 处跃变 1）</span></li>"
                   "</ul><ul class=\"doc-vars\">"
                   "<li><b>L</b><span>梁跨度</span></li><li><b>x</b><span>单位荷载距左支座 A 的距离</span></li>"
                   "<li><b>a / b</b><span>截面 C 距左支座 A / 右支座 B 的距离，a + b = L</span></li></ul>")
    formulas_en = ("<ul class=\"doc-formulas\">"
                   "<li><b>RA influence line</b><span>y = (L − x) / L (1 at A, 0 at B)</span></li>"
                   "<li><b>RB influence line</b><span>y = x / L (0 at A, 1 at B)</span></li>"
                   "<li><b>Moment at C</b><span>Peak = a·b / L (load at C)</span></li>"
                   "<li><b>Shear at C (left face)</b><span>Load left of C: −(L−x)/L; right of C: x/L (jump of 1 at C)</span></li>"
                   "</ul><ul class=\"doc-vars\">"
                   "<li><b>L</b><span>Span</span></li><li><b>x</b><span>Distance of unit load from left support A</span></li>"
                   "<li><b>a / b</b><span>Distance from C to A / B, a + b = L</span></li></ul>")
    rules_zh = ("<ol class=\"teach-steps\">"
                "<li><b>单个集中力：</b>把荷载放在所求量值影响线的最大纵标处（求 MC 最大时置于截面 C；求 RA 最大时置于 A）。</li>"
                "<li><b>均布活载：</b>沿影响线同号区满布（求最大正值时只布正区；求最小/负值时只布负区），总量 = q × 影响线该区面积。</li>"
                "<li><b>一组移动集中力：</b>临界荷载位于某折点，且左右两段荷载合力与斜率满足变号条件：ΣP左 / a 与 ΣP右 / b 分处折点两侧时取得极值。</li>"
                "<li><b>机动法（Müller-Breslau）：</b>撤去所求量值对应的约束，使体系沿该量值正方向发生单位虚位移，所得虚位移图即影响线形状（静定结构为折线图）。</li></ol>")
    rules_en = ("<ol class=\"teach-steps\">"
                "<li><b>Single concentrated load:</b> place it at the largest ordinate of the relevant influence line (at C for maximum MC, at A for maximum RA).</li>"
                "<li><b>Uniform live load:</b> load the region of one sign fully; effect = q × signed area of that region.</li>"
                "<li><b>Train of moving loads:</b> a critical load sits at a vertex when the resultant of loads on the left and right branches satisfies the slope-change criterion.</li>"
                "<li><b>Kinematic method (Müller-Breslau):</b> release the constraint corresponding to the quantity and impose a unit virtual displacement in its positive direction; the displaced shape is the influence line.</li></ol>")
    ex_zh = ("<table class=\"doc-example\"><thead><tr><th>项目</th><th>算例（L = 12 m，C 距 A 为 a = 4 m，b = 8 m）</th></tr></thead><tbody>"
             "<tr><td>MC 影响线峰值</td><td>a·b/L = 4×8/12 = 2.667 m；P = 100 kN 置于 C 时 MC,max = 266.7 kN·m</td></tr>"
             "<tr><td>RA 最大</td><td>P 置于 A：RA = 100 kN；均布 q = 20 kN/m 满跨：RA = qL/2 = 120 kN</td></tr>"
             "<tr><td>VC（左截面）最大正/负</td><td>影响线正区面积 = b²/(2L)=2.667 m，负区面积 = −a²/(2L)=−0.667 m；q=20 kN/m 时 +53.3 / −13.3 kN</td></tr></tbody></table>")
    ex_en = ("<table class=\"doc-example\"><thead><tr><th>Item</th><th>Example (L = 12 m, C at a = 4 m from A, b = 8 m)</th></tr></thead><tbody>"
             "<tr><td>Peak of MC influence line</td><td>a·b/L = 4×8/12 = 2.667 m; P = 100 kN at C gives MC,max = 266.7 kN·m</td></tr>"
             "<tr><td>Maximum RA</td><td>P at A: RA = 100 kN; UDL q = 20 kN/m full span: RA = qL/2 = 120 kN</td></tr>"
             "<tr><td>Max +/− shear at C (left face)</td><td>Positive area = b²/(2L)=2.667 m, negative = −a²/(2L)=−0.667 m; q=20 kN/m gives +53.3 / −13.3 kN</td></tr></tbody></table>")
    sections_zh = [("影响线方程", formulas_zh), ("四条基本影响线", svg_influence()),
                   ("最不利荷载位置与机动法", rules_zh), ("算例", ex_zh)]
    sections_en = [("Influence-line equations", formulas_en), ("Four basic influence lines", svg_influence()),
                   ("Worst-case loading & kinematic method", rules_en), ("Worked examples", ex_en)]
    faqs = [("影响线与内力图有什么区别？", "内力图是固定荷载下沿结构位置画出的内力分布；影响线是固定截面处，随单位移动荷载位置变化的内力/反力分布。横轴含义不同。",
             "How is an influence line different from a force diagram?", "A force diagram plots internal force along the structure for fixed loads; an influence line plots a response at a fixed section versus the position of a unit moving load."),
            ("剪力影响线为什么在 C 点有跃变？", "集中力越过截面 C 时，左截面剪力定义从「左段合力」切换为「−右段合力」，差值恰为 1（单位荷载），因此出现大小为 1 的突变。",
             "Why does the shear influence line jump at C?", "As the unit load crosses C, the shear on the left face switches from the left-segment resultant to minus the right-segment resultant, a difference of exactly 1."),
            ("机动法适用于超静定结构吗？", "适用。撤去相应约束后得到机构，其单位虚位移图按比例即为影响线形状（超静定结构为曲线）；静定结构为折线。",
             "Does the kinematic method apply to indeterminate structures?", "Yes; the released mechanism's virtual displacement shape gives the influence line (curved for indeterminate structures, piecewise linear for determinate ones).")]
    crumbs = [("首页", "/"), ("工程计算器", "/engineering/"), ("影响线", "/" + path + "/")]
    crumbs_en = [("Home", "/"), ("Engineering Calculator", "/engineering/"), ("Influence Lines", "/" + path + "/")]
    widget = '<article class="teach-hero"><h2 data-zh="四条基本影响线速览" data-en="Four basic influence lines">四条基本影响线速览</h2><p data-zh="P=1 从左向右移动，纵标即所求量值；弯矩影响线峰值在截面 C，剪力影响线在 C 处跃变 1。" data-en="As P=1 moves from A to B, the ordinate equals the response; the moment line peaks at C and the shear line jumps by 1 at C.">P=1 从左向右移动，纵标即所求量值；弯矩影响线峰值在截面 C，剪力影响线在 C 处跃变 1。</p>' + svg_influence() + '</article>'
    article = doc_pair(h1, lead, h1_en, lead_en, crumbs, crumbs_en, sections_zh, sections_en, faqs,
                       seo_common.related_for(path),
                       "依据结构力学影响线定义及静定梁平衡方程，机动法依据 Müller-Breslau 原理；与简支梁多荷载计算器结果一致。",
                       "Based on the definition of influence lines, equilibrium of determinate beams and the Müller-Breslau kinematic principle.")
    return shell(path, title, desc, h1, h1_en, lead, lead_en, widget, article, crumbs, crumbs_en, faqs,
                 "影响线,简支梁影响线,最不利荷载位置,机动法,Muller-Breslau,剪力影响线,弯矩影响线,结构力学", "")


if __name__ == "__main__":
    print(build_geo_page())
    print(build_influence_page())
