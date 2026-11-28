# -*- coding: utf-8 -*-
"""百度统计真实流量取数 → 生成 traffic-real.json 供网站弹窗读取。

凭据只从环境变量 / 本地 .env 读取，绝不写入前端代码或提交到仓库：
  BAIDU_TONGJI_TOKEN   API access_token（百度账号开放平台授权得到）
  BAIDU_TONGJI_USER    百度商业账号用户名（仅商业账号需要，普通百度账号留空）
  BAIDU_TONGJI_SITE_ID 站点 ID

用法：
  python tools/fetch_baidu_traffic.py [天数，默认5]

输出：站点根目录 traffic-real.json（结构见 README/弹窗脚本）
"""
import os, sys, json, io, datetime, urllib.request, urllib.parse

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def load_env():
    """读本地 .env（KEY=VALUE，# 注释），不覆盖已有环境变量"""
    env = {}
    p = os.path.join(ROOT, '.env')
    if os.path.isfile(p):
        with io.open(p, encoding='utf-8') as f:
            for line in f:
                line = line.strip()
                if not line or line.startswith('#') or '=' not in line:
                    continue
                k, v = line.split('=', 1)
                env.setdefault(k.strip(), v.strip().strip('"').strip("'"))
    return env


def get_cred(key):
    env = load_env()
    return os.environ.get(key) or env.get(key) or ''


SITE_ID = get_cred('BAIDU_TONGJI_SITE_ID')
TOKEN = get_cred('BAIDU_TONGJI_TOKEN')
USER = get_cred('BAIDU_TONGJI_USER')  # 商业账号才需要

API_PLAIN = 'https://openapi.baidu.com/rest/2.0/tongji/report/getData'
API_BIZ = 'https://api.baidu.com/json/tongji/v1/ReportService/getData'


def fetch_plain(params):
    q = urllib.parse.urlencode(params)
    req = urllib.request.Request(API_PLAIN + '?' + q, headers={'User-Agent': 'engcalculator-traffic/1.0'})
    with urllib.request.urlopen(req, timeout=30) as r:
        d = json.loads(r.read().decode('utf-8'))
    if 'error' in d:
        raise RuntimeError('百度统计 API 错误: %s' % d['error'].get('msg', d['error']))
    return d.get('result') or d.get('data') or d


def fetch_biz(body):
    payload = json.dumps({
        'header': {'userName': USER, 'accessToken': TOKEN},
        'body': body,
    }).encode('utf-8')
    req = urllib.request.Request(API_BIZ, data=payload,
                                 headers={'Content-Type': 'application/json', 'User-Agent': 'engcalculator-traffic/1.0'})
    with urllib.request.urlopen(req, timeout=30) as r:
        d = json.loads(r.read().decode('utf-8'))
    hd = d.get('header', {})
    if hd.get('status') != 0:
        raise RuntimeError('百度统计 API 错误: %s' % hd.get('desc', hd))
    data = (d.get('body') or {}).get('data') or []
    return data[0].get('result') if data else None


def fetch(method, metrics, start, end, **extra):
    base = dict(site_id=SITE_ID, method=method, start_date=start, end_date=end,
                metrics=metrics, max_results=0)
    base.update(extra)
    if USER:
        return fetch_biz(base)
    base['access_token'] = TOKEN
    return fetch_plain(base)


def parse_items(result, fields):
    """百度返回 items 四段结构：维度 / 指标 / 对比 / 变化率"""
    items = (result or {}).get('items') or []
    dims = items[0] if len(items) > 0 else []
    vals = items[1] if len(items) > 1 else []
    out = []
    for i, v in enumerate(vals):
        if not isinstance(v, list) or not v:
            continue
        dim = dims[i][0] if i < len(dims) and dims[i] else {}
        name = (dim.get('name') if isinstance(dim, dict) else str(dim)) or ''
        row = dict(name=name)
        for j, f in enumerate(fields):
            if j < len(v):
                row[f] = v[j]
        out.append(row)
    return out


def main():
    days = int(sys.argv[1]) if len(sys.argv) > 1 else 5
    if not SITE_ID or not TOKEN:
        print('缺少凭据：请在 .env 或环境变量设置 BAIDU_TONGJI_SITE_ID / BAIDU_TONGJI_TOKEN')
        print('（百度商业账号还需 BAIDU_TONGJI_USER）')
        sys.exit(2)

    end = datetime.date.today()
    start = end - datetime.timedelta(days=days - 1)
    s, e = start.strftime('%Y%m%d'), end.strftime('%Y%m%d')

    trend = fetch('trend/time/a', 'pv_count,visitor_count,ip_count,bounce_ratio', s, e, gran='day')
    source = fetch('source/all/a', 'pv_count,visitor_count', s, e)
    pages = fetch('visit/toppage/a', 'pv_count,visitor_count', s, e)

    tf = trend.get('fields', []) if trend else []
    sf = source.get('fields', []) if source else []
    pf = pages.get('fields', []) if pages else []

    # 趋势：按天
    daily = []
    if trend and len(trend.get('items') or []) >= 2:
        dims, vals = trend['items'][0], trend['items'][1]
        times = trend.get('timeSpan') or []
        for i, v in enumerate(vals):
            if not isinstance(v, list) or not v:
                continue
            row = {'date': times[i] if i < len(times) else ''}
            for j, f in enumerate(tf):
                row[f] = v[j] if j < len(v) else 0
            daily.append(row)

    total = trend.get('sum') if trend else []
    total_pv = total[0][0] if total and total[0] else 0
    total_uv = total[0][1] if total and len(total[0]) > 1 else 0

    out = {
        'provider': 'baidu-tongji',
        'site_id': SITE_ID,
        'start_date': s,
        'end_date': e,
        'generated_at': datetime.datetime.now().isoformat(timespec='seconds'),
        'total': {'pv': total_pv, 'uv': total_uv},
        'daily': daily,
        'sources': parse_items(source, sf),
        'pages': parse_items(pages, pf),
    }
    p = os.path.join(ROOT, 'traffic-real.json')
    with io.open(p, 'w', encoding='utf-8') as f:
        json.dump(out, f, ensure_ascii=False, indent=2)
    print('已生成 %s：PV %s / UV %s / 天数 %d / 来源 %d / 页面 %d'
          % (p, total_pv, total_uv, len(daily), len(out['sources']), len(out['pages'])))


if __name__ == '__main__':
    main()
