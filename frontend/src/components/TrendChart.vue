<template>
  <div class="chart-fill" ref="el"></div>
</template>

<script setup>
import { computed, ref } from 'vue'
import { useEcharts } from '@/hooks/useEcharts'
import { COLOR, categoryAxisCommon, legendCommon, tooltipCommon, valueAxisCommon } from '@/charts/theme'

const props = defineProps({
  /** /aging/trend 返回的序列数组 */
  data: { type: Array, default: () => [] }
})

const el = ref(null)

const option = computed(() => {
  const rows = props.data || []
  if (!rows.length) return null

  const years = rows.map((r) => String(r.year))
  const pop60 = rows.map((r) => (r.pop60Plus == null ? null : Number((r.pop60Plus / 1e8).toFixed(2))))
  const pop65 = rows.map((r) => (r.pop65Plus == null ? null : Number((r.pop65Plus / 1e8).toFixed(2))))
  const pct60 = rows.map((r) => r.pct60Plus)

  return {
    tooltip: {
      trigger: 'axis',
      ...tooltipCommon,
      formatter: (params) => {
        const row = rows[params[0].dataIndex]
        const lines = params.map((p) => `${p.marker} ${p.seriesName}：<b>${p.value}</b>`)
        return `<div style="font-weight:600;margin-bottom:4px">${row.year} 年（全国）</div>${lines.join('<br/>')}`
      }
    },
    legend: {
      ...legendCommon,
      itemGap: 8,
      textStyle: { color: COLOR.textDim, fontSize: 10 },
      data: ['60+人口(亿)', '65+人口(亿)', '60+占比(%)']
    },
    grid: { left: 46, right: 48, top: 34, bottom: 22 },
    xAxis: {
      type: 'category',
      data: years,
      boundaryGap: false,
      ...categoryAxisCommon,
      axisLabel: { color: COLOR.textDim, fontSize: 10, interval: 2 }
    },
    yAxis: [
      {
        type: 'value',
        name: '亿人',
        nameTextStyle: { color: COLOR.textDim, fontSize: 10 },
        ...valueAxisCommon
      },
      {
        type: 'value',
        name: '%',
        nameTextStyle: { color: COLOR.textDim, fontSize: 10 },
        ...valueAxisCommon,
        splitLine: { show: false }
      }
    ],
    series: [
      {
        name: '60+人口(亿)',
        type: 'line',
        smooth: true,
        symbol: 'none',
        data: pop60,
        lineStyle: { color: COLOR.primary, width: 2 },
        itemStyle: { color: COLOR.primary },
        areaStyle: {
          color: {
            type: 'linear', x: 0, y: 0, x2: 0, y2: 1,
            colorStops: [
              { offset: 0, color: 'rgba(93,194,254,0.42)' },
              { offset: 1, color: 'rgba(93,194,254,0.02)' }
            ]
          }
        }
      },
      {
        name: '65+人口(亿)',
        type: 'line',
        smooth: true,
        symbol: 'none',
        data: pop65,
        lineStyle: { color: COLOR.green, width: 2 },
        itemStyle: { color: COLOR.green },
        areaStyle: {
          color: {
            type: 'linear', x: 0, y: 0, x2: 0, y2: 1,
            colorStops: [
              { offset: 0, color: 'rgba(0,228,160,0.35)' },
              { offset: 1, color: 'rgba(0,228,160,0.02)' }
            ]
          }
        }
      },
      {
        name: '60+占比(%)',
        type: 'line',
        smooth: true,
        symbol: 'circle',
        symbolSize: 4,
        yAxisIndex: 1,
        data: pct60,
        lineStyle: { color: COLOR.yellow, width: 2, type: 'dashed' },
        itemStyle: { color: COLOR.yellow }
      }
    ]
  }
})

useEcharts(el, option)
</script>