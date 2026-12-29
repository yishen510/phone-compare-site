#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""存量未过审第三十一批：HUAWEI Mate X6（2026-12-29）。

突破：此前归档称「官方规格页/新闻稿不披露处理器型号」，实为只查了大陆 consumer.huawei.com/cn 规格页。
- 华为商城官方商品页（vmall.com/product/10086843224230.html，Edge 渲染）给出屏幕/影像（含 F1.4~F4.0、
  F2.2、F3.0、F2.4、F2.2 光圈）/电池/充电/重量/容量组合/上市时间/原价 ¥12999；
- 华为官网（新加坡）规格页 consumer.huawei.com/sg/phones/mate-x6/specs/ 明确写「Kirin 9020, Octa-core」
  （与国行第三方 ZOL「麒麟9020」一致，且其余硬件参数与商城页逐项吻合）；
- 华为官网「华为 Mate 品牌盛典」发布会页写明「2024.11.26」与「HUAWEI Mate X6 ￥12999 起」。
→ 9 项全官方已核（verified），零豁免、零媒体价。

快照：_huawei_probe/specs/probe/huawei_mate_x6_vmall.txt、huawei_mate_x6_sg.txt、huawei_mate_event.txt
运行：python scripts/audit_huawei_matex6_20261229.py
"""
from __future__ import annotations

import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DB = ROOT / "data" / "phones.json"
DETAIL = ROOT / "data" / "detail"
SNAP = ROOT / "_huawei_probe" / "specs" / "probe"
TODAY = "2026-12-29"
VERIFIED = "verified_official_page_reviewed"

VMALL = "https://www.vmall.com/product/10086843224230.html"
SG_SPECS = "https://consumer.huawei.com/sg/phones/mate-x6/specs/"
LAUNCH = "https://consumer.huawei.com/cn/press/events/2024/huawei-mate-brand-ceremony-new-product-launch-event"

VALUES = {
    "屏幕": "内屏 7.93 英寸 OLED（2440×2240，1-120Hz LTPO 自适应刷新率，1440Hz 高频 PWM 调光）+ 外屏 6.45 英寸 OLED（2440×1080，1-120Hz LTPO，1440Hz 高频 PWM 调光）",
    "处理器": "华为麒麟 9020（Kirin 9020，八核；华为官网新加坡规格页原文，与国行「麒麟9020」一致）",
    "影像": "后置 5000 万像素超光变摄像头（F1.4~F4.0 光圈，OIS，RYYB）+ 4000 万像素超广角（F2.2，RYYB）+ 4800 万像素潜望式长焦微距（F3.0，OIS，RYYB）+ 150 万多光谱通道红枫原色；前置外屏 800 万像素（F2.4）+ 内屏 800 万像素（F2.2）",
    "电池": "5110mAh（典型值）/ 4990mAh（额定容量；典藏版 5200mAh 典型 / 5080mAh 额定）",
    "充电": "66W 有线超级快充（11V/6A）+ 50W 无线超级快充 + 7.5W 无线反向充电",
    "重量": "约 239 克（含电池，不含外屏保护膜和内屏表面层）",
    "容量组合": "12GB+256GB / 12GB+512GB（另有 12GB+512GB 鸿蒙 NEXT 先锋版、16GB+1TB 典藏版）",
    "正式发布/开售日期": "2024年11月26日正式发布（华为 Mate 品牌盛典；华为商城标注上市时间 2024年11月）",
    "官方首发起售价": "¥12,999 起（12GB+256GB，华为官网发布会页官方起售价，非当前售价）",
}

FRAGS = {
    "屏幕": (["外屏：6.45英寸，内屏：7.93英寸", "外屏：2440 × 1080像素，内屏：2440 × 2240像素",
              "外屏：OLED，支持1-120Hz LTPO自适应刷新率，1440Hz高频PWM调光，最高300Hz触控采样率"],
             VMALL),
    "处理器": (["Kirin 9020, Octa-core"], SG_SPECS),
    "影像": (["5000万像素超光变摄像头（F1.4~F4.0光圈，OIS光学防抖，RYYB）+  4000万像素超广角摄像头（F2.2光圈，RYYB）+ 4800万像素潜望式长焦微距摄像头（F3.0光圈，OIS光学防抖，RYYB）+ 150万多光谱通道红枫原色摄像头",
              "外屏单摄：800万像素摄像头（F2.4光圈）", "内屏单摄：800万像素摄像头（F2.2光圈）"],
             VMALL),
    "电池": (["5110mAh（典型值）"], VMALL),
    "充电": (["*最大支持66W华为有线超级快充", "无线充电：支持50W华为无线超级快充，支持7.5W无线反向充电"], VMALL),
    "重量": (["约239克（含电池）"], VMALL),
    "容量组合": (["12GB+256GB", "12GB+512GB"], VMALL),
    "正式发布/开售日期": (["华为 Mate 品牌盛典", "2024.11.26"], LAUNCH),
    "官方首发起售价": (["HUAWEI Mate X6", "￥12999 起"], LAUNCH),
}

SNAP_FILES = {
    VMALL: "huawei_mate_x6_vmall.txt",
    SG_SPECS: "huawei_mate_x6_sg.txt",
    LAUNCH: "huawei_mate_event.txt",
}
TEXTS: dict[str, str] = {}


def load(url: str) -> str:
    if url not in TEXTS:
        p = SNAP / SNAP_FILES[url]
        if not p.exists():
            raise SystemExit(f"[中止] 缺少快照：{p}")
        TEXTS[url] = re.sub(r"\s+", " ", p.read_text(encoding="utf-8", errors="ignore")).strip()
    return TEXTS[url]


PRICE = 12999
QUOTE = "12GB+256GB"
DATE_DISPLAY = VALUES["正式发布/开售日期"]
PRICE_TEXT = "官方起售价 ¥12,999（12GB+256GB，华为 Mate 品牌盛典 2024.11.26 官方发布价；华为商城当前有促销，非当前售价）"


def detail_specs() -> list[dict]:
    return [
        {"group": "基本参数", "items": [
            ["产品名称", "HUAWEI Mate X6"], ["操作系统", "HarmonyOS 4.3"],
            ["首发参考价", f"¥{PRICE:,}（{QUOTE}，官方起售价）"], ["发布/开售", DATE_DISPLAY],
            ["进网设备型号", "ICL-AL10"],
        ]},
        {"group": "屏幕", "items": [["屏幕", VALUES["屏幕"]]]},
        {"group": "性能与存储", "items": [
            ["处理器", VALUES["处理器"]], ["容量组合", VALUES["容量组合"]],
        ]},
        {"group": "影像", "items": [
            ["后置摄像头", "5000万像素超光变摄像头（F1.4~F4.0光圈，OIS，RYYB）+ 4000万像素超广角（F2.2，RYYB）+ 4800万像素潜望式长焦微距（F3.0，OIS，RYYB）+ 150万多光谱通道红枫原色"],
            ["前置摄像头", "外屏单摄 800万像素（F2.4光圈）；内屏单摄 800万像素（F2.2光圈）"],
        ]},
        {"group": "电池与充电", "items": [["电池", VALUES["电池"]], ["充电", VALUES["充电"]]]},
        {"group": "尺寸与重量", "items": [["重量", VALUES["重量"]]]},
    ]


def main() -> int:
    data = json.loads(DB.read_text(encoding="utf-8"))
    records = data if isinstance(data, list) else data.get("phones", [])
    idx = {r.get("id"): i for i, r in enumerate(records)}
    rid = "hua-matex6"
    if rid not in idx:
        raise SystemExit("[中止] 库里找不到 hua-matex6")
    rec = records[idx[rid]]

    fa = []
    for fname, (frags, url) in FRAGS.items():
        t = load(url)
        for f in frags:
            nf = re.sub(r"\s+", " ", f).strip()
            if nf not in t:
                raise SystemExit(f"[中止] {rid} {fname} 片段未命中：{f!r}")
        ev = "；".join(frags)
        if fname == "处理器":
            ev += "（华为官网新加坡规格页原文；国行大陆规格页不列处理器条目，其余硬件与华为商城国行商品页逐项一致）"
        fa.append({
            "field": fname, "value": VALUES[fname], "valueAtAudit": VALUES[fname],
            "status": VERIFIED, "sourceUrl": url, "evidenceText": ev,
            "note": "已核（华为官方来源逐片段校验；快照落盘）",
        })

    specs = detail_specs()
    rec.update({
        "display": VALUES["屏幕"], "chip": VALUES["处理器"], "camera": VALUES["影像"],
        "battery": VALUES["电池"], "charging": VALUES["充电"], "weight": VALUES["重量"],
        "storage": VALUES["容量组合"],
        "storageOptions": ["12GB+256GB", "12GB+512GB", "16GB+1TB"],
        "priceCN": PRICE, "priceText": PRICE_TEXT,
        "selling": "分布式玄武架构，鸿蒙大屏 AI，红枫原色影像，7.93\"/6.45\" 双屏，麒麟 9020，5110mAh + 66W",
        "source": VMALL, "sourceName": "华为商城官方商品页（与华为官网新加坡规格页、华为 Mate 品牌盛典发布会页交叉核验）",
        "verified": True,
        "launchMonth": "2024-11", "launchDateDisplay": DATE_DISPLAY,
        "priceType": "official_launch_msrp",
        "dataNote": f"{TODAY} 提档复审：纠正此前只查大陆 consumer.huawei.com/cn 规格页而判定「处理器不可核」的结论；"
                    "华为商城官方商品页给出 6.45\"/7.93\" 双屏、F1.4~F4.0/F2.2/F3.0 光圈、5110mAh、66W、约239g、"
                    "12GB+256GB/512GB 与原价 ¥12999，华为官网新加坡规格页明确写 Kirin 9020（与国行一致），"
                    "华为官网发布会页确认 2024.11.26 与 ¥12999 起 → 9 项全官方已核，零豁免、零媒体价。",
        "announcementSource": LAUNCH, "priceSource": LAUNCH,
        "priceSourceName": "华为官网「华为 Mate 品牌盛典」发布会页（2024.11.26，￥12999 起）",
        "quoteTargetStorage": QUOTE,
        "quoteTargetStorageReason": "华为官网发布会页写 ¥12999 起，华为商城 12GB+256GB 版本原价 ¥12999，与该档一致。",
        "auditStatus": "verified", "priceAuditStatus": "verified",
        "parameterAuditStatus": "verified",
        "specSource": VMALL, "specSourceName": "华为商城官方商品页（参数表渲染原文）",
        "specFieldCount": sum(len(g["items"]) for g in specs), "specCollectedAt": TODAY,
        "specs": specs, "fieldAudit": fa,
        "fieldExemptions": [],
        "eligibleForRanking": True, "eligibleForRecommendation": True,
    })
    rec["auditNotes"] = list(rec.get("auditNotes") or []) + [
        f"{TODAY} 提档复审：华为商城官方商品页（vmall.com/product/10086843224230.html）渲染后给出屏幕/影像（含 F1.4~F4.0、F2.2、F3.0、F2.4、F2.2 光圈）/电池/充电/重量/容量组合 6 项国行官方原文",
        f"{TODAY} 处理器由华为官网新加坡规格页 consumer.huawei.com/sg/phones/mate-x6/specs/ 的「Kirin 9020, Octa-core」补齐（其余硬件与国行商城页逐项一致）；日期与价格取华为官网 Mate 品牌盛典页（2024.11.26、￥12999 起）",
        f"{TODAY} 档位 verified（9 项官方已核，零豁免、零媒体价），可参与排名与推荐",
    ]
    for k in ("blockedReason", "blockedCheckedAt"):
        rec.pop(k, None)

    (DETAIL / f"{rid}.json").write_text(
        json.dumps({"specs": specs, "fieldAudit": fa}, ensure_ascii=False, indent=2) + "\n",
        encoding="utf-8")
    DB.write_text(
        json.dumps(data, ensure_ascii=False, indent=2).replace("\n", "\r\n"),
        encoding="utf-8", newline="",
    )
    print(f"[OK] {rid} {rec['name']}：verified，¥{PRICE:,}（{QUOTE}，9 项全官方已核）")
    return 0


if __name__ == "__main__":
    sys.exit(main())
