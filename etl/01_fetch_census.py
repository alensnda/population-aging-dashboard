# -*- coding: utf-8 -*-
"""
01_fetch_census.py —— 抓取「人口」类官方原始数据（保存到 etl/raw/）

覆盖数据源：
  S1 第七次全国人口普查公报（第五号）· 人口年龄构成        —— gov.cn HTML
  S2 第六次全国人口普查资料（2010）关键表                   —— stats.gov.cn HTML
  S6 国家统计局 年度国民经济和社会发展统计公报（索引）        —— stats.gov.cn HTML
  S7 中国省级行政区边界 GeoJSON                            —— 阿里云 DataV.GeoAtlas

运行：python 01_fetch_census.py
"""
from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from common import download, download_json  # noqa: E402

UA_REF = "https://www.stats.gov.cn/"

# ------------------------------------------------------------------ S1
S1_URL = "https://www.gov.cn/guoqing/2021-05/13/content_5606149.htm"

# S1B 国家统计局站内 七普公报（中文，真正的 HTML 表格；gov.cn 版表格为图片）
# 第三号=地区人口（31省 2020/2010 人口数、比重）；第五号=年龄构成（31省 60+/65+ 比重）
S1B_BULLETINS = {
    "gongbao_3_region.htm":
        "https://www.stats.gov.cn/sj/tjgb/rkpcgb/qgrkpcgb/202302/t20230206_1902003.html",
    "gongbao_5_age.htm":
        "https://www.stats.gov.cn/sj/tjgb/rkpcgb/qgrkpcgb/202302/t20230206_1902005.html",
}

# ------------------------------------------------------------------ S2
S2_BASE = "https://www.stats.gov.cn/sj/pcsj/rkpc/6rp/html/"
S2_TABLES = {
    "A0301a.htm": "全国分年龄、性别的人口",
    "A0107a.htm": "各地区分年龄、性别的人口（合计）",
    "A0107b.htm": "各地区分年龄、性别的人口（城市）",
    "A0107c.htm": "各地区分年龄、性别的人口（镇）",
    "A0107d.htm": "各地区分年龄、性别的人口（乡村）",
    "A0302a.htm": "各地区人口年龄构成和抚养比(一)",
    "A0303a.htm": "各地区人口年龄构成和抚养比(二)",
}

# ------------------------------------------------------------------ S6 全国年度统计公报（年末人口年龄构成）
# 索引页：https://www.stats.gov.cn/sj/tjgb/ndtjgb/qgndtjgb/ （已实测，2011—2025 可枚举）
S6_INDEX = "https://www.stats.gov.cn/sj/tjgb/ndtjgb/qgndtjgb/"
# 年度 -> 公报页面 URL（均已实测可访问，含「年末人口数及其构成」表 60+/65+ 人口与占比）
S6_PAGES: dict[int, str] = {
    2011: "https://www.stats.gov.cn/sj/tjgb/ndtjgb/qgndtjgb/202302/t20230206_1901955.html",
    2012: "https://www.stats.gov.cn/sj/tjgb/ndtjgb/qgndtjgb/202302/t20230206_1901956.html",
    2013: "https://www.stats.gov.cn/sj/zxfb/202302/t20230203_1898455.html",
    2014: "https://www.stats.gov.cn/sj/zxfb/202302/t20230203_1898704.html",
    2015: "https://www.stats.gov.cn/sj/zxfb/202302/t20230203_1899041.html",
    2016: "https://www.stats.gov.cn/sj/zxfb/202302/t20230203_1899428.html",
    2017: "https://www.stats.gov.cn/sj/zxfb/202302/t20230203_1899855.html",
    2018: "https://www.stats.gov.cn/sj/zxfb/202302/t20230203_1900241.html",
    2019: "https://www.stats.gov.cn/sj/zxfb/202302/t20230203_1900640.html",
    2020: "https://www.stats.gov.cn/sj/zxfb/202302/t20230203_1901004.html",
    2021: "https://www.stats.gov.cn/sj/zxfb/202302/t20230203_1901393.html",
    2022: "https://www.stats.gov.cn/sj/zxfb/202302/t20230228_1919011.html",
    2023: "https://www.stats.gov.cn/sj/zxfb/202402/t20240228_1947915.html",
    2024: "https://www.stats.gov.cn/sj/zxfb/202502/t20250228_1958817.html",
    2025: "https://www.stats.gov.cn/sj/zxfb/202602/t20260228_1962662.html",
}

# ------------------------------------------------------------------ S7
S7_URL = "https://geo.datav.aliyun.com/areas_v3/bound/100000_full.json"


def fetch_s1() -> None:
    print("[S1] 第七次全国人口普查公报（第五号）")
    download(S1_URL, "census_7rp/gongbao_5.htm")


def fetch_s1b() -> None:
    print("[S1B] 统计局站内 七普公报（中文 HTML：第三号 地区人口 / 第五号 年龄构成）")
    for name, url in S1B_BULLETINS.items():
        download(url, f"census_7rp/{name}", referer=UA_REF)


def fetch_s2() -> None:
    print("[S2] 第六次全国人口普查资料（2010）")
    for name in S2_TABLES:
        download(S2_BASE + name, f"census_6rp/{name}", referer=UA_REF)


def fetch_s6() -> None:
    """抓取 S6 全国年度统计公报（2011—2025），并留存索引页。"""
    print("[S6] 国家统计局 全国年度统计公报（2011—2025）")
    download(S6_INDEX, "stats_gov/annual_communique_index.htm", referer=UA_REF)
    for year, url in S6_PAGES.items():
        download(url, f"stats_gov/annual_{year}.html", referer=UA_REF)


def fetch_s7() -> None:
    print("[S7] 省级行政区边界 GeoJSON")
    gj = download_json(S7_URL, "geo/china_province_full.json")
    feats = gj.get("features", [])
    names = [f["properties"].get("name") for f in feats]
    print(f"  features={len(feats)}  前 5 个：{names[:5]}")


if __name__ == "__main__":
    fetch_s1()
    fetch_s1b()
    fetch_s2()
    fetch_s6()
    fetch_s7()
    print("\n完成。原始文件位于 etl/raw/")