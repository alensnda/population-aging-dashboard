/** 数值格式化工具（人口 → 亿/万，空值统一显示 —） */

/** 人口数 → 亿（保留 digits 位小数） */
export function toYi(v, digits = 2) {
  return v == null ? '—' : (v / 1e8).toFixed(digits)
}

/** 人口数 → 万（保留 digits 位小数） */
export function toWan(v, digits = 1) {
  return v == null ? '—' : (v / 1e4).toFixed(digits)
}

/** 空值显示 —（数值原样返回） */
export function orDash(v) {
  return v == null ? '—' : v
}