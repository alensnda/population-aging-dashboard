# -*- coding: utf-8 -*-
"""
gen_data_sql.py —— 由 etl/output/*.csv 生成 db/data.sql（MySQL 导入脚本）

生成内容：USE aging_dashboard; + 各表批量 INSERT。
NULL 处理：空单元格 → NULL；字符串做引号/反斜杠转义。

运行：python db/gen_data_sql.py    （在项目根 population-aging-dashboard/ 下执行）
"""
from __future__ import annotations

import csv
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent      # population-aging-dashboard/
CSV_DIR = ROOT / "etl" / "output"
OUT = Path(__file__).resolve().parent / "data.sql"

# (csv 文件, 表名, [(CSV 列名, SQL 列名, 类型)])
# 类型：int / num / str
SPECS: list[tuple[str, str, list[tuple[str, str, str]]]] = [
    ("dim_region.csv", "dim_region", [
        ("adcode", "adcode", "int"),
        ("short_name", "short_name", "str"),
        ("full_name", "full_name", "str"),
    ]),
    ("dim_age_group.csv", "dim_age_group", [
        ("age_code", "age_code", "str"),
        ("age_label", "age_label", "str"),
        ("age_lower", "age_lower", "int"),
        ("age_upper", "age_upper", "int"),
    ]),
    ("fact_population_age.csv", "fact_population_age", [
        ("region_adcode", "region_adcode", "int"),
        ("region_name", "region_name", "str"),
        ("year", "year", "int"),
        ("urban_rural", "urban_rural", "str"),
        ("age_group", "age_group", "str"),
        ("gender", "gender", "str"),
        ("population", "population", "int"),
        ("data_source", "data_source", "str"),
    ]),
    ("fact_aging_indicator.csv", "fact_aging_indicator", [
        ("region_adcode", "region_adcode", "int"),
        ("region_name", "region_name", "str"),
        ("year", "year", "int"),
        ("total_pop", "total_pop", "int"),
        ("pop_0_14", "pop_0_14", "int"),
        ("pop_15_59", "pop_15_59", "int"),
        ("pop_60_plus", "pop_60_plus", "int"),
        ("pop_65_plus", "pop_65_plus", "int"),
        ("pct_0_14", "pct_0_14", "num"),
        ("pct_15_59", "pct_15_59", "num"),
        ("pct_60_plus", "pct_60_plus", "num"),
        ("pct_65_plus", "pct_65_plus", "num"),
        ("dep_total", "dep_total", "num"),
        ("dep_child", "dep_child", "num"),
        ("dep_old", "dep_old", "num"),
        ("data_source", "data_source", "str"),
    ]),
    ("fact_elderly_care.csv", "fact_elderly_care", [
        ("region_adcode", "region_adcode", "int"),
        ("region_name", "region_name", "str"),
        ("period", "period", "str"),
        ("year", "year", "int"),
        ("quarter", "quarter", "int"),
        ("care_institutions", "care_institutions", "int"),
        ("care_beds", "care_beds", "int"),
        ("data_source", "data_source", "str"),
    ]),
    ("fact_aging_pressure.csv", "fact_aging_pressure", [
        ("region_adcode", "region_adcode", "int"),
        ("region_name", "region_name", "str"),
        ("year", "year", "int"),
        ("elderly_60_plus", "elderly_60_plus", "int"),
        ("care_beds", "care_beds", "int"),
        ("beds_per_1000_elderly", "beds_per_1000_elderly", "num"),
        ("pct_60_plus", "pct_60_plus", "num"),
        ("pct_65_plus", "pct_65_plus", "num"),
        ("dep_old", "dep_old", "num"),
        ("pressure_index", "pressure_index", "num"),
    ]),
    ("fact_urban_rural_aging.csv", "fact_urban_rural_aging", [
        ("region_adcode", "region_adcode", "int"),
        ("region_name", "region_name", "str"),
        ("year", "year", "int"),
        ("urban_rural", "urban_rural", "str"),
        ("total_pop", "total_pop", "int"),
        ("pop_60_plus", "pop_60_plus", "int"),
        ("pop_65_plus", "pop_65_plus", "int"),
        ("pct_60_plus", "pct_60_plus", "num"),
        ("pct_65_plus", "pct_65_plus", "num"),
        ("data_source", "data_source", "str"),
    ]),
    ("fact_pension_lifeexp.csv", "fact_pension_lifeexp", [
        ("year", "year", "int"),
        ("care_beds_10k", "care_beds_10k", "num"),
        ("care_institutions_10k", "care_institutions_10k", "num"),
        ("life_expectancy", "life_expectancy", "num"),
        ("pension_insured_10k", "pension_insured_10k", "num"),
        ("elderly_dep_ratio", "elderly_dep_ratio", "num"),
        ("data_source", "data_source", "str"),
    ]),
]

BATCH = 500


def lit(raw: str, kind: str) -> str:
    v = (raw or "").strip()
    if v == "":
        return "NULL"
    if kind == "int":
        return str(int(float(v)))
    if kind == "num":
        return repr(float(v))
    return "'" + v.replace("\\", "\\\\").replace("'", "\\'") + "'"


def main() -> None:
    parts: list[str] = [
        "-- ============================================================================",
        "-- 全国人口老龄化时空演变与养老压力分析 —— 数据导入脚本（自动生成，勿手改）",
        "-- 由 db/gen_data_sql.py 依据 etl/output/*.csv 生成",
        "-- 前置：先执行 db/schema.sql 建库建表",
        "-- 用法：mysql -u root -p < data.sql",
        "-- ============================================================================",
        "",
        "SET NAMES utf8mb4;",
        "USE aging_dashboard;",
        "",
    ]
    total = 0
    for csv_name, table, cols in SPECS:
        with (CSV_DIR / csv_name).open(encoding="utf-8-sig") as f:
            rows = list(csv.DictReader(f))
        sql_cols = [c[1] for c in cols]
        col_list = ", ".join(f"`{c}`" for c in sql_cols)
        n = 0
        for i in range(0, len(rows), BATCH):
            chunk = rows[i:i + BATCH]
            values = ",\n".join(
                "(" + ", ".join(lit(r.get(c[0], ""), c[2]) for c in cols) + ")"
                for r in chunk
            )
            parts.append(f"INSERT INTO `{table}` ({col_list}) VALUES\n{values};\n")
            n += len(chunk)
        parts.append(f"-- {table}: {n} 行\n")
        total += n
        print(f"  [{table}] {n} 行")
    OUT.write_text("\n".join(parts), encoding="utf-8")
    print(f"\n合计 {total} 行 → {OUT}")


if __name__ == "__main__":
    main()