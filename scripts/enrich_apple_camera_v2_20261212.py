"""统一重建 Apple 全部机型的影像字段（2026-12-12，v2 抽取器）。

为什么要有 v2：
  前两批用的抽取器（v1）有三处结构性缺陷，在这批页面上暴露了：
    ① 把含「功能」两字的行排除出「镜头」，结果主摄/长焦行因为含「防抖功能」被误杀，
       而主摄又被「防抖」规则二次捡回，排到超广角后面 —— 长焦就这么丢了（14 Pro Max、15 Pro）
    ② 只认「万像素」开头的镜头行，13 Pro 系的「广角：ƒ/1.5 光圈」（iPhone 的主摄就叫广角）被漏
    ③ 前置只在「摄像头」块**之前**找「原深感摄像头」，而 13 Pro Max 的这一段在页尾，
       于是 13 系/13 Pro 系的前置全部丢失

v2 的规则（都从页面原文来，不猜）：
  镜头行 = 含「光圈」或「毫米焦距」，且不是「可自定义的默认镜头焦距」这种功能项；
  排序：主摄/广角 → 超广角 → 长焦 → 其余，保证主摄在首位；
  防抖：只在没有镜头行自带防抖时，才单列一条；
  前置：全页找「原深感摄像头」，往后 4 行内取带像素/光圈的那一行。

回归闸门（关键）：旧串里出现过的镜头词（主摄/广角/超广角/长焦/微距/前置）新串必须一个不少，
否则中止不写盘 —— 「补细节」不能变成「丢规格」。

用法：python scripts/enrich_apple_camera_v2_20261212.py [--apply]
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
CACHE = ROOT / "_huawei_probe" / "apple_spec_pages"
CACHE.mkdir(parents=True, exist_ok=True)

TODAY = "2026-12-12"
UA = ("Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
      "(KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36")

# id -> (support 页, 期望机型名)。期望名用于身份闸门，防止 ID 串档。
TARGETS = {
    "apple-18p": ("https://support.apple.com/zh-cn/148590", "iPhone 18 Pro"),
    "apple-18pm": ("https://support.apple.com/zh-cn/148591", "iPhone 18 Pro Max"),
    "apple-17pm": ("https://support.apple.com/zh-cn/125091", "iPhone 17 Pro Max"),
    "apple-17p": ("https://support.apple.com/zh-cn/125090", "iPhone 17 Pro"),
    "apple-16pm": ("https://support.apple.com/zh-cn/121032", "iPhone 16 Pro Max"),
    "apple-16p": ("https://support.apple.com/zh-cn/121031", "iPhone 16 Pro"),
    "apple-15pm": ("https://support.apple.com/zh-cn/111828", "iPhone 15 Pro Max"),
    "apple-15p": ("https://support.apple.com/zh-cn/111829", "iPhone 15 Pro"),
    "apple-14pm": ("https://support.apple.com/zh-cn/111846", "iPhone 14 Pro Max"),
    "apple-14p": ("https://support.apple.com/zh-cn/111849", "iPhone 14 Pro"),
    "apple-13p": ("https://support.apple.com/zh-cn/111870", "iPhone 13 Pro Max"),
    "apple-13-pro": ("https://support.apple.com/zh-cn/111871", "iPhone 13 Pro"),
    "apple-17": ("https://support.apple.com/zh-cn/125089", "iPhone 17"),
    "apple-air": ("https://support.apple.com/zh-cn/125092", "iPhone Air"),
    "apple-16": ("https://support.apple.com/zh-cn/121029", "iPhone 16"),
    "apple-16p_": ("", ""),  # 占位，避免误用（16 Pro 已在上面）
    "apple-z21052104329": ("https://support.apple.com/zh-cn/121030", "iPhone 16 Plus"),
    "apple-15": ("https://support.apple.com/zh-cn/111831", "iPhone 15"),
    "apple-15plus": ("https://support.apple.com/zh-cn/111830", "iPhone 15 Plus"),
    "apple-14": ("https://support.apple.com/zh-cn/111850", "iPhone 14"),
    "apple-14plus": ("https://support.apple.com/zh-cn/111854", "iPhone 14 Plus"),
    "apple-13": ("https://support.apple.com/zh-cn/111872", "iPhone 13"),
    "apple-13mini": ("https://support.apple.com/zh-cn/111873", "iPhone 13 mini"),
    "apple-17e": ("https://support.apple.com/zh-cn/126470", "iPhone 17e"),
    "apple-16e": ("https://support.apple.com/zh-cn/122208", "iPhone 16e"),
}
TARGETS.pop("apple-16p_", None)

# iPhone Duo 是折叠机，规格不在 support 库，官方规格页在 apple.com.cn，页面是静态 HTML，
# 结构与 support 页一致，同一套解析器可用。
TARGETS["apple-duo"] = ("https://www.apple.com.cn/iphone-duo/specs/", "iPhone Duo")

KEYWORDS = ("主摄", "广角", "超广角", "长焦", "微距", "前置")


def fetch(url: str) -> str:
    # 缓存名带完整 URL 的摘要：support 页只有数字 ID，apple.com.cn 页只有 slug，
    # 只用末段会让 .../specs/ 撞名。
    key = re.sub(r"[^0-9A-Za-z]+", "_", url).strip("_")[-90:] + ".html"
    p = CACHE / key
    if not p.exists() or p.stat().st_size < 5000:
        req = urllib.request.Request(url, headers={"User-Agent": UA})
        p.write_bytes(urllib.request.urlopen(req, timeout=30).read())
    return p.read_bytes().decode("utf-8", "ignore")


def lines_of(h: str) -> list[str]:
    t = re.sub(r"<script[\s\S]*?</script>", " ", h)
    t = re.sub(r"<[^>]*>", "\n", t)
    t = html.unescape(t)
    return [re.sub(r"\s+", " ", x).strip().replace("\xa0", " ") for x in t.split("\n") if x.strip()]


def og_title(h: str) -> str:
    m = re.search(r'<meta[^>]+property="og:title"[^>]*content="([^"]*)"', h)
    return (m.group(1) if m else "").replace("\xa0", " ").strip()


def is_lens(x: str) -> bool:
    if len(x) > 220:
        return False
    if "光圈" not in x and "毫米焦距" not in x:
        return False
    # 「可自定义的默认镜头焦距」「Pro 级控制选项，可调节镜头光圈」「3 倍光学变焦 (放大)」
    # 这类带「光圈/焦距」字样的功能项不是镜头，必须排掉。
    if any(w in x for w in ("可自定义", "控制选项", "可调节", "直方图", "变焦范围")):
        return False
    return True


def focal_mm(x: str) -> int:
    m = re.match(r"[\d\.\s万千像素融合式主摄超广角长焦：]+?(\d{2,3})\s*毫米", x)
    if m:
        return int(m.group(1))
    m = re.search(r"(\d{2,3})\s*毫米焦距", x)
    return int(m.group(1)) if m else 0


def classify(x: str) -> tuple[int, bool]:
    """返回 (排序档, 是否主摄)。iPhone 的主摄在页面里有三种写法：
    「4800 万像素主摄」「广角」（13 Pro 系）「4800 万像素融合式：」（16 Pro Max），
    最后一种没有「主摄」二字，靠 24/26 毫米焦距认，不靠猜。"""
    head = x[:26]
    if "超广角" in head:
        return 1, False
    if "长焦" in head:
        return 2, False
    if "主摄" in head or head.startswith("广角"):
        return 0, True
    mm = focal_mm(x)
    if 20 <= mm <= 30:
        return 0, True
    return 3, False


def camera_v2(lines: list[str]) -> tuple[str, str]:
    idx = [k for k, x in enumerate(lines) if x == "摄像头"]
    if not idx:
        raise SystemExit("[中止] 页面没有独立的「摄像头」标题")
    i = idx[0]
    j = next((k for k in range(i + 1, min(i + 130, len(lines))) if lines[k].startswith("视频拍摄")), i + 60)
    block = lines[i + 1 : j]

    k0 = next((n for n, x in enumerate(block) if is_lens(x)), len(block))
    # 首个镜头行之前的所有碎片拼成系统名（17e 会被切成「4800 万像素」「融合式」「摄像头系统」三行）
    head = "".join(block[:k0]).strip()

    raw = [x for x in block if is_lens(x)]
    # 「同时支持 1200 万像素 2 倍长焦功能」这类是同一颗长焦的裁切模式，
    # 机型已经有真正的长焦镜头时就不重复列（原文完整保留在 evidenceText 里），
    # 否则 18 Pro 这种会撑到 500 字以上，卡片只显示得下开头几十字。
    has_real_tele = any("长焦" in x[:26] and not x.startswith("同时支持") for x in raw)
    if has_real_tele:
        raw = [x for x in raw if not x.startswith("同时支持")]

    ranked = sorted(((classify(x), x) for x in raw), key=lambda t: t[0][0])
    seen, lens = set(), []
    for (rank, is_main), x in ranked:
        if x in seen:
            continue
        seen.add(x)
        # 16 Pro Max 这类页面把主摄写成「4800 万像素融合式：24 毫米」，没有「主摄」二字。
        # 按页面自己的写法补成「融合式主摄：」，只加一个词，不动任何数值。
        if is_main and "主摄" not in x[:26] and not x.startswith("广角"):
            if "融合式：" in x:
                x = x.replace("融合式：", "融合式主摄：", 1)
            else:
                x = "主摄 " + x
        lens.append(x)
    lens = lens[:5]

    stab = []
    if not any("防抖" in x for x in lens):
        cand = [x for x in block if "防抖" in x and "视频" not in x and len(x) <= 80]
        stab = cand[:1]

    front = ""
    # 旧页面（13–16 系）把前置那一段叫「原深感摄像头」，17 系起改叫「前置摄像头」，
    # 两种标题都认；取标题后 4 行内第一个带像素/光圈的行。
    fk = next((k for k, x in enumerate(lines)
               if x.startswith("原深感摄像头") or x == "前置摄像头"), None)
    if fk is not None:
        for k in range(fk + 1, min(fk + 5, len(lines))):
            if "万像素" in lines[k] or "光圈" in lines[k]:
                front = lines[k]
                break

    parts = ([head] if head else []) + lens + stab
    if front:
        parts.append(f"前置 {front}")
    text = "；".join(p for p in parts if p)
    ev = "技术规格「摄像头」段原文：" + "｜".join(parts + ([f"原深感：{front}"] if front else []))
    return text, ev


def main() -> int:
    apply_now = "--apply" in sys.argv
    records = json.loads(CATALOG.read_text(encoding="utf-8"))
    by_id = {r.get("id"): r for r in records}
    staged = []

    for rid, (url, expect) in TARGETS.items():
        r = by_id.get(rid)
        if not r:
            print(f"[跳过] 库里没有 {rid}")
            continue
        raw = fetch(url)
        title = og_title(raw)
        if not title.startswith(expect) or "技术规格" not in title:
            raise SystemExit(f"[中止] {rid} 打开的页面是「{title}」，与期望「{expect}」不符")

        new, ev = camera_v2(lines_of(raw))
        old = r.get("camera") or ""

        # 内容闸门
        if "万像素" not in new or "光圈" not in new:
            raise SystemExit(f"[中止] {rid} 抽出的串缺像素或光圈：{new[:80]}")
        # 回归闸门：旧串的镜头词一个不能少
        lost = [k for k in KEYWORDS if k in old and k not in new]
        if lost:
            raise SystemExit(f"[中止] {rid} 新串丢了镜头词 {lost}\n  旧：{old}\n  新：{new}")

        if new == old:
            print(f"[同] {rid} 无变化")
            continue
        staged.append((rid, r, old, new, ev, url))

    for rid, r, old, new, ev, url in staged:
        print("=" * 70)
        print(f"{rid}  ({len(old)} → {len(new)} 字)")
        print(f"  旧：{old}")
        print(f"  新：{new}")
        if not apply_now:
            continue
        r["camera"] = new
        for f in r.get("fieldAudit") or []:
            if f.get("field") == "影像":
                f["value"] = new
                f["valueAtAudit"] = new
                f["evidenceText"] = ev
                f["sourceUrl"] = url
        r["auditNotes"] = (r.get("auditNotes") or []) + [
            f"{TODAY} 影像字段按官方技术规格页「摄像头」段重建为「系统名＋各镜头焦距/光圈＋防抖＋前置」，"
            f"旧串「{old[:30]}…」不含长焦/前置，本轮补齐；来源页未变（{url}）"]

    if apply_now:
        CATALOG.write_text(json.dumps(records, ensure_ascii=False, indent=2), encoding="utf-8")
        print(f"\n已写盘，共更新 {len(staged)} 台")
    else:
        print(f"\n[预演] 将更新 {len(staged)} 台；加 --apply 写盘")
    return 0


if __name__ == "__main__":
    sys.exit(main())
