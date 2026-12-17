import { cleanup, render, screen } from "@testing-library/react";
import userEvent from "@testing-library/user-event";
import { afterEach, describe, expect, it, vi } from "vitest";
import { PortfolioApp, repositoryUrl } from "../src/portfolio/PortfolioApp";
import { ScenarioExplorer } from "../src/portfolio/ScenarioExplorer";
import {
	loadPortfolioFixture,
	parsePortfolioFixture,
	scenarioFamilies,
} from "../src/portfolio/data";
import { predictionFixture } from "./customerFixtures";

const modelResponse = {
	...predictionFixture,
	standalone_xgboost: {
		...predictionFixture.standalone_xgboost,
		model_id: "phase3b_v1_standalone_xgboost",
	},
	interval: {
		...predictionFixture.interval,
		point_model_id: "phase3c_stage3_v1_interval_point",
	},
	limitations: ["one", "two", "three", "four", "five"],
};

function controlledFixture() {
	return parsePortfolioFixture({
		schema_version: "portfolio_predictions_v1",
		generator_version: "phase8b1_v1",
		source_type: "synthetic_curated",
		items: scenarioFamilies.map((family, index) => ({
			scenario_family: family,
			scenario_configuration_fingerprint: "a".repeat(64),
			input_kind: "curated_fictional_arrival_state",
			simulation_seed: null,
			request: {
				arrival_time: "2026-01-15T12:00:00Z",
				queue_length_at_arrival: index,
				active_counters: 3,
				busy_counters_at_arrival: 2,
			},
			response:
				index === 0
					? modelResponse
					: {
							...modelResponse,
							service_probabilities: null,
							probability_availability: {
								status: "withheld",
								reason: "standalone_point_incompatible",
							},
							standalone_probability_consistency: {
								status: "incompatible",
								reason: "point_probability_disagreement",
							},
						},
		})),
	});
}

afterEach(() => {
	cleanup();
	vi.restoreAllMocks();
	window.location.hash = "";
});

describe("static portfolio mode", () => {
	it("validates all seven families and rejects incompatible files", () => {
		const fixture = controlledFixture();
		expect(fixture.items).toHaveLength(7);
		for (const family of scenarioFamilies)
			expect(
				fixture.items.some((item) => item.scenario_family === family),
			).toBe(true);
		expect(() =>
			parsePortfolioFixture({ ...fixture, schema_version: "other" }),
		).toThrow();
		expect(() =>
			parsePortfolioFixture({ ...fixture, items: fixture.items.slice(1) }),
		).toThrow();
		expect(() =>
			parsePortfolioFixture({
				...fixture,
				items: [fixture.items[0], ...fixture.items.slice(0, 6)],
			}),
		).toThrow();
	});

	it("rejects missing, malformed and checksum-mismatched fixture responses", async () => {
		const missing = vi.fn(
			async () => new Response("", { status: 404 }),
		) as unknown as typeof fetch;
		await expect(loadPortfolioFixture(missing)).rejects.toThrow(/unavailable/);
		const malformed = vi.fn(
			async () => new Response("{bad", { status: 200 }),
		) as unknown as typeof fetch;
		await expect(
			loadPortfolioFixture(
				malformed,
				async () =>
					"054a9a89366ebdedeb24ef5f9869e2884baf1d2205ea3648054fa6d90c120135",
			),
		).rejects.toThrow(/integrity or schema/);
		const wrongHash = vi.fn(
			async () => new Response("{}", { status: 200 }),
		) as unknown as typeof fetch;
		await expect(
			loadPortfolioFixture(wrongHash, async () => "0".repeat(64)),
		).rejects.toThrow(/integrity or schema/);
	});

	it("shows available probabilities and separate interval identity", async () => {
		render(<ScenarioExplorer load={async () => controlledFixture()} />);
		expect(
			await screen.findByRole("heading", { name: "Normal weekday" }),
		).toBeInTheDocument();
		expect(screen.getAllByRole("progressbar")).toHaveLength(3);
		expect(
			screen.getByText(/phase3c_stage3_v1_interval_point/),
		).toBeInTheDocument();
		expect(
			screen.getByText(/not an unrestricted waiting time/),
		).toBeInTheDocument();
	});

	it("navigates all seven fixed examples and never renders withheld probabilities as zero", async () => {
		const user = userEvent.setup();
		render(<ScenarioExplorer load={async () => controlledFixture()} />);
		await screen.findByRole("heading", { name: "Normal weekday" });
		for (const label of [
			"Lunch rush",
			"Quiet afternoon",
			"Arrival burst",
			"Counter breakdown",
			"Understaffing",
			"Weekend",
		]) {
			await user.click(screen.getByRole("button", { name: label }));
			expect(screen.getByRole("heading", { name: label })).toBeInTheDocument();
			expect(
				screen.getByText(/standalone_point_incompatible/),
			).toBeInTheDocument();
			expect(screen.queryByRole("progressbar")).not.toBeInTheDocument();
		}
	});

	it("shows a controlled error without fallback predictions", async () => {
		render(
			<ScenarioExplorer
				load={async () => {
					throw new Error("The synthetic example file is incompatible.");
				}}
			/>,
		);
		expect(await screen.findByRole("alert")).toHaveTextContent(/incompatible/);
		expect(
			screen.queryByText(/Restricted Y15 prediction/),
		).not.toBeInTheDocument();
	});

	it("keeps operator routes and API controls outside the portfolio shell", async () => {
		const fetchSpy = vi.spyOn(globalThis, "fetch");
		window.location.hash = "#/operator";
		render(<PortfolioApp />);
		expect(
			screen.getByRole("heading", { name: "This page is unavailable." }),
		).toBeInTheDocument();
		expect(screen.queryByLabelText("Operator token")).not.toBeInTheDocument();
		expect(
			screen.queryByRole("link", { name: "Operator" }),
		).not.toBeInTheDocument();
		expect(fetchSpy).not.toHaveBeenCalled();
	});

	it("supports responsive navigation and rejects invented repository URLs", async () => {
		const user = userEvent.setup();
		render(<PortfolioApp />);
		const menu = screen.getByRole("button", { name: "Open navigation" });
		await user.click(menu);
		expect(menu).toHaveAttribute("aria-expanded", "true");
		expect(
			screen.getByRole("link", { name: "Explore scenarios" }),
		).toHaveAttribute("href", "#/dashboard");
		expect(repositoryUrl("https://github.com/owner/repository")).toBe(
			"https://github.com/owner/repository",
		);
		expect(repositoryUrl("https://example.com/owner/repository")).toBeNull();
	});
});
