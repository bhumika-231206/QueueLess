import { describe, expect, it, vi } from "vitest";
import { ApiClientError, createApiClient } from "../src/api/client";
import { resolveApiBaseUrl } from "../src/api/config";
import {
	analyticsSchema,
	predictionRequestSchema,
	predictionSchema,
	queueStatusSchema,
} from "../src/api/contracts";
import { resolveProxyTarget } from "../vite.config";

function json(body: unknown, status = 200): Response {
	return new Response(JSON.stringify(body), {
		status,
		headers: { "Content-Type": "application/json", "X-Request-ID": "test-id" },
	});
}
const input = {
	arrival_time: "2026-12-15T12:00:00Z",
	queue_length_at_arrival: 2,
	active_counters: 3,
	busy_counters_at_arrival: 2,
};

describe("API configuration and transport", () => {
	it("validates relative and absolute API URLs and local proxy ports", () => {
		expect(resolveApiBaseUrl(undefined)).toBe("/api/v1");
		expect(resolveApiBaseUrl("http://127.0.0.1:8001/api/v1/")).toBe(
			"http://127.0.0.1:8001/api/v1",
		);
		expect(() =>
			resolveApiBaseUrl("https://user:secret@example.com/api/v1"),
		).toThrow();
		expect(() => resolveApiBaseUrl("http://example.com/api/v1")).toThrow();
		expect(resolveProxyTarget("http://127.0.0.1:8001")).toBe(
			"http://127.0.0.1:8001",
		);
		expect(() => resolveProxyTarget("https://remote.example:8000")).toThrow();
	});

	it("parses the real health contract", async () => {
		const fetchMock = vi.fn().mockResolvedValue(json({ status: "alive" }));
		const result = await createApiClient({ fetchImpl: fetchMock }).getHealth();
		expect(result.status).toBe("alive");
		expect(fetchMock.mock.calls[0]?.[0]).toBe("/api/v1/health");
	});

	it("rejects malformed successful responses without inventing data", async () => {
		const client = createApiClient({
			fetchImpl: vi.fn().mockResolvedValue(json({ status: "ready" })),
		});
		await expect(client.getHealth()).rejects.toMatchObject({
			code: "invalid_response",
		});
	});

	it("keeps API error codes and request IDs but not raw internals", async () => {
		const fetchMock = vi.fn().mockResolvedValue(
			json(
				{
					code: "database_unavailable",
					message: "Database unavailable",
					request_id: "abc",
				},
				503,
			),
		);
		const client = createApiClient({ fetchImpl: fetchMock, maxGetRetries: 0 });
		await expect(client.getLocations()).rejects.toMatchObject({
			code: "database_unavailable",
			status: 503,
			requestId: "abc",
		});
	});

	it("retries transient GET once and never automatically retries POST", async () => {
		const fetchMock = vi
			.fn()
			.mockResolvedValueOnce(
				json({ code: "not_ready", message: "Try later", request_id: "a" }, 503),
			)
			.mockResolvedValueOnce(json({ status: "alive" }));
		const client = createApiClient({ fetchImpl: fetchMock, retryDelayMs: 0 });
		expect((await client.getHealth()).status).toBe("alive");
		expect(fetchMock).toHaveBeenCalledTimes(2);
		const postMock = vi.fn().mockResolvedValue(
			json(
				{
					code: "model_unavailable",
					message: "Unavailable",
					request_id: "b",
				},
				503,
			),
		);
		await expect(
			createApiClient({ fetchImpl: postMock }).predictCurrent(input),
		).rejects.toBeInstanceOf(ApiClientError);
		expect(postMock).toHaveBeenCalledTimes(1);
	});

	it("cancels requests and enforces a timeout", async () => {
		const hanging = vi.fn(
			(_url: string, init: RequestInit) =>
				new Promise<Response>((_resolve, reject) => {
					init.signal?.addEventListener(
						"abort",
						() => reject(new DOMException("Aborted", "AbortError")),
						{ once: true },
					);
				}),
		) as unknown as typeof fetch;
		const client = createApiClient({
			fetchImpl: hanging,
			timeoutMs: 10,
			maxGetRetries: 0,
		});
		await expect(client.getHealth()).rejects.toMatchObject({ code: "timeout" });
		const controller = new AbortController();
		controller.abort();
		await expect(
			client.getHealth({ signal: controller.signal }),
		).rejects.toMatchObject({ code: "request_cancelled" });
		const inFlight = new AbortController();
		const pending = client.getHealth({ signal: inFlight.signal });
		inFlight.abort();
		await expect(pending).rejects.toMatchObject({ code: "request_cancelled" });
	});
});

describe("versioned response contracts", () => {
	it("rejects inconsistent counters and non-UTC input", () => {
		expect(
			predictionRequestSchema.safeParse({
				...input,
				busy_counters_at_arrival: 4,
			}).success,
		).toBe(false);
		expect(
			predictionRequestSchema.safeParse({
				...input,
				arrival_time: "2026-12-15T17:30:00+05:30",
			}).success,
		).toBe(false);
	});

	it("does not send an invalid prediction request", async () => {
		const fetchMock = vi.fn();
		const client = createApiClient({ fetchImpl: fetchMock });
		await expect(
			client.predictCurrent({ ...input, busy_counters_at_arrival: 9 }),
		).rejects.toMatchObject({ code: "invalid_request" });
		expect(fetchMock).not.toHaveBeenCalled();
	});

	it("rejects unsupported prediction semantics and fabricated observation values", () => {
		expect(
			predictionSchema.safeParse({ target: "unrestricted_wait" }).success,
		).toBe(false);
		expect(
			queueStatusSchema.safeParse({
				latest: { queue_length: 0 },
				freshness_status: "fresh",
			}).success,
		).toBe(false);
		expect(
			analyticsSchema.safeParse({
				queue_length: { mean: 0 },
				time_weighted_queue_length: 0,
			}).success,
		).toBe(false);
	});
	it("requires explicit unavailable probability values and rejects inconsistent available values", () => {
		const valid = {
			prediction_available: true,
			target: "restricted_wait_minutes_15",
			unrestricted_wait_minutes: null,
			standalone_xgboost: {
				model_id: "xgb",
				artifact_sha256: "a".repeat(64),
				restricted_wait_minutes_15: 6.5,
			},
			interval: {
				point_model_id: "interval",
				artifact_sha256: "b".repeat(64),
				point_restricted_wait_minutes_15: 4.8,
				lower_minutes: 3.2,
				upper_minutes: 6.4,
				nominal_coverage: 0.9,
			},
			service_probabilities: null,
			probability_availability: {
				status: "withheld",
				reason: "standalone_point_incompatible",
			},
			standalone_probability_consistency: {
				status: "incompatible",
				reason: "point_probability_disagreement",
			},
			interval_probability_consistency: {
				status: "incompatible",
				reason: "point_probability_disagreement",
			},
			feature_version: "arrival_ml_v1",
			missing_measurements: [],
			limitations: [],
			source_scope: "synthetic_research",
		};
		expect(predictionSchema.safeParse(valid).success).toBe(true);
		expect(
			predictionSchema.safeParse({
				...valid,
				probability_availability: { status: "available", reason: null },
			}).success,
		).toBe(false);
		expect(
			predictionSchema.safeParse({
				...valid,
				service_probabilities: {
					model_id: "survival",
					artifact_sha256: "c".repeat(64),
					service_within_5: 0.01,
					service_within_15: 0.02,
					service_within_30: 0.03,
				},
				probability_availability: { status: "available", reason: null },
			}).success,
		).toBe(false);
	});
});
