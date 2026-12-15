import { cleanup, fireEvent, render, screen } from "@testing-library/react";
import { afterEach, expect, it, vi } from "vitest";
import {
	Button,
	EmptyState,
	ErrorState,
	LoadingState,
	StatusIndicator,
} from "../src/components/ui";

afterEach(cleanup);

it("keeps controls keyboard accessible and disabled buttons inactive", () => {
	const action = vi.fn();
	render(
		<Button onClick={action} disabled>
			Continue
		</Button>,
	);
	const button = screen.getByRole("button", { name: "Continue" });
	expect(button).toBeDisabled();
	fireEvent.click(button);
	expect(action).not.toHaveBeenCalled();
});

it("distinguishes loading, empty, warning and error states", () => {
	const retry = vi.fn();
	render(
		<>
			<LoadingState label="Loading locations" />
			<EmptyState
				title="No locations"
				description="No measurements are available."
			/>
			<ErrorState description="Database unavailable" onRetry={retry} />
			<StatusIndicator tone="warning">Stale</StatusIndicator>
		</>,
	);
	expect(screen.getByRole("status")).toHaveTextContent("Loading locations");
	expect(
		screen.getByRole("heading", { name: "No locations" }),
	).toBeInTheDocument();
	expect(screen.getByRole("alert")).toHaveTextContent("Database unavailable");
	expect(screen.getByText("Stale")).toBeInTheDocument();
	fireEvent.click(screen.getByRole("button", { name: "Try again" }));
	expect(retry).toHaveBeenCalledOnce();
});
