/**
 * ECharts 通用主题常量：深色科技蓝配色、坐标轴与 tooltip 统一样式
 */
export const COLOR = {
  primary: '#5dc2fe',
  cyan: '#00e4ff',
  green: '#00e4a0',
  yellow: '#ffc632',
  orange: '#ff9f43',
  red: '#ff6b6b',
  purple: '#a88bff',
  pink: '#e070a8',
  text: '#d4e5ff',
  textDim: 'rgba(212, 229, 255, 0.6)',
  axisLine: 'rgba(93, 194, 254, 0.3)',
  splitLine: 'rgba(93, 194, 254, 0.12)'
}

/** tooltip 通用样式 */
export const tooltipCommon = {
  backgroundColor: 'rgba(8, 24, 48, 0.92)',
  borderColor: 'rgba(93, 194, 254, 0.45)',
  borderWidth: 1,
  textStyle: { color: COLOR.text, fontSize: 12 },
  extraCssText: 'box-shadow: 0 0 14px rgba(93, 194, 254, 0.35); border-radius: 4px;'
}

/** 类目轴通用样式 */
export const categoryAxisCommon = {
  axisLine: { lineStyle: { color: COLOR.axisLine } },
  axisTick: { show: false },
  axisLabel: { color: COLOR.textDim, fontSize: 11 },
  splitLine: { show: false }
}

/** 数值轴通用样式 */
export const valueAxisCommon = {
  axisLine: { show: false },
  axisTick: { show: false },
  axisLabel: { color: COLOR.textDim, fontSize: 11 },
  splitLine: { lineStyle: { color: COLOR.splitLine, type: 'dashed' } }
}

/** 图例通用样式（小圆点、右上角横排） */
export const legendCommon = {
  top: 2,
  right: 6,
  itemWidth: 10,
  itemHeight: 6,
  itemGap: 12,
  textStyle: { color: COLOR.textDim, fontSize: 11 }
}