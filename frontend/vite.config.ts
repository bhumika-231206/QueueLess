import tailwindcss from "@tailwindcss/vite";
import react from "@vitejs/plugin-react";
import { defineConfig, loadEnv } from "vite";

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
