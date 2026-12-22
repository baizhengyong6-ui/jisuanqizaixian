# -*- coding: utf-8 -*-
"""生成「国标型材大数据库」与「钢材理论重量速查」数据文件。

数据来源与口径：
  1) GB/T 11263—2024 H / HK / T 型钢直接取自 tools/steel_data.json 标准表原文（src=0）；
  2) 其余各类按国标公称尺寸，调用网站同源截面引擎 section-calc.js 或
     多边形/圆环解析式理论计算（ρ=7850 kg/m³，src=1），并在页面显著标注口径。

产物：
  steel-database-data.js  -> window.STEEL_DB = {cats:[...], rows:[...]}
  weight-lookup-data.js   -> window.WEIGHT_LOOKUP = {cats:[...], rows:[...]}（8 大类速查子集）
"""
import io, json, math, os, subprocess, sys, tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
RHO = 7850.0

CATS = [
    ("hw", "热轧H型钢 HW/HM/HN", "Hot-rolled H-sections HW/HM/HN", "GB/T 11263—2024"),
    ("hk", "宽翼缘H型钢 HK/HE", "Wide-flange H-sections HK/HE", "GB/T 11263—2024"),
    ("tsec", "剖分T型钢", "Split T-sections", "GB/T 11263—2024"),
    ("ibeam", "热轧工字钢", "Hot-rolled I-beams", "GB/T 706—2016"),
    ("channel", "热轧槽钢", "Hot-rolled channels", "GB/T 706—2016"),
    ("angle_eq", "等边角钢", "Equal-leg angles", "GB/T 706—2016"),
    ("angle_uneq", "不等边角钢", "Unequal-leg angles", "GB/T 706—2016"),
    ("cshape", "冷弯卷边槽钢 C型钢", "Cold-formed lipped C-channels", "GB/T 2978—2013"),
    ("zshape", "冷弯卷边Z型钢", "Cold-formed lipped Z-purlins", "GB/T 2978—2013"),
    ("hw_weld", "高频焊接薄壁H型钢", "HFW thin-wall H-sections", "JG/T 137—2007"),
    ("tube_seamless", "结构用无缝钢管", "Seamless steel tubes", "GB/T 8162—2018"),
    ("tube_weld", "焊接及镀锌钢管", "Welded & galvanized steel tubes", "GB/T 3091—2015"),
    ("shs", "冷弯方形空心型钢", "Cold-formed square hollow sections", "GB/T 6728—2017"),
    ("rhs", "冷弯矩形空心型钢", "Cold-formed rectangular hollow sections", "GB/T 6728—2017"),
    ("bar_round", "热轧圆钢", "Hot-rolled round bars", "GB/T 702—2017"),
    ("bar_square", "热轧方钢", "Hot-rolled square bars", "GB/T 702—2017"),
    ("bar_flat", "热轧扁钢", "Hot-rolled flat bars", "GB/T 702—2017"),
    ("bar_hex", "热轧六角钢", "Hot-rolled hexagonal bars", "GB/T 702—2017"),
    ("bar_oct", "热轧八角钢", "Hot-rolled octagonal bars", "GB/T 702—2017"),
    ("plate", "热轧钢板", "Hot-rolled steel plates", "GB/T 709—2019"),
    ("plate_checker", "花纹钢板", "Chequered steel plates", "GB/T 3277—2013"),
    ("rebar", "热轧带肋钢筋", "Ribbed steel bars for reinforcement", "GB/T 1499.2—2018"),
    ("rail", "钢轨与轻轨", "Steel rails & light rails", "GB 2585—2021 / GB/T 11264—2012"),
    ("rope", "钢丝绳", "Steel wire ropes", "GB/T 20118—2017"),
    ("u_channel", "矿用U型钢", "Mining U-channel steel", "YB/T 5055—2014"),
]
CAT_MAP = {c[0]: c for c in CATS}
STD_OF = {c[0]: c[3] for c in CATS}


def rnd(v, nd=2):
    if v is None or v == "":
        return ""
    try:
        f = float(v)
    except (TypeError, ValueError):
        return str(v)
    if 0 < abs(f) < 1 and nd == 2:
        nd = 4
    s = ("%%.%df" % nd) % f
    if float(s) == 0:
        return "0"
    return s.rstrip("0").rstrip(".") if "." in s else s


def poly_props(pts):
    """多边形截面几何特性（mm, mm², mm⁴, mm³），与 section-calc.js loopRaw 同源"""
    n = len(pts)
    A = Qx = Qy = Ixo = Iyo = P = 0.0
    for i in range(n):
        x1, y1 = pts[i]
        x2, y2 = pts[(i + 1) % n]
        C = x1 * y2 - x2 * y1
        A += C
        Qx += (y1 + y2) * C
        Qy += (x1 + x2) * C
        Ixo += (y1 * y1 + y1 * y2 + y2 * y2) * C
        Iyo += (x1 * x1 + x1 * x2 + x2 * x2) * C
        P += math.hypot(x2 - x1, y2 - y1)
    A /= 2.0
    Qx /= 6.0
    Qy /= 6.0
    Ixo /= 12.0
    Iyo /= 12.0
    cx, cy = Qy / A, Qx / A
    Ixc = abs(Ixo - A * cy * cy)
    Iyc = abs(Iyo - A * cx * cx)
    return dict(A=A, cx=cx, cy=cy, Ix=Ixc, Iy=Iyc, P=P)


def row_from_poly(cat, model, dims, pts, gunit="kg/m", factor=1.0, src=1):
    q = poly_props(pts)
    A_cm2 = q["A"] / 100.0
    # 对钢板按 1 m² 面积（宽 1000 mm × 厚 t）计算：A=1000*t mm²，g=A*1e-6*ρ=7.85*t kg/m²
    g = q["A"] * 1e-6 * RHO * factor
    ix = math.sqrt(q["Ix"] / q["A"]) / 10.0 if q["A"] else 0
    iy = math.sqrt(q["Iy"] / q["A"]) / 10.0 if q["A"] else 0
    ymax = max(y for _, y in pts)
    ymin = min(y for _, y in pts)
    xmax = max(x for x, _ in pts)
    xmin = min(x for x, _ in pts)
    Wx = q["Ix"] / max(ymax - q["cy"], q["cy"] - ymin, 1e-6) / 1e3
    Wy = q["Iy"] / max(xmax - q["cx"], q["cx"] - xmin, 1e-6) / 1e3
    no_inertia = cat in ("plate", "plate_checker")
    return [cat, model, dims, STD_OF[cat], rnd(A_cm2), rnd(g, 3), gunit,
            "" if no_inertia else rnd(q["Ix"] / 1e4), "" if no_inertia else rnd(q["Iy"] / 1e4),
            "" if no_inertia else rnd(ix), "" if no_inertia else rnd(iy),
            "" if no_inertia else rnd(Wx), "" if no_inertia else rnd(Wy),
            "" if no_inertia else rnd(q["cx"] / 10.0), "" if no_inertia else rnd(q["cy"] / 10.0),
            rnd(q["P"] / 1000.0, 3), src]


def engine_rows(specs):
    """specs: list of dict(type,p,cat,model,dims) -> 批量调用 section-calc.js 引擎"""
    if not specs:
        return []
    fd, inp = tempfile.mkstemp(suffix=".json", dir=HERE)
    fd2, outp = tempfile.mkstemp(suffix=".json", dir=HERE)
    os.close(fd)
    os.close(fd2)
    try:
        with io.open(inp, "w", encoding="utf-8") as f:
            json.dump([{"id": i, "type": s["type"], "p": s["p"]} for i, s in enumerate(specs)], f)
        subprocess.check_call([sys.executable if False else "node", os.path.join(HERE, "export_sec_props.js"), inp, outp],
                              stdout=subprocess.DEVNULL)
        with io.open(outp, encoding="utf-8") as f:
            calc = json.load(f)
    finally:
        os.remove(inp)
        os.remove(outp)
    result = []
    by_id = {c["id"]: c for c in calc}
    for i, s in enumerate(specs):
        c = by_id.get(i)
        if not c:
            continue
        result.append([s["cat"], s["model"], s["dims"], STD_OF[s["cat"]],
                       rnd(c["A"]), rnd(c["g"], 3), "kg/m",
                       rnd(c["Ix"]), rnd(c["Iy"]), rnd(c["ix"]), rnd(c["iy"]),
                       rnd(c["Wx"]), rnd(c["Wy"]), rnd(c["cx"] / 10.0), rnd(c["cy"] / 10.0),
                       rnd(c["P"], 3), 1])
    return result


def std_table_rows():
    """H/HK/T 标准表原值（GB/T 11263—2024）"""
    with io.open(os.path.join(HERE, "steel_data.json"), encoding="utf-8") as f:
        st = json.load(f)
    out = []
    for key, cat in (("h", "hw"), ("hk", "hk"), ("t", "tsec")):
        for r in st[key]["rows"]:
            c = r["cells"]
            is_t = (key == "t")
            cy = "" if is_t else rnd(float(c[0]) / 20.0)
            cx = rnd(float(c[14])) if is_t else rnd(float(c[1]) / 20.0)
            dims = "H%s×B%s×t1%s×t2%s×r%s" % (c[0], c[1], c[2], c[3], c[4])
            out.append([cat, r["model"], dims, STD_OF[cat],
                        c[5], c[6], "kg/m", c[8], c[9], c[10], c[11], c[12], c[13],
                        cx, cy, c[7], 0])
    return out


def build_engine_specs():
    specs = []
    def add(cat, typ, p, model, dims):
        specs.append(dict(cat=cat, type=typ, p=p, model=model, dims=dims))
    # 热轧工字钢 GB/T 706—2016（含 a/b/c 系列）
    i_sizes = [(10,68,4.5,7.6),(12.6,74,5,8.4),(14,80,5.5,9.1),
               (16,88,6,9.9),(18,94,6.5,10.7),(20,100,7,11.4),(22,110,7.5,12.3),
               (24,116,8,13),(25,116,8,13),(27,122,8.5,13.7),(28,122,8.5,13.7),
               (30,126,9,14.4),(32,130,9.5,15),(36,136,10,15.8),(40,142,10.5,16.5),
               (45,150,11.5,18),(50,158,12,20),(56,166,12.5,21),(63,176,13,22)]
    for h_cm, b, tw, tf in i_sizes:
        h = h_cm * 10.0  # 型号以 cm 命名，引擎按 mm
        add("ibeam", "ibeam", dict(h=h, b=b, tw=tw, tf=tf), "I%g" % h_cm, "h%g×b%g×d%g×t%g" % (h,b,tw,tf))
        for suf, db, dtw in (("a", 0, 0), ("b", 2, 2), ("c", 4, 4)):
            if h_cm >= 20:
                add("ibeam", "ibeam", dict(h=h, b=b+db, tw=tw+dtw, tf=tf+dtw/2.0),
                    "I%g%s" % (h_cm, suf), "h%g×b%g×d%g×t%g" % (h,b+db,tw+dtw,tf+dtw/2.0))
    # 热轧槽钢 GB/T 706—2016
    ch_sizes = [("5",37,4.5,7),("6.3",40,4.8,7.5),("8",43,5,8),("10",48,5.3,8.5),
                ("12.6",53,5.5,9),("14a",58,6,9.5),("16a",63,6.5,10),("18a",68,7,10.5),
                ("20a",73,7,11),("22a",77,7,11.5),("25a",78,7,12),("28a",82,7.5,12.5),
                ("32a",88,8,14),("36a",96,9,16),("40a",100,10.5,18)]
    for hs, b, tw, tf in ch_sizes:
        h_cm = float(hs.rstrip("a"))
        h = h_cm * 10.0  # 型号以 cm 命名，引擎按 mm
        base = hs.rstrip("a")
        add("channel", "channel", dict(h=h, b=b, tw=tw, tf=tf), "[%s" % hs,
            "h%g×b%g×d%g×t%g" % (h,b,tw,tf))
        if h_cm >= 14:
            for suf, db, dtw in (("b", 2, 2), ("c", 4, 4)):
                add("channel", "channel", dict(h=h, b=b+db, tw=tw+dtw, tf=tf+dtw/2.0),
                    "[%s%s" % (base, suf), "h%g×b%g×d%g×t%g" % (h,b+db,tw+dtw,tf+dtw/2.0))
    # 等边角钢 GB/T 706—2016
    eq_ang = [(20,3,4),(25,3,4),(30,3,4),(36,3,4,5),(40,3,4,5),(45,3,4,5,6),
              (50,3,4,5,6),(56,3,4,5,8),(63,4,5,6,8,10),(70,4,5,6,7,8),
              (75,5,6,8,10),(80,5,6,7,8,10),(90,6,7,8,10,12),(100,6,7,8,10,12,14,16),
              (110,7,8,10,12,14),(125,8,10,12,14),(140,10,12,14,16),
              (160,10,12,14,16),(180,12,14,16,18),(200,12,14,16,18,20,24),(250,18,20,24)]
    for b in [x[0] for x in eq_ang]:
        for t in eq_ang[[x[0] for x in eq_ang].index(b)][1:]:
            add("angle_eq", "angle", dict(b1=b, b2=b, t=t), "∠%g×%g" % (b,t), "b%g×t%g" % (b,t))
    # 不等边角钢 GB/T 706—2016
    un_eq = [(25,16,3,4),(32,20,3,4),(40,25,3,4),(45,28,3,4),(50,32,3,4),
             (56,36,4,5),(63,40,4,5,7),(70,45,4,5,7),(75,50,5,6,8,10),
             (80,50,5,6,7,8),(90,56,5,6,7,8),(100,63,6,7,8,10),
             (100,80,6,7,8,10),(110,70,6,7,8,10),(125,80,7,8,10,12),
             (140,90,8,10,12,14),(160,100,10,12,14,16),(180,110,10,12,14,16),
             (200,125,12,14,16,18)]
    for B, b, *ts in un_eq:
        for t in ts:
            add("angle_uneq", "angle", dict(b1=B, b2=b, t=t), "∠%g×%g×%g" % (B,b,t), "B%g×b%g×t%g" % (B,b,t))
    # C / Z 型钢 GB/T 2978—2013
    for h in [100,120,140,160,180,200,220,250,300]:
        for b in [40,50,60,70,75,80]:
            for t in [2.0,2.5,3.0]:
                if h >= 250 and b < 60:
                    continue
                add("cshape", "cshape", dict(h=h, b=b, c=20, t=t),
                    "C%g×%g×20×%g" % (h,b,t), "h%g×b%g×c20×t%g" % (h,b,t))
                if (h, b, t) in [(160,60,2.0),(180,70,2.5),(200,70,2.5),(220,75,2.5),(250,80,3.0)]:
                    add("zshape", "zshape", dict(h=h, b=b, c=20, t=t),
                        "Z%g×%g×20×%g" % (h,b,t), "h%g×b%g×c20×t%g" % (h,b,t))
    # 高频焊接薄壁H型钢 JG/T 137—2007
    for h, b, tw, tf in [(150,100,4.5,6),(200,100,4.5,6),(200,150,5.5,8),
                         (250,125,5,7),(250,150,5.5,8),(300,150,5.5,8),
                         (300,200,6,9),(350,175,6,8),(350,200,6.5,9),
                         (400,150,6,8),(400,200,7,10),(450,200,7,10),
                         (500,200,8,11),(550,200,8,12),(600,200,9,12),
                         (600,250,10,14),(700,250,10,16),(800,300,12,18)]:
        add("hw_weld", "h", dict(h=h, b=b, tw=tw, tf=tf), "HW%g×%g×%g×%g" % (h,b,tw,tf),
            "h%g×b%g×tw%g×tf%g" % (h,b,tw,tf))
    # 冷弯方形空心型钢 GB/T 6728—2017
    for B in [20,25,30,40,50,60,70,80,90,100,110,120,140,150,160,180,200,220,250,300]:
        for t in ([1.2,1.5,2.0,2.5,3.0] if B <= 80 else [1.5,2.0,2.5,3.0,4.0,5.0,6.0,8.0]):
            if 2 * t >= B:
                continue
            add("shs", "rect", dict(B=B, H=B, t=t), "□%g×%g×%g" % (B,B,t), "B%g×H%g×t%g" % (B,B,t))
    # 冷弯矩形空心型钢 GB/T 6728—2017
    rh = [(30,20),(40,20),(40,30),(50,25),(50,30),(50,40),(60,30),(60,40),
          (70,40),(80,40),(80,50),(80,60),(90,50),(100,40),(100,50),(100,60),
          (100,80),(120,50),(120,60),(120,80),(120,100),(140,80),(140,100),
          (150,50),(150,75),(150,100),(160,80),(160,100),(180,100),(180,120),
          (200,80),(200,100),(200,120),(200,150),(220,120),(220,140),
          (250,100),(250,150),(250,200),(300,100),(300,150),(300,200),(300,250)]
    for B, H in rh:
        for t in ([1.2,1.5,2.0,2.5,3.0] if min(B,H) <= 50 else [1.5,2.0,2.5,3.0,4.0,5.0,6.0,8.0]):
            if 2 * t >= min(B, H):
                continue
            add("rhs", "rect", dict(B=B, H=H, t=t), "□%g×%g×%g" % (B,H,t), "B%g×H%g×t%g" % (B,H,t))
    return specs


def analytic_rows():
    out = []
    # 圆钢（热轧圆钢 GB/T 702—2017）
    ds = [5.5,6,6.5,7,8,9,10,11,12,13,14,15,16,17,18,19,20,21,22,24,25,26,28,30,
          32,34,36,38,40,42,45,48,50,53,55,56,60,63,65,70,75,80,85,90,95,100,
          105,110,120,130,140,150,160,170,180,190,200,220,250]
    for d in ds:
        pts = [(d / 2.0 * math.cos(2 * math.pi * k / 36.0), d / 2.0 * math.sin(2 * math.pi * k / 36.0))
               for k in range(36)]
        out.append(row_from_poly("bar_round", "φ%g" % d, "d%g" % d, pts))
    # 方钢
    for a in [5,5.5,6,7,8,9,10,11,12,13,14,15,16,17,18,19,20,22,24,25,26,28,30,32,
              34,36,38,40,42,45,48,50,55,60,65,70,75,80,85,90,95,100]:
        pts = [(-a/2,-a/2),(a/2,-a/2),(a/2,a/2),(-a/2,a/2)]
        out.append(row_from_poly("bar_square", "□%g" % a, "a%g" % a, pts))
    # 扁钢
    for b in [12,14,16,18,20,25,30,32,36,40,45,50,56,60,63,65,70,75,80,90,100,110,120,125,140,150,160,180,200]:
        for t in [3,4,5,6,7,8,9,10,12,14,16,18,20]:
            if b / t > 40 or t > b / 2:
                continue
            pts = [(-b/2,-t/2),(b/2,-t/2),(b/2,t/2),(-b/2,t/2)]
            out.append(row_from_poly("bar_flat", "扁%g×%g" % (b,t), "b%g×t%g" % (b,t), pts))
    # 六角钢（对边 S）
    for S in [5.5,6,7,8,9,10,11,12,13,14,15,16,17,18,19,20,21,22,24,25,26,27,28,30,32,34,36,38,40,42,45,48,50,55,60,65,70,75,80,85,90,100]:
        R = S / math.sqrt(3.0)
        pts = [(R * math.cos(math.radians(60 * k)), R * math.sin(math.radians(60 * k))) for k in range(6)]
        out.append(row_from_poly("bar_hex", "六角%g" % S, "S%g" % S, pts))
    # 八角钢（对边 S）
    for S in [8,10,12,14,16,18,20,22,25,28,30,32,36,40,45,50,55,60,65,70]:
        R = S / (2 * math.cos(math.pi / 8.0))
        pts = [(R * math.cos(math.radians(45 * k + 22.5)), R * math.sin(math.radians(45 * k + 22.5))) for k in range(8)]
        out.append(row_from_poly("bar_oct", "八角%g" % S, "S%g" % S, pts))
    # 无缝钢管 GB/T 8162—2018（圆环解析）
    seamless = [(D, t) for D in [32,38,42,45,48,51,57,60,63.5,68,70,76,83,89,95,102,108,114,121,127,133,
                                 140,146,152,159,168,180,194,203,219,245,273,299,325,351,377,402,426,
                                 457,480,508,530,560,610,630]
                for t in [3,3.5,4,4.5,5,5.5,6,6.5,7,8,9,10,11,12,14,16,18,20,22,25,28,30,32,36,40,45]
                if 2 * t < D and t <= (D - 32) / 2.5]
    for D, t in seamless:
        out.append(round_tube("tube_seamless", "φ%g×%g" % (D,t), "D%g×t%g" % (D,t), D, t))
    # 焊接钢管 GB/T 3091—2015
    weld = [(D, t) for D in [21.3,26.9,33.7,42.4,48.3,60.3,76.1,88.9,114.3,139.7,168.3,193.7,219.1,
                             244.5,273,323.9,355.6,406.4,457,508,610]
            for t in [2.0,2.5,2.8,3.0,3.2,3.5,4.0,4.5,5.0,5.5,6.0,6.5,7.0,8.0,9.0,10.0,12.0,14.0,16.0]
            if 2 * t < D]
    for D, t in weld:
        out.append(round_tube("tube_weld", "DN%g(φ%g×%g)" % (D, D, t), "D%g×t%g" % (D,t), D, t))
    # 热轧钢板 GB/T 709—2019（按每平方米）
    for t in [0.5,0.6,0.8,1.0,1.2,1.5,1.8,2.0,2.2,2.5,3.0,3.5,4.0,4.5,5.0,5.5,6.0,6.5,7.0,8.0,
              9.0,10,11,12,13,14,15,16,18,20,22,25,28,30,32,35,36,38,40,42,45,48,50,
              55,60,65,70,75,80,90,100,110,120,130,140,150,160,180,200]:
        pts = [(0,-t/2),(1000,-t/2),(1000,t/2),(0,t/2)]
        out.append(row_from_poly("plate", "δ%g" % t, "1000×%g" % t, pts, gunit="kg/m²"))
    # 花纹钢板 GB/T 3277—2013（菱形/扁豆形基准厚度 + 花纹附加质量）
    for t in [2.5,3.0,3.5,4.0,4.5,5.0,5.5,6.0,7.0,8.0]:
        base = t * 7.85
        add_w = {2.5:1.4,3.0:1.5,3.5:1.6,4.0:1.7,4.5:1.8,5.0:1.9,5.5:2.0,6.0:2.1,7.0:2.2,8.0:2.3}[t]
        out.append(["plate_checker", "花纹δ%g" % t, "1000×%g（含花纹）" % t, STD_OF["plate_checker"],
                    rnd((base + add_w) / 0.785), rnd(base + add_w, 3), "kg/m²",
                    "", "", "", "", "", "", "", "", "", 1])
    # 热轧带肋钢筋 GB/T 1499.2—2018（公称横截面积与公称重量）
    rebar = [(6,28.27,0.222),(8,50.27,0.395),(10,78.54,0.617),(12,113.1,0.888),
             (14,153.9,1.21),(16,201.1,1.58),(18,254.5,2.00),(20,314.2,2.47),
             (22,380.1,2.98),(25,490.9,3.85),(28,615.8,4.83),(32,804.2,6.31),
             (36,1018,7.99),(40,1257,9.87),(50,1964,15.42)]
    for d, a, g in rebar:
        I = math.pi * d ** 4 / 64.0
        W = math.pi * d ** 3 / 32.0
        out.append(["rebar", "HRB400 φ%g" % d, "d%g" % d, STD_OF["rebar"],
                    rnd(a), rnd(g, 3), "kg/m", rnd(I / 1e4), "", rnd(d / 40.0), "",
                    rnd(W / 1e3), "", rnd(d / 20.0), rnd(d / 20.0), rnd(math.pi * d / 1000.0, 3), 0])
    # 钢轨 / 轻轨（标准公称重量）
    rails = [("P43", "43 kg/m 重轨", 44.65, "GB 2585—2021", 57.0),
             ("P50", "50 kg/m 重轨", 51.51, "GB 2585—2021", 66.0),
             ("P60", "60 kg/m 重轨", 77.45, "GB 2585—2021", 81.0),
             ("P75", "75 kg/m 重轨", 95.22, "GB 2585—2021", 92.0),
             ("9kg轻轨", "9 kg/m 轻轨", 11.47, "GB/T 11264—2012", 35.0),
             ("12kg轻轨", "12 kg/m 轻轨", 15.42, "GB/T 11264—2012", 42.0),
             ("15kg轻轨", "15 kg/m 轻轨", 19.27, "GB/T 11264—2012", 48.0),
             ("18kg轻轨", "18 kg/m 轻轨", 23.07, "GB/T 11264—2012", 54.0),
             ("22kg轻轨", "22 kg/m 轻轨", 28.21, "GB/T 11264—2012", 61.0),
             ("24kg轻轨", "24 kg/m 轻轨", 31.23, "GB/T 11264—2012", 63.0),
             ("30kg轻轨", "30 kg/m 轻轨", 39.21, "GB/T 11264—2012", 72.0)]
    for m, d, w, std, h in rails:
        out.append(["rail", m, "轨高≈%g mm" % h, std, rnd(w / 0.785), rnd(w, 3), "kg/m",
                    "", "", "", "", "", "", "", "", "", 0])
    # 钢丝绳 GB/T 20118—2017（6×37+IWR / 6×19+FC 常用公称直径与近似百米重量）
    ropes = [(6.2,14.2),(8.0,23.7),(10.0,36.9),(11.0,44.7),(12.5,57.8),
             (13.0,62.5),(14.0,72.5),(15.5,88.8),(16.0,94.6),(17.5,113),
             (18.0,120),(20.0,148),(21.5,171),(22.0,179),(24.0,213),
             (26.0,250),(28.0,290),(30.0,333),(32.0,379),(34.0,428),(36.0,480)]
    for d, w100 in ropes:
        out.append(["rope", "6×37+FC φ%g" % d, "d%g（百米重）" % d, STD_OF["rope"],
                    "", rnd(w100 / 100.0, 3), "kg/m", "", "", "", "", "", "", "", "", "", 0])
    # 矿用U型钢 YB/T 5055—2014
    for m, w in [("U25",25.0),("U29",29.0),("U36",36.0)]:
        out.append(["u_channel", m, "矿用U型钢 %s" % m, STD_OF["u_channel"],
                    rnd(w / 0.785), rnd(w, 3), "kg/m", "", "", "", "", "", "", "", "", "", 0])
    return out


def round_tube(cat, model, dims, D, t):
    d = D - 2 * t
    A = math.pi / 4.0 * (D * D - d * d)
    I = math.pi / 64.0 * (D ** 4 - d ** 4)
    W = 2 * I / D
    i = math.sqrt(I / A)
    g = A * 1e-6 * RHO
    P = math.pi * D / 1000.0 + math.pi * d / 1000.0
    return [cat, model, dims, STD_OF[cat], rnd(A / 100.0), rnd(g, 3), "kg/m",
            rnd(I / 1e4), rnd(I / 1e4), rnd(i / 10.0), rnd(i / 10.0),
            rnd(W / 1e3), rnd(W / 1e3), rnd(D / 20.0), rnd(D / 20.0), rnd(P, 3), 1]


def main():
    rows = std_table_rows()
    specs = build_engine_specs()
    print("标准表行:", len(rows), " 引擎规格:", len(specs))
    rows += engine_rows(specs)
    rows += analytic_rows()
    print("数据库总行:", len(rows))
    cats = [{"k": k, "zh": zh, "en": en, "std": std, "n": sum(1 for r in rows if r[0] == k)}
            for k, zh, en, std in CATS]
    db = {"cats": cats, "rows": rows}
    with io.open(os.path.join(ROOT, "steel-database-data.js"), "w", encoding="utf-8") as f:
        f.write("window.STEEL_DB=" + json.dumps(db, ensure_ascii=False, separators=(",", ":")) + ";\n")
    # 速查子集：8 大类常用规格（每类 12–16 条）
    QUICK = ["bar_round", "bar_square", "bar_flat", "tube_seamless", "tube_weld",
             "shs", "rhs", "angle_eq", "hw"]
    qrows = []
    for k in QUICK:
        sub = [r for r in rows if r[0] == k and r[6] == "kg/m"]
        step = max(1, len(sub) // 16)
        qrows += sub[::step][:16]
    qcats = [dict(c) for c in cats if c["k"] in QUICK]
    with io.open(os.path.join(ROOT, "weight-lookup-data.js"), "w", encoding="utf-8") as f:
        f.write("window.WEIGHT_LOOKUP=" + json.dumps({"cats": qcats, "rows": qrows},
                                                    ensure_ascii=False, separators=(",", ":")) + ";\n")
    print("速查子集:", len(qrows), "行 /", len(qcats), "大类")
    for c in cats:
        print("  %-14s %4d  %s" % (c["k"], c["n"], c["std"]))


if __name__ == "__main__":
    main()
