import { readFileSync } from "node:fs";
import { resolve } from "node:path";
import { cleanup, render, screen } from "@testing-library/react";
import userEvent from "@testing-library/user-event";
import { afterEach, describe, expect, it, vi } from "vitest";
import { App } from "../src/app/App";
import { research } from "../src/features/research/researchData";

vi.mock("../src/features/research/ResearchCharts", () => ({
	ResearchCharts: () => (
		<div>Verified research chart placeholder for unit test</div>
	),
}));

function readEvidence(name: string) {
	return JSON.parse(readFileSync(resolve("..", "docs", name), "utf8"));
}
const evidence = readEvidence("PHASE3D_EVIDENCE.json");
const phase3b = readEvidence("PHASE3B_EVIDENCE.json");
const phase3c = readEvidence("PHASE3C_EVIDENCE.json");
const dataset = readEvidence("RESEARCH_DATASET_EVIDENCE.json");

afterEach(() => {
	cleanup();
	window.history.replaceState({}, "", "/");
});

describe("frozen research display data", () => {
	it("matches tracked dataset and protocol identities", () => {
		expect(research.dataset.observations).toBe(dataset.actual_observations);
		expect(research.dataset.runs).toBe(dataset.runs);
		expect(research.dataset.configurations).toBe(dataset.configurations);
		expect(research.datasetDigest).toBe(evidence.dataset_logical_digest);
		expect(research.protocolSha256).toBe(evidence.protocol_sha256);
	});
	it("matches validated and protected Y15 metrics without raw outcomes", () => {
		for (const [name, key] of [
			["Queue-state mean", "queue_state"],
			["Workload", "workload"],
			["Random forest", "forest"],
			["XGBoost", "xgboost"],
		] as const) {
			const validation = research.validation.find((row) => row.name === name);
			expect(validation?.mae).toBe(
				Number(
					phase3b.results.validation[key].customer_weighted.mae.toFixed(4),
				),
			);
			const final = research.final.find((row) => row.name.startsWith(name));
			expect(final?.id).toBe(
				Number(
					evidence.results.id.results.point[key].customer_weighted.mae.toFixed(
						4,
					),
				),
			);
			expect(final?.ood).toBe(
				Number(
					evidence.results.ood.results.point[key].customer_weighted.mae.toFixed(
						4,
					),
				),
			);
		}
		expect(research.hybrids[0].validationMae).toBe(
			Number(
				phase3c.hybrids.validation.workload_residual.metrics.customer_weighted.mae.toFixed(
					4,
				),
			),
		);
		expect(research.hybrids[1].validationMae).toBe(
			Number(
				phase3c.hybrids.validation.queue_state_residual.metrics.customer_weighted.mae.toFixed(
					4,
				),
			),
		);
	});
	it("matches interval coverage and horizon ordering evidence", () => {
		expect(research.interval.validation).toBe(
			Number((phase3c.interval.validation.all.coverage * 100).toFixed(2)),
		);
		for (const [split, key] of [
			["ID test", "id"],
			["OOD test", "ood"],
		] as const) {
			const row = research.ordering.find((item) => item.split === split);
			expect(row?.independent).toBe(
				evidence.results[key].results.ordering_violations.independent,
			);
			expect(row?.coherent).toBe(
				evidence.results[key].results.ordering_violations.coherent,
			);
			expect(research.interval[key]).toBe(
				Number(
					(evidence.results[key].results.interval.coverage * 100).toFixed(2),
				),
			);
		}
	});
});

describe("research page", () => {
	it("separates validation and protected synthetic findings with limitations", async () => {
		window.history.replaceState({}, "", "/research");
		render(<App />);
		expect(
			await screen.findByRole("heading", {
				name: /Know what the models can say/,
			}),
		).toBeInTheDocument();
		expect(
			screen.getByText(/Neither hybrid improved standalone XGBoost MAE/),
		).toBeInTheDocument();
		expect(
			screen.getByText(/no campus pilot or real-world predictive accuracy/),
		).toBeInTheDocument();
		expect(screen.getByText("docs/PHASE3D_EVIDENCE.json")).toBeInTheDocument();
		expect(document.title).toBe("Research transparency | QueueLess");
	});
	it("offers a keyboard-operable mobile navigation control", async () => {
		const user = userEvent.setup();
		render(<App />);
		const open = screen.getByRole("button", { name: "Open navigation" });
		open.focus();
		await user.keyboard("{Enter}");
		expect(
			screen.getByRole("button", { name: "Close navigation" }),
		).toHaveAttribute("aria-expanded", "true");
		await user.click(screen.getByRole("link", { name: "Research" }));
		expect(
			screen.getByRole("button", { name: "Open navigation" }),
		).toHaveAttribute("aria-expanded", "false");
	});
});
