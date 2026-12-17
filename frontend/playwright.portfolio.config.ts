import { defineConfig, devices } from "@playwright/test";

const npmExecutable = process.platform === "win32" ? "npm.cmd" : "npm";
const port = Number(process.env.QUEUELESS_PORTFOLIO_TEST_PORT ?? "5189");
if (!Number.isInteger(port) || port < 1 || port > 65535) {
	throw new Error("QUEUELESS_PORTFOLIO_TEST_PORT must be a valid TCP port");
}
const portfolioBaseURL = `http://127.0.0.1:${port}/QueueLess/`;

export default defineConfig({
	testDir: "./tests",
	testMatch: ["portfolio.browser.ts", "portfolio.acceptance.ts"],
	workers: 1,
	retries: 0,
	reporter: [["list"]],
	outputDir: "../artifacts/frontend/playwright-portfolio-results",
	use: {
		baseURL: portfolioBaseURL,
		trace: "off",
		screenshot: "off",
		video: "off",
	},
	projects: [{ name: "chromium", use: { ...devices["Desktop Chrome"] } }],
	webServer: {
		command: `${npmExecutable} exec -- vite preview --mode portfolio --host 127.0.0.1 --port ${port} --strictPort`,
		cwd: ".",
		url: portfolioBaseURL,
		timeout: 60_000,
		reuseExistingServer: process.env.QUEUELESS_PORTFOLIO_REUSE_PREVIEW === "1",
	},
});
