# -*- coding: utf-8 -*-
"""
04_validate.py —— 用官方公布值交叉校验 etl/output/ 的清洗结果

校验点（全部来自官方公报原文，不引入任何外部假设）：
  1. 2020 省级人口合计 ≈ 七普公报（第二/三号）大陆 31 省合计 1,411,778,724（不含现役军人）
  2. 2020 全国 60+/65+ 比重（省级加权）≈ 公报第五号 18.70% / 13.50%
  3. 2020 极值：辽宁 60+ 25.72%（最高）、西藏 8.52%（最低）、广东 65+ 8.58%
  4. 2010 北京/全国人口数与本表一致
  5. S8 每期「分省合计」≈ 同表「全国合计」行（含部本级，允许 ≤1% 误差）
  6. 派生指标：每千名老人床位数落在合理区间
  7. 全国年度序列（S6 主 / S5 补）关键年份与官方公报逐项吻合
  8. 全国序列 2011—2025 无缺失年份
  9. 各表联合主键唯一性（无重复行）
  10. 城乡维度：城市+镇+乡村 = 合计（2010 六普 A0107a/b/c/d）
  11. 抚养比推导自校：用 2010 官方比重还原官方公布的抚养比（A0302a/A0303a）
  12. 养老压力指数（熵权-TOPSIS）取值落在 [0,1] 且 n=31
  13. 城乡老龄化表：2010 全国城镇=城市+镇；2020 全国城乡官方值就位
  14. 压力指数稳健性：三算法（TOPSIS/乘除/等权）排名 Spearman ≥ 0.85 且 Top3 一致

运行：python 04_validate.py
"""
from __future__ import annotations

import csv
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from common import OUT_DIR, RAW_DIR, decode_html, normalize_province, to_int  # noqa: E402
from bs4 import BeautifulSoup  # noqa: E402

PASS, FAIL = "PASS", "FAIL"
lines: list[str] = []


def load(fn: str) -> list[dict]:
    with (OUT_DIR / fn).open(encoding="utf-8-sig") as f:
        return list(csv.DictReader(f))


def check(name: str, got, exp, tol: float, unit: str = "") -> None:
    ok = got is not None and exp is not None and abs(got - exp) <= tol
    tag = PASS if ok else FAIL
    lines.append(f"[{tag}] {name}: 计算值={got}{unit} 官方值={exp}{unit} 容差={tol}")
    print(lines[-1])


def main() -> None:
    ind = load("fact_aging_indicator.csv")
    press = load("fact_aging_pressure.csv")

    total20 = {int(r["region_adcode"]): int(r["total_pop"]) for r in ind
               if r["year"] == "2020" and r["total_pop"]}
    pct20 = {int(r["region_adcode"]): (float(r["pct_60_plus"]), float(r["pct_65_plus"]))
             for r in ind if r["year"] == "2020" and r["pct_60_plus"]}

    # 1. 省级人口合计
    s = sum(total20.values())
    check("1. 2020 省级人口合计", s, 1411778724, 1411778724 * 0.01)

    # 2. 全国 60+/65+ 加权比重
    w60 = sum(total20[c] * pct20[c][0] for c in total20) / s
    w65 = sum(total20[c] * pct20[c][1] for c in total20) / s
    check("2. 2020 全国 60+ 加权比重", round(w60, 2), 18.70, 0.05, "%")
    check("2. 2020 全国 65+ 加权比重", round(w65, 2), 13.50, 0.05, "%")

    # 3. 极值
    check("3. 辽宁 2020 60+", pct20[210000][0], 25.72, 0.01, "%")
    check("3. 西藏 2020 60+", pct20[540000][0], 8.52, 0.01, "%")
    check("3. 广东 2020 65+", pct20[440000][1], 8.58, 0.01, "%")

    # 4. 2010 抽样
    y2010 = {int(r["region_adcode"]): r for r in ind
             if r["year"] == "2010" and r["region_adcode"] != "0"}
    check("4. 北京 2010 总人口", int(y2010[110000]["total_pop"]), 19612368, 0)
    # 全国 2010 六普总人口（31省加总）
    s2010 = sum(int(r["total_pop"]) for r in y2010.values())
    check("4. 2010 省级人口合计", s2010, 1332810869, 1332810869 * 0.01)

    # 5. S8 分省合计 vs 全国合计
    for period in ["2018Q4", "2019Q1", "2019Q2", "2019Q3", "2020Q4",
                   "2021Q1", "2021Q2", "2021Q3", "2021Q4", "2022Q1"]:
        rel = f"mca/s8_{period}.html"
        p = RAW_DIR / rel
        if not p.exists():
            continue
        soup = BeautifulSoup(decode_html(p.read_bytes()), "lxml")
        nat = None
        for tr in soup.find_all("tr"):
            cells = [c.get_text(" ", strip=True) for c in tr.find_all(["td", "th"])]
            idx = next((i for i, c in enumerate(cells) if c.strip()), None)
            if idx is None:
                continue
            if cells[idx].replace("\u3000", "").replace(" ", "") == "全国合计":
                vals = cells[idx + 1:]
                nat = (to_int(vals[1]), to_int(vals[6]))
                break
        prov_beds = sum(int(r["care_beds"]) for r in
                        load("fact_elderly_care.csv")
                        if r["period"] == period and r["care_beds"])
        if nat and nat[1]:
            check(f"5. {period} 分省床位合计 vs 全国合计",
                  prov_beds, nat[1], nat[1] * 0.01)

    # 6. 派生指标区间（口径：注册登记养老机构床位数 / 60+ 人口，不含社区养老床位，故低于民政部口径）
    vals = [float(r["beds_per_1000_elderly"]) for r in press if r["beds_per_1000_elderly"]]
    lo, hi = min(vals), max(vals)
    ok = 3 <= lo and hi <= 45
    lines.append(f"[{PASS if ok else FAIL}] 6. 每千名老人机构床位区间: {lo}—{hi} 张（合理 3—45）")
    print(lines[-1])

    # 7. 全国年度序列（fact_aging_indicator 中 region_adcode=0，S6 主 / S5 补）
    nat_rows = {int(r["year"]): r for r in ind if r["region_adcode"] == "0"}
    expect = {
        2025: (32338, 23.0, 22365, 15.9),
        2020: (26402, 18.7, 19064, 13.5),
        2011: (18499, 13.7, 12288, 9.1),
        2010: (17765, 13.26, 11883, 8.9),
    }
    for yr, (p60, r60, p65, r65) in expect.items():
        row = nat_rows.get(yr)
        if row is None:
            lines.append(f"[{FAIL}] 7. 全国 {yr} 序列缺失")
            print(lines[-1])
            continue
        check(f"7. 全国 {yr} 60+ 人口", int(row["pop_60_plus"]) / 10000, p60, 0.5, "万人")
        check(f"7. 全国 {yr} 60+ 比重", float(row["pct_60_plus"]), r60, 0.01, "%")
        check(f"7. 全国 {yr} 65+ 人口", int(row["pop_65_plus"]) / 10000, p65, 0.5, "万人")
        check(f"7. 全国 {yr} 65+ 比重", float(row["pct_65_plus"]), r65, 0.01, "%")

    # 8. 序列连续性：2011—2025 每年应有且仅有一行
    missing = [y for y in range(2011, 2026) if y not in nat_rows]
    ok = not missing
    lines.append(f"[{PASS if ok else FAIL}] 8. 全国序列连续性 2011—2025: 缺失年份={missing if missing else '无'}")
    print(lines[-1])

    # 9. 事实/维表联合主键唯一性（防重复行导致导入冲突）
    def dup_rows(fn: str, key_cols: list[str]) -> int:
        seen, d = set(), 0
        for r in load(fn):
            k = tuple(r[c] for c in key_cols)
            if k in seen:
                d += 1
            seen.add(k)
        return d

    for fn, cols in [
        ("dim_region.csv", ["adcode"]),
        ("dim_age_group.csv", ["age_code"]),
        ("fact_population_age.csv", ["region_adcode", "year", "urban_rural", "age_group", "gender"]),
        ("fact_urban_rural_aging.csv", ["region_adcode", "year", "urban_rural"]),
        ("fact_aging_indicator.csv", ["region_adcode", "year"]),
        ("fact_elderly_care.csv", ["region_adcode", "period"]),
        ("fact_aging_pressure.csv", ["region_adcode", "year"]),
        ("fact_pension_lifeexp.csv", ["year"]),
    ]:
        d = dup_rows(fn, cols)
        lines.append(f"[{PASS if d == 0 else FAIL}] 9. {fn} 联合主键唯一性: 重复 {d} 行")
        print(lines[-1])

    # 10. 城乡维度：城市+镇+乡村 = 合计（2010 六普 A0107a/b/c/d）
    pop_tot = {}
    for r in load("fact_population_age.csv"):
        if r["gender"] == "合计" and r["age_group"] == "合计":
            pop_tot[(r["region_adcode"], r["urban_rural"])] = int(r["population"])
    regions = sorted({k[0] for k in pop_tot})
    bad = [ad for ad in regions
           if pop_tot.get((ad, "合计"))
           and abs(sum(pop_tot.get((ad, u), 0) for u in ("城市", "镇", "乡村"))
                   - pop_tot[(ad, "合计")]) > pop_tot[(ad, "合计")] * 0.001]
    lines.append(f"[{PASS if not bad else FAIL}] 10. 城乡合计校验（城市+镇+乡村=合计，{len(regions)} 地区）: 不符={bad if bad else '无'}")
    print(lines[-1])
    check("10. 全国 2010 城市+镇+乡村",
          sum(pop_tot.get(("0", u), 0) for u in ("城市", "镇", "乡村")),
          pop_tot.get(("0", "合计")), 0)

    # 11. 抚养比推导自校：用 2010 官方比重推导，应还原官方公布的抚养比（A0302a/A0303a）
    hit = tot = 0
    for r in ind:
        if r["year"] != "2010" or r["region_adcode"] == "0":
            continue
        p0, p15 = float(r["pct_0_14"]), float(r["pct_15_59"])
        p60, p65 = float(r["pct_60_plus"]), float(r["pct_65_plus"])
        labor = p15 + p60 - p65                      # 15-64 岁比重
        do, dc = round(p65 / labor * 100, 2), round(p0 / labor * 100, 2)
        tot += 1
        if abs(do - float(r["dep_old"])) <= 0.05 and abs(dc - float(r["dep_child"])) <= 0.05:
            hit += 1
    lines.append(f"[{PASS if hit == tot else FAIL}] 11. 抚养比推导自校（2010 官方比重还原官方值）: {hit}/{tot} 吻合")
    print(lines[-1])

    # 12. 养老压力指数（主口径：熵权-TOPSIS）取值范围 [0,1]
    idx = [float(r["pressure_index"]) for r in press if r["pressure_index"]]
    ok = len(idx) == 31 and all(0 <= v <= 1 for v in idx)
    top = max(press, key=lambda r: float(r["pressure_index"]))
    lines.append(f"[{PASS if ok else FAIL}] 12. 养老压力指数（熵权-TOPSIS）: n={len(idx)} 区间={min(idx):.3f}—{max(idx):.3f} 最高={top['region_name']}")
    print(lines[-1])

    # 13. 城乡老龄化表：2010 全国「城镇=城市+镇」自洽；2020 全国城乡官方值就位
    ur = {(r["year"], r["region_adcode"], r["urban_rural"]): r
          for r in load("fact_urban_rural_aging.csv")}
    need = [("2020", "0", "城镇"), ("2020", "0", "乡村"),
            ("2010", "0", "城市"), ("2010", "0", "镇"), ("2010", "0", "乡村"),
            ("2010", "0", "城镇")]
    ok13 = all(k in ur for k in need)
    if ok13:
        c, z, t = (ur[("2010", "0", "城市")], ur[("2010", "0", "镇")],
                   ur[("2010", "0", "城镇")])
        ok13 = abs(int(c["pop_60_plus"]) + int(z["pop_60_plus"]) - int(t["pop_60_plus"])) == 0
    lines.append(f"[{PASS if ok13 else FAIL}] 13. 城乡老龄化表：2010 全国城镇=城市+镇 且 2020 城乡官方值就位")
    print(lines[-1])

    # 14. 压力指数稳健性：三算法排名一致性（Spearman，由排名列做 Pearson 等价于秩相关）
    def pearson(a: list[float], b: list[float]) -> float:
        n = len(a)
        ma, mb = sum(a) / n, sum(b) / n
        num = sum((x - ma) * (y - mb) for x, y in zip(a, b))
        da = sum((x - ma) ** 2 for x in a) ** 0.5
        db = sum((y - mb) ** 2 for y in b) ** 0.5
        return num / (da * db) if da and db else 0.0

    rob = load("pressure_robustness.csv")
    rk = {k: [float(r[k]) for r in rob]
          for k in ("rank_topsis", "rank_multiply", "rank_equalweight")}
    rho_tm = pearson(rk["rank_topsis"], rk["rank_multiply"])
    rho_te = pearson(rk["rank_topsis"], rk["rank_equalweight"])
    rho_me = pearson(rk["rank_multiply"], rk["rank_equalweight"])
    top3 = {k: {r["region_name"] for r in sorted(rob, key=lambda x: float(x[k]))[:3]}
            for k in rk}
    same3 = top3["rank_topsis"] == top3["rank_multiply"] == top3["rank_equalweight"]
    ok14 = min(rho_tm, rho_te, rho_me) >= 0.85 and same3
    lines.append(f"[{PASS if ok14 else FAIL}] 14. 压力指数稳健性: Spearman "
                 f"TOPSIS~乘除={rho_tm:.3f} TOPSIS~等权={rho_te:.3f} 乘除~等权={rho_me:.3f}; "
                 f"Top3 一致={'是' if same3 else '否'}")
    print(lines[-1])

    npass = sum(1 for ln in lines if ln.startswith(f"[{PASS}]"))
    nfail = sum(1 for ln in lines if ln.startswith(f"[{FAIL}]"))
    summary = f"\n合计：{npass} 通过 / {nfail} 失败 / 共 {len(lines)} 项"
    print(summary)
    lines.append(summary)
    (OUT_DIR / "validation_report.txt").write_text("\n".join(lines), encoding="utf-8")
    print("报告已写入 etl/output/validation_report.txt")


if __name__ == "__main__":
    main()