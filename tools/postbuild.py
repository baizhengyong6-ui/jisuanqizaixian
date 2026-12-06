# -*- coding: utf-8 -*-
"""统一后处理（在各 build 脚本 rebuild 之后运行，幂等）。

包含三项任务书的跨页改动：
  P1-1  在 doc-tip 前注入「计算依据与版本 / Basis & Version」区块（复用 inject_basis 的映射）
  P1-5  子页删除重复的 site-index 区块（仅首页 + 4 个分类页保留）
  P1-4  删除残留的 meta keywords 标签（首页已无，其余脚本生成页兜底）

用法：python tools/postbuild.py
"""
import io, os, glob, re
from inject_basis import make_block, slug_of, MARK

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
# 保留 site-index 的页面（首页 + 4 个分类页）
KEEP_INDEX = {'home', '', 'scientific', 'engineering', 'materials', 'geometry'}


def all_pages():
    out = []
    for p in glob.glob(os.path.join(ROOT, '**', 'index.html'), recursive=True):
        if '.edgeone' in p or os.sep + 'tools' + os.sep in p:
            continue
        out.append(p)
    return out


def inject_basis(path):
    h = io.open(path, encoding='utf-8').read()
    if MARK in h:
        return False
    slug = slug_of(path)
    z, e = make_block('geometry' if slug == 'home' else slug)
    parts = h.split('<p class="doc-tip">')
    if len(parts) < 3:
        return False
    out = parts[0]
    for i, seg in enumerate(parts[1:]):
        out += (z if i == 0 else e) + '<p class="doc-tip">' + seg
    io.open(path, 'w', encoding='utf-8').write(out)
    return True


def strip_site_index(path, slug):
    if slug in KEEP_INDEX:
        return False
    h = io.open(path, encoding='utf-8').read()
    if '<!-- site-index:start -->' not in h:
        return False
    h2, n = re.subn(r'\n?<!-- site-index:start -->.*?<!-- site-index:end -->\n?',
                    '\n', h, count=1, flags=re.S)
    if n:
        io.open(path, 'w', encoding='utf-8').write(h2)
    return bool(n)


def strip_keywords(path):
    h = io.open(path, encoding='utf-8').read()
    h2, n = re.subn(r'<meta\s+name="keywords"\s+content="[^"]*"\s*>\s*\n?', '', h, count=1, flags=re.I)
    if n:
        io.open(path, 'w', encoding='utf-8').write(h2)
    return bool(n)


if __name__ == '__main__':
    nb = ni = nk = 0
    for p in all_pages():
        slug = slug_of(p)
        if inject_basis(p):
            nb += 1
        if strip_site_index(p, slug):
            ni += 1
        if strip_keywords(p):
            nk += 1
    print('注入依据区块: %d 页' % nb)
    print('删除子页 site-index: %d 页' % ni)
    print('删除 meta keywords: %d 页' % nk)
