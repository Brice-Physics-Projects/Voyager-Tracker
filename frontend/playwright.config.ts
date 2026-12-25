import { defineConfig, devices } from "@playwright/test";

export default defineConfig({
  testDir: "./e2e",
  use: {
    ...devices["Desktop Chrome"],
    baseURL: "http://localhost:3000",
    launchOptions: {
      executablePath: "/usr/bin/google-chrome",
    },
  },
  webServer: [
    {
      command: "uv run uvicorn voyager_tracker.main:app --host 127.0.0.1 --port 8000",
      cwd: "../backend",
      url: "http://127.0.0.1:8000/health",
      timeout: 120_000,
      reuseExistingServer: true,
    },
    {
      command: "npm run dev -- --hostname localhost --port 3000",
      cwd: ".",
      url: "http://localhost:3000",
      timeout: 120_000,
      reuseExistingServer: true,
    },
  ],
});
