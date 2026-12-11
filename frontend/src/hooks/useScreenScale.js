import { onBeforeUnmount, onMounted, ref } from 'vue'

/**
 * 1920×1080 设计画布等比缩放（transform: scale）
 * 双屏滚屏模式下：水平居中偏移由 offsetLeft 控制，垂直方向画布顶部对齐（滚动浏览）
 * @returns {{ scale, offsetLeft }} scale 为缩放比，offsetLeft 用于水平居中
 */
export function useScreenScale(designWidth = 1920, designHeight = 1080) {
  const scale = ref(1)
  const offsetLeft = ref(0)
  let rafId = null

  const update = () => {
    const s = Math.min(window.innerWidth / designWidth, window.innerHeight / designHeight)
    scale.value = s
    offsetLeft.value = (window.innerWidth - designWidth * s) / 2
  }

  // requestAnimationFrame 节流，避免 resize 高频重算
  const onResize = () => {
    if (rafId) cancelAnimationFrame(rafId)
    rafId = requestAnimationFrame(update)
  }

  onMounted(() => {
    update()
    window.addEventListener('resize', onResize)
  })

  onBeforeUnmount(() => {
    window.removeEventListener('resize', onResize)
    if (rafId) cancelAnimationFrame(rafId)
  })

  return { scale, offsetLeft }
}