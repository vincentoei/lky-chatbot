import { defineConfig } from "@playwright/test";

const deployed = Boolean(process.env.SMOKE_BASE_URL);
const password = process.env.SMOKE_DEMO_PASSWORD ?? "local-smoke-password";
export default defineConfig({
  testDir: "./tests",
  workers: 1,
  timeout: 70_000,
  use: {
    channel: process.env.SMOKE_BROWSER_CHANNEL,
    baseURL: process.env.SMOKE_BASE_URL ?? "http://127.0.0.1:3122",
    httpCredentials: process.env.SMOKE_PUBLIC ? undefined : { username: "demo", password },
    extraHTTPHeaders: process.env.SMOKE_PROTECTION_BYPASS
      ? { "x-vercel-protection-bypass": process.env.SMOKE_PROTECTION_BYPASS } : {},
    viewport: process.env.SMOKE_MOBILE ? { width: 390, height: 844 } : { width: 1280, height: 900 },
    headless: true,
  },
  webServer: deployed ? undefined : [
    {
      command: "uv run --no-env-file --directory ../backend uvicorn tests.smoke_app:app --host 127.0.0.1 --port 8122",
      url: "http://127.0.0.1:8122/health",
      env: { DEMO_ENABLED: "true", API_ACCESS_TOKEN: "local-smoke-token", OPENROUTER_API_KEY: "stub-only", UV_CACHE_DIR: "/tmp/lky-uv-cache" },
      reuseExistingServer: false,
    },
    {
      command: "npm run start -- --hostname 127.0.0.1 --port 3122",
      url: "http://127.0.0.1:3122",
      // A 401 proves the server is ready; the browser supplies Basic auth.
      env: { PUBLIC_DEMO_ENABLED: process.env.SMOKE_PUBLIC ? "true" : "false", DEMO_PASSWORD: password, API_BASE_URL: "http://127.0.0.1:8122", API_ACCESS_TOKEN: "local-smoke-token", API_PROTECTION_BYPASS: "fixture-preview-bypass" },
      reuseExistingServer: false,
    },
  ],
});
