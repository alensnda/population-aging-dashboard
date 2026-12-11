import * as echarts from 'echarts'
import { inject, onBeforeUnmount, onMounted, shallowRef, watch } from 'vue'

/**
 * ECharts 实例封装
 * - 按「屏幕缩放比 × devicePixelRatio」初始化，避免大屏放大后图表模糊
 * - option 为 computed 时，数据到位自动 setOption
 * - 屏幕缩放变化后（防抖 200ms）销毁重建，保证清晰度
 * @param {import('vue').Ref<HTMLElement>} containerRef 图表容器
 * @param {import('vue').ComputedRef} option ECharts 配置
 */
export function useEcharts(containerRef, option) {
  const chart = shallowRef(null)
  const scale = inject('screenScale', null)
  let timer = null

  const render = () => {
    if (!containerRef.value) return
    if (chart.value) {
      chart.value.dispose()
      chart.value = null
    }
    const dpr = (window.devicePixelRatio || 1) * (scale?.value || 1)
    chart.value = echarts.init(containerRef.value, null, { devicePixelRatio: dpr })
    if (option.value) {
      chart.value.setOption(option.value)
    }
  }

  onMounted(render)

  // 数据更新：整体替换 option
  watch(option, (val) => {
    if (chart.value && val) {
      chart.value.setOption(val, true)
    } else if (!chart.value) {
      render()
    }
  })

  // 缩放变化：重建以提高渲染分辨率
  if (scale) {
    watch(scale, () => {
      clearTimeout(timer)
      timer = setTimeout(render, 200)
    })
  }

  onBeforeUnmount(() => {
    clearTimeout(timer)
    if (chart.value) {
      chart.value.dispose()
      chart.value = null
    }
  })

  return chart
}