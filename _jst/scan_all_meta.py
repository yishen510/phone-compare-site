"""对 all_models.jsonl 里的每个 pid 抓参数页，产出 all_meta.jsonl（可断点续跑）。

用法：python _jst/scan_all_meta.py <本批条数>
"""
import io, json, os, sys
sys.path.insert(0, 'scripts')
from zol_crawl import get, series_of
from import_zol_params import parse_specs
from concurrent.futures import ThreadPoolExecutor

models = [json.loads(ln) for ln in io.open('_jst/all_models.jsonl', encoding='utf-8')]
OUT = '_jst/all_meta.jsonl'
done = set()
if os.path.exists(OUT):
    for ln in io.open(OUT, encoding='utf-8'):
        try:
            done.add(json.loads(ln)['pid'])
        except Exception:
            pass
todo = [m for m in models if m['pid'] not in done][:int(sys.argv[1])]
print('待抓', len(todo), '已完成', len(done), '总', len(models), flush=True)


def work(c):
    try:
        s = series_of(c['pid'], get)
        if not s:
            return {**c, 'err': 'no-series'}
        h = get(f'https://detail.zol.com.cn/{s}/{c["pid"]}/param.shtml')
        specs = parse_specs(h)
        kv = {k: v for g in specs for k, v in g['items']}
        return {**c, 'series': s,
                '上市': kv.get('上市日期', ''),
                '发布': kv.get('国内发布时间', ''),
                '报价': kv.get('电商报价', ''),
                'cpu': kv.get('CPU型号', '')[:30],
                '电池': kv.get('电池容量', '')[:16],
                '重量': kv.get('重量', '')[:10],
                'os': kv.get('操作系统', '')[:16],
                '项数': sum(len(g['items']) for g in specs)}
    except Exception as e:
        return {**c, 'err': str(e)[:40]}


with ThreadPoolExecutor(max_workers=12) as ex, io.open(OUT, 'a', encoding='utf-8') as f:
    for r in ex.map(work, todo):
        f.write(json.dumps(r, ensure_ascii=False) + '\n')
        f.flush()
print('本批', len(todo), flush=True)
