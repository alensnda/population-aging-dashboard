import request from './request'

/** 大屏 KPI 概览（最新年份全国） */
export function getOverview() {
  return request.get('/dashboard/overview')
}

/** 全国老龄化趋势序列 2008—2025 */
export function getTrend() {
  return request.get('/aging/trend')
}

/** 分省老龄化排行（按 60+ 占比） */
export function getRank(params = { year: 2020, order: 'desc', limit: 10 }) {
  return request.get('/aging/rank', { params })
}

/** 人口金字塔（region=0 全国，2010 六普） */
export function getPyramid(params = { region: 0, year: 2010 }) {
  return request.get('/aging/pyramid', { params })
}

/** 分省地图数据 */
export function getMap(year = 2020) {
  return request.get('/aging/map', { params: { year } })
}

/** 养老供需散点（2020） */
export function getSupplyDemand(year = 2020) {
  return request.get('/aging/supply-demand', { params: { year } })
}

/** 城乡老龄化对比（全国 2010↔2020 + 2010 分省明细） */
export function getUrbanRural() {
  return request.get('/aging/urban-rural')
}

/** 养老压力指数排行 */
export function getPressureRank(params = { year: 2020, limit: 10 }) {
  return request.get('/aging/pressure-rank', { params })
}