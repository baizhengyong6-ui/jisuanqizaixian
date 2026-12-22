# -*- coding: utf-8 -*-
"""生成两个材料类大页面：
  /materials/steel-database/     国标型材大数据库（25 类 / 3664 行，检索 + 收藏 + 单位切换 + CSV）
  /materials/steel-weight-lookup/ 钢材理论重量速查（9 大类常用规格，规格+长度→总重/吨数）
复用 index.html 模板；数据来自 steel-database-data.js / weight-lookup-data.js。
"""
import io, json, os, re, sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, HERE)
import seo_common

BASE = "https://engcalculator.work"
with io.open(os.path.join(ROOT, "index.html"), encoding="utf-8") as f:
    home = f.read()
with io.open(os.path.join(ROOT, "steel-database-data.js"), encoding="utf-8") as f:
    DB = json.loads(f.read().split("=", 1)[1].rstrip(";\n"))
with io.open(os.path.join(ROOT, "weight-lookup-data.js"), encoding="utf-8") as f:
    WL = json.loads(f.read().split("=", 1)[1].rstrip(";\n"))


def esc(x):
    return (x or "").replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;").replace('"', "&quot;")


def shell(path, title, desc, h1, h1_en, lead, lead_en, widget, article, crumbs, crumbs_en, faqs, kw, scripts):
    canonical = BASE + "/" + path + "/"
    html = home
    html = re.sub(r"\n\s*<article class=\"tool-doc[^\"]*\">.*?</article>", "", html, flags=re.S)
    html = re.sub(r"<title>.*?</title>", "<title>%s</title>" % esc(title), html, count=1, flags=re.S)
    html = re.sub(r'<meta name="description" content="[^"]*">', '<meta name="description" content="%s">' % esc(desc), html, count=1)
    html = re.sub(r'<meta name="keywords" content="[^"]*">', '<meta name="keywords" content="%s">' % esc(kw), html, count=1)
    html = html.replace('<link rel="canonical" href="https://engcalculator.work/">', '<link rel="canonical" href="%s">' % canonical, 1)
    for attr, prop in (("property", "og:title"), ("name", "twitter:title")):
        html = re.sub(r'<meta %s="%s" content="[^"]*">' % (attr, prop),
                      '<meta %s="%s" content="%s">' % (attr, prop, esc(title)), html, count=1)
    for prop, val in (("og:description", desc), ("twitter:description", desc)):
        html = re.sub(r'<meta (?:property|name)="%s" content="[^"]*">' % prop,
                      '<meta %s="%s" content="%s">' % ("property" if prop.startswith("og") else "name", prop, esc(val)),
                      html, count=1)
    html = re.sub(r'<meta property="og:url" content="[^"]*">', '<meta property="og:url" content="%s">' % canonical, html, count=1)
    html = html.replace('href="style.css"', 'href="/style.css"')
    html = html.replace('src="i18n.js"', 'src="/i18n.js"').replace('src="app.js"', 'src="/app.js"')
    html = html.replace('src="baidu-tongji.js"', 'src="/baidu-tongji.js"')
    html = html.replace("<body>", '<body data-page="%s" data-doc="1">' % path.replace("/", "-"), 1)
    html = re.sub(r'class="nav-item active nav-\w+"', 'class="nav-item"', html, count=1)
    html = re.sub(r'class="nav-item( active)? nav-mat"', 'class="nav-item active nav-mat"', html, count=1)
    html = re.sub(r'class="nav-sub-item"(\s+href="/materials/")', r'class="nav-sub-item active"\1', html, count=1)
    ld = seo_common.ld_graph(h1, canonical, desc, kw, crumbs, faqs)
    html = re.sub(r'<script type="application/ld\+json">.*?</script>',
                  '<script type="application/ld+json">\n%s\n</script>' % json.dumps(ld, ensure_ascii=False, indent=2),
                  html, count=1, flags=re.S)
    seo = seo_common.seo_json(title, desc, h1_en + " - Engineering Calculator Toolbox", lead_en)
    html = re.sub(r'(<script type="application/json" id="seo-i18n">).*?(</script>)',
                  lambda m: m.group(1) + seo + m.group(2), html, count=1, flags=re.S)
    site_m = re.search(r'<!-- site-index:start -->.*?<!-- site-index:end -->', home, flags=re.S)
    if site_m:
        html = re.sub(r'<footer class="seo-content">.*?</footer>',
                      lambda m: seo_common.sub_footer(site_m.group(0)), html, count=1, flags=re.S)
    html = re.sub(r'(<main class="main"[^>]*>)', lambda m: m.group(1) + '\n    ' + widget, html, count=1)
    html = html.replace("  </main>", "    " + article + "\n  </main>", 1)
    html = re.sub(r'<script src="/app\.js(?:\?[^"]*)?"></script>',
                  '<script src="/app.js?v=20261206"></script>\n' + scripts, html, count=1)
    target = os.path.join(ROOT, path, "index.html")
    os.makedirs(os.path.dirname(target), exist_ok=True)
    with io.open(target, "w", encoding="utf-8") as f:
        f.write(html)
    return target


def doc_pair(h1, lead, h1_en, lead_en, crumbs, crumbs_en, sections_zh, sections_en, faqs, links, tip_zh, tip_en):
    cz = " › ".join('<a href="%s">%s</a>' % (u, esc(n)) for n, u in crumbs)
    ce = " › ".join('<a href="%s">%s</a>' % (u, esc(n)) for n, u in crumbs_en)
    z = ['<article class="tool-doc doc-lang-zh">', '<nav class="doc-crumb" aria-label="breadcrumb">' + cz + '</nav>',
         '<h1>' + esc(h1) + '</h1>', '<p class="doc-lead">' + esc(lead) + '</p>']
    for title, body in sections_zh:
        z.append('<section class="doc-sec"><h2>' + esc(title) + '</h2>' + body + '</section>')
    z += [seo_common.faq_html(faqs, "zh"), seo_common.related_html(links, "zh"),
          '<p class="doc-tip">' + esc(tip_zh + seo_common.DISCLAIMER_ZH) + '</p>', '</article>']
    e = ['<article class="tool-doc doc-lang-en">', '<nav class="doc-crumb" aria-label="breadcrumb">' + ce + '</nav>',
         '<h1>' + esc(h1_en) + '</h1>', '<p class="doc-lead">' + esc(lead_en) + '</p>']
    for title, body in sections_en:
        e.append('<section class="doc-sec"><h2>' + esc(title) + '</h2>' + body + '</section>')
    e += [seo_common.faq_html(faqs, "en"), seo_common.related_html(links, "en"),
          '<p class="doc-tip">' + esc(tip_en + " " + seo_common.DISCLAIMER_EN) + '</p>', '</article>']
    return "\n".join(z) + "\n" + "\n".join(e)


def build_database():
    path = "materials/steel-database"
    title = "国标型材数据库 | 3664 种规格查询 - 工程计算工具箱"
    desc = "按 GB/T 11263、GB/T 706、GB/T 702、GB/T 8162、GB/T 3091、GB/T 6728 等国标整理 25 大类 3664 种型材规格，含尺寸、单位重量、截面面积、惯性矩、回转半径、截面模量、重心距离与外表面积，支持分类检索、收藏、单位切换与 CSV 导出。"
    h1 = "国标型材大数据库（25 大类 · %d 行）" % len(DB["rows"])
    h1_en = "Chinese Standard Steel Sections Database (25 categories · %d rows)" % len(DB["rows"])
    lead = "覆盖热轧 H/HK/T 型钢、工字钢、槽钢、角钢、冷弯 C/Z 型钢、高频焊接 H 型钢、无缝钢管、焊接钢管、方矩形管、圆钢/方钢/扁钢/六角钢/八角钢、钢板、花纹板、钢筋、钢轨、钢丝绳与矿用 U 型钢。支持关键字、标准号检索、★ 收藏与单位切换。"
    lead_en = "Covers hot-rolled H/HK/T sections, I-beams, channels, angles, cold-formed C/Z purlins, HFW H-sections, seamless & welded tubes, SHS/RHS, steel bars, plates, chequered plates, rebar, rails, wire ropes and mining U-channels. Includes instant search, favorites, unit switch and CSV export."
    cats_html = "".join('<tr><td>%s</td><td>%s</td><td>%s</td><td>%d</td></tr>' %
                        (esc(c["zh"]), esc(c["en"]), esc(c["std"]), c["n"]) for c in DB["cats"])
    cat_zh = "<ul class=\"doc-vars\">" + "".join(
        '<li><b>%s</b><span>%s · %d 行</span></li>' % (esc(c["zh"]), esc(c["std"]), c["n"]) for c in DB["cats"]) + "</ul>"
    cat_en = "<ul class=\"doc-vars\">" + "".join(
        '<li><b>%s</b><span>%s · %d rows</span></li>' % (esc(c["en"]), esc(c["std"]), c["n"]) for c in DB["cats"]) + "</ul>"
    rep = [r for r in DB["rows"] if r[16] == 0][:30]
    rep_html = "<table class=\"doc-example\"><thead><tr><th>型号</th><th>规格尺寸</th><th>标准</th><th>A (cm²)</th><th>理论重量 (kg/m)</th><th>Ix (cm⁴)</th><th>Wx (cm³)</th></tr></thead><tbody>" + "".join(
        '<tr><td>%s</td><td>%s</td><td>%s</td><td>%s</td><td>%s</td><td>%s</td><td>%s</td></tr>' %
        tuple(esc(x) for x in (r[1], r[2], r[3], r[4], r[5], r[7], r[11])) for r in rep) + "</tbody></table>"
    sections_zh = [
        ("分类与标准", cat_zh + "<p>其中 H/HK/T 型钢 %d 行为 GB/T 11263—2024 标准表原值（来源列标「标准表」）；其余按国标公称尺寸，采用本站同源截面引擎或解析式按 ρ=7850 kg/m³ 理论计算（来源列标「理论计算」），仅供方案比选与订货估算。</p>" %
         sum(1 for r in DB["rows"] if r[16] == 0)),
        ("代表规格（标准表原值摘录）", rep_html),
        ("字段说明", "<p>A 截面面积 (cm²)；Ix/Iy 强/弱轴惯性矩 (cm⁴)；ix/iy 回转半径 (cm)；Wx/Wy 截面模量 (cm³)；Cx/Cy 重心距边缘距离 (cm)；外表面积 (m²/m)；单位重量 kg/m（钢板为 kg/m²，钢丝绳为 kg/m 参考值）。</p>"),
    ]
    sections_en = [
        ("Categories & standards", cat_en + "<p>H/HK/T sections (%d rows) are verbatim values from GB/T 11263—2024 (marked 'Standard table'). All other rows are theoretically computed from nominal standard dimensions using the site's own section engine or closed-form formulas at ρ=7850 kg/m³ (marked 'Calculated'), for scheme comparison and ordering estimates only.</p>" %
         sum(1 for r in DB["rows"] if r[16] == 0)),
        ("Representative standard-table rows", rep_html),
        ("Field definitions", "<p>A area (cm²); Ix/Iy strong/weak-axis second moment (cm⁴); ix/iy radius of gyration (cm); Wx/Wy section modulus (cm³); Cx/Cy centroid distances (cm); surface area (m²/m); unit weight kg/m (plates kg/m², wire ropes reference kg/m).</p>"),
    ]
    widget = """<article class="steel-doc" id="steelDb">
  <div class="steel-toolbar db-toolbar">
    <select id="dbCat" aria-label="category"></select>
    <input type="text" id="dbSearch" data-zh-ph="搜索型号 / 尺寸 / 标准，如 φ159×6、H400、GB/T 706" data-en-ph="Search model / size / code, e.g. φ159×6, H400, GB/T 706" placeholder="搜索型号 / 尺寸 / 标准，如 φ159×6、H400、GB/T 706" aria-label="search">
    <label class="steel-mark-toggle"><input type="checkbox" id="dbFavOnly"><span data-zh="只看 ★ 收藏" data-en="Favorites ★ only">只看 ★ 收藏</span></label>
    <button type="button" id="dbUnit" class="db-btn" data-zh="单位：mm / kg" data-en="Units: mm / kg">单位：mm / kg</button>
    <select id="dbMass" aria-label="weight unit"><option value="kg" data-zh="重量 kg/m" data-en="Weight kg/m">重量 kg/m</option><option value="t" data-zh="重量 t/m" data-en="Weight t/m">重量 t/m</option><option value="12m" data-zh="定尺 12m 重" data-en="12 m bar weight">定尺 12m 重</option></select>
    <button type="button" id="dbCsv" class="db-btn" data-zh="导出 CSV" data-en="Export CSV">导出 CSV</button>
    <button type="button" id="dbPrint" class="db-btn" data-zh="导出计算书" data-en="Print report">导出计算书</button>
    <span class="steel-count" id="dbCount"></span>
  </div>
  <div class="steel-scroller db-scroller">
    <table class="steel-table db-table" id="dbTable"><thead id="dbHead"></thead><tbody id="dbBody"></tbody></table>
  </div>
  <div class="db-more"><button type="button" id="dbMore" class="db-btn" data-zh="加载更多 200 行" data-en="Load 200 more">加载更多 200 行</button></div>
  <p class="steel-note" data-zh="★ 收藏保存在本机浏览器（localStorage），刷新后保留。H/HK/T 型钢为 GB/T 11263—2024 标准表原值；其余为按国标公称尺寸理论计算值，订货以钢厂质保书为准。" data-en="★ Favorites are stored locally in your browser (localStorage). H/HK/T rows are verbatim GB/T 11263—2024 table values; other rows are calculated from nominal standard dimensions. Mill certificates govern ordering.">★ 收藏保存在本机浏览器（localStorage），刷新后保留。H/HK/T 型钢为 GB/T 11263—2024 标准表原值；其余为按国标公称尺寸理论计算值，订货以钢厂质保书为准。</p>
</article>"""
    faqs = [("国标型材数据库包含哪些类别？", "共 25 大类 3664 行，涵盖热轧 H/HK/T 型钢、工字钢、槽钢、等边与不等边角钢、C/Z 型钢、高频焊接 H 型钢、无缝与焊接钢管、方矩形管、圆钢/方钢/扁钢/六角钢/八角钢、钢板与花纹板、钢筋、钢轨、钢丝绳及矿用 U 型钢。",
             "What categories are included?", "25 categories and 3,664 rows: H/HK/T sections, I-beams, channels, equal & unequal angles, C/Z purlins, HFW H-sections, seamless & welded tubes, SHS/RHS, round/square/flat/hex/octagonal bars, plates & chequered plates, rebar, rails, wire ropes and mining U-channels."),
            ("标准表值和理论计算值如何区分？", "来源列标注「标准表」的为 GB/T 11263—2024 附录原值；标注「理论计算」的按标准公称尺寸与 ρ=7850 kg/m³ 计算，可能与实际轧制圆角、公差有差异。",
             "How are standard-table and calculated values distinguished?", "Rows marked 'Standard table' are verbatim GB/T 11263—2024 appendix values; rows marked 'Calculated' use nominal standard dimensions at ρ=7850 kg/m³ and may differ from actual rolling fillets and tolerances."),
            ("收藏和单位切换会上传数据吗？", "不会。收藏仅保存在本机 localStorage，单位切换仅改变本页显示，不向服务器提交任何数据。",
             "Is favorite or unit data uploaded?", "No. Favorites stay in local localStorage and unit switching only changes on-page display; nothing is sent to a server.")]
    crumbs = [("首页", "/"), ("材料计算器", "/materials/"), ("国标型材大数据库", "/" + path + "/")]
    crumbs_en = [("Home", "/"), ("Materials Calculator", "/materials/"), ("Steel Sections Database", "/" + path + "/")]
    article = doc_pair(h1, lead, h1_en, lead_en, crumbs, crumbs_en, sections_zh, sections_en,
                       faqs, seo_common.related_for(path),
                       "数据来源：GB/T 11263—2024、GB/T 706—2016、GB/T 702—2017、GB/T 8162—2018、GB/T 3091—2015、GB/T 6728—2017、GB/T 2978—2013、JG/T 137—2007、GB/T 709—2019、GB/T 3277—2013、GB/T 1499.2—2018、GB 2585—2021、GB/T 11264—2012、GB/T 20118—2017、YB/T 5055—2014。",
                       "Sources: GB/T 11263-2024, GB/T 706-2016, GB/T 702-2017, GB/T 8162-2018, GB/T 3091-2015, GB/T 6728-2017, GB/T 2978-2013, JG/T 137-2007, GB/T 709-2019, GB/T 3277-2013, GB/T 1499.2-2018, GB 2585-2021, GB/T 11264-2012, GB/T 20118-2017, YB/T 5055-2014.")
    return shell(path, title, desc, h1, h1_en, lead, lead_en, widget, article, crumbs, crumbs_en, faqs,
                 "型材数据库,国标型钢规格表,钢材规格查询,型钢理论重量,截面特性数据库,GB/T 706,GB/T 8162,GB/T 6728",
                 '<script src="/steel-database-data.js?v=20261206"></script>\n<script src="/steel-db.js?v=20261206"></script>')


def build_lookup():
    path = "materials/steel-weight-lookup"
    title = "钢材理论重量速查 | 规格+长度算总重 - 工程计算工具箱"
    desc = "常用型材总重量速查：覆盖热轧圆钢、方钢、扁钢、等边角钢、H型钢、无缝钢管、焊接钢管、方矩管等 9 大类 144 个常用规格，输入长度与根数即得单重、总重、吨数、市斤与磅。"
    h1 = "钢材理论重量速查（规格 + 长度 → 总重 / 吨数）"
    h1_en = "Steel Theoretical Weight Quick Lookup (Size + Length → Total Weight)"
    lead = "按国标常用规格选型号，输入长度（m）、根数与钢材密度，即时得到每米理论重量、总重量（kg）、折合吨数（t）、市斤与磅；适用于采购估算与工程量核对。"
    lead_en = "Pick a standard profile and size, enter length (m), quantity and steel density to get unit weight, total weight (kg), tonnes, jin and pounds — ideal for procurement and quantity take-off."
    widget = """<article class="steel-doc" id="weightLookup">
  <div class="sc-grid wl-grid">
    <div class="sc-panel">
      <h3 data-zh="选择型材与规格" data-en="Profile &amp; size">选择型材与规格</h3>
      <div class="sc-fields">
        <div class="sc-field"><label for="wlCat" data-zh="型材类别" data-en="Profile category">型材类别</label><select id="wlCat" aria-label="category"></select></div>
        <div class="sc-field"><label for="wlSpec" data-zh="常用规格（国标）" data-en="Common standard size">常用规格（国标）</label><select id="wlSpec" aria-label="specification"></select></div>
        <div class="sc-field"><label for="wlLen" data-zh="单根长度 L (m)" data-en="Length per piece L (m)">单根长度 L (m)</label><input id="wlLen" type="number" value="12" step="any" min="0" inputmode="decimal"></div>
        <div class="sc-field"><label for="wlQty" data-zh="数量（根 / 件）" data-en="Quantity (pieces)">数量（根 / 件）</label><input id="wlQty" type="number" value="1" step="any" min="0" inputmode="decimal"></div>
        <div class="sc-field"><label for="wlRho" data-zh="钢材密度 ρ (kg/m³)" data-en="Steel density ρ (kg/m³)">钢材密度 ρ (kg/m³)</label><input id="wlRho" type="number" value="7850" step="any" min="1" inputmode="decimal"></div>
      </div>
    </div>
    <div class="sc-panel">
      <h3 data-zh="理论重量计算结果" data-en="Theoretical weight results">理论重量计算结果</h3>
      <div class="sc-results" id="wlResult" role="status" aria-live="polite"></div>
      <div class="sc-actions" style="margin-top:12px;"><button type="button" id="wlCopy" data-zh="复制结果" data-en="Copy results">复制结果</button><button type="button" onclick="window.print()" data-zh="导出计算书" data-en="Print report">导出计算书</button></div>
    </div>
  </div>
</article>"""
    pick = [r for r in WL["rows"] if r[0] in ("hw", "bar_round", "tube_seamless", "shs", "angle_eq")][:20]
    sample = "<table class=\"doc-example\"><thead><tr><th>类别</th><th>规格</th><th>理论重量 (kg/m)</th><th>12 m 总重 (kg)</th><th>12 m 折合 (t)</th></tr></thead><tbody>" + "".join(
        '<tr><td>%s</td><td>%s</td><td>%s</td><td>%.1f</td><td>%.3f</td></tr>' %
        (esc(next(c["zh"] for c in WL["cats"] if c["k"] == r[0])), esc(r[1]), esc(r[5]),
         float(r[5]) * 12, float(r[5]) * 12 / 1000.0)
        for r in pick) + "</tbody></table>"
    sections_zh = [
        ("计算公式", "<ul class=\"doc-formulas\"><li><b>单重</b><span>m = ρ·A = 0.785 × A（kg/m，A 为 cm²）</span></li><li><b>总重</b><span>M = m × L × n（kg）</span></li><li><b>吨数</b><span>T = M / 1000（t）</span></li><li><b>单位换算</b><span>1 t = 1000 kg = 2000 市斤 ≈ 2204.62 lb</span></li></ul>"),
        ("常用规格速查表", sample),
        ("适用范围", "<p>本页收录 9 大类 144 个常用国标规格；需要检索全部 25 类 3664 行规格请进入 <a href=\"/materials/steel-database/\">国标型材大数据库</a>。</p>"),
    ]
    sections_en = [
        ("Formulas", "<ul class=\"doc-formulas\"><li><b>Unit weight</b><span>m = ρ·A = 0.785 × A (kg/m, A in cm²)</span></li><li><b>Total weight</b><span>M = m × L × n (kg)</span></li><li><b>Tonnes</b><span>T = M / 1000 (t)</span></li><li><b>Conversions</b><span>1 t = 1000 kg = 2000 jin ≈ 2204.62 lb</span></li></ul>"),
        ("Common sizes quick table", sample),
        ("Scope", "<p>This page lists 144 common sizes in 9 categories; see the <a href=\"/materials/steel-database/\">full steel sections database</a> for all 25 categories and 3,664 rows.</p>"),
    ]
    faqs = [("理论重量与实际过磅重量为什么有差异？", "理论重量按公称尺寸与钢密度 7.85 g/cm³ 计算，未计入尺寸负偏差、轧制圆角与锌层；结算以质保书或实际过磅为准。",
             "Why does theoretical weight differ from weighing?", "Theoretical weight uses nominal dimensions and 7.85 g/cm³, excluding dimensional tolerances, rolling fillets and zinc coating. Mill certificate or actual weighing governs settlement."),
            ("如何计算 12 米定尺总重？", "在「单根长度」填 12、「数量」填根数即可；结果同时给出总重 kg 与折合吨数 t。",
             "How do I calculate 12 m fixed-length total weight?", "Enter 12 in length per piece and the number of pieces; results show total kg and tonnes."),
            ("镀锌钢管重量需要修正吗？", "需要，通常按锌层级别乘以 1.03～1.09 系数；也可在截面计算器「圆管重量计算器」中查看镀锌层重量系数说明。",
             "Should galvanized tube weight be adjusted?", "Yes, multiply by roughly 1.03–1.09 depending on coating grade; see the round tube calculator for galvanizing factor notes.")]
    crumbs = [("首页", "/"), ("材料计算器", "/materials/"), ("钢材理论重量速查", "/" + path + "/")]
    crumbs_en = [("Home", "/"), ("Materials Calculator", "/materials/"), ("Steel Weight Lookup", "/" + path + "/")]
    article = doc_pair(h1, lead, h1_en, lead_en, crumbs, crumbs_en, sections_zh, sections_en,
                       faqs, seo_common.related_for(path),
                       "理论重量 m = ρ·A，钢密度取 7.85 g/cm³；规格公称尺寸依据 GB/T 702—2017、GB/T 706—2016、GB/T 8162—2018、GB/T 3091—2015、GB/T 6728—2017、GB/T 11263—2024。",
                       "Theoretical weight m = ρ·A with ρ=7850 kg/m³; nominal dimensions per GB/T 702-2017, GB/T 706-2016, GB/T 8162-2018, GB/T 3091-2015, GB/T 6728-2017 and GB/T 11263-2024.")
    return shell(path, title, desc, h1, h1_en, lead, lead_en, widget, article, crumbs, crumbs_en, faqs,
                 "钢材理论重量速查,钢材重量计算器,型钢总重量,钢管每米重量,钢材吨数换算,12米定尺重量",
                 '<script src="/weight-lookup-data.js?v=20261206"></script>\n<script src="/weight-lookup.js?v=20261206"></script>')


if __name__ == "__main__":
    print(build_database())
    print(build_lookup())
