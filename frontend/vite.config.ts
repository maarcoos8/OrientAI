import tailwindcss from '@tailwindcss/vite'
import react from '@vitejs/plugin-react'
import { defineConfig } from 'vite'

// https://vite.dev/config/
export default defineConfig({
  plugins: [react(), tailwindcss()],
  server: {
    // La web llama a /api y en desarrollo Vite lo pasa al backend, sin configurar CORS.
    proxy: { '/api': { target: 'http://127.0.0.1:8000', rewrite: (ruta) => ruta.replace(/^\/api/, '') } },
  },
})
