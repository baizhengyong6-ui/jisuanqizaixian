# -*- coding: utf-8 -*-
"""从 steel-database-data.js 导出 3664 行型钢数据库为 GitHub 友好 CSV。

用法：python tools/export_steel_csv.py
产物：data/steel-database.csv（UTF-8 with BOM，Excel 双击不乱码）

行结构（window.STEEL_DB.rows，17 列）：
  [0]cat [1]model [2]dims [3]std [4]A(cm²) [5]g [6]gunit
  [7]Ix(cm⁴) [8]Iy(cm⁴) [9]ix(cm) [10]iy(cm) [11]Wx(cm³) [12]Wy(cm³)
  [13]cx(cm) [14]cy(cm) [15]P(m²/m) [16]src(0=标准表,1=理论计算)
"""
import csv
import io
import json
import os

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
SRC = os.path.join(ROOT, "steel-database-data.js")
OUT = os.path.join(ROOT, "data", "steel-database.csv")

HEADER = [
    "类别代码 Category code", "类别 Category", "型号 Model", "规格尺寸 Dimensions",
    "执行标准 Standard", "截面面积 A (cm²)", "惯性矩 Ix (cm⁴)", "惯性矩 Iy (cm⁴)",
    "回转半径 ix (cm)", "回转半径 iy (cm)", "截面模数 Wx (cm³)", "截面模数 Wy (cm³)",
    "重心距 Cx (cm)", "重心距 Cy (cm)", "单位重量 Unit weight", "重量单位 Unit",
    "外表面积 Surface (m²/m)", "数据来源 Source",
]


def main():
    s = io.open(SRC, encoding="utf-8").read()
    db = json.loads(s[s.index("=") + 1:].strip().rstrip(";"))
    cats = {c["k"]: c for c in db["cats"]}
    rows = db["rows"]
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    with io.open(OUT, "w", encoding="utf-8-sig", newline="") as f:
        w = csv.writer(f)
        w.writerow(HEADER)
        for r in rows:
            cat = cats.get(r[0], {})
            w.writerow([
                r[0], cat.get("zh", r[0]), r[1], r[2], r[3],
                r[4], r[7], r[8], r[9], r[10], r[11], r[12],
                r[13], r[14], r[5], r[6], r[15],
                "标准表" if r[16] == 0 else "理论计算",
            ])
    print("已导出 %d 行 / %d 类 -> %s" % (len(rows), len(db["cats"]), OUT))
    print("表头列数:", len(HEADER), "首行字段数:", len(rows[0]))


if __name__ == "__main__":
    main()
