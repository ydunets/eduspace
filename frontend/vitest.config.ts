import viteReact from '@vitejs/plugin-react'
import { defineConfig } from 'vitest/config'

/**
 * Vitest runs without the TanStack Start and Nitro plugins on purpose. Those
 * plugins exist to build a server bundle, which a component test does not need,
 * and keeping them out of the test pipeline removes a whole class of transform
 * interference. Slice 2 adds the shared render helper that wraps the router and
 * query providers, at which point route-level tests join these component tests.
 */
export default defineConfig({
  plugins: [viteReact()],
  resolve: { tsconfigPaths: true },
  test: {
    environment: 'jsdom',
    setupFiles: ['./tests/setup.ts'],
    include: ['tests/**/*.test.{ts,tsx}', 'src/**/*.test.{ts,tsx}'],
  },
})
