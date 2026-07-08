import { defineConfig } from 'vite'
import react from '@vitejs/plugin-react'

// https://vitejs.dev/config/
export default defineConfig({
  plugins: [react()],
  server: {
    port: 5173,
    // Proxy API calls to FastAPI backend during development
    proxy: {
      '/auth': 'http://localhost:8000',
      '/mood': 'http://localhost:8000',
      '/movies': 'http://localhost:8000',
      '/health': 'http://localhost:8000',
    },
  },
})
