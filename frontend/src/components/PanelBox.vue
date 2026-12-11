<template>
  <section class="panel">
    <header class="panel-head">
      <span class="panel-bar"></span>
      <span class="panel-title">{{ title }}</span>
      <span v-if="sub" class="panel-sub">{{ sub }}</span>
      <span class="panel-extra"><slot name="extra" /></span>
    </header>
    <div class="panel-body">
      <slot />
    </div>
  </section>
</template>

<script setup>
defineProps({
  /** 面板标题 */
  title: { type: String, required: true },
  /** 口径说明（如「2010 六普」） */
  sub: { type: String, default: '' }
})
</script>

<style scoped>
.panel {
  position: relative;
  display: flex;
  flex-direction: column;
  min-height: 0;
  background: linear-gradient(180deg, rgba(16, 42, 80, 0.82) 0%, rgba(9, 24, 46, 0.78) 100%);
  border: 1px solid var(--color-border);
  border-radius: 4px;
  box-shadow: inset 0 0 32px rgba(43, 112, 190, 0.14);
}

/* 左上 / 右下 角标装饰 */
.panel::before,
.panel::after {
  content: '';
  position: absolute;
  width: 14px;
  height: 14px;
  pointer-events: none;
}

.panel::before {
  left: -1px;
  top: -1px;
  border-left: 2px solid var(--color-primary);
  border-top: 2px solid var(--color-primary);
}

.panel::after {
  right: -1px;
  bottom: -1px;
  border-right: 2px solid var(--color-primary);
  border-bottom: 2px solid var(--color-primary);
}

.panel-head {
  flex: none;
  display: flex;
  align-items: baseline;
  gap: 8px;
  padding: 8px 12px 6px;
}

.panel-bar {
  align-self: center;
  width: 3px;
  height: 13px;
  border-radius: 2px;
  background: linear-gradient(180deg, var(--color-cyan), var(--color-primary));
  box-shadow: 0 0 6px rgba(0, 228, 255, 0.6);
}

.panel-title {
  font-size: 15px;
  font-weight: 700;
  letter-spacing: 1px;
  color: var(--color-text);
}

.panel-sub {
  font-size: 11px;
  color: var(--color-text-dim);
}

.panel-extra {
  margin-left: auto;
  display: flex;
  align-items: center;
}

.panel-body {
  position: relative;
  flex: 1;
  min-height: 0;
}
</style>