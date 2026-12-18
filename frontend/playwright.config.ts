import { defineConfig } from '@playwright/test'

// Prueba la web compilada, en otro puerto: Vite no deja abrir dos `pnpm dev` a la vez.
const url = 'http://localhost:5199'

export default defineConfig({
  testDir: 'tests',
  // Usa el Chrome instalado, para no descargar otro navegador.
  use: { baseURL: url, channel: 'chrome' },
  webServer: { command: 'pnpm build && pnpm preview --port 5199 --strictPort', url },
})
