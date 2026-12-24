import tailwindcss from '@tailwindcss/vite'
import react from '@vitejs/plugin-react'
import { defineConfig } from 'vite'

// The engine (Python) serves the API on 127.0.0.1:47860 and, in production, this built UI too.
const engine = 'http://127.0.0.1:47860'

export default defineConfig({
  plugins: [react(), tailwindcss()],
  server: {
    port: 5173,
    proxy: { '/api': engine, '/files': engine },
  },
})
