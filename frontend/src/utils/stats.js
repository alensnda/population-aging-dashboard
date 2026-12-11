/** 统计分析工具：分位数 / 箱线五数概括 / Pearson 相关系数（供第二屏箱线图与热力图使用） */

/** 线性插值分位数（与 numpy 默认 linear 方法一致） */
export function quantile(sorted, q) {
  const n = sorted.length
  if (n === 0) return null
  if (n === 1) return sorted[0]
  const pos = (n - 1) * q
  const base = Math.floor(pos)
  const rest = pos - base
  return base + 1 < n ? sorted[base] + rest * (sorted[base + 1] - sorted[base]) : sorted[base]
}

/**
 * 箱线五数概括 + 1.5×IQR 离群点
 * @param {number[]} values
 * @returns {{ min, q1, median, q3, max, outliers: number[] } | null}
 */
export function boxStats(values) {
  const arr = (values || []).filter((v) => v != null).map(Number).sort((a, b) => a - b)
  if (!arr.length) return null
  const q1 = quantile(arr, 0.25)
  const median = quantile(arr, 0.5)
  const q3 = quantile(arr, 0.75)
  const iqr = q3 - q1
  const low = q1 - 1.5 * iqr
  const high = q3 + 1.5 * iqr
  const inliers = arr.filter((v) => v >= low && v <= high)
  return {
    min: inliers[0] ?? arr[0],
    max: inliers[inliers.length - 1] ?? arr[arr.length - 1],
    q1,
    median,
    q3,
    outliers: arr.filter((v) => v < low || v > high)
  }
}

/** Pearson 相关系数 */
export function pearson(xs, ys) {
  const n = Math.min(xs.length, ys.length)
  if (n < 2) return null
  let sx = 0, sy = 0, sxy = 0, sxx = 0, syy = 0
  for (let i = 0; i < n; i++) {
    sx += xs[i]
    sy += ys[i]
    sxy += xs[i] * ys[i]
    sxx += xs[i] * xs[i]
    syy += ys[i] * ys[i]
  }
  const num = n * sxy - sx * sy
  const den = Math.sqrt((n * sxx - sx * sx) * (n * syy - sy * sy))
  return den === 0 ? 0 : num / den
}

/** 算术平均（忽略空值） */
export function mean(values) {
  const arr = (values || []).filter((v) => v != null).map(Number)
  return arr.length ? arr.reduce((s, v) => s + v, 0) / arr.length : null
}