import { cleanup, render, screen, waitFor } from "@testing-library/react";
import userEvent from "@testing-library/user-event";
import { afterEach, describe, expect, it, vi } from "vitest";
import { ApiClientError } from "../src/api/client";
import { api } from "../src/api/instance";
import { App } from "../src/app/App";
import { loadStatusesBounded } from "../src/features/customer/queries";
import {
	demoLocation,
	demoStatus,
	operationalLocation,
	predictionFixture,
	staleStatus,
} from "./customerFixtures";

afterEach(() => {
	cleanup();
	vi.restoreAllMocks();
	window.history.replaceState({}, "", "/");
});
function route(path: string) {
	window.history.replaceState({}, "", path);
	render(<App />);
}

describe("landing and location discovery", () => {
	it("shows sourced synthetic results and an explore CTA without live claims", () => {
		route("/");
		expect(
			screen.getByRole("heading", { name: /Know before you go/ }),
		).toBeInTheDocument();
		expect(
			screen.getByRole("link", { name: /Explore locations/ }),
		).toHaveAttribute("href", "/dashboard");
		expect(screen.getByText(/0\.5089/)).toBeInTheDocument();
		expect(screen.getByText(/0\.5605/)).toBeInTheDocument();
		expect(
			screen.getByText(/do not establish real-world predictive accuracy/),
		).toBeInTheDocument();
	});

	it("loads actual API locations, supports search and source filtering", async () => {
		const user = userEvent.setup();
		vi.spyOn(api, "getLocations").mockResolvedValue([
			demoLocation,
			operationalLocation,
		]);
		vi.spyOn(api, "getQueueStatus").mockImplementation(async (id) =>
			id === demoLocation.location_id ? demoStatus : staleStatus,
		);
		route("/dashboard");
		expect(
			await screen.findByText("Fictional Campus Canteen (Synthetic Demo)"),
		).toBeInTheDocument();
		expect(screen.getByText("Campus Hall Test Fixture")).toBeInTheDocument();
		expect(await screen.findByText("Stale measurement")).toBeInTheDocument();
		await user.type(screen.getByLabelText("Search locations"), "canteen");
		expect(
			screen.queryByText("Campus Hall Test Fixture"),
		).not.toBeInTheDocument();
		await user.clear(screen.getByLabelText("Search locations"));
		await user.selectOptions(screen.getByLabelText("Source"), "synthetic_demo");
		expect(
			screen.queryByText("Campus Hall Test Fixture"),
		).not.toBeInTheDocument();
		expect(screen.getByText("Synthetic demonstration")).toBeInTheDocument();
	});

	it("shows empty and backend failure states without inserting a demo location", async () => {
		vi.spyOn(api, "getLocations").mockResolvedValue([]);
		route("/dashboard");
		expect(
			await screen.findByRole("heading", { name: "No locations yet" }),
		).toBeInTheDocument();
		cleanup();
		vi.restoreAllMocks();
		vi.spyOn(api, "getLocations").mockRejectedValue(
			new ApiClientError("database_unavailable", "Database unavailable", 503),
		);
		route("/dashboard");
		expect(await screen.findByRole("alert")).toHaveTextContent(
			"temporarily unavailable",
		);
	});

	it("limits concurrent status requests to four", async () => {
		let active = 0;
		let maximum = 0;
		vi.spyOn(api, "getQueueStatus").mockImplementation(async () => {
			active += 1;
			maximum = Math.max(maximum, active);
			await new Promise((resolve) => setTimeout(resolve, 2));
			active -= 1;
			return demoStatus;
		});
		const locations = Array.from({ length: 11 }, (_, index) => ({
			...demoLocation,
			location_id: `demo_${index}`,
		}));
		const result = await loadStatusesBounded(
			locations,
			new AbortController().signal,
		);
		expect(Object.keys(result)).toHaveLength(11);
		expect(maximum).toBeLessThanOrEqual(4);
	});
});

describe("location and prediction", () => {
	it("renders stale and partially missing measurements as unknown", async () => {
		vi.spyOn(api, "getLocation").mockResolvedValue(operationalLocation);
		vi.spyOn(api, "getQueueStatus").mockResolvedValue(staleStatus);
		route("/locations/campus_hall");
		expect(await screen.findByText("Stale measurement")).toBeInTheDocument();
		expect(screen.getAllByText("Not measured").length).toBeGreaterThan(0);
		expect(screen.getByText(/Not measured: busy counters/)).toBeInTheDocument();
		expect(screen.getByText(/This is an older reading/)).toBeInTheDocument();
		expect(screen.getByText(/Reference:/)).toHaveTextContent(
			staleStatus.latest?.provenance_ref ?? "",
		);
	});

	it("requires explicit action and keeps restricted Y15 separate from its interval model", async () => {
		const user = userEvent.setup();
		vi.spyOn(api, "getLocation").mockResolvedValue(demoLocation);
		vi.spyOn(api, "getQueueStatus").mockResolvedValue(demoStatus);
		const predict = vi
			.spyOn(api, "predictCurrent")
			.mockResolvedValue(predictionFixture);
		route("/locations/demo_canteen");
		const action = await screen.findByRole("button", {
			name: /Estimate for measured state/,
		});
		expect(predict).not.toHaveBeenCalled();
		expect(screen.getByText(/Fictional demo data/)).toBeInTheDocument();
		await user.click(action);
		await waitFor(() => expect(predict).toHaveBeenCalledOnce());
		expect(predict.mock.calls[0]?.[0]).toMatchObject({
			arrival_time: demoStatus.latest?.measured_at,
			queue_length_at_arrival: 4,
			active_counters: 3,
			busy_counters_at_arrival: 3,
		});
		expect(
			await screen.findByText(/Standalone XGBoost · restricted Y15/),
		).toBeInTheDocument();
		expect(screen.getByText(/6\.5/)).toBeInTheDocument();
		expect(screen.getByText(/4\.8/)).toBeInTheDocument();
		expect(screen.getByText(/3\.2–6\.4 min/)).toBeInTheDocument();
		expect(
			screen.getByText(/bounds do not apply to standalone XGBoost/),
		).toBeInTheDocument();
		const bars = screen.getAllByRole("progressbar");
		expect(bars).toHaveLength(3);
		expect(
			bars.map((bar) => Number(bar.getAttribute("aria-valuenow"))),
		).toEqual([50, 80, 90]);
		expect(
			screen.getByText(/No individual interval guarantee/),
		).toBeInTheDocument();
	});
	it("shows withheld probabilities as unavailable without hiding separate point models", async () => {
		const user = userEvent.setup();
		vi.spyOn(api, "getLocation").mockResolvedValue(demoLocation);
		vi.spyOn(api, "getQueueStatus").mockResolvedValue(demoStatus);
		vi.spyOn(api, "predictCurrent").mockResolvedValue({
			...predictionFixture,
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
		});
		route("/locations/demo_canteen");
		await user.click(
			await screen.findByRole("button", {
				name: /Estimate for measured state/,
			}),
		);
		expect(
			await screen.findByText(
				/Unavailable: the independently trained service probability model/,
			),
		).toBeInTheDocument();
		expect(screen.queryAllByRole("progressbar")).toHaveLength(0);
		expect(
			screen.getByText(/The separate interval point also disagrees/),
		).toBeInTheDocument();
		expect(screen.getByText(/6\.5/)).toBeInTheDocument();
	});

	it("drops a displayed prediction when its source snapshot changes", async () => {
		const user = userEvent.setup();
		const latest = demoStatus.latest;
		if (!latest) throw new Error("Test fixture needs a snapshot");
		const updated = {
			...demoStatus,
			latest: {
				...latest,
				observation_id: "a222c913-1b46-4b61-8bf6-95ee58c85fa2",
				queue_length: 5,
			},
		};
		vi.spyOn(api, "getLocation").mockResolvedValue(demoLocation);
		vi.spyOn(api, "getQueueStatus")
			.mockResolvedValueOnce(demoStatus)
			.mockResolvedValue(updated);
		vi.spyOn(api, "predictCurrent").mockResolvedValue(predictionFixture);
		route("/locations/demo_canteen");
		await user.click(
			await screen.findByRole("button", {
				name: /Estimate for measured state/,
			}),
		);
		expect(
			await screen.findByText(/Standalone XGBoost · restricted Y15/),
		).toBeInTheDocument();
		await user.click(
			screen.getByRole("button", { name: "Refresh measurement" }),
		);
		await waitFor(() =>
			expect(
				screen.getByText(/Queue 5; operational counters/),
			).toBeInTheDocument(),
		);
		expect(
			screen.queryByText(/Standalone XGBoost · restricted Y15/),
		).not.toBeInTheDocument();
	});

	it("handles missing queue data and prediction service failures", async () => {
		const user = userEvent.setup();
		const latest = demoStatus.latest;
		if (!latest) throw new Error("Test fixture needs a snapshot");
		vi.spyOn(api, "getLocation").mockResolvedValue(demoLocation);
		vi.spyOn(api, "getQueueStatus").mockResolvedValue({
			...demoStatus,
			freshness_status: "missing",
			missing_measurements: ["queue_length"],
			latest: { ...latest, queue_length: null, measurement_status: "partial" },
		});
		route("/locations/demo_canteen");
		expect(
			await screen.findByRole("button", {
				name: /Estimate for measured state/,
			}),
		).toBeDisabled();
		cleanup();
		vi.restoreAllMocks();
		vi.spyOn(api, "getLocation").mockResolvedValue(demoLocation);
		vi.spyOn(api, "getQueueStatus").mockResolvedValue(demoStatus);
		vi.spyOn(api, "predictCurrent").mockRejectedValue(
			new ApiClientError("model_unavailable", "Unavailable", 503),
		);
		route("/locations/demo_canteen");
		await user.click(
			await screen.findByRole("button", {
				name: /Estimate for measured state/,
			}),
		);
		expect(await screen.findByRole("alert")).toHaveTextContent(
			"temporarily unavailable",
		);
	});
});
