# -*- coding: utf-8 -*-
"""一键重建全站（模板 + 各 build 脚本 + 后处理 + sitemap）。

顺序很关键：先 rebuild 覆盖子页，再 postbuild 注入依据/删子页索引/删 keywords，
最后生成 sitemap。postbuild 幂等，可重复运行。

用法：python tools/rebuild_all.py
"""
import os, subprocess, sys
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)

STEPS = [
    'gen_steel_database.py',
    'export_steel_csv.py',
    'build_pages.py',
    'build_section_calc_pages.py',
    'build_radius_page.py',
    'build_steel_pages.py',
    'build_steel_db_pages.py',
    'build_teaching_pages.py',
    'build_site_index.py',
    'inject_common_mistakes.py',
    'postbuild.py',
    'gen_sitemap.py',
]

if __name__ == '__main__':
    for s in STEPS:
        print('\n=== %s ===' % s)
        r = subprocess.call([sys.executable, os.path.join(HERE, s)], cwd=ROOT)
        if r != 0:
            print('FAILED: %s (exit %d)' % (s, r))
            sys.exit(r)
    print('\n全站重建完成。')
