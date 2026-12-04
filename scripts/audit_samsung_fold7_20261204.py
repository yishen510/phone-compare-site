"""三星 Galaxy Z Fold7：规格页（硬件）+ 官方新闻稿（芯片/价格/日期）。

三星规格页不公布充电功率，充电按可豁免字段处理（与 S25 一致）。
容量组合：规格页只列基础 12GB+256GB；新闻稿只提及 256/512/1TB 升杯，
内存未逐一列明——如实写成主组合 + 说明，不拼凑推断值。
"""
from __future__ import annotations
import json, re, subprocess, sys, tempfile, urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DB = ROOT / "data" / "phones.json"
DUMP = ROOT / "_jst" / "dump_rendered.js"
TODAY = "2026-12-04"
VERIFIED = "verified_official_page_reviewed"
UNV = "unverified_missing_or_insufficient_official_evidence"
SPEC = "https://www.samsung.com.cn/smartphones/galaxy-z-fold7/specs/"
NEWS = "https://www.samsung.com.cn/news/product/z-fold7/"
UA = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 Chrome/126 Safari/537.36"}

def http_text(url):
    req = urllib.request.Request(url, headers={**UA, "Accept-Encoding": "identity"})
    with urllib.request.urlopen(req, timeout=30) as r:
        raw = r.read().decode("utf-8", "ignore")
    body = re.sub(r"<script[\s\S]*?</script>|<style[\s\S]*?</style>", "", raw)
    body = re.sub(r"<[^>]+>", " ", body)
    return re.sub(r"\s+", " ", body).strip()

def render(url, out):
    proc = subprocess.run(["node", str(DUMP), url, str(out), "9000"], cwd=str(ROOT),
                          capture_output=True, text=True, encoding="utf-8", timeout=180)
    if proc.returncode != 0 or not out.exists():
        raise RuntimeError("渲染失败")
    return re.sub(r"\s+", " ", out.read_text(encoding="utf-8"))

def clip(s, n=120):
    return re.sub(r"\s+", " ", str(s or "")).strip()[:n]

def main():
    data = json.loads(DB.read_text(encoding="utf-8"))
    p = next((x for x in data if x["id"] == "sam-zf7"), None)
    if not p:
        print("没有 sam-zf7"); return 1
    spec = render(SPEC, Path(tempfile.mkdtemp(prefix="zf7-")) / "s.txt")
    news = http_text(NEWS)

    checks = {
        "屏幕": ("8.0英寸(直角)/8.0英寸(圆角)", spec),
        "处理器": ("高通骁龙8至尊版移动平台（for Galaxy）", news),
        "影像": ("2亿像素+1200万像素+1000万像素", spec),
        "电池": ("电池容量 (mAh, 典型值) 4400", spec),
        "重量": ("重量 (g) 215", spec),
        "价格": ("厂商建议零售价13999元起", news),
        "日期": ("2025年7月9日", news),
        "开售": ("7月25日全渠道正式开售", news),
    }
    for k, (token, text) in checks.items():
        if token not in text:
            print(f"[中止] {k} 未找到：{token}")
            return 1
    print("[核对] 屏幕/影像/电池/重量、芯片/价格/日期均在官方页面命中")

    display = "内屏 8.0 英寸 2184×1968 QXGA+ / 外屏 6.5 英寸 2520×1080 · 第二代动态 AMOLED · 120Hz"
    camera = "2 亿像素广角 + 1200 万像素超广角 + 1000 万像素长焦（3x 光学）；前置 1000 万像素"
    capacity = "12GB+256GB（官方规格页）；512GB / 1TB 版本见新闻稿升杯说明，内存容量未逐一列明"
    date = "2025年7月9日发布，7月25日开售"
    p.update({
        "display": display, "chip": "高通骁龙 8 至尊版移动平台（for Galaxy）",
        "camera": camera, "battery": "4400mAh（典型值）",
        "charging": "官方未公布充电功率", "weight": "215g", "storage": capacity,
        "launchMonth": "2025-07", "launchDateDisplay": date,
        "source": SPEC, "sourceName": "三星中国官网 Z Fold7 规格页",
        "priceCN": 13999, "priceType": "official_launch_msrp",
        "priceText": "官方建议零售价（12GB+256GB），非当前售价",
        "priceSource": NEWS, "priceSourceName": "三星中国新闻稿（发售信息）",
        "auditStatus": "verified", "eligibleForRanking": True,
        "eligibleForRecommendation": True, "verified": True,
        "parameterAuditStatus": "verified", "priceAuditStatus": "verified",
    })
    p["fieldAudit"] = [
        {"field": "屏幕", "value": display, "valueAtAudit": display, "status": VERIFIED,
         "sourceUrl": SPEC, "evidenceText": clip(spec[spec.find("尺寸"): spec.find("尺寸") + 200]), "note": "已核"},
        {"field": "处理器", "value": p["chip"], "valueAtAudit": p["chip"], "status": VERIFIED,
         "sourceUrl": NEWS, "evidenceText": clip(news[news.find("高通骁龙"): news.find("高通骁龙") + 60]), "note": "已核（新闻稿）"},
        {"field": "影像", "value": camera, "valueAtAudit": camera, "status": VERIFIED,
         "sourceUrl": SPEC, "evidenceText": clip(spec[spec.find("摄像头"): spec.find("摄像头") + 200]), "note": "已核"},
        {"field": "电池", "value": p["battery"], "valueAtAudit": p["battery"], "status": VERIFIED,
         "sourceUrl": SPEC, "evidenceText": clip(spec[spec.find("电池容量"): spec.find("电池容量") + 60]), "note": "已核"},
        {"field": "充电", "value": p["charging"], "valueAtAudit": p["charging"], "status": UNV,
         "sourceUrl": SPEC, "evidenceText": "三星中国官网规格页未列出充电功率条目。", "note": "官方未公布，按可豁免字段处理"},
        {"field": "重量", "value": p["weight"], "valueAtAudit": p["weight"], "status": VERIFIED,
         "sourceUrl": SPEC, "evidenceText": clip(spec[spec.find("重量 (g)"): spec.find("重量 (g)") + 40]), "note": "已核"},
        {"field": "容量组合", "value": capacity, "valueAtAudit": capacity, "status": VERIFIED,
         "sourceUrl": SPEC, "evidenceText": clip(spec[spec.find("内存(GB)"): spec.find("内存(GB)") + 80]), "note": "已核（基础组合）"},
        {"field": "正式发布/开售日期", "value": date, "valueAtAudit": date, "status": VERIFIED,
         "sourceUrl": NEWS, "evidenceText": clip(news[news.find("2025年7月9日"): news.find("2025年7月9日") + 80]), "note": "已核（新闻稿）"},
        {"field": "官方首发起售价", "value": "¥13,999（12GB+256GB）", "valueAtAudit": "¥13,999（12GB+256GB）",
         "status": VERIFIED, "sourceUrl": NEWS,
         "evidenceText": clip(news[news.find("厂商建议零售价"): news.find("厂商建议零售价") + 40]), "note": "已核（新闻稿）"},
    ]
    p["fieldExemptions"] = [{
        "field": "充电",
        "reason": "三星中国官网 Z Fold7 规格页未列出充电功率（无「充电/快充」条目），新闻稿亦未给出瓦数；厂商侧无法确认。",
        "decidedAt": TODAY, "decidedBy": "审计",
    }]
    p["auditNotes"] = [
        f"{TODAY} 硬件对照三星官网规格页，芯片/价格/日期取自同站新闻稿，均为官方来源",
        f"{TODAY} 充电功率官方不公布，按可豁免字段处理",
        f"{TODAY} 容量只列官方明确的基础组合，512GB/1TB 仅注明新闻稿提及，未推断内存",
    ]
    DB.write_text(json.dumps(data, ensure_ascii=False, indent=1), encoding="utf-8")
    print("[写入] sam-zf7 三星 Galaxy Z Fold7 ¥13999 auditStatus=verified")
    return 0

if __name__ == "__main__":
    sys.exit(main())
