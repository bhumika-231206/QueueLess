import { useEffect, useState } from "react";
import {
	Card,
	ErrorState,
	LoadingState,
	PageContainer,
	StatusIndicator,
} from "../components/ui";
import {
	loadPortfolioFixture,
	scenarioFamilies,
	type PortfolioFixture,
} from "./data";

const labels: Record<(typeof scenarioFamilies)[number], string> = {
	normal_weekday: "Normal weekday",
	lunch_rush: "Lunch rush",
	quiet_afternoon: "Quiet afternoon",
	arrival_burst: "Arrival burst",
	counter_breakdown: "Counter breakdown",
	understaffing: "Understaffing",
	weekend: "Weekend",
};

function count(value: number | null | undefined): string {
	return value == null ? "Unknown" : String(value);
}

function Probability({ label, value }: { label: string; value: number }) {
	const percent = value * 100;
	return (
		<div>
			<div className="flex justify-between gap-3 text-sm">
				<span>{label}</span>
				<strong className="tabular-nums">{percent.toFixed(1)}%</strong>
			</div>
			<div
				role="progressbar"
				aria-label={label}
				aria-valuemin={0}
				aria-valuemax={100}
				aria-valuenow={percent}
				className="mt-2 h-3 overflow-hidden rounded-full bg-slate-200"
			>
				<div className="h-full bg-teal-600" style={{ width: `${percent}%` }} />
			</div>
		</div>
	);
}

export function ScenarioExplorer({
	load = loadPortfolioFixture,
}: {
	load?: () => Promise<PortfolioFixture>;
}) {
	const [fixture, setFixture] = useState<PortfolioFixture | null>(null);
	const [error, setError] = useState<string | null>(null);
	const [selected, setSelected] =
		useState<(typeof scenarioFamilies)[number]>("normal_weekday");
	useEffect(() => {
		let active = true;
		load().then(
			(value) => {
				if (active) setFixture(value);
			},
			(reason: unknown) => {
				if (active)
					setError(
						reason instanceof Error
							? reason.message
							: "Synthetic examples are unavailable.",
					);
			},
		);
		return () => {
			active = false;
		};
	}, [load]);

	const item = fixture?.items.find(
		(entry) => entry.scenario_family === selected,
	);
	return (
		<PageContainer
			eyebrow="Static portfolio · seven fictional scenarios"
			title="Explore a precomputed queue state."
			description="Choose a fixed synthetic example. The site does not run live inference, simulate a new queue, or forecast a future visit."
		>
			{error && <ErrorState title="Examples unavailable" description={error} />}
			{!error && !fixture && (
				<LoadingState label="Loading verified examples…" />
			)}
			{fixture && (
				<>
					<fieldset className="mb-7 flex flex-wrap gap-2">
						<legend className="sr-only">Scenario families</legend>
						{scenarioFamilies.map((family) => (
							<button
								type="button"
								key={family}
								aria-pressed={selected === family}
								onClick={() => setSelected(family)}
								className={`min-h-11 rounded-xl border px-4 py-2 text-sm font-semibold transition-colors ${selected === family ? "border-emerald-800 bg-emerald-800 text-white" : "border-slate-300 bg-white text-slate-800 hover:bg-slate-50"}`}
							>
								{labels[family]}
							</button>
						))}
					</fieldset>
					{item ? (
						<div aria-live="polite" className="grid gap-5 lg:grid-cols-2">
							<Card>
								<StatusIndicator tone="synthetic">
									Precomputed synthetic example
								</StatusIndicator>
								<h2 className="mt-5 text-2xl font-bold">{labels[selected]}</h2>
								<p className="mt-2 text-sm text-slate-600">
									Fictional arrival state recorded at{" "}
									{item.request.arrival_time}.
								</p>
								<dl className="mt-6 grid grid-cols-2 gap-4 text-sm">
									<div>
										<dt className="text-slate-600">Queue length</dt>
										<dd className="text-xl font-bold">
											{count(item.request.queue_length_at_arrival)}
										</dd>
									</div>
									<div>
										<dt className="text-slate-600">Operational counters</dt>
										<dd className="text-xl font-bold">
											{count(item.request.active_counters)}
										</dd>
									</div>
									<div>
										<dt className="text-slate-600">Busy counters</dt>
										<dd className="text-xl font-bold">
											{count(item.request.busy_counters_at_arrival)}
										</dd>
									</div>
									<div>
										<dt className="text-slate-600">Source</dt>
										<dd className="font-semibold">Curated fictional input</dd>
									</div>
								</dl>
								<p className="mt-6 break-all text-xs text-slate-500">
									Scenario configuration:{" "}
									{item.scenario_configuration_fingerprint}
								</p>
							</Card>
							<Card>
								<h2 className="text-xl font-bold">Restricted Y15 prediction</h2>
								<p className="mt-3 text-4xl font-bold tabular-nums text-emerald-800">
									{item.response.standalone_xgboost.restricted_wait_minutes_15.toFixed(
										2,
									)}{" "}
									<span className="text-base font-medium">min</span>
								</p>
								<p className="mt-2 text-sm text-slate-600">
									Standalone XGBoost ·{" "}
									{item.response.standalone_xgboost.model_id}. Expected wait
									capped at 15 minutes, not an unrestricted waiting time.
								</p>
								<div className="mt-6 border-t border-slate-200 pt-5">
									<h3 className="font-bold">Separate interval model</h3>
									<p className="mt-2 text-lg tabular-nums">
										Point{" "}
										{item.response.interval.point_restricted_wait_minutes_15.toFixed(
											2,
										)}{" "}
										min · interval{" "}
										{item.response.interval.lower_minutes.toFixed(2)}–
										{item.response.interval.upper_minutes.toFixed(2)} min
									</p>
									<p className="mt-1 text-sm text-slate-600">
										{item.response.interval.point_model_id}. These bounds belong
										to this separate point, not XGBoost.
									</p>
								</div>
							</Card>
							<Card className="lg:col-span-2">
								<h2 className="text-xl font-bold">
									Service-start probabilities
								</h2>
								{item.response.service_probabilities ? (
									<div className="mt-5 grid gap-5 sm:grid-cols-3">
										<Probability
											label="Within 5 minutes"
											value={
												item.response.service_probabilities.service_within_5
											}
										/>
										<Probability
											label="Within 15 minutes"
											value={
												item.response.service_probabilities.service_within_15
											}
										/>
										<Probability
											label="Within 30 minutes"
											value={
												item.response.service_probabilities.service_within_30
											}
										/>
									</div>
								) : (
									<div
										className="mt-4 rounded-xl border border-amber-300 bg-amber-50 p-4 text-amber-950"
										role="status"
									>
										<strong>Unavailable</strong> · the independently trained
										probability model disagrees with the standalone wait
										estimate. Reason:{" "}
										{item.response.probability_availability.reason}. No
										probability is shown as zero or adjusted.
									</div>
								)}
								<p className="mt-5 text-sm leading-6 text-slate-600">
									These models were validated only on synthetic research data.
									The nominal 90% interval undercovered nonempty queues; it is
									not an individual guarantee. Abandonment is not modeled as a
									competing event. Passing the probability guard does not
									establish accuracy.
								</p>
							</Card>
						</div>
					) : (
						<ErrorState
							title="Example unavailable"
							description="No precomputed result exists for this scenario."
						/>
					)}
				</>
			)}
		</PageContainer>
	);
}
