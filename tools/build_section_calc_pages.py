# -*- coding: utf-8 -*-
"""生成 9 个型钢截面计算器页面（复用同源于小程序的 section-calc.js 引擎）：
/geometry/h-beam-calculator/      H型钢计算器
/geometry/i-beam-calculator/      工字钢计算器
/geometry/channel-calculator/     槽钢计算器
/geometry/angle-calculator/       角钢计算器
/geometry/cshape-calculator/      C型钢计算器
/geometry/zshape-calculator/      Z型钢计算器
/geometry/tube-calculator/        圆管重量计算器
/geometry/rect-tube-calculator/   矩形管重量计算器
/geometry/round-bar-calculator/   圆钢计算器
复用 index.html 模板；body[data-section] 隐藏四视图，注入计算器组件 + 双语文档区。
"""
import os, re, io, sys, json

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, HERE)
import seo_common

BASE = "https://engcalculator.work"

with io.open(os.path.join(ROOT, "index.html"), encoding="utf-8") as f:
    home = f.read()


def esc(x):
    return (x or "").replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;").replace('"', "&quot;")


# ---------- 页面定义 ----------
# key 与 section-calc.js 中 TYPES 的键一致
PAGES = [
    dict(key="h", path="geometry/h-beam-calculator", name="H型钢计算器", name_en="H-beam Calculator",
         params="h（高度）、b（翼缘宽）、tw（腹板厚）、tf（翼缘厚）",
         params_en="h (depth), b (flange width), tw (web thickness), tf (flange thickness)",
         presets="HW/HM/HN 全系列 30 种常用热轧 H 型钢规格",
         presets_en="30 common hot-rolled HW/HM/HN sizes",
         desc="在线 H 型钢截面特性计算器，内置 30 种 HW/HM/HN 国标常用规格下拉选型，也可手输 h、b、tw、tf 任意尺寸；按实际轧制圆角计算截面面积 A、惯性矩 Ix/Iy、抵抗矩 Wx/Wy、回转半径 ix/iy、半截面静矩 Sx/Sy 与每米理论重量，附带尺寸标注的截面简图。",
         desc_en="Online H-beam section properties calculator with 30 common HW/HM/HN standard sizes in a dropdown, or enter h, b, tw, tf manually. Computes area A, moments Ix/Iy, moduli Wx/Wy, radii ix/iy, half-section first moments Sx/Sy and weight per metre, including rolling fillets, with a dimensioned section diagram.",
         kw="H型钢计算器,H型钢截面特性,H型钢惯性矩,H型钢理论重量,H型钢截面面积,H型钢回转半径,在线计算",
         lead="选国标 HW/HM/HN 常用规格，或输入高度 h、翼缘宽 b、腹板厚 tw、翼缘厚 tf，即时得出 H 型钢的截面几何特性与每米理论重量。轧制圆角按典型值计入，截面简图随参数实时重绘。",
         lead_en="Pick a standard HW/HM/HN size or enter depth h, flange width b, web thickness tw and flange thickness tf. Geometric properties and weight per metre update instantly; rolling fillets are included and the dimensioned diagram redraws live.",
         formulas=[("截面面积 A", "A ≈ 2·b·tf + (h − 2·tf)·tw，轧制截面另计内圆角与翼缘圆角修正"),
                   ("惯性矩 Ix / Iy", "多边形积分法：Ix = ∬y²dA，Iy = ∬x²dA（绕形心轴，含圆角）"),
                   ("抵抗矩 W", "W = I / y_max（不对称截面上、下边缘分别给出 Wx；左右边缘分别给出 Wy）"),
                   ("回转半径 i", "ix = √(Ix / A)，iy = √(Iy / A)"),
                   ("半截面静矩 S", "过形心轴切开取较大半截面，用于剪切验算 τ = V·S/(I·t)"),
                   ("理论重量 g", "g = ρ·A，钢密度 ρ 默认 7850 kg/m³，A 换算为 m²")],
         formulas_en=[("Area A", "A ≈ 2·b·tf + (h − 2·tf)·tw, plus fillet corrections for rolled sections"),
                      ("Moments Ix / Iy", "Polygon integration Ix = ∬y²dA, Iy = ∬x²dA about centroidal axes, incl. fillets"),
                      ("Section modulus W", "W = I / y_max (Wx given for top/bottom, Wy for right/left edges of asymmetric shapes)"),
                      ("Radius of gyration", "ix = √(Ix / A), iy = √(Iy / A)"),
                      ("Half-section first moment", "Larger half-section cut at the centroidal axis, for shear τ = V·S/(I·t)"),
                      ("Weight per metre", "g = ρ·A with steel density ρ = 7850 kg/m³ by default")],
         example=[("选型", "下拉选 HN300×150×6.5×9（或输入 h=300, b=150, tw=6.5, tf=9 mm）"),
                  ("截面面积", "A ≈ 46.40 cm²（含圆角近似）"),
                  ("理论重量", "g ≈ 36.4 kg/m"),
                  ("惯性矩", "Ix ≈ 7129 cm⁴，Iy ≈ 489 cm⁴")],
         example_en=[("Selection", "Choose HN300×150×6.5×9 (or enter h=300, b=150, tw=6.5, tf=9 mm)"),
                     ("Area", "A ≈ 46.40 cm² (with approximate fillets)"),
                     ("Weight", "g ≈ 36.4 kg/m"),
                     ("Moments", "Ix ≈ 7129 cm⁴, Iy ≈ 489 cm⁴")],
         tip="含圆角近似结果与国标表差约 0.5%~3%，用于方案估算与工程量估算；正式设计取值请以 GB/T 11263 标准表为准。"),
    dict(key="ibeam", path="geometry/i-beam-calculator", name="工字钢计算器", name_en="I-beam Calculator",
         params="h（高度）、b（腿宽）、d（腰厚）、t（平均腿厚）",
         params_en="h (depth), b (leg width), d (web thickness), t (mean leg thickness)",
         presets="I10 ~ I50a 共 17 种常用热轧普通工字钢",
         presets_en="17 common hot-rolled I-beams from I10 to I50a",
         desc="在线工字钢截面特性计算器，内置 I10~I50a 共 17 种国标常用规格下拉选型，也可手输 h、b、d、t 自定义尺寸；按轧制圆角计算截面面积、惯性矩、抵抗矩、回转半径、静矩与每米理论重量，附截面尺寸简图。",
         desc_en="Online I-beam section properties calculator with 17 common I10~I50a standard sizes in a dropdown, or enter h, b, d, t manually. Computes area, moments, moduli, radii, first moments and weight per metre, with rolling fillets and a dimensioned diagram.",
         kw="工字钢计算器,工字钢截面特性,工字钢惯性矩,工字钢理论重量,I20a截面特性,在线计算",
         lead="下拉选 I10~I50a 国标工字钢规格，或输入高度 h、腿宽 b、腰厚 d、平均腿厚 t，即时输出工字钢截面几何特性与每米理论重量。",
         lead_en="Choose an I10~I50a standard I-beam or enter depth h, leg width b, web thickness d and mean leg thickness t. Geometric properties and weight per metre update instantly.",
         formulas=[("截面面积 A", "A ≈ 2·b·t + (h − 2·t)·d，另计轧制圆角修正"),
                   ("惯性矩 Ix / Iy", "多边形积分 Ix = ∬y²dA、Iy = ∬x²dA（绕形心轴）"),
                   ("抵抗矩与回转半径", "W = I / y_max；ix = √(Ix/A)，iy = √(Iy/A)"),
                   ("理论重量 g", "g = ρ·A，ρ 默认 7850 kg/m³")],
         formulas_en=[("Area A", "A ≈ 2·b·t + (h − 2·t)·d plus rolling fillet correction"),
                      ("Moments Ix / Iy", "Polygon integration about centroidal axes"),
                      ("Moduli and radii", "W = I / y_max; ix = √(Ix/A), iy = √(Iy/A)"),
                      ("Weight per metre", "g = ρ·A, ρ = 7850 kg/m³ by default")],
         example=[("选型", "下拉选 I20a（h=200, b=100, d=7, t=11.4 mm）"),
                  ("截面面积", "A ≈ 35.5 cm²"),("理论重量", "g ≈ 27.9 kg/m"),
                  ("说明", "工字钢按平行翼缘简化，实际翼缘外侧有斜度")],
         example_en=[("Selection", "Choose I20a (h=200, b=100, d=7, t=11.4 mm)"),
                     ("Area", "A ≈ 35.5 cm²"),("Weight", "g ≈ 27.9 kg/m"),
                     ("Note", "Parallel flanges assumed; actual rolled I-beams have tapered flange faces")],
         tip="普通工字钢翼缘有斜度，本工具按平行翼缘简化并计入圆角近似，结果与 GB/T 706 表值接近但略有差异；正式取值以标准表为准。"),
    dict(key="channel", path="geometry/channel-calculator", name="槽钢计算器", name_en="Channel Calculator",
         params="h（高度）、b（腿宽）、d（腰厚）、t（平均腿厚）",
         params_en="h (depth), b (leg width), d (web thickness), t (mean leg thickness)",
         presets="[10 ~ [40a 共 13 种常用热轧槽钢",
         presets_en="13 common hot-rolled channels from [10 to [40a",
         desc="在线槽钢截面特性计算器，内置 13 种国标常用槽钢规格下拉选型，也可手输尺寸；计算截面面积、惯性矩 Ix/Iy、抵抗矩、回转半径、形心位置、静矩与每米理论重量，形心轴在简图中标出。",
         desc_en="Online channel section calculator with 13 common standard sizes, or enter dimensions manually. Computes area, Ix/Iy, moduli, radii, centroid location, first moments and weight per metre, with centroidal axes on the diagram.",
         kw="槽钢计算器,槽钢截面特性,槽钢惯性矩,槽钢理论重量,槽钢形心,在线计算",
         lead="下拉选 [10~[40a 槽钢规格，或输入高度 h、腿宽 b、腰厚 d、平均腿厚 t，即时计算槽钢截面特性与每米重量；形心轴随截面实时绘制。",
         lead_en="Choose a [10~[40a channel or enter h, b, d and t. Properties and weight update instantly with centroidal axes drawn on the section.",
         formulas=[("截面面积与重量", "A ≈ 2·b·t + (h − 2·t)·d + 圆角修正；g = ρ·A"),
                   ("惯性矩", "Ix = ∬y²dA，Iy = ∬x²dA（绕形心轴）"),
                   ("形心位置", "形心距槽钢背面 x₀ 由多边形一阶矩求得"),
                   ("抵抗矩 / 回转半径", "W = I / y_max；ix = √(Ix/A)，iy = √(Iy/A)")],
         formulas_en=[("Area and weight", "A ≈ 2·b·t + (h − 2·t)·d + fillets; g = ρ·A"),
                      ("Moments", "Ix = ∬y²dA, Iy = ∬x²dA about centroidal axes"),
                      ("Centroid", "Centroid distance x₀ from the back of the channel from first moments"),
                      ("Moduli / radii", "W = I / y_max; ix = √(Ix/A), iy = √(Iy/A)")],
         example=[("选型", "下拉选 [20a（h=200, b=73, d=7, t=11 mm）"),
                  ("截面面积", "A ≈ 28.79 cm²"),("理论重量", "g ≈ 22.6 kg/m"),
                  ("形心", "形心距背面约 2.0 cm（按多边形计算）")],
         example_en=[("Selection", "Choose [20a (h=200, b=73, d=7, t=11 mm)"),
                     ("Area", "A ≈ 28.79 cm²"),("Weight", "g ≈ 22.6 kg/m"),
                     ("Centroid", "About 2.0 cm from the back (by polygon method)")],
         tip="槽钢翼缘有斜度，本工具按平行翼缘简化；截面单轴对称，形心不在腹板中面，验算时注意取对形心轴的惯性矩。"),
    dict(key="angle", path="geometry/angle-calculator", name="角钢计算器", name_en="Angle Calculator",
         params="b1（水平肢宽）、b2（竖直肢宽）、t（肢厚）",
         params_en="b1 (horizontal leg), b2 (vertical leg), t (leg thickness)",
         presets="等边 ∠40×4 ~ ∠160×16 与不等边 ∠100×63×8 等共 20 种",
         presets_en="20 equal and unequal leg angles from ∠40×4 to ∠160×16",
         desc="在线角钢截面特性计算器，内置 20 种等边/不等边角钢国标规格下拉选型，也可手输肢宽与肢厚；计算截面面积、形心位置、惯性矩 Ix/Iy、抵抗矩、回转半径、静矩与每米理论重量，附带圆角的 L 形截面简图。",
         desc_en="Online angle section calculator with 20 equal/unequal standard sizes, or enter leg widths and thickness manually. Computes area, centroid, Ix/Iy, moduli, radii, first moments and weight per metre, with a filleted L-section diagram.",
         kw="角钢计算器,角钢截面特性,角钢惯性矩,角钢理论重量,不等边角钢,等边角钢,在线计算",
         lead="下拉选等边或不等边角钢规格，或输入 b1、b2、t，即时得到角钢截面面积、形心位置、惯性矩与每米重量。",
         lead_en="Choose an equal or unequal angle, or enter b1, b2 and t to get area, centroid, moments and weight per metre instantly.",
         formulas=[("截面面积 A", "A ≈ t·(b1 + b2 − t) + 圆角修正"),
                   ("形心位置", "由 L 形多边形一阶矩求形心 (cx, cy)"),
                   ("惯性矩 Ix / Iy", "多边形积分，绕形心水平/竖直轴；非主惯性矩"),
                   ("理论重量", "g = ρ·A，ρ 默认 7850 kg/m³")],
         formulas_en=[("Area A", "A ≈ t·(b1 + b2 − t) + fillet correction"),
                      ("Centroid", "Centroid (cx, cy) from first moments of the L-polygon"),
                      ("Moments Ix / Iy", "Polygon integration about centroidal horizontal/vertical axes (not principal axes)"),
                      ("Weight", "g = ρ·A, ρ = 7850 kg/m³ by default")],
         example=[("选型", "下拉选 ∠100×63×8（b1=100, b2=63, t=8 mm）"),
                  ("截面面积", "A ≈ 12.44 cm²"),("理论重量", "g ≈ 9.76 kg/m"),
                  ("说明", "Ix、Iy 为几何轴惯性矩，非主惯性矩")],
         example_en=[("Selection", "Choose ∠100×63×8 (b1=100, b2=63, t=8 mm)"),
                     ("Area", "A ≈ 12.44 cm²"),("Weight", "g ≈ 9.76 kg/m"),
                     ("Note", "Ix, Iy are about geometric axes, not principal axes")],
         tip="单角钢 Ix、Iy 为平行于肢边的几何轴惯性矩，不是主惯性矩；做轴心受压或压弯构件验算时须换算到主轴。"),
    dict(key="cshape", path="geometry/cshape-calculator", name="C型钢计算器", name_en="C-channel Calculator",
         params="h（腹板高）、b（翼缘宽）、c（卷边）、t（壁厚）",
         params_en="h (web depth), b (flange width), c (lip), t (thickness)",
         presets="C140×50×20×2.0 ~ C250×80×20×3.0 共 10 种冷弯 C 型钢",
         presets_en="10 cold-formed C-channels from C140×50×20×2.0 to C250×80×20×3.0",
         desc="在线 C 型钢截面特性计算器，内置常用规格下拉，也可手输尺寸；算面积、惯性矩、抵抗矩、回转半径、静矩与每米理论重量，含冷弯圆角与尺寸图，本地计算不上传。",
         desc_en="Online C-channel (cold-formed thin-walled) section calculator with 10 common sizes, or enter web depth, flange width, lip and thickness. Computes area, moments, moduli, radii, first moments and weight per metre; diagram shows cold-formed corners and lips.",
         kw="C型钢计算器,C型钢截面特性,冷弯C型钢,C型钢惯性矩,C型钢理论重量,檩条计算,在线计算",
         lead="下拉选常用冷弯 C 型钢规格，或输入 h、b、c、t，即时得到 C 型钢截面特性与每米重量；卷边与冷弯圆角在简图中标注。",
         lead_en="Choose a common cold-formed C-channel or enter h, b, c and t; properties and weight update instantly with lips and cold-formed corners shown.",
         formulas=[("截面面积 A", "薄壁展开法 A ≈ (h + 2b + 2c − 4t)·t + 圆角修正"),
                   ("惯性矩 Ix / Iy", "折线多边形积分，含冷弯圆角"),
                   ("抵抗矩 / 回转半径", "W = I / y_max；i = √(I/A)"),
                   ("理论重量", "g = ρ·A，ρ 默认 7850 kg/m³")],
         formulas_en=[("Area A", "Thin-wall unfolded A ≈ (h + 2b + 2c − 4t)·t + corner correction"),
                      ("Moments Ix / Iy", "Folded polygon integration incl. cold-formed corners"),
                      ("Moduli / radii", "W = I / y_max; i = √(I/A)"),
                      ("Weight", "g = ρ·A, ρ = 7850 kg/m³ by default")],
         example=[("选型", "下拉选 C200×70×20×2.5（h=200, b=70, c=20, t=2.5 mm）"),
                  ("说明", "冷弯圆角按 ≈2t 近似计入"),
                  ("计算", "输入参数后即时显示 A、Ix、Iy、Wx、Wy、ix、iy 与 g"),
                  ("用途", "常用于屋面/墙面檩条与轻型门式刚架")],
         example_en=[("Selection", "Choose C200×70×20×2.5 (h=200, b=70, c=20, t=2.5 mm)"),
                     ("Note", "Cold-formed corners approximated at ≈2t"),
                     ("Output", "A, Ix, Iy, Wx, Wy, ix, iy and g shown instantly"),
                     ("Use", "Commonly used as roof/wall purlins and light portal frames")],
         tip="冷弯 C 型钢圆角按 2t 近似，实际取生产厂截面数据；薄壁构件还需按 GB 50018 考虑板件局部稳定与有效截面。"),
    dict(key="zshape", path="geometry/zshape-calculator", name="Z型钢计算器", name_en="Z-purlin Calculator",
         params="h（腹板高）、b（翼缘宽）、c（卷边）、t（壁厚）",
         params_en="h (web depth), b (flange width), c (lip), t (thickness)",
         presets="Z160×60×20×2.0 ~ Z250×80×20×3.0 共 5 种冷弯 Z 型钢",
         presets_en="5 cold-formed Z-purlins from Z160×60×20×2.0 to Z250×80×20×3.0",
         desc="在线 Z 型钢（冷弯 Z 形檩条）截面特性计算器，内置 5 种常用 Z 型钢规格下拉选型，也可手输 h、b、c、t；计算截面面积、形心、惯性矩、抵抗矩、回转半径、静矩与每米理论重量，Z 形截面含冷弯圆角与尺寸标注。",
         desc_en="Online Z-purlin (cold-formed Z-section) calculator with 5 common sizes, or enter h, b, c and t. Computes area, centroid, moments, moduli, radii, first moments and weight per metre; Z-section drawn with cold-formed corners and dimensions.",
         kw="Z型钢计算器,Z型钢截面特性,冷弯Z型钢,Z檩条,Z型钢惯性矩,在线计算",
         lead="下拉选常用冷弯 Z 型钢规格，或输入 h、b、c、t，即时计算 Z 型钢截面特性与每米重量。",
         lead_en="Choose a common cold-formed Z-purlin or enter h, b, c and t; properties and weight update instantly.",
         formulas=[("截面面积 A", "薄壁展开 A ≈ (h + 2b + 2c − 4t)·t + 圆角修正"),
                   ("形心位置", "Z 形多边形绕原点一阶矩求形心 (cx, cy)"),
                   ("惯性矩 Ix / Iy", "多边形积分，绕形心几何轴（非主轴）"),
                   ("理论重量", "g = ρ·A，ρ 默认 7850 kg/m³")],
         formulas_en=[("Area A", "Thin-wall A ≈ (h + 2b + 2c − 4t)·t + corner correction"),
                      ("Centroid", "Centroid (cx, cy) from first moments of the Z-polygon"),
                      ("Moments Ix / Iy", "Polygon integration about centroidal geometric axes (not principal)"),
                      ("Weight", "g = ρ·A, ρ = 7850 kg/m³ by default")],
         example=[("选型", "下拉选 Z200×70×20×2.5（h=200, b=70, c=20, t=2.5 mm）"),
                  ("说明", "Z 形截面对原点不对称，形心由多边形计算"),
                  ("计算", "输出 A、Ix、Iy、Wx、Wy、ix、iy 与 g"),
                  ("注意", "Ix、Iy 为几何轴惯性矩，非主惯性矩")],
         example_en=[("Selection", "Choose Z200×70×20×2.5 (h=200, b=70, c=20, t=2.5 mm)"),
                     ("Note", "Z-section is point-asymmetric; centroid from polygon"),
                     ("Output", "A, Ix, Iy, Wx, Wy, ix, iy and g"),
                     ("Caution", "Ix, Iy are about geometric axes, not principal axes")],
         tip="Z 型钢做檩条可搭接布置；Ix、Iy 为几何轴惯性矩，非主惯性矩，受力计算时若需主轴惯性矩请自行换算。"),
    dict(key="tube", path="geometry/tube-calculator", name="圆管重量计算器", name_en="Round Tube Weight Calculator",
         params="D（外径）、t（壁厚）",
         params_en="D (outside diameter), t (wall thickness)",
         presets="φ48×3.5（脚手架）~ φ426×10 共 15 种常用焊管/无缝管",
         presets_en="15 common welded/seamless pipes from φ48×3.5 to φ426×10",
         desc="在线圆管（钢管）重量与截面特性计算器，内置 φ48~φ426 共 15 种常用规格下拉选型，也可手输外径 D 与壁厚 t；按闭式公式精确计算截面面积、惯性矩 I、抵抗矩 W、回转半径 i、半截面静矩与每米理论重量，附环形截面尺寸图。",
         desc_en="Online round steel tube weight and section calculator with 15 common sizes from φ48 to φ426, or enter outside diameter D and wall thickness t. Exact closed-form area, moment I, modulus W, radius i, half-section first moment and weight per metre, with an annular section diagram.",
         kw="圆管重量计算器,钢管理论重量,圆管截面特性,无缝钢管重量,焊管重量,φ159×6重量,在线计算",
         lead="下拉选常用钢管规格，或输入外径 D 与壁厚 t，即时得到圆管截面面积、惯性矩、抵抗矩、回转半径与每米理论重量。闭式公式精确计算，不受圆角近似影响。",
         lead_en="Choose a common steel pipe size or enter outside diameter D and wall thickness t; area, moments, moduli, radii and weight per metre update instantly using exact closed-form formulas.",
         formulas=[("截面面积 A", "A = π/4 · (D² − d²)，d = D − 2t"),
                   ("惯性矩 I", "Ix = Iy = π/64 · (D⁴ − d⁴)"),
                   ("抵抗矩 W", "W = 2I / D"),
                   ("回转半径 i", "i = √(I / A) = ¼·√(D² + d²)"),
                   ("理论重量 g", "g = ρ·A，ρ 默认 7850 kg/m³；每米外表面积 S = πD/1000 m²/m")],
         formulas_en=[("Area A", "A = π/4 · (D² − d²), d = D − 2t"),
                      ("Moment I", "Ix = Iy = π/64 · (D⁴ − d⁴)"),
                      ("Modulus W", "W = 2I / D"),
                      ("Radius i", "i = √(I / A) = ¼·√(D² + d²)"),
                      ("Weight", "g = ρ·A, ρ = 7850 kg/m³; outside surface per metre S = πD/1000 m²/m")],
         example=[("选型", "下拉选 φ159×6（D=159, t=6 mm）"),
                  ("截面面积", "A ≈ 28.84 cm²"),("理论重量", "g ≈ 22.64 kg/m"),
                  ("惯性矩", "Ix = Iy ≈ 845 cm⁴")],
         example_en=[("Selection", "Choose φ159×6 (D=159, t=6 mm)"),
                     ("Area", "A ≈ 28.84 cm²"),("Weight", "g ≈ 22.64 kg/m"),
                     ("Moment", "Ix = Iy ≈ 845 cm⁴")],
         tip="圆管采用闭式公式精确计算；实际壁厚存在负偏差，过磅重量可能与理论值略有差异。"),
    dict(key="rect", path="geometry/rect-tube-calculator", name="矩形管重量计算器", name_en="Rectangular Tube Weight Calculator",
         params="B（宽）、H（高）、t（壁厚）",
         params_en="B (width), H (height), t (wall thickness)",
         presets="□50×30×3 ~ □300×200×10 共 17 种常用矩形/方管",
         presets_en="17 common rectangular/square tubes from □50×30×3 to □300×200×10",
         desc="在线矩形管重量与截面特性计算器，内置常用规格下拉，也可手输宽高壁厚；按带圆角空心截面算面积、惯性矩、抵抗矩、回转半径与每米理论重量，附截面图，本地计算不上传。",
         desc_en="Online rectangular/square hollow section weight and properties calculator with 17 common sizes, or enter width B, height H and wall thickness t. Computes area, Ix/Iy, moduli, radii, first moments and weight per metre for a rounded rectangular hollow section, with a dimensioned diagram.",
         kw="矩形管重量计算器,方矩管理论重量,矩形管截面特性,方管惯性矩,矩形空心截面,在线计算",
         lead="下拉选常用矩形/方管规格，或输入 B、H、t，即时得到截面面积、惯性矩、抵抗矩、回转半径与每米理论重量；内外圆角在简图中标出。",
         lead_en="Choose a common rectangular/square tube or enter B, H and t; area, moments, moduli, radii and weight per metre update instantly, with inner and outer corners shown.",
         formulas=[("截面面积 A", "A = B·H − (B−2t)·(H−2t)，再按内外圆角修正"),
                   ("惯性矩 Ix / Iy", "外矩形减内矩形的形心轴惯性矩，计入圆角"),
                   ("抵抗矩 W", "Wx = Ix/(H/2)，Wy = Iy/(B/2)"),
                   ("回转半径 i", "ix = √(Ix/A)，iy = √(Iy/A)"),
                   ("理论重量", "g = ρ·A，ρ 默认 7850 kg/m³")],
         formulas_en=[("Area A", "A = B·H − (B−2t)·(H−2t), with corner corrections"),
                      ("Moments Ix / Iy", "Outer minus inner rectangle about centroidal axes, incl. corners"),
                      ("Moduli W", "Wx = Ix/(H/2), Wy = Iy/(B/2)"),
                      ("Radii i", "ix = √(Ix/A), iy = √(Iy/A)"),
                      ("Weight", "g = ρ·A, ρ = 7850 kg/m³ by default")],
         example=[("选型", "下拉选 □100×50×4（B=100, H=50, t=4 mm）"),
                  ("截面面积", "A ≈ 10.94 cm²"),("理论重量", "g ≈ 8.59 kg/m"),
                  ("说明", "圆角按 ≈2t 近似计入")],
         example_en=[("Selection", "Choose □100×50×4 (B=100, H=50, t=4 mm)"),
                     ("Area", "A ≈ 10.94 cm²"),("Weight", "g ≈ 8.59 kg/m"),
                     ("Note", "Corners approximated at ≈2t")],
         tip="方矩管圆角半径各厂家不同，本工具按典型值近似；正式订货以 GB/T 6728 标准表或厂家截面数据为准。"),
    dict(key="bar", path="geometry/round-bar-calculator", name="圆钢计算器", name_en="Round Bar Weight Calculator",
         params="d（直径）",
         params_en="d (diameter)",
         presets="φ12 ~ φ100 共 12 种常用圆钢直径",
         presets_en="12 common round bar diameters from φ12 to φ100",
         desc="在线圆钢重量与截面特性计算器，内置常用直径下拉，也可手输直径；按闭式公式算面积、惯性矩、抵抗矩、回转半径与每米理论重量，附尺寸图，浏览器本地计算不上传。",
         desc_en="Online solid round bar weight and section calculator with 12 common diameters from φ12 to φ100, or enter any diameter d. Exact closed-form area, moment I, modulus W, radius i, half-section first moment and weight per metre, with a dimensioned circular diagram.",
         kw="圆钢计算器,圆钢理论重量,圆钢截面特性,圆钢重量表,实心圆钢,φ25重量,在线计算",
         lead="下拉选常用圆钢直径，或输入直径 d，即时得到圆钢截面面积、惯性矩、抵抗矩、回转半径与每米理论重量。",
         lead_en="Choose a common round bar diameter or enter d; area, moments, moduli, radii and weight per metre update instantly.",
         formulas=[("截面面积 A", "A = π·d²/4"),
                   ("惯性矩 I", "Ix = Iy = π·d⁴/64"),
                   ("抵抗矩 W", "W = π·d³/32 = 2I/d"),
                   ("回转半径 i", "i = √(I/A) = d/4"),
                   ("理论重量 g", "g = ρ·A，ρ 默认 7850 kg/m³；常用速算式 g ≈ 0.00617·d² (kg/m)")],
         formulas_en=[("Area A", "A = π·d²/4"),
                      ("Moment I", "Ix = Iy = π·d⁴/64"),
                      ("Modulus W", "W = π·d³/32 = 2I/d"),
                      ("Radius i", "i = √(I/A) = d/4"),
                      ("Weight", "g = ρ·A, ρ = 7850 kg/m³; handy rule g ≈ 0.00617·d² (kg/m)")],
         example=[("选型", "下拉选 φ25（d=25 mm）"),
                  ("截面面积", "A ≈ 4.909 cm²"),("理论重量", "g ≈ 3.85 kg/m"),
                  ("速算对照", "0.00617×25² = 3.86 kg/m")],
         example_en=[("Selection", "Choose φ25 (d=25 mm)"),
                     ("Area", "A ≈ 4.909 cm²"),("Weight", "g ≈ 3.85 kg/m"),
                     ("Quick rule", "0.00617×25² = 3.86 kg/m")],
         tip="圆钢采用闭式公式精确计算；速算式 0.00617·d² 为常用近似，d 单位为 mm，g 单位为 kg/m。"),
]

# 英文参数标签（补充到 TYPES 由 section-calc.js 处理，这里仅文档用）


def build_page(p):
    key = p["key"]
    path = p["path"]
    h1 = p["name"]
    title = "%s - 工程计算工具箱" % h1
    canonical = BASE + "/" + path + "/"
    html = home
    # 移除模板自带 tool-doc（中英两份）
    html = re.sub(r'\n\s*<article class="tool-doc[^"]*">.*?</article>', "", html, flags=re.S)
    # SEO meta
    html = re.sub(r"<title>.*?</title>", "<title>%s</title>" % esc(title), html, count=1, flags=re.S)
    html = re.sub(r'<meta name="description" content="[^"]*">', '<meta name="description" content="%s">' % esc(p["desc"]), html, count=1)
    html = re.sub(r'<meta name="keywords" content="[^"]*">', '<meta name="keywords" content="%s">' % esc(p["kw"]), html, count=1)
    html = html.replace('<link rel="canonical" href="https://engcalculator.work/">',
                        '<link rel="canonical" href="%s">' % canonical, 1)
    html = re.sub(r'<meta property="og:title" content="[^"]*">', '<meta property="og:title" content="%s">' % esc(title), html, count=1)
    html = re.sub(r'<meta property="og:description" content="[^"]*">', '<meta property="og:description" content="%s">' % esc(p["desc"]), html, count=1)
    html = re.sub(r'<meta property="og:url" content="[^"]*">', '<meta property="og:url" content="%s">' % canonical, html, count=1)
    html = re.sub(r'<meta name="twitter:title" content="[^"]*">', '<meta name="twitter:title" content="%s">' % esc(title), html, count=1)
    html = re.sub(r'<meta name="twitter:description" content="[^"]*">', '<meta name="twitter:description" content="%s">' % esc(p["desc"]), html, count=1)
    # 资源绝对路径
    html = html.replace('href="style.css"', 'href="/style.css"')
    html = html.replace('src="i18n.js"', 'src="/i18n.js"').replace('src="app.js"', 'src="/app.js"')
    html = html.replace('src="baidu-tongji.js"', 'src="/baidu-tongji.js"')
    # body 属性：data-section 告诉 section-calc.js 用哪个截面；无 data-sub 以便显示完整导航
    html = html.replace("<body>", '<body data-page="%s" data-section="%s">' % (path.replace("/", "-"), key), 1)
    # 隐藏四视图（计算器由注入组件提供）
    html = html.replace('<body ', '<body ', 1)  # noop, keep readable
    # 导航 active：几何
    html = re.sub(r'class="nav-item( active)? nav-geo"', 'class="nav-item active nav-geo"', html, count=1)
    for other in ("sci", "eng", "mat"):
        html = re.sub(r'class="nav-item active nav-%s"' % other, 'class="nav-item nav-%s"' % other, html, count=1)
    # 导航子项 active（若已加链接）
    html = re.sub(r'class="nav-sub-item"(\s+href="/%s/")' % re.escape(path),
                  r'class="nav-sub-item active"\1', html, count=1)

    # 计算器组件
    param_label_zh = p["params"]
    param_label_en = p["params_en"]
    widget = """<article class="section-calc" id="sectionCalc">
  <div class="sc-head">
    <h2 data-zh="%(h1)s" data-en="%(h1_en)s">%(h1)s</h2>
    <p data-zh="%(lead)s" data-en="%(lead_en)s">%(lead)s</p>
  </div>
  <div class="sc-toolbar">
    <label><span data-zh="常用规格（国标）" data-en="Common standard sizes">常用规格（国标）</span>
      <select id="scPreset" aria-label="preset"></select></label>
    <label><span data-zh="钢材密度 ρ" data-en="Steel density ρ">钢材密度 ρ</span>
      <input id="scRho" type="number" value="7850" step="any" min="1"> kg/m³</label>
    <label class="sc-weld" id="scWeldRow" style="display:none;"><input type="checkbox" id="scRolled" checked>
      <span data-zh="计入轧制圆角" data-en="Include rolling fillets">计入轧制圆角</span></label>
    <span class="sc-actions"><button type="button" id="scReset"><span data-zh="重置" data-en="Reset">重置</span></button>
    <button type="button" id="scCopy"><span data-zh="复制结果" data-en="Copy results">复制结果</span></button></span>
  </div>
  <div class="sc-err" id="scErr"></div>
  <div class="sc-grid">
    <div class="sc-panel">
      <h3 data-zh="输入截面参数" data-en="Section parameters">输入截面参数</h3>
      <div class="sc-fields" id="scFields"></div>
    </div>
    <div class="sc-panel sc-panel-fig">
      <h3 data-zh="截面示意（含圆角与尺寸）" data-en="Section diagram (fillets &amp; dimensions)">截面示意（含圆角与尺寸）</h3>
      <div class="sc-fig"><svg id="scSvg" viewBox="0 0 430 320" xmlns="http://www.w3.org/2000/svg" role="img" aria-label="section diagram"></svg>
      <p class="sc-fig-note" id="scNote"></p></div>
    </div>
    <div class="sc-panel">
      <h3 data-zh="计算结果" data-en="Results">计算结果</h3>
      <div class="sc-extra"><label for="scShiftD"><span data-zh="移轴距离 d (mm)" data-en="Shift distance d (mm)">移轴距离 d (mm)</span>
        <input id="scShiftD" type="number" step="any" min="0" placeholder="0" data-zh-ph="0（不移轴）" data-en-ph="0 (none)" aria-label="shift distance"></label></div>
      <div class="sc-results" id="scResult"></div>
    </div>
  </div>
</article>""" % dict(h1=esc(h1), h1_en=esc(p["name_en"]), lead=esc(p["lead"]), lead_en=esc(p["lead_en"]))

    # 文档区（双语）
    crumbs = [("首页", "/"), ("几何计算器", "/geometry/"), (h1, "/" + path + "/")]
    crumbs_en = [("Home", "/"), ("Geometry Calculator", "/geometry/"), (p["name_en"], "/" + path + "/")]
    crumb_html = " › ".join('<a href="%s">%s</a>' % (u, esc(n)) for n, u in crumbs)
    crumb_html_en = " › ".join('<a href="%s">%s</a>' % (u, esc(n)) for n, u in crumbs_en)
    f_html = "".join("<li><b>%s</b><span>%s</span></li>" % (esc(a), esc(b)) for a, b in p["formulas"])
    f_html_en = "".join("<li><b>%s</b><span>%s</span></li>" % (esc(a), esc(b)) for a, b in p["formulas_en"])
    e_html = "".join("<tr><th>%s</th><td>%s</td></tr>" % (esc(a), esc(b)) for a, b in p["example"])
    e_html_en = "".join("<tr><th>%s</th><td>%s</td></tr>" % (esc(a), esc(b)) for a, b in p["example_en"])
    faqs = seo_common.build_faqs(p["formulas"], p["example"], p["formulas_en"], p["example_en"])
    links = seo_common.related_for(path)
    tip_zh = p["tip"] + seo_common.DISCLAIMER_ZH
    tip_en = p["tip"] + " " + seo_common.DISCLAIMER_EN
    article = """<article class="tool-doc doc-lang-zh">
  <nav class="doc-crumb" aria-label="breadcrumb">%(crumb)s</nav>
  <h1>%(h1)s</h1>
  <p class="doc-lead">%(lead)s</p>
  <section class="doc-sec"><h2>适用规格</h2><p>%(presets)s；可输入参数：%(params)s。</p></section>
  <section class="doc-sec"><h2>计算公式</h2><ul class="doc-formulas">%(f)s</ul></section>
  <section class="doc-sec"><h2>计算示例</h2><table class="doc-example">%(e)s</table></section>
  %(faq)s
  %(rel)s
  <p class="doc-tip">%(tip)s</p>
</article>
<article class="tool-doc doc-lang-en">
  <nav class="doc-crumb" aria-label="breadcrumb">%(crumb_en)s</nav>
  <h1>%(h1_en)s</h1>
  <p class="doc-lead">%(lead_en)s</p>
  <section class="doc-sec"><h2>Standard sizes</h2><p>%(presets_en)s; editable parameters: %(params_en)s.</p></section>
  <section class="doc-sec"><h2>Formulas</h2><ul class="doc-formulas">%(f_en)s</ul></section>
  <section class="doc-sec"><h2>Worked example</h2><table class="doc-example">%(e_en)s</table></section>
  %(faq_en)s
  %(rel_en)s
  <p class="doc-tip">%(tip_en)s</p>
</article>""" % dict(crumb=crumb_html, crumb_en=crumb_html_en, h1=esc(h1), h1_en=esc(p["name_en"]),
                      lead=esc(p["lead"]), lead_en=esc(p["lead_en"]),
                      presets=esc(p["presets"]), presets_en=esc(p["presets_en"]),
                      params=esc(p["params"]), params_en=esc(p["params_en"]),
                      f=f_html, f_en=f_html_en, e=e_html, e_en=e_html_en,
                      faq=seo_common.faq_html(faqs, "zh"), faq_en=seo_common.faq_html(faqs, "en"),
                      rel=seo_common.related_html(links, "zh"), rel_en=seo_common.related_html(links, "en"),
                      tip=esc(tip_zh), tip_en=esc(tip_en))

    # JSON-LD
    ld = seo_common.ld_graph(h1, canonical, p["desc"], p["kw"], crumbs, faqs)
    ld_json = json.dumps(ld, ensure_ascii=False, indent=2)
    html = re.sub(r'<script type="application/ld\+json">.*?</script>',
                  '<script type="application/ld+json">\n%s\n</script>' % ld_json, html, count=1, flags=re.S)
    seo = seo_common.seo_json(title, p["desc"], p["name_en"] + " - Engineering Calculator Toolbox", p["lead_en"])
    html = re.sub(r'(<script type="application/json" id="seo-i18n">).*?(</script>)',
                  lambda m: m.group(1) + seo + m.group(2), html, count=1, flags=re.S)
    # 页脚全站索引
    site_m = re.search(r'<!-- site-index:start -->.*?<!-- site-index:end -->', home, flags=re.S)
    if site_m:
        html = re.sub(r'<footer class="seo-content">.*?</footer>',
                      lambda m: seo_common.sub_footer(site_m.group(0)), html, count=1, flags=re.S)
    # 注入组件与文档
    html = re.sub(r'(<main class="main"[^>]*>)',
                  lambda m: m.group(1) + '\n    ' + widget, html, count=1)
    html = html.replace('  </main>', '    ' + article + "\n  </main>", 1)
    # 隐藏四视图（用样式而非 JS，保证首屏只见计算器）
    hide = '<style>body[data-section] .view{display:none!important;}</style>\n'
    html = html.replace('</head>', hide + '</head>', 1)
    # 引入 section-calc.js
    html = re.sub(r'<script src="/traffic\.js(?:\?[^"]*)?"></script>',
                  '<script src="/section-calc.js?v=20261206"></script>\n<script src="/traffic.js?v=20261206"></script>',
                  html, count=1)
    # sr-only h1 去掉，避免与可见 H1 重复
    html = re.sub(r'<h1 class="sr-only">.*?</h1>\s*', '', html, count=1, flags=re.S)
    target = os.path.join(ROOT, path, "index.html")
    os.makedirs(os.path.dirname(target), exist_ok=True)
    with io.open(target, "w", encoding="utf-8") as f:
        f.write(html)
    return target


count = 0
for p in PAGES:
    build_page(p)
    count += 1
print("生成型钢计算器页面数:", count)
