<template>
  <div class="chart-fill" ref="el"></div>
</template>

<script setup>
import { computed, onMounted, ref, watch } from 'vue'
import * as echarts from 'echarts'
import 'echarts-gl'
import { useEcharts } from '@/hooks/useEcharts'
import { COLOR, tooltipCommon } from '@/charts/theme'

const props = defineProps({
  /** /aging/map 返回的 31 省数组（与 2D 地图共用数据） */
  data: { type: Array, default: () => [] }
})

/** 点击省份：加入/移除雷达对比（由父级管理选中集） */
const emit = defineEmits(['select'])

const MAP_NAME = 'china-aging'
const el = ref(null)
const mapReady = ref(false)

// 注册地图（与 2D 地图一致：区域名用 adcode 字符串对齐后端数据）
onMounted(async () => {
  try {
    if (!echarts.getMap(MAP_NAME)) {
      const geo = await fetch('/geo/china_province_full.json').then((r) => r.json())
      geo.features.forEach((f) => {
        f.properties.name = f.properties.adcode ? String(f.properties.adcode) : '南海诸岛'
      })
      echarts.registerMap(MAP_NAME, geo)
    }
    mapReady.value = true
  } catch (e) {
    console.error('GeoJSON 加载失败（3D 地图）', e)
  }
})

const option = computed(() => {
  const rows = props.data || []
  if (!mapReady.value || !rows.length) return null

  const values = rows.map((r) => r.pct60Plus).filter((v) => v != null)
  const min = Math.floor(Math.min(...values))
  const max = Math.ceil(Math.max(...values))

  return {
    tooltip: {
      ...tooltipCommon,
      formatter: (p) => {
        const raw = p.data?.raw
        if (!raw) return `${p.name}：暂无数据`
        // 分省 2020 绝对人口数七普公报未公布（仅有比重），空值按 — 展示
        const popText = raw.pop60Plus == null ? '—（公报未列出人数）' : `${(raw.pop60Plus / 1e4).toFixed(1)} 万人`
        return `<div style="font-weight:600;margin-bottom:4px">${raw.regionName}（2020）</div>
          60+ 占比：<b>${raw.pct60Plus}%</b><br/>
          65+ 占比：<b>${raw.pct65Plus}%</b><br/>
          60+ 人口：<b>${popText}</b>
          <div style="margin-top:4px;color:rgba(212,229,255,0.6)">点击加入雷达对比</div>`
      }
    },
    visualMap: {
      type: 'continuous',
      min,
      max,
      left: 30,
      bottom: 50,
      itemWidth: 14,
      itemHeight: 110,
      text: [`${max}%`, `${min}%`],
      textStyle: { color: COLOR.textDim, fontSize: 11 },
      calculable: false,
      inRange: { color: ['#0d3159', '#16639f', '#2a9fc9', '#f2c14e', '#e85d3d'] }
    },
    series: [
      {
        type: 'map3D',
        map: MAP_NAME,
        // 立体感：区域厚度 + 视角控制（拖拽旋转 / 滚轮缩放）
        regionHeight: 3,
        shading: 'lambert',
        viewControl: {
          alpha: 47,
          beta: 4,
          distance: 76,
          minDistance: 45,
          maxDistance: 200,
          animation: true,
          animationDurationUpdate: 700
        },
        light: {
          main: { intensity: 1.15, shadow: true, alpha: 40, beta: 20 },
          ambient: { intensity: 0.42 }
        },
        itemStyle: {
          color: '#16639f',
          borderColor: 'rgba(120, 200, 255, 0.75)',
          borderWidth: 0.8,
          opacity: 0.98
        },
        emphasis: {
          label: {
            show: true,
            color: '#ffffff',
            fontSize: 13,
            formatter: (p) => p.data?.raw?.regionName ?? ''
          },
          itemStyle: { color: '#ffc632' }
        },
        label: { show: false },
        data: rows.map((r) => ({ name: String(r.adcode), value: r.pct60Plus, raw: r }))
      }
    ]
  }
})

const chart = useEcharts(el, option)

// 点击省份 → 抛出 adcode（父级切换雷达对比集）
watch(chart, (c) => {
  if (!c) return
  c.off('click')
  c.on('click', (params) => {
    const raw = params.data?.raw
    if (raw?.adcode != null) {
      emit('select', raw.adcode)
    }
  })
})
</script>