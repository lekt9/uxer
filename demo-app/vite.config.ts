import { defineConfig } from 'vite'
import react from '@vitejs/plugin-react'

// /api/always-500 is supplied by the bench harness in front of `vite preview`
// (or any reverse proxy). It is intentionally NOT implemented here so the
// demo-app stays a pure static build target. See src/triggers/LANES.md.
export default defineConfig({
  plugins: [react()],
})
