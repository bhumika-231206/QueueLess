import { z } from "zod";
import { API_BASE_URL, resolveApiBaseUrl } from "./config";
import {
	apiErrorSchema,
	aggregateObservationRequestSchema,
	aggregateObservationSchema,
	analyticsSchema,
	batchPredictionRequestSchema,
	batchPredictionSchema,
	healthSchema,
	locationSchema,
	locationsSchema,
	modelMetadataSchema,
	predictionRequestSchema,
	predictionSchema,
	queueStatusSchema,
} from "./contracts";

export class ApiClientError extends Error {
	constructor(
		public readonly code: string,
		message: string,
		public readonly status?: number,
		public readonly requestId?: string,
	) {
		super(message);
		this.name = "ApiClientError";
	}
}

type ClientOptions = {
	baseUrl?: string;
	fetchImpl?: typeof fetch;
	timeoutMs?: number;
	maxGetRetries?: number;
	retryDelayMs?: number;
};
type RequestOptions = { signal?: AbortSignal; operatorToken?: string };
const retryableStatus = new Set([502, 503, 504]);

async function pause(ms: number, signal?: AbortSignal): Promise<void> {
	if (signal?.aborted)
		throw new ApiClientError("request_cancelled", "Request cancelled");
	await new Promise<void>((resolve, reject) => {
		const timer = setTimeout(() => {
			signal?.removeEventListener("abort", abort);
			resolve();
		}, ms);
		function abort() {
			clearTimeout(timer);
			reject(new ApiClientError("request_cancelled", "Request cancelled"));
		}
		signal?.addEventListener("abort", abort, { once: true });
	});
}

export function createApiClient(options: ClientOptions = {}) {
	const baseUrl = resolveApiBaseUrl(options.baseUrl ?? API_BASE_URL);
	const fetchImpl = options.fetchImpl ?? fetch;
	const timeoutMs = options.timeoutMs ?? 10_000;
	const maxGetRetries = options.maxGetRetries ?? 1;
	const retryDelayMs = options.retryDelayMs ?? 250;
	if (
		!Number.isInteger(timeoutMs) ||
		timeoutMs < 1 ||
		timeoutMs > 60_000 ||
		!Number.isInteger(maxGetRetries) ||
		maxGetRetries < 0 ||
		maxGetRetries > 2 ||
		!Number.isInteger(retryDelayMs) ||
		retryDelayMs < 0 ||
		retryDelayMs > 5_000
	) {
		throw new Error("Invalid API client timeout or retry configuration");
	}

	async function request<S extends z.ZodType>(
		method: "GET" | "POST",
		path: string,
		schema: S,
		body?: unknown,
		requestOptions: RequestOptions = {},
	): Promise<z.infer<S>> {
		if (!path.startsWith("/") || path.startsWith("//"))
			throw new Error("API path must be relative to the versioned base");
		const maxAttempts = method === "GET" ? maxGetRetries + 1 : 1;
		for (let attempt = 0; attempt < maxAttempts; attempt += 1) {
			if (requestOptions.signal?.aborted)
				throw new ApiClientError("request_cancelled", "Request cancelled");
			const controller = new AbortController();
			let timedOut = false;
			const timeout = setTimeout(() => {
				timedOut = true;
				controller.abort();
			}, timeoutMs);
			const cancel = () => controller.abort();
			requestOptions.signal?.addEventListener("abort", cancel, { once: true });
			try {
				const response = await fetchImpl(`${baseUrl}${path}`, {
					method,
					headers: {
						Accept: "application/json",
						...(body === undefined
							? {}
							: { "Content-Type": "application/json" }),
						...(requestOptions.operatorToken
							? { Authorization: `Bearer ${requestOptions.operatorToken}` }
							: {}),
					},
					body: body === undefined ? undefined : JSON.stringify(body),
					signal: controller.signal,
				});
				if (!response.ok) {
					let envelope: unknown;
					try {
						envelope = await response.json();
					} catch {
						envelope = undefined;
					}
					const parsed = apiErrorSchema.safeParse(envelope);
					const error = new ApiClientError(
						parsed.success ? parsed.data.code : "http_error",
						parsed.success ? parsed.data.message : `HTTP ${response.status}`,
						response.status,
						parsed.success
							? parsed.data.request_id
							: (response.headers.get("x-request-id") ?? undefined),
					);
					if (
						method === "GET" &&
						attempt + 1 < maxAttempts &&
						retryableStatus.has(response.status)
					) {
						await pause(retryDelayMs, requestOptions.signal);
						continue;
					}
					throw error;
				}
				let payload: unknown;
				try {
					payload = await response.json();
				} catch {
					throw new ApiClientError(
						"invalid_response",
						"API returned invalid JSON",
						response.status,
					);
				}
				const parsed = schema.safeParse(payload);
				if (!parsed.success)
					throw new ApiClientError(
						"invalid_response",
						"API response did not match its contract",
						response.status,
					);
				return parsed.data;
			} catch (error) {
				if (requestOptions.signal?.aborted)
					throw new ApiClientError("request_cancelled", "Request cancelled");
				if (timedOut) {
					if (method === "GET" && attempt + 1 < maxAttempts) {
						await pause(retryDelayMs, requestOptions.signal);
						continue;
					}
					throw new ApiClientError("timeout", "API request timed out");
				}
				if (error instanceof ApiClientError) throw error;
				if (method === "GET" && attempt + 1 < maxAttempts) {
					await pause(retryDelayMs, requestOptions.signal);
					continue;
				}
				throw new ApiClientError("network_error", "API connection unavailable");
			} finally {
				clearTimeout(timeout);
				requestOptions.signal?.removeEventListener("abort", cancel);
			}
		}
		throw new ApiClientError("network_error", "API connection unavailable");
	}

	return {
		getHealth: (options?: RequestOptions) =>
			request("GET", "/health", healthSchema, undefined, options),
		getReadiness: (options?: RequestOptions) =>
			request(
				"GET",
				"/ready",
				z.object({
					status: z.literal("ready"),
					model_available: z.literal(true),
					database_available: z.literal(true),
				}),
				undefined,
				options,
			),
		getLocations: (options?: RequestOptions) =>
			request("GET", "/locations", locationsSchema, undefined, options),
		getLocation: (id: string, options?: RequestOptions) =>
			request(
				"GET",
				`/locations/${encodeURIComponent(id)}`,
				locationSchema,
				undefined,
				options,
			),
		getQueueStatus: (id: string, options?: RequestOptions) =>
			request(
				"GET",
				`/locations/${encodeURIComponent(id)}/queue-status`,
				queueStatusSchema,
				undefined,
				options,
			),
		getModelMetadata: (options?: RequestOptions) =>
			request(
				"GET",
				"/models/metadata",
				modelMetadataSchema,
				undefined,
				options,
			),
		getAnalytics: (
			id: string,
			start: string,
			end: string,
			bucketMinutes: 15 | 30 | 60,
			operatorToken: string,
			options?: RequestOptions,
		) => {
			if (!id || !operatorToken || ![15, 30, 60].includes(bucketMinutes))
				throw new ApiClientError(
					"invalid_request",
					"Invalid analytics request",
				);
			const params = new URLSearchParams({
				start,
				end,
				bucket_minutes: String(bucketMinutes),
			});
			return request(
				"GET",
				`/locations/${encodeURIComponent(id)}/analytics?${params.toString()}`,
				analyticsSchema,
				undefined,
				{ ...options, operatorToken },
			);
		},
		postObservation: (
			input: unknown,
			operatorToken: string,
			options?: RequestOptions,
		) => {
			const parsed = aggregateObservationRequestSchema.safeParse(input);
			if (!parsed.success || !operatorToken)
				throw new ApiClientError(
					"invalid_request",
					"Aggregate measurement does not match the API contract",
				);
			return request(
				"POST",
				"/observations",
				aggregateObservationSchema,
				parsed.data,
				{ ...options, operatorToken },
			);
		},
		predictCurrent: async (input: unknown, options?: RequestOptions) => {
			const parsed = predictionRequestSchema.safeParse(input);
			if (!parsed.success)
				throw new ApiClientError(
					"invalid_request",
					"Current-arrival input does not match the API contract",
				);
			return request(
				"POST",
				"/predictions/current",
				predictionSchema,
				parsed.data,
				options,
			);
		},
		predictBatch: async (input: unknown, options?: RequestOptions) => {
			const parsed = batchPredictionRequestSchema.safeParse(input);
			if (!parsed.success)
				throw new ApiClientError(
					"invalid_request",
					"Batch input does not match the API contract",
				);
			return request(
				"POST",
				"/predictions/current/batch",
				batchPredictionSchema,
				parsed.data,
				options,
			);
		},
	};
}
