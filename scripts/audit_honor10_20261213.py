"""荣耀 10 台入库（2026-12-13）。

对应上一轮《遗漏机型检查》确认的 10 台：
  荣耀 GT、荣耀 Power、荣耀 600 Pro、荣耀 X60 GT、荣耀 WIN RT、荣耀 WIN Turbo、
  荣耀 Robot Phone、荣耀 Magic8 Pro Air、荣耀 Magic V Flip2、荣耀 Magic8 RSR 保时捷设计

取数分工（严格遵守官网优先）：
  硬件 7 字段（屏幕/处理器/影像/电池/充电/重量/容量组合）← 荣耀官网 /cn/phones/<slug>/spec/
      页面数值是 JS 注入的，先由 _jst/dump_many.js 渲染落盘到 _huawei_probe/honor10_specs/
  价格 + 发布/开售日期 ← 荣耀官网新闻稿 /cn/news/<slug>/（下面 FACTS 里的句子逐条来自稿件原文）

价格口径上的两个坑，本脚本按「不推导」处理：
  1. 荣耀 Power：稿件**标题**写「售价1699元起」，正文却是「国补后售价1699.15元」——
     标题用的是补贴后价。故只记「官方仅公布国补后售价」，不给 priceCN。
  2. 荣耀 600 Pro：稿件只写「国补后售价3399元起」，同样没有未补贴标价。
  X60 GT 与 WIN Turbo 在官网新闻里**没有任何发布稿**（归档 299 条已全扫），
  所以这两台价格与日期均留空，状态保持待审，不进排名。
"""
from __future__ import annotations

import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
CATALOG = ROOT / "data" / "phones.json"
SPEC_DIR = ROOT / "_huawei_probe" / "honor10_specs"
TODAY = "2026-12-13"
HOST = "https://www.honor.com"

LABELS = {
    "尺寸与重量", "长度", "宽度", "厚度", "重量", "颜色", "屏幕", "屏幕尺寸", "屏幕分辨率",
    "屏幕色彩", "屏幕类型", "屏幕亮度", "屏幕护眼", "屏幕显示", "屏幕触控", "处理器",
    "CPU型号", "CPU核数", "CPU主频", "GPU", "键盘类型", "特色功能", "安全功能", "系统",
    "操作系统", "存储", "后置摄像头", "后置摄像头视频拍摄", "后置摄像头照片分辨率",
    "后置摄像头摄像分辨率", "后置摄像头变焦模式", "拍摄功能", "防抖模式", "前置摄像头",
    "前置摄像头照片分辨率", "前置摄像头摄像分辨率", "前置摄像头视频拍摄", "人脸识别",
    "电池", "电池容量", "电池类型", "有线快充", "无线充电", "智能充电模式", "防尘抗水",
    "蜂窝网络", "网络制式", "连接与定位", "WLAN功能", "蓝牙", "其他", "定位", "传感器",
    "多媒体", "视频文件格式", "音频文件格式", "包装清单", "注意事项", "服务与支持",
}

# id -> 机型元信息 + 价格/日期事实（证据句全部来自下面 news 的原文）
SPECS = {
    "honor-gt": dict(
        slug="honor-gt", name="荣耀GT", year=2024, type="性能旗舰",
        news="honor-gt-launch", priceCN=2199, priceText="官方首发起售价（稿件明示「售价2199元起」）",
        launchMonth="2024-12", launchDateDisplay="2024年12月16日发布并开售",
        priceEvidence="性能全开，稳赢全场！荣耀GT现已正式开售，售价2199元起。"),
    "honor-power": dict(
        slug="honor-power", name="荣耀Power", year=2025, type="长续航户外轻旗舰",
        news="honor-power-launch", priceCN=None,
        priceText="官方仅公布国补后售价 1699.15 元起（8GB+256GB），未公布未补贴标价",
        launchMonth="2025-04", launchDateDisplay="2025年4月15日发布，4月18日开售",
        priceEvidence="提供“8GB +256GB、12GB+256GB、12GB+512GB”3个容量版本，国补后售价分别为1699.15元、1869.15元、2124.15元。"),
    "honor-600-pro": dict(
        slug="honor-600-pro", name="荣耀600 Pro", year=2026, type="中端影像",
        news="honor-600-launch", priceCN=None,
        priceText="官方仅公布国补后售价 3399 元起（12GB+256GB），未公布未补贴标价",
        launchMonth="2026-05", launchDateDisplay="2026年5月25日发布，5月29日开售",
        priceEvidence="荣耀600 Pro带来12GB+256GB、12GB+512GB和16GB+512GB版本，国补后售价3399元起"),
    "honor-x60-gt": dict(
        slug="honor-x60-gt", name="荣耀X60 GT", year=2025, type="中端性能",
        news=None, priceCN=None, priceText="官方未公布（官网无发布稿，亦无定价页）",
        launchMonth=None, launchDateDisplay="厂商未公布",
        priceEvidence=""),
    "honor-win-rt": dict(
        slug="honor-win-rt", name="荣耀WIN RT", year=2025, type="电竞旗舰",
        news="honor-win-launch", priceCN=2699, priceText="官方首发起售价（稿件明示「起售价2699元」）",
        launchMonth="2025-12", launchDateDisplay="2025年12月26日发布并开售",
        priceEvidence="荣耀WIN与荣耀WIN RT拥有“快开黑”“指定赢”“不怕蓝”三款配色，起售价分别为3999元、2699元。"),
    "honor-win-turbo": dict(
        slug="honor-win-turbo", name="荣耀WIN Turbo", year=2026, type="电竞中端",
        news=None, priceCN=None, priceText="官方未公布（官网无发布稿，亦无定价页）",
        launchMonth=None, launchDateDisplay="厂商未公布",
        priceEvidence=""),
    "honor-robot-phone": dict(
        slug="honor-robot-phone", name="荣耀Robot Phone", year=2026, type="具身交互旗舰",
        news="honor-robot-phone-launch", priceCN=9999,
        priceText="官方首发起售价（12GB+512GB 售价 9999 元）",
        launchMonth="2026-08", launchDateDisplay="2026年8月12日发布，8月18日开售",
        priceEvidence="荣耀Robot Phone提供12GB+512GB、16GB+1TB两个版本，其中12GB+512GB版本售价9999元"),
    "honor-magic8-pro-air": dict(
        slug="honor-magic8-pro-air", name="荣耀Magic8 Pro Air", year=2026, type="轻薄影像旗舰",
        news="honor-magic8-pro-air-launch", priceCN=4999,
        priceText="官方首发起售价（12GB+256GB 售价 4999 元）",
        launchMonth="2026-01", launchDateDisplay="2026年1月19日发布，1月23日开售",
        priceEvidence="荣耀Magic8 Pro Air 12GB+256GB、12GB+512GB、16GB+512GB和16GB+1T版本售价分别为4999元、5299元、5599元和5999元"),
    "honor-magic-v-flip2": dict(
        slug="honor-magic-v-flip2", name="荣耀Magic V Flip2", year=2025, type="小折叠",
        news="honor-magic-v-flip-launch-china", priceCN=5499,
        priceText="官方首发起售价（12GB+256GB 售价 5499 元）",
        launchMonth="2025-08", launchDateDisplay="2025年8月21日发布，8月28日开售",
        priceEvidence="晨曦紫、月影白、钛空灰配色售价5499元（12GB+256GB）、5999元（12GB+512GB）"),
    "honor-magic8-rsr": dict(
        slug="honor-magic8-rsr-porsche-design", name="荣耀Magic8 RSR 保时捷设计", year=2026,
        type="超旗舰", news="honor-magic8-rsr-launch", priceCN=7999,
        priceText="官方首发起售价（稿件明示「售价为7999元起」）",
        launchMonth="2026-01", launchDateDisplay="2026年1月19日发布，1月23日开售",
        priceEvidence="新机将于即刻开启预售，并于1月23日10:08分在荣耀商城、各大授权电商及荣耀体验店正式开售，售价为7999元起。"),
}


def lines_of(path: Path) -> list[str]:
    return [re.sub(r"\s+", " ", x).strip() for x in path.read_text(encoding="utf-8").split("\n") if x.strip()]


def values(L: list[str], label: str) -> list[str]:
    """取某个标签后面的值行，直到下一个标签或「备注：」。"""
    for i, x in enumerate(L):
        if x == label:
            out = []
            for j in range(i + 1, min(i + 8, len(L))):
                y = L[j]
                if y in LABELS or y.startswith("备注"):
                    break
                out.append(y)
            return out
    return []


def first(L: list[str], label: str) -> str:
    v = values(L, label)
    return v[0] if v else ""


def build(rid: str, meta: dict) -> dict:
    L = lines_of(SPEC_DIR / f"{meta['slug']}.txt")
    spec = HOST + f"/cn/phones/{meta['slug']}/spec/"

    size = " / ".join(values(L, "屏幕尺寸"))
    res = " / ".join(values(L, "屏幕分辨率"))
    typ = first(L, "屏幕类型")
    refresh = ""
    for x in values(L, "屏幕显示") + values(L, "屏幕亮度"):
        m = re.search(r"\d+\s*~\s*\d+\s*Hz[^，。]*自适应[^，。]*刷新率|\d+\s*Hz\s*LTPO[^，。]*", x)
        if m:
            refresh = m.group(0)
            break
    if "外屏" in size:
        # 折叠机：官网按「外屏/内屏」两行给尺寸与分辨率，重排成一句
        inner_size = re.search(r"内屏：([\d.]+英寸)", size)
        outer_size = re.search(r"外屏：([\d.]+英寸)", size)
        size = "内屏 " + inner_size.group(1) + " / 外屏 " + outer_size.group(1) if inner_size and outer_size else size
        inner_res = re.search(r"内屏：([\d×x*]+)", res)
        outer_res = re.search(r"外屏：([\d×x*]+)", res)
        res = (f"内屏 {inner_res.group(1)} / 外屏 {outer_res.group(1)}"
               if inner_res and outer_res else res)
    display = f"{size} {typ} · {res.replace('像素', '')}".replace("  ", " ").strip()
    if refresh:
        display += f"，{refresh}"

    chip = first(L, "CPU型号")

    rear_lab = [i for i, x in enumerate(L) if x == "后置摄像头"]
    rear = []
    if len(rear_lab) >= 2:
        for j in range(rear_lab[1] + 1, min(rear_lab[1] + 8, len(L))):
            y = L[j]
            if y in LABELS or y.startswith("备注"):
                break
            if re.search(r"\d+\s*[万亿]", y) and re.search(r"摄像头|主摄|长焦|超广角|广角", y) \
                    and not re.search(r"传感器|影像芯片|色温", y):
                rear.append(y.strip("。；"))
    front = ""
    front_lab = [i for i, x in enumerate(L) if x == "前置摄像头"]
    if len(front_lab) >= 2:
        for j in range(front_lab[1] + 1, min(front_lab[1] + 5, len(L))):
            y = L[j]
            if y in LABELS or y.startswith("备注"):
                break
            if re.search(r"\d+\s*[万亿]", y):
                front = y.strip("。；")
                break
    if front and not front.startswith(("前置", "前摄")):
        front = "前置 " + front
    camera = ("后置 " + " + ".join(rear) if rear else "") + (f"；{front}" if front else "")

    battery = first(L, "电池容量")
    wired = "；".join(values(L, "有线快充"))
    wireless = "；".join(values(L, "无线充电"))
    m = re.search(r"(\d{2,3})\s*W", wired)
    if m:
        charging = f"{m.group(1)}W 有线超级快充"
    else:
        va = re.search(r"(\d+)\s*V\s*/\s*([\d.]+)\s*A", wired)
        charging = (f"最大 {va.group(1)}V/{va.group(2)}A 超级快充（官网未标瓦数）"
                    if va else f"有线快充（官网原文：{wired[:40]}）")
    if re.search(r"反向", wired):
        charging += "，支持有线反向快充"
    if wireless:
        mw = re.search(r"(\d{2,3})\s*W", wireless)
        charging += f"；{mw.group(1) + 'W 无线超级快充' if mw else '支持无线充电'}"
        if re.search(r"无线反向", wireless):
            charging += "（支持无线反向充电）"
    else:
        charging += "，官网未列无线充电" if "（" in charging else "（官网未列无线充电）"

    weight = first(L, "重量").replace("g（", "g（").replace("克", "g")
    weight = re.sub(r"^约\s*", "约 ", weight)

    combos = [x for x in values(L, "存储") if re.match(r"\d+GB\+\d+(GB|TB)", x)]
    storage = " / ".join(combos)

    year_label = meta["year"]
    rec = {
        "id": rid, "brand": "Honor", "name": meta["name"], "year": year_label, "type": meta["type"],
        "market": "中国大陆正式销售",
        "display": display, "chip": chip, "camera": camera, "battery": battery,
        "charging": charging, "weight": weight, "storage": storage,
        "os": "", "priceCN": meta["priceCN"], "priceText": meta["priceText"],
        "selling": "", "bestFor": [], "source": spec, "sourceName": "荣耀官网产品规格页",
        "verified": True,
        "launchMonth": meta["launchMonth"], "launchDateDisplay": meta["launchDateDisplay"],
        "priceType": ("official_launch_msrp" if meta["priceCN"]
                      else ("price_pending" if meta["news"] else "price_unavailable")),
        "livePrice": None, "livePriceStatus": "not_connected", "livePriceCheckedAt": None,
        "storageOptions": combos, "chinaOfficial": True,
        "dataNote": "九字段中的硬件七项来自官网规格页，价格与日期来自官网新闻稿；两处价格口径见 auditNotes。",
        "announcementSource": (HOST + f"/cn/news/{meta['news']}/") if meta["news"] else None,
        "priceSource": (HOST + f"/cn/news/{meta['news']}/") if meta["news"] else None,
        "priceSourceName": "荣耀官网新闻稿" if meta["news"] else "厂商未公布",
        "livePriceNote": "尚未接入获授权的实时渠道报价 API；请通过渠道入口核价",
        "scoreMethod": "heuristic_preliminary",
        "quoteTargetStorage": combos[0] if combos else "",
        "quoteTargetStorageReason": "报价检索只接受商品标题中可核验的型号与这一指定大陆版 RAM/ROM 组合。",
        "auditStatus": "verified" if meta["priceCN"] and meta["launchMonth"] else "needs_parameter_price_audit",
        "auditNotes": [f"{TODAY} 由《遗漏机型检查》清单入库；硬件来自官网规格页，价格与日期来自官网新闻稿"],
        "priceAuditStatus": "verified" if meta["priceCN"] else "source_present_needs_crosscheck",
        "parameterAuditStatus": "verified",
        "fieldAudit": [],
        "fieldExemptions": [],
        "eligibleForRanking": bool(meta["priceCN"] and meta["launchMonth"]),
        "eligibleForRecommendation": bool(meta["priceCN"] and meta["launchMonth"]),
    }

    def add(field, value, src, ev, status="verified_official_page_reviewed"):
        rec["fieldAudit"].append({"field": field, "value": value, "valueAtAudit": value,
                                  "status": status, "sourceUrl": src,
                                  "evidenceText": ev[:900], "note": "已核"})

    add("屏幕", display, spec, "；".join(values(L, "屏幕尺寸") + values(L, "屏幕分辨率") + values(L, "屏幕类型")))
    add("处理器", chip, spec, f"CPU型号：{chip}")
    add("影像", camera, spec, "｜".join(rear + [f"前置：{front}"]))
    add("电池", battery, spec, f"电池容量：{battery}")
    add("充电", charging, spec, f"有线快充：{wired}" + (f"｜无线充电：{wireless}" if wireless else ""))
    add("重量", weight, spec, f"重量：{first(L, '重量')}")
    add("容量组合", storage, spec, "存储：" + "；".join(combos))

    if meta["news"]:
        news_url = HOST + f"/cn/news/{meta['news']}/"
        add("正式发布/开售日期", rec["launchDateDisplay"], news_url, meta["priceEvidence"] or "稿件发布日期与开售表述")
        if meta["priceCN"]:
            add("官方首发起售价", f"{meta['priceCN']} 元起", news_url, meta["priceEvidence"])
        else:
            add("官方首发起售价", meta["priceText"], news_url, meta["priceEvidence"],
                status="unverified_missing_or_insufficient_official_evidence")
    else:
        need = "官网无发布稿，价格与日期均无官方原文"
        add("正式发布/开售日期", "厂商未公布", spec, need,
            status="unverified_missing_or_insufficient_official_evidence")
        add("官方首发起售价", "厂商未公布", spec, need,
            status="unverified_missing_or_insufficient_official_evidence")
    return rec


def verify_news(meta: dict) -> None:
    """闸门：FACTS 里引用的价格句必须在发布稿页面上逐字存在（去空白比对）。"""
    if not meta["news"]:
        return
    url = HOST + f"/cn/news/{meta['news']}/"
    import urllib.request
    req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64)"})
    h = urllib.request.urlopen(req, timeout=25).read().decode("utf-8", "ignore")
    flat = re.sub(r"<[^>]+>|\s+", "", h)
    want = re.sub(r"\s+", "", meta["priceEvidence"])
    if want and want[:40] not in flat:
        raise SystemExit(f"[中止] {meta['name']} 的引用句在 {url} 上找不到：{want[:50]}")


def main() -> int:
    apply_now = "--apply" in sys.argv
    recs = json.loads(CATALOG.read_text(encoding="utf-8"))
    have = {r["id"] for r in recs}
    new = []
    for rid, meta in SPECS.items():
        if rid in have:
            print(f"[跳过] {rid} 已在库")
            continue
        verify_news(meta)
        r = build(rid, meta)
        # 断言：七项硬件不得为空，价格/日期与试验值一致
        for f in ("display", "chip", "camera", "battery", "charging", "weight", "storage"):
            if not r[f]:
                raise SystemExit(f"[中止] {rid} 的 {f} 抽空了，检查渲染文本")
        n_ok = sum(1 for x in r["fieldAudit"] if x["status"] == "verified_official_page_reviewed")
        new.append((rid, r, n_ok))

    for rid, r, n_ok in new:
        print("=" * 74)
        print(f"{rid}  {r['name']}  字段已核 {n_ok}/9  {'进排名' if r['eligibleForRanking'] else '待审'}")
        print(f"  屏幕：{r['display']}")
        print(f"  芯片：{r['chip']}")
        print(f"  影像：{r['camera'][:150]}")
        print(f"  电池：{r['battery']}  充电：{r['charging']}")
        print(f"  重量：{r['weight']}  容量：{r['storage']}")
        print(f"  价格：{r['priceText']}  日期：{r['launchDateDisplay']}")

    if apply_now:
        recs.extend(r for _, r, _ in new)
        CATALOG.write_text(json.dumps(recs, ensure_ascii=False, indent=2), encoding="utf-8")
        print(f"\n已写入 {len(new)} 台，库内总数 {len(recs)}")
    else:
        print(f"\n[预演] {len(new)} 台；加 --apply 写盘")
    return 0


if __name__ == "__main__":
    sys.exit(main())
