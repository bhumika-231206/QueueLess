import { createHash } from "node:crypto";
import { readFileSync } from "node:fs";
import { resolve } from "node:path";
import tailwindcss from "@tailwindcss/vite";
import react from "@vitejs/plugin-react";
import { defineConfig, loadEnv } from "vite";
import { PORTFOLIO_FIXTURE_SHA256 } from "./portfolio-fixture-identity.ts";

export function resolvePagesBase(value: string | undefined): string {
	const base = value ?? "/QueueLess/";
	if (!/^\/[A-Za-z0-9._-]+\/$/.test(base) && base !== "/") {
		throw new Error("QUEUELESS_PAGES_BASE must be / or /<repository>/");
	}
	return base;
}

export function resolveProxyTarget(value: string | undefined): string {
	const raw = value ?? "http://127.0.0.1:8000";
	const target = new URL(raw);
	if (
		target.protocol !== "http:" ||
		!["127.0.0.1", "localhost"].includes(target.hostname) ||
		!target.port ||
		target.pathname !== "/" ||
		target.search ||
		target.hash ||
		target.username ||
		target.password
	) {
		throw new Error(
			"QUEUELESS_DEV_API_TARGET must be a local HTTP origin with an explicit port",
		);
	}
	return target.origin;
}

export default defineConfig(({ mode }) => {
	const env = loadEnv(mode, process.cwd(), "QUEUELESS_");
	if (mode === "portfolio") {
		const fixture = resolve(
			process.cwd(),
			"../artifacts/portfolio/phase8b1/portfolio_predictions_v1.json",
		);
		return {
			root: resolve(process.cwd(), "portfolio"),
			base: resolvePagesBase(env.QUEUELESS_PAGES_BASE),
			publicDir: resolve(process.cwd(), "public"),
			plugins: [
				react(),
				tailwindcss(),
				{
					name: "verified-private-portfolio-fixture",
					generateBundle() {
						const contents = readFileSync(fixture);
						const actual = createHash("sha256").update(contents).digest("hex");
						if (actual !== PORTFOLIO_FIXTURE_SHA256)
							throw new Error("Private portfolio fixture SHA-256 mismatch");
						this.emitFile({
							type: "asset",
							fileName: "portfolio_predictions_v1.json",
							source: contents,
						});
					},
				},
			],
			build: {
				outDir: resolve(process.cwd(), "../artifacts/portfolio/site"),
				emptyOutDir: true,
			},
		};
	}
	return {
		plugins: [react(), tailwindcss()],
		server: {
			proxy: {
				"/api": {
					target: resolveProxyTarget(env.QUEUELESS_DEV_API_TARGET),
					changeOrigin: true,
				},
			},
		},
	};
});
