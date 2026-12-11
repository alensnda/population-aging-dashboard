<template>
  <div class="chart-fill" ref="el"></div>
</template>

<script setup>
import { computed, ref } from 'vue'
import { useEcharts } from '@/hooks/useEcharts'
import { COLOR, tooltipCommon } from '@/charts/theme'
import { pearson } from '@/utils/stats'

const props = defineProps({
  /** { names: string[], keys: string[], rows: object[] } 4 指标 × 31 省 */
  data: { type: Object, default: null }
})

const el = ref(null)

const option = computed(() => {
  const d = props.data
  if (!d?.rows?.length) return null

  const { names, keys, rows } = d
  const n = names.length

  // Pearson 相关矩阵（data 格式：[x, y, value]）
  const cells = []
  for (let i = 0; i < n; i++) {
    for (let j = 0; j < n; j++) {
      const r = pearson(
        rows.map((row) => row[keys[i]]),
        rows.map((row) => row[keys[j]])
      )
      cells.push([j, i, Number(r.toFixed(4))])
    }
  }

  return {
    tooltip: {
      ...tooltipCommon,
      formatter: (p) => `${names[p.value[1]]} × ${names[p.value[0]]}<br/>Pearson r = <b>${p.value[2].toFixed(3)}</b>`
    },
    grid: { left: 110, right: 40, top: 24, bottom: 78 },
    xAxis: {
      type: 'category',
      data: names,
      splitArea: { show: false },
      axisLine: { show: false },
      axisTick: { show: false },
      axisLabel: { color: COLOR.text, fontSize: 12, interval: 0 }
    },
    yAxis: {
      type: 'category',
      data: names,
      splitArea: { show: false },
      axisLine: { show: false },
      axisTick: { show: false },
      axisLabel: { color: COLOR.text, fontSize: 12, interval: 0 }
    },
    visualMap: {
      type: 'continuous',
      min: -1,
      max: 1,
      orient: 'horizontal',
      left: 'center',
      bottom: 26,
      itemWidth: 12,
      itemHeight: 130,
      text: ['正相关 +1', '负相关 -1'],
      textStyle: { color: COLOR.textDim, fontSize: 11 },
      calculable: false,
      inRange: { color: ['#2a9fc9', '#123c66', '#0e2a4d', '#8a4a34', '#e85d3d'] }
    },
    series: [
      {
        type: 'heatmap',
        data: cells,
        itemStyle: { borderColor: '#08111f', borderWidth: 2 },
        label: {
          show: true,
          color: '#f0f6ff',
          fontSize: 13,
          formatter: (p) => p.value[2].toFixed(2)
        },
        emphasis: { itemStyle: { shadowBlur: 10, shadowColor: 'rgba(0,0,0,0.5)' } }
      }
    ]
  }
})

useEcharts(el, option)
</script>