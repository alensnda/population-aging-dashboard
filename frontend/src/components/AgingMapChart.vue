<template>
  <div class="chart-fill" ref="el"></div>
</template>

<script setup>
import { computed, onMounted, ref, watch } from 'vue'
import * as echarts from 'echarts'
import { useEcharts } from '@/hooks/useEcharts'
import { COLOR, tooltipCommon } from '@/charts/theme'

const props = defineProps({
  /** /aging/map 返回的 31 省数组 */
  data: { type: Array, default: () => [] },
  /** 当前选中的省份 adcode（0 = 未选） */
  selectedAdcode: { type: Number, default: 0 }
})

/** 点击省份：抛出 adcode（再次点击同省由父级负责取消） */
const emit = defineEmits(['select'])

const MAP_NAME = 'china-aging'
const el = ref(null)
const mapReady = ref(false)

// 注册地图：区域名统一改用 adcode 字符串，与后端返回的 adcode 直接对齐
// 港澳台无数据、南海诸岛要素保留（用默认区域色渲染，避免空白/错位）
onMounted(async () => {
  try {
    const geo = await fetch('/geo/china_province_full.json').then((r) => r.json())
    geo.features.forEach((f) => {
      f.properties.name = f.properties.adcode ? String(f.properties.adcode) : '南海诸岛'
    })
    echarts.registerMap(MAP_NAME, geo)
    mapReady.value = true
  } catch (e) {
    console.error('GeoJSON 加载失败', e)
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
          60+ 人口：<b>${popText}</b>`
      }
    },
    visualMap: {
      type: 'continuous',
      min,
      max,
      left: 28,
      bottom: 40,
      itemWidth: 14,
      itemHeight: 120,
      text: [`${max}%`, `${min}%`],
      textStyle: { color: COLOR.textDim, fontSize: 11 },
      calculable: false,
      inRange: { color: ['#0d3159', '#16639f', '#2a9fc9', '#f2c14e', '#e85d3d'] }
    },
    series: [
      {
        type: 'map',
        map: MAP_NAME,
        roam: false,
        layoutCenter: ['52%', '50%'],
        layoutSize: '96%',
        selectedMode: false,
        label: { show: false },
        itemStyle: {
          areaColor: '#0e2a4d',
          borderColor: 'rgba(93,194,254,0.55)',
          borderWidth: 0.7
        },
        emphasis: {
          label: {
            show: true,
            color: '#ffffff',
            fontSize: 12,
            // 区域名为 adcode 字符串，hover 标签改显示省份简称
            formatter: (p) => p.data?.raw?.regionName ?? ''
          },
          itemStyle: { areaColor: '#ffc632', borderColor: '#ffffff' }
        },
        data: rows.map((r) => ({
          name: String(r.adcode),
          value: r.pct60Plus,
          raw: r,
          // 选中省份加亮边框（边框不受 visualMap 控制）
          itemStyle:
            r.adcode === props.selectedAdcode
              ? { borderColor: COLOR.cyan, borderWidth: 2.2 }
              : undefined
        }))
      }
    ]
  }
})

const chart = useEcharts(el, option)

// 绑定省份点击（useEcharts 缩放重建后实例变化，需重新绑定）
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