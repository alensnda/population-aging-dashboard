<template>
  <div class="chart-fill" ref="el"></div>
</template>

<script setup>
import { computed, ref } from 'vue'
import { useEcharts } from '@/hooks/useEcharts'
import { COLOR, categoryAxisCommon, legendCommon, tooltipCommon, valueAxisCommon } from '@/charts/theme'

const props = defineProps({
  /** /aging/urban-rural 返回对象 { national[], provinces[] } */
  data: { type: Object, default: null },
  /** 选中的省份 adcode；0 = 全国口径 */
  adcode: { type: Number, default: 0 }
})

const el = ref(null)

// 2010 分省城乡三分口径的柱色
const URBAN_COLORS = { 城市: '#5dc2fe', 镇: '#00e4a0', 乡村: '#ffc632' }

const option = computed(() => {
  const d = props.data
  if (!d) return null

  // ---------- 全国口径：2010 vs 2020 城镇/乡村对比 ----------
  if (!props.adcode) {
    const rows = d.national || []
    if (!rows.length) return null

    const pick = (year, urbanRural) => rows.find((r) => r.year === year && r.urbanRural === urbanRural)?.pct60Plus ?? null
    const s2010 = ['城镇', '乡村'].map((ur) => pick(2010, ur))
    const s2020 = ['城镇', '乡村'].map((ur) => pick(2020, ur))

    return {
      tooltip: {
        trigger: 'axis',
        axisPointer: { type: 'shadow' },
        ...tooltipCommon,
        formatter: (params) => {
          const lines = params.map((p) => `${p.marker} ${p.seriesName}：<b>${p.value}%</b>`)
          return `<div style="font-weight:600;margin-bottom:4px">全国 ${params[0].name}（60+ 占比）</div>${lines.join('<br/>')}`
        }
      },
      legend: { ...legendCommon, data: ['2010 六普', '2020 七普'] },
      grid: { left: 42, right: 20, top: 34, bottom: 22 },
      xAxis: { type: 'category', data: ['城镇', '乡村'], ...categoryAxisCommon, axisLabel: { color: COLOR.text, fontSize: 13 } },
      yAxis: { type: 'value', ...valueAxisCommon, axisLabel: { color: COLOR.textDim, fontSize: 10, formatter: '{value}%' } },
      series: [
        {
          name: '2010 六普',
          type: 'bar',
          data: s2010,
          barWidth: 26,
          itemStyle: {
            borderRadius: [3, 3, 0, 0],
            color: {
              type: 'linear', x: 0, y: 0, x2: 0, y2: 1,
              colorStops: [
                { offset: 0, color: '#5dc2fe' },
                { offset: 1, color: 'rgba(93,194,254,0.25)' }
              ]
            }
          },
          label: { show: true, position: 'top', color: COLOR.primary, fontSize: 12, formatter: '{c}%' }
        },
        {
          name: '2020 七普',
          type: 'bar',
          data: s2020,
          barWidth: 26,
          itemStyle: {
            borderRadius: [3, 3, 0, 0],
            color: {
              type: 'linear', x: 0, y: 0, x2: 0, y2: 1,
              colorStops: [
                { offset: 0, color: '#ffc632' },
                { offset: 1, color: 'rgba(255,198,50,0.25)' }
              ]
            }
          },
          label: { show: true, position: 'top', color: COLOR.yellow, fontSize: 12, formatter: '{c}%' }
        }
      ]
    }
  }

  // ---------- 省份口径：2010 六普 城市/镇/乡村 三分 ----------
  const rows = (d.provinces || []).filter((r) => r.adcode === props.adcode)
  if (!rows.length) return null

  const cats = ['城市', '镇', '乡村']
  const values = cats.map((ur) => ({
    value: rows.find((r) => r.urbanRural === ur)?.pct60Plus ?? null,
    itemStyle: {
      borderRadius: [3, 3, 0, 0],
      color: URBAN_COLORS[ur]
    }
  }))
  const regionName = rows[0].regionName

  return {
    tooltip: {
      trigger: 'axis',
      axisPointer: { type: 'shadow' },
      ...tooltipCommon,
      formatter: (params) => {
        const row = rows.find((r) => r.urbanRural === params[0].name)
        return `<div style="font-weight:600;margin-bottom:4px">${regionName} ${params[0].name}（2010 六普）</div>
          60+ 占比：<b>${params[0].value}%</b><br/>
          65+ 占比：<b>${row?.pct65Plus ?? '—'}%</b>`
      }
    },
    grid: { left: 42, right: 20, top: 26, bottom: 22 },
    xAxis: { type: 'category', data: cats, ...categoryAxisCommon, axisLabel: { color: COLOR.text, fontSize: 13 } },
    yAxis: { type: 'value', ...valueAxisCommon, axisLabel: { color: COLOR.textDim, fontSize: 10, formatter: '{value}%' } },
    series: [
      {
        type: 'bar',
        data: values,
        barWidth: 34,
        label: { show: true, position: 'top', color: COLOR.text, fontSize: 12, formatter: '{c}%' }
      }
    ]
  }
})

useEcharts(el, option)
</script>