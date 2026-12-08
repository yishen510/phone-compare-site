"""只读探测：按品牌建池 → 精确匹配 → 打印太平洋参数表原始值（不写回数据）。"""
import io, json, re, sys
sys.path.insert(0, '_jst')
import pc_fill as P

# vivo 在太平洋的品牌 slug 是 bubugao（mobile/vivo/ 是空壳）
P.BRAND_SLUG['vivo'] = 'bubugao'
P.BRAND_SLUG['Redmi'] = 'xiaomi'
P.BRAND_SLUG['HUAWEI'] = 'huawei'
P.BRAND_SLUG['Polestar'] = 'polestar'
P.BRAND_SLUG['Maimang'] = 'maimang'

MAP2 = {
    'CPU': 'chip', '充电': 'charging', '重量': 'weight', '操作系统': 'os',
    '电池容量': 'battery', '运行内存': 'ram', '机身容量': 'rom',
    '屏幕大小': 'scr_size', '屏幕刷新率': 'scr_hz', '屏幕材质': 'scr_mat',
    '屏幕类型': 'scr_type', '屏幕分辨率': 'scr_res', '尺寸': 'size',
}

TARGETS = json.loads(io.open('_jst/targets.json', encoding='utf-8').read())


def grab_all(slug, pid):
    h = P.fetch(f'{P.BASE}{slug}/{pid}_detail.html')
    out = {}
    for th, td in re.findall(r'<th>\s*([^<]{1,20}?)\s*</th>\s*<td>(.*?)</td>', h, re.S):
        k = th.strip()
        if k in MAP2 and MAP2[k] not in out:
            v = re.sub(r'<[^>]+>', '', td)
            v = re.sub(r'点击型号查看完整天梯图', '', v)
            v = re.sub(r'\s+', ' ', v).strip()
            if v:
                out[MAP2[k]] = v
    return out


def main():
    cat = json.loads(io.open('data/phones.json', encoding='utf-8').read())
    by = {p['name']: p for p in cat}
    by_brand = {}
    for t in TARGETS:
        p = by.get(t['name'])
        if not p:
            print('!! 目录里没有', t['name']); continue
        by_brand.setdefault(p['brand'], []).append((p, t))

    res, un = [], []
    for brand, items in sorted(by_brand.items()):
        slug = P.BRAND_SLUG.get(brand)
        if not slug:
            for p, t in items:
                un.append({'name': p['name'], 'reason': f'无 {brand} 品牌页'})
            continue
        pool = P.build_pool(slug)
        idx = {}
        for pid, n in pool.items():
            idx.setdefault(P.norm(n), []).append((pid, n))
        print(f'\n[{brand}] slug={slug} 池 {len(pool)} 台')
        for p, t in items:
            hits = idx.get(P.norm(p['name']), [])
            if len(hits) != 1:
                un.append({'name': p['name'], 'brand': brand,
                           'reason': f'匹配 {len(hits)} 个 {[h[1] for h in hits][:4]}'})
                continue
            pcid, pcname = hits[0]
            try:
                got = grab_all(slug, pcid)
            except Exception as e:
                un.append({'name': p['name'], 'brand': brand, 'reason': f'抓取失败 {e.__class__.__name__}'})
                continue
            res.append({'name': p['name'], 'brand': brand, 'pc_id': pcid,
                        'pc_name': pcname, 'need': t['need'], 'got': got})
            print(f"  {p['name']:<26} -> {pcname:<24} {json.dumps(got, ensure_ascii=False)}")

    io.open('_jst/pc_explore.json', 'w', encoding='utf-8').write(
        json.dumps({'res': res, 'un': un}, ensure_ascii=False, indent=1))
    print(f'\n命中 {len(res)} / 未匹配 {len(un)}')
    for u in un:
        print(f"  x {u['name']:<26} {u['reason'][:90]}")


if __name__ == '__main__':
    main()
