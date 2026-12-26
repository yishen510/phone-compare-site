#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""存量未过审机型第一批：小米系 7 台官网核验（2026-12-27）。

口径：小米中国官网参数页（mi.com/prod/<slug>/specs，Edge 渲染落盘）
      + 发布会/首销报道价（≥2 家独立媒体一致）。
- 屏幕/处理器/影像/电池/充电/重量/容量组合 7 项 = verified_official_page_reviewed；
- 小米官网参数页不列上市/开售日期 → 按可豁免字段登记（展示标注媒体口径）；
- 价格 = cross_checked_press_reports（priceType=press_reported_launch，
  auditStatus=verified_press_price，priceAuditStatus=press_reported）。

快照全部落盘于 _huawei_probe/specs/，脚本逐片段校验原文后再写库。
运行：python scripts/audit_xiaomi_legacy_20261227.py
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
TODAY = "2026-12-27"
VERIFIED = "verified_official_page_reviewed"
UNVERIFIED = "unverified_missing_or_insufficient_official_evidence"
PRESS = "cross_checked_press_reports"

SNAP_FILES = {
    "mi_15sp": "mi_15sp_specs.txt",
    "mi_15u": "mi_15u_specs.txt",
    "mi_14u": "mi_14u_specs.txt",
    "mi_mixfold4": "mi_mixfold4_specs.txt",
    "mi_k80p": "mi_k80p_specs.txt",
    "mi_k80": "mi_k80_specs.txt",
    "mi_civi5p": "mi_civi5p_specs.txt",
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
    # ================= 1. 小米 15S Pro =================
    dict(
        id="xia-15sp", name="小米 15S Pro", snaps=["mi_15sp"],
        spec_url="https://www.mi.com/prod/xiaomi-15s-pro/specs",
        spec_name="小米官网 Xiaomi 15S Pro 参数页",
        type="全能旗舰", bestFor=["拍照视频", "游戏性能", "日常全能"],
        selling="小米 15S Pro（玄戒O1 自研3nm + 徕卡全焦段三摄 + 6100mAh + 90W/50W无线）",
        display="6.73 英寸 AMOLED 全等深微曲屏 · 3200×1440 · 最高120Hz · 多场景峰值亮度3200nits",
        chip="玄戒O1（第二代3nm，十核四丛集最高3.9GHz，Immortalis-G925 16核GPU）",
        cameraRear="5000 万像素光影猎人900 主摄（f/1.44，23mm，OIS）+ 5000 万像素徕卡潜望长焦（f/2.5，120mm，OIS）+ 5000 万像素徕卡超广角（f/2.2，14mm，115°）",
        cameraFront="3200 万像素高清相机",
        battery="6100mAh（典型值）/ 5960mAh（额定值）",
        charging="90W 小米澎湃有线秒充 / 50W 小米澎湃无线秒充",
        weight="216g",
        storage="16GB+512GB / 16GB+1TB",
        storageOptions=["16GB+512GB", "16GB+1TB"],
        os="Xiaomi HyperOS 2", dims="161.3 × 75.3 × 8.33mm",
        price=5499, quote="16GB+512GB",
        price_text="发布会口径首发价（16GB+512GB 建议零售价；16GB+1TB 5999元），非当前售价；官网参数页不列价格",
        date_display="2025年5月22日发布（媒体口径）", launch_month="2025-05", date_exempt=True,
        date_reason="小米官网 Xiaomi 15S Pro 参数页不含上市/开售日期字段；该机于 2025年5月22日小米15周年战略新品发布会发布，仅见媒体报道，按可豁免字段登记并在展示处标注媒体口径。",
        price_urls=["https://www.21jingji.com/article/20250522/herald/7583a059026a7b3c9d7e09e031c4b1e9.html",
                    "https://www.sznews.com/news/content/2025-05/22/content_31576222.htm"],
        price_ev="21世纪经济报道：小米15S Pro分为两个版本，16GB+512GB版本的价格为5499元，16GB+1TB版本的价格为5999元；深圳新闻网：小米15S Pro 共有龙鳞纤维版、远空蓝两个材质版本，其中16GB＋512GB售价5499元，16GB＋1TB售价5999元。",
        price_src_name="21世纪经济报道 / 深圳新闻网（口径一致：16GB+512GB 5499 元）",
        frags={
            "屏幕": ["6.73 英寸 2K 低功耗超级阳光屏", "类型：AMOLED (全等深微曲屏)", "分辨率： 3200 x 1440", "显示帧率：最高 120Hz", "多场景峰值亮度：3200nits"],
            "处理器": ["玄戒® O1 3nm 旗舰处理器", "第二代 3nm 工艺制程", "十核四丛集 CPU，最高主频可达3.9GHz", "Immortalis-G925 16核图形处理器"],
            "影像": ["光影猎人900 高动态主摄：50MP｜f/1.44 大光圈｜等效 23mm 焦距", "120mm 徕卡潜望长焦：50MP｜f/2.5 大光圈｜等效 120mm 焦距", "115° 徕卡超广角：50MP｜f/2.2 大光圈｜等效14mm焦距", "前置 3200 万高清相机"],
            "电池": ["6100mAh(typ) / 5960mAh(min)"],
            "充电": ["90W 小米澎湃有线秒充 / 50W 小米澎湃无线秒充"],
            "重量": ["重量：216g"],
            "容量组合": ["16GB+1TB 最高可选", "运行内存：16GB LPDDR5T 高速内存", "机身存储：512GB / 1TB UFS 4.1 高速存储"],
        },
    ),
    # ================= 2. 小米 15 Ultra =================
    dict(
        id="xia-15u", name="小米 15 Ultra", snaps=["mi_15u"],
        spec_url="https://www.mi.com/prod/xiaomi-15-ultra/specs",
        spec_name="小米官网 Xiaomi 15 Ultra 参数页",
        type="影像旗舰", bestFor=["拍照视频", "长焦摄影", "日常全能"],
        selling="小米 15 Ultra（徕卡2亿超级长焦 + 1英寸主摄 + 6000mAh + 90W/80W无线）",
        display="6.73 英寸 AMOLED 全等深微曲屏 · 3200×1440 · 最高120Hz · 多场景峰值亮度3200nits",
        chip="骁龙8至尊版（台积电第二代3nm，八核最高4.32GHz）",
        cameraRear="5000 万像素徕卡1英寸主摄（LYT-900，f/1.63，23mm，UIS）+ 2 亿像素徕卡超级长焦（HP9，f/2.6，100mm，UIS）+ 5000 万像素徕卡浮动长焦（IMX858，f/1.8，70mm，UIS）+ 5000 万像素徕卡超广角（f/2.2，14mm，115°）",
        cameraFront="3200 万像素高清相机",
        battery="6000mAh（典型值）/ 5860mAh（额定值）",
        charging="90W 小米澎湃有线秒充 / 80W 小米澎湃无线秒充 / 18W 有线反充",
        weight="226g（白色、黑色）/ 229g（松柏绿、经典黑银、樱花粉、微风蓝、鸢尾紫、金棕色）",
        storage="12GB+256GB / 16GB+512GB / 16GB+1TB",
        storageOptions=["12GB+256GB", "16GB+512GB", "16GB+1TB"],
        os="Xiaomi HyperOS 2",
        dims="161.3 × 75.3 × 9.35mm（白色、黑色）/ 9.48mm（松柏绿、经典黑银、樱花粉、微风蓝、鸢尾紫、金棕色）",
        price=6499, quote="12GB+256GB",
        price_text="发布会口径首发价（12GB+256GB 建议零售价；16GB+512GB 6999元、16GB+1TB 7799元、双卫星版 16GB+1TB 7999元），非当前售价；官网参数页不列价格",
        date_display="2025年2月27日发布，3月3日10:00开售（媒体口径）", launch_month="2025-02", date_exempt=True,
        date_reason="小米官网 Xiaomi 15 Ultra 参数页不含上市/开售日期字段；发布会公布 2025年2月27日发布、3月3日早10点开售，仅见媒体报道，按可豁免字段登记并在展示处标注媒体口径。",
        price_urls=["https://www.cet.com.cn/wzsy/ycxw/10175439.shtml",
                    "https://tech.chinadaily.com.cn/a/202503/01/WS67c29178a310510f19ee9396.html"],
        price_ev="中国经济时报（中国经济新闻网）：Xiaomi 15 Ultra 12GB+256GB 售价 6499 元、16GB+512GB 售价 6999 元、16GB+1TB 售价 7799 元，双卫星版 16GB+1TB 售价 7999 元，3月3日早10点正式开售；中国日报网：起售价 6499 元起，3 月 3 日早 10 点正式开售，12GB+256GB 售价 6499 元、16GB+512GB 售价 6999 元、16GB+1TB 售价 7799 元，双卫星版 16GB+1TB 售价 7999 元。",
        price_src_name="中国经济时报 / 中国日报网（口径一致：12GB+256GB 6499 元）",
        frags={
            "屏幕": ["6.73 英寸 专业2K超级阳光屏", "分辨率：3200 x 1440", "显示帧率：最高 120Hz", "多场景峰值亮度：3200nits"],
            "处理器": ["骁龙8至尊版移动平台", "台积电第二代 3nm 工艺制程", "最高主频可达：4.32GHz"],
            "影像": ["徕卡1英寸主摄：50MP｜Sony's LYT-900 影像传感器", "f/1.63光圈｜等效 23mm 焦距", "徕卡超级长焦：200MP｜三星 HP9｜f/2.6 光圈｜等效 100mm 焦距", "徕卡浮动长焦：50MP｜Sony's IMX858｜f/1.8 光圈｜等效 70mm 焦距", "徕卡超广角：50MP｜f/2.2 大光圈｜等效14mm焦距", "前置 3200 万高清相机"],
            "电池": ["6000mAh(typ) / 5860mAh(min)"],
            "充电": ["90W 小米澎湃有线秒充 / 80W 小米澎湃无线秒充/支持18W有线反充"],
            "重量": ["重量：226g（白色、黑色）；229g（松柏绿、经典黑银、樱花粉、微风蓝、鸢尾紫、金棕色）"],
            "容量组合": ["16GB+1TB 最高可选", "运行内存：12GB / 16GB LPDDR5X 高速内存", "机身存储：256GB / 512GB / 1TB UFS 4.1 高速存储"],
        },
    ),
    # ================= 3. 小米 14 Ultra =================
    dict(
        id="xia-14u", name="小米 14 Ultra", snaps=["mi_14u"],
        spec_url="https://www.mi.com/prod/xiaomi-14-ultra/specs",
        spec_name="小米官网 Xiaomi 14 Ultra 参数页",
        type="影像旗舰", bestFor=["拍照视频", "长焦摄影", "日常全能"],
        selling="小米 14 Ultra（徕卡全明星四摄 + 一英寸可变光圈 + 5300mAh + 90W/80W无线）",
        display="6.73 英寸 AMOLED 全等深微曲屏 · 3200×1440 · 最高120Hz · 峰值亮度3000nit",
        chip="第三代骁龙8（台积电4nm，八核最高3.3GHz）",
        cameraRear="5000 万像素一英寸可变光圈主摄（LYT-900，f/1.63-f/4.0，23mm，HyperOIS）+ 5000 万像素徕卡浮动长焦（IMX858，f/1.8，75mm，OIS）+ 5000 万像素徕卡特写长焦（IMX858，f/2.5，120mm，OIS）+ 5000 万像素徕卡超广角（IMX858，f/1.8，12mm，122°）",
        cameraFront="3200 万像素高清相机（5P，f/2.0，90° FOV）",
        battery="5300mAh（典型值）/ 5180mAh（额定值）",
        charging="90W 小米澎湃有线秒充 / 80W 小米澎湃无线秒充",
        weight="224.4g（黑色、白色）/ 229.5g（龙晶蓝）/ 229.6g（钛金属特别版）",
        storage="12GB+256GB / 16GB+512GB / 16GB+1TB",
        storageOptions=["12GB+256GB", "16GB+512GB", "16GB+1TB"],
        os="Xiaomi HyperOS", dims="161.4 × 75.3 × 9.2mm",
        price=6499, quote="12GB+256GB",
        price_text="发布会口径首发价（12GB+256GB 建议零售价；16GB+512GB 6999元、16GB+1TB 7799元、钛金属特别版 8799元），非当前售价；官网参数页不列价格",
        date_display="2024年2月22日发布（媒体口径）", launch_month="2024-02", date_exempt=True,
        date_reason="小米官网 Xiaomi 14 Ultra 参数页不含上市/开售日期字段；该机于 2024年2月22日发布会正式发布，仅见媒体报道，按可豁免字段登记并在展示处标注媒体口径。",
        price_urls=["https://m.zol.com.cn/article/8569142.html",
                    "https://news.qq.com/rain/a/20240222A0921H00"],
        price_ev="中关村在线：小米14 Ultra 12+256GB版本售价6499元，16+512GB版本售价6999元，16+1TB版本售价7799元，钛金属特别版售价8799元；腾讯新闻（潇湘晨报）：12+256GB版本售价6499元，16+512GB版本售价6999元，16+1TB版本售价7799元，小米14 Ultra钛金属特别版售价8799元。",
        price_src_name="中关村在线 / 腾讯新闻（口径一致：12GB+256GB 6499 元）",
        frags={
            "屏幕": ["6.73 英寸 2K AMOLED 超视感屏", "分辨率： 3200 x 1440", "显示帧率：最高 120Hz", "峰值亮度：3000nit"],
            "处理器": ["第三代骁龙®8移动平台", "台积电 4nm 工艺制程", "最高主频 3.3GHz"],
            "影像": ["一英寸可变光圈主摄：50MP｜Sony's LYT-900 影像传感器", "f/1.63 - f/4.0 无级可变光圈｜等效 23mm 焦距", "徕卡浮动长焦：50MP｜Sony's IMX858｜f/1.8 光圈｜等效 75mm 焦距", "徕卡特写长焦：50MP｜Sony's IMX858｜f/2.5 光圈｜等效 120mm 焦距", "徕卡超低畸变广角：50MP｜Sony's IMX858｜f/1.8 光圈｜等效 12mm 焦距｜122° 超广视角", "5P｜f/2.0 光圈｜90° FOV"],
            "电池": ["5300mAh(typ) / 5180mAh(min)"],
            "充电": ["90W 小米澎湃有线秒充 / 80W 小米澎湃无线秒充"],
            "重量": ["重量：224.4g（黑色、白色）、229.5g（龙晶蓝）、229.6g（钛金属特别版）"],
            "容量组合": ["16GB+1TB 最高可选", "运行内存：12GB / 16GB LPDDR5X 高速内存（8533Mbps）", "机身存储：256GB / 512GB / 1TB UFS 4.0 高速存储"],
        },
    ),
    # ================= 4. 小米 MIX Fold 4 =================
    dict(
        id="xia-mixfold4", name="小米 MIX Fold 4", snaps=["mi_mixfold4"],
        spec_url="https://www.mi.com/prod/xiaomi-mix-fold-4/specs",
        spec_name="小米官网 Xiaomi MIX Fold 4 参数页",
        type="大折叠旗舰", bestFor=["大屏", "拍照视频", "日常全能"],
        selling="小米 MIX Fold 4（9.47mm 折叠 + 第三代骁龙8 + 徕卡四摄 + 5100mAh + 67W/50W无线）",
        display="外屏 6.56 英寸（2520×1080，最高120Hz，3000nits）+ 内屏 7.98 英寸（2488×2224，最高120Hz，3000nits）",
        chip="第三代骁龙8（台积电4nm，八核最高3.3GHz）",
        cameraRear="5000 万像素徕卡主摄（光影猎人800，f/1.7，23mm，OIS）+ 5000 万像素徕卡浮动长焦（f/2.0，47mm）+ 1000 万像素徕卡特写长焦（f/2.9，115mm，OIS）+ 1200 万像素徕卡超广角（f/2.2，15mm，120°）",
        cameraFront="内外屏 1600 万像素高清相机",
        battery="5100mAh（典型值）/ 4975mAh（额定值）",
        charging="67W 小米澎湃有线秒充 / 50W 小米澎湃无线秒充 / 支持无线反充",
        weight="226g（黑色、白色、龙胆蓝）/ 228g（小米龙鳞纤维版）",
        storage="12GB+256GB / 16GB+512GB / 16GB+1TB",
        storageOptions=["12GB+256GB", "16GB+512GB", "16GB+1TB"],
        os="Xiaomi HyperOS",
        dims="159.37 × 73.1mm（折叠）/ 143.3mm（展开），厚 9.47mm（折叠）/ 4.59mm（展开）",
        price=8999, quote="12GB+256GB",
        price_text="发布会口径首发价（12GB+256GB 建议零售价；16GB+512GB 9999元、16GB+1TB 10999元），非当前售价；官网参数页不列价格",
        date_display="2024年7月19日发布，7月23日10:00开售（媒体口径）", launch_month="2024-07", date_exempt=True,
        date_reason="小米官网 Xiaomi MIX Fold 4 参数页不含上市/开售日期字段；发布会公布 2024年7月19日发布、7月23日早10点开售，仅见媒体报道，按可豁免字段登记并在展示处标注媒体口径。",
        price_urls=["https://www.163.com/dy/article/J7G5U58V0511B8LM.html",
                    "https://m.tmtpost.com/nictation/7175269.html"],
        price_ev="IT之家（网易转载）：小米 MIX Fold 4 12+256GB 版本 8999 元，16+512GB 版本 9999 元，16+1TB 版本 10999 元；钛媒体：12GB+256GB版本8999元，16GB+512GB版本9999元，16GB+1TB版本10999元，将于7月23日早10点正式开售。",
        price_src_name="IT之家 / 钛媒体（口径一致：12GB+256GB 8999 元）",
        frags={
            "屏幕": ["外屏 6.56英寸 FHD+超清视感屏", "分辨率： 2520x1080", "内屏 7.98英寸 2K+ 超清视感屏", "分辨率：2488x2224", "显示帧率：最高 120Hz"],
            "处理器": ["第三代骁龙®8移动平台", "台积电 4nm 工艺制程", "最高主频 3.3GHz"],
            "影像": ["徕卡主摄：50MP｜光影猎人800传感器｜f/1.7光圈｜等效23mm焦距", "徕卡浮动长焦：50MP｜f/2.0 光圈｜等效47mm焦距", "徕卡特写长焦：10MP｜f/2.9 光圈｜等效115mm焦距", "徕卡超广角：12MP｜f/2.2 光圈｜等效15mm焦距｜120°超广角", "前置内外屏 1600 万高清相机"],
            "电池": ["5100mAh（typ）/4975mAh（min）"],
            "充电": ["67W 小米澎湃有线秒充、50W 小米澎湃无线秒充，支持无线反充"],
            "重量": ["重量：226g（黑色/白色/龙胆蓝） 228g（小米龙鳞纤维版）"],
            "容量组合": ["16GB+1TB 最高可选", "运行内存：12GB / 16GB LPDDR5X 高速内存（8533Mbps）", "机身存储：256GB / 512GB / 1TB UFS 4.0 高速存储"],
        },
    ),
    # ================= 5. REDMI K80 Pro =================
    dict(
        id="redmi-k80p", name="REDMI K80 Pro", snaps=["mi_k80p"],
        spec_url="https://www.mi.com/prod/redmi-k80-pro/specs",
        spec_name="小米官网 REDMI K80 Pro 参数页",
        type="性能旗舰", bestFor=["游戏性能", "续航", "日常全能"],
        selling="REDMI K80 Pro（骁龙8至尊版 + 游戏独显D1 + 6000mAh + 120W/50W无线 + 2K屏）",
        display="6.67 英寸 AMOLED 2K 直屏 · 3200×1440 · 最高120Hz · 峰值亮度3200nit",
        chip="骁龙8至尊版（台积电第二代3nm，八核最高4.32GHz）+ 游戏独显 D1",
        cameraRear="5000 万像素光影猎人800 主摄（f/1.6，1/1.55\"，OIS）+ 5000 万像素浮动长焦 + 3200 万像素超广角",
        cameraFront="2000 万像素高清人像相机",
        battery="6000mAh（典型值）/ 5860mAh（额定值）",
        charging="120W 有线快充 / 50W 无线充电",
        weight="212g（冠军版 217g）",
        storage="12GB+256GB / 12GB+512GB / 16GB+512GB / 16GB+1TB",
        storageOptions=["12GB+256GB", "12GB+512GB", "16GB+512GB", "16GB+1TB"],
        os="Xiaomi HyperOS 2", dims="160.26 × 74.95 × 8.39mm",
        price=3699, quote="12GB+256GB",
        price_text="发布会口径首发价（12GB+256GB 建议零售价；12GB+512GB 3999元、16GB+512GB 4299元、16GB+1TB 4799元），非当前售价；官网参数页不列价格",
        date_display="2024年11月27日发布（媒体口径）", launch_month="2024-11", date_exempt=True,
        date_reason="小米官网 REDMI K80 Pro 参数页不含上市/开售日期字段；该机于 2024年11月27日 REDMI K80 系列发布会正式发布，仅见媒体报道，按可豁免字段登记并在展示处标注媒体口径。",
        price_urls=["https://tech.chinadaily.com.cn/a/202411/28/WS674806cca310b59111da5f83.html",
                    "https://finance.ce.cn/home/jrzq/dc/202411/28/t20241128_39218294.shtml"],
        price_ev="中国日报网：REDMI K80 Pro 12GB+256GB 售价 3699 元，12GB+512GB 售价 3999 元，16GB+512GB 售价 4299 元，16GB+1TB 售价 4799 元；中国经济网：REDMI K80 Pro 当前已经正式开售，12GB+256GB 售价 3699 元，12GB+512GB 售价 3999 元，16GB+512GB 售价 4299 元，16GB+1TB 售价 4799 元。",
        price_src_name="中国日报网 / 中国经济网（口径一致：12GB+256GB 3699 元）",
        frags={
            "屏幕": ["尺寸：6.67 英寸", "分辨率：3200*1440", "显示帧率：最高 120Hz", "峰值亮度：3200nit"],
            "处理器": ["骁龙 8 至尊版移动平台", "最高主频 4.32GHz", "游戏独显 D1 芯片"],
            "影像": ["主摄：50MP 传感器｜高动态DXG｜OIS 光学防抖", "f/1.6 光圈", "5000万像素 浮动长焦", "3200万像素 超广角镜头", "前置 2000万 像素高清人像相机"],
            "电池": ["6000mAh（typ）/ 5860mAh（min）"],
            "充电": ["120W 有线快充", "50W 无线充"],
            "重量": ["重量：212g", "K80 Pro 冠军版"],
            "容量组合": ["内存：12GB / 16GB 存储：256GB / 512GB / 1TB（K80 Pro 冠军版）", "16GB + 1TB 最高可选"],
        },
    ),
    # ================= 6. REDMI K80 =================
    dict(
        id="redmi-k80", name="REDMI K80", snaps=["mi_k80"],
        spec_url="https://www.mi.com/prod/redmi-k80/specs",
        spec_name="小米官网 REDMI K80 参数页",
        type="性能续航旗舰", bestFor=["游戏性能", "续航", "性价比"],
        selling="REDMI K80（第三代骁龙8 + 6550mAh + 90W + 2K屏 + IP68）",
        display="6.67 英寸 AMOLED 2K 直屏 · 3200×1440 · 最高120Hz · 峰值亮度3200nit",
        chip="第三代骁龙8（台积电4nm，八核最高3.3GHz）",
        cameraRear="5000 万像素光影猎人800 主摄（f/1.6，1/1.55\"，OIS）+ 800 万像素超广角",
        cameraFront="2000 万像素高清人像相机",
        battery="6550mAh（典型值）/ 6410mAh（额定值）",
        charging="90W 有线快充",
        weight="206g",
        storage="12GB+256GB / 16GB+256GB / 12GB+512GB / 16GB+512GB / 16GB+1TB",
        storageOptions=["12GB+256GB", "16GB+256GB", "12GB+512GB", "16GB+512GB", "16GB+1TB"],
        os="Xiaomi HyperOS 2", dims="160.26 × 74.95 × 8.12mm",
        price=2499, quote="12GB+256GB",
        price_text="发布会口径首发价（12GB+256GB 建议零售价；16GB+256GB 2699元、12GB+512GB 2899元、16GB+512GB 3199元、16GB+1TB 3599元），非当前售价；官网参数页不列价格",
        date_display="2024年11月27日发布（媒体口径）", launch_month="2024-11", date_exempt=True,
        date_reason="小米官网 REDMI K80 参数页不含上市/开售日期字段；该机于 2024年11月27日 REDMI K80 系列发布会正式发布，仅见媒体报道，按可豁免字段登记并在展示处标注媒体口径。",
        price_urls=["https://tech.chinadaily.com.cn/a/202411/28/WS674806cca310b59111da5f83.html",
                    "https://finance.ce.cn/home/jrzq/dc/202411/28/t20241128_39218294.shtml"],
        price_ev="中国日报网：REDMI K80 提供五个内存版本可选，12GB+256GB 售价 2499 元，16GB+256GB 售价 2699 元，12GB+512GB 售价 2899 元，16GB+512GB 售价 3199 元，16GB+1TB 售价 3599 元；中国经济网：REDMI K80 提供五个内存版本可选，12GB+256GB 售价 2499 元，16GB+256GB 售价 2699 元，12GB+512GB 售价 2899 元，16GB+512GB 售价 3199 元，16GB+1TB 售价 3599 元。",
        price_src_name="中国日报网 / 中国经济网（口径一致：12GB+256GB 2499 元）",
        frags={
            "屏幕": ["尺寸：6.67 英寸", "分辨率：3200*1440", "显示帧率：最高 120Hz", "峰值亮度：3200nit"],
            "处理器": ["第三代骁龙 8 移动平台", "台积电 4nm 工艺制程", "最高主频 3.3GHz"],
            "影像": ["主摄：50MP 传感器｜高动态DXG｜OIS 光学防抖", "f/1.6 光圈", "800万像素 超广角镜头", "前置 2000万 像素高清人像相机"],
            "电池": ["6550mAh（typ）/ 6410mAh（min）"],
            "充电": ["90W 有线快充"],
            "重量": ["重量：206g"],
            "容量组合": ["内存：12GB / 16GB 存储：256GB / 512GB / 1TB", "16GB + 1TB 最高可选"],
        },
    ),
    # ================= 7. 小米 Civi 5 Pro =================
    dict(
        id="xiaomi-civi-5-pro", name="小米 Civi 5 Pro", snaps=["mi_civi5p"],
        spec_url="https://www.mi.com/prod/xiaomi-civi-5-pro/specs",
        spec_name="小米官网 Xiaomi Civi 5 Pro 参数页",
        type="影像轻旗舰", bestFor=["拍照视频", "自拍", "轻薄"],
        selling="小米 Civi 5 Pro（第四代骁龙8s + 徕卡三摄 + 5000万前摄 + 6000mAh）",
        display="6.55 英寸 AMOLED 全等深微曲屏 · 2750×1236 · 最高120Hz · 峰值亮度3200nits",
        chip="第四代骁龙8s（台积电4nm，八核最高3.21GHz）",
        cameraRear="5000 万像素徕卡高动态主摄（光影猎人800，f/1.63，OIS）+ 5000 万像素徕卡浮动长焦（f/2.0，60mm，OIS）+ 1200 万像素徕卡超广角（f/2.2，15mm，120°）",
        cameraFront="5000 万像素超感光前摄（三星JNP，f/2.0，AF 自动对焦）",
        battery="6000mAh（典型值）/ 5900mAh（额定值）",
        charging="67W 有线秒充",
        weight="184g（星云紫/樱花粉/黑/白）/ 181g（冰美式）",
        storage="12GB+256GB / 12GB+512GB / 16GB+512GB",
        storageOptions=["12GB+256GB", "12GB+512GB", "16GB+512GB"],
        os="Xiaomi HyperOS 2",
        dims="157.05 × 73.2 × 7.45mm（星云紫/樱花粉/黑/白）/ 7.65mm（冰美式）",
        price=2999, quote="12GB+256GB",
        price_text="发布会口径首发价（12GB+256GB 建议零售价；12GB+512GB 3299元、16GB+512GB 3599元），非当前售价；官网参数页不列价格",
        date_display="2025年5月22日发布（媒体口径）", launch_month="2025-05", date_exempt=True,
        date_reason="小米官网 Xiaomi Civi 5 Pro 参数页不含上市/开售日期字段；该机于 2025年5月22日小米15周年战略新品发布会发布，仅见媒体报道，按可豁免字段登记并在展示处标注媒体口径。",
        price_urls=["https://www.21jingji.com/article/20250522/herald/7583a059026a7b3c9d7e09e031c4b1e9.html",
                    "https://www.sznews.com/news/content/2025-05/22/content_31576222.htm"],
        price_ev="21世纪经济报道：小米Civi5 Pro分为三个版本，12GB + 256GB价格为2999元，12GB + 512GB为3299元，16GB + 512GB为3599元；深圳新闻网：小米Civi 5 Pro 12GB＋256GB售价2999元、12GB＋512GB售价3299元、16GB＋512GB售价3599元。",
        price_src_name="21世纪经济报道 / 深圳新闻网（口径一致：12GB+256GB 2999 元）",
        frags={
            "屏幕": ["6.55 英寸 3200nits 超级阳光屏", "类型：AMOLED（超窄边全等深微曲屏 ）", "分辨率：2750*1236", "峰值亮度：3200nits", "显示帧率：最高120Hz"],
            "处理器": ["第四代骁龙 8s 移动平台", "台积电 4nm 工艺制程", "最高主频可达：3.21GHz"],
            "影像": ["徕卡高动态主摄：50MP | 光影猎人800 图像传感器 | ƒ/1.63 超大光圈", "徕卡浮动长焦：50MP | ƒ/2.0 大光圈 | 等效60mm 光学焦段", "徕卡超广角：12MP | 120° 超大视角", "超感光前置 50MP | 三星JNP型号 高动态传感器 | ƒ/2.0 超大光圈 | AF 自动对焦"],
            "电池": ["6000mAh(typ)/ 5900mAh(min)"],
            "充电": ["67W有线疾速秒充"],
            "重量": ["重量：184g（星云紫/樱花粉/黑/白)，181g（冰美式）"],
            "容量组合": ["16GB+512GB最高可选", "运行内存：12GB/16GB LPDDR5X 高速内存", "机身存储：256GB/512GB UFS4.0 高速存储"],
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
            fa.append({"field": fname, "value": val, "valueAtAudit": val, "status": VERIFIED,
                       "sourceUrl": c["spec_url"], "evidenceText": ev,
                       "note": "已核（厂商官网原文；快照落盘逐片段校验）"})

        exemptions = []
        fa.append({"field": "正式发布/开售日期", "value": c["date_display"], "valueAtAudit": "官方未列",
                   "status": UNVERIFIED, "sourceUrl": c["spec_url"],
                   "evidenceText": "厂商官网规格/参数页不含上市/开售日期字段；日期仅见发布会/首销报道。",
                   "note": "官方未列，按可豁免字段处理（展示标注媒体口径）"})
        exemptions.append({"field": "正式发布/开售日期", "reason": c["date_reason"],
                           "decidedAt": TODAY, "decidedBy": "审计"})

        price_val = f"¥{c['price']:,}（{c['quote']}，发布会口径）"
        fa.append({"field": "官方首发起售价", "value": price_val, "valueAtAudit": price_val,
                   "status": PRESS, "sourceUrl": c["price_urls"][0], "sourceUrls": list(c["price_urls"]),
                   "evidenceText": c["price_ev"],
                   "note": "官网参数页不列价格；两家媒体一致报道，界面标注「媒体价」"})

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
            "dataNote": f"{TODAY} 存量未过审转官方终审：硬件 7 项按小米中国官网参数页原文逐条核验（快照落盘），"
                        f"官方页不列首发价，价格取发布会/首销媒体一致报道（{'、'.join(c['price_urls'])}），"
                        f"界面按「媒体价」展示，不参与比价口径的官方价认定。",
            "announcementSource": c["price_urls"][0], "priceSource": c["price_urls"][0],
            "priceSourceName": c["price_src_name"],
            "quoteTargetStorage": c["quote"],
            "quoteTargetStorageReason": "报价检索只接受商品标题中可核验的型号与这一指定大陆版 RAM/ROM 组合；无法匹配就不显示价格。",
            "auditStatus": "verified_press_price", "priceAuditStatus": "press_reported", "parameterAuditStatus": "verified",
            "specSource": c["spec_url"], "specSourceName": c["spec_name"],
            "specFieldCount": sum(len(g["items"]) for g in specs), "specCollectedAt": TODAY,
            "specs": specs, "fieldAudit": fa, "fieldExemptions": exemptions,
            "eligibleForRanking": True, "eligibleForRecommendation": True,
        })
        old = list(rec.get("auditNotes") or [])
        rec["auditNotes"] = old + [
            f"{TODAY} 存量未过审转官方终审：屏幕/处理器/影像/电池/充电/重量/容量组合 7 项按小米中国官网参数页原文核验（快照落盘逐片段校验）",
            f"{TODAY} 价格取发布会报道两家口径一致：¥{c['price']:,}（{c['quote']}），界面标注「媒体价」；档位 verified_press_price",
            f"{TODAY} 官网参数页不含上市/开售日期，日期按可豁免字段登记，展示标注媒体口径（{c['date_display']}）",
        ]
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
