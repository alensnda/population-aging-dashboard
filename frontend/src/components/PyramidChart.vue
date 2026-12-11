<template>
  <div class="chart-fill" ref="el"></div>
</template>

<script setup>
import { computed, ref } from 'vue'
import { useEcharts } from '@/hooks/useEcharts'
import { COLOR, categoryAxisCommon, tooltipCommon, valueAxisCommon } from '@/charts/theme'

const props = defineProps({
  /** /aging/pyramid 返回对象 { regionName, year, groups[] } */
  data: { type: Object, default: null }
})

const el = ref(null)

// 60 岁及以上年龄组用暖色高亮，突出老龄结构
const MALE_LOW = '#4a90d9'
const MALE_60 = '#ffb64d'
const FEMALE_LOW = '#d9679e'
const FEMALE_60 = '#ff6b6b'

const option = computed(() => {
  const d = props.data
  if (!d || !d.groups?.length) return null

  const groups = d.groups
  const cats = groups.map((g) => g.ageLabel)
  // 男取负值实现左右对称金字塔
  const maleData = groups.map((g) => ({
    value: g.male == null ? null : -g.male,
    itemStyle: { color: g.ageLower >= 60 ? MALE_60 : MALE_LOW }
  }))
  const femaleData = groups.map((g) => ({
    value: g.female == null ? null : g.female,
    itemStyle: { color: g.ageLower >= 60 ? FEMALE_60 : FEMALE_LOW }
  }))

  return {
    tooltip: {
      trigger: 'axis',
      axisPointer: { type: 'shadow' },
      ...tooltipCommon,
      formatter: (params) => {
        const idx = params[0].dataIndex
        const g = groups[idx]
        const male = g.male == null ? '—' : (g.male / 1e4).toFixed(1)
        const female = g.female == null ? '—' : (g.female / 1e4).toFixed(1)
        return `<div style="font-weight:600;margin-bottom:4px">${g.ageLabel}</div>男：<b>${male}</b> 万人<br/>女：<b>${female}</b> 万人`
      }
    },
    grid: { left: 54, right: 22, top: 14, bottom: 20 },
    xAxis: {
      type: 'value',
      ...valueAxisCommon,
      axisLabel: { color: COLOR.textDim, fontSize: 10, formatter: (v) => Math.abs(v) / 1e4 }
    },
    yAxis: {
      type: 'category',
      data: cats,
      ...categoryAxisCommon,
      axisLabel: { color: COLOR.textDim, fontSize: 9, interval: 0 }
    },
    series: [
      {
        name: '男',
        type: 'bar',
        stack: 'pyramid',
        barWidth: '72%',
        data: maleData
      },
      {
        name: '女',
        type: 'bar',
        stack: 'pyramid',
        barWidth: '72%',
        data: femaleData
      }
    ]
  }
})

useEcharts(el, option)
</script>