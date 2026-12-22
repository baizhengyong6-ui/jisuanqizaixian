# -*- coding: utf-8 -*-
"""各工具页共用的 SEO 片段：组织信息、FAQ、相关链接、页脚。
公式与算例由页面生成器传入，这里不新造工程公式。
"""
import io, json, os, re

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
BASE = "https://engcalculator.work"
ORG_ID = BASE + "/#organization"

DISCLAIMER_ZH = ("本页结果为估算，供方案比选与校核参考。正式设计、施工图与计算书须符合现行规范，"
                 "并由具备资格的工程师复核。")
DISCLAIMER_EN = ("Results on this page are estimates for scheme comparison and checking. "
                 "Formal design, drawings and calculation reports must follow the current codes "
                 "and be reviewed by a qualified engineer.")
PRIVACY_ZH = ("不会。数值在您的浏览器里计算，不会提交到本站服务器。本机 localStorage 只保留语言、主题、"
              "科学计算器历史、上次选用的几何项，以及流量弹窗用的本机访问记录。")
PRIVACY_EN = ("No. Numbers are calculated in your browser and are not submitted to this site's server. "
              "localStorage on this device keeps only language, theme, scientific-calculator history, "
              "the last geometry item, and a local visit log for the stats dialog.")

GEO_SLUG = {
    "cone_sa": "cone-surface-area", "frustum_sa": "frustum-surface-area", "cone_vol": "cone-volume",
    "frustum_vol": "frustum-volume", "cyl_lateral": "cylinder-lateral-area", "cyl_sa": "cylinder-surface-area",
    "cyl_vol": "cylinder-volume", "cuboid_vol": "cuboid-volume", "cuboid_sa": "cuboid-surface-area",
    "cube_vol": "cube-volume", "cube_sa": "cube-surface-area", "sector_area": "sector-area",
    "sector_perim": "sector-perimeter", "annulus_area": "annulus-area", "circle_area": "circle-area",
    "circle_perim": "circle-circumference", "trapezoid_area": "trapezoid-area", "trapezoid_perim": "trapezoid-perimeter",
    "rhombus_area": "rhombus-area", "rhombus_perim": "rhombus-perimeter", "para_perim": "parallelogram-perimeter",
    "para_area": "parallelogram-area", "tri_area": "triangle-area", "tri_perim": "triangle-perimeter",
    "square_perim": "square-perimeter", "square_area": "square-area", "rect_calc": "rectangle-calculator",
    "rect_area": "rectangle-area", "rect_perim": "rectangle-perimeter",
}

# 同族图形互相链接（只链到已有页面）
GEO_PAIRS = {
    "cone-surface-area": ["cone-volume", "frustum-surface-area"],
    "frustum-surface-area": ["frustum-volume", "cone-surface-area"],
    "cone-volume": ["cone-surface-area", "frustum-volume"],
    "frustum-volume": ["frustum-surface-area", "cone-volume"],
    "cylinder-lateral-area": ["cylinder-surface-area", "cylinder-volume"],
    "cylinder-surface-area": ["cylinder-volume", "cylinder-lateral-area"],
    "cylinder-volume": ["cylinder-surface-area", "cylinder-lateral-area"],
    "cuboid-volume": ["cuboid-surface-area", "cube-volume"],
    "cuboid-surface-area": ["cuboid-volume", "cube-surface-area"],
    "cube-volume": ["cube-surface-area", "cuboid-volume"],
    "cube-surface-area": ["cube-volume", "cuboid-surface-area"],
    "sector-area": ["sector-perimeter", "circle-area"],
    "sector-perimeter": ["sector-area", "circle-circumference"],
    "annulus-area": ["circle-area", "circle-circumference"],
    "circle-area": ["circle-circumference", "annulus-area"],
    "circle-circumference": ["circle-area", "sector-perimeter"],
    "trapezoid-area": ["trapezoid-perimeter", "triangle-area"],
    "trapezoid-perimeter": ["trapezoid-area", "parallelogram-perimeter"],
    "rhombus-area": ["rhombus-perimeter", "square-area"],
    "rhombus-perimeter": ["rhombus-area", "square-perimeter"],
    "parallelogram-area": ["parallelogram-perimeter", "rectangle-area"],
    "parallelogram-perimeter": ["parallelogram-area", "rectangle-perimeter"],
    "triangle-area": ["triangle-perimeter", "trapezoid-area"],
    "triangle-perimeter": ["triangle-area", "square-perimeter"],
    "square-area": ["square-perimeter", "rectangle-area"],
    "square-perimeter": ["square-area", "rectangle-perimeter"],
    "rectangle-calculator": ["rectangle-area", "rectangle-perimeter"],
    "rectangle-area": ["rectangle-perimeter", "rectangle-calculator"],
    "rectangle-perimeter": ["rectangle-area", "rectangle-calculator"],
}

FIXED = {
    "scientific": ("科学计算器", "Scientific Calculator", "/scientific/"),
    "engineering": ("工程计算器", "Engineering Calculator", "/engineering/"),
    "engineering/unit-conversion": ("单位换算", "Unit Converter", "/engineering/unit-conversion/"),
    "engineering/section-properties": ("截面几何特性", "Section Properties", "/engineering/section-properties/"),
    "engineering/simply-supported-beam": ("简支梁均布荷载", "Simply Supported Beam", "/engineering/simply-supported-beam/"),
    "engineering/stress-check": ("应力验算", "Stress Check", "/engineering/stress-check/"),
    "engineering/radius-of-gyration-calculator": ("截面回转半径计算器", "Radius of Gyration Calculator", "/engineering/radius-of-gyration-calculator/"),
    "engineering/geometric-construction-analysis": ("几何构造分析与静定结构判别", "Geometric Construction Analysis", "/engineering/geometric-construction-analysis/"),
    "engineering/influence-line": ("简支梁影响线与最不利荷载", "Influence Lines", "/engineering/influence-line/"),
    "materials": ("材料计算器", "Materials Calculator", "/materials/"),
    "materials/steel-weight": ("钢材理论重量", "Steel Theoretical Weight", "/materials/steel-weight/"),
    "materials/density-conversion": ("密度重量体积换算", "Density Converter", "/materials/density-conversion/"),
    "materials/steel-weight-lookup": ("钢材理论重量速查", "Steel Weight Quick Lookup", "/materials/steel-weight-lookup/"),
    "materials/steel-database": ("国标型材大数据库", "Steel Sections Database", "/materials/steel-database/"),
    "geometry": ("几何计算器", "Geometry Calculator", "/geometry/"),
    "geometry/h-beam-calculator": ("H型钢计算器", "H-beam Calculator", "/geometry/h-beam-calculator/"),
    "geometry/i-beam-calculator": ("工字钢计算器", "I-beam Calculator", "/geometry/i-beam-calculator/"),
    "geometry/channel-calculator": ("槽钢计算器", "Channel Calculator", "/geometry/channel-calculator/"),
    "geometry/angle-calculator": ("角钢计算器", "Angle Calculator", "/geometry/angle-calculator/"),
    "geometry/cshape-calculator": ("C型钢计算器", "C-channel Calculator", "/geometry/cshape-calculator/"),
    "geometry/zshape-calculator": ("Z型钢计算器", "Z-purlin Calculator", "/geometry/zshape-calculator/"),
    "geometry/tube-calculator": ("圆管重量计算器", "Round Tube Weight Calculator", "/geometry/tube-calculator/"),
    "geometry/rect-tube-calculator": ("矩形管重量计算器", "Rectangular Tube Calculator", "/geometry/rect-tube-calculator/"),
    "geometry/round-bar-calculator": ("圆钢计算器", "Round Bar Weight Calculator", "/geometry/round-bar-calculator/"),
    "geometry/h-beam-size-list": ("H型钢规格表", "H-beam Size List", "/geometry/h-beam-size-list/"),
    "geometry/hk-beam-size-list": ("HK型钢规格表", "HK-beam Size List", "/geometry/hk-beam-size-list/"),
    "geometry/t-beam-size-list": ("剖分T型钢规格表", "Split T-section List", "/geometry/t-beam-size-list/"),
}

RELATED = {
    "scientific": ["engineering/unit-conversion", "geometry/circle-area", "engineering/simply-supported-beam", "materials/steel-weight"],
    "engineering": ["engineering/unit-conversion", "engineering/section-properties", "engineering/simply-supported-beam", "engineering/stress-check", "engineering/radius-of-gyration-calculator", "engineering/geometric-construction-analysis", "engineering/influence-line"],
    "engineering/unit-conversion": ["engineering/section-properties", "materials/density-conversion", "scientific", "geometry/circle-area"],
    "engineering/section-properties": ["engineering/geometric-construction-analysis", "engineering/radius-of-gyration-calculator", "engineering/stress-check", "engineering/simply-supported-beam", "materials/steel-weight"],
    "engineering/simply-supported-beam": ["engineering/influence-line", "engineering/section-properties", "engineering/stress-check", "geometry/h-beam-size-list", "materials/steel-weight"],
    "engineering/stress-check": ["engineering/geometric-construction-analysis", "engineering/section-properties", "engineering/simply-supported-beam", "materials/steel-weight", "engineering/unit-conversion"],
    "engineering/radius-of-gyration-calculator": ["engineering/section-properties", "engineering/stress-check", "geometry/h-beam-calculator", "materials/steel-weight"],
    "engineering/geometric-construction-analysis": ["engineering/simply-supported-beam", "engineering/influence-line", "engineering/stress-check", "engineering/section-properties"],
    "engineering/influence-line": ["engineering/simply-supported-beam", "engineering/geometric-construction-analysis", "engineering/stress-check", "engineering/radius-of-gyration-calculator"],
    "materials": ["materials/steel-weight", "materials/steel-weight-lookup", "materials/steel-database", "materials/density-conversion"],
    "materials/steel-weight": ["materials/steel-weight-lookup", "materials/steel-database", "materials/density-conversion", "engineering/section-properties"],
    "materials/density-conversion": ["materials/steel-weight", "engineering/unit-conversion", "engineering/section-properties", "scientific"],
    "materials/steel-weight-lookup": ["materials/steel-database", "materials/steel-weight", "geometry/h-beam-size-list", "engineering/section-properties"],
    "materials/steel-database": ["materials/steel-weight-lookup", "materials/steel-weight", "geometry/h-beam-size-list", "geometry/h-beam-calculator"],
    "geometry": ["geometry/circle-area", "geometry/frustum-volume", "geometry/cylinder-volume", "geometry/h-beam-calculator"],
    # 型钢计算器互相链接
    "geometry/h-beam-calculator": ["geometry/i-beam-calculator", "geometry/h-beam-size-list", "engineering/section-properties", "materials/steel-weight"],
    "geometry/i-beam-calculator": ["geometry/channel-calculator", "geometry/h-beam-calculator", "engineering/section-properties", "materials/steel-weight"],
    "geometry/channel-calculator": ["geometry/i-beam-calculator", "geometry/angle-calculator", "engineering/section-properties", "materials/steel-weight"],
    "geometry/angle-calculator": ["geometry/channel-calculator", "geometry/cshape-calculator", "engineering/section-properties", "materials/steel-weight"],
    "geometry/cshape-calculator": ["geometry/zshape-calculator", "geometry/angle-calculator", "engineering/section-properties", "geometry/tube-calculator"],
    "geometry/zshape-calculator": ["geometry/cshape-calculator", "geometry/rect-tube-calculator", "engineering/section-properties", "materials/steel-weight"],
    "geometry/tube-calculator": ["geometry/rect-tube-calculator", "geometry/round-bar-calculator", "materials/steel-weight", "geometry/cshape-calculator"],
    "geometry/rect-tube-calculator": ["geometry/tube-calculator", "geometry/round-bar-calculator", "materials/steel-weight", "geometry/zshape-calculator"],
    "geometry/round-bar-calculator": ["geometry/tube-calculator", "geometry/rect-tube-calculator", "materials/steel-weight", "engineering/section-properties"],
    "geometry/h-beam-size-list": ["geometry/h-beam-calculator", "geometry/hk-beam-size-list", "geometry/t-beam-size-list", "materials/steel-weight"],
    "geometry/hk-beam-size-list": ["geometry/h-beam-size-list", "geometry/t-beam-size-list", "materials/steel-weight", "engineering/section-properties"],
    "geometry/t-beam-size-list": ["geometry/h-beam-size-list", "materials/steel-weight", "engineering/section-properties", "geometry/hk-beam-size-list"],
}


def esc(s):
    return (s or "").replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;").replace('"', "&quot;")


def organization():
    return {
        "@type": "Organization",
        "@id": ORG_ID,
        "name": "鑫垚设计",
        "legalName": "聊城鑫垚建筑设计有限公司",
        "url": BASE + "/",
        "logo": {
            "@type": "ImageObject",
            "url": BASE + "/apple-touch-icon.png",
            "width": 180,
            "height": 180,
        },
    }


def breadcrumb_ld(crumbs):
    return {
        "@type": "BreadcrumbList",
        "itemListElement": [
            {"@type": "ListItem", "position": i + 1, "name": n, "item": BASE + u}
            for i, (n, u) in enumerate(crumbs)
        ],
    }


def webapp_ld(name, url, desc, keywords):
    return {
        "@type": "WebApplication",
        "name": name,
        "url": url,
        "description": desc,
        "applicationCategory": "UtilitiesApplication",
        "operatingSystem": "Any (Web Browser)",
        "inLanguage": ["zh-CN", "en"],
        "isAccessibleForFree": True,
        "offers": {"@type": "Offer", "price": "0", "priceCurrency": "CNY"},
        "featureList": keywords,
        "isPartOf": {"@type": "WebSite", "name": "工程计算工具箱", "url": BASE + "/"},
        "publisher": {"@id": ORG_ID},
    }


def faq_ld(faqs):
    """faqs: (q_zh, q_en, a_zh, a_en)。JSON-LD 用规范页语言（简体中文）。"""
    if not faqs:
        return None
    return {
        "@type": "FAQPage",
        "mainEntity": [
            {"@type": "Question", "name": qzh, "acceptedAnswer": {"@type": "Answer", "text": azh}}
            for qzh, _qen, azh, _aen in faqs
        ],
    }


def ld_graph(name, url, desc, keywords, crumbs, faqs):
    graph = [webapp_ld(name, url, desc, keywords), organization(), breadcrumb_ld(crumbs)]
    faq = faq_ld(faqs)
    if faq:
        graph.append(faq)
    return {"@context": "https://schema.org", "@graph": graph}


def sub_footer(site_index):
    return (
        '<footer class="seo-content">\n' + (site_index or "") +
        '\n  <p class="seo-copy">© <a href="/about/">聊城鑫垚建筑设计有限公司</a>（鑫垚设计）'
        ' · 工程计算工具箱 · <a href="/">返回首页</a> · <a href="/about/">关于</a> · '
        '<a href="/privacy/">隐私说明</a> · '
        '<a href="#" id="trafficLink" data-zh="流量统计" data-en="Traffic stats">流量统计</a></p></footer>'
    )


def _join_pairs(pairs):
    return "；".join("%s：%s" % (k, v) for k, v in pairs)


def _join_pairs_en(pairs):
    return "; ".join("%s: %s" % (k, v) for k, v in pairs)


def build_faqs(formulas, example, formulas_en, example_en):
    """用本页已有公式和算例生成简短 FAQ，不引入新的计算公式。"""
    formulas = formulas or []
    example = example or []
    formulas_en = formulas_en or formulas
    example_en = example_en or example
    hub = bool(formulas) and formulas[0][0] in ("分类工具", "Tools in this category")
    faqs = []
    if formulas and not hub:
        # 只引用真正的公式（首项），不要把“输入值/默认值”写进“用什么公式”的回答
        f_zh = "%s：%s" % (formulas[0][0], formulas[0][1]) if formulas[0] else ""
        f_en = "%s: %s" % (formulas_en[0][0], formulas_en[0][1]) if formulas_en and formulas_en[0] else ""
        faqs.append((
            "这个计算器使用什么公式？",
            "What formula does this calculator use?",
            "本页与上方计算器使用同一套公式：" + f_zh + "。",
            "This page uses the same formula as the calculator above: " + f_en + ".",
        ))
    elif hub:
        faqs.append((
            "这个栏目里有哪些工具？",
            "Which tools are in this section?",
            _join_pairs(formulas) + "。每项都有独立网址，可从本页或页脚索引进入。",
            _join_pairs_en(formulas_en) + ". Each tool has its own URL, linked from this page and the site index.",
        ))
    if example and not hub:
        faqs.append((
            "有没有带单位的算例？",
            "Is there a worked example with units?",
            "有。按下列取值：" + _join_pairs(example) + "。",
            "Yes. Using these values: " + _join_pairs_en(example_en) + ".",
        ))
    faqs.append((
        "结果可以直接用于施工图或正式计算书吗？",
        "Can the result go straight into drawings or a formal calculation report?",
        DISCLAIMER_ZH,
        DISCLAIMER_EN,
    ))
    faqs.append((
        "输入的数会上传到服务器吗？",
        "Are the numbers I type uploaded?",
        PRIVACY_ZH,
        PRIVACY_EN,
    ))
    return faqs


def faq_html(faqs, lang):
    if not faqs:
        return ""
    zh = lang == "zh"
    title = "常见问题" if zh else "FAQ"
    rows = []
    for qzh, qen, azh, aen in faqs:
        rows.append("<h3>%s</h3><p>%s</p>" % (esc(qzh if zh else qen), esc(azh if zh else aen)))
    return '<section class="doc-sec doc-faq"><h2>%s</h2>%s</section>' % (title, "".join(rows))


def related_html(links, lang):
    if not links:
        return ""
    zh = lang == "zh"
    title = "相关工具" if zh else "Related tools"
    items = []
    for z, e, href in links:
        items.append('<li><a href="%s">%s</a></li>' % (href, esc(z if zh else e)))
    home = '<li><a href="/">%s</a></li>' % ("返回首页" if zh else "Back to home")
    return '<section class="doc-sec doc-related"><h2>%s</h2><ul>%s%s</ul></section>' % (
        title, "".join(items), home)


def _load_i18n_en():
    txt = io.open(os.path.join(ROOT, "i18n.js"), encoding="utf-8").read()
    m = re.search(r'(^|\n)\s*en:\{(.*?)\n\s*\}', txt, re.S)
    if not m:
        return {}
    return dict(re.findall(r'"([^"]+)"\s*:\s*"([^"]*)"', m.group(2)))


_GEO_LABELS = None


def geo_labels():
    """slug -> (中文名, 英文名)"""
    global _GEO_LABELS
    if _GEO_LABELS is not None:
        return _GEO_LABELS
    en = _load_i18n_en()
    id_by_slug = {v: k for k, v in GEO_SLUG.items()}
    labels = {}
    with io.open(os.path.join(HERE, "geo_data.json"), encoding="utf-8") as f:
        geo = json.load(f)
    for g in geo:
        slug = GEO_SLUG.get(g["id"])
        if not slug:
            continue
        en_name = en.get("geo." + g["id"]) or g["name"]
        labels[slug] = (g["name"], en_name)
    # 保证配对表里的 slug 都有名字
    for slug in id_by_slug:
        labels.setdefault(slug, (slug, slug))
    _GEO_LABELS = labels
    return labels


def _fixed_or_geo(key):
    if key in FIXED:
        z, e, href = FIXED[key]
        return (z, e, href)
    if key in geo_labels():
        z, e = geo_labels()[key]
        return (z, e, "/geometry/%s/" % key)
    return None


def related_for(path, limit=10):
    """path 如 engineering/simply-supported-beam 或 geometry/circle-area。"""
    path = (path or "").strip("/")
    out = []
    seen = set()

    def add(item):
        if not item:
            return
        href = item[2]
        if href in seen:
            return
        if path and href.rstrip("/") == "/" + path:
            return
        seen.add(href)
        out.append(item)

    if path in RELATED:
        for key in RELATED[path]:
            add(_fixed_or_geo(key))
    elif path.startswith("geometry/"):
        slug = path.split("/", 1)[1]
        for ps in GEO_PAIRS.get(slug, []):
            add(_fixed_or_geo(ps))
        add(FIXED["geometry"])
        add(FIXED["engineering/section-properties"])
    else:
        add(FIXED["scientific"])
        add(FIXED["engineering"])
        add(FIXED["materials"])
        add(FIXED["geometry"])
    # P1-5：补足到 8~12 条同组/相关链接（去重、排除自身）
    is_steel = path.startswith("geometry/") and any(
        path.endswith(k) for k in ("-calculator", "-size-list"))
    if path.startswith("geometry/") and not is_steel:
        # 几何页：补几个常用几何兄弟页
        for k in ("circle-area", "triangle-area", "rectangle-area", "square-area",
                  "cylinder-volume", "cone-volume", "sphere-volume", "circle-circumference"):
            add(_fixed_or_geo(k))
    elif is_steel:
        # 型钢工具/规格表：补齐型钢兄弟页（这些是 FIXED 中的完整几何路径 key）
        for k in ("geometry/h-beam-calculator", "geometry/i-beam-calculator",
                  "geometry/channel-calculator", "geometry/angle-calculator",
                  "geometry/cshape-calculator", "geometry/zshape-calculator",
                  "geometry/tube-calculator", "geometry/rect-tube-calculator",
                  "geometry/round-bar-calculator", "geometry/h-beam-size-list",
                  "geometry/hk-beam-size-list", "geometry/t-beam-size-list"):
            add(_fixed_or_geo(k))
    else:
        # 工程/材料/科学：补全套工程+材料相关页
        for k in ("engineering/unit-conversion", "engineering/section-properties",
                  "engineering/simply-supported-beam", "engineering/stress-check",
                  "engineering/radius-of-gyration-calculator", "materials/steel-weight",
                  "materials/density-conversion", "scientific"):
            add(_fixed_or_geo(k))
    return out[:limit]


def seo_json(title_zh, desc_zh, title_en, desc_en):
    return json.dumps(
        {"zh": {"title": title_zh, "description": desc_zh},
         "en": {"title": title_en, "description": desc_en}},
        ensure_ascii=False, separators=(",", ":"))
