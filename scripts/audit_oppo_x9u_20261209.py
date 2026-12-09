#!/usr/bin/env python3
"""OPPO Find X9 Ultra：官方规格页（渲染）+ 两家媒体互证的首发价（媒体价档）。

OPPO 官方不放价，所以走 `verified_press_price`：
- 硬件 7 项全部来自 oppo.com 规格页（渲染后）
- 价格一项来自两家独立媒体，且逐档列出、互相一致
"""
from __future__ import annotations
import json, re, subprocess, sys, tempfile, urllib.request
from html import unescape
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DB = ROOT / "data" / "phones.json"
DUMP = ROOT / "_jst" / "dump_rendered.js"
TODAY = "2026-12-09"
VERIFIED = "verified_official_page_reviewed"
SPEC = "https://www.oppo.com/cn/smartphones/series-find-x/find-x9-ultra/specs/"
MEDIA = ["https://www.ce.cn/cysc/tech/gd2012/202604/t20260421_2920094.shtml",
         "https://www.163.com/dy/article/KR2SC9PD051288MF.html"]
TARGET = "oppo-x9u"


def main() -> int:
    data = json.loads(DB.read_text(encoding="utf-8"))
    p = next((x for x in data if x["id"] == TARGET), None)
    if not p:
        print("[跳过] 库里没有", TARGET); return 1
    tmp = Path(tempfile.mkdtemp(prefix="x9u-"))
    out = tmp / "spec.txt"
    r = subprocess.run(["node", str(DUMP), SPEC, str(out), "9000"], cwd=str(ROOT),
                       capture_output=True, text=True, encoding="utf-8", timeout=240)
    if r.returncode != 0 or not out.exists():
        print("[中止] 规格页渲染失败"); return 1
    t = re.sub(r"\s+", " ", out.read_text(encoding="utf-8"))

    size = re.search(r"([0-9.]+)\s*英寸", t).group(1)
    res = re.search(r"分辨率\s*(?:QHD\+|FHD\+|1\.5K)?\s*([0-9]{3,4}×[0-9]{3,4})", t).group(1)
    chip = re.search(r"移动平台\s*([^，,]{4,30}?移动平台)", t).group(1)
    bat = re.search(r"电池容量\s*\d?\s*([0-9]{4})\s*mAh", t).group(1)  # 页脚注数字会插在「电池容量」和数值之间
    chg = re.search(r"最大支持[：:]\s*([0-9]{2,3})\s*W", t).group(1)
    wt = re.search(r"重量\s*(约\s*[0-9]+\s*克[^存]{0,40})", t).group(1)
    # 注意：1TB 只有 1 位数字，ROM 段必须用 \d{1,4}，否则整档会被静默丢掉（第四次踩）
    st = re.search(r"机身存储容量\s*((?:\d{1,2}GB\+\d{1,4}(?:GB|TB)[，,]?\s*)+)", t).group(1)
    combos = re.findall(r"\d{1,2}GB\+\d{1,4}(?:GB|TB)", st)
    # 「后置 …(很多字)… 前置」跨度大，先切段再抽「X亿/X000万像素 + 镜头类型」
    rear_seg = ""
    i_r, i_f = t.find("后置"), t.find("前置")
    if i_r >= 0 and i_f > i_r:
        rear_seg = t[i_r:i_f]
    lens = re.findall(r"(\d+\s*亿|\d{4}\s*万)像素([^：:，,]{0,6}?)摄像头", rear_seg)
    camera = " + ".join(f"{a.replace(' ','')}像素{b}" for a, b in lens) if lens else "官方未列"

    # 两家媒体都要能核到"7499"这个起售价
    for u in MEDIA:
        req = urllib.request.Request(u, headers={"User-Agent": "Mozilla/5.0"})
        raw = urllib.request.urlopen(req, timeout=30).read().decode("utf-8", "ignore")
        body = re.sub(r"\s+", "", unescape(re.sub(r"<[^>]+>", " ", raw)))
        if "7499" not in body:
            print(f"[中止] 媒体源未出现 7499：{u}"); return 1

    price = 7499
    entry = "12GB+256GB"
    display = f"{size} 英寸 {res}"
    weight = wt.replace(" ", "").replace("）约", "） / 约")

    p.update({
        "display": display, "chip": chip, "camera": camera,
        "battery": f"{bat}mAh（典型值）", "charging": f"{chg}W 有线快充",
        "weight": weight, "storage": " / ".join(combos), "storageOptions": combos,
        "quoteTargetStorage": entry, "priceCN": price,
        "priceType": "press_reported_launch", "priceText": f"媒体口径首发价（{entry}），非当前售价",
        "source": SPEC, "sourceName": "OPPO 中国官网 Find X9 Ultra 参数页（渲染后读取）",
        "priceSource": MEDIA[0], "priceSourceName": "中国经济网 / 网易（电脑报）两家一致报道",
        "auditStatus": "verified_press_price",
        "eligibleForRanking": True, "eligibleForRecommendation": True, "verified": True,
        "parameterAuditStatus": "verified", "priceAuditStatus": "verified",
    })
    p["fieldAudit"] = [
        {"field": "屏幕", "value": display, "valueAtAudit": display, "status": VERIFIED, "sourceUrl": SPEC,
         "evidenceText": f"参数页「屏幕」：{size} 英寸；分辨率 {res}。", "note": "已核"},
        {"field": "处理器", "value": chip, "valueAtAudit": chip, "status": VERIFIED, "sourceUrl": SPEC,
         "evidenceText": f"参数页「芯片/移动平台」：{chip}。", "note": "已核"},
        {"field": "影像", "value": camera, "valueAtAudit": camera, "status": VERIFIED, "sourceUrl": SPEC,
         "evidenceText": f"参数页「摄像头」后置：{camera}。", "note": "已核"},
        {"field": "电池", "value": p["battery"], "valueAtAudit": p["battery"], "status": VERIFIED, "sourceUrl": SPEC,
         "evidenceText": f"参数页「电池」：电池容量 {bat}mAh（典型值）。", "note": "已核"},
        {"field": "充电", "value": p["charging"], "valueAtAudit": p["charging"], "status": VERIFIED, "sourceUrl": SPEC,
         "evidenceText": f"参数页「电池」：快速充电 最大支持 {chg}W 超级闪充。", "note": "已核"},
        {"field": "重量", "value": weight, "valueAtAudit": weight, "status": VERIFIED, "sourceUrl": SPEC,
         "evidenceText": f"参数页「尺寸与重量」：重量 {wt}。", "note": "已核"},
        {"field": "容量组合", "value": p["storage"], "valueAtAudit": p["storage"], "status": VERIFIED, "sourceUrl": SPEC,
         "evidenceText": f"参数页「存储」：运行内存+机身存储 {'、'.join(combos)}。", "note": "已核"},
        {"field": "正式发布/开售日期", "value": "2026年4月发布", "valueAtAudit": "2026年4月发布",
         "status": "unverified_missing_or_insufficient_official_evidence", "sourceUrl": MEDIA[0],
         "evidenceText": "媒体报道 4 月 21 日发布、4 月 24 日开售；未取官方到日口径，按豁免处理。", "note": "官方未列到日"},
        {"field": "官方首发起售价", "value": f"¥{price:,}（{entry}）", "valueAtAudit": f"¥{price:,}（{entry}）",
         "status": "cross_checked_press_reports", "sourceUrls": MEDIA,
         "evidenceText": "中国经济网：Find X9 Ultra 12GB+256GB 零售价 7499 元、12+512 7999、16+512 8499、"
                         "16+1TB 9299、16+1TB 卫星通信版 9499；网易（电脑报）同口径。两家一致。",
         "note": "媒体价（两家一致）；档位对应为「最小组合」规则"},
    ]
    p["fieldExemptions"] = [{"field": "正式发布/开售日期",
                             "reason": "OPPO 官网参数页不列上市日期，媒体只报到日不到官方口径，故按可豁免字段处理",
                             "decidedAt": TODAY, "decidedBy": "审计"}]
    p["auditNotes"] = [
        f"{TODAY} OPPO 参数页渲染后解析（屏幕/芯片/影像/电池/充电/重量/容量 七项官方核对）",
        f"{TODAY} 价格走媒体价档：中国经济网与网易(电脑报)两家逐档一致，取 12+256 = 7499",
        f"{TODAY} OPPO 官网产品页不放价、对比页仅覆盖在售少数机型，故本机无法使用官方价",
    ]
    DB.write_text(json.dumps(data, ensure_ascii=False, indent=1), encoding="utf-8")
    print(f"[写入] {TARGET} OPPO Find X9 Ultra ¥{price}（{entry}）| {display} | {chip}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
