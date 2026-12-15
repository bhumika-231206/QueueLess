import { cleanup, render, screen, waitFor } from "@testing-library/react";
import userEvent from "@testing-library/user-event";
import { afterEach, describe, expect, it, vi } from "vitest";
import type { Analytics } from "../src/api/contracts";
import { ApiClientError, createApiClient } from "../src/api/client";
import { api } from "../src/api/instance";
import { App } from "../src/app/App";
import { validatedRange } from "../src/features/operator/range";
import {
	demoLocation,
	operationalLocation,
	staleStatus,
} from "./customerFixtures";

const token = "operator-test-token-with-at-least-32-characters";
const analytics: Analytics = {
	location_id: "demo_canteen",
	source_type: "synthetic",
	window_start: "2026-01-15T12:00:00Z",
	window_end: "2026-01-15T13:00:00Z",
	bucket_minutes: 15,
	measurement_count: 2,
	occupied_bucket_count: 1,
	bucket_count: 4,
	queue_length: { mean: 3, median: 3, maximum: 4 },
	operational_counters: { mean: 3, median: 3, maximum: 3 },
	busy_counters: { mean: 2.5, median: 2.5, maximum: 3 },
	mean_counter_utilization: 0.8333,
	utilization_measurement_count: 2,
	missing_measurement_counts: {
		queue_length: 0,
		operational_counters: 0,
		busy_counters: 0,
	},
	measurement_status_counts: { complete: 2 },
	method_counts: { synthetic_demo: 2 },
	provenance_counts: { "test-provenance": 2 },
	buckets: [
		{
			start: "2026-01-15T12:00:00Z",
			end: "2026-01-15T12:15:00Z",
			measurement_count: 2,
			queue_measurement_count: 2,
			queue_length: { mean: 3, median: 3, maximum: 4 },
		},
		{
			start: "2026-01-15T12:15:00Z",
			end: "2026-01-15T12:30:00Z",
			measurement_count: 0,
			queue_measurement_count: 0,
			queue_length: { mean: null, median: null, maximum: null },
		},
		{
			start: "2026-01-15T12:30:00Z",
			end: "2026-01-15T12:45:00Z",
			measurement_count: 0,
			queue_measurement_count: 0,
			queue_length: { mean: null, median: null, maximum: null },
		},
		{
			start: "2026-01-15T12:45:00Z",
			end: "2026-01-15T13:00:00Z",
			measurement_count: 0,
			queue_measurement_count: 0,
			queue_length: { mean: null, median: null, maximum: null },
		},
	],
	peak_periods: [
		{
			start: "2026-01-15T12:00:00Z",
			end: "2026-01-15T12:15:00Z",
			measurement_count: 2,
			queue_measurement_count: 2,
			queue_length: { mean: 3, median: 3, maximum: 4 },
		},
	],
	time_weighted_queue_length: null,
	actual_wait_minutes: null,
	throughput: null,
	arrival_rate: null,
	statistics_weighting: "per_observation",
	generated_at: "2026-12-15T00:00:00Z",
};

afterEach(() => {
	cleanup();
	vi.restoreAllMocks();
	window.history.replaceState({}, "", "/");
});
function route() {
	window.history.replaceState({}, "", "/operator");
	render(<App />);
}
async function enter(user: ReturnType<typeof userEvent.setup>) {
	await user.type(await screen.findByLabelText("Operator token"), token);
	await user.click(screen.getByRole("button", { name: "Continue securely" }));
}

describe("operator access and analytics", () => {
	it("accepts keyboard-only access submission and keeps the access field labeled", async () => {
		const user = userEvent.setup();
		vi.spyOn(api, "getLocations").mockResolvedValue([demoLocation]);
		vi.spyOn(api, "getAnalytics").mockResolvedValue(analytics);
		route();
		const input = await screen.findByLabelText("Operator token");
		input.focus();
		await user.keyboard(token);
		await user.keyboard("{Enter}");
		expect(
			await screen.findByRole("button", { name: "Exit operator workspace" }),
		).toBeInTheDocument();
	});
	it("keeps a masked token in memory and clears private results on exit", async () => {
		const user = userEvent.setup();
		vi.spyOn(api, "getLocations").mockResolvedValue([demoLocation]);
		const getAnalytics = vi
			.spyOn(api, "getAnalytics")
			.mockResolvedValue(analytics);
		route();
		expect(await screen.findByLabelText("Operator token")).toHaveAttribute(
			"type",
			"password",
		);
		await enter(user);
		expect(
			await screen.findByText(
				"Observed queue history",
				{},
				{ timeout: 10_000 },
			),
		).toBeInTheDocument();
		expect(getAnalytics.mock.calls[0]?.[4]).toBe(token);
		expect(screen.getByText("Synthetic demo only")).toBeInTheDocument();
		expect(screen.getAllByText("Not measured").length).toBeGreaterThan(0);
		await user.click(
			screen.getByRole("button", { name: "Exit operator workspace" }),
		);
		expect(await screen.findByLabelText("Operator token")).toHaveValue("");
		expect(
			screen.queryByText("Observed queue history"),
		).not.toBeInTheDocument();
		await enter(user);
		await waitFor(() => expect(getAnalytics).toHaveBeenCalledTimes(2));
	}, 15_000);

	it("returns to access screen on invalid or disabled tokens", async () => {
		const user = userEvent.setup();
		vi.spyOn(api, "getLocations").mockResolvedValue([demoLocation]);
		vi.spyOn(api, "getAnalytics").mockRejectedValue(
			new ApiClientError("unauthorized", "No", 401),
		);
		route();
		await enter(user);
		expect(
			await screen.findByText("The operator token was not accepted."),
		).toBeInTheDocument();
		expect(screen.getByLabelText("Operator token")).toHaveValue("");
		cleanup();
		vi.restoreAllMocks();
		vi.spyOn(api, "getLocations").mockResolvedValue([demoLocation]);
		vi.spyOn(api, "getAnalytics").mockRejectedValue(
			new ApiClientError("operator_disabled", "No", 403),
		);
		route();
		await enter(user);
		expect(await screen.findByRole("alert")).toHaveTextContent("disabled");
	});

	it("validates bounded UTC ranges before sending analytics", () => {
		expect(
			validatedRange("2026-02-30T12:00", "2026-03-01T12:00", 60),
		).toBeNull();
		expect(
			validatedRange("2026-01-15T12:00", "2026-01-15T12:00", 60),
		).toBeNull();
		expect(
			validatedRange("2026-01-01T00:00", "2026-02-02T00:00", 60),
		).toBeNull();
		expect(
			validatedRange("2026-01-01T00:00", "2026-01-20T00:00", 15),
		).toBeNull();
		expect(validatedRange("2026-01-15T12:00", "2026-01-15T13:00", 15)).toEqual({
			start: "2026-01-15T12:00:00.000Z",
			end: "2026-01-15T13:00:00.000Z",
		});
	});

	it("aborts a pending private analytics request on exit", async () => {
		const user = userEvent.setup();
		let aborted = false;
		vi.spyOn(api, "getLocations").mockResolvedValue([demoLocation]);
		const getAnalytics = vi.spyOn(api, "getAnalytics").mockImplementation(
			(_id, _start, _end, _bucket, _token, options) =>
				new Promise((_resolve, reject) => {
					options?.signal?.addEventListener(
						"abort",
						() => {
							aborted = true;
							reject(new ApiClientError("request_cancelled", "Cancelled"));
						},
						{ once: true },
					);
				}),
		);
		route();
		await enter(user);
		await waitFor(() => expect(getAnalytics).toHaveBeenCalledOnce());
		await user.click(
			screen.getByRole("button", { name: "Exit operator workspace" }),
		);
		await waitFor(() => expect(aborted).toBe(true));
		expect(await screen.findByLabelText("Operator token")).toHaveValue("");
	});

	it("shows empty analytics without synthetic chart values", async () => {
		const user = userEvent.setup();
		vi.spyOn(api, "getLocations").mockResolvedValue([operationalLocation]);
		vi.spyOn(api, "getAnalytics").mockResolvedValue({
			...analytics,
			source_type: "real",
			measurement_count: 0,
			occupied_bucket_count: 0,
			queue_length: { mean: null, median: null, maximum: null },
			mean_counter_utilization: null,
			utilization_measurement_count: 0,
			buckets: [],
			peak_periods: [],
		});
		route();
		await enter(user);
		expect(
			await screen.findByRole("heading", {
				name: "No measurements in this range",
			}),
		).toBeInTheDocument();
		expect(screen.getByText("Real aggregate observations")).toBeInTheDocument();
	});

	it("rejects an analytics source that conflicts with the location kind", async () => {
		const user = userEvent.setup();
		vi.spyOn(api, "getLocations").mockResolvedValue([operationalLocation]);
		vi.spyOn(api, "getAnalytics").mockResolvedValue(analytics);
		route();
		await enter(user);
		expect(
			await screen.findByRole("heading", { name: "Analytics unavailable" }),
		).toBeInTheDocument();
		expect(
			screen.getByText("The server response could not be verified."),
		).toBeInTheDocument();
	});

	it("never offers synthetic demo locations in real ingestion", async () => {
		const user = userEvent.setup();
		vi.spyOn(api, "getLocations").mockResolvedValue([demoLocation]);
		vi.spyOn(api, "getAnalytics").mockResolvedValue(analytics);
		route();
		await enter(user);
		expect(
			await screen.findByText(/No active real location is available/),
		).toBeInTheDocument();
		expect(
			screen.queryByRole("button", { name: "Submit confirmed measurement" }),
		).not.toBeInTheDocument();
	});

	it("validates real aggregate ingestion and requires explicit confirmation", async () => {
		const user = userEvent.setup();
		const saved = staleStatus.latest;
		if (!saved) throw new Error("Test fixture needs a snapshot");
		vi.spyOn(api, "getLocations").mockResolvedValue([
			demoLocation,
			operationalLocation,
		]);
		vi.spyOn(api, "getAnalytics").mockResolvedValue(analytics);
		const post = vi.spyOn(api, "postObservation").mockResolvedValue(saved);
		route();
		await enter(user);
		expect(
			await screen.findByRole("button", {
				name: "Submit confirmed measurement",
			}),
		).toBeDisabled();
		await user.type(screen.getByLabelText("Queue length"), "4");
		await user.type(screen.getByLabelText("Operational counters"), "2");
		await user.type(screen.getByLabelText("Busy counters"), "3");
		await user.type(
			screen.getByLabelText("Anonymous provenance UUID"),
			"e6b2a198-52f4-4e63-8572-6a45c3f22ac1",
		);
		await user.click(screen.getByRole("checkbox"));
		await user.click(
			screen.getByRole("button", { name: "Submit confirmed measurement" }),
		);
		expect(await screen.findByRole("alert")).toHaveTextContent(
			"Busy cannot exceed operational",
		);
		expect(post).not.toHaveBeenCalled();
		await user.clear(screen.getByLabelText("Busy counters"));
		await user.type(screen.getByLabelText("Busy counters"), "1");
		await user.click(
			screen.getByRole("button", { name: "Submit confirmed measurement" }),
		);
		await waitFor(() => expect(post).toHaveBeenCalledOnce());
		expect(post.mock.calls[0]?.[0]).toMatchObject({
			location_id: "campus_hall",
			source_type: "real",
			queue_length: 4,
			operational_counters: 2,
			busy_counters: 1,
		});
		expect(post.mock.calls[0]?.[1]).toBe(token);
		expect(await screen.findByRole("status")).toHaveTextContent(
			"Measurement saved",
		);
	});

	it("shows submission failure without retrying the mutation", async () => {
		const user = userEvent.setup();
		vi.spyOn(api, "getLocations").mockResolvedValue([operationalLocation]);
		vi.spyOn(api, "getAnalytics").mockResolvedValue({
			...analytics,
			source_type: "real",
		});
		const post = vi
			.spyOn(api, "postObservation")
			.mockRejectedValue(
				new ApiClientError("database_unavailable", "Unavailable", 503),
			);
		route();
		await enter(user);
		await screen.findByRole("button", { name: "Submit confirmed measurement" });
		await user.type(
			screen.getByLabelText("Anonymous provenance UUID"),
			"e6b2a198-52f4-4e63-8572-6a45c3f22ac1",
		);
		await user.click(screen.getByRole("checkbox"));
		await user.click(
			screen.getByRole("button", { name: "Submit confirmed measurement" }),
		);
		expect(await screen.findByRole("alert")).toHaveTextContent(
			"temporarily unavailable",
		);
		expect(post).toHaveBeenCalledTimes(1);
	});

	it("clears operator access if ingestion becomes unauthorized", async () => {
		const user = userEvent.setup();
		vi.spyOn(api, "getLocations").mockResolvedValue([operationalLocation]);
		vi.spyOn(api, "getAnalytics").mockResolvedValue({
			...analytics,
			source_type: "real",
		});
		vi.spyOn(api, "postObservation").mockRejectedValue(
			new ApiClientError("unauthorized", "No", 401),
		);
		route();
		await enter(user);
		await screen.findByRole("button", { name: "Submit confirmed measurement" });
		await user.type(
			screen.getByLabelText("Anonymous provenance UUID"),
			"e6b2a198-52f4-4e63-8572-6a45c3f22ac1",
		);
		await user.click(screen.getByRole("checkbox"));
		await user.click(
			screen.getByRole("button", { name: "Submit confirmed measurement" }),
		);
		expect(
			await screen.findByText("The operator token was not accepted."),
		).toBeInTheDocument();
		expect(screen.getByLabelText("Operator token")).toHaveValue("");
	});
});

describe("operator API boundaries", () => {
	it("sends secret only in Authorization and never retries POST", async () => {
		const fetchImpl = vi.fn().mockResolvedValue(
			new Response(
				JSON.stringify({
					code: "database_unavailable",
					message: "Database unavailable",
					request_id: "r1",
				}),
				{ status: 503, headers: { "Content-Type": "application/json" } },
			),
		);
		const client = createApiClient({ fetchImpl, maxGetRetries: 0 });
		await expect(
			client.postObservation(
				{
					observation_id: "a222c913-1b46-4b61-8bf6-95ee58c85fa2",
					location_id: "campus_hall",
					measured_at: "2026-01-15T12:00:00Z",
					queue_length: 4,
					operational_counters: 2,
					busy_counters: 1,
					source_type: "real",
					provenance_ref: "e6b2a198-52f4-4e63-8572-6a45c3f22ac1",
					measurement_method: "manual_count",
				},
				token,
			),
		).rejects.toMatchObject({ status: 503 });
		expect(fetchImpl).toHaveBeenCalledTimes(1);
		const [url, init] = fetchImpl.mock.calls[0] as [string, RequestInit];
		expect(url).not.toContain(token);
		expect(init.headers).toMatchObject({ Authorization: `Bearer ${token}` });
		expect(init.body).not.toContain(token);
	});
});
