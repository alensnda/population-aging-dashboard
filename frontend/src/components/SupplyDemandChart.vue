<template>
  <div class="chart-fill" ref="el"></div>
</template>

<script setup>
import { computed, ref } from 'vue'
import { useEcharts } from '@/hooks/useEcharts'
import { COLOR, tooltipCommon, valueAxisCommon } from '@/charts/theme'

const props = defineProps({
  /** /aging/supply-demand 返回的 31 省数组 */
  data: { type: Array, default: () => [] }
})

const el = ref(null)

const option = computed(() => {
  const rows = props.data || []
  if (!rows.length) return null

  // 数据项：[老龄化率, 每千名老人床位, 压力指数, 省份名]，颜色由压力指数 visualMap 映射
  const points = rows.map((r) => [r.pct60Plus, r.bedsPer1000Elderly, r.pressureIndex, r.regionName])
  const meanX = rows.reduce((s, r) => s + (r.pct60Plus || 0), 0) / rows.length
  const meanY = rows.reduce((s, r) => s + (r.bedsPer1000Elderly || 0), 0) / rows.length
  const idx = rows.map((r) => r.pressureIndex)

  return {
    tooltip: {
      ...tooltipCommon,
      formatter: (p) => `<div style="font-weight:600;margin-bottom:4px">${p.value[3]}</div>
        60+ 占比：<b>${p.value[0]}%</b><br/>
        每千名老人床位：<b>${p.value[1]}</b> 张<br/>
        压力指数：<b>${p.value[2]}</b>`
    },
    grid: { left: 52, right: 58, top: 40, bottom: 30 },
    xAxis: {
      type: 'value',
      name: '老龄化率 %',
      nameTextStyle: { color: COLOR.textDim, fontSize: 10 },
      nameLocation: 'end',
      nameGap: 8,
      scale: true,
      ...valueAxisCommon
    },
    yAxis: {
      type: 'value',
      name: '床位 / 千人',
      nameTextStyle: { color: COLOR.textDim, fontSize: 10 },
      scale: true,
      ...valueAxisCommon
    },
    visualMap: {
      type: 'continuous',
      dimension: 2,
      min: Math.min(...idx),
      max: Math.max(...idx),
      right: 4,
      top: 'center',
      itemWidth: 9,
      itemHeight: 74,
      text: ['高压', '低压'],
      textStyle: { color: COLOR.textDim, fontSize: 10 },
      inRange: { color: ['#2a9fc9', '#f2c14e', '#e85d3d'] }
    },
    series: [
      {
        type: 'scatter',
        data: points,
        symbolSize: 11,
        itemStyle: { opacity: 0.92, borderColor: 'rgba(255,255,255,0.35)', borderWidth: 0.5 },
        // 均值十字线：划分「高龄化低供给（左上）＝压力大」四象限
        markLine: {
          silent: true,
          symbol: 'none',
          lineStyle: { color: 'rgba(212,229,255,0.35)', type: 'dashed', width: 1 },
          label: { show: false },
          data: [{ xAxis: meanX }, { yAxis: meanY }]
        }
      }
    ]
  }
})

useEcharts(el, option)
</script>