# -*- coding: utf-8 -*-
"""部署完成后通知 IndexNow。默认只打印请求，不访问生产接口。

密钥文件必须已随站点发布到 https://engcalculator.work/<key>.txt，
且文件内容与文件名（不含 .txt）完全一致。本脚本不会在导入时发请求。

用法（在仓库根目录）：
  python tools/notify_indexnow.py              # 干跑，打印将提交的 URL
  python tools/notify_indexnow.py --send       # 向 https://api.indexnow.org/indexnow 提交
"""
import io, json, os, sys, xml.etree.ElementTree as ET

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
HOST = "engcalculator.work"
ENDPOINT = "https://api.indexnow.org/indexnow"
NS = {"sm": "http://www.sitemaps.org/schemas/sitemap/0.9"}


def find_key():
    for name in os.listdir(ROOT):
        if not name.endswith(".txt"):
            continue
        stem = name[:-4]
        if len(stem) < 8 or len(stem) > 128:
            continue
        if any(c not in "abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789-" for c in stem):
            continue
        path = os.path.join(ROOT, name)
        with io.open(path, encoding="utf-8") as f:
            body = f.read().strip()
        if body == stem:
            return stem, path
    raise SystemExit("仓库根目录没有找到 IndexNow 密钥文件（<key>.txt，内容等于 key）")


def urls_from_sitemap():
    tree = ET.parse(os.path.join(ROOT, "sitemap.xml"))
    locs = [el.text.strip() for el in tree.findall(".//sm:loc", NS) if el.text]
    bad = [u for u in locs if HOST not in u or "?lang=" in u]
    if bad:
        raise SystemExit("sitemap 含非本站或 ?lang= 地址: " + ", ".join(bad[:5]))
    return locs


def main(argv):
    send = "--send" in argv
    key, key_path = find_key()
    locs = urls_from_sitemap()
    payload = {
        "host": HOST,
        "key": key,
        "keyLocation": "https://%s/%s.txt" % (HOST, key),
        "urlList": locs,
    }
    print("key file:", os.path.basename(key_path))
    print("url count:", len(locs))
    print(json.dumps(payload, ensure_ascii=False, indent=2))
    if not send:
        print("\n干跑结束。部署上线并确认密钥文件可访问后，再执行：")
        print("  python tools/notify_indexnow.py --send")
        return 0
    try:
        import urllib.request
        data = json.dumps(payload).encode("utf-8")
        req = urllib.request.Request(
            ENDPOINT, data=data,
            headers={"Content-Type": "application/json; charset=utf-8"})
        with urllib.request.urlopen(req, timeout=30) as resp:
            print("status:", resp.status)
            print(resp.read().decode("utf-8", "replace")[:500])
    except Exception as exc:
        print("IndexNow 请求失败:", exc)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
