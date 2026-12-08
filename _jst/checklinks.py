"""抽样检测来源链接可达性：区分 404（真失效）/ 403（反爬但有效）/ 超时。"""
import json, io, ssl, sys, random, urllib.request, urllib.error
from urllib.parse import urlparse
from concurrent.futures import ThreadPoolExecutor
from collections import Counter, defaultdict

c = json.load(io.open('data/phones.json', encoding='utf-8'))
urls = {}
for p in c:
    for f in ('source', 'priceSource', 'announcementSource', 'specSource'):
        u = p.get(f)
        if u and str(u).startswith('http'):
            urls.setdefault(u, []).append(p['name'])

zol = [u for u in urls if 'zol.com.cn' in u]
other = [u for u in urls if 'zol.com.cn' not in u]
random.seed(42)
sample = random.sample(zol, min(24, len(zol))) + other
print(f'ZOL {len(zol)} 条抽 24，非 ZOL {len(other)} 条全测，共 {len(sample)}')

ctx = ssl.create_default_context()
ctx.check_hostname = False
ctx.verify_mode = ssl.CERT_NONE
UA = {'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 Chrome/126 Safari/537.36'}

def probe(u):
    req = urllib.request.Request(u, headers=UA, method='GET')
    try:
        with urllib.request.urlopen(req, timeout=12, context=ctx) as r:
            return u, r.status, ''
    except urllib.error.HTTPError as e:
        return u, e.code, str(e.reason)[:40]
    except Exception as e:
        return u, 0, type(e).__name__

res = []
with ThreadPoolExecutor(max_workers=10) as ex:
    for u, code, err in ex.map(probe, sample):
        res.append((u, code, err))

bad = [x for x in res if x[1] in (404, 410, 0) or (x[1] >= 400 and x[1] not in (403, 429, 999))]
print('\n状态分布', Counter(x[1] for x in res).most_common())
print(f'\n可疑失效 {len(bad)} 条：')
for u, code, err in bad[:30]:
    names = urls[u][:2]
    print(f'  [{code}] {err:<18} {u[:96]}  ← {names}')
json.dump([{'url': u, 'code': code, 'err': err, 'models': urls[u][:3]} for u, code, err in bad],
          io.open('_jst/deadlinks.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
