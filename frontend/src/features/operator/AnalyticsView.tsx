import {
	Bar,
	BarChart,
	CartesianGrid,
	Legend,
	Line,
	LineChart,
	ResponsiveContainer,
	Tooltip,
	XAxis,
	YAxis,
} from "recharts";
import type { Analytics } from "../../api/contracts";
import { Card, EmptyState, StatusIndicator } from "../../components/ui";
import { formatUtc, measuredValue } from "../customer/format";

function numberOrMissing(value: number | null): string {
	return value == null ? "Not measured" : value.toFixed(1);
}

export function AnalyticsView({ data }: { data: Analytics }) {
	const points = data.buckets.map((bucket) => ({
		label: formatUtc(bucket.start),
		mean: bucket.queue_length.mean,
		count: bucket.queue_measurement_count,
	}));
	const completeness = [
		"queue_length",
		"operational_counters",
		"busy_counters",
	].map((name) => ({
		name: name.replaceAll("_", " "),
		measured:
			data.measurement_count - (data.missing_measurement_counts[name] ?? 0),
		missing: data.missing_measurement_counts[name] ?? 0,
	}));
	return (
		<div className="space-y-6">
			<div className="flex flex-wrap items-center justify-between gap-3">
				<h2 className="text-2xl font-bold">Observed queue history</h2>
				<StatusIndicator
					tone={data.source_type === "synthetic" ? "synthetic" : "ready"}
				>
					{data.source_type === "synthetic"
						? "Synthetic demo only"
						: "Real aggregate observations"}
				</StatusIndicator>
			</div>
			<p className="text-sm text-slate-600">
				All statistics are per observation, not time weighted. Window{" "}
				{formatUtc(data.window_start)} to {formatUtc(data.window_end)} (end
				excluded). {data.occupied_bucket_count} of {data.bucket_count} buckets
				contain measurements; this is not continuous coverage.
			</p>
			<div className="grid gap-4 sm:grid-cols-2 lg:grid-cols-4">
				{[
					["Mean queue", numberOrMissing(data.queue_length.mean)],
					["Median queue", numberOrMissing(data.queue_length.median)],
					["Maximum queue", measuredValue(data.queue_length.maximum)],
					["Measurements", String(data.measurement_count)],
				].map(([label, value]) => (
					<Card key={label}>
						<p className="text-sm text-slate-600">{label}</p>
						<p className="mt-3 text-3xl font-bold tabular-nums">{value}</p>
					</Card>
				))}
			</div>
			{data.measurement_count === 0 ? (
				<EmptyState
					title="No measurements in this range"
					description="No chart values or statistics are inferred for empty periods."
				/>
			) : (
				<>
					<Card>
						<h3 className="text-lg font-bold">
							Mean observed queue length by bucket
						</h3>
						<p className="mt-1 text-sm text-slate-600">
							People waiting at measurement; gaps mean no queue measurement.
							Straight segments connect observed bucket summaries only.
						</p>
						<div
							className="mt-5 h-64"
							role="img"
							aria-label="Observed queue length chart; exact bucket values follow in the table"
						>
							<ResponsiveContainer width="100%" height="100%">
								<LineChart data={points}>
									<CartesianGrid strokeDasharray="3 3" />
									<XAxis dataKey="label" hide />
									<YAxis allowDecimals={false} />
									<Tooltip />
									<Legend />
									<Line
										type="linear"
										isAnimationActive={false}
										dataKey="mean"
										name="Mean queue length (people)"
										stroke="#059669"
										strokeWidth={2}
										connectNulls={false}
										dot
									/>
								</LineChart>
							</ResponsiveContainer>
						</div>
						<div className="max-h-56 overflow-auto">
							<table className="mt-4 w-full text-left text-sm">
								<caption className="sr-only">
									Exact observed queue values by bucket
								</caption>
								<thead>
									<tr>
										<th scope="col">Bucket start UTC</th>
										<th scope="col">Measurements</th>
										<th scope="col">Mean queue</th>
									</tr>
								</thead>
								<tbody>
									{data.buckets.map((bucket) => (
										<tr
											key={bucket.start}
											className="border-t border-slate-100"
										>
											<th scope="row" className="py-2 font-medium">
												{formatUtc(bucket.start)}
											</th>
											<td>{bucket.queue_measurement_count}</td>
											<td>{numberOrMissing(bucket.queue_length.mean)}</td>
										</tr>
									))}
								</tbody>
							</table>
						</div>
					</Card>
					<div className="grid gap-5 lg:grid-cols-2">
						<Card>
							<h3 className="text-lg font-bold">Counter utilization</h3>
							<p className="mt-1 text-sm text-slate-600">
								Observation-weighted mean of busy ÷ operational where both were
								measured and operational was positive.{" "}
								{data.utilization_measurement_count} eligible measurements.
							</p>
							{data.mean_counter_utilization == null ? (
								<p className="mt-5 text-amber-900">
									Not defined for this range.
								</p>
							) : (
								<>
									<div
										className="mt-5 h-44"
										role="img"
										aria-label={`Mean observed counter utilization ${(data.mean_counter_utilization * 100).toFixed(1)} percent`}
									>
										<ResponsiveContainer width="100%" height="100%">
											<BarChart
												data={[
													{
														label: "Observed utilization",
														percent: data.mean_counter_utilization * 100,
													},
												]}
											>
												<XAxis dataKey="label" />
												<YAxis domain={[0, 100]} unit="%" />
												<Tooltip />
												<Legend />
												<Bar
													dataKey="percent"
													isAnimationActive={false}
													name="Utilization (%)"
													fill="#14B8A6"
												/>
											</BarChart>
										</ResponsiveContainer>
									</div>
									<p className="text-sm font-semibold">
										{(data.mean_counter_utilization * 100).toFixed(1)}%
									</p>
								</>
							)}
						</Card>
						<Card>
							<h3 className="text-lg font-bold">Measurement completeness</h3>
							<p className="mt-1 text-sm text-slate-600">
								Measured and missing field counts across{" "}
								{data.measurement_count} snapshots.
							</p>
							<div
								className="mt-5 h-44"
								role="img"
								aria-label="Measurement completeness chart; exact values follow below"
							>
								<ResponsiveContainer width="100%" height="100%">
									<BarChart data={completeness} layout="vertical">
										<XAxis type="number" allowDecimals={false} />
										<YAxis type="category" dataKey="name" width={130} />
										<Tooltip />
										<Legend />
										<Bar
											dataKey="measured"
											isAnimationActive={false}
											stackId="a"
											fill="#059669"
											name="Measured"
										/>
										<Bar
											dataKey="missing"
											isAnimationActive={false}
											stackId="a"
											fill="#F59E0B"
											name="Missing"
										/>
									</BarChart>
								</ResponsiveContainer>
							</div>
							<ul className="mt-3 space-y-1 text-sm">
								{completeness.map((row) => (
									<li key={row.name}>
										{row.name}: {row.measured} measured, {row.missing} missing
									</li>
								))}
							</ul>
						</Card>
					</div>
					<Card>
						<h3 className="text-lg font-bold">Peak observed periods</h3>
						{data.peak_periods.length ? (
							<ol className="mt-4 space-y-2 text-sm">
								{data.peak_periods.map((period) => (
									<li key={period.start}>
										{formatUtc(period.start)} — maximum{" "}
										{measuredValue(period.queue_length.maximum)} people,{" "}
										{period.queue_measurement_count} queue measurements
									</li>
								))}
							</ol>
						) : (
							<p className="mt-3 text-sm text-slate-600">
								No measured queue peak.
							</p>
						)}
					</Card>
				</>
			)}
			<Card>
				<h3 className="text-lg font-bold">Evidence and provenance</h3>
				<p className="mt-2 text-sm">
					Operational counters: mean{" "}
					{numberOrMissing(data.operational_counters.mean)}, median{" "}
					{numberOrMissing(data.operational_counters.median)}, max{" "}
					{measuredValue(data.operational_counters.maximum)}. Busy counters:
					mean {numberOrMissing(data.busy_counters.mean)}, median{" "}
					{numberOrMissing(data.busy_counters.median)}, max{" "}
					{measuredValue(data.busy_counters.maximum)}.
				</p>
				<p className="mt-2 text-sm">
					Methods: {JSON.stringify(data.method_counts)}. Statuses:{" "}
					{JSON.stringify(data.measurement_status_counts)}. Provenance
					references: {Object.keys(data.provenance_counts).length} distinct.
				</p>
				<p className="mt-2 text-sm text-slate-600">
					Actual waits, throughput, arrival rates and time-weighted queue length
					are unavailable from aggregate snapshots.
				</p>
			</Card>
		</div>
	);
}
