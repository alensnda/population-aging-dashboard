<template>
  <div class="kpi-band">
    <div v-for="item in items" :key="item.label" class="kpi-card">
      <span class="kpi-label">{{ item.label }}</span>
      <div class="kpi-value-row">
        <span class="kpi-value" :style="{ color: item.color }">{{ item.value }}</span>
        <span class="kpi-unit">{{ item.unit }}</span>
      </div>
      <span class="kpi-note">{{ item.note }}</span>
    </div>
  </div>
</template>

<script setup>
import { computed } from 'vue'
import { toYi } from '@/utils/format'

const props = defineProps({
  /** /dashboard/overview 返回的 KPI 对象 */
  data: { type: Object, default: null }
})

// 5 张 KPI 卡：60+ 人口 / 60+ 占比 / 65+ 占比 / 老年抚养比 / 每千名老人床位
const items = computed(() => {
  const d = props.data
  if (!d) {
    return [
      { label: '60 岁及以上人口', value: '—', unit: '亿人', note: '', color: '#5dc2fe' },
      { label: '60 岁及以上占比', value: '—', unit: '%', note: '', color: '#5dc2fe' },
      { label: '65 岁及以上占比', value: '—', unit: '%', note: '', color: '#5dc2fe' },
      { label: '老年人口抚养比', value: '—', unit: '%', note: '', color: '#5dc2fe' },
      { label: '每千名老人床位', value: '—', unit: '张', note: '', color: '#5dc2fe' }
    ]
  }
  const yearNote = `${d.year} 年 · 全国`
  return [
    { label: '60 岁及以上人口', value: toYi(d.pop60Plus), unit: '亿人', note: yearNote, color: '#5dc2fe' },
    { label: '60 岁及以上占比', value: d.pct60Plus ?? '—', unit: '%', note: yearNote, color: '#00e4a0' },
    { label: '65 岁及以上占比', value: d.pct65Plus ?? '—', unit: '%', note: yearNote, color: '#ffc632' },
    { label: '老年人口抚养比', value: d.depOld ?? '—', unit: '%', note: yearNote, color: '#ff9f43' },
    { label: '每千名老人床位', value: d.bedsPer1000 ?? '—', unit: '张', note: '床位÷老年人口 · 派生', color: '#ff6b6b' }
  ]
})
</script>

<style scoped>
.kpi-band {
  display: flex;
  gap: 12px;
  height: 120px;
}

.kpi-card {
  position: relative;
  flex: 1;
  display: flex;
  flex-direction: column;
  justify-content: center;
  padding: 10px 16px;
  background: linear-gradient(180deg, rgba(18, 48, 92, 0.85) 0%, rgba(10, 26, 50, 0.8) 100%);
  border: 1px solid var(--color-border);
  border-radius: 4px;
  overflow: hidden;
}

.kpi-card::after {
  content: '';
  position: absolute;
  right: -18px;
  top: -18px;
  width: 52px;
  height: 52px;
  border-radius: 50%;
  background: radial-gradient(circle, rgba(93, 194, 254, 0.28) 0%, rgba(93, 194, 254, 0) 70%);
}

.kpi-label {
  font-size: 12px;
  letter-spacing: 1px;
  color: var(--color-text-dim);
}

.kpi-value-row {
  display: flex;
  align-items: baseline;
  gap: 4px;
  margin-top: 6px;
}

.kpi-value {
  font-family: 'DIN Alternate', 'Bahnschrift', 'Microsoft YaHei', sans-serif;
  font-size: 30px;
  font-weight: 700;
  line-height: 1;
  text-shadow: 0 0 16px currentColor;
}

.kpi-unit {
  font-size: 12px;
  color: var(--color-text-dim);
}

.kpi-note {
  margin-top: 6px;
  font-size: 10px;
  color: rgba(212, 229, 255, 0.4);
}
</style>