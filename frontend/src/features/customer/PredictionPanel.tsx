import { useMutation } from "@tanstack/react-query";
import { Activity, ArrowRight, Info, ShieldCheck } from "lucide-react";
import { useEffect, useMemo, useRef, useState } from "react";
import type {
	Location,
	PredictionRequest,
	QueueStatus,
} from "../../api/contracts";
import { api } from "../../api/instance";
import { Button, Card, ErrorState, StatusIndicator } from "../../components/ui";
import { failureMessage, formatUtc } from "./format";

export function snapshotPredictionInput(
	status: QueueStatus | undefined,
): PredictionRequest | null {
	const snapshot = status?.latest;
	if (
		!snapshot ||
		snapshot.queue_length == null ||
		snapshot.operational_counters == null ||
		snapshot.operational_counters < 1 ||
		["clock_skew", "unavailable", "missing"].includes(status.freshness_status)
	)
		return null;
	return {
		arrival_time: snapshot.measured_at,
		queue_length_at_arrival: snapshot.queue_length,
		active_counters: snapshot.operational_counters,
		busy_counters_at_arrival: snapshot.busy_counters,
	};
}

function ProbabilityBar({ label, value }: { label: string; value: number }) {
	const percent = Math.round(value * 1000) / 10;
	return (
		<div>
			<div className="flex justify-between gap-3 text-sm">
				<span>{label}</span>
				<span className="font-bold tabular-nums">{percent.toFixed(1)}%</span>
			</div>
			<div
				role="progressbar"
				aria-label={label}
				aria-valuemin={0}
				aria-valuemax={100}
				aria-valuenow={percent}
				className="mt-2 h-2.5 overflow-hidden rounded-full bg-slate-200"
			>
				<div
					className="h-full rounded-full bg-teal-600"
					style={{ width: `${percent}%` }}
				/>
			</div>
		</div>
	);
}

export function PredictionPanel({
	location,
	status,
}: {
	location: Location;
	status: QueueStatus | undefined;
}) {
	const fingerprint = status?.latest
		? [
				status.latest.observation_id,
				status.latest.measured_at,
				status.latest.queue_length,
				status.latest.operational_counters,
				status.latest.busy_counters,
			].join("|")
		: "none";
	return (
		<PredictionForSnapshot
			key={fingerprint}
			location={location}
			status={status}
			fingerprint={fingerprint}
		/>
	);
}

function PredictionForSnapshot({
	location,
	status,
	fingerprint,
}: {
	location: Location;
	status: QueueStatus | undefined;
	fingerprint: string;
}) {
	const input = snapshotPredictionInput(status);
	const [submittedFingerprint, setSubmittedFingerprint] = useState<
		string | null
	>(null);
	const activeController = useRef<AbortController | null>(null);
	const mutation = useMutation({
		mutationFn: ({
			payload,
			signal,
		}: {
			payload: PredictionRequest;
			signal: AbortSignal;
		}) => api.predictCurrent(payload, { signal }),
		retry: false,
	});
	useEffect(() => () => activeController.current?.abort(), []);
	const prediction =
		submittedFingerprint === fingerprint ? mutation.data : undefined;
	const scenarioLabel = useMemo(
		() =>
			location.location_kind === "synthetic_demo"
				? "Synthetic demo at its recorded time"
				: status?.freshness_status === "stale"
					? "Historical operational measurement"
					: "Operational measurement-time scenario",
		[location.location_kind, status?.freshness_status],
	);

	function requestPrediction() {
		if (!input) return;
		activeController.current?.abort();
		activeController.current = new AbortController();
		setSubmittedFingerprint(fingerprint);
		mutation.mutate({
			payload: input,
			signal: activeController.current.signal,
		});
	}

	return (
		<Card className="overflow-hidden">
			<div className="flex flex-wrap items-start justify-between gap-3">
				<div>
					<p className="eyebrow">Current-arrival research model</p>
					<h2 className="mt-2 text-2xl font-bold tracking-tight">
						Estimate for this measured state
					</h2>
				</div>
				<StatusIndicator
					tone={
						location.location_kind === "synthetic_demo"
							? "synthetic"
							: status?.freshness_status === "stale"
								? "warning"
								: "unavailable"
					}
				>
					{scenarioLabel}
				</StatusIndicator>
			</div>
			<p className="mt-4 max-w-3xl text-sm leading-6 text-slate-600">
				This action submits the recorded measurement timestamp as the arrival
				time. It does not replace an old reading with the current clock or
				assert that the queue still looks the same.
			</p>
			{status?.latest && (
				<p className="mt-4 rounded-xl bg-slate-50 px-4 py-3 text-sm text-slate-700">
					<strong>Scenario timestamp:</strong>{" "}
					{formatUtc(status.latest.measured_at)}. Queue{" "}
					{status.latest.queue_length ?? "not measured"}; operational counters{" "}
					{status.latest.operational_counters ?? "not measured"}; busy counters{" "}
					{status.latest.busy_counters ?? "not measured"}.
				</p>
			)}
			<div className="mt-6 flex flex-wrap items-center gap-4">
				<Button
					onClick={requestPrediction}
					disabled={!input || mutation.isPending}
				>
					<Activity className="size-4" aria-hidden="true" />
					{mutation.isPending ? "Calculating…" : "Estimate for measured state"}
					<ArrowRight className="size-4" aria-hidden="true" />
				</Button>
				{!input && (
					<p className="max-w-lg text-sm text-amber-900">
						Prediction needs a measured queue count, at least one operational
						counter, and a valid measurement timestamp. Missing counts are not
						treated as zero.
					</p>
				)}
			</div>
			{mutation.isError && submittedFingerprint === fingerprint && (
				<div className="mt-6">
					<ErrorState
						title="Prediction unavailable"
						description={failureMessage(mutation.error)}
						onRetry={input ? requestPrediction : undefined}
					/>
				</div>
			)}
			{prediction && (
				<div
					aria-live="polite"
					className="mt-8 space-y-5 border-t border-slate-200 pt-8"
				>
					<div className="grid gap-4 lg:grid-cols-[1fr_1fr]">
						<div className="rounded-2xl bg-slate-ink p-6 text-white">
							<p className="text-sm font-semibold text-teal-200">
								Standalone XGBoost · restricted Y15
							</p>
							<p className="mt-4 text-5xl font-bold tabular-nums">
								{prediction.standalone_xgboost.restricted_wait_minutes_15.toFixed(
									1,
								)}{" "}
								<span className="text-xl font-medium">min</span>
							</p>
							<p className="mt-4 text-sm leading-6 text-slate-200">
								Expected waiting time restricted to the first 15 minutes. This
								is not an unrestricted wait estimate or a service-time
								guarantee.
							</p>
							<p className="mt-4 break-all text-xs text-slate-300">
								Model: {prediction.standalone_xgboost.model_id}
							</p>
						</div>
						<div className="rounded-2xl border border-teal-200 bg-teal-50 p-6 text-slate-ink">
							<div className="flex items-center gap-2 text-sm font-semibold text-teal-900">
								<ShieldCheck className="size-5" aria-hidden="true" /> Separate
								interval model
							</div>
							<p className="mt-4 text-3xl font-bold tabular-nums">
								{prediction.interval.point_restricted_wait_minutes_15.toFixed(
									1,
								)}{" "}
								<span className="text-base font-medium">min point</span>
							</p>
							<p className="mt-3 text-sm">
								Associated interval:{" "}
								<strong>
									{prediction.interval.lower_minutes.toFixed(1)}–
									{prediction.interval.upper_minutes.toFixed(1)} min
								</strong>
							</p>
							<p className="mt-3 text-xs leading-5 text-teal-950">
								Nominal 90% research interval around this separate point model.
								Its bounds do not apply to standalone XGBoost; nonempty queues
								had undercoverage.
							</p>
							<p className="mt-3 break-all text-xs text-teal-900">
								Model: {prediction.interval.point_model_id}
							</p>
						</div>
					</div>
					<div className="rounded-2xl border border-slate-200 p-5">
						<h3 className="text-lg font-semibold">
							Probability of service start
						</h3>
						<p className="mt-1 text-sm text-slate-600">
							Cumulative model probabilities for this scenario, not guaranteed
							service times.
						</p>
						{prediction.service_probabilities ? (
							<div className="mt-5 grid gap-5 sm:grid-cols-3">
								<ProbabilityBar
									label="Within 5 minutes"
									value={prediction.service_probabilities.service_within_5}
								/>
								<ProbabilityBar
									label="Within 15 minutes"
									value={prediction.service_probabilities.service_within_15}
								/>
								<ProbabilityBar
									label="Within 30 minutes"
									value={prediction.service_probabilities.service_within_30}
								/>
							</div>
						) : (
							<p
								role="status"
								className="mt-5 rounded-xl bg-amber-50 p-4 text-sm text-amber-950"
							>
								Unavailable: the independently trained service probability model
								disagrees with the standalone wait estimate, or its output is
								invalid. The wait estimate and separate interval are still shown
								as distinct research results. Withholding probabilities does not
								establish accuracy for predictions that remain available.
							</p>
						)}
						{prediction.interval_probability_consistency.status ===
							"incompatible" && (
							<p className="mt-3 text-sm text-amber-900">
								The separate interval point also disagrees with the probability
								model. Its bounds belong only to that interval point.
							</p>
						)}
						{prediction.service_probabilities && (
							<p className="mt-5 break-all text-xs text-slate-500">
								Model: {prediction.service_probabilities.model_id}
							</p>
						)}
					</div>
					<div className="rounded-xl bg-amber-50 p-5 text-sm text-amber-950">
						<div className="flex items-center gap-2 font-bold">
							<Info className="size-4" aria-hidden="true" /> Research
							limitations
						</div>
						<ul className="mt-3 list-disc space-y-1 pl-5">
							{prediction.limitations.map((item) => (
								<li key={item}>{item}</li>
							))}
						</ul>
						<p className="mt-3 font-semibold">
							Evidence scope: {prediction.source_scope.replaceAll("_", " ")}.
							Input source:{" "}
							{status?.latest?.source_type === "synthetic"
								? "synthetic demo"
								: "real operational measurement"}
							.
						</p>
					</div>
				</div>
			)}
		</Card>
	);
}
