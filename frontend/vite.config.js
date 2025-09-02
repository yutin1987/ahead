import { defineConfig } from 'vite'
import react from '@vitejs/plugin-react'

// https://vite.dev/config/
export default defineConfig(({ mode }) => ({
  plugins: [react()],
  base: '/',
  build: {
    outDir: 'dist',
    assetsDir: 'assets'
  },
  server: {
    host: '0.0.0.0',  // 允許外部連接
    port: 5173,
    proxy: {
      '/api': {
        target: mode === 'development' ? 'http://fastapi-dev:8000' : 'http://localhost:8000',
        changeOrigin: true
      }
    }
  },
  // 生產環境配置：當構建為靜態檔案時，API 請求直接發送到同一源
  define: {
    __API_BASE_URL__: mode === 'production' ? '""' : '"http://localhost:8000"'
  }
}))
