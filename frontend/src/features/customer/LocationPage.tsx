import { ArrowLeft, RefreshCw } from "lucide-react";
import { Link, useParams } from "react-router";
import {
	Button,
	Card,
	ErrorState,
	LoadingState,
	PageContainer,
	StatusIndicator,
} from "../../components/ui";
import { failureMessage } from "./format";
import { PredictionPanel } from "./PredictionPanel";
import { useLocation, useQueueStatus } from "./queries";
import { SnapshotPanel } from "./SnapshotPanel";

export function LocationPage() {
	const { id } = useParams();
	const location = useLocation(id);
	const status = useQueueStatus(id);
	function refresh() {
		void location.refetch();
		void status.refetch();
	}
	return (
		<PageContainer
			eyebrow="Location detail"
			title={location.data?.display_name ?? "Location details"}
			description="Read the source and timestamp before treating a queue measurement as relevant to your visit."
		>
			<Link
				to="/dashboard"
				className="inline-flex min-h-11 items-center gap-2 text-sm font-semibold text-emerald-800 hover:underline"
			>
				<ArrowLeft className="size-4" aria-hidden="true" /> Back to locations
			</Link>
			{location.isPending ? (
				<div className="mt-5">
					<LoadingState label="Loading location…" />
				</div>
			) : location.isError ? (
				<div className="mt-5">
					<ErrorState
						title="Location unavailable"
						description={failureMessage(location.error)}
						onRetry={refresh}
					/>
				</div>
			) : (
				<div className="mt-7 space-y-5">
					<Card>
						<div className="flex flex-wrap items-center justify-between gap-3">
							<div>
								<p className="text-xs font-bold uppercase tracking-widest text-slate-500">
									{location.data.location_id}
								</p>
								<h2 className="mt-2 text-xl font-semibold">
									Location information
								</h2>
							</div>
							<StatusIndicator
								tone={
									location.data.location_kind === "synthetic_demo"
										? "synthetic"
										: location.data.is_active
											? "ready"
											: "warning"
								}
							>
								{location.data.location_kind === "synthetic_demo"
									? "Fictional synthetic demo"
									: location.data.is_active
										? "Operational listing"
										: "Inactive listing"}
							</StatusIndicator>
						</div>
						<p className="mt-4 text-sm text-slate-600">
							Configured counters: {location.data.configured_counters} ·
							Location timezone: {location.data.timezone_label}. Operational and
							busy counts below are separate measurements.
						</p>
					</Card>
					<div className="flex justify-end">
						<Button
							variant="secondary"
							onClick={refresh}
							disabled={location.isFetching || status.isFetching}
						>
							<RefreshCw className="size-4" aria-hidden="true" /> Refresh
							measurement
						</Button>
					</div>
					{status.isPending ? (
						<LoadingState label="Loading measured queue state…" />
					) : status.isError ? (
						<ErrorState
							title="Queue state unavailable"
							description={failureMessage(status.error)}
							onRetry={refresh}
						/>
					) : (
						<>
							<SnapshotPanel status={status.data} />
							<PredictionPanel location={location.data} status={status.data} />
						</>
					)}
				</div>
			)}
		</PageContainer>
	);
}
