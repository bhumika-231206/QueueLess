import { cleanup, render, screen } from "@testing-library/react";
import userEvent from "@testing-library/user-event";
import { afterEach, describe, expect, it } from "vitest";
import { vi } from "vitest";
import { App } from "../src/app/App";
import { api } from "../src/api/instance";

afterEach(() => {
	cleanup();
	vi.restoreAllMocks();
	window.history.replaceState({}, "", "/");
});

describe("Phase 5A route shells", () => {
	it("renders the brand, skip link and honest home state", () => {
		render(<App />);
		expect(
			screen.getByRole("heading", { name: "Know before you go." }),
		).toBeInTheDocument();
		expect(
			screen.getByRole("link", { name: "Skip to content" }),
		).toHaveAttribute("href", "#main-content");
		expect(
			screen.getByText(
				/These figures do not establish real-world predictive accuracy/,
			),
		).toBeInTheDocument();
		expect(
			screen.getByRole("navigation", { name: "Primary navigation" }),
		).toBeInTheDocument();
	});

	it("navigates to the customer dashboard and research route", async () => {
		vi.spyOn(api, "getLocations").mockResolvedValue([]);
		const user = userEvent.setup();
		render(<App />);
		await user.click(screen.getByRole("link", { name: "Dashboard" }));
		expect(
			screen.getByRole("heading", { name: "See the queue, with context." }),
		).toBeInTheDocument();
		await user.click(screen.getByRole("link", { name: "Research" }));
		expect(
			await screen.findByRole(
				"heading",
				{
					name: /Know what the models can say/,
				},
				{ timeout: 10_000 },
			),
		).toBeInTheDocument();
	}, 15_000);

	it("renders an accessible not-found page", () => {
		window.history.replaceState({}, "", "/missing-page");
		render(<App />);
		expect(
			screen.getByRole("heading", { name: "That route is not available." }),
		).toBeInTheDocument();
		expect(
			screen.getByRole("link", { name: /Return to QueueLess home/ }),
		).toHaveAttribute("href", "/");
	});
});
