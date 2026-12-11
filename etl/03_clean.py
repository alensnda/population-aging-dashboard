# -*- coding: utf-8 -*-
"""
03_clean.py —— 解析官方原始文件 → 标准化 CSV（etl/output/）

输入（etl/raw/）：
  七普公报 第三号（地区人口，2020 各省人口数）        gongbao_3_region.htm
  七普公报 第五号（年龄构成，2020 各省 60+/65+ 比重） gongbao_5_age.htm
  六普 A0302a/A0303a（2010 各地区年龄构成和抚养比）    census_6rp/
  六普 A0107a/b/c/d（2010 各地区分年龄、性别的人口，合计/城市/镇/乡村，含「全国」行）  census_6rp/
  民政部 S8 分省机构情况（养老机构数/床位数）          mca/s8_*.html

输出（etl/output/）：
  dim_region.csv            31 省级行政区维表
  dim_age_group.csv         年龄组维表
  fact_population_age.csv   分年龄×性别人口（2010，六普，合计/城市/镇/乡村 × 5岁组 + 全国）
  fact_aging_indicator.csv  老龄化指标（2010 六普 / 2020 七普；2020 抚养比按官方比重推导）
  fact_elderly_care.csv     分省养老机构与床位（2018Q4—2022Q1）
  fact_aging_pressure.csv   派生：养老压力指数（2020，熵权-TOPSIS 主口径）
  pressure_robustness.csv   派生：压力指数稳健性对照（TOPSIS/乘除/等权 三算法）

运行：python 03_clean.py
"""
from __future__ import annotations

import csv
import re
import sys
from math import log, sqrt
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from common import (OUT_DIR, PROVINCES, RAW_DIR, decode_html, normalize_province,  # noqa: E402
                    to_float, to_int)
from bs4 import BeautifulSoup  # noqa: E402

# ---------------------------------------------------------------- 工具
def rows_of(rel: str) -> list[list[str]]:
    """读取 HTML 文件并返回「每行单元格文本」列表的列表（跳过全空行）。"""
    soup = BeautifulSoup(decode_html((RAW_DIR / rel).read_bytes()), "lxml")
    out: list[list[str]] = []
    for t in soup.find_all("table"):
        for r in t.find_all("tr"):
            cells = [c.get_text(" ", strip=True) for c in r.find_all(["td", "th"])]
            if any(cells):
                out.append(cells)
    return out


def region_of(cell: str):
    """把 '北 京' / '内蒙古自治区' / '全 国' 解析为 (adcode, 简称)；全国返回 (None, None)。"""
    t = cell.replace("\u3000", "").replace(" ", "").strip()
    if t in ("全国", "合计"):
        return None, None
    short, code = normalize_province(t)
    return code, short


def write_csv(name: str, header: list[str], rows: list[list]) -> None:
    path = OUT_DIR / name
    with path.open("w", newline="", encoding="utf-8-sig") as f:
        w = csv.writer(f)
        w.writerow(header)
        w.writerows(rows)
    print(f"  [csv] {name:<28} {len(rows)} 行")


# ---------------------------------------------------------------- 维表
def build_dims() -> None:
    write_csv("dim_region.csv",
              ["adcode", "short_name", "full_name"],
              [[c, s, f] for c, s, f in PROVINCES])
    ages = [("0", "0岁", 0, 0), ("1-4", "1-4岁", 1, 4), ("5-9", "5-9岁", 5, 9),
            ("10-14", "10-14岁", 10, 14), ("15-19", "15-19岁", 15, 19),
            ("20-24", "20-24岁", 20, 24), ("25-29", "25-29岁", 25, 29),
            ("30-34", "30-34岁", 30, 34), ("35-39", "35-39岁", 35, 39),
            ("40-44", "40-44岁", 40, 44), ("45-49", "45-49岁", 45, 49),
            ("50-54", "50-54岁", 50, 54), ("55-59", "55-59岁", 55, 59),
            ("60-64", "60-64岁", 60, 64), ("65-69", "65-69岁", 65, 69),
            ("70-74", "70-74岁", 70, 74), ("75-79", "75-79岁", 75, 79),
            ("80-84", "80-84岁", 80, 84), ("85-89", "85-89岁", 85, 89),
            ("90-94", "90-94岁", 90, 94), ("95-99", "95-99岁", 95, 99),
            ("100+", "100岁及以上", 100, 200)]
    write_csv("dim_age_group.csv",
              ["age_code", "age_label", "age_lower", "age_upper"],
              [list(a) for a in ages])


# ---------------------------------------------------------------- 七普（2020）
def parse_gongbao3_region() -> dict[int, int]:
    """第三号 地区人口 → {adcode: 2020 人口数}"""
    res: dict[int, int] = {}
    for cells in rows_of("census_7rp/gongbao_3_region.htm"):
        if len(cells) >= 2:
            code, _ = region_of(cells[0])
            if code:
                v = to_int(cells[1])
                if v:
                    res[code] = v
    return res


def parse_gongbao5_age() -> dict[int, tuple]:
    """第五号 年龄构成 → {adcode: (pct_0_14, pct_15_59, pct_60_plus, pct_65_plus)}"""
    res: dict[int, tuple] = {}
    for cells in rows_of("census_7rp/gongbao_5_age.htm"):
        if len(cells) >= 5:
            code, _ = region_of(cells[0])
            if code:
                res[code] = (to_float(cells[1]), to_float(cells[2]),
                             to_float(cells[3]), to_float(cells[4]))
    return res


# ---------------------------------------------------------------- 六普（2010）
def parse_a0302a() -> dict[int, dict]:
    """A0302a（60+ 口径）→ 人口数 + 比重 + 抚养比"""
    res: dict[int, dict] = {}
    for cells in rows_of("census_6rp/A0302a.htm"):
        if len(cells) >= 11:
            code, _ = region_of(cells[0])
            if code:
                res[code] = dict(total=to_int(cells[1]), p0_14=to_int(cells[2]),
                                 p15_59=to_int(cells[3]), p60=to_int(cells[4]),
                                 pct0_14=to_float(cells[5]), pct15_59=to_float(cells[6]),
                                 pct60=to_float(cells[7]), dep_total=to_float(cells[8]),
                                 dep_child=to_float(cells[9]), dep_old=to_float(cells[10]))
    return res


def parse_a0303a() -> dict[int, dict]:
    """A0303a（65+ 口径）→ 人口数 + 比重 + 抚养比"""
    res: dict[int, dict] = {}
    for cells in rows_of("census_6rp/A0303a.htm"):
        if len(cells) >= 11:
            code, _ = region_of(cells[0])
            if code:
                res[code] = dict(total=to_int(cells[1]), p0_14=to_int(cells[2]),
                                 p15_64=to_int(cells[3]), p65=to_int(cells[4]),
                                 pct0_14=to_float(cells[5]), pct15_64=to_float(cells[6]),
                                 pct65=to_float(cells[7]), dep_total=to_float(cells[8]),
                                 dep_child=to_float(cells[9]), dep_old=to_float(cells[10]))
    return res


# A0107a 年龄组顺序（与表头一致）
A0107_GROUPS = ["合计", "0岁", "1-4岁", "5-9岁", "10-14岁", "15-19岁", "20-24岁",
                "25-29岁", "30-34岁", "35-39岁", "40-44岁", "45-49岁", "50-54岁",
                "55-59岁", "60-64岁", "65-69岁", "70-74岁", "75-79岁", "80-84岁",
                "85-89岁", "90-94岁", "95-99岁", "100岁及以上"]


# A0107 系列（六普表 1-7）＝ 合计 / 城市 / 镇 / 乡村，四表结构一致
A0107_SERIES = [
    ("A0107a.htm", "合计", "六普2010·表1-7"),
    ("A0107b.htm", "城市", "六普2010·表1-7a"),
    ("A0107c.htm", "镇", "六普2010·表1-7b"),
    ("A0107d.htm", "乡村", "六普2010·表1-7c"),
]


def parse_a0107() -> list[list]:
    """A0107a/b/c/d → fact_population_age 行（地区, 2010, 城乡, 年龄组, 性别, 人口）。
    值区布局：vals[0..2]=合计(小计/男/女)，其后每年龄组 3 列（小计/男/女）。"""
    out: list[list] = []
    for fn, urban_rural, src in A0107_SERIES:
        rel = f"census_6rp/{fn}"
        if not (RAW_DIR / rel).exists():
            continue
        for cells in rows_of(rel):
            if len(cells) < 1 + len(A0107_GROUPS) * 3:
                continue
            name = cells[0].replace(" ", "").strip()
            code = 0 if name in ("合计", "全国") else region_of(cells[0])[0]
            if code is None:
                continue
            rname = "全国" if code == 0 else PROV_SHORT.get(code, "")
            vals = cells[1:]
            for gi, g in enumerate(A0107_GROUPS):
                base = gi * 3
                sub, male, female = (to_int(vals[base]), to_int(vals[base + 1]),
                                     to_int(vals[base + 2]))
                if sub is None and male is None:
                    continue
                out.append([code, rname, 2010, urban_rural, g, "合计", sub, src])
                out.append([code, rname, 2010, urban_rural, g, "男", male, src])
                out.append([code, rname, 2010, urban_rural, g, "女", female, src])
    return out


PROV_SHORT = {c: s for c, s, _ in PROVINCES}


# ---------------------------------------------------------------- S8 分省养老机构
S8_PERIODS = ["2018Q4", "2019Q1", "2019Q2", "2019Q3", "2020Q4",
              "2021Q1", "2021Q2", "2021Q3", "2021Q4", "2022Q1"]


def parse_s8() -> list[list]:
    """S8 各期 → fact_elderly_care 行；列序：地区,养老机构数,床位数...
    说明：2018Q4 列名为「老年人与残疾人服务机构数/床位数」，语义等同养老机构。"""
    out: list[list] = []
    for period in S8_PERIODS:
        rel = f"mca/s8_{period}.html"
        if not (RAW_DIR / rel).exists():
            continue
        year, q = int(period[:4]), int(period[-1])
        for cells in rows_of(rel):
            # 找首个非空单元格作为地区名
            idx = next((i for i, c in enumerate(cells) if c.strip()), None)
            if idx is None:
                continue
            code, short = region_of(cells[idx])
            if not code:
                continue
            vals = cells[idx + 1:]
            if len(vals) < 7:
                continue
            inst, beds = to_int(vals[1]), to_int(vals[6])
            out.append([code, short, period, year, q, inst, beds, f"民政统计·{period}"])
    return out


# ---------------------------------------------------------------- 全国年度序列
# S6（国家统计局年度公报）：年末 60+/65+ 以「表：年末人口数及其构成」呈现，
#   文字化后形如「60周岁及以上2024314.9」（人口数 万人 与 比重 % 直连）
RE_S6_60 = re.compile(r"(?:其中[:：]?)?60(?:岁|周岁)及以上(?:人口|老年人口)?[:：]?(\d{5})(\d{1,2}\.\d)")
RE_S6_65 = re.compile(r"(?:其中[:：]?)?65(?:岁|周岁)及以上(?:人口|老年人口)?[:：]?(\d{5})(\d{1,2}\.\d)")
# S5（民政/社会服务公报）：叙述句「60岁及以上老年人口16714万人，……占全国总人口的12.5%」
RE_S5_60 = re.compile(r"60(?:岁|周岁)及以上(?:老年人口|人口)?(\d{4,6})万人.{0,80}?占(?:全国)?总人口(?:的)?(\d+(?:\.\d+)?)")
RE_S5_65 = re.compile(r"65(?:岁|周岁)及以上(?:老年人口|人口)?(\d{4,6})万人.{0,80}?占(?:全国)?总人口(?:的)?(\d+(?:\.\d+)?)")
RE_BEDS = re.compile(r"养老床位.{0,8}?(\d+(?:\.\d+)?)万张")
RE_INST = re.compile(r"注册登记的养老机构(\d+(?:\.\d+)?)万个")
RE_LIFE = re.compile(r"人均预期寿命达?(\d+(?:\.\d+)?)岁")
RE_PENSION = re.compile(r"基本养老保险参保人数(\d[\d,]*)万人")
RE_DEP_OLD = re.compile(r"老年人口抚养比(\d+(?:\.\d+)?)%")


def flat(s: str) -> str:
    """去掉全部空白，便于跨行/跨单元格的正则匹配。"""
    return re.sub(r"\s+", "", s)


def text_of(rel: str) -> str:
    p = RAW_DIR / rel
    if p.suffix.lower() == ".pdf":
        from pypdf import PdfReader
        t = "\n".join((pg.extract_text() or "") for pg in PdfReader(str(p)).pages)
        # 去 PDF 页码伪影（如「—6—」「- 7 -」）：否则会插在「65周岁」与「及以上」之间打断匹配
        return re.sub(r"[—\-–]\s*\d{1,3}\s*[—\-–]", "", t)
    return BeautifulSoup(decode_html(p.read_bytes()), "lxml").get_text(" ", strip=True)


def parse_s6_national() -> dict[int, dict]:
    """S6 年度公报 → {year: {pop60, pct60, pop65, pct65}}"""
    res: dict[int, dict] = {}
    for p in (RAW_DIR / "stats_gov").glob("annual_20*.html"):
        year = int(p.stem.split("_")[1])
        t = flat(BeautifulSoup(decode_html(p.read_bytes()), "lxml").get_text(" ", strip=True))
        m60, m65 = RE_S6_60.search(t), RE_S6_65.search(t)
        if m60 and m65:
            res[year] = dict(pop60=int(m60.group(1)) * 10000, pct60=float(m60.group(2)),
                             pop65=int(m65.group(1)) * 10000, pct65=float(m65.group(2)))
    return res


def parse_s5_national() -> dict[int, dict]:
    """S5 民政(社会服务)公报 → {year: {pop60,pct60,pop65,pct65,beds_10k,inst_10k,...}}"""
    res: dict[int, dict] = {}
    for p in (RAW_DIR / "mca").glob("s5_civil_*"):
        year = int(p.stem.split("_")[-1])
        t = flat(text_of(f"mca/{p.name}"))
        d: dict = {}
        m60, m65 = RE_S5_60.search(t), RE_S5_65.search(t)
        if m60:
            d["pop60"], d["pct60"] = int(m60.group(1)) * 10000, float(m60.group(2))
        if m65:
            d["pop65"], d["pct65"] = int(m65.group(1)) * 10000, float(m65.group(2))
        mb, mi = RE_BEDS.search(t), RE_INST.search(t)
        if mb:
            d["beds_10k"] = float(mb.group(1))
        if mi:
            d["inst_10k"] = float(mi.group(1))
        if d:
            res[year] = d
    return res


def parse_s5_aging() -> dict[int, dict]:
    """国家老龄事业发展公报 → {year: {dep_old, life_exp, pension_10k}}"""
    res: dict[int, dict] = {}
    for p in (RAW_DIR / "mca").glob("s5_aging_*"):
        year = int(p.stem.split("_")[-1])
        t = flat(text_of(f"mca/{p.name}"))
        d: dict = {}
        md, ml, mp = RE_DEP_OLD.search(t), RE_LIFE.search(t), RE_PENSION.search(t)
        if md:
            d["dep_old"] = float(md.group(1))
        if ml:
            d["life_exp"] = float(ml.group(1))
        if mp:
            d["pension_10k"] = float(mp.group(1).replace(",", ""))
        if d:
            res[year] = d
    return res


# ---------------------------------------------------------------- 派生
def derive_dep(p0: float, p15: float, p60: float, p65: float):
    """由官方比重推导抚养比（%，少年儿童 0-14 / 老年 65+ 口径）。
    15-64 岁比重 = 15-59 比重 + (60+ 比重 − 65+ 比重)；返回 (总抚养比, 少儿抚养比, 老年抚养比)。"""
    if None in (p0, p15, p60, p65):
        return None, None, None
    labor = p15 + (p60 - p65)          # 15-64 岁比重
    if labor <= 0:
        return None, None, None
    dep_child = round(p0 / labor * 100, 2)
    dep_old = round(p65 / labor * 100, 2)
    return round(dep_child + dep_old, 2), dep_child, dep_old


def minmax(vals: list[float]) -> dict[float, float]:
    """min-max 标化到 [0,1]；用于养老压力指数。"""
    lo, hi = min(vals), max(vals)
    span = hi - lo
    return {v: (0.0 if span == 0 else (v - lo) / span) for v in vals}


# ---------------------------------------------------------------- 综合评价（压力指数）
# 主口径：熵权-TOPSIS（客观赋权，无主观参数）；对照：乘除口径 / 等权加权和
def rank_of(vals: list[float]) -> list[float]:
    """降序平均秩（压力越大名次越小）；用于稳健性 Spearman 对照。"""
    order = sorted(range(len(vals)), key=lambda i: -vals[i])
    ranks = [0.0] * len(vals)
    i = 0
    while i < len(order):
        j = i
        while j + 1 < len(order) and vals[order[j + 1]] == vals[order[i]]:
            j += 1
        avg = (i + j) / 2 + 1
        for k in range(i, j + 1):
            ranks[order[k]] = avg
        i = j + 1
    return ranks


def spearman(a: list[float], b: list[float]) -> float:
    """秩相关（Pearson on ranks），保留 3 位小数。"""
    ra, rb = rank_of(a), rank_of(b)
    n = len(a)
    ma, mb = sum(ra) / n, sum(rb) / n
    num = sum((x - ma) * (y - mb) for x, y in zip(ra, rb))
    da = sqrt(sum((x - ma) ** 2 for x in ra))
    db = sqrt(sum((y - mb) ** 2 for y in rb))
    return round(num / (da * db), 3) if da and db else 0.0


def entropy_topsis(mat: list[list[float]]) -> tuple[list[float], list[float]]:
    """熵权-TOPSIS：mat 为 n×m 原始矩阵（列序：正向、正向、逆向）。
    返回 (相对贴近度 C∈[0,1]，熵权 w)。流程：极差归一化（逆向反向）→
    熵值法客观定权 → 加权矩阵 → 正/负理想解 → 贴近度。全程无主观参数。"""
    n, m = len(mat), len(mat[0])
    norm = [[0.0] * m for _ in range(n)]
    for j in range(m):
        col = [row[j] for row in mat]
        lo, hi = min(col), max(col)
        for i, v in enumerate(col):
            t = 0.0 if hi == lo else (v - lo) / (hi - lo)
            norm[i][j] = t if j < 2 else 1.0 - t    # 第 3 列为逆向指标（床位越多压力越小）
    w: list[float] = []
    for j in range(m):
        col = [norm[i][j] for i in range(n)]
        s = sum(col) or 1.0
        e = -sum((v / s) * log(v / s) for v in col if v > 0) / log(n)
        w.append(1.0 - e)
    tot = sum(w)
    w = [x / tot for x in w]
    v = [[norm[i][j] * w[j] for j in range(m)] for i in range(n)]
    ideal = [max(v[i][j] for i in range(n)) for j in range(m)]
    anti = [min(v[i][j] for i in range(n)) for j in range(m)]
    c: list[float] = []
    for i in range(n):
        dpos = sqrt(sum((v[i][j] - ideal[j]) ** 2 for j in range(m)))
        dneg = sqrt(sum((v[i][j] - anti[j]) ** 2 for j in range(m)))
        c.append(round(dneg / (dpos + dneg), 4) if (dpos + dneg) else 0.0)
    return c, [round(x, 4) for x in w]


# 2020 全国城乡老龄化（官方）：城镇/乡村 60+、65+ 比重（%，人口数为公报值）
# 来源：七普公报第七号（城乡人口）+ 人普办负责人专访（城乡 60+/65+ 比重）
URBAN_RURAL_2020 = [("城镇", 901991162, 15.82, 11.11),
                    ("乡村", 509787562, 23.81, 17.72)]


def build_urban_rural_aging(age_rows: list[list]) -> None:
    """⑦城乡对比数据：由 fact_population_age（2010）聚合城乡 60+/65+ 老龄化率，
    并入 2020 全国城乡官方比重，输出 fact_urban_rural_aging.csv。"""
    g60, g65 = set(A0107_GROUPS[14:]), set(A0107_GROUPS[15:])
    agg: dict[tuple, list] = {}
    for ad, name, _y, ur, g, gender, pop, _src in age_rows:
        if gender != "合计":
            continue
        a = agg.setdefault((ad, name, ur), [0, 0, 0])   # total / 60+ / 65+
        if g == "合计":
            a[0] = pop
        elif g in g60:
            a[1] += pop
            if g in g65:
                a[2] += pop

    rows: list[list] = []
    for (ad, name, ur), (total, p60, p65) in agg.items():
        if not total:
            continue
        rows.append([ad, name, 2010, ur, total, p60, p65,
                     round(p60 / total * 100, 2), round(p65 / total * 100, 2),
                     "六普2010·A0107a/b/c/d"])

    # 2010 全国「城镇」= 城市 + 镇（对应 2020 城镇口径）
    nat = {ur: v for (ad, _n, ur), v in agg.items() if ad == 0}
    if "城市" in nat and "镇" in nat:
        t = nat["城市"][0] + nat["镇"][0]
        p60 = nat["城市"][1] + nat["镇"][1]
        p65 = nat["城市"][2] + nat["镇"][2]
        rows.append([0, "全国", 2010, "城镇", t, p60, p65,
                     round(p60 / t * 100, 2), round(p65 / t * 100, 2),
                     "六普2010·城市+镇合计（对应2020城镇口径）"])

    # 2020 全国城乡（官方比重；分城乡分年龄人口官方未公开可解析，人口明细留空）
    for ur, total, p60, p65 in URBAN_RURAL_2020:
        rows.append([0, "全国", 2020, ur, total, None, None, p60, p65,
                     "七普2020·公报第七号+人普办专访（全国）"])

    write_csv("fact_urban_rural_aging.csv",
              ["region_adcode", "region_name", "year", "urban_rural", "total_pop",
               "pop_60_plus", "pop_65_plus", "pct_60_plus", "pct_65_plus",
               "data_source"], rows)


# ---------------------------------------------------------------- 主流程
def main() -> None:
    print("== 维表 ==")
    build_dims()

    print("== 2020 七普 ==")
    pop20 = parse_gongbao3_region()
    age20 = parse_gongbao5_age()
    print(f"  第三号：{len(pop20)} 省；第五号：{len(age20)} 省")

    print("== 2010 六普 ==")
    a0302 = parse_a0302a()
    a0303 = parse_a0303a()
    print(f"  A0302a：{len(a0302)} 省；A0303a：{len(a0303)} 省")

    # 软校验：抽样打印
    print(f"  抽样 北京2010 A0303a: {a0303.get(110000)}")
    print(f"  抽样 辽宁2020 第五号: {age20.get(210000)}")

    print("== 分年龄性别人口 ==")
    # 全国行由 A0107a 的「合计」行提供（含全部 22 组），不再叠加 A0301a，避免重复主键；
    # urban_rural 维度：合计 / 城市 / 镇 / 乡村（A0107a/b/c/d，仅 2010，支撑 ⑦城乡对比）
    age_rows = parse_a0107()
    write_csv("fact_population_age.csv",
              ["region_adcode", "region_name", "year", "urban_rural", "age_group",
               "gender", "population", "data_source"],
              age_rows)

    print("== 城乡老龄化对比（⑦）==")
    build_urban_rural_aging(age_rows)

    print("== 老龄化指标 ==")
    ind_rows: list[list] = []
    for code, s, _full in PROVINCES:
        # 2010
        d3, d2 = a0303.get(code, {}), a0302.get(code, {})
        if d3:
            ind_rows.append([
                code, s, 2010, d3.get("total"), d3.get("p0_14"), d3.get("p15_59"),
                d2.get("p60"), d3.get("p65"), d3.get("pct0_14"), d2.get("pct15_59"),
                d2.get("pct60"), d3.get("pct65"), d3.get("dep_total"),
                d3.get("dep_child"), d3.get("dep_old"), "六普2010·A0302a/A0303a"])
        # 2020：公报只给 0-14/15-59/60+/65+ 比重，抚养比由官方比重算术推导
        #   15-64 = 15-59 + (60-64) = p15 + (p60 - p65)
        if code in age20:
            p0, p15, p60, p65 = age20[code]
            dt, dc, do = derive_dep(p0, p15, p60, p65)
            ind_rows.append([
                code, s, 2020, pop20.get(code), None, None, None, None,
                p0, p15, p60, p65, dt, dc, do, "七普2020·公报三/五号（抚养比按官方比重推导）"])

    # 全国年度序列（region_adcode=0）：S6 年度公报为主；S6 归档页缺表的年份用 S5 民政公报补齐
    print("== 全国年度序列 ==")
    s6_nat, s5_nat = parse_s6_national(), parse_s5_national()
    print(f"  S6 有 60+/65+ 的年份：{sorted(s6_nat)}")
    print(f"  S5 含 60+/65+ 的年份：{sorted(y for y in s5_nat if s5_nat[y].get('pct60') is not None)}")
    for y in sorted(set(s6_nat) | set(s5_nat)):
        d = s6_nat.get(y) or s5_nat.get(y, {})
        if d.get("pct60") is None or d.get("pct65") is None:
            continue
        src = f"S6·{y}年国民经济和社会发展统计公报" if y in s6_nat \
            else "S5·民政(社会服务)事业发展统计公报"
        ind_rows.append([0, "全国", y, None, None, None, d["pop60"], d["pop65"],
                         None, None, d["pct60"], d["pct65"], None, None, None, src])

    write_csv("fact_aging_indicator.csv",
              ["region_adcode", "region_name", "year", "total_pop", "pop_0_14",
               "pop_15_59", "pop_60_plus", "pop_65_plus", "pct_0_14", "pct_15_59",
               "pct_60_plus", "pct_65_plus", "dep_total", "dep_child", "dep_old",
               "data_source"],
              ind_rows)

    print("== 分省养老机构与床位 ==")
    care_rows = parse_s8()
    write_csv("fact_elderly_care.csv",
              ["region_adcode", "region_name", "period", "year", "quarter",
               "care_institutions", "care_beds", "data_source"],
              care_rows)

    # 派生：2020 每千名老人床位数（七普 60+ 人口 × S8 2020Q4 床位）+ 养老压力指数
    print("== 派生：2020 养老压力 ==")
    beds20 = {r[0]: r[6] for r in care_rows if r[2] == "2020Q4"}
    base: list[list] = []
    for code, s, _full in PROVINCES:
        if code not in age20 or code not in beds20 or not pop20.get(code):
            continue
        p0, p15, p60, p65 = age20[code]
        elderly = round(pop20[code] * p60 / 100.0)
        beds = beds20[code]
        per1000 = round(beds / elderly * 1000, 2) if elderly else None
        _, _, dep_old = derive_dep(p0, p15, p60, p65)
        base.append([code, s, elderly, beds, per1000, p60, p65, dep_old])

    # 养老压力指数（主口径）＝ 熵权-TOPSIS 客观赋权综合评价
    #   指标：老龄化率(+) 、老年抚养比(+) 、每千名老人床位数(−，逆向)
    #   无主观参数；对照口径另存 pressure_robustness.csv（报告「稳健性检验」直接引用）
    mat = [[r[5], r[7], r[4]] for r in base]
    c_main, w = entropy_topsis(mat)

    # 对照1：乘除口径（标化 [0.5,1]）＝压力=标化(老龄化率)×标化(抚养比)÷标化(床位)
    def scaled(vals: list[float]) -> list[float]:
        m = minmax(vals)
        return [0.5 + 0.5 * m[v] for v in vals]

    s_aging = scaled([r[5] for r in base])
    s_dep = scaled([r[7] for r in base])
    s_beds = scaled([r[4] for r in base])
    c_mul = [round(s_aging[i] * s_dep[i] / s_beds[i], 4) for i in range(len(base))]

    # 对照2：等权加权和（min-max [0,1]，床位逆向反向，三项各 1/3）
    z = [[0.0] * 3 for _ in base]
    for j in range(3):
        col = [row[j] for row in mat]
        lo, hi = min(col), max(col)
        for i, val in enumerate(col):
            t = 0.0 if hi == lo else (val - lo) / (hi - lo)
            z[i][j] = t if j < 2 else 1.0 - t
    c_eq = [round((z[i][0] + z[i][1] + z[i][2]) / 3, 4) for i in range(len(base))]

    press: list[list] = []
    for i, r in enumerate(base):
        press.append([r[0], r[1], 2020, r[2], r[3], r[4], r[5], r[6], r[7], c_main[i]])
    write_csv("fact_aging_pressure.csv",
              ["region_adcode", "region_name", "year", "elderly_60_plus",
               "care_beds", "beds_per_1000_elderly", "pct_60_plus", "pct_65_plus",
               "dep_old", "pressure_index"],
              press)

    # 稳健性对照表：三算法得分 + 排名 + 两两 Spearman
    rk_t, rk_m, rk_e = rank_of(c_main), rank_of(c_mul), rank_of(c_eq)
    top3 = "、".join(base[i][1] for i in sorted(range(len(base)), key=lambda i: -c_main[i])[:3])
    print(f"  熵权：老龄化率 {w[0]} / 老年抚养比 {w[1]} / 床位(逆向) {w[2]}；主口径 Top3：{top3}")
    print(f"  稳健性 Spearman：TOPSIS~乘除 {spearman(c_main, c_mul)}；"
          f"TOPSIS~等权 {spearman(c_main, c_eq)}；乘除~等权 {spearman(c_mul, c_eq)}")
    write_csv("pressure_robustness.csv",
              ["region_adcode", "region_name", "index_topsis", "rank_topsis",
               "index_multiply", "rank_multiply", "index_equalweight", "rank_equalweight"],
              [[base[i][0], base[i][1], c_main[i], int(rk_t[i]),
                c_mul[i], int(rk_m[i]), c_eq[i], int(rk_e[i])] for i in range(len(base))])

    print("== 全国养老服务与保障年度指标 ==")
    aging = parse_s5_aging()
    pl_rows: list[list] = []
    for y in sorted(set(s5_nat) | set(aging)):
        d5, ag = s5_nat.get(y, {}), aging.get(y, {})
        if not (d5.get("beds_10k") or ag):
            continue
        pl_rows.append([y, d5.get("beds_10k"), d5.get("inst_10k"), ag.get("life_exp"),
                        ag.get("pension_10k"), ag.get("dep_old"),
                        "S5·民政(社会服务)事业发展统计公报 / 国家老龄事业发展公报"])
    write_csv("fact_pension_lifeexp.csv",
              ["year", "care_beds_10k", "care_institutions_10k", "life_expectancy",
               "pension_insured_10k", "elderly_dep_ratio", "data_source"], pl_rows)
    print("\n完成。输出位于 etl/output/")


if __name__ == "__main__":
    main()