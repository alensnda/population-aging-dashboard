<template>
  <div class="chart-fill" ref="el"></div>
</template>

<script setup>
import { computed, ref } from 'vue'
import { useEcharts } from '@/hooks/useEcharts'
import { COLOR, categoryAxisCommon, tooltipCommon, valueAxisCommon } from '@/charts/theme'
import { boxStats } from '@/utils/stats'

const props = defineProps({
  /** { y2000, y2010, y2020: number[] } 各省 60+ 占比（五普/六普/七普） */
  data: { type: Object, default: null }
})

const el = ref(null)

// 三个断面的配色：时间由早到晚 青绿 → 天蓝 → 明黄
const YEAR_STYLE = [
  { color: '#00c9a7', bg: 'rgba(0,201,167,0.22)' },
  { color: '#5dc2fe', bg: 'rgba(93,194,254,0.25)' },
  { color: '#ffc632', bg: 'rgba(255,198,50,0.25)' }
]

const option = computed(() => {
  const d = props.data
  if (!d || !d.y2000?.length || !d.y2010?.length || !d.y2020?.length) return null

  const series3 = [d.y2000, d.y2010, d.y2020]
  const stats = series3.map((ys) => boxStats(ys))

  // ECharts boxplot 数据格式：[min, Q1, median, Q3, max]
  const boxData = stats.map((s, i) => ({
    value: [s.min, s.q1, s.median, s.q3, s.max],
    itemStyle: { color: YEAR_STYLE[i].bg, borderColor: YEAR_STYLE[i].color }
  }))

  // 31 省散点（轻微横向抖动避免重叠，展示个体分布）
  const jitter = (i) => ((i % 7) - 3) * 0.045
  const scatters = series3.map((ys, xi) => ({
    name: ['省份（2000）', '省份（2010）', '省份（2020）'][xi],
    type: 'scatter',
    data: ys.map((v, i) => [xi + jitter(i), v]),
    symbolSize: 7,
    itemStyle: { color: YEAR_STYLE[xi].color, opacity: 0.7 }
  }))

  const delta = (stats[2].median - stats[0].median).toFixed(1)

  return {
    tooltip: {
      trigger: 'item',
      ...tooltipCommon,
      formatter: (p) => {
        if (p.seriesType === 'scatter') {
          return `省份散点：<b>${p.value[1]}%</b>`
        }
        const [min, q1, med, q3, max] = p.value
        return `<div style="font-weight:600;margin-bottom:4px">${p.name}</div>
          最大值：<b>${max}%</b>　最小值：<b>${min}%</b><br/>
          上四分位：<b>${q3}%</b>　下四分位：<b>${q1}%</b><br/>
          中位数：<b>${med}%</b>`
      }
    },
    grid: { left: 48, right: 176, top: 42, bottom: 24 },
    xAxis: {
      type: 'category',
      data: ['2000 五普', '2010 六普', '2020 七普'],
      ...categoryAxisCommon,
      axisLabel: { color: COLOR.text, fontSize: 13 }
    },
    yAxis: {
      type: 'value',
      name: '60+ 占比 %',
      nameTextStyle: { color: COLOR.textDim, fontSize: 11 },
      ...valueAxisCommon
    },
    graphic: [
      {
        type: 'text',
        right: 20,
        top: 40,
        style: {
          text: `中位数 ${stats[0].median.toFixed(1)}% → ${stats[1].median.toFixed(1)}% → ${stats[2].median.toFixed(1)}%\n二十年右移 +${delta}pp · 箱体变宽 = 省际分化加剧\n圆点：31 省个体分布`,
          fill: 'rgba(212,229,255,0.85)',
          fontSize: 12,
          lineHeight: 20
        }
      }
    ],
    series: [
      {
        name: '分布箱线',
        type: 'boxplot',
        data: boxData,
        boxWidth: [14, 30],
        itemStyle: { borderWidth: 2 }
      },
      ...scatters
    ]
  }
})

useEcharts(el, option)
</script>