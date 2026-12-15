import type { QueueStatus } from "../../api/contracts";
import { ApiClientError } from "../../api/client";

export function formatUtc(value: string): string {
	return `${new Date(value).toISOString().slice(0, 16).replace("T", " ")} UTC`;
}

export function measuredValue(
	value: number | null | undefined,
	unit = "",
): string {
	return value == null ? "Not measured" : `${value}${unit}`;
}

export function freshnessLabel(
	status: QueueStatus["freshness_status"],
): string {
	return {
		fresh: "Recently measured",
		stale: "Stale measurement",
		partial: "Partial measurement",
		missing: "Queue count missing",
		synthetic_demo: "Synthetic demonstration",
		clock_skew: "Timestamp needs review",
		unavailable: "No measurement",
	}[status];
}

export function failureMessage(error: unknown): string {
	if (!(error instanceof ApiClientError))
		return "This information is unavailable. Please try again.";
	if (error.status === 429)
		return "Too many requests. Please wait before refreshing.";
	if (error.code === "timeout")
		return "The request timed out. Please try again.";
	if (error.code === "invalid_response")
		return "The server response could not be verified.";
	if (
		error.code === "database_unavailable" ||
		error.code === "model_unavailable"
	)
		return "This service is temporarily unavailable.";
	if (error.code === "network_error")
		return "The backend is unreachable. Check that it is running.";
	if (error.status === 404) return "This location was not found.";
	if (error.code === "unsupported_state")
		return "Prediction is unavailable with zero operational counters.";
	return "This information is unavailable. Please try again.";
}
