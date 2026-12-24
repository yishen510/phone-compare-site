#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""新发布机型自动监测与入库（new_model_watch）。

功能：
  1. 读取配置 config/new_model_watch.json（检查周期、机型数据来源、路径、过滤规则）；
  2. 从各来源抓取在售/当年度机型列表（支持 zol_brand_year / rss / json_list）；
  3. 与 data/phones.json 现有记录做归一化比对，只把「库里没有」的候选判为新增；
  4. 按当前数据结构写入新机型（pending 待审状态，附 9 字段占位 fieldAudit 与 detail 文件）；
  5. 幂等：DB 归一化比对 + 本批去重 + state 记录 + 确定性 id，重复运行不会重复入库；
  6. 日志与错误保留：
       - logs/new_model_watch.log           运行/抓取/解析/写入/入库事件（JSONL）
       - logs/new_model_watch_errors.log    失败堆栈与上下文（JSONL，含 traceback）
       - reports/new_model_watch/<run>.json 本次报告（来源统计、候选、入库、跳过、错误）
  7. --dry-run 只检测不写库；--due 按 schedule.intervalHours 判断是否到期；--force 忽略到期判断。

用法：
  python scripts/new_model_watch.py --dry-run
  python scripts/new_model_watch.py
  python scripts/new_model_watch.py --due
"""
from __future__ import annotations

import argparse
import hashlib
import html as H
import json
import os
import re
import shutil
import sys
import time
import traceback
import urllib.error
import urllib.parse
import urllib.request
import xml.etree.ElementTree as ET
from datetime import datetime, timedelta, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DEFAULT_CONFIG = ROOT / "config" / "new_model_watch.json"
TZ = timezone(timedelta(hours=8))

REQUIRED_FIELDS = [
    "屏幕", "处理器", "影像", "电池", "充电", "重量",
    "容量组合", "正式发布/开售日期", "官方首发起售价",
]

# 品牌分组：归一化键必须保留「品牌组」，否则 小米 18 Pro 与 iPhone 18 Pro、
# iQOO 16 与 iPhone 16 这类跨品牌同型号会被误判为重复（实测确实漏报了 6 个型号）。
BRAND_GROUPS: list[tuple[str, list[str]]] = [
    ("nubia", ["努比亚红魔", "努比亚", "nubia", "红魔", "redmagic"]),
    ("xiaomi", ["小米", "xiaomi"]),
    ("redmi", ["红米", "redmi"]),
    ("huawei", ["华为", "huawei"]),
    ("honor", ["荣耀", "honor"]),
    ("oneplus", ["一加", "oneplus"]),
    ("oppo", ["oppo"]),
    ("vivo", ["vivo"]),
    ("iqoo", ["iqoo"]),
    ("realme", ["真我", "realme"]),
    ("samsung", ["三星", "samsung", "galaxy"]),
    ("meizu", ["魅族", "meizu"]),
    ("motorola", ["摩托罗拉", "motorola", "moto"]),
    ("apple", ["苹果", "apple", "iphone"]),
    ("asus", ["华硕", "asus"]),
    ("zte", ["中兴", "zte"]),
    ("coolpad", ["酷派", "coolpad"]),
    ("wiko", ["wiko"]),
    ("maimang", ["麦芒", "maimang"]),
    ("nio", ["蔚来", "nio"]),
    ("polestar", ["极星", "polestar"]),
    ("xingmang", ["星芒"]),
]

# 库里 brand 字段（规范品牌名）→ 分组名；仅当机型名本身看不出品牌时兜底使用
BRAND_FIELD_MAP = {
    "xiaomi": "xiaomi", "redmi": "redmi", "huawei": "huawei", "honor": "honor",
    "oppo": "oppo", "vivo": "vivo", "iqoo": "iqoo", "oneplus": "oneplus",
    "realme": "realme", "samsung": "samsung", "nubia": "nubia", "meizu": "meizu",
    "motorola": "motorola", "apple": "apple", "asus": "asus", "zte": "zte",
    "coolpad": "coolpad", "wiko": "wiko", "maimang": "maimang", "nio": "nio",
    "polestar": "polestar",
}

# 括号里的容量段（如 12GB / 1TB / 16GB+512GB）不算版本名；下面这些是网络/销售描述词，也不算版本
_CAPACITY_IN_TOKEN = re.compile(r"\d+(?:\.\d+)?\s*(?:GB|TB)", re.I)
_GENERIC_VARIANT_TOKENS = {
    "全网通", "5G版", "5g版", "5G", "4G", "双卡", "双卡双待", "公开版", "国行", "大陆版", "官方标配",
}


UA = (
    "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
    "(KHTML, like Gecko) Chrome/120.0 Safari/537.36"
)


class WatchError(Exception):
    """带阶段信息的可预期失败。"""

    def __init__(self, phase: str, message: str, context: dict | None = None):
        super().__init__(message)
        self.phase = phase
        self.message = message
        self.context = context or {}


class FetchError(WatchError):
    def __init__(self, url: str, message: str):
        super().__init__("fetch", message, {"url": url})


class ParseError(WatchError):
    def __init__(self, source_id: str, message: str, context: dict | None = None):
        ctx = {"sourceId": source_id}
        if context:
            ctx.update(context)
        super().__init__("parse", message, ctx)


class WriteError(WatchError):
    def __init__(self, path: str, message: str):
        super().__init__("write", message, {"path": path})


def now_dt() -> datetime:
    return datetime.now(TZ)


def now_iso() -> str:
    return now_dt().isoformat(timespec="seconds")


class WatchLogger:
    def __init__(self, log_path: Path, error_log_path: Path, run_id: str):
        self.log_path = log_path
        self.error_log_path = error_log_path
        self.run_id = run_id
        for p in (log_path, error_log_path):
            p.parent.mkdir(parents=True, exist_ok=True)

    def _append(self, path: Path, obj: dict) -> None:
        try:
            with path.open("a", encoding="utf-8", newline="\n") as fh:
                fh.write(json.dumps(obj, ensure_ascii=False) + "\n")
        except Exception:
            # 日志本身写失败时不要打断主流程，但要在 stderr 留痕
            sys.stderr.write(f"[log-write-failed] {path}: {obj}\n")

    def event(self, level: str, phase: str, message: str, **fields) -> None:
        obj = {"ts": now_iso(), "runId": self.run_id, "level": level,
               "phase": phase, "message": message}
        obj.update(fields)
        self._append(self.log_path, obj)

    def error(self, phase: str, exc: BaseException | str, **fields) -> None:
        tb = fields.pop("traceback", None)
        if tb is None and isinstance(exc, BaseException):
            tb = "".join(traceback.format_exception(type(exc), exc, exc.__traceback__))
        msg = str(exc)
        ctx = dict(fields)
        if isinstance(exc, WatchError):
            ctx.setdefault("errorPhase", exc.phase)
            for k, v in exc.context.items():
                ctx.setdefault(k, v)
        obj = {"ts": now_iso(), "runId": self.run_id, "level": "ERROR",
               "phase": phase, "message": msg, "context": ctx}
        if tb:
            obj["traceback"] = tb
        self._append(self.error_log_path, obj)
        ev = {"ts": obj["ts"], "runId": self.run_id, "level": "ERROR",
              "phase": phase, "message": msg}
        for k in ("sourceId", "url", "path"):
            if k in ctx:
                ev[k] = ctx[k]
        self._append(self.log_path, ev)


# ---------------------------------------------------------------- fetch/parse

def http_get(url: str, timeout: int = 30, retries: int = 2) -> bytes:
    last_exc: Exception | None = None
    for attempt in range(retries + 1):
        try:
            req = urllib.request.Request(url, headers={
                "User-Agent": UA,
                "Accept-Language": "zh-CN,zh;q=0.9",
            })
            with urllib.request.urlopen(req, timeout=timeout) as resp:
                status = getattr(resp, "status", None) or 200
                raw = resp.read()
                if status >= 400:
                    raise FetchError(url, f"HTTP {status}")
                return raw
        except FetchError:
            raise
        except urllib.error.HTTPError as exc:
            last_exc = exc
            # 4xx（除 408/429）不重试
            if 400 <= exc.code < 500 and exc.code not in (408, 429):
                raise FetchError(url, f"HTTP {exc.code} {exc.reason}") from exc
        except Exception as exc:  # noqa: BLE001
            last_exc = exc
        if attempt < retries:
            time.sleep(1.2 * (attempt + 1))
    raise FetchError(url, f"请求失败（重试 {retries} 次后仍失败）：{last_exc}")


def decode_bytes(raw: bytes) -> str:
    for enc in ("utf-8", "gb18030", "gbk"):
        try:
            return raw.decode(enc)
        except UnicodeDecodeError:
            continue
    return raw.decode("utf-8", "ignore")


def strip_tags(s: str) -> str:
    return H.unescape(re.sub(r"<[^>]+>", "", s or ""))


def _plain(s: str) -> str:
    return re.sub(r"[^0-9a-z\u4e00-\u9fa5]", "", s or "")


_BRAND_ALIAS_INDEX = sorted(
    [(_plain(al), g) for g, als in BRAND_GROUPS for al in als],
    key=lambda x: len(x[0]), reverse=True,
)
_BRAND_GROUP_ALIASES = {
    g: sorted({_plain(al) for al in als}, key=len, reverse=True)
    for g, als in BRAND_GROUPS
}


def _split_brand_prefix(plain: str) -> tuple[str, str]:
    """从已去标点的小写串中识别品牌组并剥离其全部前导别名。"""
    group = ""
    for alias, g in _BRAND_ALIAS_INDEX:
        if alias and plain.startswith(alias):
            group = g
            break
    if not group:
        return "", plain
    changed = True
    while changed:
        changed = False
        for alias in _BRAND_GROUP_ALIASES[group]:
            if alias and plain.startswith(alias):
                plain = plain[len(alias):]
                changed = True
                break
    return group, plain


def canonical_key(name: str, brand: str | None = None) -> str:
    """型号归一化键：`品牌组|型号核心`。

    - 保留品牌组：避免 小米 18 Pro / iPhone 18 Pro、iQOO 16 / iPhone 16 等跨品牌同型号被误判重复；
    - 去括号内容、去容量串、去空白与标点、`+`→`plus`；
    - 剥离品牌别名与库内命名差异（如 努比亚红魔 / 红魔、REDMI / Redmi、三星 Galaxy / Galaxy）。
    """
    s = H.unescape(str(name or "")).lower().replace("＋", "+")
    s = re.sub(r"[（(].*?[)）]", " ", s)
    s = re.sub(r"\d+\s*(?:gb|tb)\s*[/+]\s*\d+\s*(?:gb|tb)", " ", s)
    s = re.sub(r"\d+\s*(?:gb|tb)", " ", s)
    s = s.replace("+", "plus")
    plain = _plain(s)
    if not plain:
        return ""
    group, model = _split_brand_prefix(plain)
    if not group and brand:
        group = BRAND_FIELD_MAP.get(_plain(str(brand).lower()), "")
    if not model:
        return ""
    return f"{group}|{model}" if group else model


def has_digit(s: str) -> bool:
    return bool(re.search(r"\d", s or ""))


def pretty_name(s: str) -> str:
    """中英文/数字之间补单空格，并压缩多空格（让 小米18 Pro → 小米 18 Pro）。"""
    s = re.sub(r"\s+", " ", (s or "").strip())
    s = re.sub(r"([\u4e00-\u9fa5])([0-9A-Za-z])", r"\1 \2", s)
    s = re.sub(r"([0-9A-Za-z])([\u4e00-\u9fa5])", r"\1 \2", s)
    s = re.sub(r"\s+", " ", s).strip()
    return s


def split_title_variants(title: str) -> tuple[str, list[str]]:
    """拆出标题主名与括号里的版本名。

    ZOL 列表标题形如 `HUAWEI Mate X8(16GB/512GB/典藏版)`：
    - 容量段（12GB / 1TB / 16GB+512GB）与网络描述词（全网通 / 5G版）丢弃；
    - 版本名（典藏版 / 卫星通信版 / 摄影师套装 / 限定版 …）保留为型号一部分，
      避免把 典藏版 与标准版合并成同一条记录。
    """
    variants: list[str] = []

    def _repl(m: re.Match) -> str:
        inner = m.group(1)
        for tok in re.split(r"[/／]", inner):
            t = tok.strip()
            if not t:
                continue
            rem = _CAPACITY_IN_TOKEN.sub("", t)
            rem = re.sub(r"[+＋\s]+", "", rem)
            if not rem or rem in _GENERIC_VARIANT_TOKENS:
                continue
            if rem not in variants:
                variants.append(rem)
        return " "

    main = re.sub(r"[（(]([^（()）]*)[)）]", _repl, H.unescape(str(title or "")))
    main = re.sub(r"\s+", " ", main).strip()
    return main, variants


# 标题尾部容量串：128GB / 12GB+256GB / 16GB/+512GB（含 / 与 + 混写，分隔符可能连续）
_TRAILING_CAPACITY_RE = re.compile(
    r"(?:[\s/+＋]*\d+(?:\.\d+)?\s*(?:GB|TB))+\s*$", re.I
)


def strip_brand_prefix(raw_name: str, aliases: list[str]) -> str:
    main, _ = split_title_variants(raw_name)
    name = main.strip()
    lower = name.lower()
    for alias in sorted(aliases, key=len, reverse=True):
        al = alias.lower()
        if al and lower.startswith(al):
            return name[len(alias):].strip()
    return name


def format_display_name(raw_title: str, aliases: list[str], prefix: str) -> str:
    main, variants = split_title_variants(raw_title)
    rest = strip_brand_prefix(main, aliases)
    rest = _TRAILING_CAPACITY_RE.sub("", rest).strip()
    rest = pretty_name(rest)
    prefix = (prefix or "").strip()
    if not rest:
        base = ""
    elif not prefix:
        base = rest
    elif prefix == "努比亚" and rest.startswith("红魔"):
        base = pretty_name(prefix + rest)
    else:
        base = pretty_name(prefix + " " + rest)
    if variants:
        base = re.sub(r"\s+", " ", (base + " " + " ".join(variants)).strip())
    return base


def parse_zol_list_items(html_text: str, source_id: str) -> list[dict]:
    """解析 ZOL 品牌列表页：返回 [{pid, rawTitle, modelRaw}]。"""
    rows: list[dict] = []
    pat = re.compile(
        r'<h3>\s*<a\b[^>]*href="/cell_phone/index(\d+)\.shtml"[^>]*>(.*?)</a>\s*</h3>',
        re.S | re.I,
    )
    for m in pat.finditer(html_text):
        pid, inner = m.group(1), m.group(2)
        before_span = re.split(r"<span\b", inner, maxsplit=1, flags=re.I)[0]
        title = re.sub(r"\s+", " ", strip_tags(before_span)).strip()
        main, variants = split_title_variants(title)
        model_raw = _TRAILING_CAPACITY_RE.sub("", main).strip()
        if variants:
            model_raw = (model_raw + " " + " ".join(variants)).strip()
        if pid and model_raw:
            rows.append({"pid": pid, "rawTitle": title, "modelRaw": model_raw})
    if not rows:
        raise ParseError(source_id, "列表页未解析到任何机型条目（页面结构可能变化）",
                         {"hint": "检查 <h3><a href=/cell_phone/indexNNN.shtml> 结构"})
    return rows


def find_next_page_url(page_html: str, current_url: str) -> str | None:
    """查找列表页「下一页」链接。

    ZOL 实际分页结构是 `<a href="/cell_phone_index/..._2_0_2.html" class="small-page-next">&nbsp;</a>`
    （链接文本是 &nbsp; 而不是「下一页」）；末页则是 `<span class="small-page-next">`。
    同时兼容文字型「下一页」链接，并用 urljoin 处理相对/绝对路径。
    """
    for m in re.finditer(r"<a\b[^>]*>", page_html, re.I):
        tag = m.group(0)
        if "small-page-next" not in tag:
            continue
        hm = re.search(r'href\s*=\s*["\']([^"\']+)["\']', tag, re.I)
        if hm:
            nxt = H.unescape(hm.group(1)).strip()
            if nxt and not nxt.lower().startswith(("javascript:", "#")):
                return urllib.parse.urljoin(current_url, nxt)
    m = re.search(
        r'<a\b[^>]*href\s*=\s*["\']([^"\']+)["\'][^>]*>\s*(?:下一页|下页|&gt;|>)\s*</a>',
        page_html, re.I,
    )
    if m:
        nxt = H.unescape(m.group(1)).strip()
        if nxt and not nxt.lower().startswith(("javascript:", "#")):
            return urllib.parse.urljoin(current_url, nxt)
    return None


def fetch_zol_brand_year(source: dict, year: int, download_dir: Path) -> list[dict]:
    sid = source["id"]
    brand_id = str(source["brandId"])
    base = f"https://detail.zol.com.cn/cell_phone_index/subcate57_{brand_id}_list_1.html"
    base_html = decode_bytes(http_get(base))
    (download_dir / f"{sid}-base.html").write_text(base_html, encoding="utf-8", errors="ignore")

    # 在品牌页里找到「2026年」筛选入口
    # ZOL 的年款筛选入口可能是 <a href="/...list_s11112_1.html">2026年</a>，
    # 也可能是 <span class="null" url="/...list_s11112_1.html">2026年</span>，两者都要兼容。
    code = None
    year_pat = re.compile(
        r'<(?:a|span)\b[^>]*?\b(?:href|url)="([^"]*subcate57_' + re.escape(brand_id) +
        r'_list_(s\d+)_\d+\.html)"[^>]*>\s*' + str(year) + r'\s*年\s*</(?:a|span)>'
    )
    m = year_pat.search(base_html)
    if m:
        code = m.group(2)
    if not code:
        raise ParseError(sid, f"品牌页未找到 {year} 年筛选入口（brandId={brand_id}）",
                         {"url": base})

    first_url = f"https://detail.zol.com.cn/cell_phone_index/subcate57_{brand_id}_list_{code}_1.html"
    page_url = first_url
    rows: list[dict] = []
    seen_pids: set[str] = set()
    max_pages = int(source.get("maxPages", 2))
    visited: set[str] = set()
    for page_no in range(1, max_pages + 1):
        if page_url in visited:
            break
        visited.add(page_url)
        page_html = decode_bytes(http_get(page_url))
        (download_dir / f"{sid}-page{page_no}.html").write_text(page_html, encoding="utf-8", errors="ignore")
        items = parse_zol_list_items(page_html, sid)
        for it in items:
            if it["pid"] not in seen_pids:
                it["page"] = page_no
                it["pageUrl"] = page_url
                it["sourceId"] = sid
                rows.append(it)
                seen_pids.add(it["pid"])
        # 下一页（ZOL 用 class="small-page-next" 且链接文本为 &nbsp;，不能只按文字匹配）
        next_url = find_next_page_url(page_html, page_url)
        if not next_url:
            break
        page_url = next_url
    return rows


def fetch_zol_launch_info(pid: str, download_dir: Path, cache: dict) -> dict:
    """从 ZOL 产品页 → 参数页取上市/发布时间，用于二次校验年份和填充 launchMonth。"""
    if pid in cache:
        return cache[pid]
    prod_url = f"https://detail.zol.com.cn/cell_phone/index{pid}.shtml"
    prod = decode_bytes(http_get(prod_url))
    m = re.search(r"/(\d+)/" + re.escape(pid) + r"/param\.shtml", prod)
    if not m:
        raise ParseError("zol_detail", f"产品页未找到参数页链接（pid={pid}）", {"pid": pid, "url": prod_url})
    series = m.group(1)
    param_url = f"https://detail.zol.com.cn/{series}/{pid}/param.shtml"
    raw = http_get(param_url)
    (download_dir / f"zol-param-{pid}.html").write_bytes(raw)
    text = decode_bytes(raw)
    mm = re.search(r"国内发布时间.{0,300}?(\d{4})\s*年\s*(\d{1,2})\s*月\s*(\d{1,2})\s*日", text, re.S)
    if not mm:
        mm = re.search(r"上市日期.{0,300}?(\d{4})\s*年\s*(\d{1,2})\s*月\s*(\d{1,2})\s*日", text, re.S)
    info: dict = {"pid": pid, "paramUrl": param_url}
    if mm:
        y, mo, d = int(mm.group(1)), int(mm.group(2)), int(mm.group(3))
        info.update({"year": y, "month": mo, "dateText": f"{y}年{mo:02d}月{d:02d}日"})
    else:
        info["dateText"] = ""
    cache[pid] = info
    return info


def fetch_rss_items(source: dict, download_dir: Path) -> list[dict]:
    sid = source["id"]
    raw = http_get(source["url"])
    (download_dir / f"{sid}.xml").write_bytes(raw)
    text = decode_bytes(raw)
    items: list[dict] = []
    try:
        root = ET.fromstring(text)
        nodes = root.findall(".//item")
        for n in nodes:
            title = (n.findtext("title") or "").strip()
            link = (n.findtext("link") or "").strip()
            guid = (n.findtext("guid") or link or title).strip()
            items.append({"title": title, "link": link, "guid": guid})
    except ET.ParseError as exc:
        raise ParseError(sid, f"RSS XML 解析失败：{exc}") from exc
    inc = re.compile(source.get("titleInclude", r"发布|开售|首销|上市|亮相"))
    name_re = re.compile(source.get("titlePattern", r"^(?P<name>[^：:，,。]{2,40}?)(?:系列)?(?:手机)?(?:正式)?(?:发布|开售|首销|上市|亮相)"))
    brand_hint = source.get("titleBrandPattern")
    out: list[dict] = []
    for it in items:
        title = it["title"]
        if not inc.search(title):
            continue
        if brand_hint and not re.search(brand_hint, title):
            continue
        m = name_re.search(title)
        if not m:
            continue
        name = m.group("name").strip()
        out.append({
            "pid": "rss-" + hashlib.sha1(it["guid"].encode("utf-8")).hexdigest()[:10],
            "rawTitle": title,
            "modelRaw": name,
            "pageUrl": it["link"],
            "sourceId": sid,
        })
    return out


def fetch_json_list_items(source: dict, download_dir: Path) -> list[dict]:
    sid = source["id"]
    raw = http_get(source["url"])
    (download_dir / f"{sid}.json").write_bytes(raw)
    try:
        data = json.loads(decode_bytes(raw))
    except json.JSONDecodeError as exc:
        raise ParseError(sid, f"JSON 解析失败：{exc}") from exc
    if isinstance(data, dict):
        data = data.get("items") or data.get("data") or []
    if not isinstance(data, list):
        raise ParseError(sid, "JSON 顶层应为数组或 {items:[...]}")
    out: list[dict] = []
    for i, row in enumerate(data):
        if not isinstance(row, dict) or not row.get("name"):
            continue
        pid = str(row.get("pid") or row.get("id") or i)
        out.append({
            "pid": pid,
            "rawTitle": str(row.get("name")),
            "modelRaw": str(row.get("name")),
            "pageUrl": str(row.get("url") or ""),
            "sourceId": sid,
        })
    return out


# ---------------------------------------------------------------- config/state

def load_json(path: Path) -> dict:
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except FileNotFoundError as exc:
        raise WatchError("config", f"配置文件不存在：{path}") from exc
    except json.JSONDecodeError as exc:
        raise WatchError("config", f"配置文件 JSON 解析失败：{path}：{exc}") from exc


def load_config(path: Path) -> dict:
    cfg = load_json(path)
    if not isinstance(cfg.get("sources"), list) or not cfg["sources"]:
        raise WatchError("config", "sources 必须是非空数组")
    ids = [str(s.get("id") or "") for s in cfg["sources"]]
    if any(not x for x in ids) or len(set(ids)) != len(ids):
        raise WatchError("config", "每个 source 需要唯一 id")
    supported = {"zol_brand_year", "rss", "json_list"}
    for s in cfg["sources"]:
        if s.get("type") not in supported:
            raise WatchError("config", f"source {s.get('id')} 的 type 不支持：{s.get('type')}")
        if s.get("type") == "zol_brand_year" and not s.get("brandId"):
            raise WatchError("config", f"source {s.get('id')} 缺少 brandId")
        if s.get("type") in ("rss", "json_list") and not s.get("url"):
            raise WatchError("config", f"source {s.get('id')} 缺少 url")
    sched = cfg.get("schedule") or {}
    try:
        interval = float(sched.get("intervalHours", 24))
    except (TypeError, ValueError) as exc:
        raise WatchError("config", "schedule.intervalHours 必须是数字") from exc
    if interval <= 0:
        raise WatchError("config", "schedule.intervalHours 必须大于 0")
    return cfg


def load_state(path: Path) -> dict:
    if not path.exists():
        return {"version": 1, "lastRunAt": None, "lastSuccessAt": None,
                "lastStatus": None, "discovered": {}}
    try:
        st = json.loads(path.read_text(encoding="utf-8"))
        if not isinstance(st, dict):
            st = {}
    except Exception:  # noqa: BLE001
        st = {}
    st.setdefault("version", 1)
    st.setdefault("discovered", {})
    return st


def atomic_write_text(path: Path, text: str) -> None:
    tmp = path.with_name(path.name + f".tmp-{os.getpid()}")
    try:
        tmp.write_text(text, encoding="utf-8", newline="")
        os.replace(tmp, path)
    except Exception as exc:  # noqa: BLE001
        try:
            if tmp.exists():
                tmp.unlink()
        except OSError:
            pass
        raise WriteError(str(path), f"写入失败：{exc}") from exc


def is_due(state: dict, interval_hours: float, now: datetime | None = None) -> tuple[bool, str]:
    last = state.get("lastSuccessAt")
    if not last:
        return True, "尚无成功记录，立即检查"
    try:
        dt = datetime.fromisoformat(last)
        if dt.tzinfo is None:
            dt = dt.replace(tzinfo=TZ)
    except ValueError:
        return True, f"上次成功时间无法解析（{last}），立即检查"
    now = now or now_dt()
    due_at = dt + timedelta(hours=interval_hours)
    if now >= due_at:
        return True, f"距上次成功已超过 {interval_hours} 小时（到期时间 {due_at.isoformat(timespec='seconds')}）"
    return False, f"未到期：下次检查时间 {due_at.isoformat(timespec='seconds')}"


def _pid_is_alive(pid: int) -> bool:
    """判断进程是否仍在运行；查询失败时保守返回 False（交由锁年龄阈值兜底）。"""
    try:
        pid = int(pid)
    except (TypeError, ValueError):
        return False
    if pid <= 0:
        return False
    try:
        if os.name == "nt":
            import ctypes
            kernel32 = ctypes.windll.kernel32
            handle = kernel32.OpenProcess(0x1000, False, pid)  # PROCESS_QUERY_LIMITED_INFORMATION
            if not handle:
                return False
            try:
                code = ctypes.c_ulong()
                if not kernel32.GetExitCodeProcess(handle, ctypes.byref(code)):
                    return False
                return code.value == 259  # STILL_ACTIVE
            finally:
                kernel32.CloseHandle(handle)
        os.kill(pid, 0)
        return True
    except Exception:  # noqa: BLE001
        return False


def _read_lock_holder(lock_path: Path) -> dict:
    try:
        st = lock_path.stat()
    except OSError:
        return {}
    holder: dict = {}
    try:
        obj = json.loads(lock_path.read_text(encoding="utf-8"))
        if isinstance(obj, dict):
            holder = obj
    except Exception:  # noqa: BLE001
        holder = {}
    holder["_mtime"] = st.st_mtime
    return holder


def acquire_lock(lock_path: Path, run_id: str, stale_hours: float = 2.0) -> tuple[bool, str, bool]:
    """获取独占锁；返回 (是否成功, 当前持有者描述, 是否清理过失效锁)。

    失效锁判定：持有进程已不存在（崩溃/强杀/断电留下的残留），或锁文件超过 stale_hours 小时。
    旧实现只看 O_EXCL 是否存在，一次异常退出就会永久挡住后续所有运行。
    """
    lock_path.parent.mkdir(parents=True, exist_ok=True)
    for attempt in range(2):
        try:
            fd = os.open(str(lock_path), os.O_CREAT | os.O_EXCL | os.O_WRONLY)
        except FileExistsError:
            holder = _read_lock_holder(lock_path)
            pid = holder.get("pid")
            age_h = (time.time() - float(holder.get("_mtime", time.time()))) / 3600.0
            alive = _pid_is_alive(pid) if pid is not None else False
            if (not alive or age_h >= stale_hours) and attempt == 0:
                try:
                    lock_path.unlink()
                except OSError:
                    pass
                continue
            public = {k: v for k, v in holder.items() if not k.startswith("_")}
            return False, json.dumps(public, ensure_ascii=False), False
        with os.fdopen(fd, "w", encoding="utf-8") as fh:
            fh.write(json.dumps({"pid": os.getpid(), "runId": run_id, "startedAt": now_iso()}))
        return True, "", attempt == 1
    return False, "", False


def release_lock(lock_path: Path, run_id: str) -> None:
    """只释放属于自己的锁，避免误删别的进程刚创建的锁。"""
    try:
        holder = json.loads(lock_path.read_text(encoding="utf-8"))
        if isinstance(holder, dict) and holder.get("runId") == run_id:
            lock_path.unlink()
    except Exception:  # noqa: BLE001
        pass


# ---------------------------------------------------------------- record build

def make_pending_record(c: dict, source: dict, year: int, today: str) -> dict:
    sid = source["id"]
    name = c["name"]
    brand = source["brand"]
    pid = c["pid"]
    year = int(c.get("year") or year)
    id_prefix = source.get("idPrefix") or ("auto-" + re.sub(r"[^a-z0-9]+", "-", sid.lower()).strip("-"))
    rid = f"{id_prefix}-{pid}"
    page_url = c.get("pageUrl") or ""
    source_url = page_url or f"https://detail.zol.com.cn/cell_phone/index{pid}.shtml"
    placeholder = "待复核（自动发现，尚未人工核验）"
    placeholder_fields = {
        "display": placeholder, "chip": placeholder, "camera": placeholder,
        "battery": placeholder, "charging": placeholder, "weight": placeholder,
        "storage": placeholder, "os": placeholder,
    }
    field_audit = [{
        "field": f,
        "value": "待复核",
        "valueAtAudit": "待复核",
        "status": "unverified_missing_or_insufficient_official_evidence",
        "sourceUrl": source_url,
        "evidenceText": f"自动监测发现（来源 {sid}），尚未读取官方规格页或权威报道，待人工核验",
        "note": "自动发现机型：字段未核验，不满足准入条件",
    } for f in REQUIRED_FIELDS]
    specs = [{"group": "自动发现", "items": [["状态", f"待人工核验（{today} 自动监测发现，参数尚未抓取）"]]}]
    rec = {
        "id": rid,
        "brand": brand,
        "name": name,
        "year": year,
        "type": "待分类",
        "market": "中国大陆正式销售",
        **placeholder_fields,
        "priceCN": None,
        "priceText": "待核价（自动发现新机型，尚未核验官方首发起售价）",
        "selling": "自动发现的新机型，待人工核验参数与价格",
        "bestFor": [],
        "source": source_url,
        "sourceName": "中关村在线品牌年款列表（自动发现；待人工核验）",
        "verified": False,
        "launchMonth": c.get("launchMonth") or "",
        "launchDateDisplay": (
            f"{c.get('launchDateDisplay')}（中关村在线参数页；自动发现待核）" if c.get("launchDateDisplay")
            else f"{year} 年（自动发现；发布/开售日期待核）"
        ),
        "priceType": "price_pending",
        "livePrice": None,
        "livePriceStatus": "not_connected",
        "livePriceCheckedAt": None,
        "storageOptions": [],
        "chinaOfficial": True,
        "dataNote": (
            f"{today} 由自动监测脚本 new_model_watch 发现（source={sid}）：仅登记机型身份与候选名称；"
            "参数、价格与日期均待人工按官方页/媒体报道核验，不参与排名与推荐。"
        ),
        "announcementSource": source_url,
        "priceSource": "",
        "priceSourceName": "待核价（自动发现）",
        "livePriceNote": "尚未接入获授权的实时渠道报价 API；请通过渠道入口核价",
        "scoreMethod": "heuristic_preliminary",
        "quoteTargetStorage": "",
        "quoteTargetStorageReason": "自动发现新机型，容量组合待人工核验；未确定容量组合前不触发报价检索。",
        "auditStatus": "needs_parameter_price_audit",
        "auditNotes": [
            f"{today} 自动监测发现：来自 {sid}（pid {pid}），仅登记机型身份；参数/价格/日期待人工核验",
        ],
        "priceAuditStatus": "pending",
        "parameterAuditStatus": "pending",
        "specSource": source_url,
        "specSourceName": "中关村在线产品页（自动发现，尚未抓取参数）",
        "specFieldCount": 0,
        "specCollectedAt": today,
        "specs": specs,
        "fieldAudit": field_audit,
        "fieldExemptions": [],
        "eligibleForRanking": False,
        "eligibleForRecommendation": False,
    }
    rec["_watch"] = {"sourceId": sid, "pid": pid, "pageUrl": page_url, "rawTitle": c.get("rawTitle")}
    return rec


# ---------------------------------------------------------------- main

def run(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description="新发布机型自动监测与入库")
    ap.add_argument("--config", default=str(DEFAULT_CONFIG))
    ap.add_argument("--dry-run", action="store_true", help="只检测与输出报告，不写数据库/详情文件")
    ap.add_argument("--due", action="store_true", help="仅在距上次成功超过 schedule.intervalHours 时执行")
    ap.add_argument("--force", action="store_true", help="忽略 schedule.intervalHours 到期判断")
    args = ap.parse_args(argv)

    cfg_path = Path(args.config)
    if not cfg_path.is_absolute():
        cfg_path = ROOT / cfg_path
    base_stamp = now_dt().strftime("%Y%m%d-%H%M%S")
    run_id = base_stamp + "-" + os.urandom(2).hex()
    # 先轻量构造日志路径（配置失败时 fallback 到默认 logs）
    log_path = ROOT / "logs" / "new_model_watch.log"
    err_path = ROOT / "logs" / "new_model_watch_errors.log"
    try:
        cfg = load_config(cfg_path)
        paths = cfg.get("paths") or {}
        log_path = ROOT / paths.get("logFile", "logs/new_model_watch.log")
        err_path = ROOT / paths.get("errorLogFile", "logs/new_model_watch_errors.log")
    except Exception as exc:  # noqa: BLE001
        logger = WatchLogger(log_path, err_path, run_id)
        logger.error("config", exc)
        print(f"[FAIL] 配置加载失败：{exc}（详见 {err_path}）")
        return 2

    logger = WatchLogger(log_path, err_path, run_id)
    paths = cfg.get("paths") or {}
    sched = cfg.get("schedule") or {}
    db_path = ROOT / paths.get("database", "data/phones.json")
    detail_dir = ROOT / paths.get("detailDir", "data/detail")
    state_path = ROOT / paths.get("stateFile", "data/new_model_watch_state.json")
    report_dir = ROOT / paths.get("reportDir", "reports/new_model_watch")
    download_dir = ROOT / paths.get("downloadDir", "reports/new_model_watch/downloads") / run_id
    lock_path = ROOT / paths.get("lockFile", "data/.new_model_watch.lock")
    report_dir.mkdir(parents=True, exist_ok=True)
    state = load_state(state_path)

    if not cfg.get("enabled", True):
        logger.event("INFO", "schedule", "配置 enabled=false，跳过本次检查", status="disabled")
        print("[SKIP] 配置 enabled=false")
        return 0

    if args.due and not args.force:
        due, why = is_due(state, float(sched.get("intervalHours", 24)))
        logger.event("INFO", "schedule", why, due=due, status="due_check")
        if not due:
            print(f"[SKIP] {why}")
            return 0
        print(f"[DUE] {why}")

    try:
        stale_hours = float(sched.get("lockStaleHours", 2))
    except (TypeError, ValueError):
        stale_hours = 2.0
    acquired, holder, removed_stale = acquire_lock(lock_path, run_id, stale_hours)
    if removed_stale:
        logger.event("WARN", "lock", "清理了失效锁文件（持有进程已退出或超时）",
                     path=str(lock_path), staleHours=stale_hours)
    if not acquired:
        logger.error("lock", f"已有另一个监测任务在运行（lock={lock_path}）：{holder}")
        print(f"[SKIP] 已有任务运行中：{lock_path} 持有者={holder}")
        return 3

    errors: list[dict] = []
    source_stats: list[dict] = []
    candidates: list[dict] = []
    new_records: list[dict] = []
    skipped_duplicates: list[dict] = []
    status = "ok"
    started_at = now_iso()
    start_ts = time.time()
    report: dict = {}

    try:
        logger.event("INFO", "start", "开始新机型监测", dryRun=args.dry_run,
                     sources=[s["id"] for s in cfg["sources"] if s.get("enabled", True)])
        download_dir.mkdir(parents=True, exist_ok=True)
        today = now_dt().strftime("%Y-%m-%d")

        # 读库 + 现有键集合
        try:
            phones = json.loads(db_path.read_text(encoding="utf-8"))
            if not isinstance(phones, list):
                raise WriteError(str(db_path), "phones.json 顶层不是数组，拒绝写入")
        except WatchError:
            raise
        except Exception as exc:  # noqa: BLE001
            raise WriteError(str(db_path), f"读取数据库失败：{exc}") from exc
        existing_ids = {r.get("id") for r in phones if isinstance(r, dict)}
        existing_keys: dict[str, dict] = {}
        for r in phones:
            k = canonical_key(str(r.get("name") or ""), r.get("brand"))
            if k:
                existing_keys.setdefault(k, {"id": r.get("id"), "name": r.get("name")})

        batch_keys: dict[str, dict] = {}
        launch_cache: dict = {}
        require_digit = bool((cfg.get("filters") or {}).get("requireDigit", True))
        exclude_res = [re.compile(p, re.I) for p in
                       ((cfg.get("filters") or {}).get("excludeNamePatterns") or []) if str(p).strip()]
        excluded_items: list[dict] = []

        for src in cfg["sources"]:
            if not src.get("enabled", True):
                logger.event("INFO", "source", "来源已禁用，跳过", sourceId=src["id"], status="disabled")
                continue
            sid = src["id"]
            st = {"id": sid, "type": src["type"], "status": "ok", "fetched": 0, "candidates": 0,
                  "duplicates": 0, "new": 0, "durationMs": 0}
            t0 = time.time()
            logger.event("INFO", "source", "开始抓取来源", sourceId=sid, type=src["type"])
            try:
                year = int(src.get("year") or now_dt().year) if str(src.get("year", "current")) != "current" else now_dt().year
                if src["type"] == "zol_brand_year":
                    rows = fetch_zol_brand_year(src, year, download_dir)
                elif src["type"] == "rss":
                    rows = fetch_rss_items(src, download_dir)
                elif src["type"] == "json_list":
                    rows = fetch_json_list_items(src, download_dir)
                else:
                    raise WatchError("config", f"未知 source type: {src['type']}")
                st["fetched"] = len(rows)
                logger.event("INFO", "source", f"抓取成功，共 {len(rows)} 条", sourceId=sid, fetched=len(rows))

                aliases = src.get("brandAliases") or [src.get("namePrefix") or ""]
                prefix = src.get("namePrefix", "")

                for row in rows:
                    try:
                        name = format_display_name(row["modelRaw"], aliases, prefix)
                        hit = next((r for r in exclude_res if r.search(name)), None)
                        if hit is not None:
                            # 配件/捆绑套装不是独立机型：记录日志与报告，但不入库
                            logger.event("INFO", "filter",
                                         f"命中排除规则（配件/捆绑套装），跳过：{hit.pattern}",
                                         sourceId=sid, pid=row["pid"], name=name)
                            st["excludedBundle"] = st.get("excludedBundle", 0) + 1
                            excluded_items.append({"sourceId": sid, "pid": row["pid"],
                                                   "name": name, "pattern": hit.pattern})
                            continue
                        key = canonical_key(name, src.get("brand"))
                        if not key or (require_digit and not has_digit(key)):
                            logger.event("WARN", "filter", "候选型号缺少数字或归一化键为空，跳过",
                                         sourceId=sid, raw=row.get("modelRaw"))
                            st["filtered"] = st.get("filtered", 0) + 1
                            continue
                        if src.get("type") == "zol_brand_year":
                            row_url = f"https://detail.zol.com.cn/cell_phone/index{row['pid']}.shtml"
                        else:
                            row_url = row.get("pageUrl") or ""
                        cand = {
                            "sourceId": sid, "pid": row["pid"], "name": name,
                            "key": key, "rawTitle": row.get("rawTitle"), "pageUrl": row_url,
                            "brand": src.get("brand", ""),
                        }
                        # 同批去重
                        if key in batch_keys:
                            st["duplicates"] += 1
                            continue
                        batch_keys[key] = cand
                        st["candidates"] += 1
                        # 与库内已有记录比对（DB 是重复判定的唯一事实来源）
                        if key in existing_keys:
                            st["duplicates"] += 1
                            skipped_duplicates.append({
                                "sourceId": sid, "pid": row["pid"], "name": name,
                                "key": key, "reason": "existing_in_db",
                                "existingId": existing_keys[key]["id"],
                            })
                            continue
                        # ZOL 来源二次校验：到参数页取真实发布年份，防止年款筛选页混入旧机型
                        if src.get("type") == "zol_brand_year" and src.get("verifyLaunchYear", True):
                            info = fetch_zol_launch_info(str(row["pid"]), download_dir, launch_cache)
                            ly = info.get("year")
                            if ly and int(ly) != year:
                                logger.event("INFO", "filter",
                                             f"ZOL 参数页发布年份 {ly} ≠ 目标年份 {year}，跳过",
                                             sourceId=sid, pid=row["pid"], name=name)
                                st["filteredOld"] = st.get("filteredOld", 0) + 1
                                continue
                            if ly:
                                cand["year"] = int(ly)
                                cand["launchMonth"] = f"{int(ly)}-{int(info['month']):02d}"
                                cand["launchDateDisplay"] = info.get("dateText", "")
                                cand["paramUrl"] = info.get("paramUrl", "")
                        candidates.append(cand)
                        st["new"] += 1
                        logger.event("INFO", "candidate", "发现库内不存在的新机型",
                                     sourceId=sid, pid=row["pid"], name=name)
                    except Exception as exc:  # noqa: BLE001
                        st["candidateErrors"] = st.get("candidateErrors", 0) + 1
                        errors.append({"phase": getattr(exc, "phase", "parse"), "sourceId": sid,
                                       "pid": row.get("pid"), "message": str(exc)})
                        logger.error("candidate", exc, sourceId=sid, pid=row.get("pid"))
            except Exception as exc:  # noqa: BLE001
                st["status"] = "failed"
                st["error"] = str(exc)
                if isinstance(exc, WatchError):
                    st["errorPhase"] = exc.phase
                errors.append({"phase": getattr(exc, "phase", "fetch"), "sourceId": sid,
                               "message": str(exc)})
                logger.error("source", exc, sourceId=sid)
            finally:
                st["durationMs"] = int((time.time() - t0) * 1000)
                source_stats.append(st)
                logger.event("INFO" if st["status"] != "failed" else "ERROR", "source",
                             f"来源处理结束：{st['status']}", **st)

        # 生成待入库记录
        for cand in candidates:
            src = next(s for s in cfg["sources"] if s["id"] == cand["sourceId"])
            year = int(src.get("year") or now_dt().year) if str(src.get("year", "current")) != "current" else now_dt().year
            rec = make_pending_record(cand, src, year, today)
            if rec["id"] in existing_ids:
                errors.append({"phase": "build", "sourceId": cand["sourceId"],
                               "message": f"确定性 id 冲突：{rec['id']}，跳过"})
                logger.error("build", f"确定性 id 冲突：{rec['id']}，跳过", sourceId=cand["sourceId"])
                continue
            new_records.append(rec)

        # 写库（dry-run 不写）
        written = 0
        if new_records and not args.dry_run:
            # 先写详情文件，任一步失败则回滚已写详情，不动 phones.json
            detail_dir.mkdir(parents=True, exist_ok=True)
            created_details: list[Path] = []
            try:
                for rec in new_records:
                    detail_obj = {"specs": rec["specs"], "fieldAudit": rec["fieldAudit"]}
                    df = detail_dir / f"{rec['id']}.json"
                    if df.exists():
                        raise WriteError(str(df), f"详情文件已存在，拒绝覆盖：{df}")
                    atomic_write_text(df, json.dumps(detail_obj, ensure_ascii=False, indent=2) + "\n")
                    created_details.append(df)
                # 写主库：以上一次成功读取的 phones 为基础追加
                updated = list(phones) + [clean_record_for_db(r) for r in new_records]
                text = json.dumps(updated, ensure_ascii=False, indent=2).replace("\n", "\r\n")
                atomic_write_text(db_path, text)
                written = len(new_records)
                logger.event("INFO", "write", f"已写入 {written} 台新机型", count=written)
            except Exception as exc:  # noqa: BLE001
                for df in created_details:
                    try:
                        df.unlink()
                    except OSError:
                        pass
                raise WriteError(str(db_path), f"写入新机型失败，已回滚详情文件：{exc}") from exc

        # 状态更新
        elapsed = round(time.time() - start_ts, 3)
        failed_sources = [s for s in source_stats if s["status"] == "failed"]
        all_sources_failed = bool(failed_sources) and len(failed_sources) == len(source_stats)
        if all_sources_failed:
            status = "failed"
        elif failed_sources or errors:
            status = "partial_success"
        else:
            status = "ok"
        state_updated = False
        if not args.dry_run:
            try:
                state["lastRunAt"] = now_iso()
                state["lastStatus"] = status
                # 只有全部来源成功且无任何错误才算「成功」——否则下次 --due 会继续重试，
                # 避免某个候选/来源偶发失败被当成 24h 内已成功而漏掉。
                if status == "ok":
                    state["lastSuccessAt"] = now_iso()
                for rec in new_records:
                    w = rec.get("_watch", {})
                    k = canonical_key(rec["name"], rec.get("brand"))
                    state.setdefault("discovered", {})[k] = {
                        "recordId": rec["id"], "name": rec["name"],
                        "sourceId": w.get("sourceId"), "pid": w.get("pid"),
                        "firstSeenAt": now_iso(),
                    }
                state["lastSummary"] = {
                    "runId": run_id, "added": len(new_records), "written": written,
                    "candidates": len(candidates), "errors": len(errors),
                    "sources": len(source_stats),
                }
                atomic_write_text(state_path, json.dumps(state, ensure_ascii=False, indent=2) + "\n")
                state_updated = True
            except Exception as exc:  # noqa: BLE001
                errors.append({"phase": "write", "message": str(exc), "path": str(state_path)})
                logger.error("write", exc, path=str(state_path))

        final_status = "failed" if status == "failed" else ("partial_success" if errors else "ok")
        # 报告
        report = {
            "runId": run_id,
            "startedAt": started_at,
            "finishedAt": now_iso(),
            "durationSec": elapsed,
            "dryRun": bool(args.dry_run),
            "status": final_status,
            "config": str(cfg_path),
            "schedule": sched,
            "totals": {
                "sourcesEnabled": len([s for s in cfg["sources"] if s.get("enabled", True)]),
                "sourcesOk": len([s for s in source_stats if s["status"] == "ok"]),
                "sourcesFailed": len(failed_sources),
                "fetchedItems": sum(s["fetched"] for s in source_stats),
                "candidatesNew": len(candidates),
                "addedRecords": len(new_records),
                "writtenRecords": written,
                "duplicatesSkipped": len(skipped_duplicates),
                "excludedBundle": len(excluded_items),
                "errors": len(errors),
            },
            "sources": source_stats,
            "excludedSample": excluded_items[:30],
            "newCandidates": [{
                "name": c["name"], "key": c["key"], "sourceId": c["sourceId"],
                "pid": c["pid"], "pageUrl": c["pageUrl"],
                "launchMonth": c.get("launchMonth"),
                "recordId": next((r["id"] for r in new_records
                                  if canonical_key(r["name"], r.get("brand")) == c["key"]), None),
            } for c in candidates],
            "duplicatesSample": skipped_duplicates[:30],
            "records": [public_record_preview(r, cfg) for r in new_records],
            "errors": errors,
            "stateUpdated": state_updated,
        }
        report_path = report_dir / f"{run_id}.json"
        try:
            report_path.write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
            (report_dir / "latest.json").write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n",
                                                    encoding="utf-8")
        except Exception as exc:  # noqa: BLE001
            logger.error("write", exc, path=str(report_path))
            errors.append({"phase": "write", "message": f"报告写入失败：{exc}"})
            if report.get("status") == "ok":
                report["status"] = "partial_success"

        logger.event("INFO", "finish",
                     f"监测完成：新增候选 {len(candidates)}，入库 {written}（dryRun={args.dry_run}），错误 {len(errors)}",
                     status=report["status"], runId=run_id, report=str(report_path))
        print(f"[SUMMARY] runId={run_id} status={report['status']} dryRun={args.dry_run} "
              f"candidates={len(candidates)} added={len(new_records)} written={written} errors={len(errors)}")
        for c in report["newCandidates"][:30]:
            print(f"  NEW  {c['name']}  ({c['sourceId']} pid={c['pid']}) -> {c['recordId']}")
        if len(report["newCandidates"]) > 30:
            print(f"  ... 另有 {len(report['newCandidates']) - 30} 条，见 {report_path}")
        if errors:
            print(f"  有 {len(errors)} 个错误；详见 {err_path} 与 {report_path}")
        has_write_error = any(e.get("phase") == "write" for e in errors)
        if has_write_error:
            return 2
        return 0 if report["status"] == "ok" else 1
    except Exception as exc:  # noqa: BLE001
        logger.error("fatal", exc, runId=run_id)
        try:
            report = {
                "runId": run_id, "startedAt": started_at, "finishedAt": now_iso(),
                "dryRun": bool(args.dry_run), "status": "failed",
                "error": str(exc), "errors": errors,
                "sources": source_stats,
            }
            (report_dir / f"{run_id}.json").write_text(
                json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
            (report_dir / "latest.json").write_text(
                json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
        except Exception:  # noqa: BLE001
            pass
        print(f"[FAIL] {exc}（详见 {err_path}）")
        return 2
    finally:
        release_lock(lock_path, run_id)


def clean_record_for_db(rec: dict) -> dict:
    return {k: v for k, v in rec.items() if not k.startswith("_")}


def public_record_preview(rec: dict, cfg: dict) -> dict:
    out = clean_record_for_db(rec)
    return {
        "id": out["id"], "brand": out["brand"], "name": out["name"],
        "year": out["year"], "auditStatus": out["auditStatus"],
        "priceCN": out["priceCN"], "source": out["source"],
        "specsGroup": out["specs"], "fieldAuditStatuses": {
            f["field"]: f["status"] for f in out["fieldAudit"]
        },
    }


if __name__ == "__main__":
    sys.exit(run())
