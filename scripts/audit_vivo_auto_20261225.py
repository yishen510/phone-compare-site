#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""vivo / iQOO 2 台自动发现待审机型终审（2026-12-25 第四批）：
1) iQOO Z11 Turbo（auto-iqoo-2153748）→ verified
2) vivo X500 Pro Max 卫星通信版（auto-vivo-2178568）→ verified

来源（vivo 官网参数页，JS 渲染后落盘快照，读取路径见下）：
- https://www.vivo.com.cn/vivo/iqooz11turbo/param/  （「规格参数」页签）
    → _huawei_probe/specs/vivo_iqooz11turbo_param.txt
- https://www.vivo.com.cn/vivo/x500promax/param/    （「规格参数」页签，含卫星通信版建议零售价）
    → _huawei_probe/specs/vivo_x500promax_param.txt
vivo 参数页一处给全：建议零售价逐档（首发零售口径）+ 上市时间 + 完整硬件参数。
卫星通信版：仅 1TB 版本支持北斗短信（页内备注），建议零售价单列
12GB+1TB 卫星通信版 8999 元 / 16GB+1TB 卫星通信版 9499 元。

运行：python scripts/audit_vivo_auto_20261225.py
"""
from __future__ import annotations

import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DB = ROOT / "data" / "phones.json"
DETAIL = ROOT / "data" / "detail"
SNAP = ROOT / "_huawei_probe" / "specs"
TODAY = "2026-12-25"
VERIFIED = "verified_official_page_reviewed"

Z11_URL = "https://www.vivo.com.cn/vivo/iqooz11turbo/param/"
Z11_TXT = SNAP / "vivo_iqooz11turbo_param.txt"
X5_URL = "https://www.vivo.com.cn/vivo/x500promax/param/"
X5_TXT = SNAP / "vivo_x500promax_param.txt"


def norm(p: Path) -> str:
    if not p.exists():
        raise SystemExit(f"[中止] 缺少参数页渲染快照：{p}")
    return re.sub(r"\s+", " ", p.read_text(encoding="utf-8", errors="ignore")).strip()


def snip(text: str, anchor: str, n: int, label: str) -> str:
    i = text.find(anchor)
    if i < 0:
        raise SystemExit(f"[中止] {label} 找不到锚点：{anchor}")
    return text[i:i + n]


def check(text: str, frags: list[str], label: str) -> None:
    for f in frags:
        if f not in text:
            raise SystemExit(f"[中止] {label} 原文片段未命中：{f}")


def mk(field: str, value: str, url: str, ev: str, note: str = "已核") -> dict:
    return {"field": field, "value": value, "valueAtAudit": value,
            "status": VERIFIED, "sourceUrl": url, "evidenceText": ev, "note": note}


def detail_specs(c: dict) -> list[dict]:
    return [
        {"group": "基本参数", "items": [
            ["产品名称", c["name"]], ["操作系统", c["os"]],
            ["建议零售价", c["priceValue"]], ["上市时间", c["dateValue"]],
        ]},
        {"group": "屏幕", "items": [["屏幕", c["display"]]]},
        {"group": "性能与存储", "items": [["处理器", c["chip"]], ["容量组合", c["storage"]]]},
        {"group": "影像", "items": [["后置摄像头", c["cameraRear"]], ["前置摄像头", c["cameraFront"]]]},
        {"group": "电池与充电", "items": [["电池", c["battery"]], ["充电", c["charging"]]]},
        {"group": "尺寸与重量", "items": [["机身尺寸", c["dimensions"]], ["重量", c["weight"]]]},
    ]


CASES = [
    {
        "id": "auto-iqoo-2153748",
        "name": "iQOO Z11 Turbo",
        "snap": Z11_TXT, "url": Z11_URL,
        "type": "性能续航旗舰",
        "selling": "iQOO Z11 Turbo（第五代骁龙8 + 7600mAh + 100W 超快闪充）",
        "bestFor": ["游戏性能", "续航", "性价比"],
        "display": "6.59 英寸 AMOLED · 2750 × 1260 · 最高144Hz",
        "chip": "第五代骁龙8移动平台",
        "cameraRear": "2 亿像素大底超级主摄（F1.88，OIS）+ 800 万像素超广角（F2.2）",
        "cameraFront": "3200 万像素（F2.2）",
        "camera": "后置 2 亿像素大底超级主摄（F1.88，OIS）+ 800 万像素超广角（F2.2）；前置 3200 万像素（F2.2）",
        "battery": "7600mAh（典型容量）/ 7440mAh（额定容量）",
        "charging": "100W 超快闪充（最大 11V/9.1A）",
        "weight": "极夜黑约 202g / 天光白、沧浪浮光、光晕粉约 206g（含电池）",
        "storage": "8GB+256GB / 12GB+256GB / 16GB+256GB / 12GB+512GB / 16GB+512GB / 16GB+1TB",
        "storageOptions": ["8GB+256GB", "12GB+256GB", "16GB+256GB", "12GB+512GB", "16GB+512GB", "16GB+1TB"],
        "os": "OriginOS 6",
        "dimensions": "157.61 × 74.42 × 7.9mm（极夜黑）/ 8.1mm（其他配色）",
        "price": 2999, "priceValue": "¥2,999（8GB+256GB）",
        "quoteTargetStorage": "8GB+256GB",
        "dateValue": "2026年1月", "dateDisplay": "2026年1月（官网参数页上市时间）",
        "launchMonth": "2026-01",
        "evidence": {
            "屏幕": ("尺寸（英寸） 6.59英寸", 240,
                     ["6.59英寸", "分辨率 2750x1260", "屏幕色彩 10.7亿色", "屏幕材质 AMOLED", "刷新率 最高支持144Hz"]),
            "处理器": ("CPU型号 第五代骁龙8移动平台", 70, ["第五代骁龙8移动平台"]),
            "影像": [
                ("后置摄像头像素 2亿像素 大底超级主摄+800万像素 超广角镜头", 190,
                 ["后置摄像头像素 2亿像素 大底超级主摄+800万像素 超广角镜头", "f/1.88（后置主摄），f/2.2（后置广角）", "后置主摄支持OIS防抖"]),
                ("前置摄像头像素 3200万像素", 45, ["前置摄像头像素 3200万像素 前置摄像头光圈 f/2.2"]),
            ],
            "电池": ("电池容量 *本产品采用单电芯设计： 典型容量：7600mAh", 130,
                     ["典型容量：7600mAh（3.74V）", "额定容量：7440mAh（3.74V）"]),
            "充电": ("充电规格 100W超快闪充", 90, ["100W超快闪充，支持最大输入充电规格11V/9.1A"]),
            "重量": ("重量 极夜黑：202g", 55, ["重量 极夜黑：202g 天光白、沧浪浮光、光晕粉：206g"]),
            "容量组合": ("建议零售价 全网通（V2536A）：", 165,
                         ["8GB+256GB：2999. 00元", "12GB+256GB：3299. 00元", "16GB+256GB：3799.00元",
                          "12GB+512GB：3999.00元", "16GB+512GB：4399.00元", "16GB+1TB：4999.00元"]),
            "正式发布/开售日期": ("上市时间 2026年1月", 45, ["上市时间 2026年1月"]),
            "官方首发起售价": ("8GB+256GB：2999. 00元", 30, ["8GB+256GB：2999. 00元", "16GB+1TB：4999.00元"]),
        },
        "notes": [
            f"{TODAY} 自动发现转人工终审：屏幕/处理器/影像/电池/充电/重量/容量组合/上市时间/建议零售价全部对照 vivo 官网参数页（iQOO Z11 Turbo「规格参数」页签）原文",
            f"{TODAY} 官网建议零售价逐档：8GB+256GB 2999 / 12GB+256GB 3299 / 16GB+256GB 3799 / 12GB+512GB 3999 / 16GB+512GB 4399 / 16GB+1TB 4999；首发价取最低档 8GB+256GB ¥2999",
            f"{TODAY} 重量随配色不同：极夜黑 202g（厚 7.9mm），天光白/沧浪浮光/光晕粉 206g（厚 8.1mm）",
        ],
    },
    {
        "id": "auto-vivo-2178568",
        "name": "vivo X500 Pro Max 卫星通信版",
        "snap": X5_TXT, "url": X5_URL,
        "type": "专业影像旗舰",
        "selling": "X500 Pro Max 卫星通信版（天玑 9600 Pro + 8000mAh + 1TB 北斗卫星短信）",
        "bestFor": ["拍照视频", "长焦摄影", "续航"],
        "display": "6.85 英寸 AMOLED · 3168 × 1440 · 1-144Hz",
        "chip": "天玑 9600 Pro",
        "cameraRear": "5000 万像素蔡司超动态主摄（F1.57，OIS）+ 2 亿像素蔡司 APO 超级长焦（F2.67，OIS）+ 5000 万像素蔡司超视野超广角（F2.0）",
        "cameraFront": "5000 万像素（F2.0）",
        "camera": "后置 5000 万像素蔡司超动态主摄（F1.57，OIS）+ 2 亿像素蔡司 APO 超级长焦（F2.67，OIS）+ 5000 万像素蔡司超视野超广角（F2.0）；前置 5000 万像素（F2.0）",
        "battery": "8000mAh（典型容量）/ 7800mAh（额定容量）",
        "charging": "90W 有线闪充 / 40W 无线闪充",
        "weight": "摄夜约 225g / 大地回声、晴天、览霞约 229g（含电池）",
        "storage": "12GB+1TB / 16GB+1TB（卫星通信版）",
        "storageOptions": ["12GB+1TB", "16GB+1TB"],
        "os": "OriginOS 7（基于 Android 17）",
        "dimensions": "163.32 × 76.82 × 7.95mm（摄夜）/ 8.12mm（其他配色）",
        "price": 8999, "priceValue": "¥8,999（12GB+1TB 卫星通信版）",
        "quoteTargetStorage": "12GB+1TB",
        "dateValue": "2026年9月", "dateDisplay": "2026年9月（官网参数页上市时间）",
        "launchMonth": "2026-09",
        "evidence": {
            "屏幕": ("尺寸（英寸） 6.85英寸", 230,
                     ["6.85英寸", "分辨率 3168 x 1440", "屏幕色彩 10.7亿色", "屏幕材质 AMOLED", "刷新率 1-144Hz"]),
            "处理器": ("CPU型号 天玑 9600 Pro", 70, ["CPU型号 天玑 9600 Pro"]),
            "影像": [
                ("后置摄像头像素 5000万像素蔡司超动态主摄", 240,
                 ["5000万像素蔡司超动态主摄 2亿像素蔡司APO超级长焦 5000万像素蔡司超视野超广角",
                  "f/1.57（蔡司云台级主摄） f/2.67（蔡司2亿APO超级长焦） f/2.0（蔡司超视野超广角）",
                  "后置主摄像头和长焦摄像头支持OIS防抖"]),
                ("前置摄像头像素 5000万像素", 60, ["前置摄像头像素 5000万像素 前置摄像头光圈 f/2.0"]),
            ],
            "电池": ("电池容量 *本产品采用单电芯设计： 典型容量：8000mAh", 140,
                     ["典型容量：8000mAh（3.71V）", "额定容量：7800mAh（3.71V）"]),
            "充电": ("充电规格 手机支持的充电器最大输出功率90W&40W无线闪充", 90,
                     ["手机支持的充电器最大输出功率90W&40W无线闪充"]),
            "重量": ("重量 摄夜：225g", 60,
                     ["重量 摄夜：225g 大地回声、晴天、览霞：229g"]),
            "容量组合": ("vivo X500 Pro Max（12GB+1TB卫星通信版）：8999.00元", 110,
                         ["vivo X500 Pro Max（12GB+1TB卫星通信版）：8999.00元",
                          "vivo X500 Pro Max（16GB+1TB卫星通信版）：9499.00元"]),
            "正式发布/开售日期": ("上市时间 2026年9月", 45, ["上市时间 2026年9月"]),
            "官方首发起售价": ("vivo X500 Pro Max（12GB+1TB卫星通信版）：8999.00元", 110,
                              ["vivo X500 Pro Max（12GB+1TB卫星通信版）：8999.00元",
                               "vivo X500 Pro Max（16GB+1TB卫星通信版）：9499.00元"]),
        },
        "notes": [
            f"{TODAY} 自动发现转人工终审：屏幕/处理器/影像/电池/充电/重量/容量组合/上市时间/建议零售价全部对照 vivo 官网 X500 Pro Max 参数页原文；卫星通信版仅 1TB 版本支持北斗三号短报文（官网参数页备注）",
            f"{TODAY} 官网建议零售价卫星通信版两档：12GB+1TB 8999 元、16GB+1TB 9499 元；首发价取最低档 12GB+1TB ¥8999",
            f"{TODAY} 卫星通信版与标准版共用同一参数页硬件规格（天玑 9600 Pro / 8000mAh / 90W+40W 无线 / 蔡司三摄）；标准版 12GB+256GB 6999 元等档位未写入本条容量组合",
        ],
    },
]


def main() -> int:
    data = json.loads(DB.read_text(encoding="utf-8"))
    idx = {r.get("id"): i for i, r in enumerate(data)}
    for c in CASES:
        if c["id"] not in idx:
            raise SystemExit(f"[中止] 库里找不到 {c['id']}")
        t = norm(c["snap"])
        fa = []
        for fname in ["屏幕", "处理器", "影像", "电池", "充电", "重量", "容量组合",
                      "正式发布/开售日期", "官方首发起售价"]:
            ev = c["evidence"][fname]
            if isinstance(ev, list):
                parts = []
                for anchor, n, must in ev:
                    check(t, must, f"{c['id']} {fname}")
                    parts.append(snip(t, anchor, n, f"{c['id']} {fname}"))
                text = "……".join(parts)
            else:
                anchor, n, must = ev
                check(t, must, f"{c['id']} {fname}")
                text = snip(t, anchor, n, f"{c['id']} {fname}")
            val = {
                "屏幕": c["display"], "处理器": c["chip"], "影像": c["camera"],
                "电池": c["battery"], "充电": c["charging"], "重量": c["weight"],
                "容量组合": c["storage"], "正式发布/开售日期": c["dateDisplay"],
                "官方首发起售价": c["priceValue"],
            }[fname]
            fa.append(mk(fname, val, c["url"], text))
        if c["id"] == "auto-vivo-2178568":
            # 价格与容量组合来自卫星通信版单列建议零售价，补一句口径
            for f in fa:
                if f["field"] == "官方首发起售价":
                    f["note"] = "已核（vivo 官网参数页「建议零售价」卫星通信版单列档位，按最小档 12GB+1TB 记）"
                if f["field"] == "容量组合":
                    f["note"] = "已核（卫星通信版仅 1TB 版本；官网建议零售价单列两档）"

        rec = data[idx[c["id"]]]
        specs = detail_specs(c)
        rec.update({
            "type": c["type"],
            "display": c["display"], "chip": c["chip"], "camera": c["camera"],
            "battery": c["battery"], "charging": c["charging"], "weight": c["weight"],
            "storage": c["storage"], "os": c["os"],
            "storageOptions": list(c["storageOptions"]),
            "priceCN": c["price"],
            "priceText": f"官方首发起售价（{c['priceValue'].split('（')[1].rstrip('）') if '（' in c['priceValue'] else '最低档'}），非当前售价",
            "selling": c["selling"], "bestFor": list(c["bestFor"]),
            "source": c["url"], "sourceName": "vivo 官网参数页（建议零售价/上市时间/规格参数）",
            "verified": True,
            "launchMonth": c["launchMonth"], "launchDateDisplay": c["dateDisplay"],
            "priceType": "official_launch_msrp",
            "dataNote": "九字段全部取自 vivo 官网参数页（/vivo/<slug>/param/「规格参数」页签）：建议零售价逐档、上市时间、屏幕/处理器/影像/电池/充电/重量/容量档位原文；参数页为 JS 渲染，已落盘快照逐片段核对。",
            "announcementSource": c["url"], "priceSource": c["url"],
            "priceSourceName": "vivo 官网参数页（建议零售价）",
            "quoteTargetStorage": c["quoteTargetStorage"],
            "quoteTargetStorageReason": "报价检索只接受商品标题中可核验的型号与这一指定大陆版 RAM/ROM 组合；无法匹配就不显示价格。",
            "auditStatus": "verified", "priceAuditStatus": "verified", "parameterAuditStatus": "verified",
            "specSource": c["url"], "specSourceName": "vivo 官网参数页（字段审计证据整理）",
            "specFieldCount": sum(len(g["items"]) for g in specs), "specCollectedAt": TODAY,
            "specs": specs, "fieldAudit": fa, "fieldExemptions": [],
            "eligibleForRanking": True, "eligibleForRecommendation": True,
        })
        old = list(rec.get("auditNotes") or [])
        auto_note = next((n for n in old if "自动监测发现" in n), None)
        rec["auditNotes"] = ([auto_note] if auto_note else []) + c["notes"] + [
            f"{TODAY} 九字段全部按官方原文核验（verified_official_page_reviewed），整机终审通过：auditStatus=verified，开放排名与推荐资格。",
        ]
        (DETAIL / f"{c['id']}.json").write_text(
            json.dumps({"specs": rec["specs"], "fieldAudit": rec["fieldAudit"]}, ensure_ascii=False, indent=2) + "\n",
            encoding="utf-8")
        print(f"[OK] {c['id']} {c['name']}：9 字段 verified，{c['priceValue']}")

    DB.write_text(
        json.dumps(data, ensure_ascii=False, indent=2).replace("\n", "\r\n"),
        encoding="utf-8", newline="",
    )
    print("已写回 data/phones.json")
    return 0


if __name__ == "__main__":
    sys.exit(main())
