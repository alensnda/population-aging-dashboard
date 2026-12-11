<template>
  <div class="screen-wrap" ref="wrapRef">
    <div class="screen-sizer" :style="sizerStyle"></div>
    <div class="screen" :style="screenStyle">
      <!-- ==================== 第一屏：总览 ==================== -->
      <section class="screen-page">
        <ScreenHeader />

        <main class="main">
          <!-- 左栏：趋势 / 金字塔 / 城乡对比 -->
          <div class="col col-side">
            <PanelBox title="全国老龄化趋势" sub="2008—2025">
              <TrendChart :data="trend" />
              <ChartState v-bind="stateOf(trend, 'trend')" />
            </PanelBox>
            <PanelBox title="人口金字塔" sub="2010 六普 · 年龄×性别（60+ 高亮）">
              <PyramidChart :data="pyramid" />
              <ChartState v-bind="stateOf(pyramid, 'pyramid')" />
            </PanelBox>
            <PanelBox title="城乡老龄化对比" :sub="urbanSub">
              <template #extra>
                <select v-model.number="selectedAdcode" class="province-select" title="选择省份查看 2010 城乡明细">
                  <option :value="0">全国</option>
                  <option v-for="p in provinceOptions" :key="p.adcode" :value="p.adcode">{{ p.name }}</option>
                </select>
              </template>
              <UrbanRuralChart :data="urbanRural" :adcode="selectedAdcode" />
              <ChartState v-bind="stateOf(urbanRural, 'urbanRural')" />
            </PanelBox>
          </div>

          <!-- 中栏：KPI 带 + 地图 -->
          <div class="col col-center">
            <KpiBand :data="overview" />
            <PanelBox class="map-panel" title="分省老龄化地图" sub="2020 · 60+ 占比（点击省份联动城乡对比）">
              <AgingMapChart :data="mapData" :selected-adcode="selectedAdcode" @select="onMapSelect" />
              <ChartState v-bind="stateOf(mapData, 'mapData')" />
            </PanelBox>
          </div>

          <!-- 右栏：老龄化排行 / 供需格局 / 压力排行 -->
          <div class="col col-side">
            <PanelBox title="分省老龄化排行 Top 10" sub="2020 · 60+ 占比">
              <RankChart :data="rank" />
              <ChartState v-bind="stateOf(rank, 'rank')" />
            </PanelBox>
            <PanelBox title="养老供需格局" sub="2020 · 每千名老人床位 vs 老龄化率">
              <SupplyDemandChart :data="supplyDemand" />
              <ChartState v-bind="stateOf(supplyDemand, 'supplyDemand')" />
            </PanelBox>
            <PanelBox title="养老压力指数排行 Top 10" sub="2020 · 熵权-TOPSIS">
              <PressureRankChart :data="pressureRank" />
              <ChartState v-bind="stateOf(pressureRank, 'pressureRank')" />
            </PanelBox>
          </div>
        </main>
      </section>

      <!-- ==================== 第二屏：深度分析 ==================== -->
      <section class="screen-page">
        <div class="deep-head">
          <span class="deep-bar"></span>
          <h2>深度分析 · 时空格局与省份画像</h2>
          <span class="deep-sub">3D 地图可拖拽旋转 / 滚轮缩放 · 点击省份加入雷达对比</span>
        </div>

        <div class="deep-main">
          <div class="deep-row deep-row1">
            <PanelBox class="card-map3d" title="3D 立体地图" sub="2020 · 60+ 占比 · 区域立体化呈现">
              <Map3DChart :data="mapData" @select="onRadarToggle" />
              <ChartState v-bind="stateOf(mapData, 'mapData')" />
            </PanelBox>
            <PanelBox class="card-radar" title="省份画像对比" sub="5 维指标 · 与 31 省均值基准对比">
              <template #extra>
                <button class="mini-btn" @click="resetRadar">重置为压力前三</button>
              </template>
              <RadarCompareChart :data="radarData" :selected="radarSelected" />
              <ChartState v-bind="stateOf(radarData, 'pressureAll')" />
            </PanelBox>
          </div>

          <div class="deep-row deep-row2">
            <PanelBox class="card-half" title="老龄化率分布变迁" sub="31 省 60+ 占比 · 2000→2010→2020（五普/六普/七普）">
              <BoxplotChart :data="boxData" />
              <ChartState v-bind="stateOf(boxData, 'rank2000')" />
            </PanelBox>
            <PanelBox class="card-half" title="指标相关结构" sub="31 省 · Pearson 相关系数矩阵">
              <CorrHeatmapChart :data="corrInput" />
              <ChartState v-bind="stateOf(corrInput, 'pressureAll')" />
            </PanelBox>
          </div>
        </div>
      </section>
    </div>

    <!-- 滚动提示（仅有第一屏在视口内时显示） -->
    <transition name="fade">
      <div v-show="showHint" class="scroll-hint">
        <span>向下滚动 · 深度分析</span>
        <i class="hint-arrow"></i>
      </div>
    </transition>
  </div>
</template>

<script setup>
import { computed, onMounted, provide, reactive, ref } from 'vue'
import { useScreenScale } from '@/hooks/useScreenScale'
import {
  getMap,
  getOverview,
  getPressureRank,
  getPyramid,
  getRank,
  getSupplyDemand,
  getTrend,
  getUrbanRural
} from '@/api'
import ScreenHeader from '@/components/ScreenHeader.vue'
import PanelBox from '@/components/PanelBox.vue'
import ChartState from '@/components/ChartState.vue'
import KpiBand from '@/components/KpiBand.vue'
import TrendChart from '@/components/TrendChart.vue'
import PyramidChart from '@/components/PyramidChart.vue'
import UrbanRuralChart from '@/components/UrbanRuralChart.vue'
import AgingMapChart from '@/components/AgingMapChart.vue'
import RankChart from '@/components/RankChart.vue'
import SupplyDemandChart from '@/components/SupplyDemandChart.vue'
import PressureRankChart from '@/components/PressureRankChart.vue'
import Map3DChart from '@/components/Map3DChart.vue'
import RadarCompareChart from '@/components/RadarCompareChart.vue'
import BoxplotChart from '@/components/BoxplotChart.vue'
import CorrHeatmapChart from '@/components/CorrHeatmapChart.vue'

// 1920×2160 双屏画布等比缩放；scale 供图表 hook 调整渲染分辨率
const { scale, offsetLeft } = useScreenScale()
provide('screenScale', scale)

/** 滚动占位高度 = 画布高度 × 缩放比（transform 不影响布局，需手动撑开滚动范围） */
const sizerStyle = computed(() => ({ height: `${2160 * scale.value}px` }))
const screenStyle = computed(() => ({
  transform: `scale(${scale.value})`,
  left: `${offsetLeft.value}px`
}))

// ---------------- 数据加载（11 个接口，单个失败不影响其他图表） ----------------
const overview = ref(null)
const trend = ref([])
const rank = ref([])
const pyramid = ref(null)
const mapData = ref([])
const supplyDemand = ref([])
const urbanRural = ref(null)
const pressureRank = ref([])
// 第二屏数据源
const rank2000 = ref([])
const rank2010 = ref([])
const rank2020 = ref([])
const pressureAll = ref([])

/** 各接口失败标记：失败时覆盖层显示错误文案 */
const errors = reactive({})

const load = (promise, target, key) =>
  promise
    .then((data) => {
      target.value = data
    })
    .catch((e) => {
      errors[key] = true
      console.error(`[${key}] 接口加载失败：`, e?.message || e)
    })

/** 卡片覆盖层状态：数据未就绪时显示加载中 / 加载失败（模板中 ref 已自动解包，此处接收的是值） */
const stateOf = (value, key) => {
  const empty = Array.isArray(value) ? value.length === 0 : value == null
  return {
    show: empty,
    loading: !errors[key],
    text: errors[key] ? '数据加载失败，请检查后端服务' : '数据加载中…'
  }
}

// ---------------- 城乡对比 · 省份联动（地图点击 / 下拉切换） ----------------
/** 当前选中的省份 adcode，0 = 全国口径 */
const selectedAdcode = ref(0)

const provinceOptions = computed(() => {
  const seen = new Map()
  for (const r of urbanRural.value?.provinces || []) {
    if (!seen.has(r.adcode)) seen.set(r.adcode, r.regionName)
  }
  return [...seen.entries()].map(([adcode, name]) => ({ adcode, name }))
})

const urbanSub = computed(() => {
  if (!selectedAdcode.value) return '全国 · 2010 vs 2020'
  const row = provinceOptions.value.find((p) => p.adcode === selectedAdcode.value)
  return `${row?.name ?? ''} · 2010 六普城乡`
})

/** 地图点击省份：再次点击同省取消选择并回到全国 */
const onMapSelect = (adcode) => {
  selectedAdcode.value = selectedAdcode.value === adcode ? 0 : adcode
}

// ---------------- 第二屏 · 雷达对比省份选择（3D 地图点击联动） ----------------
/** 默认选中压力指数前三：辽宁、重庆、四川 */
const RADAR_DEFAULT = [210000, 500000, 510000]
const radarSelected = ref([...RADAR_DEFAULT])

/** 3D 地图点击省份：已选则移除；未选则加入（最多 5 省，超出时挤掉最早的） */
const onRadarToggle = (adcode) => {
  const arr = radarSelected.value.slice()
  const i = arr.indexOf(adcode)
  if (i >= 0) {
    arr.splice(i, 1)
  } else {
    if (arr.length >= 5) arr.shift()
    arr.push(adcode)
  }
  radarSelected.value = arr
}

const resetRadar = () => {
  radarSelected.value = [...RADAR_DEFAULT]
}

// ---------------- 第二屏派生数据 ----------------
/** 雷达 + 热力图共用：31 省 5 维（pressure-rank 4 维 + map 接口的 65+ 占比） */
const radarData = computed(() => {
  const p = pressureAll.value || []
  if (!p.length || !mapData.value.length) return []
  const p65Map = new Map(mapData.value.map((r) => [r.adcode, r.pct65Plus]))
  return p.map((r) => ({
    adcode: r.adcode,
    regionName: r.regionName,
    pct60Plus: r.pct60Plus,
    pct65Plus: p65Map.get(r.adcode) ?? null,
    depOld: r.depOld,
    bedsPer1000Elderly: r.bedsPer1000Elderly,
    pressureIndex: r.pressureIndex
  }))
})

/** 箱线图输入：31 省 60+ 占比 2000/2010/2020 三个断面（五普/六普/七普） */
const boxData = computed(() => {
  if (!rank2000.value.length || !rank2010.value.length || !rank2020.value.length) return null
  return {
    y2000: rank2000.value.map((r) => r.pct60Plus),
    y2010: rank2010.value.map((r) => r.pct60Plus),
    y2020: rank2020.value.map((r) => r.pct60Plus)
  }
})

/** 热力图输入：4 指标 × 31 省 */
const corrInput = computed(() => {
  if (!radarData.value.length) return null
  return {
    names: ['60+ 占比', '65+ 占比', '老年抚养比', '床位/千人'],
    keys: ['pct60Plus', 'pct65Plus', 'depOld', 'bedsPer1000Elderly'],
    rows: radarData.value
  }
})

// ---------------- 滚动提示 ----------------
const wrapRef = ref(null)
const showHint = ref(true)

onMounted(() => {
  const wrap = wrapRef.value
  wrap?.addEventListener('scroll', () => {
    showHint.value = wrap.scrollTop < 60
  })

  // 第一屏
  load(getOverview(), overview, 'overview')
  load(getTrend(), trend, 'trend')
  load(getRank({ year: 2020, order: 'desc', limit: 10 }), rank, 'rank')
  load(getPyramid({ region: 0, year: 2010 }), pyramid, 'pyramid')
  load(getMap(2020), mapData, 'mapData')
  load(getSupplyDemand(2020), supplyDemand, 'supplyDemand')
  load(getUrbanRural(), urbanRural, 'urbanRural')
  load(getPressureRank({ year: 2020, limit: 10 }), pressureRank, 'pressureRank')
  // 第二屏
  load(getRank({ year: 2000, order: 'desc', limit: 31 }), rank2000, 'rank2000')
  load(getRank({ year: 2010, order: 'desc', limit: 31 }), rank2010, 'rank2010')
  load(getRank({ year: 2020, order: 'desc', limit: 31 }), rank2020, 'rank2020')
  load(getPressureRank({ year: 2020, limit: 31 }), pressureAll, 'pressureAll')
})
</script>

<style scoped>
/* ---------------- 第一屏 ---------------- */
.main {
  flex: 1;
  min-height: 0;
  display: flex;
  gap: 18px;
}

.col {
  display: flex;
  flex-direction: column;
  gap: 16px;
  min-height: 0;
}

.col-side {
  flex: none;
  width: 440px;
}

.col-center {
  flex: none;
  width: 940px;
}

/* 侧栏三卡等分高度；中栏地图卡占满 KPI 带之外空间 */
.col :deep(.panel) {
  flex: 1;
  min-height: 0;
}

.map-panel {
  flex: 1;
}

/* 城乡卡片的省份切换下拉 */
.province-select {
  height: 22px;
  padding: 0 4px;
  font-size: 12px;
  font-family: inherit;
  color: var(--color-text);
  background: rgba(10, 26, 50, 0.9);
  border: 1px solid var(--color-border);
  border-radius: 3px;
  outline: none;
  cursor: pointer;
}

.province-select option {
  background: #0d2040;
  color: #d4e5ff;
}

/* ---------------- 第二屏 ---------------- */
.deep-head {
  flex: none;
  display: flex;
  align-items: center;
  gap: 12px;
  height: 44px;
  margin-bottom: 12px;
  border-bottom: 1px solid rgba(93, 194, 254, 0.22);
}

.deep-bar {
  width: 4px;
  height: 20px;
  border-radius: 2px;
  background: linear-gradient(180deg, var(--color-cyan), var(--color-primary));
  box-shadow: 0 0 8px rgba(0, 228, 255, 0.6);
}

.deep-head h2 {
  font-size: 20px;
  font-weight: 700;
  letter-spacing: 3px;
  color: var(--color-text);
}

.deep-sub {
  font-size: 12px;
  color: var(--color-text-dim);
}

.deep-main {
  flex: 1;
  min-height: 0;
  display: flex;
  flex-direction: column;
  gap: 16px;
}

.deep-row {
  display: flex;
  gap: 18px;
  min-height: 0;
}

.deep-row1 {
  flex: none;
  height: 520px;
}

.deep-row2 {
  flex: 1;
}

.card-map3d {
  flex: none;
  width: 1240px;
}

.card-radar {
  flex: 1;
}

.card-half {
  flex: 1;
}

.mini-btn {
  height: 20px;
  padding: 0 8px;
  font-size: 11px;
  font-family: inherit;
  color: var(--color-text);
  background: rgba(93, 194, 254, 0.12);
  border: 1px solid rgba(93, 194, 254, 0.4);
  border-radius: 3px;
  cursor: pointer;
}

.mini-btn:hover {
  background: rgba(93, 194, 254, 0.25);
}

/* ---------------- 滚动提示 ---------------- */
.scroll-hint {
  position: fixed;
  left: 50%;
  bottom: 14px;
  transform: translateX(-50%);
  display: flex;
  align-items: center;
  gap: 8px;
  padding: 6px 16px;
  font-size: 12px;
  letter-spacing: 2px;
  color: rgba(212, 229, 255, 0.78);
  background: rgba(10, 26, 50, 0.85);
  border: 1px solid rgba(93, 194, 254, 0.35);
  border-radius: 16px;
  pointer-events: none;
  z-index: 10;
}

.hint-arrow {
  width: 8px;
  height: 8px;
  border-right: 2px solid var(--color-cyan);
  border-bottom: 2px solid var(--color-cyan);
  animation: hintBounce 1.2s infinite;
}

@keyframes hintBounce {
  0%,
  100% {
    transform: rotate(45deg) translate(0, 0);
  }
  50% {
    transform: rotate(45deg) translate(3px, 3px);
  }
}

.fade-enter-active,
.fade-leave-active {
  transition: opacity 0.3s;
}

.fade-enter-from,
.fade-leave-to {
  opacity: 0;
}
</style>