# -*- coding: utf-8 -*-
"""
05_parse_5rp.py —— 解析第五次全国人口普查（2000）表 1-7，追加 2000 年分省指标

数据源：国家统计局《中国2000年人口普查资料》表 1-7「省、自治区、直辖市分性别、年龄的人口」
        https://www.stats.gov.cn/sj/pcsj/rkpc/5rp/html/t0107.htm
        本地文件 raw/rkpc5/t0107.htm（GB2312 编码；五岁组 + 分性别）
交叉校验：《中国统计年鉴 2001》表 4-6「各地区年龄结构」（五普分省 65+ 占比）
        https://www.stats.gov.cn/sj/ndsj/2001c/d0406c.htm

产出：向 etl/output/fact_aging_indicator.csv 追加 year=2000 的 31 省行（幂等：先删旧 2000 行）
      仅追加分省行（不含 adcode=0 全国行），避免影响趋势等全国口径接口

运行：python etl/05_parse_5rp.py
"""
from __future__ import annotations

import csv
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent          # population-aging-dashboard/
RAW = ROOT / "etl" / "raw" / "rkpc5" / "t0107.htm"
OUT_CSV = ROOT / "etl" / "output" / "fact_aging_indicator.csv"

# 交叉校验基线：《中国统计年鉴 2001》表 4-6（五普，分省 65 岁及以上占比 %）
EXPECTED_PCT65 = {
    "北京": 8.36, "天津": 8.33, "河北": 6.86, "山西": 6.20, "内蒙古": 5.35,
    "辽宁": 7.83, "吉林": 5.85, "黑龙江": 5.42, "上海": 11.53, "江苏": 8.76,
    "浙江": 8.84, "安徽": 7.45, "福建": 6.54, "江西": 6.11, "山东": 8.03,
    "河南": 6.96, "湖北": 6.31, "湖南": 7.29, "广东": 6.05, "广西": 7.12,
    "海南": 6.58, "重庆": 7.90, "四川": 7.45, "贵州": 5.79, "云南": 6.00,
    "西藏": 4.50, "陕西": 5.93, "甘肃": 5.00, "青海": 4.33, "宁夏": 4.47,
    "新疆": 4.53,
}

DATA_SOURCE = "五普2000·表1-7（分性别年龄人口；抚养比按15-64口径推导）"


def norm(s: str) -> str:
    """去除空白（含全角空格），便于匹配地区名"""
    return re.sub(r"\s+", "", s).replace("\u3000", "")


def td_texts(tr_html: str) -> list[str]:
    cells = re.findall(r"<t[dh][^>]*>(.*?)</t[dh]>", tr_html, re.S | re.I)
    return [norm(re.sub(r"<[^>]+>", "", c).replace("&nbsp;", "")) for c in cells]


def main() -> None:
    text = RAW.read_bytes().decode("gb2312")
    trs = re.findall(r"<tr[^>]*>(.*?)</tr>", text, re.S | re.I)

    # 1. 表头行：定位含「60-64」的行，得到「合计 + 22 个年龄组」标签
    header = None
    for tr in trs:
        cells = td_texts(tr)
        if any("60-64" in c for c in cells):
            header = cells
            break
    assert header is not None, "未找到表头行"
    labels = [c for c in header[1:] if c]        # 23 个：合计 + 22 年龄组
    assert len(labels) == 23, f"年龄列数异常: {labels}"
    age_labels = labels[1:]
    age_lb = [int(re.search(r"\d+", l).group()) if re.search(r"\d+", l) else None for l in age_labels]
    print(f"年龄组（{len(age_labels)} 组）: {age_labels}")

    # 2. 省份映射（t0107 中地区名为全称，如「北京市」；统一映射到 adcode + 简称）
    with (ROOT / "etl" / "output" / "dim_region.csv").open(encoding="utf-8-sig") as f:
        name2info: dict[str, tuple[int, str]] = {}
        for r in csv.DictReader(f):
            info = (int(r["adcode"]), r["short_name"])
            name2info[r["short_name"]] = info
            name2info[r["full_name"]] = info

    # 3. 解析数据行（70 列：地区 + 总人口×3 + 22 组×3）
    def sum_lb(lo: int, hi: int, totals: list[int]) -> int:
        return sum(v for lb, v in zip(age_lb, totals) if lb is not None and lo <= lb < hi)

    new_rows: list[dict] = []
    national = None
    for tr in trs:
        cells = td_texts(tr)
        if len(cells) != 70 or not cells[0]:
            continue
        name = cells[0]
        total = int(cells[1])
        totals = [int(cells[4 + 3 * i]) for i in range(22)]     # 每年龄组「小计」
        # 自洽校验：各年龄组小计加总应等于「合计」（允许极少量年龄不详人口）
        gap = abs(sum(totals) - total) / total
        if gap > 0.0005:
            print(f"  [警告] {name} 年龄组合计与总人口差异 {gap:.4%}")
        pop_0_14 = sum_lb(0, 15, totals)
        pop_15_59 = sum_lb(15, 60, totals)
        pop_15_64 = sum_lb(15, 65, totals)
        pop_60 = sum_lb(60, 200, totals)
        pop_65 = sum_lb(65, 200, totals)

        pct = lambda v: round(v / total * 100, 2)               # noqa: E731
        dep_child = round(pop_0_14 / pop_15_64 * 100, 2)
        dep_old = round(pop_65 / pop_15_64 * 100, 2)
        dep_total = round((pop_0_14 + pop_65) / pop_15_64 * 100, 2)

        row = {
            "total_pop": total,
            "pop_0_14": pop_0_14,
            "pop_15_59": "",
            "pop_60_plus": pop_60,
            "pop_65_plus": pop_65,
            "pct_0_14": pct(pop_0_14),
            "pct_15_59": pct(pop_15_59),
            "pct_60_plus": pct(pop_60),
            "pct_65_plus": pct(pop_65),
            "dep_total": dep_total,
            "dep_child": dep_child,
            "dep_old": dep_old,
        }

        if name == "合计":
            national = row
            print(f"全国行校验：总人口={total:,} | 60+={pct(pop_60)}% | 65+={pct(pop_65)}%"
                  f"（公报 65+ 为 6.96%，口径差异：表内不含现役军人）")
            continue
        info = name2info.get(name)
        if info is None:
            print(f"  [跳过] 未匹配地区：{name}")
            continue
        adcode, short = info
        new_rows.append({
            "region_adcode": adcode,
            "region_name": short,
            "year": 2000,
            **row,
            "data_source": DATA_SOURCE,
        })

    assert len(new_rows) == 31, f"分省行数异常：{len(new_rows)}"
    assert national is not None, "未找到全国合计行"

    # 4. 交叉校验（说明：t0107 为普查「完整汇总」，年鉴表 4-6 为「快速汇总」，
#    两者存在 0.1~0.2pp 的正常阶段差异，故容差取 0.25pp；全国 60+ 与官方引用值 10.46% 强校验）
    national_60 = round(national["pop_60_plus"] / national["total_pop"] * 100, 2)
    print(f"\n全国 60+ 占比 = {national_60}%（官方五普引用值 10.46%，强校验）")
    assert abs(national_60 - 10.46) <= 0.02, "全国 60+ 占比校验失败"

    print("65+ 占比交叉校验（本表计算 vs 年鉴表4-6，容差 0.25pp）：")
    max_diff = 0.0
    for r in new_rows:
        exp = EXPECTED_PCT65[r["region_name"]]
        diff = abs(r["pct_65_plus"] - exp)
        max_diff = max(max_diff, diff)
        if diff > 0.1:      # 只打印偏差较大的省份
            print(f"  {r['region_name']}: {r['pct_65_plus']} vs {exp} | diff={diff:.2f}")
    print(f"  最大偏差 = {max_diff:.2f} pp（容差 0.25）")
    assert max_diff <= 0.25, "65+ 校验失败：偏差超容差"

    # 5. 写回 CSV（幂等：先删除旧 year=2000 行，追加新行，保持原列顺序）
    with OUT_CSV.open(encoding="utf-8-sig", newline="") as f:
        reader = csv.DictReader(f)
        fields = reader.fieldnames
        rows = [r for r in reader if str(r.get("year")) != "2000"]
    rows.extend(new_rows)
    with OUT_CSV.open("w", encoding="utf-8-sig", newline="") as f:
        w = csv.DictWriter(f, fieldnames=fields)
        w.writeheader()
        w.writerows(rows)

    print(f"\n已写入 {len(new_rows)} 行 2000 年分省数据 → {OUT_CSV}")
    print(f"（示例）北京 2000：60+={new_rows[0]['pct_60_plus']}% | 65+={new_rows[0]['pct_65_plus']}%"
          f" | 总抚养比={new_rows[0]['dep_total']}%")


if __name__ == "__main__":
    main()