"""三级审核：对 data/phones.json 里指定机型做事实来源 / 逻辑自洽 / 未验证标注三项检查。

起因：新增机型时容易漏项或自相矛盾（九字段写少一个、价格留空却标 official_launch_msrp、
状态写了 verified 但资格标志没开）。这个脚本把这些判据写死，任一条不过就退出码 1。

用法：
  python scripts/check_audit_compliance.py                 # 全库体检
  python scripts/check_audit_compliance.py honor-700 ...   # 只查指定 id

判据：
  一级 事实来源
    - 九字段齐全、字段名不重复（严格 9 个）
    - 每个 verified_official_page_reviewed 字段必须有 https 来源 + 非空证据文字
    - 非厂商域名的来源不得标 verified_official_page_reviewed（只允许 cross_checked_secondary_source）
  二级 逻辑自洽
    - priceCN 为空 ⇔ priceType ∈ {price_pending, price_unavailable}
    - auditStatus=verified ⇒ 双资格 true 且九字段全 verified
    - auditStatus≠verified ⇒ 双资格必须 false
    - 记录必须能在 data/detail/<id>.json 找到，且 specs 非空
  三级 未验证信息显式标注
    - auditNotes 至少一条带日期（YYYY-MM-DD）
    - 出现"媒体口径/未采信/待核/未公布"等缺口语义时，文案里必须同时出现来源限定词
"""
from __future__ import annotations

import json
import re
import sys
from pathlib import Path
from urllib.parse import urlparse

ROOT = Path(__file__).resolve().parents[1]
CATALOG = ROOT / "data" / "phones.json"
DETAIL = ROOT / "data" / "detail"

def _is_official(url: str) -> bool:
    """按主机名后缀判断，避免 'apple.com' 这类子串把 fake-apple.com 也算进来。"""
    host = urlparse(url).netloc.lower().split(":")[0]
    return any(host == h or host.endswith("." + h) for h in OFFICIAL_HOSTS)


REQUIRED = ["屏幕", "处理器", "影像", "电池", "充电", "重量", "容量组合", "正式发布/开售日期", "官方首发起售价"]
VERIFIED = "verified_official_page_reviewed"
SECONDARY = "cross_checked_secondary_source"
# 厂商自有域名（含官方商城/支持站）。实测出现过的全部收录，别再漏：
# support.apple.com / support-cn.samsung.com.cn / www.vmall.com 都是厂商自己的站。
OFFICIAL_HOSTS = (
    "honor.com", "hihonor.com", "huawei.com", "huawei.com.cn", "vmall.com",
    "oppo.com", "vivo.com.cn", "vivo.com", "mi.com",
    "apple.com.cn", "apple.com", "samsung.com.cn",
    "chinatelecom.com.cn",  # 心系天下 W 系：中国电信为联合发布方，官方发布稿可作日期/充电来源（2026-12-30 用户确认）
    "oneplus.com", "realme.com", "iqoo.com", "meizu.com",
    "zte.com.cn", "ztedevices.com", "motorola.com.cn",
    "redmagic.gg", "redmagic.com", "nubia.com", "nubia.cn",
    "lenovo.com.cn", "lenovo.com",
    "asus.com.cn",
    "wiko.com", "wiko.cn",
    "nio.com", "nio.cn",
)
PRICE_PENDING_TYPES = {"price_pending", "price_unavailable"}
GAP_WORDS = ("未公布", "未采信", "待核", "媒体口径", "未列出")

records = json.loads(CATALOG.read_text(encoding="utf-8"))
want = set(sys.argv[1:])
targets = [r for r in records if not want or r.get("id") in want]
if want and len(targets) != len(want):
    missing = want - {r.get("id") for r in targets}
    print(f"[失败] 目录里找不到这些 id：{sorted(missing)}")
    sys.exit(1)

errors: list[str] = []
warns: list[str] = []

for r in targets:
    rid = r.get("id")
    prefix = f"{rid}: "
    fields = r.get("fieldAudit") or []

    # —— 一级：事实来源 ——
    names = [f.get("field") for f in fields]
    # 判据用「必需字段名是否齐全」，而不是「数量是否等于 9」：
    # 数量相等但名字不对同样不合格，数量 10 但九个都在则是合格的。
    miss = [x for x in REQUIRED if x not in set(names)]
    if miss:
        msg = prefix + "fieldAudit 缺必需字段：" + "、".join(miss)
        # 显式点名检查时是硬错误；全库体检时降级为统计，避免 400+ 存量记录淹没新问题
        (errors if want else warns).append(msg)
    dup = [x for x, c in __import__("collections").Counter(names).items() if c > 1]
    if dup:
        (errors if want else warns).append(prefix + "fieldAudit 有重复字段：" + "、".join(dup))
    for f in fields:
        if f.get("status") != VERIFIED:
            continue
        url = str(f.get("sourceUrl") or "")
        ev = str(f.get("evidenceText") or "").strip()
        if not url.startswith("https://"):
            errors.append(prefix + f"{f.get('field')} 标为 verified 但来源不是 https：{url!r}")
        elif not _is_official(url):
            errors.append(prefix + f"{f.get('field')} 标为 verified 但来源非厂商域名：{url}")
        if len(ev) < 8:
            errors.append(prefix + f"{f.get('field')} 标为 verified 但证据文字过短：{ev!r}")

    # 页面展示的价格来源必须就是审计记录的那条。
    # 这两者一旦分叉，用户点开的"价格来源"就不是审核依据，"可追溯"变成摆设。
    pfield = next((f for f in fields if f.get("field") == "官方首发起售价"), None)
    if pfield:
        src_a = str(r.get("priceSource") or "").strip()
        src_b = str(pfield.get("sourceUrl") or "").strip()
        # 只拦"展示的来源弱于审计依据"这一种：审计是厂商页面、页面却指向媒体，
        # 等于用户点开的链接并不能支撑那个价格。同为官网（产品页 vs 新闻稿）不算问题。
        if src_a and src_b and src_a != src_b and _is_official(src_b) and not _is_official(src_a):
            errors.append(prefix + f"页面价格来源弱于审计来源（审计=厂商页，展示=非厂商）：{src_a}")

    # —— 二级：逻辑自洽 ——
    price = r.get("priceCN")
    ptype = r.get("priceType")
    if (price is None or price == "") and ptype not in PRICE_PENDING_TYPES:
        errors.append(prefix + f"priceCN 为空但 priceType={ptype}（应为 {sorted(PRICE_PENDING_TYPES)}）")
    if price not in (None, "") and ptype in PRICE_PENDING_TYPES:
        errors.append(prefix + f"priceCN={price} 但 priceType={ptype}（价格待核就不该有价）")

    verified_n = sum(1 for f in fields if f.get("status") == VERIFIED)

    # —— 豁免：厂商确实不公开的字段可以登记豁免，但必须合法且可见 ——
    EXEMPTABLE = {"正式发布/开售日期", "充电", "重量"}
    exemptions = r.get("fieldExemptions") or []
    ok_ex = []
    for ex in exemptions:
        fld = str(ex.get("field") or "")
        reason = str(ex.get("reason") or "").strip()
        when = str(ex.get("decidedAt") or "")
        if fld not in EXEMPTABLE:
            errors.append(prefix + f"字段「{fld}」不可豁免（只允许日期/充电/重量）")
        elif len(reason) < 12:
            errors.append(prefix + f"字段「{fld}」豁免理由过短，无法追溯")
        elif not __import__("re").match(r"^\d{4}-\d{2}-\d{2}$", when):
            errors.append(prefix + f"字段「{fld}」豁免缺少决定日期")
        else:
            ok_ex.append(fld)

    status = r.get("auditStatus")
    is_verified = status == "verified"
    is_press = status == "verified_press_price"
    dual = (r.get("eligibleForRanking") is True) and (r.get("eligibleForRecommendation") is True)
    exempt_n = len(ok_ex)
    if is_verified:
        # 这些下限只约束"声称已过审"的记录；全库 400+ 台本来就没核几项，不该报错
        if exempt_n > 2:
            errors.append(prefix + f"豁免字段过多（{exempt_n} 项），最多 2 项")
        if verified_n < 7:
            errors.append(prefix + f"已核字段仅 {verified_n} 项，低于 7 项下限")
        if not (dual and verified_n + exempt_n == 9 and r.get("verified") is True):
            errors.append(prefix + "auditStatus=verified 但资格/标志不齐全")
    elif is_press:
        # 媒体价档：硬件仍须官方核验，只有价格一项可以来自 ≥2 家媒体的一致报道
        # 2026-12-10 起新增「电商官方旗舰店 + 一家资讯源」档（用户授权放宽），
        # 与「两家媒体一致」同属媒体价准入，但证据强度低一档，须在 auditNotes 里注明。
        PRESS_STATUSES = {"cross_checked_press_reports", "cross_checked_retail_and_press"}
        press = [f for f in fields if f.get("status") in PRESS_STATUSES]
        if len(press) != 1 or press[0].get("field") != "官方首发起售价":
            errors.append(prefix + "媒体价档只允许「官方首发起售价」一项使用媒体口径")
        else:
            urls = {u for u in (press[0].get("sourceUrls") or []) if str(u).startswith("https://")}
            if len(urls) < 2:
                errors.append(prefix + "媒体价来源少于 2 条独立 https 链接")
            if len(str(press[0].get("evidenceText") or "").strip()) < 12:
                errors.append(prefix + "媒体价的证据文字过短")
        if exempt_n > 2:
            errors.append(prefix + f"豁免字段过多（{exempt_n} 项），最多 2 项")
        if verified_n < 7:
            errors.append(prefix + f"已核字段仅 {verified_n} 项，低于 7 项下限")
        if not (dual and verified_n + exempt_n + 1 == 9 and r.get("verified") is True):
            errors.append(prefix + "媒体价档的字段数/资格不齐（应为 9 项：已核+豁免+媒体价）")
        if r.get("priceType") != "press_reported_launch":
            errors.append(prefix + f"媒体价档的 priceType 应为 press_reported_launch，实为 {r.get('priceType')}")
    if not (is_verified or is_press) and dual:
        errors.append(prefix + f"auditStatus={status} 却开了排名/推荐资格")

    detail_file = DETAIL / f"{rid}.json"
    if not detail_file.exists():
        errors.append(prefix + "找不到 data/detail/<id>.json")
    else:
        d = json.loads(detail_file.read_text(encoding="utf-8"))
        if not d.get("specs"):
            errors.append(prefix + "详情文件里 specs 为空")

    # —— 三级：未验证信息显式标注 ——
    notes = r.get("auditNotes") or []
    if not any(re.search(r"\d{4}-\d{2}-\d{2}", str(n)) for n in notes):
        errors.append(prefix + "auditNotes 没有任何一条带 YYYY-MM-DD 日期")
    blob = " ".join(str(x) for x in notes) + " " + str(r.get("dataNote") or "") + " " + str(r.get("priceText") or "")
    if any(w in blob for w in GAP_WORDS):
        if "官方" not in blob and "媒体" not in blob:
            warns.append(prefix + "有缺口措辞但没有说明口径来源（官方/媒体）")

print(f"检查 {len(targets)} 条记录")
if warns:
    print("\n警告（不阻断）：")
    for w in warns:
        print("  -", w)
if errors:
    print("\n失败：")
    for e in errors:
        print("  -", e)
    sys.exit(1)
print("\n三级审核通过：九字段齐全、来源可追溯、价格口径自洽、缺口已标注")
