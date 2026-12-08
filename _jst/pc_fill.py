"""从太平洋电脑网补齐缺失参数：建池 → 精确匹配 → 抓详情 → 输出待核对清单。

只做精确匹配（归一化后完全相等），不做模糊匹配，避免张冠李戴。
"""
import io, json, re, ssl, sys, urllib.request, urllib.error
from concurrent.futures import ThreadPoolExecutor

ctx = ssl.create_default_context(); ctx.check_hostname = False; ctx.verify_mode = ssl.CERT_NONE
UA = {'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 Chrome/126 Safari/537.36'}
BASE = 'https://product.pconline.com.cn/mobile/'
MAP = {'CPU': 'chip', '充电': 'charging', '重量': 'weight', '操作系统': 'os', '电池容量': 'battery'}
PH = ('', '以官方规格页为准', '待核验', '以在售版本为准')

# 我们的品牌 → 太平洋品牌 slug
BRAND_SLUG = {
    'Samsung': 'samsung', 'Honor': 'honor', 'Motorola': 'motorola', 'MEIZU': 'meizu',
    'ZTE': 'zte', 'OPPO': 'oppo', 'realme': 'realme', 'nubia': 'nubia',
    'Coolpad': 'coolpad', 'WIKO': 'wiko', 'Xiaomi': 'xiaomi', 'Huawei': 'huawei',
    'vivo': 'vivo', 'OnePlus': 'oneplus', 'iQOO': 'iqoo', 'Apple': 'apple',
}
BRAND_WORDS = ('huawei', 'samsung', 'honor', 'xiaomi', 'redmi', 'oppo', 'vivo', 'iqoo',
               'realme', 'meizu', 'nubia', 'zte', 'coolpad', 'wiko', 'motorola', 'moto',
               'oneplus', 'apple', '华为', '三星', '荣耀', '小米', '红米', '中兴', '酷派',
               '魅族', '努比亚', '真我', '一加', '摩托罗拉', '麦芒', 'polestar')


def norm(s: str) -> str:
    x = re.sub(r'[\s\-_·]', '', str(s)).lower()
    for w in BRAND_WORDS:
        x = x.replace(w, '')
    return x


def fetch(url: str, enc='gb18030') -> str:
    r = urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=25, context=ctx)
    raw = r.read()
    try:
        return raw.decode(enc)
    except Exception:
        return raw.decode('utf-8', 'ignore')


def build_pool(slug: str) -> dict:
    pool = {}
    for suffix in ('', 'p2/'):
        try:
            h = fetch(f'{BASE}{slug}/{suffix}')
        except Exception:
            continue
        for i, n in re.findall(rf'href="//product\.pconline\.com\.cn/mobile/{slug}/(\d+)\.html"[^>]*title="([^"]{{2,44}})"', h):
            pool[i] = n
    return pool


def grab(slug: str, pid: str):
    h = fetch(f'{BASE}{slug}/{pid}_detail.html')
    out = {}
    for th, td in re.findall(r'<th>\s*([^<]{1,20}?)\s*</th>\s*<td>(.*?)</td>', h, re.S):
        k = th.strip()
        if k in MAP and MAP[k] not in out:
            v = re.sub(r'<[^>]+>', '', td)
            v = re.sub(r'点击型号查看完整天梯图', '', v)
            v = re.sub(r'\s+', ' ', v).strip()
            if v:
                out[MAP[k]] = v
    return out


def main():
    cat = json.loads(io.open('_jst/../data/phones.json', encoding='utf-8').read())
    targets = []
    for p in cat:
        miss = [f for f in ('chip', 'charging', 'weight', 'battery', 'os')
                if not p.get(f) or str(p.get(f)).strip() in PH]
        if miss:
            targets.append((p['id'], p['name'], p['brand'], miss))
    print(f'待补 {len(targets)} 台')

    by_brand = {}
    for pid, name, brand, miss in targets:
        by_brand.setdefault(brand, []).append((pid, name, miss))

    results, unmatched = [], []
    for brand, items in sorted(by_brand.items()):
        slug = BRAND_SLUG.get(brand)
        if not slug:
            for pid, name, miss in items:
                unmatched.append({'id': pid, 'name': name, 'reason': f'无 {brand} 品牌页'})
            continue
        pool = build_pool(slug)
        idx = {}
        for pid2, n2 in pool.items():
            idx.setdefault(norm(n2), []).append((pid2, n2))
        print(f'  {brand:<10} 池 {len(pool):>3} 台')
        for mid, name, miss in items:
            hits = idx.get(norm(name), [])
            if len(hits) != 1:
                unmatched.append({'id': mid, 'name': name,
                                  'reason': f'匹配到 {len(hits)} 个: {[h[1] for h in hits][:3]}'})
                continue
            pcid, pcname = hits[0]
            try:
                got = grab(slug, pcid)
            except Exception as e:
                unmatched.append({'id': mid, 'name': name, 'reason': f'抓取失败 {type(e).__name__}'})
                continue
            useful = {k: v for k, v in got.items() if k in miss}
            if not useful:
                unmatched.append({'id': mid, 'name': name, 'reason': '页面无对应字段'})
                continue
            results.append({'id': mid, 'name': name, 'pc_id': pcid, 'pc_name': pcname,
                            'need': miss, 'got': useful, 'all': got})

    io.open('_jst/pc_fill.json', 'w', encoding='utf-8').write(
        json.dumps({'results': results, 'unmatched': unmatched}, ensure_ascii=False, indent=1))
    print(f'\n可补 {len(results)} 台，未匹配 {len(unmatched)} 台')
    for r in results:
        print(f"  {r['name']:<26} {json.dumps(r['got'], ensure_ascii=False)[:130]}")
    print('\n未匹配：')
    for u in unmatched:
        print(f"  {u['name']:<26} {u['reason'][:80]}")


if __name__ == '__main__':
    main()
