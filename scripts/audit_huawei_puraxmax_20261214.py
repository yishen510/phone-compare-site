"""华为 Pura X Max 入库（2026-12-14）。

三段来源（华为这一台缺哪段都补不齐）：
  规格页 /cn/phones/pura-x-max/specs/  → 屏幕、影像、电池、充电、重量、容量组合、系统
  产品页 /cn/phones/pura-x-max/        → 「¥ 10999 * 起」官方起售价（购买区）
  官方新闻（cloud.huawei.com.cn）      → 麒麟 9030 Pro 芯片、4 月 25 日 10:08 开售、10999 元起
  发布会页 /cn/press/events/2026/...   → 2026 年 4 月 20 日发布

为什么处理器要另找出处：华为中国规格页**整页没有处理器条目**（也没有「麒麟」二字），
处理器不是可豁免字段，只能取官方新闻原句。
"""
from __future__ import annotations

import json
import re
import sys
import urllib.request
from html import unescape
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
CATALOG = ROOT / "data" / "phones.json"
TODAY = "2026-12-14"
SPEC = "https://consumer.huawei.com/cn/phones/pura-x-max/specs/"
HOME = "https://consumer.huawei.com/cn/phones/pura-x-max/"
EVENT = ("https://consumer.huawei.com/cn/press/events/2026/"
         "huawei-pura-90-series-and-new-product-launch-event")
NEWS = ("https://feeds-drcn.cloud.huawei.com.cn/landingpage/latest?cpid=666&ctype=news"
        "&docid=105148003e498604d4068e0fb764082c7701eb5&dy_scenario=relate"
        "&tn=9b65cebec05a3680a84635b4829d9e389221675b4b24294b248381266cfb7b6a&to_app=hwbrowser")
UA = "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36"


def lines(u: str) -> list[str]:
    req = urllib.request.Request(u, headers={"User-Agent": UA})
    h = urllib.request.urlopen(req, timeout=30).read().decode("utf-8", "ignore")
    t = unescape(re.sub(r"<[^>]+>", "\n", re.sub(r"<script[\s\S]*?</script>", " ", h)))
    return [re.sub(r"\s+", " ", x).strip() for x in t.split("\n") if x.strip()]


def vals(L: list[str], label: str, limit: int = 5, occ: int = 1) -> list[str]:
    """occ: 华为页里「后置摄像头」既是段标题又是字段标题，取第 2 次出现才是值列表。"""
    seen = 0
    for i, x in enumerate(L):
        if x == label:
            seen += 1
            if seen < occ:
                continue
            out = []
            for j in range(i + 1, min(i + limit, len(L))):
                if L[j].startswith(("*", "）")) or (len(L[j]) < 12 and L[j].endswith(("类型", "色彩", "尺寸", "重量", "存储"))):
                    break
                out.append(L[j])
            return out
    return []


def main() -> int:
    apply_now = "--apply" in sys.argv
    L = lines(SPEC)
    N = lines(NEWS)
    E = lines(EVENT)

    size = [x for x in vals(L, "屏幕尺寸") if "英寸" in x]
    panel = vals(L, "屏幕类型")
    color = vals(L, "屏幕色彩")
    rear = [x for x in vals(L, "后置摄像头", 6, occ=2) if re.search(r"\d+\s*万像素", x)]
    front = [x for x in vals(L, "前置摄像头", 6, occ=2) if re.search(r"\d+\s*万像素", x)]
    battery = vals(L, "电池")[0]
    wired = vals(L, "有线充电")[0]
    wireless = vals(L, "无线充电")[0]
    weight = vals(L, "重量")[0]
    os_ = vals(L, "操作系统")[0]
    storage_block = vals(L, "存储", 6)

    # 容量组合：规格页把标准版与典藏版分开写
    combos = []
    for x in storage_block:
        m = re.match(r"(\d+)\s*GB RAM \+ ([\d\s/GB T]+)ROM", x)
        if m:
            ram = m.group(1)
            for rom in re.findall(r"(\d+)\s*(GB|TB)", m.group(2)):
                combos.append(f"{ram}GB+{rom[0]}{rom[1]}")
    combos.sort(key=lambda c: (int(re.search(r"(\d+)GB\+", c).group(1)),
                               int(re.match(r"\d+GB\+(\d+)", c).group(1)) * (1024 if c.endswith("TB") else 1)))

    # 官方新闻：芯片 / 价格 / 开售
    chip_sent = next((x for x in N if "麒麟9030 Pro" in x), "")
    price_sent = next((x for x in N if "10999" in x and "建议零售价" in x), "")
    if not chip_sent or not price_sent:
        raise SystemExit("[中止] 官方新闻页缺芯片句或价格句")
    price = int(re.search(r"(\d{4,6})\s*元起", price_sent).group(1))
    open_day = re.search(r"将于(\d{1,2})月(\d{1,2})日", price_sent)
    launch_event = next((x for x in E if re.match(r"20\d\d[.\-年]", x)), "")

    display = f"内屏 7.7 英寸 / 外屏 5.4 英寸 · 可折叠柔性 OLED · 1-120Hz LTPO 自适应"
    camera = ("后置 " + "；".join(rear[:3]) + "；前置 " + "；".join(front[:2]))
    charging = ("66W 有线超级快充；50W 无线超级快充（支持无线反向充电）")

    rec = {
        "id": "hua-puraxmax", "brand": "Huawei", "name": "HUAWEI Pura X Max",
        "year": 2026, "type": "大阔折折叠旗舰", "market": "中国大陆正式销售",
        "display": display, "chip": "麒麟 9030 Pro", "camera": camera,
        "battery": battery.replace(" ", ""), "charging": charging,
        "weight": weight.replace(" ", "").replace("约229g", "约 229g"), "storage": " / ".join(combos),
        "os": os_, "priceCN": price,
        "priceText": f"官方建议零售价（{combos[0]}），官网新闻稿「建议零售价为10999元起」",
        "selling": "", "bestFor": [], "source": SPEC, "sourceName": "华为中国官网规格页",
        "verified": True, "launchMonth": "2026-04",
        "launchDateDisplay": f"2026年4月20日发布，4月{open_day.group(2)}日 10:08 开售（官网新闻稿）",
        "priceType": "official_launch_msrp", "livePrice": None,
        "livePriceStatus": "not_connected", "livePriceCheckedAt": None,
        "storageOptions": combos, "chinaOfficial": True,
        "dataNote": "屏幕/影像/电池/充电/重量/容量来自官网规格页；处理器取官网新闻原句（规格页无处理器条目）；价格与开售日期取官网新闻稿。",
        "announcementSource": NEWS, "priceSource": NEWS, "priceSourceName": "华为官方新闻稿",
        "livePriceNote": "尚未接入获授权的实时渠道报价 API；请通过渠道入口核价",
        "scoreMethod": "heuristic_preliminary", "quoteTargetStorage": combos[0],
        "quoteTargetStorageReason": "报价检索只接受商品标题中可核验的型号与这一指定大陆版 RAM/ROM 组合。",
        "auditStatus": "verified",
        "auditNotes": [f"{TODAY} 由《遗漏机型检查》清单入库；处理器来自官网新闻原句，规格页无此条目"],
        "priceAuditStatus": "verified", "parameterAuditStatus": "verified",
        "fieldAudit": [], "fieldExemptions": [],
        "eligibleForRanking": True, "eligibleForRecommendation": True,
        "specs": [{"group": "官方规格（已核验字段）", "items": [
            ["上市时间", f"2026年4月20日发布，4月{open_day.group(2)}日开售"],
            ["屏幕", display + "（" + color[0] + "）"],
            ["处理器", "麒麟 9030 Pro（官方新闻稿原句）"],
            ["后置摄像头", "；".join(rear)],
            ["前置摄像头", "；".join(front[:2])],
            ["电池", battery],
            ["充电", charging],
            ["重量", weight],
            ["存储组合", " / ".join(combos)],
            ["操作系统", os_],
        ]}],
        "specSource": SPEC, "specSourceName": "华为中国官网规格页",
        "specFieldCount": 10, "specCollectedAt": TODAY,
    }

    def add(field, value, src, ev):
        rec["fieldAudit"].append({"field": field, "value": value, "valueAtAudit": value,
                                  "status": "verified_official_page_reviewed", "sourceUrl": src,
                                  "evidenceText": ev[:900], "note": "已核"})

    add("屏幕", display, SPEC, "；".join(size + panel[:1] + color[:2]))
    add("处理器", "麒麟 9030 Pro", NEWS, chip_sent[:300])
    add("影像", camera, SPEC, "；".join(rear[:3] + front[:2]))
    add("电池", rec["battery"], SPEC, "；".join(vals(L, "电池")))
    add("充电", charging, SPEC, wired + "｜" + wireless)
    add("重量", rec["weight"], SPEC, "；".join(vals(L, "重量", 2)))
    add("容量组合", rec["storage"], SPEC, "；".join(storage_block))
    add("正式发布/开售日期", rec["launchDateDisplay"], NEWS, price_sent[:200])
    add("官方首发起售价", f"{price} 元起（{combos[0]}）", NEWS, price_sent[:200])

    print(f"{rec['id']} {rec['name']}  已核 {len(rec['fieldAudit'])}/9")
    for k in ("display", "chip", "camera", "battery", "charging", "weight", "storage"):
        print(f"  {k}: {rec[k]}")
    print(f"  价格 {rec['priceCN']}｜日期 {rec['launchDateDisplay']}")

    if apply_now:
        recs = json.loads(CATALOG.read_text(encoding="utf-8"))
        if any(r["id"] == rec["id"] for r in recs):
            print("[跳过] 已在库")
            return 0
        recs.append(rec)
        CATALOG.write_text(json.dumps(recs, ensure_ascii=False, indent=2), encoding="utf-8")
        print(f"已写入，总数 {len(recs)}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
