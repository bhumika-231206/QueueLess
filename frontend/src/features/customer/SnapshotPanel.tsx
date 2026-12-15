import { Clock3, Database, Layers3 } from "lucide-react";
import type { QueueStatus } from "../../api/contracts";
import { Card, EmptyState, StatusIndicator } from "../../components/ui";
import { formatUtc, freshnessLabel, measuredValue } from "./format";

function statusTone(
	status: QueueStatus["freshness_status"],
): "ready" | "warning" | "unavailable" | "synthetic" {
	if (status === "fresh") return "ready";
	if (status === "synthetic_demo") return "synthetic";
	if (status === "stale" || status === "partial" || status === "clock_skew")
		return "warning";
	return "unavailable";
}

export function SnapshotPanel({
	status,
	compact = false,
}: {
	status: QueueStatus;
	compact?: boolean;
}) {
	const snapshot = status.latest;
	if (!snapshot)
		return (
			<EmptyState
				title="No measured queue state"
				description="This location has no aggregate queue observation yet. No queue length is assumed."
			/>
		);
	return (
		<Card>
			<div className="flex flex-wrap items-center justify-between gap-3">
				<div className="flex items-center gap-3">
					<span className="rounded-xl bg-emerald-50 p-2.5 text-emerald-800">
						<Layers3 className="size-5" aria-hidden="true" />
					</span>
					<h2 className="text-lg font-semibold">Latest measured state</h2>
				</div>
				<StatusIndicator tone={statusTone(status.freshness_status)}>
					{freshnessLabel(status.freshness_status)}
				</StatusIndicator>
			</div>
			<div className="mt-6 grid gap-4 sm:grid-cols-3">
				<div className="rounded-xl bg-slate-50 p-4">
					<p className="text-xs font-bold uppercase tracking-widest text-slate-600">
						Queue length
					</p>
					<p className="mt-2 text-2xl font-bold">
						{measuredValue(snapshot.queue_length)}
					</p>
					<p className="mt-1 text-xs text-slate-600">
						People waiting at measurement
					</p>
				</div>
				<div className="rounded-xl bg-slate-50 p-4">
					<p className="text-xs font-bold uppercase tracking-widest text-slate-600">
						Operational counters
					</p>
					<p className="mt-2 text-2xl font-bold">
						{measuredValue(snapshot.operational_counters)}
					</p>
					<p className="mt-1 text-xs text-slate-600">
						Available to operate then
					</p>
				</div>
				<div className="rounded-xl bg-slate-50 p-4">
					<p className="text-xs font-bold uppercase tracking-widest text-slate-600">
						Busy counters
					</p>
					<p className="mt-2 text-2xl font-bold">
						{measuredValue(snapshot.busy_counters)}
					</p>
					<p className="mt-1 text-xs text-slate-600">Serving at measurement</p>
				</div>
			</div>
			{!compact && (
				<div className="mt-6 grid gap-5 border-t border-slate-200 pt-5 text-sm sm:grid-cols-2">
					<div className="space-y-2">
						<p className="flex items-center gap-2 font-semibold">
							<Clock3 className="size-4 text-teal-800" aria-hidden="true" />{" "}
							Measurement time
						</p>
						<p className="text-slate-600">{formatUtc(snapshot.measured_at)}</p>
						<p className="text-slate-600">
							Ingested {formatUtc(snapshot.ingested_at)}
						</p>
					</div>
					<div className="space-y-2">
						<p className="flex items-center gap-2 font-semibold">
							<Database className="size-4 text-teal-800" aria-hidden="true" />{" "}
							Provenance
						</p>
						<p className="text-slate-600">
							Source:{" "}
							{snapshot.source_type === "synthetic"
								? "Synthetic demonstration"
								: "Real operational measurement"}
						</p>
						<p className="text-slate-600">
							Method: {snapshot.measurement_method.replaceAll("_", " ")}
						</p>
						<p className="break-all text-xs text-slate-500">
							Reference: {snapshot.provenance_ref}
						</p>
					</div>
				</div>
			)}
			{status.missing_measurements.length > 0 && (
				<p className="mt-5 rounded-lg bg-amber-50 px-4 py-3 text-sm text-amber-950">
					Not measured:{" "}
					{status.missing_measurements
						.map((item) => item.replaceAll("_", " "))
						.join(", ")}
					.
				</p>
			)}
			{status.freshness_status === "stale" && (
				<p className="mt-4 text-sm font-medium text-amber-900">
					This is an older reading. It may not describe the queue now.
				</p>
			)}
			{status.freshness_status === "synthetic_demo" && (
				<p className="mt-4 text-sm font-medium text-teal-900">
					Fictional demo data. This is not a live location reading.
				</p>
			)}
		</Card>
	);
}
