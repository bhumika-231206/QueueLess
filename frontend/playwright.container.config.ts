import { randomBytes } from "node:crypto";
import { defineConfig, devices } from "@playwright/test";

// Browser against an already running loopback Compose profile. No test server
// starts here; the public profile has no operator credential.
process.env.QUEUELESS_E2E_OPERATOR_TOKEN ??= randomBytes(32).toString("hex");

export default defineConfig({
	testDir: "./tests/e2e",
	testMatch: ["customer.spec.ts", "operator.container.ts"],
	workers: 1,
	retries: 0,
	reporter: [["list"]],
	outputDir: "../artifacts/frontend/playwright-container-results",
	use: {
		baseURL:
			process.env.QUEUELESS_CONTAINER_BASE_URL ?? "http://127.0.0.1:8080",
		trace: "off",
		screenshot: "off",
		video: "off",
	},
	projects: [{ name: "chromium", use: { ...devices["Desktop Chrome"] } }],
});
