"""ZOL 兜底补参数：搜索 → 参数页 → 解析所需字段（只读，输出待核对清单）。"""
import io, json, re, sys, time, urllib.parse
sys.path.insert(0, '_jst')
import pc_fill as P

WANT = {
    '屏幕尺寸': 'scr_size', '屏幕材质': 'scr_mat', '屏幕刷新率': 'scr_hz',
    '重量': 'weight', '操作系统': 'os', '出厂系统内核': 'os_kernel',
    '电池容量': 'battery', '有线充电': 'chg_w', '无线充电': 'chg_wl',
    'CPU型号': 'chip', '运行内存': 'ram', '机身内存': 'rom',
}


def search(kw):
    h = P.fetch('https://search.zol.com.cn/s/all.php?kword=' + urllib.parse.quote(kw), enc='gb18030')
    links = re.findall(r'href="(//detail\.zol\.com\.cn/\d+/\d+/param\.shtml)"', h)
    if not links:
        pairs = re.findall(r'detail\.zol\.com\.cn/(\d+)/(\d+)/', h)
        links = [f'//detail.zol.com.cn/{a}/{b}/param.shtml' for a, b in dict.fromkeys(pairs)]
    names = re.findall(r'title="([^"]{4,60})"', h)[:8]
    return list(dict.fromkeys('https:' + x for x in links))[:4], names


def clean(v):
    v = re.sub(r'<[^>]+>', ' ', v)
    v = re.sub(r'&#?\w+;', '', v)
    v = re.sub(r'\s+', ' ', v).strip()
    return v


def parse(url):
    h = P.fetch(url, enc='gb18030')
    out = {}
    for a, b in re.findall(r'<th[^>]*>\s*(?:<span[^>]*>)?([^<>]{2,12}?)(?:</span>)?\s*</th>\s*<td[^>]*>(.*?)</td>', h, re.S):
        k = a.strip()
        if k in WANT and WANT[k] not in out:
            v = clean(b)
            if v and v not in ('—', '-', '其他'):
                out[WANT[k]] = v[:60]
    title = re.findall(r'<title>(.*?)</title>', h, re.S)
    out['_title'] = clean(title[0])[:60] if title else ''
    return out


def main():
    tg = json.loads(io.open('_jst/zol_targets.json', encoding='utf-8').read())
    res, un = [], []
    for t in tg:
        links, names = search(t['name'])
        time.sleep(0.3)
        got = None
        for u in links:
            try:
                g = parse(u)
            except Exception:
                continue
            # 标题里必须出现机型关键词，避免张冠李戴
            key = re.sub(r'[^0-9A-Za-z\u4e00-\u9fa5]', '', t['name'])
            if key[:4] and key[:4] not in re.sub(r'[^0-9A-Za-z\u4e00-\u9fa5]', '', g.get('_title', '')):
                continue
            g['_url'] = u
            got = g
            break
        if not got:
            un.append({'name': t['name'], 'reason': f'搜索 {len(links)} 条未取到合格参数页'})
            print(f"  x {t['name']:<24} 未取到 (links={len(links)}) {names[:3]}")
            continue
        res.append({'name': t['name'], 'need': t['need'], 'got': got})
        print(f"  {t['name']:<24} {json.dumps({k: v for k, v in got.items() if not k.startswith('_')}, ensure_ascii=False)[:220]}")
    io.open('_jst/zol_fill.json', 'w', encoding='utf-8').write(
        json.dumps({'res': res, 'un': un}, ensure_ascii=False, indent=1))
    print(f'\n命中 {len(res)} / 未取到 {len(un)}')


if __name__ == '__main__':
    main()
