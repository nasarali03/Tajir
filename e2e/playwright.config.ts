import { defineConfig } from "@playwright/test";

// Expects the backend on :8000 (seeded with `manage.py seed_demo`) and the frontend dev server on :8080.
export default defineConfig({
  testDir: "./tests",
  timeout: 45_000,
  workers: 1, // tests share one database
  reporter: [["list"]],
  use: {
    baseURL: process.env.E2E_BASE_URL ?? "http://127.0.0.1:8080",
    channel: "chrome",
    screenshot: "only-on-failure",
    trace: "retain-on-failure",
  },
});
