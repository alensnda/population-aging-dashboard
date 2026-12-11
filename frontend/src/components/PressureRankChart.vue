<template>
  <div class="chart-fill" ref="el"></div>
</template>

<script setup>
import { computed, ref } from 'vue'
import { useEcharts } from '@/hooks/useEcharts'
import { COLOR, categoryAxisCommon, tooltipCommon, valueAxisCommon } from '@/charts/theme'

const props = defineProps({
  /** /aging/pressure-rank 返回数组（含 rank 字段） */
  data: { type: Array, default: () => [] }
})

const el = ref(null)

const option = computed(() => {
  const rows = props.data || []
  if (!rows.length) return null

  const cats = rows.map((r) => r.regionName)
  const values = rows.map((r, i) => ({
    value: r.pressureIndex,
    itemStyle: { color: i < 3 ? COLOR.yellow : '#e85d3d' }
  }))

  return {
    tooltip: {
      trigger: 'axis',
      axisPointer: { type: 'shadow' },
      ...tooltipCommon,
      formatter: (params) => {
        const row = rows[params[0].dataIndex]
        return `<div style="font-weight:600;margin-bottom:4px">NO.${row.rank} ${row.regionName}</div>
          压力指数：<b>${row.pressureIndex}</b><br/>
          60+ 占比：<b>${row.pct60Plus}%</b><br/>
          老年抚养比：<b>${row.depOld ?? '—'}%</b><br/>
          每千名老人床位：<b>${row.bedsPer1000Elderly ?? '—'}</b> 张`
      }
    },
    grid: { left: 48, right: 56, top: 8, bottom: 18 },
    xAxis: { type: 'value', min: 0, max: 1, ...valueAxisCommon },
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
        backgroundStyle: { color: 'rgba(232,93,61,0.08)', borderRadius: 3 },
        label: {
          show: true,
          position: 'right',
          color: COLOR.text,
          fontSize: 10,
          formatter: (p) => `${p.value}`
        }
      }
    ]
  }
})

useEcharts(el, option)
</script>