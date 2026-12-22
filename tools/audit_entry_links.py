# -*- coding: utf-8 -*-
"""全站入口链接审计：每个页面是否被侧栏导航 / 分类页工具入口 / 相关工具 / 正文教学 chip 真实链到。

用法：python tools/audit_entry_links.py [--base http://127.0.0.1:8777]
输出：每个无「非页脚入口」的页面对照表。
"""
import os, re, sys, json, urllib.request

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SKIP_DIRS = {".edgeone", "node_modules", ".git", "tools", "data"}
BASE = "http://127.0.0.1:8777"


def norm(href):
    href = href.split("#")[0].split("?")[0]
    if href.startswith("http"):
        href = re.sub(r"^https?://[^/]+", "", href)
    if not href.startswith("/"):
        return None
    if not href.endswith("/"):
        if href.endswith(".html"):
            href = href[: -len("index.html")] if href.endswith("/index.html") else href
        else:
            href += "/"
    return href


def pages_on_disk():
    out = []
    for dirpath, dirnames, filenames in os.walk(ROOT):
        dirnames[:] = [d for d in dirnames if d not in SKIP_DIRS and not d.startswith("_")]
        if "index.html" in filenames:
            rel = os.path.relpath(dirpath, ROOT).replace("\\", "/")
            out.append("/" if rel == "." else "/" + rel + "/")
    return sorted(out)


def section(html, start_pat, end_tag):
    """取所有 start_pat 开头到 end_tag 的片段（非贪婪，粗匹配）。"""
    res = []
    for m in re.finditer(start_pat, html, flags=re.S):
        seg = html[m.start():]
        e = seg.find(end_tag)
        if e != -1:
            res.append(seg[: e + len(end_tag)])
    return "\n".join(res)


def classify(html):
    """返回 {target: set(kinds)}，仅统计本页指向其他页的链接。"""
    map_ = {}

    def add(seg, kind):
        for m in re.finditer(r'<a\b[^>]*href="([^"]+)"', seg):
            t = norm(m.group(1))
            if t:
                map_.setdefault(t, set()).add(kind)

    # 侧栏导航
    add(section(html, r'<nav[^>]*class="nav"', "</nav>"), "nav")
    # 分类页正文工具入口
    for m in re.finditer(r'<ul class="hub-links">(.*?)</ul>', html, flags=re.S):
        add(m.group(1), "hub")
    # 相关工具
    for m in re.finditer(r'<section class="doc-sec doc-related">(.*?)</section>', html, flags=re.S):
        add(m.group(1), "related")
    # 页脚站点索引（不算有效入口）
    body = html
    foot = section(html, r'<footer[^>]*class="seo-content"', "</footer>")
    add(foot, "footer")
    # 其余正文链接：剔除 nav/hub/related/footer 后粗略统计
    stripped = body
    for chunk in [section(html, r'<nav[^>]*class="nav"', "</nav>"), foot,
                  section(html, r'<ul class="hub-links">', "</ul>"),
                  section(html, r'<section class="doc-sec doc-related">', "</section>")]:
        if chunk:
            stripped = stripped.replace(chunk, "")
    add(stripped, "body")
    return map_


def main():
    global BASE
    if "--base" in sys.argv:
        BASE = sys.argv[sys.argv.index("--base") + 1]
    pages = pages_on_disk()
    print("扫描页面数:", len(pages))
    incoming = {p: {} for p in pages}
    status = {}
    for p in pages:
        url = BASE + p
        try:
            with urllib.request.urlopen(url, timeout=15) as r:
                html = r.read().decode("utf-8", "ignore")
                status[p] = r.status
        except Exception as e:
            status[p] = "ERR:%s" % e
            continue
        cm = classify(html)
        for t, kinds in cm.items():
            if t in incoming and t != p:
                for k in kinds:
                    incoming[t].setdefault(k, []).append(p)

    bad_status = [(p, status[p]) for p in pages if status.get(p) != 200]
    print("非200页面:", bad_status or "无")

    REAL = ("nav", "hub", "related", "body")
    print("\n=== 仅有页脚索引入口的页面（用户几乎点不到）===")
    no_real = []
    for p in pages:
        kinds = incoming[p]
        if not any(k in kinds for k in REAL):
            no_real.append(p)
    print("\n".join(no_real) if no_real else "无")

    print("\n=== 逐页入口统计（nav/hub/related/body/footer 来源页数）===")
    for p in pages:
        c = incoming[p]
        print("%-56s nav=%-2d hub=%-2d rel=%-2d body=%-2d footer=%-2d" % (
            p, len(c.get("nav", [])), len(c.get("hub", [])), len(c.get("related", [])),
            len(c.get("body", [])), len(c.get("footer", []))))

    with open(os.path.join(ROOT, "tools", "_entry_audit.json"), "w", encoding="utf-8") as f:
        json.dump({"status": status, "incoming": {k: {kk: vv for kk, vv in v.items()} for k, v in incoming.items()}}, f, ensure_ascii=False, indent=1)


if __name__ == "__main__":
    main()
