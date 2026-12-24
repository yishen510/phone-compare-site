# -*- coding: utf-8 -*-
"""new_model_watch 回归测试（unittest）。

覆盖本次修复的 bug：
- 跨品牌同型号归一化键冲突（小米 18 Pro vs iPhone 18 Pro）
- ZOL 列表页 class="small-page-next" 分页链接不被识别导致漏抓第 2 页
- 括号里版本名（典藏版/卫星通信版/摄影师套装…）被当成容量丢弃
- 容量串混写（16GB/+512GB）泄漏进型号名
- 配置缺少 schedule 时 --due 崩溃
- 残留锁文件永久阻塞后续运行
- 部分失败/写入失败的退出码语义
"""
from __future__ import annotations

import json
import os
import subprocess
import sys
import tempfile
import time
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SCRIPT = ROOT / "scripts" / "new_model_watch.py"
sys.path.insert(0, str(ROOT / "scripts"))

import new_model_watch as w  # noqa: E402


def base_record(name: str, brand: str = "Xiaomi") -> dict:
    return {
        "id": "fixture-" + str(abs(hash(name))),
        "brand": brand,
        "name": name,
        "priceCN": None,
        "auditStatus": "needs_parameter_price_audit",
    }


class CanonicalKeyTests(unittest.TestCase):
    def test_cross_brand_same_model_number_not_collapsed(self):
        self.assertNotEqual(w.canonical_key("小米 18 Pro"), w.canonical_key("iPhone 18 Pro"))
        self.assertNotEqual(w.canonical_key("iQOO 16"), w.canonical_key("iPhone 16"))
        self.assertNotEqual(w.canonical_key("一加 16"), w.canonical_key("iQOO 16"))
        self.assertEqual(w.canonical_key("小米 18 Pro"), "xiaomi|18pro")
        self.assertEqual(w.canonical_key("iPhone 18 Pro"), "apple|18pro")

    def test_brand_alias_and_style_variants_map_to_same_key(self):
        self.assertEqual(w.canonical_key("REDMI K90 至尊版"), w.canonical_key("Redmi K90至尊版"))
        self.assertEqual(w.canonical_key("REDMI K90 至尊版"), w.canonical_key("红米 K90 至尊版（12GB+256GB）"))
        self.assertEqual(w.canonical_key("努比亚红魔 11S Pro"), w.canonical_key("红魔 11S Pro"))
        self.assertEqual(w.canonical_key("三星 Galaxy S25"), w.canonical_key("Galaxy S25"))
        self.assertEqual(w.canonical_key("HUAWEI Mate X8 典藏版"), w.canonical_key("华为 Mate X8 典藏版"))
        self.assertEqual(w.canonical_key("Mate X8 典藏版", "Huawei"), "huawei|matex8典藏版")
        self.assertNotEqual(w.canonical_key("HUAWEI Mate X8 典藏版"), w.canonical_key("HUAWEI Mate X8"))

    def test_empty_model_after_brand_only_returns_empty(self):
        self.assertEqual(w.canonical_key("OPPO"), "")
        self.assertEqual(w.canonical_key("（12GB+256GB）"), "")

    def test_brand_field_fallback_only_when_name_has_no_brand(self):
        self.assertEqual(w.canonical_key("18 Pro", "Xiaomi"), "xiaomi|18pro")
        self.assertEqual(w.canonical_key("红魔 11S Pro", "nubia"), "nubia|11spro")


class DisplayNameTests(unittest.TestCase):
    def test_variant_inside_parentheses_is_kept(self):
        cases = [
            ("HUAWEI Mate X8(16GB/512GB/典藏版)", ["华为", "HUAWEI"], "HUAWEI", "HUAWEI Mate X8 典藏版"),
            ("OPPO Find X9 Ultra(16GB/1TB/卫星通信版)", ["OPPO"], "OPPO", "OPPO Find X9 Ultra 卫星通信版"),
            ("vivo X300 Ultra(16GB/1TB摄影师套装)", ["vivo"], "vivo", "vivo X300 Ultra 摄影师套装"),
            ("小米18 Pro（16GB/1TB/特别版）", ["小米"], "小米", "小米 18 Pro 特别版"),
        ]
        for raw, aliases, prefix, expected in cases:
            self.assertEqual(w.format_display_name(raw, aliases, prefix), expected)

    def test_capacity_and_network_tokens_are_dropped(self):
        self.assertEqual(w.format_display_name("魅族17 Pro（8GB/128GB/全网通/5G版）", ["魅族", "MEIZU"], "魅族"), "魅族 17 Pro")
        self.assertEqual(w.format_display_name("vivo X300s()16GB/+512GB", ["vivo"], "vivo"), "vivo X300s")
        self.assertEqual(w.format_display_name("Redmi K90至尊版（12GB/256GB）", ["红米", "Redmi"], "REDMI"), "REDMI K90 至尊版")

    def test_only_brand_title_becomes_empty(self):
        self.assertEqual(w.format_display_name("OPPO (16GB/1TB)", ["OPPO"], "OPPO"), "")


class PaginationTests(unittest.TestCase):
    def test_small_page_next_class_link_is_detected(self):
        html = (
            '<div class="small-page"><span class="small-page-active"><b>1</b>/2</span>'
            '<a href="/cell_phone_index/subcate57_50840_list_1_s11112_1_2_0_2.html" '
            'class="small-page-next">&nbsp;</a></div>'
        )
        url = w.find_next_page_url(
            html,
            "https://detail.zol.com.cn/cell_phone_index/subcate57_50840_list_s11112_1.html",
        )
        self.assertEqual(
            url,
            "https://detail.zol.com.cn/cell_phone_index/subcate57_50840_list_1_s11112_1_2_0_2.html",
        )

    def test_last_page_span_is_not_a_link(self):
        html = '<div class="small-page"><span class="small-page-next">&nbsp;</span></div>'
        self.assertIsNone(w.find_next_page_url(html, "https://detail.zol.com.cn/x.html"))

    def test_text_next_link_fallback_and_urljoin(self):
        html = '<a href="subcate57_1_list_s11112_1_2.html">下一页</a>'
        self.assertEqual(
            w.find_next_page_url(html, "https://detail.zol.com.cn/cell_phone_index/page1.html"),
            "https://detail.zol.com.cn/cell_phone_index/subcate57_1_list_s11112_1_2.html",
        )


class EndToEndTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory(prefix="nmw_test_")
        self.dir = Path(self.tmp.name)
        self.db_path = self.dir / "phones.json"
        self.items_path = self.dir / "items.json"
        self.config_path = self.dir / "config.json"

    def tearDown(self):
        self.tmp.cleanup()

    def write_fixture(self, items: list[dict], db: list[dict], *, omit_schedule: bool = False) -> dict:
        self.db_path.write_text(json.dumps(db, ensure_ascii=False), encoding="utf-8")
        self.items_path.write_text(json.dumps({"items": items}, ensure_ascii=False), encoding="utf-8")
        cfg = {
            "version": 1,
            "enabled": True,
            "paths": {
                "database": str(self.db_path),
                "detailDir": str(self.dir / "detail"),
                "logFile": str(self.dir / "logs" / "watch.log"),
                "errorLogFile": str(self.dir / "logs" / "errors.log"),
                "reportDir": str(self.dir / "reports"),
                "downloadDir": str(self.dir / "downloads"),
                "stateFile": str(self.dir / "state.json"),
                "lockFile": str(self.dir / "watch.lock"),
            },
            "filters": {"requireDigit": True, "excludeNamePatterns": ["套装", "防窥屏", "手写笔"]},
            "sources": [{
                "id": "fixture-json",
                "enabled": True,
                "type": "json_list",
                "url": self.items_path.as_uri(),
                "brand": "Xiaomi",
                "brandAliases": ["小米", "Xiaomi"],
                "namePrefix": "小米",
                "idPrefix": "auto-fixture",
            }],
        }
        if not omit_schedule:
            cfg["schedule"] = {"intervalHours": 24, "lockStaleHours": 2}
        self.config_path.write_text(json.dumps(cfg, ensure_ascii=False), encoding="utf-8")
        return cfg

    def run_script(self, *extra: str) -> subprocess.CompletedProcess:
        env = dict(os.environ, PYTHONIOENCODING="utf-8")
        return subprocess.run(
            [sys.executable, str(SCRIPT), "--config", str(self.config_path), *extra],
            capture_output=True, text=True, encoding="utf-8", errors="replace",
            env=env, timeout=120,
        )

    def test_cross_brand_new_model_is_added_and_rerun_is_idempotent(self):
        # 库里已有 iPhone 18 Pro；小米 18 Pro 是不同品牌的新机，必须入库而不是被当成重复
        db = [base_record("iPhone 18 Pro", "Apple"), base_record("小米 18", "Xiaomi")]
        self.write_fixture(
            [{"id": "9001", "name": "小米18 Pro（16GB/512GB）"},
             {"id": "9002", "name": "小米18 Pro（12GB/256GB）"},
             {"id": "9003", "name": "小米18（12GB+256GB）"}],
            db,
        )
        r1 = self.run_script()
        self.assertEqual(r1.returncode, 0, r1.stdout + r1.stderr)
        saved = json.loads(self.db_path.read_text(encoding="utf-8"))
        names = [x["name"] for x in saved]
        self.assertEqual(len(saved), 3, names)  # 18 Pro 两个 SKU 合并为 1 条；18 已存在跳过
        new = [x for x in saved if x["id"].startswith("auto-fixture-")][0]
        self.assertEqual(new["name"], "小米 18 Pro")
        self.assertEqual(new["auditStatus"], "needs_parameter_price_audit")
        self.assertEqual(len(new["fieldAudit"]), 9)
        self.assertFalse(new["eligibleForRanking"])
        self.assertTrue((self.dir / "detail" / "auto-fixture-9001.json").exists())

        # 重复检查：不重复入库
        r2 = self.run_script()
        self.assertEqual(r2.returncode, 0, r2.stdout + r2.stderr)
        self.assertIn("added=0 written=0", r2.stdout)
        saved2 = json.loads(self.db_path.read_text(encoding="utf-8"))
        self.assertEqual(len(saved2), 3)

    def test_bundle_and_accessory_listings_are_excluded(self):
        self.write_fixture(
            [{"id": "9601", "name": "小米18 Pro 摄影师套装"},
             {"id": "9602", "name": "小米18 Pro 灵盾防窥屏"},
             {"id": "9603", "name": "小米18 Pro 手写笔套装"},
             {"id": "9604", "name": "小米18 Pro 典藏版"}],
            [],
        )
        r = self.run_script()
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        saved = json.loads(self.db_path.read_text(encoding="utf-8"))
        self.assertEqual([x["name"] for x in saved], ["小米 18 Pro 典藏版"])
        report = json.loads((self.dir / "reports" / "latest.json").read_text(encoding="utf-8"))
        self.assertEqual(report["totals"]["excludedBundle"], 3)
        self.assertEqual(len(report["excludedSample"]), 3)
        # 再跑一次也不会把被排除的套装当新机入库
        r2 = self.run_script()
        self.assertEqual(r2.returncode, 0)
        self.assertEqual(len(json.loads(self.db_path.read_text(encoding="utf-8"))), 1)

    def test_missing_schedule_key_with_due_does_not_crash(self):
        self.write_fixture([{"id": "9100", "name": "小米19"}], [], omit_schedule=True)
        r = self.run_script("--due")
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertIn("added=1", r.stdout)

    def test_stale_lock_from_dead_process_is_reclaimed(self):
        self.write_fixture([{"id": "9200", "name": "小米20"}], [])
        lock = self.dir / "watch.lock"
        lock.write_text(json.dumps({"pid": 999999, "runId": "dead-run", "startedAt": "2026-01-01T00:00:00+08:00"}),
                        encoding="utf-8")
        old = time.time() - 60
        os.utime(lock, (old, old))
        r = self.run_script()
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertIn("added=1", r.stdout)
        self.assertFalse(lock.exists())

    def test_active_lock_blocks_with_exit_code_3(self):
        self.write_fixture([{"id": "9300", "name": "小米21"}], [])
        lock = self.dir / "watch.lock"
        lock.write_text(json.dumps({"pid": os.getpid(), "runId": "live-run", "startedAt": "2026-01-01T00:00:00+08:00"}),
                        encoding="utf-8")
        r = self.run_script()
        self.assertEqual(r.returncode, 3, r.stdout + r.stderr)
        self.assertTrue(lock.exists())
        self.assertEqual(len(json.loads(self.db_path.read_text(encoding="utf-8"))), 0)

    def test_write_failure_keeps_traceback_and_exits_2(self):
        self.write_fixture([{"id": "9400", "name": "小米22"}], [])
        # 让数据库路径变成目录，读取/写入必然失败
        self.db_path.unlink()
        self.db_path.mkdir()
        r = self.run_script()
        self.assertEqual(r.returncode, 2, r.stdout + r.stderr)
        errors_log = (self.dir / "logs" / "errors.log").read_text(encoding="utf-8")
        rec = json.loads(errors_log.strip().splitlines()[-1])
        self.assertEqual(rec["level"], "ERROR")
        self.assertIn("traceback", rec)
        self.assertIn("context", rec)

    def test_bad_json_source_logs_parse_error_and_exits_1(self):
        self.write_fixture([{"id": "9500", "name": "小米23"}], [])
        self.items_path.write_text("{not json", encoding="utf-8")
        r = self.run_script()
        self.assertEqual(r.returncode, 1, r.stdout + r.stderr)
        errors_log = (self.dir / "logs" / "errors.log").read_text(encoding="utf-8")
        rec = json.loads(errors_log.strip().splitlines()[-1])
        self.assertEqual(rec["phase"], "source")
        self.assertEqual(rec["context"].get("errorPhase"), "parse")
        self.assertIn("traceback", rec)


if __name__ == "__main__":
    unittest.main(verbosity=2)
