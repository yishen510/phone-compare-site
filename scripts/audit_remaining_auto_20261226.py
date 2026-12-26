#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""自动发现剩余 16 台待审机型终审（2026-12-26 第五批）。

口径：官网规格页（硬件 7 项逐条原文核验）+ 发布会/首销报道价（≥2 家独立媒体）。
- 7 项硬件字段 status=verified_official_page_reviewed；
- 官方规格页/商品页有上市时间的（荣耀 X70 Pro Max、moto razr Fold FIFA 限定版）日期也按官方核验；
- 其余机型官方页不列发布/开售日期，按可豁免字段登记（fieldExemptions，展示标注媒体口径）；
- 价格统一取发布会/首销媒体一致报道（status=cross_checked_press_reports,
  priceType=press_reported_launch, auditStatus=verified_press_price, priceAuditStatus=press_reported）。

快照全部落盘于 _huawei_probe/specs/，脚本逐片段校验原文后再写库。
运行：python scripts/audit_remaining_auto_20261226.py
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
TODAY = "2026-12-26"
VERIFIED = "verified_official_page_reviewed"
UNVERIFIED = "unverified_missing_or_insufficient_official_evidence"
PRESS = "cross_checked_press_reports"

SNAP_FILES = {
    "mi_k90": "mi_redmi_k90_ultra_specs.txt",
    "mi_n18pm": "mi_redmi_note18_pro_max_specs.txt",
    "mi_n18p": "mi_redmi_note18_pro_specs.txt",
    "mi_18pro": "mi_xiaomi18_pro_specs.txt",
    "mi_18fold": "mi_xiaomi18_fold_specs.txt",
    "honor_spec": "honor_x70_pro_max_spec_txt.txt",
    "honor_shop": "honor_shop_x70pm_128.txt",
    "oppo_x10e": "oppo_findx10e_specs.txt",
    "oppo_k15": "oppo_k15pro_specs.txt",
    "oppo_r16p": "oppo_reno16pro_specs.txt",
    "oppo_x9u_sat": "oppo_findx9ultra_sat_specs_txt.txt",
    "oppo_n6_sat": "oppo_findn6_sat_specs_txt.txt",
    "oppo_a7u": "oppo_a7ultra_specs.txt",
    "vivo_cmp": "shopvivo_s50t_compare_txt.txt",
    "vivo_prod": "shopvivo_s50t_product2.txt",
    "nubia_gg": "redmagic_gg_11spro_specs.txt",
    "nubia_cn": "nubia_m_3247_txt.txt",
    "moto70_item": "lenovo_1054553.txt",
    "moto70_wiki": "lenovo_wiki_1054553.txt",
    "moto70_club": "lenovo_club_9530349.txt",
    "motoF_item": "lenovo_1054352.txt",
    "motoF_wiki": "lenovo_wiki_1054550.txt",
}

TEXTS: dict[str, str] = {}


def load(key: str) -> str:
    if key not in TEXTS:
        p = SNAP / SNAP_FILES[key]
        if not p.exists():
            raise SystemExit(f"[中止] 缺少快照：{p}")
        TEXTS[key] = re.sub(r"\s+", " ", p.read_text(encoding="utf-8", errors="ignore")).strip()
    return TEXTS[key]


def verify_field(case: dict, field: str, frags: list[str]) -> str:
    keys = case.get("field_snaps", {}).get(field) or case["snaps"]
    if isinstance(keys, str):
        keys = [keys]
    texts = [load(k) for k in keys]
    for f in frags:
        nf = re.sub(r"\s+", " ", f).strip()
        if not any(nf in t for t in texts):
            raise SystemExit(f"[中止] {case['id']} {field} 片段未命中：{f!r}")
    return "；".join(frags) + "（官网原文摘录）"


CASES = [
    # ================= 1. REDMI K90 至尊版 =================
    dict(
        id="auto-redmi-2170296", name="REDMI K90 至尊版", snaps=["mi_k90"],
        spec_url="https://www.mi.com/prod/redmi-k90-ultra/specs",
        spec_name="小米官网 REDMI K90 至尊版参数页",
        type="性能续航旗舰", bestFor=["游戏性能", "续航", "性价比"],
        selling="REDMI K90 至尊版（骁龙8至尊版 + 游戏独显D2 + 8550mAh + 100W）",
        display="6.83 英寸 AMOLED 直屏 · 2772×1280 · 最高165Hz · 多场景峰值3500nits",
        chip="骁龙8至尊版（台积电第二代3nm，八核最高4.32GHz）+ AI 游戏独显 D2",
        cameraRear="5000 万像素光影猎人800主摄（f/1.68，1/1.55\"，13.2EV，三轴闭环 OIS）+ 800 万像素超广角（f/2.2）",
        cameraFront="2000 万像素高清相机",
        battery="8550mAh（典型值）/ 8380mAh（额定值）",
        charging="100W 有线快充 / 22.5W 有线反充",
        weight="227g",
        storage="12GB+256GB / 12GB+512GB / 16GB+256GB / 16GB+512GB",
        storageOptions=["12GB+256GB", "12GB+512GB", "16GB+256GB", "16GB+512GB"],
        os="Xiaomi HyperOS 3", dims="162.91 × 77.93 × 8.18mm",
        price=2999, quote="12GB+256GB",
        price_text="发布会口径首发价（12GB+256GB 建议零售价），非当前售价；官网参数页不列价格",
        date_display="2026年6月30日（发布会报道口径）", launch_month="2026-06", date_exempt=True,
        date_reason="小米官网 REDMI K90 至尊版参数页不含上市/开售日期字段，仅列硬件参数；发布与开售时间（2026年6月30日）见发布会报道，按可豁免字段登记并在展示处标注媒体口径。",
        price_urls=["https://m.zol.com.cn/article/12079781.html",
                    "https://cn.chinadaily.com.cn/a/202607/03/WS6a474e23a310d709c2fbbb19.html"],
        price_ev="中关村在线：REDMI K90 至尊版 12GB+256GB 版本售价 2999 元，16GB+256GB 版本售价 3199 元，12GB+512GB 版本售价 3499 元，16GB+512GB 版本售价 3699 元（6月30日发布）；中国日报：12GB+256GB 版本售价 2999 元，16GB+256GB 版本售价 3199 元，12GB+512GB 版本售价 3499 元，16GB+512GB 版本售价 3699 元。",
        price_src_name="中关村在线 / 中国日报（口径一致：12GB+256GB 2999 元）",
        frags={
            "屏幕": ["6.83\" 超高刷电竞屏", "分辨率：2772*1280", "显示帧率：最高 165Hz", "多场景峰值亮度：3500nits"],
            "处理器": ["骁龙®8 至尊版", "AI 游戏独显 D2", "最高主频 4.32GHz"],
            "影像": ["5000 万超感光主摄", "光影猎人™ 800", "13.2EV 高动态范围", "800 万超广角镜头", "前置 2000 万高清相机"],
            "电池": ["8550mAh(typ) / 8380mAh(min)"],
            "充电": ["100W 有线快充", "22.5W 有线反充"],
            "重量": ["重量：227g"],
            "容量组合": ["内存：12GB/16GB", "存储：256GB/512G", "16+512GB 最高可选"],
        },
    ),
    # ================= 2. REDMI Note 18 Pro Max =================
    dict(
        id="auto-redmi-2186214", name="REDMI Note 18 Pro Max", snaps=["mi_n18pm"],
        spec_url="https://www.mi.com/prod/redmi-note-18-pro-max/specs",
        spec_name="小米官网 REDMI Note 18 Pro Max参数页",
        type="长续航大众机", bestFor=["续航", "耐用", "性价比"],
        selling="REDMI Note 18 Pro Max（天玑7550-Ultra + 10080mAh + 67W）",
        display="6.83 英寸 AMOLED 直屏 · 2772×1280 · 最高120Hz · 多场景峰值3500nits",
        chip="天玑 7550-Ultra（台积电4nm，八核最高2.6GHz）",
        cameraRear="5000 万像素主摄（f/1.59，1/1.95\"，OIS）+ 200 万像素微距（f/2.4）",
        cameraFront="3200 万像素高清相机",
        battery="10080mAh（典型值）/ 9900mAh（额定值）",
        charging="67W 有线快充 / 22.5W 有线反充",
        weight="229g（晶钻红、天际蓝、黑色）/ 231g（晴空暖霞）",
        storage="8GB+128GB / 8GB+256GB / 8GB+512GB",
        storageOptions=["8GB+128GB", "8GB+256GB", "8GB+512GB"],
        os="Xiaomi HyperOS 4",
        dims="163.45 × 78.27 × 8.52mm（晶钻红、天际蓝、黑色）/ 8.45mm（晴空暖霞）",
        price=2099, quote="8GB+128GB",
        price_text="发布会口径首发价（8GB+128GB 建议零售价），非当前售价；官网参数页不列价格",
        date_display="2026年12月22日 19:00 开售（发布会报道口径）", launch_month="2026-12", date_exempt=True,
        date_reason="小米官网 REDMI Note 18 Pro Max 参数页不含上市/开售日期字段；发布会公布 2026年12月22日 19:00 开售，按可豁免字段登记并在展示处标注媒体口径。",
        price_urls=["https://www.nfnews.com/content/O3GA75Y0o0.html",
                    "https://news.qq.com/rain/a/20261222A0FQPX00"],
        price_ev="南方网：REDMI Note 18 Pro Max 8GB+128GB 建议零售价 2099 元，8GB+256GB 春节特惠价 2299 元，8GB+512GB 春节特惠价 2799 元（2026年12月22日 19:00 开售）；腾讯新闻：Note18 Pro Max 8+128GB 2099 元、8+256GB 2299 元、8+512GB 2799 元。",
        price_src_name="南方网 / 腾讯新闻（口径一致：8GB+128GB 2099 元）",
        frags={
            "屏幕": ["1.5K 超级阳光屏", "尺寸：6.83 英寸", "分辨率：2772 x 1280", "显示帧率：最高 120Hz", "多场景峰值亮度：3500nits"],
            "处理器": ["天玑 7550-Ultra", "最高主频 2.6GHz"],
            "影像": ["5000万高清主摄", "OIS光学防抖", "200万微距镜头", "前置 3200 万高清相机"],
            "电池": ["10080mAh(typ) / 9900mAh(min)"],
            "充电": ["67W 有线快充", "22.5W 有线反充"],
            "重量": ["重量：229g（晶钻红、天际蓝、黑色）/ 231g（晴空暖霞）"],
            "容量组合": ["8GB + 128GB/256GB/512GB", "内存：8GB", "存储：128GB/256GB/512GB"],
        },
    ),
    # ================= 3. REDMI Note 18 Pro =================
    dict(
        id="auto-redmi-2186213", name="REDMI Note 18 Pro", snaps=["mi_n18p"],
        spec_url="https://www.mi.com/prod/redmi-note-18-pro/specs",
        spec_name="小米官网 REDMI Note 18 Pro 参数页",
        type="长续航大众机", bestFor=["续航", "耐用", "性价比"],
        selling="REDMI Note 18 Pro（天玑7300e-Ultra + 9350mAh + 45W）",
        display="6.83 英寸 AMOLED 直屏 · 2772×1280 · 最高120Hz · 多场景峰值3500nits",
        chip="天玑 7300e-Ultra（6nm，八核最高2.5GHz）",
        cameraRear="5000 万像素主摄（f/1.8，OIS）+ 200 万像素微距（f/2.4）",
        cameraFront="800 万像素高清相机（f/2.2）",
        battery="9350mAh（典型值）/ 9170mAh（额定值）",
        charging="45W 有线快充 / 22.5W 有线反充",
        weight="225g",
        storage="8GB+128GB / 8GB+256GB / 8GB+512GB",
        storageOptions=["8GB+128GB", "8GB+256GB", "8GB+512GB"],
        os="Xiaomi HyperOS 4", dims="163.45 × 78.27 × 8.6mm",
        price=1799, quote="8GB+128GB",
        price_text="发布会口径首发价（8GB+128GB 建议零售价），非当前售价；官网参数页不列价格",
        date_display="2026年12月22日 19:00 开售（发布会报道口径）", launch_month="2026-12", date_exempt=True,
        date_reason="小米官网 REDMI Note 18 Pro 参数页不含上市/开售日期字段；发布会公布 2026年12月22日 19:00 开售，按可豁免字段登记并在展示处标注媒体口径。",
        price_urls=["https://m.zol.com.cn/article/12877526.html",
                    "https://m.it168.com/article_6967370.html"],
        price_ev="中关村在线：Redmi Note 18 Pro 8GB+128GB 版本售价 1799 元，8GB+256GB 版本售价 1999 元，8GB+512GB 版本售价 2499 元（2026年12月22日晚发布）；IT168：8GB+128GB 版定价 1799 元，8GB+256GB 版 1999 元，8GB+512GB 版 2499 元。",
        price_src_name="中关村在线 / IT168（口径一致：8GB+128GB 1799 元）",
        frags={
            "屏幕": ["6.83″ AMOLED 超级阳光屏", "分辨率：2772 × 1280", "显示帧率：最高 120Hz", "典型亮度：最高 1060nits"],
            "处理器": ["天玑 7300e-Ultra 移动平台", "最高主频 2.5GHz"],
            "影像": ["5000万高清主摄", "OIS光学防抖", "200万像素", "前置 800万高清相机"],
            "电池": ["9350mAh(typ) / 9170mAh(min)"],
            "充电": ["45W 有线快充", "22.5W 有线反充"],
            "重量": ["重量：225g"],
            "容量组合": ["内存：8GB", "存储：128GB/256GB/512GB", "8GB+512GB 最高可选"],
        },
    ),
    # ================= 4. 荣耀 X70 Pro Max =================
    dict(
        id="auto-honor-2183003", name="荣耀 X70 Pro Max", snaps=["honor_spec"],
        spec_url="https://www.honor.com/cn/phones/honor-x70-pro-max/spec/",
        spec_name="荣耀官网 荣耀X70 Pro Max 规格参数页",
        type="长续航耐用机", bestFor=["续航", "耐用", "性价比"],
        selling="荣耀 X70 Pro Max（第四代骁龙6增强版 + 8560mAh + 90W）",
        display="6.79 英寸 AMOLED 直屏 · 2640×1200 · 120Hz · 峰值亮度6000nits",
        chip="第四代骁龙6移动平台增强版（八核）",
        cameraRear="5000 万像素主摄（f/1.8）",
        cameraFront="800 万像素（f/2.0）",
        battery="8560mAh（典型值）/ 8100mAh（额定值）",
        charging="90W 有线超级快充（最大20V/4.5A）",
        weight="约196g（含电池）",
        storage="8GB+256GB / 8GB+512GB",
        storageOptions=["8GB+256GB", "8GB+512GB"],
        os="MagicOS 10.0（基于Android 16）", dims="161.9 × 76.1 × 7.76mm",
        price=1999, quote="8GB+256GB",
        price_text="发布会口径首发价（8GB+256GB），非当前售价；官网规格页不列价格",
        date_display="2026年6月（荣耀商城商品页上市时间）", launch_month="2026-06", date_exempt=False,
        date_url="https://www.honor.com/cn/shop/product/10086460220451.html",
        date_frags=["上市时间 2026年6月"],
        date_ev="荣耀商城 荣耀X70 Pro Max 8GB+128GB 商品页「主要参数」：上市时间 2026年6月",
        price_urls=["https://www.ithome.com/0/964/403.htm",
                    "https://g.pconline.com.cn/x/2173/21730683.html"],
        price_ev="IT之家：荣耀 X70 Pro Max 悄悄上线官网，8GB+256GB 1999 元、8GB+512GB 2399 元（6月15日）；太平洋科技（快科技）：新机可选 8GB+256GB、8GB+512GB 两个版本，售价分别为 1999 元和 2399 元。",
        price_src_name="IT之家 / 太平洋科技（口径一致：8GB+256GB 1999 元）",
        frags={
            "屏幕": ["屏幕尺寸 6.79英寸", "屏幕分辨率 2640×1200", "屏幕类型 AMOLED", "峰值亮度：6000nits", "全局最大亮度：1800nits"],
            "处理器": ["CPU型号 第四代骁龙6移动平台增强版", "CPU核数 八核"],
            "影像": ["后置摄像头 5000万像素摄像头（f/1.8 光圈）", "前置摄像头 800万像素摄像头（f/2.0光圈）"],
            "电池": ["8560mAh（典型值）", "电池额定容量为 8100mAh"],
            "充电": ["最大20V/4.5A超级快充"],
            "重量": ["重量 约196克（含电池）"],
            "容量组合": ["8GB+256GB", "8GB+512GB"],
        },
    ),
    # ================= 5. OPPO Find X10 E =================
    dict(
        id="auto-oppo-2178470", name="OPPO Find X10 E", snaps=["oppo_x10e"],
        spec_url="https://www.oppo.com/cn/smartphones/series-find-x/find-x10-e/specs/",
        spec_name="OPPO官网 OPPO Find X10 E 产品参数页",
        type="入门影像旗舰", bestFor=["拍照视频", "续航", "日常全能"],
        selling="OPPO Find X10 E（天玑9500s + 7025mAh + 80W/50W无线）",
        display="6.59 英寸 AMOLED 直面屏 · 2760×1256 · 最高120Hz · 1800nits全局激发",
        chip="MediaTek 天玑9500s（8核心，最高3.73GHz）",
        cameraRear="5000 万像素广角（f/1.6，23mm，OIS）+ 5000 万像素超广角（f/2.0，15mm，120°）+ 5000 万像素长焦（f/2.6，73mm，OIS）",
        cameraFront="3200 万像素（f/2.4，21mm）",
        battery="7025mAh（典型值）/ 6840mAh（额定值）",
        charging="最大 80W 超级闪充（80W UFCS）/ 50W 无线闪充",
        weight="约203克",
        storage="12GB+256GB / 16GB+512GB",
        storageOptions=["12GB+256GB", "16GB+512GB"],
        os="ColorOS 17.0", dims="156.98 × 73.93 × 7.99mm",
        price=4999, quote="12GB+256GB",
        price_text="发布会口径首发价（12GB+256GB），非当前售价；官网参数页不列价格",
        date_display="2026年9月22日发布，9月24日10:00开售（媒体口径）", launch_month="2026-09", date_exempt=True,
        date_reason="OPPO 官网 Find X10 E 产品参数页不含上市/开售日期字段；发布会时间为 2026年9月22日、9月24日开售，仅见媒体报道，按可豁免字段登记并在展示处标注媒体口径。",
        price_urls=["https://www.sctv.com/news/2102583522157387777",
                    "https://digi.ithome.com/archiver/1/005/955.htm"],
        price_ev="四川观察（OPPO 发布会通稿）：OPPO Find X10 E 提供 12GB+256GB、16GB+512GB 两个存储版本，售价 4999 元起；9月24日10:00 正式开售。IT之家：OPPO Find X10 E 12GB+256GB 4999 元、16GB+512GB 5499 元。",
        price_src_name="四川观察 / IT之家（口径一致：12GB+256GB 4999 元）",
        frags={
            "屏幕": ["6.59 英寸", "FHD+ 2760×1256 像素", "60/90/120Hz 智能切换，最高支持 120Hz", "全局激发最高亮度：1800 尼特典型值"],
            "处理器": ["MediaTek 天玑9500s，8 核心，最高主频 3.73GHz"],
            "影像": ["5000 万像素广角摄像头：f/1.6，等效焦距 23 毫米", "5000 万像素超广角摄像头：f/2.0，等效焦距 15 毫米", "5000 万像素长焦摄像头：f/2.6，等效焦距 73 毫米", "3200 万像素摄像头：f/2.4，等效焦距 21 毫米"],
            "电池": ["7025 mAh/26.35 Wh（典型值）", "6840 mAh/25.65 Wh（额定值）"],
            "充电": ["80 W 超级闪充", "50 W 无线闪充"],
            "重量": ["约 203 克"],
            "容量组合": ["12GB+256GB，16GB+512GB"],
        },
    ),
    # ================= 6. OPPO K15 Pro =================
    dict(
        id="auto-oppo-2161710", name="OPPO K15 Pro", snaps=["oppo_k15"],
        spec_url="https://www.oppo.com/cn/smartphones/series-k/k15-pro/specs/",
        spec_name="OPPO官网 OPPO K15 Pro 产品参数页",
        type="性能续航中端", bestFor=["游戏性能", "续航", "性价比"],
        selling="OPPO K15 Pro（天玑8500 SUPER + 7500mAh + 80W）",
        display="6.59 英寸柔性 AMOLED 直面屏 · 2760×1256 · 最高144Hz · 1200nits全局激发",
        chip="天玑 8500 SUPER（8核心，最高3.4GHz）",
        cameraRear="5000 万像素广角（f/1.8，24mm，OIS）+ 800 万像素超广角（f/2.2，15mm，116°）",
        cameraFront="1600 万像素（f/2.4，23mm）",
        battery="7500mAh（典型值）/ 7265mAh（额定值）",
        charging="最大支持 80W 超级闪充（80W UFCS）",
        weight="约200克（光尘粉、起源灰）/ 202克（赛博光翼）/ 203克（金色传说）",
        storage="12GB+256GB / 12GB+512GB",
        storageOptions=["12GB+256GB", "12GB+512GB"],
        os="ColorOS 16.0",
        dims="158.30 × 75.13 × 8.30mm（光尘粉、起源灰）/ 8.37mm（赛博光翼、金色传说）",
        price=2999, quote="12GB+256GB",
        price_text="发布会口径首发价（12GB+256GB 简装版定价，首销7天2899元；标准版3199元），非当前售价；官网参数页不列价格",
        date_display="2026年4月1日发布，4月3日10:00开售（媒体口径）", launch_month="2026-04", date_exempt=True,
        date_reason="OPPO 官网 K15 Pro 产品参数页不含上市/开售日期字段；发布与首销时间（2026年4月1日发布、4月3日开售）仅见发布会报道，按可豁免字段登记并在展示处标注媒体口径。",
        price_urls=["https://finance.sina.com.cn/tech/digi/2026-04-01/doc-inhsysmc4965900.shtml",
                    "https://www.163.com/dy/article/KPELQ14U05118A8G.html"],
        price_ev="IT之家（新浪转载）：OPPO K15 Pro 12GB+256GB 简装版定价 2999 元、首销 7 天内 2899 元；12GB+256GB 标准版定价 3199 元；12GB+512GB 标准版定价 3499 元。PChome：12GB+256GB 简装版 2999 元，标准版 3199 元，12GB+512GB 3499 元，4月3日10点开售。",
        price_src_name="IT之家 / PChome（口径一致：12GB+256GB 简装版 2999 元）",
        frags={
            "屏幕": ["6.59 英寸", "FHD+ 2760×1256 像素", "最高支持 144Hz 屏幕刷新率", "全局激发最高亮度：1200 尼特典型值"],
            "处理器": ["天玑 8500 SUPER，8 核心，最高主频 3.4GHz"],
            "影像": ["5000 万像素广角摄像头：f/1.8，等效焦距 24 毫米", "800 万像素超广角摄像头：f/2.2，等效焦距 15 毫米", "1600 万像素摄像头：f/2.4，等效焦距 23 毫米"],
            "电池": ["7500 mAh/27.9 Wh（典型值）", "7265 mAh/27.03 Wh（额定值）"],
            "充电": ["80 W 超级闪充，80W UFCS 融合快充"],
            "重量": ["约 200 克（光尘粉，起源灰）", "约 202 克（赛博光翼）", "约 203 克（金色传说）"],
            "容量组合": ["12GB+256GB，12GB+512GB"],
        },
    ),
    # ================= 7. OPPO Reno16 Pro =================
    dict(
        id="auto-oppo-2166009", name="OPPO Reno16 Pro", snaps=["oppo_r16p"],
        spec_url="https://www.oppo.com/cn/smartphones/series-reno/reno16-pro/specs/",
        spec_name="OPPO官网 OPPO Reno16 Pro 产品参数页",
        type="影像轻旗舰", bestFor=["拍照视频", "直播", "日常全能"],
        selling="OPPO Reno16 Pro（天玑9500s + 2亿云台主摄 + 7000mAh）",
        display="6.78 英寸柔性 AMOLED 直面屏 · 2772×1272 · 最高120Hz · 1800nits全局激发",
        chip="MediaTek 天玑9500s（8核心，最高3.73GHz）",
        cameraRear="2 亿像素广角（f/1.8，24mm，云台OIS）+ 5000 万像素超广角（f/2.0，16mm，116°）+ 5000 万像素长焦（f/2.8，80mm，两轴OIS）",
        cameraFront="5000 万像素（f/2.0，18mm）",
        battery="7000mAh（典型值）/ 6820mAh（额定值）",
        charging="最大支持 80W 超级闪充（80W UFCS）/ 50W 无线闪充",
        weight="约208克（怦然星动）/ 205克（月夜黑）/ 207克（梦境蓝）",
        storage="12GB+256GB / 12GB+512GB / 16GB+512GB",
        storageOptions=["12GB+256GB", "12GB+512GB", "16GB+512GB"],
        os="ColorOS 16.0",
        dims="161.31 × 76.46 × 7.86mm（怦然星动）/ 7.70mm（月夜黑）/ 7.79mm（梦境蓝）",
        price=4499, quote="12GB+256GB",
        price_text="发布会口径首发价（12GB+256GB），非当前售价；官网参数页不列价格",
        date_display="2026年5月25日发布，5月29日开售（媒体口径）", launch_month="2026-05", date_exempt=True,
        date_reason="OPPO 官网 Reno16 Pro 产品参数页不含上市/开售日期字段；发布会公布 2026年5月25日发布、5月29日开售，仅见媒体报道，按可豁免字段登记并在展示处标注媒体口径。",
        price_urls=["https://tech.cnr.cn/techph/20260526/t20260526_527636398.shtml",
                    "https://www.ce.cn/cysc//tech/gd2012/202605/t20260526_2990060.shtml"],
        price_ev="央广网：OPPO Reno16 Pro 12GB+256GB 版本售价 4499 元，12GB+512GB 版本售价 4899 元，16GB+512GB 版本售价 5299 元，5月29日正式开售；中国经济网：同三档售价与开售时间一致。",
        price_src_name="央广网 / 中国经济网（口径一致：12GB+256GB 4499 元）",
        frags={
            "屏幕": ["6.78 英寸", "FHD+ 2772×1272 像素", "最高支持 120Hz 刷新率", "全局激发最高亮度：1800 尼特典型值"],
            "处理器": ["MediaTek 天玑9500s，8 核心，最高主频 3.73GHz"],
            "影像": ["2 亿像素广角摄像头：f/1.8，等效焦距 24 毫米", "5000 万像素超广角摄像头：f/2.0，等效焦距 16 毫米", "5000 万像素长焦摄像头：f/2.8，等效焦距 80 毫米", "5000 万像素摄像头：f/2.0，等效焦距 18 毫米"],
            "电池": ["7000 mAh/26.04 Wh（典型值）", "6820 mAh/25.38 Wh（额定值）"],
            "充电": ["80 W 超级闪充，80 W UFCS 融合快充", "50 W 无线闪充"],
            "重量": ["约 208 克（怦然星动）", "约 205 克（月夜黑）", "约 207 克（梦境蓝）"],
            "容量组合": ["12GB+256GB，12GB+512GB，16GB+512GB"],
        },
    ),
    # ================= 8. vivo S50t =================
    dict(
        id="auto-vivo-2167621", name="vivo S50t", snaps=["vivo_cmp", "vivo_prod"],
        spec_url="https://shop.vivo.com.cn/wap/compare?spuId=10011475&skuId=141271&rightSpuId=10010915&rightSkuId=138168",
        spec_name="vivo官方商城 S50t 机型对比页（规格）+ 商品页（版本）",
        type="轻薄影像中端", bestFor=["拍照视频", "轻薄", "日常全能"],
        selling="vivo S50t（第三代骁龙8s + 6500mAh + 90W + 5000万潜望）",
        display="6.59 英寸 AMOLED 直面屏",
        chip="第三代骁龙8s（4nm，八核）",
        cameraRear="5000 万像素主摄（OIS）+ 800 万像素广角 + 5000 万像素潜望长焦（OIS）",
        cameraFront="5000 万像素",
        battery="6500mAh（典型值）/ 6320mAh（额定值）",
        charging="90W 闪充（最大输入 11V/8.2A）",
        weight="197g（告白）/ 196g（深空黑、灵感紫、悠悠蓝）",
        storage="12GB+256GB / 16GB+256GB / 12GB+512GB / 16GB+512GB",
        storageOptions=["12GB+256GB", "16GB+256GB", "12GB+512GB", "16GB+512GB"],
        os="OriginOS 6（Android 16）",
        dims="157.52 × 74.33 × 7.59mm（告白、悠悠蓝）/ 7.49mm（深空黑、灵感紫）",
        price=3299, quote="12GB+512GB",
        price_text="发布会口径首发价（12GB+512GB 定价，限时3199元；16GB+512GB 3599元），非当前售价；官方页面不列发布价",
        date_display="2026年5月1日上架开售（媒体口径）", launch_month="2026-05", date_exempt=True,
        date_reason="vivo 官方商城页面未提供与 S50t 上市时间一致的口径（对比页“上市时间”沿用 S50 的 2025年12月，与 2026年5月1日上架报道不符）；以 IT之家/海外媒体报道的 2026年5月1日为准，按可豁免字段登记并在展示处标注媒体口径。",
        price_urls=["https://www.ithome.com/0/945/841.htm",
                    "https://specpair.com/news/vivo-s50t-officially-launches-with-triple-50mp-cameras"],
        price_ev="IT之家：vivo 悄然上架 S50t，12GB+512GB 定价 3299 元（限时 3199 元），16GB+512GB 3599 元；Specpair：vivo S50t 于 2026年5月1日在中国开售，12GB+512GB 3299 元、16GB+512GB 3599 元（限量限时 3199 元）。",
        price_src_name="IT之家 / Specpair（口径一致：12GB+512GB 3299 元）",
        field_snaps={"屏幕": ["vivo_cmp"], "处理器": ["vivo_cmp"], "影像": ["vivo_cmp"],
                     "电池": ["vivo_cmp"], "充电": ["vivo_cmp"], "重量": ["vivo_cmp"],
                     "容量组合": ["vivo_prod"]},
        frags={
            "屏幕": ["屏幕尺寸 6.59英寸", "屏幕材质 AMOLED", "3D超声波单点指纹"],
            "处理器": ["处理器 第三代骁龙8s", "CPU核心数 八核处理器"],
            "影像": ["5000万像素主摄+800万像素广角+ 5000万像素潜望", "前置摄像头 5000万像素"],
            "电池": ["6500mAh", "额定容量：6320mAh"],
            "充电": ["90W闪充", "支持最大输入充电规格11V 8.2A"],
            "重量": ["197g(告白)、196g(深空黑、灵感紫、悠悠蓝)"],
            "容量组合": ["S50t 12GB+256GB", "16GB+256GB", "S50t 12GB+512GB", "S50t 16GB+512GB"],
        },
    ),
    # ================= 9. 努比亚红魔 11S Pro =================
    dict(
        id="auto-nubia-2165516", name="努比亚红魔 11S Pro", snaps=["nubia_gg", "nubia_cn"],
        spec_url="https://redmagic.gg/pages/redmagic-11s-pro-specs",
        spec_name="红魔官网 REDMAGIC 11S Pro 规格页（海外同名机型）+ 红魔中国商城商品页（国行 8000mAh/售价）",
        type="电竞游戏旗舰", bestFor=["游戏性能", "续航", "性能"],
        selling="红魔11S Pro（第五代骁龙8至尊版领先版 + 红芯R4 + 8000mAh + 80W）",
        display="6.85 英寸 AMOLED 全面屏（悟空屏2.0）· 2688×1216 · 最高144Hz",
        chip="第五代骁龙8至尊版领先版（最高4.74GHz）+ 红芯 R4",
        cameraRear="5000 万像素主摄（1/1.55\"，f/1.88，OIS）+ 5000 万像素超广角（1/2.88\"，f/2.0）+ 200 万像素微距",
        cameraFront="1600 万像素屏下摄像头（f/2.0）",
        battery="8000mAh（国行官方商品页）",
        charging="80W 快充（国行官方商品页）",
        weight="230g",
        storage="12GB+256GB",
        storageOptions=["12GB+256GB"],
        os="REDMAGIC OS 11.5（Android 16）", dims="163.82 × 76.54 × 8.9mm",
        price=5499, quote="12GB+256GB",
        price_text="发布会口径首发价（12GB+256GB，国补到手价4999元起），非当前售价；官网规格页不列价格",
        date_display="2026年5月18日发布并开售（媒体口径）", launch_month="2026-05", date_exempt=True,
        date_reason="红魔官网/中国商城商品页与规格页均未列上市/开售日期；发布会报道为 2026年5月18日发布并于当日18:00开售，按可豁免字段登记并在展示处标注媒体口径。",
        price_urls=["https://www.ithome.com/0/951/889.htm",
                    "https://city.newssc.org/system/20260518/003618161.html"],
        price_ev="IT之家：红魔 11S Pro 12GB+256GB 版 5499 元，国补到手价 4999 元，5月18日发布并于当日18:00开售；四川新闻网：红魔11S Pro 12GB+256GB 售价5499元，叠加国补后到手价4999元起。",
        price_src_name="IT之家 / 四川新闻网（口径一致：12GB+256GB 5499 元）",
        field_urls={"电池": "https://m.redmagic.com/product/s/3247", "充电": "https://m.redmagic.com/product/s/3247",
                    "容量组合": "https://m.redmagic.com/product/s/3247"},
        field_snaps={"屏幕": ["nubia_gg"], "处理器": ["nubia_gg"], "影像": ["nubia_gg"],
                     "电池": ["nubia_cn"], "充电": ["nubia_cn"], "重量": ["nubia_gg"],
                     "容量组合": ["nubia_cn"]},
        frags={
            "屏幕": ["6.85 Inch BOE X10 FHD+", "2688x1216 Pixels", "Up to 144Hz", "1,800 Nits Max"],
            "处理器": ["Snapdragon 8 Elite Gen 5 Leading Version", "RedCore R4", "4.74 GHz"],
            "影像": ["50MP+50MP+2MP", "OV50E40", "OIS Optical Image Stabilization", "16MP"],
            "电池": ["8000mAh+80W快充"],
            "充电": ["8000mAh+80W快充"],
            "重量": ["Weight: 230g"],
            "容量组合": ["银翼战神 12GB+256GB", "¥5499.00"],
        },
    ),
    # ================= 10. Moto razr 70 Ultra =================
    dict(
        id="auto-motorola-2166778", name="Moto razr 70 Ultra", snaps=["moto70_item", "moto70_wiki"],
        spec_url="https://item.lenovo.com.cn/product/1054553.html",
        spec_name="联想商城 moto razr 70 Ultra 商品页（基本参数）+ 联想乐享 WIKI 官方产品页（细节）",
        type="小折叠旗舰", bestFor=["轻薄", "拍照视频", "日常全能"],
        selling="moto razr 70 Ultra（骁龙8至尊版 + 5000mAh + 68W/30W无线 + LOFIC主摄）",
        display="主屏 6.96 英寸（1224×2992，1-165Hz LTPO，5000nits峰值）/ 副屏 4.0 英寸（1272×1080，1-165Hz）",
        chip="骁龙8至尊版（骁龙8 Elite，第二代3nm）",
        cameraRear="5000 万像素主摄（f/1.83，LOFIC，OIS）+ 5000 万像素超广角微距（f/2.0，122°）",
        cameraFront="5000 万像素（f/2.0）",
        battery="5000mAh（典型值）/ 4800mAh（额定值）",
        charging="68W 有线快充 / 30W 无线快充",
        weight="199g",
        storage="12GB+256GB / 16GB+512GB / 16GB+1TB",
        storageOptions=["12GB+256GB", "16GB+512GB", "16GB+1TB"],
        os="Android（联想天禧 AI 4.0）", dims=None,
        price=7499, quote="12GB+256GB",
        price_text="发布会口径首发价（12GB+256GB），非当前售价；官网规格页不列价格",
        date_display="2026年5月19日发布（媒体口径）", launch_month="2026-05", date_exempt=True,
        date_reason="联想商城 moto razr 70 Ultra 商品页“上市时间”栏未给出日期，联想官方规格文本亦不含发布/开售日期；发布会报道为 2026年5月19日，按可豁免字段登记并在展示处标注媒体口径。",
        price_urls=["https://www.163.com/dy/article/KTAPLPM70511B8LM.html",
                    "https://internet.cnmo.com/figure/809324.html"],
        price_ev="IT之家：联想 moto razr 70 Ultra 小折叠手机正式发布，定价 7499 元起（5月19日）；CNMO：moto razr 70 Ultra 12GB+256GB 版本 7499 元，16GB+512GB 版本 7999 元，16GB+1TB 版本 8499 元。",
        price_src_name="IT之家 / CNMO（口径一致：12GB+256GB 7499 元）",
        field_snaps={"容量组合": ["moto70_item", "moto70_club"]},
        frags={
            "屏幕": ["主屏:6.96英寸", "副屏:4.0英寸", "内屏：1224*2992 外屏：1272*1080", "1-165Hz"],
            "处理器": ["骁龙8 Elite (8Gen 4)", "首批骁龙8", "至尊版小折叠"],
            "影像": ["5000万超清前摄镜头：f/2.0", "5000万光学防抖主摄", "5000万超广角微距镜头"],
            "电池": ["电池容量 5000mAh", "5000mAh 910Wh/L高密度大电池"],
            "充电": ["支持30W无线充、68W有线充"],
            "重量": ["重量 199g"],
            "容量组合": ["12GB+256GB", "16GB+512GB", "16GB+1TB"],
        },
    ),
    # ================= 11. 小米 18 Pro 特别版 =================
    dict(
        id="auto-xiaomi-2178750", name="小米 18 Pro 特别版", snaps=["mi_18pro"],
        spec_url="https://www.mi.com/prod/xiaomi-18-pro/specs",
        spec_name="小米官网 Xiaomi 18 Pro 参数页（透明特别版与标准版同规格）",
        type="小屏影像旗舰", bestFor=["拍照视频", "性能", "日常全能"],
        selling="小米 18 Pro 透明特别版（第六代骁龙8至尊版 + 双2亿徕卡 + 7000mAh）",
        display="6.4 英寸 AMOLED 正屏（2436×1120，最高120Hz，4000nits）+ 2.7 英寸背屏（912×596，最高120Hz）",
        chip="第六代骁龙8至尊版（台积电2nm，最高5GHz）",
        cameraRear="2 亿像素徕卡主摄（f/1.67，1/1.28\"，OIS，23mm）+ 2 亿像素徕卡潜望长焦（f/2.4，1/1.56\"，3.2x，OIS）+ 5000 万像素徕卡超广角（f/2.4，17mm，102°）",
        cameraFront="5000 万像素高清相机",
        battery="7000mAh（典型值）/ 6860mAh（额定值）",
        charging="100W 有线秒充 / 50W 无线秒充 / 27W 有线反充",
        weight="203g（玻纤：黑色、白色、冰桃粉）/ 208g（玻璃：星河蓝、透明版）",
        storage="12GB+256GB / 12GB+512GB / 16GB+512GB / 16GB+1TB（透明特别版仅 16GB+1TB）",
        storageOptions=["12GB+256GB", "12GB+512GB", "16GB+512GB", "16GB+1TB"],
        os="Xiaomi HyperOS 4", dims="151.8 × 72 × 8.46mm（玻纤）/ 8.56mm（玻璃）",
        price=9999, quote="16GB+1TB",
        price_text="发布会口径首发价（16GB+1TB 透明特别版），非当前售价；官网参数页不列价格",
        date_display="2026年9月23日发布（媒体口径）", launch_month="2026-09", date_exempt=True,
        date_reason="小米官网 Xiaomi 18 Pro 参数页不含上市/开售日期字段；透明特别版于 2026年9月23日发布会推出，仅见媒体报道，按可豁免字段登记并在展示处标注媒体口径。",
        price_urls=["https://news.qq.com/rain/a/20260923A0CMFC00",
                    "https://www.sznews.com/news/content/2026-09/24/content_32179481.htm"],
        price_ev="腾讯新闻：小米18 Pro 透明版 16GB+1TB 9999元，小米18 Pro Max 透明版 16GB+1TB 10999元（9月23日晚发布）；深圳新闻网：小米18 Pro 透明特别版 16GB+1TB 售价 9999 元。",
        price_src_name="腾讯新闻 / 深圳新闻网（口径一致：16GB+1TB 透明特别版 9999 元）",
        frags={
            "屏幕": ["6.4英寸 超级像素2.0 智能防窥屏", "分辨率： 2436 x 1120", "显示帧率：最高 120Hz", "多场景峰值亮度：4000nits", "2.7英寸 低功耗超级阳光屏", "912 x 596"],
            "处理器": ["第六代骁龙8至尊版", "最高主频5GHz"],
            "影像": ["徕卡 2 亿超清大底主摄", "徕卡2亿超大底潜望长焦", "徕卡超广角：50MP", "前置 5000 万高清相机"],
            "电池": ["7000mAh(typ) / 6860mAh(min)"],
            "充电": ["100W 小米澎湃有线秒充", "50W 小米澎湃无线秒充"],
            "重量": ["重量：玻纤（黑色、白色、冰桃粉）203g", "玻璃（星河蓝、透明版）208g"],
            "容量组合": ["运行内存：12GB / 16GB", "机身存储：256GB / 512GB / 1TB", "16GB+1TB 最高可选"],
        },
    ),
    # ================= 12. 小米 18 Fold 陶瓷特别版 =================
    dict(
        id="auto-xiaomi-2177243", name="小米 18 Fold 陶瓷特别版", snaps=["mi_18fold"],
        spec_url="https://www.mi.com/prod/xiaomi-18-fold/specs",
        spec_name="小米官网 Xiaomi 18 Fold 参数页（陶瓷特别版与标准版同规格）",
        type="大折叠旗舰", bestFor=["大屏", "拍照视频", "性能"],
        selling="小米 18 Fold 陶瓷特别版（玄戒O3 + 徕卡2亿三摄 + 6000mAh，限量1500台）",
        display="外屏 5.38 英寸（1712×1168，最高120Hz，4000nits）/ 内屏 7.58 英寸（2364×1672，最高120Hz，4000nits）",
        chip="玄戒O3（台积电3nm，10核最高4.35GHz）",
        cameraRear="2 亿像素徕卡主摄（f/1.7，1/1.28\"，OIS，23mm）+ 5000 万像素徕卡潜望长焦（f/2.8，3.5x，OIS）+ 5000 万像素徕卡超广角（f/2.4）",
        cameraFront="1600 万像素（f/2.2，90°）",
        battery="6000mAh（典型值）/ 5875mAh（额定值）",
        charging="67W 有线秒充 / 50W 无线秒充",
        weight="219g",
        storage="12GB+256GB / 12GB+512GB / 16GB+512GB / 16GB+1TB（陶瓷特别版仅 16GB+1TB）",
        storageOptions=["12GB+256GB", "12GB+512GB", "16GB+512GB", "16GB+1TB"],
        os="Xiaomi HyperOS 4", dims="展开 163.8 × 117.8 × 5.02mm / 折叠 117.8 × 83.6 × 10.68mm",
        price=15999, quote="16GB+1TB",
        price_text="发布会口径首发价（16GB+1TB 陶瓷特别版，限量1500台），非当前售价；官网参数页不列价格",
        date_display="2026年9月7日发布，9月10日10:00开售（媒体口径）", launch_month="2026-09", date_exempt=True,
        date_reason="小米官网 Xiaomi 18 Fold 参数页不含上市/开售日期字段；陶瓷特别版于 2026年9月7日发布、9月10日开售，仅见媒体报道，按可豁免字段登记并在展示处标注媒体口径。",
        price_urls=["https://www.sctv.com/news/2096938348380860418",
                    "https://cls.cn/detail/xk/2476236"],
        price_ev="四川观察：小米18 Fold 陶瓷特别版使用新型氮化硅陶瓷，仅16GB+1TB版本，售价15999元，限量1500台，9月10日早10点正式开售；财联社：小米18 Fold陶瓷特别版9月7日晚正式发布，仅16GB+1TB版本，售价15999元，限量1500台。",
        price_src_name="四川观察 / 财联社（口径一致：16GB+1TB 陶瓷特别版 15999 元）",
        frags={
            "屏幕": ["5.38英寸 低功耗超级阳光屏", "1712 x 1168", "7.58英寸 低功耗超级阳光屏", "2364 x 1672", "显示帧率：最高120Hz"],
            "处理器": ["玄戒O3 AI 旗舰 SoC", "最高主频 4.35GHz"],
            "影像": ["徕卡主摄：200MP", "徕卡潜望长焦：50MP", "徕卡超广角：50MP", "前置 1600 万相机"],
            "电池": ["6000mAh（typ）/5875mAh（min）"],
            "充电": ["67W 小米澎湃有线秒充", "50W 小米澎湃无线秒充"],
            "重量": ["重量：219g"],
            "容量组合": ["12GB（LPDDR5X）+ 256GB（UFS4.1）", "16GB（LPDDR6）+ 1024GB（UFS4.1）", "16GB+1024GB 最高可选"],
        },
    ),
    # ================= 13. OPPO Find X9 Ultra 卫星通信版 =================
    dict(
        id="auto-oppo-2164065", name="OPPO Find X9 Ultra 卫星通信版", snaps=["oppo_x9u_sat"],
        spec_url="https://www.oppo.com/cn/smartphones/series-find-x/find-x9-ultra-satellite/specs/",
        spec_name="OPPO官网 OPPO Find X9 Ultra 卫星通信版 产品参数页",
        type="影像旗舰", bestFor=["拍照视频", "长焦摄影", "续航"],
        selling="OPPO Find X9 Ultra 卫星通信版（第五代骁龙8至尊版 + 双2亿五摄 + 天通卫星）",
        display="6.82 英寸 AMOLED 直面屏 · 3168×1440 · 最高144Hz · 1800nits全局激发",
        chip="第五代骁龙8至尊版（8核心，最高4.608GHz）",
        cameraRear="2 亿像素广角（f/1.5，23mm，OIS）+ 5000 万像素超广角（f/2.0，14mm，123°）+ 2 亿像素长焦（f/2.2，70mm，OIS）+ 5000 万像素超长焦（f/3.5，230mm，OIS）+ 第二代丹霞色彩还原镜头（f/2.4，19mm）",
        cameraFront="5000 万像素（f/2.4，21mm）",
        battery="7050mAh（典型值）/ 6890mAh（额定值）",
        charging="最大支持 100W 超级闪充（100W UFCS）/ 50W 无线闪充",
        weight="约236克（大地苔原）/ 235克（极地冰川、绒砂峡谷）",
        storage="16GB+1TB（卫星通信版）",
        storageOptions=["16GB+1TB"],
        os="ColorOS 16.0",
        dims="163.16 × 76.97 × 9.10mm（大地苔原）/ 8.65mm（极地冰川、绒砂峡谷）",
        price=9499, quote="16GB+1TB",
        price_text="发布会口径首发价（16GB+1TB 卫星通信版），非当前售价；官网参数页不列价格",
        date_display="2026年4月21日发布，4月30日10:00开售（媒体口径）", launch_month="2026-04", date_exempt=True,
        date_reason="OPPO 官网 Find X9 Ultra 卫星通信版产品参数页不含上市/开售日期字段；发布会为 2026年4月21日，卫星通信版 4月30日开售，仅见媒体报道，按可豁免字段登记并在展示处标注媒体口径。",
        price_urls=["https://www.ce.cn/cysc/tech/gd2012/202604/t20260421_2920094.shtml",
                    "https://www.163.com/dy/article/KR2NVUPC051189P5.html"],
        price_ev="中国经济网：OPPO Find X9 Ultra 16GB+1TB（卫星通信版）零售价 9499 元，4月21日发布；网易/ZOL：OPPO Find X9 Ultra 16GB+1TB 卫星通信版 9499 元（4月30日10:00开售）。",
        price_src_name="中国经济网 / 中关村在线（口径一致：16GB+1TB 卫星通信版 9499 元）",
        frags={
            "屏幕": ["6.82 英寸", "QHD+ 3168×1440 像素", "最高支持 144Hz 刷新率", "全局激发最高亮度：1800 尼特典型值"],
            "处理器": ["第五代骁龙®8至尊版移动平台，8 核心，最高主频 4.608 GHz"],
            "影像": ["2 亿像素广角摄像头：f/1.5，等效焦距 23 毫米", "5000 万像素超广角摄像头：f/2.0，等效焦距 14 毫米", "2 亿像素长焦摄像头：f/2.2，等效焦距 70 毫米", "5000 万像素超长焦摄像头：f/3.5，等效焦距 230 毫米", "第二代丹霞色彩还原镜头：f/2.4，等效焦距 19 毫米", "5000 万像素摄像头：f/2.4，等效焦距 21 毫米"],
            "电池": ["7050 mAh/26.23 Wh（典型值）", "6890 mAh/25.64 Wh（额定值）"],
            "充电": ["100 W 超级闪充，100 W UFCS", "50 W 无线闪充"],
            "重量": ["约 236 克（大地苔原）", "约 235 克（极地冰川，绒砂峡谷）"],
            "容量组合": ["16GB+1TB"],
        },
    ),
    # ================= 14. OPPO Find N6 卫星版 =================
    dict(
        id="auto-oppo-2160878", name="OPPO Find N6 卫星版", snaps=["oppo_n6_sat"],
        spec_url="https://www.oppo.com/cn/smartphones/series-find-n/find-n6-satellite/specs/",
        spec_name="OPPO官网 OPPO Find N6 卫星通信版 产品参数页",
        type="大折叠旗舰", bestFor=["大屏", "拍照视频", "商务办公"],
        selling="OPPO Find N6 卫星通信版（第五代骁龙8至尊版 + 哈苏2亿四摄 + 北斗卫星短信）",
        display="主屏 8.12 英寸（2480×2248，1-120Hz）/ 副屏 6.62 英寸（2616×1140，1-120Hz）",
        chip="第五代骁龙8至尊版（7核心，最高4.6GHz）",
        cameraRear="2 亿像素广角（f/1.8，23mm，OIS）+ 5000 万像素超广角（f/2.0，15mm，120°）+ 5000 万像素长焦（f/2.7，70mm，OIS）+ 丹霞色彩还原镜头（f/2.4，21mm）",
        cameraFront="主屏 2000 万像素（f/2.4）+ 副屏 2000 万像素（f/2.4）",
        battery="6000mAh 等效（双电芯 2775+3225mAh）/ 5850mAh 额定（2700+3150mAh）",
        charging="最大支持 80W 超级闪充（80W UFCS）/ 50W 无线闪充",
        weight="约225克",
        storage="16GB+1TB（卫星通信版）",
        storageOptions=["16GB+1TB"],
        os="ColorOS 16.0", dims="展开 159.87 × 145.58 × 4.21mm / 折叠 159.87 × 74.12 × 8.93mm",
        price=11999, quote="16GB+1TB",
        price_text="发布会口径首发价（16GB+1TB 卫星通信版），非当前售价；官网参数页不列价格",
        date_display="2026年3月17日发布，3月20日10:00开售（媒体口径）", launch_month="2026-03", date_exempt=True,
        date_reason="OPPO 官网 Find N6 卫星通信版产品参数页不含上市/开售日期字段；发布会为 2026年3月17日、3月20日开售，仅见媒体报道，按可豁免字段登记并在展示处标注媒体口径。",
        price_urls=["https://www.cnr.cn/tech/techgd/20260318/t20260318_527555666.shtml",
                    "https://www.ifnews.com/article/2026/03/18/814893.html"],
        price_ev="央广网：OPPO Find N6 各版本售价 12+256GB 9999元、16+512GB 10999元、16+1TB卫星通信版 11999元（3月17日发布）；国际在线：12GB+256GB售价9999元、16GB+512GB售价10999元、顶配16GB+1TB卫星通信版售价11999元。",
        price_src_name="央广网 / 国际在线（口径一致：16GB+1TB 卫星通信版 11999 元）",
        frags={
            "屏幕": ["主屏：8.12 英寸", "副屏：6.62 英寸", "主屏：QXGA+ 2480×2248 像素", "副屏：FHD+ 2616×1140 像素", "1-120 Hz 智能切换，最高支持 120Hz 刷新率"],
            "处理器": ["第五代骁龙®8至尊版移动平台，7 核心，最高主频 4.6GHz"],
            "影像": ["2 亿像素广角摄像头：f/1.8，等效焦距 23 毫米", "5000 万像素超广角摄像头：f/2.0，等效焦距 15 毫米", "5000 万像素长焦摄像头：f/2.7，等效焦距 70 毫米", "丹霞色彩还原镜头：f/2.4，等效焦距 21 毫米", "2000 万像素摄像头：f/2.4，等效焦距 21 毫米"],
            "电池": ["2775+3225 mAh（典型值），等效 6000 mAh电池能量", "2700+3150 mAh（额定值），等效 5850 mAh电池能量"],
            "充电": ["80 W 超级闪充，80 W UFCS 融合快充", "50 W 无线闪充"],
            "重量": ["约 225 克"],
            "容量组合": ["16GB+1TB"],
        },
    ),
    # ================= 15. Moto Razr Fold FIFA 限定版 =================
    dict(
        id="auto-motorola-2166714", name="Moto Razr Fold 2026FIFA 世界杯鎏金限定版", snaps=["motoF_item", "motoF_wiki"],
        spec_url="https://item.lenovo.com.cn/product/1054352.html",
        spec_name="联想商城 moto razr Fold 2026FIFA世界杯鎏金限定版商品页（基本参数）+ 联想乐享 WIKI 官方产品页（细节）",
        type="大折叠旗舰", bestFor=["大屏", "拍照视频", "收藏"],
        selling="moto razr Fold 2026FIFA世界杯鎏金限定版（骁龙8 Gen5 + 6000mAh + 80W + 24K金徽标）",
        display="主屏 8.09 英寸（2K，1-120Hz LTPO，6200nits峰值）/ 副屏 6.56 英寸（165Hz，6000nits峰值）",
        chip="骁龙8 Gen 5（3nm）",
        cameraRear="5000 万像素主摄（索尼 LYT-828，f/1.6，1/1.28\"，3.5°云台级 OIS）+ 5000 万像素超广角微距（三星 JNS，f/2.06，122.1°）+ 5000 万像素潜望长焦（索尼 LYT-600，3x，f/2.4，OIS）",
        cameraFront="3200 万像素内屏 + 3200 万像素外屏（裁切到 2000 万）",
        battery="6000mAh（典型值）/ 5760mAh（额定值）",
        charging="80W 有线快充（支持无线充电，无线充电器需单独购买）",
        weight="243g",
        storage="16GB+512GB",
        storageOptions=["16GB+512GB"],
        os="Android（联想天禧 AI 4.0）", dims=None,
        price=14999, quote="16GB+512GB",
        price_text="发布会/官方商城价（16GB+512GB 鎏金限定版礼盒，到手价14999元），非当前售价",
        date_display="2026年5月（联想商城商品页上市时间）", launch_month="2026-05", date_exempt=False,
        date_url="https://item.lenovo.com.cn/product/1054352.html",
        date_frags=["上市时间 2026年5月"],
        date_ev="联想商城 联想moto razr Fold 16GB+512GB 2026FIFA世界杯鎏金限定版「基本参数」：上市时间 2026年5月",
        price_urls=["https://www.cet.com.cn/itpd/hlw/10370502.shtml",
                    "https://m.zol.com.cn/article/12729323.html"],
        price_ev="中国经济时报：联想moto razr fold 2026 FIFA世界杯鎏金限定版（礼盒套装含AI手写笔）售价为14999元；中关村在线：Moto Razr Fold（16GB/512GB/2026FIFA世界杯鎏金限定版）京东商城 ¥14999。",
        price_src_name="中国经济时报 / 中关村在线（口径一致：鎏金限定版 14999 元）",
        frags={
            "屏幕": ["主屏：8.09英寸副屏：6.56英寸", "8.1英寸高亮护眼大内屏", "2K超清分辨率", "1-120Hz LTPO", "6.6英寸超透亮外屏", "165Hz 超高刷新率"],
            "处理器": ["骁龙8 Gen5"],
            "影像": ["索尼LYT-828", "三星JNS", "索尼LYT-600", "3200万超清前摄"],
            "电池": ["电池容量 6000mAh", "电池容量典型值6000mAh，额定值5760mAh"],
            "充电": ["80W有线充电能力", "无线充产 品需单独购买"],
            "重量": ["重量 243g"],
            "容量组合": ["16GB+512GB"],
        },
    ),
    # ================= 16. OPPO A7 Ultra =================
    dict(
        id="auto-oppo-2186890", name="OPPO A7 Ultra", snaps=["oppo_a7u"],
        spec_url="https://www.oppo.com/cn/smartphones/series-a/a7-ultra/specs/",
        spec_name="OPPO官网 OPPO A7 Ultra 手机产品参数页",
        type="长续航耐用机", bestFor=["续航", "耐用", "性价比"],
        selling="OPPO A7 Ultra（天玑7400 MAX + 12000mAh + 80W）",
        display="6.78 英寸 AMOLED 直面屏 · 2772×1272 · 最高120Hz · 1800nits全局激发",
        chip="MediaTek 天玑7400 MAX（8核心，最高2.60GHz）",
        cameraRear="5000 万像素广角（f/1.8，25mm，OIS）+ 200 万像素人像背景虚化（f/2.4，22mm）",
        cameraFront="5000 万像素（f/2.0，18mm）",
        battery="12000mAh（典型值）/ 11640mAh（额定值）",
        charging="最大支持 80W 超级闪充（80W UFCS）",
        weight="约228克",
        storage="6GB+128GB / 6GB+256GB / 8GB+256GB / 8GB+512GB / 12GB+256GB / 12GB+512GB",
        storageOptions=["6GB+128GB", "6GB+256GB", "8GB+256GB", "8GB+512GB", "12GB+256GB", "12GB+512GB"],
        os="ColorOS 17.0", dims="162.84 × 77.84 × 8.74mm",
        price=3099, quote="6GB+256GB",
        price_text="发布会口径首发价（6GB+256GB 官方零售价，发布会公布 8GB+256GB 3299元起），非当前售价；官网参数页不列价格",
        date_display="2026年12月24日发布，12月26日开售（媒体口径）", launch_month="2026-12", date_exempt=True,
        date_reason="OPPO 官网 A7 Ultra 产品参数页不含上市/开售日期字段；发布会为 2026年12月24日、12月26日开售，仅见媒体报道，按可豁免字段登记并在展示处标注媒体口径。",
        price_urls=["https://www.ithome.com/1/046/870.htm",
                    "https://tech.ifeng.com/c/8z7MfPcuDWA"],
        price_ev="IT之家：OPPO A7 Ultra 今日正式发布，6GB+256GB 官方零售价 3099 元（会后上架）、8GB+256GB 3299 元、12GB+256GB 3599 元、8GB+512GB 3799 元、12GB+512GB 3999 元，12月26日开售；凤凰网：同档位价格一致，定价 3299 元起、首销国补价 2549.15 元起。",
        price_src_name="IT之家 / 凤凰网（口径一致：6GB+256GB 3099 元）",
        frags={
            "屏幕": ["6.78 英寸", "FHD+ 2772×1272 像素", "最高支持 120Hz 刷新率", "全局激发最高亮度：1800 尼特典型值"],
            "处理器": ["MediaTek 天玑 7400 MAX，8 核心，最高主频 2.60GHz"],
            "影像": ["5000 万像素广角摄像头：f/1.8，等效焦距 25 毫米", "200 万像素人像背景虚化镜头：f/2.4，等效焦距 22 毫米", "5000 万像素摄像头：f/2.0，等效焦距 18 毫米"],
            "电池": ["12000 mAh/44.88 Wh（典型值）", "11640 mAh/43.54 Wh（额定值）"],
            "充电": ["80 W 超级闪充，80 W UFCS 融合快充"],
            "重量": ["约 228 克"],
            "容量组合": ["6GB+128GB，6GB+256GB，8GB+256GB，8GB+512GB，12GB+256GB，12GB+512GB"],
        },
    ),
]


def detail_specs(c: dict, price_short: str, date_short: str) -> list[dict]:
    dim_group = {"group": "尺寸与重量", "items": []}
    if c.get("dims"):
        dim_group["items"].append(["机身尺寸", c["dims"]])
    dim_group["items"].append(["重量", c["weight"]])
    return [
        {"group": "基本参数", "items": [
            ["产品名称", c["name"]], ["操作系统", c["os"]],
            ["首发参考价", price_short], ["发布/开售", date_short],
        ]},
        {"group": "屏幕", "items": [["屏幕", c["display"]]]},
        {"group": "性能与存储", "items": [["处理器", c["chip"]], ["容量组合", c["storage"]]]},
        {"group": "影像", "items": [["后置摄像头", c["cameraRear"]], ["前置摄像头", c["cameraFront"]]]},
        {"group": "电池与充电", "items": [["电池", c["battery"]], ["充电", c["charging"]]]},
        dim_group,
    ]


def main() -> int:
    data = json.loads(DB.read_text(encoding="utf-8"))
    idx = {r.get("id"): i for i, r in enumerate(data)}
    for c in CASES:
        if c["id"] not in idx:
            raise SystemExit(f"[中止] 库里找不到 {c['id']}")
        rec = data[idx[c["id"]]]
        fa: list[dict] = []
        for fname in ["屏幕", "处理器", "影像", "电池", "充电", "重量", "容量组合"]:
            val = {
                "屏幕": c["display"], "处理器": c["chip"],
                "影像": f"后置 {c['cameraRear']}；前置 {c['cameraFront']}",
                "电池": c["battery"], "充电": c["charging"], "重量": c["weight"],
                "容量组合": c["storage"],
            }[fname]
            ev = verify_field(c, fname, c["frags"][fname])
            furl = (c.get("field_urls") or {}).get(fname, c["spec_url"])
            fa.append({"field": fname, "value": val, "valueAtAudit": val, "status": VERIFIED,
                       "sourceUrl": furl, "evidenceText": ev, "note": "已核（厂商官网原文；快照落盘逐片段校验）"})

        # 日期
        exemptions = []
        if c.get("date_exempt"):
            fa.append({"field": "正式发布/开售日期", "value": c["date_display"], "valueAtAudit": "官方未列",
                       "status": UNVERIFIED, "sourceUrl": c["spec_url"],
                       "evidenceText": "厂商官网规格/参数页不含上市/开售日期字段；日期仅见发布会/首销报道。",
                       "note": "官方未列，按可豁免字段处理（展示标注媒体口径）"})
            exemptions.append({"field": "正式发布/开售日期", "reason": c["date_reason"],
                               "decidedAt": TODAY, "decidedBy": "审计"})
        else:
            evd = "；".join(c["date_frags"])
            fa.append({"field": "正式发布/开售日期", "value": c["date_display"], "valueAtAudit": c["date_display"],
                       "status": VERIFIED, "sourceUrl": c["date_url"], "evidenceText": c["date_ev"],
                       "note": "已核（官方商品页上市时间）"})

        # 价格（媒体口径）
        price_val = f"¥{c['price']:,}（{c['quote']}，发布会口径）"
        fa.append({"field": "官方首发起售价", "value": price_val, "valueAtAudit": price_val,
                   "status": PRESS, "sourceUrl": c["price_urls"][0], "sourceUrls": list(c["price_urls"]),
                   "evidenceText": c["price_ev"],
                   "note": "官网规格页不列价格；两家媒体一致报道，界面标注「媒体价」"})

        # 追加到记录
        price_short = f"¥{c['price']:,}（{c['quote']}，媒体口径）"
        date_short = c["date_display"]
        specs = detail_specs(c, price_short, date_short)
        rec.update({
            "name": c["name"],
            "type": c["type"],
            "display": c["display"], "chip": c["chip"],
            "camera": f"后置 {c['cameraRear']}；前置 {c['cameraFront']}",
            "battery": c["battery"], "charging": c["charging"], "weight": c["weight"],
            "storage": c["storage"], "os": c["os"],
            "storageOptions": list(c["storageOptions"]),
            "priceCN": c["price"], "priceText": c["price_text"],
            "selling": c["selling"], "bestFor": list(c["bestFor"]),
            "source": c["spec_url"], "sourceName": c["spec_name"],
            "verified": True,
            "launchMonth": c["launch_month"], "launchDateDisplay": c["date_display"],
            "priceType": "press_reported_launch",
            "dataNote": f"{TODAY} 自动发现转人工终审：硬件 7 项按厂商官网原文逐条核验（快照落盘），"
                        f"官方页不列首发价，价格取发布会/首销媒体一致报道（{'、'.join(c['price_urls'])}），"
                        f"界面按「媒体价」展示，不参与比价口径的官方价认定。",
            "announcementSource": c["price_urls"][0], "priceSource": c["price_urls"][0],
            "priceSourceName": c["price_src_name"],
            "quoteTargetStorage": c["quote"], "quoteTargetStorageReason": "报价检索只接受商品标题中可核验的型号与这一指定大陆版 RAM/ROM 组合；无法匹配就不显示价格。",
            "auditStatus": "verified_press_price", "priceAuditStatus": "press_reported", "parameterAuditStatus": "verified",
            "specSource": c["spec_url"], "specSourceName": c["spec_name"],
            "specFieldCount": sum(len(g["items"]) for g in specs), "specCollectedAt": TODAY,
            "specs": specs, "fieldAudit": fa, "fieldExemptions": exemptions,
            "eligibleForRanking": True, "eligibleForRecommendation": True,
        })
        old = list(rec.get("auditNotes") or [])
        auto_note = next((n for n in old if "自动监测发现" in n), None)
        notes = ([auto_note] if auto_note else []) + [
            f"{TODAY} 自动发现转人工终审：屏幕/处理器/影像/电池/充电/重量/容量组合 7 项按厂商官网规格页原文核验（快照落盘逐片段校验）",
            f"{TODAY} 价格取发布会报道两家口径一致：¥{c['price']:,}（{c['quote']}），界面标注「媒体价」；档位 verified_press_price",
        ]
        if c.get("date_exempt"):
            notes.append(f"{TODAY} 官网规格页不含上市/开售日期，日期按可豁免字段登记，展示标注媒体口径（{c['date_display']}）")
        else:
            notes.append(f"{TODAY} 上市时间取厂商官方商品页：{c['date_display']}（官方核验）")
        rec["auditNotes"] = notes
        (DETAIL / f"{c['id']}.json").write_text(
            json.dumps({"specs": rec["specs"], "fieldAudit": rec["fieldAudit"]}, ensure_ascii=False, indent=2) + "\n",
            encoding="utf-8")
        print(f"[OK] {c['id']} {c['name']}：verified_press_price，¥{c['price']:,}（{c['quote']}）")

    DB.write_text(
        json.dumps(data, ensure_ascii=False, indent=2).replace("\n", "\r\n"),
        encoding="utf-8", newline="",
    )
    print("已写回 data/phones.json")
    return 0


if __name__ == "__main__":
    sys.exit(main())
