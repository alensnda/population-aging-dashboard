# -*- coding: utf-8 -*-
"""
02_fetch_mca.py —— 抓取民政部（mca.gov.cn）官方原始数据

覆盖数据源：
  S8 民政统计·分省数据「机构情况」—— 分省 养老机构数 / 养老机构床位数（HTML 表格）
  S5 民政事业发展统计公报（PDF，全国口径年度数据）

说明：S8 各年 URL 规则不统一（sysj/2019、sysj/2020、tjjb/2021 …），
      栏目索引页为 JS 渲染不可枚举，故此处维护一份「已逐条验证可访问」的清单。

运行：python 02_fetch_mca.py
"""
from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from common import download  # noqa: E402

REF = "https://www.mca.gov.cn/"

# ------------------------------------------------------------------ S8 分省机构情况
# 周期 -> (标题, URL)；均已实测返回 HTML 表格（含 31 省 养老机构数/床位数 + 全国合计）
S8_PAGES: dict[str, tuple[str, str]] = {
    "2018Q4": ("2018年4季度机构情况",
               "https://www.mca.gov.cn/mzsj/tjjb/sysj/2018/20181201301104.html"),
    "2019Q1": ("2019年1季度机构情况",
               "https://www.mca.gov.cn/mzsj/tjjb/sysj/2019/201904301049.html"),
    "2019Q2": ("2019年2季度机构情况",
               "https://www.mca.gov.cn/mzsj/tjjb/sysj/201908/201908050824.html"),
    "2019Q3": ("2019年3季度机构情况",
               "https://www.mca.gov.cn/mzsj/tjjb/sysj/2019/201911051002.html"),
    "2020Q4": ("2020年4季度机构情况",
               "https://www.mca.gov.cn/mzsj/tjjb/sysj/2020/202004.html"),
    "2021Q1": ("2021年1季度机构情况",
               "https://www.mca.gov.cn/mzsj/tjjb/2021/202101jgqk.html"),
    "2021Q2": ("2021年2季度机构情况",
               "https://www.mca.gov.cn/mzsj/tjjb/2021/202102jgqk.html"),
    "2021Q3": ("2021年3季度机构情况",
               "https://www.mca.gov.cn/mzsj/tjjb/2021/202103jgqk.html"),
    "2021Q4": ("2021年4季度机构情况",
               "https://www.mca.gov.cn/mzsj/tjjb/2021/202104jgqk.html"),
    "2022Q1": ("2022年1季度机构情况",
               "https://www.mca.gov.cn/mzsj/tjjb/2022/202201jgqk.html"),
}

# ------------------------------------------------------------------ S5 民政（社会服务）事业发展统计公报（年度·全国口径）
# 来源：民政部「统计公报」栏目索引 https://www.mca.gov.cn/n156/n189/index.html（已实测）
#       2008—2016 为 content.html（HTML 表格），2017—2021 与 2025 为 PDF，2007 为 .doc
# 期末值 -> (扩展名, URL)
S5_ITEMS: dict[str, tuple[str, str]] = {
    "2007": ("doc", "https://www.mca.gov.cn/images3/www/file/201706/1498034361198.doc"),
    "2008": ("html", "https://www.mca.gov.cn/n156/n189/c93362/content.html"),
    "2009": ("html", "https://www.mca.gov.cn/n156/n189/c93347/content.html"),
    "2010": ("html", "https://www.mca.gov.cn/n156/n189/c93364/content.html"),
    "2011": ("html", "https://www.mca.gov.cn/n156/n189/c93365/content.html"),
    "2012": ("html", "https://www.mca.gov.cn/n156/n189/c93366/content.html"),
    "2013": ("html", "https://www.mca.gov.cn/n156/n189/c93367/content.html"),
    "2014": ("html", "https://www.mca.gov.cn/n156/n189/c93348/content.html"),
    "2015": ("html", "https://www.mca.gov.cn/n156/n189/c93378/content.html"),
    "2016": ("html", "https://www.mca.gov.cn/n156/n189/c93379/content.html"),
    "2017": ("pdf", "https://www.mca.gov.cn/mzsj/tjgb/2017/201708021607.pdf"),
    "2018": ("pdf", "https://www.mca.gov.cn/images3/www2017/file/201908/1565920301578.pdf"),
    "2019": ("pdf", "https://www.mca.gov.cn/images3/www2017/file/202009/1601261242921.pdf"),
    "2020": ("pdf", "https://www.mca.gov.cn/images3/www2017/file/202109/1631265147970.pdf"),
    "2021": ("pdf", "https://www.mca.gov.cn/images3/www2017/file/202208/2021mzsyfztjgb.pdf"),
    "2025": ("pdf", "https://www.mca.gov.cn/n156/n2679/c1662004999980013510/attr/468811.pdf"),
}

# 国家老龄事业发展公报（含 60+/65+ 人口与占比、老年抚养比、预期寿命等）
S5_AGING_PDFS: dict[str, str] = {
    "2025": "https://www.mca.gov.cn/n152/n165/c1662004999980012234/attr/456802.pdf",
}


def fetch_s8() -> None:
    print("[S8] 民政部 民政统计·分省机构情况")
    for period, (title, url) in S8_PAGES.items():
        download(url, f"mca/s8_{period}.html", referer=REF)


def fetch_s5() -> None:
    print("[S5] 民政(社会服务)事业发展统计公报（2007—2021、2025）")
    for year, (ext, url) in S5_ITEMS.items():
        download(url, f"mca/s5_civil_{year}.{ext}", referer=REF)
    print("[S5] 国家老龄事业发展公报")
    for year, url in S5_AGING_PDFS.items():
        download(url, f"mca/s5_aging_{year}.pdf", referer=REF)


if __name__ == "__main__":
    fetch_s8()
    fetch_s5()
    print("\n完成。原始文件位于 etl/raw/mca/")