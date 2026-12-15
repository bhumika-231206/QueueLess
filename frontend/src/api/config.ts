export function resolveApiBaseUrl(raw: string | undefined): string {
	const value = raw?.trim() || "/api/v1";
	if (value === "/api/v1" || value === "/api/v1/") return "/api/v1";
	let url: URL;
	try {
		url = new URL(value);
	} catch {
		throw new Error(
			"API base URL must be /api/v1 or an HTTP(S) origin ending in /api/v1",
		);
	}
	const local = ["localhost", "127.0.0.1"].includes(url.hostname);
	if (
		!["http:", "https:"].includes(url.protocol) ||
		(url.protocol === "http:" && !local) ||
		url.username ||
		url.password ||
		url.search ||
		url.hash ||
		url.pathname.replace(/\/$/, "") !== "/api/v1"
	) {
		throw new Error(
			"API base URL must be /api/v1 or an HTTP(S) origin ending in /api/v1",
		);
	}
	return `${url.origin}/api/v1`;
}

export const API_BASE_URL = resolveApiBaseUrl(
	import.meta.env.VITE_API_BASE_URL,
);
