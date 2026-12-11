import { defineConfig } from 'vite'
import vue from '@vitejs/plugin-vue'
import { fileURLToPath, URL } from 'node:url'

// 大屏前端构建配置：Vue3 + ECharts，开发期通过 proxy 访问后端 /api
export default defineConfig({
  plugins: [vue()],
  resolve: {
    alias: {
      '@': fileURLToPath(new URL('./src', import.meta.url))
    }
  },
  server: {
    port: 5173,
    host: true,
    proxy: {
      // 后端 context-path 即为 /api，无需 rewrite
      '/api': {
        target: 'http://localhost:8080',
        changeOrigin: true
      }
    }
  }
})