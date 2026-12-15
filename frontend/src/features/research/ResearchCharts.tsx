import {
	Bar,
	BarChart,
	CartesianGrid,
	Legend,
	ReferenceLine,
	ResponsiveContainer,
	Tooltip,
	XAxis,
	YAxis,
} from "recharts";
import { Card } from "../../components/ui";
import { research } from "./researchData";

function ChartFrame({
	title,
	description,
	children,
}: {
	title: string;
	description: string;
	children: React.ReactNode;
}) {
	return (
		<Card>
			<h3 className="text-lg font-bold">{title}</h3>
			<p className="mt-2 text-sm leading-6 text-slate-600">{description}</p>
			{children}
		</Card>
	);
}

export function ResearchCharts() {
	const interval = [
		{ split: "Validation", coverage: research.interval.validation },
		{ split: "ID test", coverage: research.interval.id },
		{ split: "OOD test", coverage: research.interval.ood },
	];
	return (
		<div className="grid gap-6 lg:grid-cols-2">
			<ChartFrame
				title="Development validation · Y15 MAE"
				description="Minutes, lower is better. Scoreable simulated arrivals only. Queue-state includes its fallback. M/M/c has different coverage and is reported separately below."
			>
				<div
					className="mt-6 h-72"
					role="img"
					aria-label="Validation MAE chart; exact values are listed below"
				>
					<ResponsiveContainer width="100%" height="100%">
						<BarChart
							data={[...research.validation]}
							layout="vertical"
							margin={{ left: 8, right: 12 }}
						>
							<CartesianGrid strokeDasharray="3 3" />
							<XAxis type="number" unit=" min" domain={[0, 0.9]} />
							<YAxis
								type="category"
								dataKey="name"
								width={116}
								tick={{ fontSize: 11 }}
							/>
							<Tooltip
								formatter={(value) => `${Number(value).toFixed(4)} min`}
							/>
							<Bar
								dataKey="mae"
								name="Validation MAE (min)"
								fill="#059669"
								isAnimationActive={false}
							/>
						</BarChart>
					</ResponsiveContainer>
				</div>
				<ul className="mt-4 space-y-1 text-sm">
					{research.validation.map((row) => (
						<li key={row.name}>
							{row.name}: {row.mae.toFixed(4)} min · {row.family}
						</li>
					))}
				</ul>
			</ChartFrame>
			<ChartFrame
				title="Protected ID and OOD · Y15 MAE"
				description="Minutes, lower is better. These models have 100% prediction coverage among scoreable targets. ID and OOD configurations differ; this is synthetic evidence."
			>
				<div
					className="mt-6 h-72"
					role="img"
					aria-label="ID and OOD test MAE chart; exact values are listed below"
				>
					<ResponsiveContainer width="100%" height="100%">
						<BarChart data={[...research.final]} margin={{ left: 8, right: 8 }}>
							<CartesianGrid strokeDasharray="3 3" />
							<XAxis
								dataKey="name"
								tick={{ fontSize: 10 }}
								interval={0}
								height={55}
							/>
							<YAxis unit=" min" />
							<Tooltip
								formatter={(value) => `${Number(value).toFixed(4)} min`}
							/>
							<Legend />
							<Bar
								dataKey="id"
								name="ID test MAE"
								fill="#059669"
								isAnimationActive={false}
							/>
							<Bar
								dataKey="ood"
								name="OOD test MAE"
								fill="#0F172A"
								isAnimationActive={false}
							/>
						</BarChart>
					</ResponsiveContainer>
				</div>
				<ul className="mt-4 space-y-1 text-sm">
					{research.final.map((row) => (
						<li key={row.name}>
							{row.name}: ID {row.id.toFixed(4)} min; OOD {row.ood.toFixed(4)}{" "}
							min
						</li>
					))}
				</ul>
			</ChartFrame>
			<ChartFrame
				title="Interval coverage"
				description="Percent of scoreable restricted Y15 targets inside the separate interval model's bounds. The dashed line is nominal 90%, not a coverage guarantee."
			>
				<div
					className="mt-6 h-72"
					role="img"
					aria-label="Interval coverage chart with nominal 90 percent reference; exact values listed below"
				>
					<ResponsiveContainer width="100%" height="100%">
						<BarChart data={interval}>
							<CartesianGrid strokeDasharray="3 3" />
							<XAxis dataKey="split" />
							<YAxis domain={[0, 100]} unit="%" />
							<Tooltip formatter={(value) => `${Number(value).toFixed(2)}%`} />
							<ReferenceLine
								y={90}
								stroke="#B45309"
								strokeDasharray="5 5"
								label={{
									value: "Nominal 90%",
									fill: "#92400E",
									position: "insideTopLeft",
								}}
							/>
							<Bar
								dataKey="coverage"
								isAnimationActive={false}
								name="Empirical coverage (%)"
								fill="#14B8A6"
							/>
						</BarChart>
					</ResponsiveContainer>
				</div>
				<p className="mt-4 text-sm">
					Validation {research.interval.validation.toFixed(2)}%; ID{" "}
					{research.interval.id.toFixed(2)}%; OOD{" "}
					{research.interval.ood.toFixed(2)}%. Nonempty queues had lower
					coverage in several regimes.
				</p>
			</ChartFrame>
			<ChartFrame
				title="Horizon ordering violations"
				description="Counts across all arrivals in each split. Independent horizon models could violate P5 ≤ P15 ≤ P30; the coherent survival model produced zero. This chart is about ordering, not probability accuracy."
			>
				<div
					className="mt-6 h-72"
					role="img"
					aria-label="Horizon ordering violation counts by split; exact counts listed below"
				>
					<ResponsiveContainer width="100%" height="100%">
						<BarChart data={[...research.ordering]}>
							<CartesianGrid strokeDasharray="3 3" />
							<XAxis dataKey="split" />
							<YAxis allowDecimals={false} />
							<Tooltip />
							<Legend />
							<Bar
								dataKey="independent"
								isAnimationActive={false}
								name="Independent model violations"
								fill="#B45309"
							/>
							<Bar
								dataKey="coherent"
								isAnimationActive={false}
								name="Coherent model violations"
								fill="#059669"
							/>
						</BarChart>
					</ResponsiveContainer>
				</div>
				<ul className="mt-4 space-y-1 text-sm">
					{research.ordering.map((row) => (
						<li key={row.split}>
							{row.split}: {row.independent.toLocaleString()} independent,{" "}
							{row.coherent} coherent, among {row.arrivals.toLocaleString()}{" "}
							arrivals
						</li>
					))}
				</ul>
			</ChartFrame>
		</div>
	);
}
