import { randomBytes } from "node:crypto";
import path from "node:path";
import { defineConfig, devices } from "@playwright/test";

const operatorToken =
	process.env.QUEUELESS_E2E_OPERATOR_TOKEN ?? randomBytes(32).toString("hex");
process.env.QUEUELESS_E2E_OPERATOR_TOKEN = operatorToken;
const isWindows = process.platform === "win32";
const pythonExecutable = path.resolve(
	"..",
	".venv",
	isWindows ? "Scripts/python.exe" : "bin/python",
);
const npmExecutable = isWindows ? "npm.cmd" : "npm";

export default defineConfig({
	testDir: "./tests/e2e",
	testMatch: "*.spec.ts",
	workers: 1,
	retries: 0,
	reporter: [["list"]],
	outputDir: "../artifacts/frontend/playwright-results",
	use: {
		baseURL: "http://127.0.0.1:5175",
		trace: "off",
		screenshot: "off",
		video: "off",
	},
	projects: [{ name: "chromium", use: { ...devices["Desktop Chrome"] } }],
	webServer: [
		{
			command: `"${pythonExecutable}" tests/e2e/server.py`,
			cwd: ".",
			url: "http://127.0.0.1:8013/api/v1/health",
			timeout: 120_000,
			reuseExistingServer: false,
			env: { QUEUELESS_API_OPERATOR_TOKEN: operatorToken },
		},
		{
			command: `${npmExecutable} run dev -- --host 127.0.0.1 --port 5175 --strictPort --bypass-lock`,
			cwd: ".",
			url: "http://127.0.0.1:5175/",
			timeout: 120_000,
			reuseExistingServer: false,
			env: { QUEUELESS_DEV_API_TARGET: "http://127.0.0.1:8013" },
		},
	],
});
