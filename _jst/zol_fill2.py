"""ZOL 兜底第二轮：多组检索词 + 一致性校验（与在库已知值冲突则拒绝）。"""
import io, json, re, sys, time
sys.path.insert(0, '_jst')
from zol_fill import search, parse, clean

CAT = json.loads(io.open('data/phones.json', encoding='utf-8').read())
BY = {p['name']: p for p in CAT}


def num(s):
    m = re.search(r'(\d+(?:\.\d+)?)', str(s or ''))
    return float(m.group(1)) if m else None


def consistent(name, got):
    """抓到的值不能和在库已有值明显冲突。"""
    p = BY.get(name, {})
    bad = []
    b1, b2 = num(p.get('battery')), num(got.get('battery'))
    if b1 and b2 and abs(b1 - b2) / b1 > 0.08:
        bad.append(f'电池 在库{b1} vs 抓到{b2}')
    w1, w2 = num(p.get('weight')), num(got.get('weight'))
    if w1 and w2 and abs(w1 - w2) / w1 > 0.12:
        bad.append(f'重量 在库{w1} vs 抓到{w2}')
    d1, d2 = num(p.get('display')), num(got.get('scr_size'))
    if d1 and d2 and abs(d1 - d2) / d1 > 0.08:
        bad.append(f'屏尺寸 在库{d1} vs 抓到{d2}')
    return bad


QUERIES = json.loads(io.open('_jst/zol_queries.json', encoding='utf-8').read())


def main():
    res, un = [], []
    for t in QUERIES:
        got, src = None, ''
        for q in t['q']:
            links, _ = search(q)
            time.sleep(0.25)
            for u in links:
                try:
                    g = parse(u)
                except Exception:
                    continue
                key = re.sub(r'[^0-9A-Za-z\u4e00-\u9fa5]', '', t['name'])[:5]
                if key and key not in re.sub(r'[^0-9A-Za-z\u4e00-\u9fa5]', '', g.get('_title', '')):
                    continue
                g['_url'] = u
                got, src = g, q
                break
            if got:
                break
        if not got:
            un.append(t['name'])
            print(f"  x {t['name']:<24} 仍未取到")
            continue
        bad = consistent(t['name'], got)
        flag = ('!! 冲突 ' + '; '.join(bad)) if bad else 'ok'
        res.append({'name': t['name'], 'need': t['need'], 'q': src, 'got': got, 'conflict': bad})
        print(f"  {t['name']:<24} [{flag}] {json.dumps({k: v for k, v in got.items() if not k.startswith('_')}, ensure_ascii=False)[:200]}")
    io.open('_jst/zol_fill2.json', 'w', encoding='utf-8').write(
        json.dumps({'res': res, 'un': un}, ensure_ascii=False, indent=1))
    print(f'\n命中 {len(res)}（其中可用 {sum(1 for r in res if not r["conflict"])}）/ 未取到 {len(un)}')


if __name__ == '__main__':
    main()
