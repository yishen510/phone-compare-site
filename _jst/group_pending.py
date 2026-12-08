"""把 all_meta.jsonl（SKU 级）聚合成机型级，筛出「全部 SKU 均无报价」的机型。

输出：_jst/pending_models.json（供人工核对）与可直接喂给 add_midrange_batch 的行。
"""
import io, json, re
from collections import defaultdict

BRANDS = [
    ("Redmi（红米）", "红米"), ("Redmi", "红米"), ("小米", "小米"), ("华为", "华为"),
    ("HUAWEI", "华为"), ("荣耀", "荣耀"), ("三星", "三星"), ("Samsung（三星）", "三星"),
    ("努比亚", "努比亚"), ("红魔", "努比亚"),
    ("魅族", "魅族"), ("一加", "一加"), ("真我", "真我"), ("realme", "真我"),
    ("iQOO", "iQOO"), ("vivo", "vivo"), ("OPPO", "OPPO"), ("苹果", "苹果"),
    ("Moto", "Moto"), ("motorola", "Moto"), ("WIKO", "WIKO"), ("亮见", "亮见"),
    ("酷派", "酷派"), ("中兴", "中兴"), ("联想", "联想"), ("诺基亚", "诺基亚"),
    ("索尼", "索尼"), ("谷歌", "谷歌"), ("华硕", "华硕"), ("金立", "金立"),
    ("ROG", "华硕"), ("Zenfone", "华硕"), ("蔚来", "蔚来"),
    ("麦芒", "麦芒"), ("Polestar", "Polestar"),
]

# ZOL 商品名里常把卖点直接拼在型号后面，需要剔掉的尾巴
TAIL_NOISE = ("狂暴双芯", "双芯", "昆仑品质", "臻彩", "超感屏", "超长待机")
# 「novaFlip6.88mm轻薄可靠」这类型号与卖点粘连的，用定向替换处理
GLUED = [("novaFlip6.88mm轻薄可靠", "nova Flip")]
# 这些前缀必须留在机型名里（ROG 是产品线名，剥掉就成「游戏手机9」了）
KEEP_PREFIX = {"ROG"}


def split_brand(raw: str):
    for pref, brand in BRANDS:
        if raw.startswith(pref):
            rest = raw[len(pref):].strip()
            if pref in KEEP_PREFIX:
                rest = pref + " " + rest
            for cn, rep in GLUED:
                if rest.startswith(cn):
                    rest = rep + rest[len(cn):]
            return brand, rest
    return None, raw


def split_model(rest: str):
    """拆出 (机型名, 容量串)。ZOL 标题写法很杂，按四种模式依次试。"""
    rest = rest.replace("\n", " ").replace("\r", " ").strip()
    # ① 括号里是容量：K90（12GB/256GB）卖点…
    m = re.match(r"^(.+?)[（(]\s*(\d+\s*(?:GB|TB)[^）)]*)[）)]\s*(.*)$", rest, re.S)
    if m:
        return m.group(1).strip(), m.group(2).strip()
    # ② 空格分隔、容量后或结束或接卖点：Galaxy Z Flip6 12GB+512GB
    m = re.match(r"^(.+?)\s+(\d+\s*(?:GB|TB)(?:\s*\+\s*\d+\s*(?:GB|TB))?)(?:\s+.*|$)", rest, re.S)
    if m:
        return m.group(1).strip(), m.group(2).strip()
    # ③ 容量紧跟型号、后面直接接中文/字母/斜杠：红魔10S Pro+ 16GB+512GB骁龙…
    m = re.match(r"^(.+?)\s*(\d+\s*(?:GB|TB)(?:\s*[+/]\s*\d+\s*(?:GB|TB))?)"
                 r"(?=[\u4e00-\u9fa5A-Za-z/])", rest, re.S)
    if m:
        return m.group(1).strip(), m.group(2).strip()
    # ④ 没有容量：机型名到第一个逗号/卖点词为止
    head = re.split(r"[，,]", rest)[0].strip()
    for t in TAIL_NOISE:
        if head.endswith(t) and len(head) > len(t) + 2:
            head = head[: -len(t)].strip()
    return head, ""


def norm_cap(cap: str) -> str:
    """只保留标准 RAM+ROM 组合，去掉「+定制色」「+艺术」这类版本尾巴。"""
    c = cap.replace("/", "+").replace(" ", "").replace("×", "+")
    c = re.sub(r"(\d)T(?![a-zA-Z])", r"\1TB", c)          # 24GB+1T -> 24GB+1TB
    m = re.match(r"^(\d+(?:GB|TB))\+(\d+(?:GB|TB))", c)
    if m:
        return f"{m.group(1)}+{m.group(2)}"
    m = re.match(r"^(\d+(?:GB|TB))$", c)
    if m and m.group(1).endswith("GB") and int(m.group(1)[:-2]) <= 24:
        return ""      # 单写 512GB 这种当不了 RAM+ROM 组合，但 nova 16 SE 例外见下
    if m:
        return m.group(1)
    return ""


def main():
    rows = [json.loads(l) for l in io.open("_jst/all_meta.jsonl", encoding="utf-8")]
    groups = defaultdict(list)
    for r in rows:
        if r.get("err"):
            continue
        brand, rest = split_brand(r["raw"])
        if not brand:
            brand = "?"
        model, cap = split_model(rest)
        key = (brand, model.lower())
        groups[key].append({
            "model_raw": model,
            "pid": r["pid"], "series": r.get("series"), "cap": norm_cap(cap),
            "quote": r.get("报价"),  # None=字段缺失，""=字段存在但无报价
            "date": (r.get("上市") or r.get("发布") or "").strip(),
        })

    out = []
    for (brand, model), skus in groups.items():
        quotes = [s["quote"] for s in skus]
        # ￥9 / ￥99 这类是「预约占位价」，不算真实报价
        has_price = any(re.search(r"\d{3,}", q or "") for q in quotes)
        # 至少有一个 SKU 明确「有报价字段且为空」才算真·无价
        has_empty = any(q == "" for q in quotes)
        missing = all(q is None for q in quotes)
        dates = sorted({s["date"] for s in skus if s["date"]})
        # 年份：兼容 2026年08月18日 / 2026-09-24 / 2025年> / 2026年5月29日
        years = set()
        for d in dates:
            m = re.search(r"(20\d{2})", d)
            if m:
                years.add(int(m.group(1)))
        out.append({
            "brand": brand, "model": skus[0].get("model_raw") or model,
            "has_price": has_price,
            "skus": list(dict.fromkeys(s["cap"] for s in skus if s["cap"])),
            "pids": [s["pid"] for s in skus],
            "series": skus[0]["series"], "date": dates[0] if dates else "",
            "year": max(years) if years else None,
            "quotes": sorted(set(q for q in quotes if q))[:4],
            "empty_quote": has_empty, "missing_quote": missing,
        })
    json.dump(out, io.open("_jst/all_models_grouped.json", "w", encoding="utf-8"),
              ensure_ascii=False, indent=1)

    # 站内已有：站内 name 常带品牌前缀（HUAWEI Mate 70），ZOL 的 model 不带，两边都要剥
    cat = json.load(io.open("data/phones.json", encoding="utf-8"))
    BRAND_PREF = re.compile(
        r"^(HUAWEI|Xiaomi|REDMI|Redmi|OPPO|vivo|iQOO|realme|MEIZU|OnePlus|Samsung|nubia"
        r"|荣耀|华为|小米|红米|三星|努比亚|魅族|一加|真我|苹果|Moto|WIKO)\s*", re.I)

    def bare(x: str) -> str:
        # 站内有「华为HUAWEI Pura 70 Pro+」这种双前缀写法，要循环剥干净
        for _ in range(3):
            y = BRAND_PREF.sub("", x)
            if y == x:
                break
            x = y
        return re.sub(r"[\s\-]+", "", x).lower()

    have = set()
    for p in cat:
        have.add(bare(p["name"]))
        have.add(bare(p["brand"] + " " + p["name"]))

    pend = [o for o in out if not o["has_price"] and o["empty_quote"]]
    pend_recent = [o for o in pend if o["year"] and o["year"] >= 2024]
    new = []
    for o in pend_recent:
        k = bare(o["model"])
        if k in have:
            continue
        new.append(o)
    json.dump(new, io.open("_jst/pending_models.json", "w", encoding="utf-8"),
              ensure_ascii=False, indent=1)
    print("SKU", len(rows), "机型", len(out), "全无价", len(pend),
          "其中≥2024年", len(pend_recent), "站内没有", len(new))
    for o in new:
        print(f'  {o["year"]} {o["brand"]:<6} {o["model"]:<26} sku={len(o["skus"])} {o["date"]}')


if __name__ == "__main__":
    main()
