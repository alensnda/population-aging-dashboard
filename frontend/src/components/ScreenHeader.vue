<template>
  <header class="screen-header">
    <div class="head-side head-left">
      <span class="beam"></span>
      <span class="diamond"></span>
    </div>
    <div class="head-center">
      <h1>全国人口老龄化时空演变与养老压力分析</h1>
      <p>数据来源：国家统计局《全国年度统计公报》《人口普查资料》 · 民政部《民政事业发展统计公报》 · 2008—2025</p>
    </div>
    <div class="head-side head-right">
      <span class="diamond"></span>
      <span class="beam beam-reverse"></span>
    </div>
  </header>
</template>

<script setup>
// 顶部标题栏：主标题 + 数据来源副标题 + 左右对称装饰
</script>

<style scoped>
.screen-header {
  flex: none;
  display: flex;
  align-items: center;
  justify-content: center;
  gap: 18px;
  height: 72px;
  margin-bottom: 12px;
  background: linear-gradient(180deg, rgba(20, 54, 100, 0.5) 0%, rgba(10, 28, 54, 0.15) 100%);
  border-bottom: 1px solid rgba(93, 194, 254, 0.25);
}

.head-center {
  text-align: center;
}

h1 {
  font-size: 30px;
  font-weight: 700;
  letter-spacing: 6px;
  background: linear-gradient(180deg, #ffffff 30%, #8fd0ff 100%);
  -webkit-background-clip: text;
  background-clip: text;
  -webkit-text-fill-color: transparent;
  text-shadow: 0 0 22px rgba(93, 194, 254, 0.35);
}

p {
  margin-top: 4px;
  font-size: 11px;
  letter-spacing: 1px;
  color: var(--color-text-dim);
}

.head-side {
  display: flex;
  align-items: center;
  gap: 10px;
  width: 300px;
}

.head-left {
  justify-content: flex-end;
}

.head-right {
  justify-content: flex-start;
}

.beam {
  width: 200px;
  height: 2px;
  background: linear-gradient(90deg, rgba(93, 194, 254, 0), rgba(93, 194, 254, 0.9));
  box-shadow: 0 0 8px rgba(93, 194, 254, 0.5);
}

.beam-reverse {
  background: linear-gradient(90deg, rgba(93, 194, 254, 0.9), rgba(93, 194, 254, 0));
}

.diamond {
  width: 8px;
  height: 8px;
  transform: rotate(45deg);
  background: var(--color-cyan);
  box-shadow: 0 0 10px rgba(0, 228, 255, 0.8);
}
</style>