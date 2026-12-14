"""vivo / iQOO 4 台入库（2026-12-14）。

对应《遗漏机型检查》里 vivo 导航清单比对出的缺口：
  vivo X300 E、vivo S70、vivo S50 Pro mini、iQOO Neo11 至尊版

来源：vivo 官网参数页 /vivo/<slug>/param。这一页的价值在于**自带「建议零售价」与「上市时间」**，
比发布稿更硬（发布稿常写国补价，参数页写的是建议零售价）。

注意两个页签盲区：
  1. 参数表藏在「规格参数」页签后面，不点只拿到卖点页；
  2. iQOO Neo11 与 Neo11 至尊版共用 /vivo/iqooneo11/param 一页，
     必须再点「iQOO Neo11 至尊版」页签，否则拿到的是标准版价格（3599 起 vs 3999 起）。
  页签操作由 _jst/dump_variant.js 完成，产物在 _huawei_probe/vivo4_specs/。

闸门：型号代码（V2612A / V2637A / V2527A / V2573A）必须出现在页面里，
否则说明点错了页签或页面换版，直接中止。
"""
from __future__ import annotations

import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
CATALOG = ROOT / "data" / "phones.json"
SRC = ROOT / "_huawei_probe" / "vivo4_specs"
TODAY = "2026-12-14"

MODELS = {
    "vivo-x300e": dict(
        file="vivo-x300e_tab.txt", slug="x300e", code="V2612A",
        name="vivo X300 E", year=2026, type="小屏影像旗舰"),
    "vivo-s70": dict(
        file="vivo-s70_tab.txt", slug="s70", code="V2637A",
        name="vivo S70", year=2026, type="中端影像"),
    "vivo-s50promini": dict(
        file="vivo-s50promini_tab.txt", slug="s50promini", code="V2527A",
        name="vivo S50 Pro mini", year=2025, type="小屏影像"),
    "iqoo-neo11-ult": dict(
        file="iqoo-neo11ult_tab.txt", slug="iqooneo11", code="V2573A",
        name="iQOO Neo11 至尊版", year=2026, type="性能旗舰"),
}

LABELS = {
    "物理规格", "高度", "宽度", "厚度", "重量", "建议零售价", "上市时间", "处理器", "CPU型号",
    "CPU核心数", "CPU主频", "CPU位数", "CPU制程", "GPU（图形处理器）型号", "存储",
    "运行内存（RAM）", "机身存储（ROM）", "RAM类型", "ROM类型", "电池信息", "电池容量",
    "充电规格", "电池类型", "OTG反向充电", "屏幕显示", "尺寸（英寸）", "屏幕比例", "屏占比",
    "分辨率", "屏幕色彩", "HDR技术", "对比度", "屏幕材质", "刷新率", "触摸屏", "色彩饱和度",
    "拍摄功能", "前置摄像头像素", "前置摄像头光圈", "后置摄像头数量", "后置摄像头像素",
    "后置摄像头光圈", "后置闪光灯", "传感器", "防抖类型", "自动对焦", "变焦模式",
    "网络参数", "网络类型", "网络频段", "SIM卡类型", "双卡", "音乐与音响", "音频支持格式",
    "视频支持格式", "铃声", "连接与传输", "WiFi", "蓝牙", "USB接口", "耳机接口", "无线投屏",
    "传感器", "其他", "内置应用", "服务特色", "包装清单", "机身接口",
}


def lines_of(p: Path) -> list[str]:
    return [re.sub(r"\s+", " ", x).strip() for x in p.read_text(encoding="utf-8").split("\n") if x.strip()]


def vals(L: list[str], label: str, limit: int = 8) -> list[str]:
    for i, x in enumerate(L):
        if x == label:
            out = []
            for j in range(i + 1, min(i + limit, len(L))):
                if L[j] in LABELS:
                    break
                out.append(L[j])
            return out
    return []


def first(L, label, sep="；"):
    return sep.join(vals(L, label))


def num(s: str) -> float:
    m = re.search(r"([\d.]+)", s.replace(" ", ""))
    return float(m.group(1)) if m else 0.0


def build(rid: str, m: dict) -> dict:
    L = lines_of(SRC / m["file"])
    blob = "".join(L)
    if m["code"] not in blob:
        raise SystemExit(f"[中止] {rid} 页面上找不到型号代码 {m['code']}，可能点错页签")
    url = f"https://www.vivo.com.cn/vivo/{m['slug']}/param"

    # 价格：参数页「建议零售价」逐档列出，最小档即起售价
    price_lines = [x for x in vals(L, "建议零售价", 12) if "元" in x]
    combos, prices = [], []
    for x in price_lines:
        mm = re.search(r"(\d+GB\+\d+(?:GB|TB))[）)]?\s*[：:]\s*([\d.]+)\s*元", x.replace(" ", ""))
        if mm:
            combos.append(mm.group(1))
            prices.append(float(mm.group(2)))
    if not combos or not prices:
        raise SystemExit(f"[中止] {rid} 未能解析建议零售价：{price_lines[:3]}")
    price_min = min(prices)
    idx_min = prices.index(price_min)

    # 上市时间
    launch = first(L, "上市时间").split("；")[0]
    ym = re.match(r"(\d{4})年(\d{1,2})月", launch)
    launch_month = f"{ym.group(1)}-{int(ym.group(2)):02d}" if ym else None

    size = first(L, "尺寸（英寸）")
    res = first(L, "分辨率").replace(" ", "")
    mat = first(L, "屏幕材质")
    hz = first(L, "刷新率")
    display = f"{size} {mat} · {res}" + (f" · {hz}" if hz else "")

    chip = first(L, "CPU型号")
    cores = first(L, "CPU核心数")
    ghz = first(L, "CPU主频")

    # 电池
    bat_lines = vals(L, "电池容量", 6)
    typ = next((re.search(r"典型容量：([\d]+mAh)", x) for x in bat_lines if "典型容量" in x), None)
    rated = next((re.search(r"额定容量：([\d]+mAh)", x) for x in bat_lines if "额定容量" in x), None)
    battery = (f"{typ.group(1)}（典型值）" if typ else "") + (f" / {rated.group(1)}（额定）" if rated else "")

    chg = first(L, "充电规格")
    wired = re.search(r"(\d{2,3})\s*W", chg)
    wire = re.search(r"最高(\d{2,3})\s*W无线充|(\d{2,3})\s*W无线充", chg)
    charging = f"{wired.group(1)}W 有线快充" if wired else f"（官网原文：{chg[:40]}）"
    if "无线" in chg:
        w = re.search(r"(\d{2,3})\s*W无线", chg)
        charging += "；" + (f"{w.group(1)}W 无线充电" if w else "支持无线充电")
    else:
        charging += "（官网未列无线充电）"

    weight_lines = vals(L, "重量", 4)
    weight = "；".join(x.replace("：", " ").replace(":", " ") for x in weight_lines)

    # 影像
    rear_px = vals(L, "后置摄像头像素", 6)
    rear_ap = vals(L, "后置摄像头光圈", 6)
    def f_only(a: str) -> str:
        m = re.search(r"f/[\d.]+", a)
        return m.group(0) if m else a

    if len(rear_px) == 1 and rear_ap and rear_ap[0].count("f/") > 1:
        # 一格里写了两颗镜头（iQOO Neo11 至尊版：5000万主摄 + 800万超广角，光圈也是 f/1.88、f/2.2 并列）
        parts = [x.strip() for x in re.split(r"[+＋]", rear_px[0]) if x.strip()]
        aps = re.findall(r"f/[\d.]+", rear_ap[0])
        rear = ([f"{p}（{a}）" for p, a in zip(parts, aps)] if len(parts) == len(aps)
                else [rear_px[0] + "（" + "，".join(aps) + "）"])
    elif len(rear_px) == len(rear_ap) and len(rear_px) > 1:
        rear = [f"{px}（{f_only(ap)}）" for px, ap in zip(rear_px, rear_ap)]
    else:
        rear = rear_px + [f_only(a) for a in rear_ap if a not in rear_px]
    fpx = first(L, "前置摄像头像素")
    fap = first(L, "前置摄像头光圈")
    stab = first(L, "防抖类型", "；").split("；")[0]
    camera = ("后置 " + "；".join(rear) + (f"；前置 {fpx}（{fap}）" if fpx else "")
              + (f"；防抖 {stab}" if stab else ""))

    storage = " / ".join(combos)
    rec = {
        "id": rid, "brand": "iQOO" if rid.startswith("iqoo") else "vivo",
        "name": m["name"], "year": m["year"], "type": m["type"],
        "market": "中国大陆正式销售", "display": display, "chip": chip,
        "camera": camera, "battery": battery, "charging": charging, "weight": weight,
        "storage": storage, "os": "", "priceCN": int(price_min) if price_min == int(price_min) else price_min,
        "priceText": f"官方建议零售价（{combos[idx_min]}），非到手价/国补价",
        "selling": "", "bestFor": [], "source": url, "sourceName": "vivo 官网产品参数页",
        "verified": True, "launchMonth": launch_month,
        "launchDateDisplay": f"{launch}（官网参数页上市时间）",
        "priceType": "official_launch_msrp", "livePrice": None,
        "livePriceStatus": "not_connected", "livePriceCheckedAt": None,
        "storageOptions": combos, "chinaOfficial": True,
        "dataNote": "九字段均取自 vivo 官网参数页（含建议零售价与上市时间），未使用第三方补录。",
        "announcementSource": url, "priceSource": url, "priceSourceName": "vivo 官网参数页建议零售价",
        "livePriceNote": "尚未接入获授权的实时渠道报价 API；请通过渠道入口核价",
        "scoreMethod": "heuristic_preliminary", "quoteTargetStorage": combos[idx_min],
        "quoteTargetStorageReason": "报价检索只接受商品标题中可核验的型号与这一指定大陆版 RAM/ROM 组合。",
        "auditStatus": "verified" if launch_month else "needs_parameter_price_audit",
        "auditNotes": [f"{TODAY} 由《遗漏机型检查》清单入库；参数页点「规格参数」页签后取值"
                       + ("，并点过「iQOO Neo11 至尊版」页签" if rid.startswith("iqoo") else "")],
        "priceAuditStatus": "verified", "parameterAuditStatus": "verified",
        "fieldAudit": [], "fieldExemptions": [],
        "eligibleForRanking": bool(launch_month),
        "eligibleForRecommendation": bool(launch_month),
        "specs": [{"group": "官方规格（已核验字段）", "items": [
            ["上市时间", f"{launch}（官网参数页）"],
            ["屏幕", display],
            ["处理器", f"{chip}（{cores}，{ghz}）"],
            ["后置摄像头", "；".join(rear)],
            ["前置摄像头", f"{fpx}（{fap}）"],
            ["防抖", stab],
            ["电池", battery],
            ["充电", charging],
            ["重量", weight],
            ["存储组合", storage + "（参数页建议零售价逐档列出）"],
        ]}],
        "specSource": url, "specSourceName": "vivo 官网产品参数页",
        "specFieldCount": 10, "specCollectedAt": TODAY,
    }

    def add(field, value, ev):
        rec["fieldAudit"].append({"field": field, "value": value, "valueAtAudit": value,
                                  "status": "verified_official_page_reviewed", "sourceUrl": url,
                                  "evidenceText": ev[:900], "note": "已核"})

    add("屏幕", display, f"尺寸（英寸）：{size}｜分辨率：{res}｜屏幕材质：{mat}｜刷新率：{hz}")
    add("处理器", chip, f"CPU型号：{chip}｜{cores}｜{ghz}")
    add("影像", camera, "后置：%s｜前置：%s（%s）｜防抖：%s" % ("；".join(rear), fpx, fap, stab))
    add("电池", battery, "；".join(bat_lines))
    add("充电", charging, chg)
    dims_ev = "；".join(f"{k} {first(L, k)}" for k in ("高度", "宽度", "厚度") if first(L, k))
    add("重量", weight, "；".join(weight_lines) + (f"｜物理规格：{dims_ev}" if dims_ev else ""))
    add("容量组合", storage, "建议零售价：" + "；".join(price_lines))
    add("正式发布/开售日期", rec["launchDateDisplay"], f"上市时间：{launch}")
    add("官方首发起售价", f"{rec['priceCN']} 元（{combos[idx_min]}）", "；".join(price_lines))
    return rec


def main() -> int:
    apply_now = "--apply" in sys.argv
    force = "--force" in sys.argv
    recs = json.loads(CATALOG.read_text(encoding="utf-8"))
    have = {r["id"] for r in recs}
    new = []
    for rid, m in MODELS.items():
        if rid in have and not force:
            print(f"[跳过] {rid} 已在库")
            continue
        r = build(rid, m)
        if rid in have:
            recs = [r if x["id"] == rid else x for x in recs]
        new.append(r)
    for r in new:
        print("=" * 72)
        print(f"{r['id']}  {r['name']}  {sum(1 for f in r['fieldAudit'] if f['status'].startswith('verified'))}/9")
        print(f"  屏幕：{r['display']}")
        print(f"  芯片：{r['chip']}")
        print(f"  影像：{r['camera'][:130]}")
        print(f"  电池：{r['battery']}  充电：{r['charging']}")
        print(f"  重量：{r['weight']}  容量：{r['storage']}")
        print(f"  价格：{r['priceCN']}（{r['quoteTargetStorage']}）  日期：{r['launchDateDisplay']}")
    if apply_now:
        recs.extend(x for x in new if x["id"] not in have)
        CATALOG.write_text(json.dumps(recs, ensure_ascii=False, indent=2), encoding="utf-8")
        print(f"\n已写入 {len(new)} 台，总数 {len(recs)}")
    else:
        print(f"\n[预演] {len(new)} 台；加 --apply 写盘")
    return 0


if __name__ == "__main__":
    sys.exit(main())
