<template>
  <div class="chart-fill" ref="el"></div>
</template>

<script setup>
import { computed, ref } from 'vue'
import { useEcharts } from '@/hooks/useEcharts'
import { COLOR, legendCommon, tooltipCommon } from '@/charts/theme'
import { mean } from '@/utils/stats'

const props = defineProps({
  /** 31 省 5 维合并数据（pressure-rank + map 接口 merge） */
  data: { type: Array, default: () => [] },
  /** 选中的省份 adcode 数组（最多 5 个） */
  selected: { type: Array, default: () => [] }
})

const el = ref(null)

// 5 个对比维度（name 用于雷达轴名，unit 仅用于 tooltip 显示真实值）
const DIMS = [
  { key: 'pct60Plus', name: '60+ 占比', unit: '%' },
  { key: 'pct65Plus', name: '65+ 占比', unit: '%' },
  { key: 'depOld', name: '老年抚养比', unit: '%' },
  { key: 'bedsPer1000Elderly', name: '床位/千人', unit: '' },
  { key: 'pressureIndex', name: '压力指数', unit: '' }
]

const PALETTE = ['#5dc2fe', '#00e4a0', '#ffc632', '#a88bff', '#ff9f43']

const option = computed(() => {
  const rows = props.data || []
  if (!rows.length) return null

  // 各维 min-max 归一化到 [0,1]：消除量纲差异（% / 张每千人 / 指数），
  // 使各省雷达「形状」与「面积」可直接跨维比较（1 = 全国最高，0 = 全国最低）
  const range = Object.fromEntries(
    DIMS.map((d) => {
      const vals = rows.map((r) => r[d.key]).filter((v) => v != null)
      return [d.key, { min: Math.min(...vals), max: Math.max(...vals) }]
    })
  )
  const norm = (key, v) => {
    if (v == null) return null
    const { min, max } = range[key]
    return max === min ? 0.5 : Number(((v - min) / (max - min)).toFixed(3))
  }
  const meanOf = (key) => mean(rows.map((r) => r[key]).filter((v) => v != null))

  // 归一化后各维统一满刻度 1
  const indicator = DIMS.map((d) => ({ name: d.name, max: 1 }))

  // 选中省份圈（颜色按顺序分配）：value 用归一化值，tooltip 读真实值
  const provSeries = props.selected
    .map((adcode, i) => {
      const row = rows.find((r) => r.adcode === adcode)
      if (!row) return null
      const color = PALETTE[i % PALETTE.length]
      return {
        name: row.regionName,
        value: DIMS.map((d) => norm(d.key, row[d.key])),
        lineStyle: { color, width: 2 },
        itemStyle: { color },
        areaStyle: { color, opacity: 0.1 }
      }
    })
    .filter(Boolean)

  // 31 省均值基准圈（归一化后的等权平均，虚线）
  const avgSeries = {
    name: '31 省均值',
    value: DIMS.map((d) => norm(d.key, meanOf(d.key))),
    lineStyle: { color: 'rgba(212,229,255,0.6)', width: 1.5, type: 'dashed' },
    itemStyle: { color: '#dfe9ff' },
    areaStyle: { opacity: 0 }
  }

  return {
    tooltip: {
      trigger: 'item',
      ...tooltipCommon,
      formatter: (p) => {
        const row = rows.find((r) => r.regionName === p.name)
        const reals = row ? DIMS.map((d) => row[d.key]) : DIMS.map((d) => meanOf(d.key))
        const lines = DIMS.map(
          (d, i) => `${d.name}：<b>${reals[i] == null ? '—' : reals[i]}${d.unit}</b>`
        )
        return `<div style="font-weight:600;margin-bottom:4px">${p.name}</div>${lines.join('<br/>')}`
      }
    },
    legend: {
      ...legendCommon,
      bottom: 0,
      top: 'auto',
      textStyle: { color: COLOR.textDim, fontSize: 11 }
    },
    radar: {
      radius: '62%',
      center: ['50%', '44%'],
      indicator,
      splitNumber: 4,
      axisName: { color: COLOR.text, fontSize: 11 },
      splitArea: { areaStyle: { color: ['rgba(93,194,254,0.03)', 'rgba(93,194,254,0.07)'] } },
      splitLine: { lineStyle: { color: 'rgba(93,194,254,0.22)' } },
      axisLine: { lineStyle: { color: 'rgba(93,194,254,0.3)' } }
    },
    graphic: [
      {
        type: 'text',
        left: 10,
        top: 2,
        style: {
          text: '各维归一化 0—1（1 = 全国最高）· 悬停读真实值',
          fill: 'rgba(212,229,255,0.6)',
          fontSize: 10
        }
      }
    ],
    series: [
      {
        type: 'radar',
        symbolSize: 4,
        data: [...provSeries, avgSeries]
      }
    ]
  }
})

useEcharts(el, option)
</script>