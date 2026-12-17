/// <reference types="vitest/config" />
import { defineConfig } from "vite";
import { svelte } from "@sveltejs/vite-plugin-svelte";
import { viteSingleFile } from "vite-plugin-singlefile";

// Everything (code, styles and data) is inlined into dist/index.html,
// so the site opens with a double click, offline, without a server.
export default defineConfig({
  plugins: [svelte(), viteSingleFile()],
  build: { target: "es2020", assetsInlineLimit: 100_000_000, cssCodeSplit: false },
  test: { include: ["src/**/*.test.ts"] },
});
