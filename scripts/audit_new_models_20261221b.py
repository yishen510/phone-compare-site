#!/usr/bin/env python3
"""2026-12-21 新机补录（第二批）：小米 18 标准版 + 麦芒 50。

来源：
- 小米 18 标准版：小米官网参数页 https://www.mi.com/prod/xiaomi-18/specs （前端渲染后逐项读取）
  七项硬件+容量全部来自该页；价格取小米商城官方商品页
  https://www.mi.com/shop/buy/detail?product_id=25971 （12GB+256GB ¥5499，四档 SKU）。
  小米官网参数页/商城页均不列发布/开售日期，日期按可豁免字段登记（媒体口径 2026-12-10 发布并开售）。
- 麦芒 50：华为商城官方商品页（规格参数）
  https://item.vmall.com/product/comdetail/index.html?prdId=10086332748951&sbomCode=2601010661905
  麒麟8020 / 6.84" OLED 120Hz / 8800mAh（额定 8560）/ 40W / 约228g / 上市时间 2026年12月 /
  256GB ¥2599、512GB ¥3099（同页切换版本身份一致）。
  华为商城规格页只列机身内存 ROM，不列运行内存；8GB RAM 由中国电信天翼终端发布信息（麦芒品牌方）给出，已在证据中注明。

用法：python scripts/audit_new_models_20261221b.py
幂等：同 id 存在则整条覆盖。
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DB = ROOT / "data" / "phones.json"
TODAY = "2026-12-21"
VERIFIED = "verified_official_page_reviewed"

MI_URL = "https://www.mi.com/prod/xiaomi-18/specs"
MI_BUY = "https://www.mi.com/shop/buy/detail?product_id=25971"

MM_URL = "https://item.vmall.com/product/comdetail/index.html?prdId=10086332748951&sbomCode=2601010661905"


def xiaomi18() -> dict:
    combos = ["12GB+256GB", "12GB+512GB", "16GB+512GB", "16GB+1TB"]
    camera = ("徕卡 2 亿像素高动态主摄（光影猎人 960，1/1.28\"，f/1.67，OIS）+ "
              "徕卡 2 亿像素超大底潜望长焦（1/1.56\"，f/2.6，3.2 倍光学变焦，OIS）+ "
              "5000 万像素徕卡超广角（f/2.4，102°）；前置 5000 万像素超感光（f/2.2，AF）")
    price_ev = ("小米商城官方商品页（product_id=25971）在售 SKU：12GB+256GB ¥5499、"
                "12GB+512GB ¥5799（建议零售价 ¥5999）、16GB+512GB ¥6299（建议零售价 ¥6499）、"
                "16GB+1024GB ¥7499；起售价 ¥5499 与新品发布口径一致。"
                "更高容量档页面价为「首销优惠价（减 200 元）」，划线价才是建议零售价。")
    fa = [
        ("屏幕", "6.4 英寸 AMOLED 直屏 · 2436×1120 · 最高 120Hz",
         "参数页「屏幕显示」：6.4 英寸搭载超级像素低功耗超级阳光屏；类型 AMOLED；分辨率 2436×1120；"
         "显示帧率 最高 120Hz；触控采样率 最高 300Hz；多场景峰值亮度 4000nits。"),
        ("处理器", "第六代骁龙8至尊版（台积电 2nm）",
         "参数页「移动平台」：第六代骁龙8至尊版；SoC 工艺 台积电 2nm 制程；CPU 高通第四代 Oryon 架构，最高主频 5GHz；GPU Adreno。"),
        ("影像", camera,
         "参数页「影像系统」：徕卡2亿高动态主摄 200MP｜光影猎人960 1/1.28\"｜ƒ/1.67｜OIS；"
         "徕卡2亿超大底潜望长焦 200MP｜1/1.56\"｜ƒ/2.6｜3.2倍光学变焦｜OIS；5000万徕卡超广角 ƒ/2.4｜102°；"
         "5000万超感光前置 ƒ/2.2｜90°｜AF。"),
        ("电池", "7250mAh（典型值） / 7080mAh（额定）",
         "参数页「续航与充电」：7250mAh(typ) / 7080mAh(min)，内置单电芯高能量密度硅碳电池。"),
        ("充电", "100W 有线 / 50W 无线，27W 有线反充",
         "参数页「续航与充电」：100W 小米澎湃有线秒充 / 50W 小米澎湃无线秒充；27W 有线反充，支持无线反充。"),
        ("重量", "200g（黑色/白色） / 205g（碎冰紫）",
         "参数页「外观尺寸」：重量 200g（黑色/白色） 205g（碎冰紫）；长度 151.8mm、宽度 72mm、厚度 8.41mm（黑色/白色）8.53mm（碎冰紫）。"),
        ("容量组合", " / ".join(combos),
         "参数页「内存容量」：运行内存 12GB / 16GB LPDDR5X；机身存储 256GB / 512GB / 1TB UFS 4.1；16GB+1TB 最高可选。"),
        ("正式发布/开售日期", "官方未列（媒体口径：2026年12月10日发布并开售）",
         "小米官网参数页与小米商城商品页均不列发布/开售日期；新华网、澎湃新闻等报道 2026-12-10 晚发布并即时开售。按可豁免字段登记。"),
        ("官方首发起售价", "¥5,499（12GB+256GB）",
         price_ev),
    ]
    field_audit = []
    for f, v, ev in fa:
        if f == "正式发布/开售日期":
            field_audit.append({
                "field": f, "value": v, "valueAtAudit": "官方未列", "status": "unverified_missing_or_insufficient_official_evidence",
                "sourceUrl": MI_URL, "evidenceText": ev, "note": "官网未列日期，按可豁免字段处理",
            })
        elif f == "官方首发起售价":
            field_audit.append({
                "field": f, "value": v, "valueAtAudit": v, "status": VERIFIED,
                "sourceUrl": MI_BUY, "evidenceText": ev, "note": "小米商城官方商品页在售价，起售价与发布口径一致",
            })
        else:
            field_audit.append({
                "field": f, "value": v, "valueAtAudit": v, "status": VERIFIED,
                "sourceUrl": MI_URL, "evidenceText": ev, "note": "已核（小米官网参数页原文）",
            })
    return {
        "id": "xia-18", "brand": "Xiaomi", "name": "小米 18", "year": 2026, "type": "全能旗舰",
        "market": "中国大陆正式销售",
        "display": "6.4 英寸 AMOLED 直屏 · 2436×1120 · 最高 120Hz",
        "chip": "第六代骁龙8至尊版（台积电 2nm）", "camera": camera,
        "battery": "7250mAh（典型值） / 7080mAh（额定）",
        "charging": "100W 有线 / 50W 无线，27W 有线反充",
        "weight": "200g（黑色/白色） / 205g（碎冰紫）", "storage": " / ".join(combos),
        "os": "Xiaomi HyperOS 4", "priceCN": 5499,
        "priceText": "官方建议零售价（12GB+256GB）；更高容量首销期优惠 200 元（12GB+512GB 5999→5799、16GB+512GB 6499→6299），16GB+1TB 7499",
        "selling": "6.4 英寸小屏 + 双 2 亿像素徕卡影像（含潜望长焦）+ 7250mAh",
        "bestFor": ["拍照视频", "日常全能", "续航"],
        "source": MI_URL, "sourceName": "小米官网 Xiaomi 18 参数页",
        "verified": True, "launchMonth": "2026-12",
        "launchDateDisplay": "2026年12月10日发布并开售（媒体口径，官网未列日期）",
        "priceType": "official_launch_msrp", "livePrice": None, "livePriceStatus": "not_connected",
        "livePriceCheckedAt": None, "storageOptions": combos, "chinaOfficial": True,
        "dataNote": "七项硬件与容量取自小米官网参数页（渲染后逐项核对）；价格取小米商城官方商品页（¥5499 起，与发布口径一致）；"
                    "官网不列发布/开售日期，日期按可豁免字段登记并注明媒体口径。",
        "announcementSource": MI_URL, "priceSource": MI_BUY, "priceSourceName": "小米商城官方商品页",
        "livePriceNote": "尚未接入获授权的实时渠道报价 API；请通过渠道入口核价",
        "scoreMethod": "heuristic_preliminary", "quoteTargetStorage": "12GB+256GB",
        "quoteTargetStorageReason": "报价检索只接受商品标题中可核验的型号与这一指定大陆版 RAM/ROM 组合；无法匹配就不显示价格。",
        "auditStatus": "verified",
        "auditNotes": [
            f"{TODAY} 由《12 月新机巡检》补录；硬件七项+容量逐项对照小米官网参数页 /prod/xiaomi-18/specs（渲染读取原文）",
            f"{TODAY} 价格取小米商城官方商品页 product_id=25971：12GB+256GB ¥5499、12GB+512GB ¥5799/建议价 ¥5999、16GB+512GB ¥6299/建议价 ¥6499、16GB+1024GB ¥7499；取起售价 5499",
            f"{TODAY} 小米官网参数页与商城页不列发布/开售日期，登记豁免；展示日期写明媒体口径（2026-12-10 发布并开售）",
        ],
        "priceAuditStatus": "verified", "parameterAuditStatus": "verified",
        "specSource": MI_URL, "specSourceName": "小米官网参数页",
        "specFieldCount": 26, "specCollectedAt": TODAY,
        "specs": [
            {"group": "屏幕显示", "items": [
                ["屏幕尺寸", "6.4 英寸"],
                ["屏幕类型", "AMOLED 超级像素低功耗超级阳光屏"],
                ["分辨率", "2436×1120"],
                ["显示帧率", "最高 120Hz"],
                ["触控采样率", "最高 300Hz"],
                ["多场景峰值亮度", "4000nits"],
                ["显示认证", "HDR10+ / HDR Vivid / Dolby Vision；全亮度DC调光"],
            ]},
            {"group": "移动平台", "items": [
                ["处理器", "第六代骁龙8至尊版"],
                ["SoC 工艺", "台积电 2nm 制程"],
                ["CPU", "高通第四代 Oryon 架构，最高主频 5GHz"],
                ["GPU", "Adreno GPU"],
                ["AI", "高通 AI 引擎"],
            ]},
            {"group": "内存容量", "items": [
                ["运行内存", "12GB / 16GB LPDDR5X"],
                ["机身存储", "256GB / 512GB / 1TB UFS 4.1"],
                ["最高可选", "16GB+1TB"],
            ]},
            {"group": "外观尺寸", "items": [
                ["长度", "151.8mm"],
                ["宽度", "72mm"],
                ["厚度", "8.41mm（黑色/白色）/ 8.53mm（碎冰紫）"],
                ["重量", "200g（黑色/白色）/ 205g（碎冰紫）"],
            ]},
            {"group": "影像系统", "items": [
                ["后置主摄", "徕卡 2 亿高动态主摄：200MP，光影猎人 960，1/1.28\"，f/1.67，23mm，OIS，QPD 对焦"],
                ["后置潜望长焦", "徕卡 2 亿超大底潜望长焦：200MP，1/1.56\"，f/2.6，3.2 倍光学变焦，30cm 最近对焦，OIS"],
                ["后置超广角", "5000 万徕卡超广角：f/2.4，102°"],
                ["前置", "5000 万超感光前置：f/2.2，90°，AF 自动对焦"],
                ["后置视频", "8K 30fps；4K 30/60/120fps；1080P 30/60fps"],
                ["前置视频", "4K 30/60fps；1080P 30/60fps"],
            ]},
            {"group": "续航与充电", "items": [
                ["电池", "7250mAh(typ) / 7080mAh(min)，单电芯硅碳电池"],
                ["有线充电", "100W 小米澎湃有线秒充，支持 100W PPS 通用快充协议"],
                ["无线充电", "50W 小米澎湃无线秒充"],
                ["反向充电", "27W 有线反充，支持无线反充"],
            ]},
            {"group": "其他", "items": [
                ["操作系统", "Xiaomi HyperOS 4"],
                ["指纹解锁", "3D 超声波指纹"],
                ["防护", "IP68（GB/T 4208-2017）"],
                ["数据传输", "USB 3.2 Gen1，最高 5Gbps"],
                ["无线连接", "Wi-Fi 7；Bluetooth 6.0；NFC"],
                ["扬声器", "立体声双扬声器，杜比全景声"],
                ["导航定位", "北斗 B1I+B1C+B2a；GPS L1+L5；Galileo；GLONASS；QZSS；NavIC"],
            ]},
        ],
        "fieldAudit": field_audit,
        "fieldExemptions": [{
            "field": "正式发布/开售日期",
            "reason": "小米官网参数页与小米商城商品页均不列发布或开售日期字段，官网侧没有可引用的日期原文；按可豁免字段登记，展示时标明媒体口径。",
            "decidedAt": TODAY, "decidedBy": "审计",
        }],
        "eligibleForRanking": True, "eligibleForRecommendation": True,
    }


def maimang50() -> dict:
    combos = ["8GB+256GB", "8GB+512GB"]
    camera = ("后置 5000 万像素 RYYB 超感知摄像头（F1.8 光圈，自动对焦，AIS 防抖，10 倍数码变焦）；"
              "前置 800 万像素（F2.0 光圈）")
    price_ev = ("华为商城官方商品页：麦芒 50 256GB（雪域白等）¥2599、512GB ¥3099；"
                "与中国电信天翼终端发布信息「建议零售价 8GB+256GB ¥2599、8GB+512GB ¥3099」一致。")
    fa = [
        ("屏幕", "6.84 英寸 OLED 直屏 · 2756×1272 · 最高 120Hz",
         "华为商城规格参数：屏幕尺寸 6.84 英寸；屏幕类型 OLED，最高支持 120 Hz 刷新率；分辨率 2756×1272；"
         "屏幕色彩 10.7 亿色 P3 广色域；PPI 444；玻璃材质 铝硅玻璃。"),
        ("处理器", "麒麟 8020",
         "华为商城规格参数：CPU 型号 麒麟 8020；操作系统 HarmonyOS 7.0。"),
        ("影像", camera,
         "华为商城规格参数：后置摄像头 5000 万像素 RYYB 超感知摄像头（F1.8 光圈），自动对焦；"
         "前置摄像头 800 万像素（F2.0 光圈）；后置/前置均支持 4K 视频录制、AIS 防抖；后置支持 10 倍数码变焦。"),
        ("电池", "8800mAh（典型值） / 8560mAh（额定）",
         "华为商城规格参数：电池容量 8800 mAh（典型值），电池额定容量 8560 mAh。"),
        ("充电", "40W 有线超级快充 Turbo（不支持无线充电）",
         "华为商城规格参数：有线充电 支持最大超级快充 40 W Turbo（10V/4A）；无线充电 不支持；理论充电时间 约 1.3 小时。"),
        ("重量", "约 228g",
         "华为商城规格参数：机身重量 约 228 克（含电池）；机身尺寸 163.3mm × 78mm × 7.98mm。"),
        ("容量组合", " / ".join(combos),
         "华为商城规格参数：机身内存（ROM）256GB / 512GB 两个版本；运行内存 8GB 见中国电信天翼终端发布信息"
         "（建议零售价 8GB+256GB ¥2599、8GB+512GB ¥3099）。"),
        ("正式发布/开售日期", "2026年12月（华为商城参数页上市时间）",
         "华为商城规格参数：上市时间 2026年12月；品牌方中国电信天翼终端 2026-12-03 发布，2026-12-18 10:08 开售。"),
        ("官方首发起售价", "¥2,599（8GB+256GB）", price_ev),
    ]
    field_audit = []
    for f, v, ev in fa:
        url = MM_URL
        note = "已核（华为商城规格参数/商品页原文）"
        if f == "官方首发起售价":
            note = "华为商城官方商品页在售价（256GB ¥2599 / 512GB ¥3099）"
        field_audit.append({
            "field": f, "value": v, "valueAtAudit": v, "status": VERIFIED,
            "sourceUrl": url, "evidenceText": ev, "note": note,
        })
    return {
        "id": "maimang-50", "brand": "Maimang", "name": "麦芒 50", "year": 2026, "type": "长续航中端",
        "market": "中国大陆正式销售",
        "display": "6.84 英寸 OLED 直屏 · 2756×1272 · 最高 120Hz",
        "chip": "麒麟 8020", "camera": camera,
        "battery": "8800mAh（典型值） / 8560mAh（额定）",
        "charging": "40W 有线超级快充 Turbo（不支持无线充电）", "weight": "约 228g",
        "storage": " / ".join(combos), "os": "HarmonyOS 7.0", "priceCN": 2599,
        "priceText": "官方建议零售价（8GB+256GB，华为商城 ¥2599）；8GB+512GB ¥3099（国补参考价 ¥2209.15 / ¥2634.15，非到手价口径）",
        "selling": "8800mAh 巨鲸电池 + 麒麟 8020 + 双向北斗卫星消息，HUAWEI 标回归",
        "bestFor": ["续航", "日常全能", "通信"],
        "source": MM_URL, "sourceName": "华为商城麦芒 50 商品页（规格参数）",
        "verified": True, "launchMonth": "2026-12",
        "launchDateDisplay": "2026年12月18日 10:08 开售（华为商城参数页上市时间 2026年12月）",
        "priceType": "official_launch_msrp", "livePrice": None, "livePriceStatus": "not_connected",
        "livePriceCheckedAt": None, "storageOptions": combos, "chinaOfficial": True,
        "dataNote": "参数取自华为商城麦芒 50 官方商品页「规格参数」（型号 YEW-AL90，品牌 华为，生产者 华为终端有限公司）；"
                    "价格取华为商城在售价（256GB ¥2599 / 512GB ¥3099）。华为商城规格页只列机身内存 ROM，不列运行内存，"
                    "8GB RAM 来自品牌方中国电信天翼终端发布信息，已在容量组合证据里注明。",
        "announcementSource": MM_URL, "priceSource": MM_URL, "priceSourceName": "华为商城麦芒 50 商品页",
        "livePriceNote": "尚未接入获授权的实时渠道报价 API；请通过渠道入口核价",
        "scoreMethod": "heuristic_preliminary", "quoteTargetStorage": "8GB+256GB",
        "quoteTargetStorageReason": "报价检索只接受商品标题中可核验的型号与这一指定大陆版 RAM/ROM 组合；无法匹配就不显示价格。",
        "auditStatus": "verified",
        "auditNotes": [
            f"{TODAY} 由《12 月新机巡检》补录；华为商城麦芒 50 商品页（prdId=10086332748951）规格参数逐项核对",
            f"{TODAY} 华为商城同页切换 256GB/512GB 版本：¥2599 / ¥3099，与电信天翼终端建议零售价一致",
            f"{TODAY} 华为商城规格页仅列机身内存 ROM（256GB/512GB），未列运行内存；8GB RAM 由中国电信天翼终端发布信息给出，已在容量组合证据与 dataNote 注明",
            f"{TODAY} 上市时间官网参数页记为 2026年12月；具体开售 2026-12-18 10:08 按媒体口径写入展示字段",
        ],
        "priceAuditStatus": "verified", "parameterAuditStatus": "verified",
        "specSource": MM_URL, "specSourceName": "华为商城麦芒 50 商品页（规格参数）",
        "specFieldCount": 30, "specCollectedAt": TODAY,
        "specs": [
            {"group": "主要参数", "items": [
                ["CPU 型号", "麒麟 8020"],
                ["操作系统", "HarmonyOS 7.0"],
                ["屏幕尺寸", "6.84 英寸"],
                ["屏幕类型", "OLED，最高支持 120 Hz 刷新率"],
                ["分辨率", "FHD+ 2756 × 1272 像素"],
                ["电池容量", "8800 mAh（典型值）；额定容量 8560 mAh"],
                ["后置摄像头", "5000 万像素 RYYB 超感知摄像头（F1.8 光圈），自动对焦"],
                ["前置摄像头", "800 万像素（F2.0 光圈）"],
                ["充电", "有线 40W 超级快充 Turbo（10V/4A）；无线充电不支持"],
                ["机身重量", "约 228 克（含电池）"],
            ]},
            {"group": "主体", "items": [
                ["品牌", "华为"],
                ["系列", "运营商定制系列"],
                ["型号", "YEW-AL90"],
                ["传播名", "麦芒 50"],
                ["上市时间", "2026年12月"],
                ["操作系统", "HarmonyOS 7.0"],
                ["双卡", "双卡双待双通"],
            ]},
            {"group": "屏幕", "items": [
                ["屏幕色彩", "10.7 亿色，P3 广色域"],
                ["屏幕像素密度", "444 PPI"],
                ["触摸屏", "多点触控，最多支持 10 点触控"],
                ["玻璃材质", "铝硅玻璃"],
            ]},
            {"group": "影像", "items": [
                ["后置视频拍摄", "最大可支持 4K（3840×2160）视频录制，AIS 防抖"],
                ["前置视频拍摄", "最大可支持 4K（3840×2160）视频录制，AIS 防抖"],
                ["变焦模式", "后置支持 10 倍数字变焦；前置不支持"],
                ["照片分辨率", "后置最大 8192×6144；前置最大 3264×2448"],
            ]},
            {"group": "续航与充电", "items": [
                ["电池类型", "不可拆卸式电池"],
                ["充电器", "40 W（最大支持 10V/4A 超级快充）"],
                ["理论充电时间", "约 1.3 小时"],
                ["无线充电", "不支持"],
            ]},
            {"group": "连接与防护", "items": [
                ["WLAN", "IEEE 802.11 a/b/g/n/ac/ax/be，2×2 MIMO，Wi-Fi 7"],
                ["蓝牙", "Bluetooth 6.0，支持 LDAC / L2HC"],
                ["星闪", "支持，星闪 E2.0"],
                ["定位", "GPS（L1+L5）/ AGPS / GLONASS / 北斗（B1I+B1C+B2a）/ GALILEO / QZSS / NavIC"],
                ["防护", "IP65"],
                ["机身尺寸", "163.3mm × 78mm × 7.98mm"],
                ["接口", "USB Type-C，USB 2.0"],
                ["扬声器", "立体声扬声器"],
                ["指纹", "侧边指纹"],
                ["NFC / 红外", "支持 / 支持"],
            ]},
        ],
        "fieldAudit": field_audit, "fieldExemptions": [],
        "eligibleForRanking": True, "eligibleForRecommendation": True,
    }


def main() -> int:
    data = json.loads(DB.read_text(encoding="utf-8"))
    recs = [xiaomi18(), maimang50()]
    idx = {p["id"]: i for i, p in enumerate(data)}
    for r in recs:
        if r["id"] in idx:
            data[idx[r["id"]]] = r
            print(f"[更新] {r['id']:16s} {r['name']} ¥{r['priceCN']}")
        else:
            data.append(r)
            print(f"[新增] {r['id']:16s} {r['name']} ¥{r['priceCN']}")
    text = json.dumps(data, ensure_ascii=False, indent=2).replace("\n", "\r\n")
    DB.write_text(text, encoding="utf-8", newline="")
    print(f"[完成] 写入 {len(data)} 条，本次 2 台")
    return 0


if __name__ == "__main__":
    sys.exit(main())
