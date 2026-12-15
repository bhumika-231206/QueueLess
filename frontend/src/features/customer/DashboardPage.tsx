import { ArrowRight, Filter, MapPin, RefreshCw, Search } from "lucide-react";
import { useMemo, useState } from "react";
import { Link } from "react-router";
import type { Location, QueueStatus } from "../../api/contracts";
import {
	Button,
	Card,
	EmptyState,
	ErrorState,
	LoadingState,
	PageContainer,
	StatusIndicator,
} from "../../components/ui";
import {
	failureMessage,
	formatUtc,
	freshnessLabel,
	measuredValue,
} from "./format";
import { useLocationStatuses, useLocations } from "./queries";

type SourceFilter = "all" | "operational" | "synthetic_demo";
type StateFilter = "all" | "recent" | "attention";

function LocationCard({
	location,
	status,
	error,
}: {
	location: Location;
	status: QueueStatus | null | undefined;
	error?: unknown;
}) {
	const snapshot = status?.latest;
	const badge =
		location.location_kind === "synthetic_demo"
			? "Synthetic demo"
			: "Operational location";
	return (
		<Card className="flex h-full flex-col">
			<div className="flex items-start justify-between gap-3">
				<span className="rounded-xl bg-emerald-50 p-3 text-emerald-800">
					<MapPin className="size-5" aria-hidden="true" />
				</span>
				<StatusIndicator
					tone={
						location.location_kind === "synthetic_demo" ? "synthetic" : "ready"
					}
				>
					{badge}
				</StatusIndicator>
			</div>
			<h2 className="mt-6 text-xl font-bold tracking-tight">
				{location.display_name}
			</h2>
			<p className="mt-1 text-xs text-slate-500">{location.location_id}</p>
			<div className="mt-5 border-t border-slate-200 pt-5">
				{error ? (
					<p className="text-sm text-amber-900">
						Status unavailable: {failureMessage(error)}
					</p>
				) : status ? (
					<>
						<p className="text-sm font-semibold text-slate-700">
							{freshnessLabel(status.freshness_status)}
						</p>
						<p className="mt-2 text-3xl font-bold text-slate-ink">
							{measuredValue(snapshot?.queue_length)}{" "}
							<span className="text-sm font-medium text-slate-500">
								{snapshot?.queue_length == null ? "" : "waiting at measurement"}
							</span>
						</p>
						<p className="mt-3 text-sm text-slate-600">
							Operational counters:{" "}
							{measuredValue(snapshot?.operational_counters)} · Busy:{" "}
							{measuredValue(snapshot?.busy_counters)}
						</p>
						{snapshot && (
							<>
								<p className="mt-3 text-xs text-slate-500">
									Measured {formatUtc(snapshot.measured_at)}
								</p>
								<p className="mt-1 text-xs text-slate-500">
									Source:{" "}
									{snapshot.source_type === "synthetic"
										? "synthetic demo"
										: "real"}{" "}
									· Provenance ref:{" "}
									<span className="break-all">{snapshot.provenance_ref}</span>
								</p>
							</>
						)}
					</>
				) : (
					<p className="text-sm text-slate-600">Measurement status loading…</p>
				)}
			</div>
			<Link
				to={`/locations/${encodeURIComponent(location.location_id)}`}
				className="mt-auto inline-flex min-h-11 items-center gap-2 pt-6 text-sm font-bold text-emerald-800 hover:text-emerald-950"
			>
				View location <ArrowRight className="size-4" aria-hidden="true" />
			</Link>
		</Card>
	);
}

export function DashboardPage() {
	const [search, setSearch] = useState("");
	const [sourceFilter, setSourceFilter] = useState<SourceFilter>("all");
	const [stateFilter, setStateFilter] = useState<StateFilter>("all");
	const locations = useLocations();
	const statuses = useLocationStatuses(locations.data);
	const visible = useMemo(
		() =>
			(locations.data ?? []).filter((item) => {
				const matchesSearch = `${item.display_name} ${item.location_id}`
					.toLocaleLowerCase()
					.includes(search.trim().toLocaleLowerCase());
				const matchesSource =
					sourceFilter === "all" || item.location_kind === sourceFilter;
				const status =
					statuses.data?.[item.location_id]?.status?.freshness_status;
				const matchesState =
					stateFilter === "all" ||
					(stateFilter === "recent"
						? status === "fresh"
						: status != null && status !== "fresh");
				return matchesSearch && matchesSource && matchesState;
			}),
		[locations.data, search, sourceFilter, stateFilter, statuses.data],
	);

	function refresh() {
		void locations.refetch();
		if (locations.data?.length) void statuses.refetch();
	}

	return (
		<PageContainer
			eyebrow="Customer dashboard"
			title="See the queue, with context."
			description="Explore locations returned by the operational API. Each card shows a measured snapshot and its freshness—not a live guarantee."
		>
			<div className="flex flex-wrap items-center justify-between gap-3">
				<p className="text-sm text-slate-600">
					{locations.data
						? `${visible.length} of ${locations.data.length} locations shown`
						: "Loading location directory"}
				</p>
				<Button
					variant="secondary"
					onClick={refresh}
					disabled={locations.isFetching || statuses.isFetching}
				>
					<RefreshCw className="size-4" aria-hidden="true" /> Refresh
					measurements
				</Button>
			</div>
			<div className="mt-6 grid gap-3 rounded-2xl border border-slate-200 bg-white p-4 shadow-sm sm:grid-cols-[1fr_auto_auto] sm:items-end">
				<label
					className="block text-sm font-semibold"
					htmlFor="location-search"
				>
					<span className="mb-2 flex items-center gap-2">
						<Search className="size-4" aria-hidden="true" /> Search locations
					</span>
					<input
						id="location-search"
						value={search}
						onChange={(event) => setSearch(event.target.value)}
						placeholder="Name or location ID"
						className="min-h-11 w-full rounded-xl border border-slate-300 bg-white px-4 text-slate-ink placeholder:text-slate-500"
					/>
				</label>
				<label className="block text-sm font-semibold" htmlFor="source-filter">
					<span className="mb-2 flex items-center gap-2">
						<Filter className="size-4" aria-hidden="true" /> Source
					</span>
					<select
						id="source-filter"
						value={sourceFilter}
						onChange={(event) =>
							setSourceFilter(event.target.value as SourceFilter)
						}
						className="min-h-11 w-full rounded-xl border border-slate-300 bg-white px-3 sm:w-44"
					>
						<option value="all">All sources</option>
						<option value="operational">Operational</option>
						<option value="synthetic_demo">Synthetic demo</option>
					</select>
				</label>
				<label className="block text-sm font-semibold" htmlFor="state-filter">
					<span className="mb-2">Measurement state</span>
					<select
						id="state-filter"
						value={stateFilter}
						onChange={(event) =>
							setStateFilter(event.target.value as StateFilter)
						}
						className="min-h-11 w-full rounded-xl border border-slate-300 bg-white px-3 sm:w-48"
					>
						<option value="all">All states</option>
						<option value="recent">Recently measured</option>
						<option value="attention">Needs context</option>
					</select>
				</label>
			</div>
			<div className="mt-7">
				{locations.isPending ? (
					<LoadingState label="Loading locations…" />
				) : locations.isError ? (
					<ErrorState
						title="Locations unavailable"
						description={failureMessage(locations.error)}
						onRetry={refresh}
					/>
				) : locations.data.length === 0 ? (
					<EmptyState
						title="No locations yet"
						description="The operational API returned no locations. No demo location is added automatically."
					/>
				) : visible.length === 0 ? (
					<EmptyState
						title="No matching locations"
						description="Try another search or filter. Existing location measurements have not been changed."
					/>
				) : (
					<div className="grid gap-5 md:grid-cols-2 xl:grid-cols-3">
						{visible.map((item) => (
							<LocationCard
								key={item.location_id}
								location={item}
								status={statuses.data?.[item.location_id]?.status}
								error={statuses.data?.[item.location_id]?.error}
							/>
						))}
					</div>
				)}
			</div>
		</PageContainer>
	);
}
