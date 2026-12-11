<template>
  <div class="chart-fill" ref="el"></div>
</template>

<script setup>
import { computed, ref } from 'vue'
import { useEcharts } from '@/hooks/useEcharts'
import { COLOR, categoryAxisCommon, tooltipCommon, valueAxisCommon } from '@/charts/theme'

const props = defineProps({
  /** /aging/rank 返回的分省数组（已按 60+ 占比降序） */
  data: { type: Array, default: () => [] }
})

const el = ref(null)

const option = computed(() => {
  const rows = props.data || []
  if (!rows.length) return null

  const cats = rows.map((r) => r.regionName)
  const values = rows.map((r, i) => ({
    value: r.pct60Plus,
    itemStyle: { color: i === 0 ? COLOR.yellow : i < 3 ? COLOR.primary : '#2f6da8' }
  }))

  return {
    tooltip: {
      trigger: 'axis',
      axisPointer: { type: 'shadow' },
      ...tooltipCommon,
      formatter: (params) => {
        const row = rows[params[0].dataIndex]
        return `<div style="font-weight:600;margin-bottom:4px">NO.${params[0].dataIndex + 1} ${row.regionName}</div>
          60+ 占比：<b>${row.pct60Plus}%</b><br/>
          65+ 占比：<b>${row.pct65Plus ?? '—'}%</b><br/>
          老年抚养比：<b>${row.depOld ?? '—'}%</b>`
      }
    },
    grid: { left: 48, right: 52, top: 8, bottom: 18 },
    xAxis: { type: 'value', ...valueAxisCommon, axisLabel: { color: COLOR.textDim, fontSize: 10, formatter: '{value}%' } },
    yAxis: {
      type: 'category',
      data: cats,
      inverse: true,
      ...categoryAxisCommon,
      axisLabel: { color: COLOR.text, fontSize: 11 }
    },
    series: [
      {
        type: 'bar',
        data: values,
        barWidth: 9,
        itemStyle: { borderRadius: 3 },
        showBackground: true,
        backgroundStyle: { color: 'rgba(93,194,254,0.07)', borderRadius: 3 },
        label: {
          show: true,
          position: 'right',
          color: COLOR.text,
          fontSize: 10,
          formatter: (p) => `${p.value}%`
        }
      }
    ]
  }
})

useEcharts(el, option)
</script>