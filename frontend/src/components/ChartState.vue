<template>
  <transition name="fade">
    <div v-if="show" class="chart-state">
      <span v-if="loading" class="spinner"></span>
      <span class="state-text">{{ text }}</span>
    </div>
  </transition>
</template>

<script setup>
defineProps({
  /** 是否显示覆盖层 */
  show: { type: Boolean, default: false },
  /** 加载中（显示转圈），失败时不显示 */
  loading: { type: Boolean, default: false },
  /** 提示文案 */
  text: { type: String, default: '数据加载中…' }
})
</script>

<style scoped>
/* 图表数据未就绪 / 加载失败时的占位覆盖层 */
.chart-state {
  position: absolute;
  inset: 0;
  z-index: 5;
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  gap: 10px;
  background: rgba(8, 20, 38, 0.55);
  backdrop-filter: blur(1px);
}

.spinner {
  width: 22px;
  height: 22px;
  border-radius: 50%;
  border: 2px solid rgba(93, 194, 254, 0.2);
  border-top-color: var(--color-primary);
  animation: spin 0.9s linear infinite;
}

.state-text {
  font-size: 12px;
  letter-spacing: 1px;
  color: var(--color-text-dim);
}

@keyframes spin {
  to {
    transform: rotate(360deg);
  }
}

.fade-enter-active,
.fade-leave-active {
  transition: opacity 0.25s;
}

.fade-enter-from,
.fade-leave-to {
  opacity: 0;
}
</style>