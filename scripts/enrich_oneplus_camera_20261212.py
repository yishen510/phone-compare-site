"""修 4 台「官方未列」的一加影像字段（2026-12-12）。

现状：op-11 / 一加 9 / 一加 9 Pro / Ace 3 的 camera 字段写的是「官方未列」，
但这四台的官网 specs 页镜头参数列得很全（ƒ 值、等效焦距、镜片数、OIS）。
「官方未列」是错的，属于抽数时页面结构没认出来就默认填了占位。

一加官网 specs 页有两种写法，本脚本都认：
  行式（一加 11 / Ace 3）：
      主摄像头：5000 万像素，全像素全向对焦；f/1.8；FOV 84°；6P 镜头；支持 AF…OIS 光学防抖。
  键值式（一加 9 / 9 Pro）：
      后置主摄像头
      传感器：Sony IMX689
      像素：4800 万像素
      等效焦距：23mm
      光圈： ƒ/1.8 大光圈

输出口径与站内其它机型一致：「<像素>主摄/超广角/长焦，f/x.x，等效焦距 ..mm」；前置单列。
"""
from __future__ import annotations

import html
import json
import re
import sys
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
CATALOG = ROOT / "data" / "phones.json"
CACHE = ROOT / "_huawei_probe" / "oneplus_specs"
CACHE.mkdir(parents=True, exist_ok=True)
TODAY = "2026-12-12"
UA = ("Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
      "(KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36")

TARGETS = {
    "op-11": ("https://www.oneplus.com/cn/11/specs", "一加 11"),
    "oneplus-z13651364201": ("https://www.oneplus.com/cn/9/specs", "一加 9"),
    "oneplus-z13271326868": ("https://www.oneplus.com/cn/9-pro/specs", "一加 9 Pro"),
    "oneplus-ace-3": ("https://www.oneplus.com/cn/ace-3/specs", "一加 Ace 3"),
}

LABELS = {
    "后置主摄像头": "主摄", "主摄像头": "主摄",
    "超广角摄像头": "超广角", "后置超广角摄像头": "超广角",
    "长焦摄像头": "长焦", "后置长焦摄像头": "长焦",
    "潜望式长焦摄像头": "长焦",
    "微距摄像头": "微距", "人像摄像头": "人像",
}


def fetch(url: str) -> str:
    key = re.sub(r"[^0-9A-Za-z]+", "_", url).strip("_")[-80:] + ".html"
    p = CACHE / key
    if not p.exists() or p.stat().st_size < 5000:
        req = urllib.request.Request(url, headers={"User-Agent": UA})
        p.write_bytes(urllib.request.urlopen(req, timeout=30).read())
    return p.read_bytes().decode("utf-8", "ignore")


def lines_of(h: str) -> list[str]:
    t = re.sub(r"<script[\s\S]*?</script>", " ", h)
    t = re.sub(r"<[^>]+>", "\n", t)
    t = html.unescape(t)
    return [re.sub(r"\s+", " ", x).strip() for x in t.split("\n") if x.strip()]


def fnum(s: str) -> str:
    m = re.search(r"[ƒf]\s*/?\s*([\d.]+)", s)
    return f"f/{m.group(1)}" if m else ""


def px(s: str) -> str:
    m = re.search(r"(\d{3,4})\s*万像素", s)
    return f"{m.group(1)} 万像素" if m else ""


def mm(s: str) -> str:
    m = re.search(r"(?:等效焦距|焦距)[：: ]*([\d.]+\s*(?:mm|毫米))", s)
    return m.group(1).replace("mm", "mm") if m else ""


def glasses(s: str) -> str:
    m = re.search(r"(\d)\s*P", s)
    return f"{m.group(1)}P 镜头" if m else ""


def parse(lines: list[str]) -> tuple[str, str]:
    # 相机段：从「相机」标题到「前置摄像头」，前置之后到「影音/电池/网络」
    i = next((k for k, x in enumerate(lines) if x in ("相机", "影像")), None)
    if i is None:
        raise SystemExit("[中止] 页面没有「相机」段")
    fk = next((k for k in range(i, min(i + 90, len(lines))) if lines[k] in ("前置摄像头", "前置")), None)
    end_rear = fk if fk else i + 60
    end_all = next((k for k in range(end_rear, min(end_rear + 40, len(lines)))
                    if lines[k] in ("影音", "电池与充电", "网络与连接", "尺寸与重量")), end_rear + 20)

    rear, cur = [], None
    for x in lines[i + 1 : end_rear]:
        lab = LABELS.get(x.rstrip("：:"))
        if lab:
            cur = {"type": lab, "px": "", "f": "", "mm": "", "g": "", "extra": ""}
            rear.append(cur)
            continue
        # 行式：主摄像头：5000 万像素，…；f/1.8；…
        m = re.match(r"^(后置)?(主摄像头|超广角摄像头|长焦摄像头|潜望式长焦摄像头|人像摄像头|微距摄像头)[：:](.+)$", x)
        if m:
            body = m.group(3)
            cur = {"type": LABELS[m.group(2)], "px": px(body), "f": fnum(body),
                   "mm": mm(body), "g": glasses(body), "extra": ""}
            if "OIS" in body:
                cur["extra"] = "OIS 光学防抖"
            rear.append(cur)
            continue
        if cur is None:
            continue
        # 键值行补充
        if x.startswith("像素"):
            cur["px"] = cur["px"] or px(x)
        elif x.startswith("光圈"):
            cur["f"] = cur["f"] or fnum(x)
        elif x.startswith("等效焦距"):
            cur["mm"] = cur["mm"] or mm(x)
        elif x.startswith("镜头片数"):
            cur["g"] = cur["g"] or glasses(x)

    front = ""
    if fk:
        part = lines[fk + 1 : end_all]
        p = next((px(x) for x in part if px(x)), "")
        f = next((fnum(x) for x in part if fnum(x)), "")
        if p:
            front = f"前置 {p}" + (f"，{f}" if f else "")

    parts = []
    for l in rear:
        if not l["px"]:
            continue
        seg = [l["px"] + l["type"]]
        if l["f"]:
            seg.append(l["f"])
        if l["mm"]:
            seg.append(f"等效焦距 {l['mm']}")
        if l["g"]:
            seg.append(l["g"])
        if l["extra"]:
            seg.append(l["extra"])
        parts.append("，".join(seg))
    text = "；".join(parts)
    if front:
        text += f"；{front}"
    ev = "官网规格页「相机」段原文：" + "｜".join(x for x in lines[i + 1 : end_all] if x not in ("-->",))
    return text, ev


def x_start(s: str, pre: str) -> bool:
    return s.startswith(pre)


def main() -> int:
    apply_now = "--apply" in sys.argv
    recs = json.loads(CATALOG.read_text(encoding="utf-8"))
    by = {r["id"]: r for r in recs}
    staged = []
    for rid, (url, expect) in TARGETS.items():
        r = by.get(rid)
        if not r or r.get("name") != expect:
            raise SystemExit(f"[中止] {rid} 与库内机型名不符：{r and r.get('name')} != {expect}")
        text, ev = parse(lines_of(fetch(url)))
        if "万像素" not in text or "f/" not in text:
            raise SystemExit(f"[中止] {rid} 抽出的串不合格：{text[:80]}")
        if text == r.get("camera"):
            print(f"[同] {rid}")
            continue
        staged.append((rid, r, text, ev, url))

    for rid, r, text, ev, url in staged:
        print("=" * 66)
        print(f"{rid}  旧：{r.get('camera')}")
        print(f"        新：{text}")
        if not apply_now:
            continue
        old = r.get("camera")
        r["camera"] = text
        for f in r.get("fieldAudit") or []:
            if f.get("field") == "影像":
                f["value"] = text
                f["valueAtAudit"] = text
                f["evidenceText"] = ev[:1200]
                f["sourceUrl"] = url
        r["auditNotes"] = (r.get("auditNotes") or []) + [
            f"{TODAY} 影像字段原为占位串「{old}」，与官网规格页「相机」段不符（页面列明 ƒ 值/等效焦距/镜片数），"
            f"按同一来源页重建，来源未变（{url}）"]

    if apply_now:
        CATALOG.write_text(json.dumps(recs, ensure_ascii=False, indent=2), encoding="utf-8")
        print(f"\n已写盘 {len(staged)} 台")
    else:
        print(f"\n[预演] {len(staged)} 台；加 --apply 写盘")
    return 0


if __name__ == "__main__":
    sys.exit(main())
