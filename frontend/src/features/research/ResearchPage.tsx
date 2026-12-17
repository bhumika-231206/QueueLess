import {
	ArrowDownRight,
	ArrowRight,
	BookOpenText,
	FlaskConical,
	Layers3,
	ShieldCheck,
} from "lucide-react";
import { lazy, Suspense } from "react";
import { Link } from "react-router";
import { Card, LoadingState, StatusIndicator } from "../../components/ui";
import { research, sources } from "./researchData";

const ResearchCharts = lazy(() =>
	import("./ResearchCharts").then((module) => ({
		default: module.ResearchCharts,
	})),
);

function SectionHeading({
	eyebrow,
	title,
	description,
}: {
	eyebrow: string;
	title: string;
	description: string;
}) {
	return (
		<div className="mb-8 max-w-3xl">
			<p className="eyebrow">{eyebrow}</p>
			<h2 className="mt-3 text-3xl font-bold tracking-tight text-slate-ink sm:text-4xl">
				{title}
			</h2>
			<p className="mt-4 text-base leading-7 text-slate-600">{description}</p>
		</div>
	);
}

export function ResearchPage({
	staticPortfolio = false,
}: {
	staticPortfolio?: boolean;
}) {
	return (
		<>
			<section className="relative overflow-hidden bg-slate-ink text-white">
				<div
					className="absolute inset-0 opacity-30"
					aria-hidden="true"
					style={{
						background:
							"radial-gradient(circle at 70% 18%, #14b8a6, transparent 35%), radial-gradient(circle at 15% 95%, #047857, transparent 35%)",
					}}
				/>
				<div className="relative mx-auto max-w-6xl px-5 py-20 sm:px-8 sm:py-28">
					<div className="flex flex-wrap items-center gap-3">
						<StatusIndicator tone="synthetic">
							Synthetic research only
						</StatusIndicator>
						<span className="text-sm text-slate-300">
							Frozen Phase 3A–3D evidence
						</span>
					</div>
					<h1 className="mt-8 max-w-4xl text-4xl font-bold leading-tight tracking-tight sm:text-6xl">
						Know what the models can say
						<span className="text-teal-300">—and what they cannot.</span>
					</h1>
					<p className="mt-7 max-w-3xl text-lg leading-8 text-slate-200">
						QueueLess asks whether mathematical queue models, standalone machine
						learning, or residual hybrids best predict current-arrival waiting
						time under controlled simulation. The evidence below is from
						synthetic queues. It does not establish accuracy for a real
						cafeteria, a live queue, or a future arrival.
					</p>
					<button
						type="button"
						onClick={() => {
							const results = document.getElementById("results");
							if (!results) return;
							results.scrollIntoView({
								behavior: window.matchMedia("(prefers-reduced-motion: reduce)")
									.matches
									? "auto"
									: "smooth",
								block: "start",
							});
							results.focus({ preventScroll: true });
						}}
						className="mt-8 inline-flex min-h-11 items-center gap-2 rounded-xl bg-white px-5 py-3 font-bold text-slate-ink hover:bg-teal-50"
					>
						Explore measured results{" "}
						<ArrowRight className="size-4" aria-hidden="true" />
					</button>
				</div>
			</section>

			<section
				className="mx-auto max-w-6xl px-5 py-16 sm:px-8"
				aria-label="Research at a glance"
			>
				<div className="grid gap-4 sm:grid-cols-2 lg:grid-cols-4">
					{[
						[
							research.dataset.observations.toLocaleString(),
							"synthetic observations",
						],
						[
							research.dataset.runs.toLocaleString(),
							"independent simulation runs",
						],
						[
							research.dataset.configurations.toLocaleString(),
							"scenario configurations",
						],
						[research.dataset.scenarios.toLocaleString(), "scenario families"],
					].map(([value, label]) => (
						<Card key={label}>
							<p className="text-4xl font-bold tracking-tight text-slate-ink">
								{value}
							</p>
							<p className="mt-2 text-sm text-slate-600">{label}</p>
						</Card>
					))}
				</div>
				<p className="mt-4 text-sm text-slate-600">
					Source: docs/DATASET_CARD.md and docs/RESEARCH_DATASET_EVIDENCE.json.
					Counts describe simulated data, not campus measurements.
				</p>
			</section>

			<section id="method" className="border-y border-slate-200 bg-white">
				<div className="mx-auto max-w-6xl px-5 py-16 sm:px-8">
					<SectionHeading
						eyebrow="The method"
						title="A controlled comparison, with held-out runs."
						description="QueueSim generated seven demand and staffing families with piecewise arrivals, service distributions, shared FIFO queues and scheduled outages. Targets and arrival-time features were fixed before final evaluation."
					/>
					<div className="grid gap-4 md:grid-cols-4">
						{[
							[
								"Training",
								research.dataset.train,
								"Fit models and grouped folds",
							],
							[
								"Validation",
								research.dataset.validation,
								"Development selection only",
							],
							[
								"ID test",
								research.dataset.id,
								"Protected in-distribution evaluation",
							],
							[
								"OOD test",
								research.dataset.ood,
								"Held-configuration evaluation",
							],
						].map(([name, count, detail]) => (
							<Card key={name}>
								<p className="text-xs font-bold uppercase tracking-wider text-emerald-800">
									{name}
								</p>
								<p className="mt-3 text-3xl font-bold">
									{Number(count).toLocaleString()}
								</p>
								<p className="mt-2 text-sm text-slate-600">{detail}</p>
							</Card>
						))}
					</div>
					<div className="mt-6 rounded-2xl border border-teal-200 bg-teal-50 p-5 text-sm leading-7 text-teal-950">
						<strong>Primary target Y15:</strong> waiting time restricted to 15
						minutes, among observations with enough follow-up and supported
						outcomes. It is not an unrestricted wait. Whole simulation runs
						stayed in one partition. Only arrival-time queue and counter
						measurements and deterministic time derivatives entered models;
						simulator truth and future outcomes did not.
					</div>
					<p className="mt-4 text-sm text-slate-600">
						Sources: docs/DATASET_CARD.md, docs/PHASE3A_REPORT.md,
						docs/PHASE3B_REPORT.md and docs/PHASE3D_REPORT.md.
					</p>
				</div>
			</section>

			<section
				id="results"
				tabIndex={-1}
				aria-label="Measured research results"
				className="mx-auto max-w-6xl px-5 py-16 sm:px-8"
			>
				<SectionHeading
					eyebrow="Measured results"
					title="The simpler baseline was strong. ML improved it in this simulator."
					description="All MAEs below are minutes on scoreable synthetic restricted Y15 targets. Validation informed selection; protected ID and OOD tests were opened only after the protocol and candidate were frozen."
				/>
				<Suspense fallback={<LoadingState label="Loading research charts…" />}>
					<ResearchCharts />
				</Suspense>
				<div className="mt-6 grid gap-5 lg:grid-cols-2">
					<Card>
						<div className="flex items-center gap-3">
							<Layers3 className="size-5 text-emerald-700" aria-hidden="true" />
							<h3 className="text-lg font-bold">Mathematical baselines</h3>
						</div>
						<p className="mt-3 text-sm leading-7 text-slate-600">
							On validation, the queue-state mean reached{" "}
							{research.validation[0].mae.toFixed(4)} min MAE and the workload
							heuristic {research.validation[1].mae.toFixed(4)}. The M/M/c
							restricted expectation reached{" "}
							{research.mmcValidation.mae.toFixed(4)} min MAE at{" "}
							{(research.mmcValidation.predictionCoverage * 100).toFixed(2)}%
							prediction coverage among eligible targets. M/M/1 returned no
							finite estimate under unstable fitted utilization. Steady-state
							assumptions do not generally hold during bursts or outages.
						</p>
						<p className="mt-3 text-xs text-slate-500">
							Sources: docs/PHASE3A_REPORT.md; docs/PHASE3B_REPORT.md.
						</p>
					</Card>
					<Card>
						<div className="flex items-center gap-3">
							<FlaskConical
								className="size-5 text-emerald-700"
								aria-hidden="true"
							/>
							<h3 className="text-lg font-bold">
								Residual hybrids did not win
							</h3>
						</div>
						<p className="mt-3 text-sm leading-7 text-slate-600">
							Validation MAE: standalone XGBoost{" "}
							{research.validation[3].mae.toFixed(4)}. Workload + residual
							XGBoost {research.hybrids[0].validationMae.toFixed(4)}.
							Queue-state + residual XGBoost{" "}
							{research.hybrids[1].validationMae.toFixed(4)}. Neither hybrid
							improved standalone XGBoost MAE. The queue-state hybrid reduced
							raw clipping from {(research.xgbRawClipping * 100).toFixed(2)}% to{" "}
							{(research.hybrids[1].rawClipping * 100).toFixed(2)}%.
						</p>
						<p className="mt-3 text-xs text-slate-500">
							Source: docs/PHASE3C_REPORT.md; validation only.
						</p>
						<p className="mt-4 text-sm leading-7 text-slate-600">
							A later consistency audit found that standalone wait and
							service-start probability predictions disagreed on 2,946 of 9,112
							synthetic validation inputs. The serving guard withholds those
							probabilities; it does not establish accuracy for the remaining
							predictions.
						</p>
						<p className="mt-2 text-xs text-slate-500">
							Source: docs/CROSS_MODEL_CONSISTENCY.md; development validation
							only.
						</p>
					</Card>
				</div>
			</section>

			<section className="border-y border-slate-200 bg-white">
				<div className="mx-auto max-w-6xl px-5 py-16 sm:px-8">
					<SectionHeading
						eyebrow="Frozen test boundary"
						title="The preselected candidate stayed preselected."
						description="XGBoost was retained by a predeclared 0.05-minute validation tie band and simplicity/speed preference, even though random forest had slightly lower validation MAE. Protected tests did not replace the candidate."
					/>
					<div className="grid gap-5 md:grid-cols-2">
						<Card>
							<p className="text-sm font-bold text-emerald-800">
								ID test · {research.scoreable.id.toLocaleString()} scoreable
							</p>
							<p className="mt-3 text-4xl font-bold">
								0.5089 <span className="text-base font-medium">min MAE</span>
							</p>
							<p className="mt-2 text-sm text-slate-600">
								Preselected standalone XGBoost. Queue-state fallback: 0.6266
								min; forest: 0.4972 min.
							</p>
						</Card>
						<Card>
							<p className="text-sm font-bold text-emerald-800">
								OOD test · {research.scoreable.ood.toLocaleString()} scoreable
							</p>
							<p className="mt-3 text-4xl font-bold">
								0.5605 <span className="text-base font-medium">min MAE</span>
							</p>
							<p className="mt-2 text-sm text-slate-600">
								Held configurations. Queue-state fallback: 1.0457 min; forest:
								0.5547 min.
							</p>
						</Card>
					</div>
					<p className="mt-5 text-sm leading-7 text-slate-600">
						The frozen primary comparison was XGBoost minus queue-state
						customer-weighted MAE. Its 2,000 paired whole-run bootstrap
						intervals were [
						{research.primaryComparison.idCi
							.map((v) => v.toFixed(4))
							.join(", ")}
						] min on ID and [
						{research.primaryComparison.oodCi
							.map((v) => v.toFixed(4))
							.join(", ")}
						] min on OOD; both upper bounds were below the predeclared −0.05 min
						practical threshold. This describes these observed synthetic
						configurations, not universal or real-world superiority. Secondary
						comparisons are descriptive and unadjusted.
					</p>
					<p className="mt-3 text-xs text-slate-500">
						Sources: docs/PHASE3D_REPORT.md; docs/PHASE3D_EVIDENCE.json;
						docs/MODEL_CARD.md.
					</p>
				</div>
			</section>

			<section className="mx-auto max-w-6xl px-5 py-16 sm:px-8">
				<SectionHeading
					eyebrow="Uncertainty and probability"
					title="Coherence improved. Coverage still needs work."
					description="The nominal 90% interval belongs to its own point model, never to standalone XGBoost. The service-start model composes interval hazards into ordered 5/15/30-minute probabilities."
				/>
				<div className="grid gap-5 lg:grid-cols-2">
					<Card>
						<h3 className="text-lg font-bold">
							Intervals are conditional research outputs
						</h3>
						<p className="mt-3 text-sm leading-7 text-slate-600">
							Empirical coverage was {research.interval.validation.toFixed(2)}%
							on validation, {research.interval.id.toFixed(2)}% on ID, and{" "}
							{research.interval.ood.toFixed(2)}% on OOD. Nonempty-queue
							coverage was lower: ID queue 1–2{" "}
							{research.interval.idNonemptyShort.toFixed(2)}%, queue 3+{" "}
							{research.interval.idNonemptyLong.toFixed(2)}%; OOD queue 1–2{" "}
							{research.interval.oodNonemptyShort.toFixed(2)}%, queue 3+{" "}
							{research.interval.oodNonemptyLong.toFixed(2)}%. Customer-level
							conformal coverage is not guaranteed for dependent arrivals in a
							run.
						</p>
					</Card>
					<Card>
						<h3 className="text-lg font-bold">
							Ordered service-start probabilities
						</h3>
						<p className="mt-3 text-sm leading-7 text-slate-600">
							Ordering violations fell from 3,256 to zero on validation, 3,330
							to zero on ID, and 3,741 to zero on OOD. That ensures P5 ≤ P15 ≤
							P30, not that probabilities are perfectly calibrated. Brier
							differences from independent models were small and mixed; for
							example ID 15-minute coherent Brier 0.017699 versus independent
							0.017637, while OOD 15-minute coherent Brier 0.026068 versus
							independent 0.026392.
						</p>
						<p className="mt-3 text-xs text-slate-500">
							Sources: docs/PHASE3C_REPORT.md and docs/PHASE3D_REPORT.md.
						</p>
					</Card>
				</div>
			</section>

			<section
				id="limitations"
				className="border-y border-slate-200 bg-slate-ink text-white"
			>
				<div className="mx-auto max-w-6xl px-5 py-16 sm:px-8">
					<p className="text-xs font-bold uppercase tracking-[.16em] text-teal-200">
						Research limits
					</p>
					<h2 className="mt-3 text-3xl font-bold sm:text-4xl">
						A model card belongs beside the result.
					</h2>
					<div className="mt-8 grid gap-4 md:grid-cols-2">
						{[
							"All training, validation, ID and OOD observations are simulated; no campus pilot or real-world predictive accuracy is established.",
							"Nonempty queues show interval undercoverage. The nominal 90% figure is not an individual guarantee or a promise for new settings.",
							"Abandonment was not simulated as a competing event; censored and unknown outcomes are not completed waiting times.",
							staticPortfolio
								? "Current-arrival Y15 predictions cannot forecast future queue states or recommend a visit time. This static portfolio contains only precomputed fictional examples."
								: "Current-arrival Y15 predictions cannot forecast future queue states or recommend a visit time. Operational snapshots are measured, not a live feed.",
						].map((text) => (
							<div
								key={text}
								className="rounded-2xl border border-white/15 bg-white/5 p-5"
							>
								<ShieldCheck
									className="size-5 text-teal-300"
									aria-hidden="true"
								/>
								<p className="mt-4 text-sm leading-7 text-slate-200">{text}</p>
							</div>
						))}
					</div>
				</div>
			</section>

			<section id="sources" className="mx-auto max-w-6xl px-5 py-16 sm:px-8">
				<SectionHeading
					eyebrow="Reproducibility"
					title="Trace every number back to frozen evidence."
					description="The synthetic dataset, split assignments, model artifacts and final protocol have versioned identities. These repository paths are the source documents; the frontend carries a small, tested display subset rather than raw protected outcomes."
				/>
				<div className="grid gap-3 sm:grid-cols-2">
					{sources.map((source) => (
						<Card key={source.path} className="flex items-center gap-4">
							<BookOpenText
								className="size-5 shrink-0 text-emerald-700"
								aria-hidden="true"
							/>
							<div className="min-w-0">
								<p className="font-semibold">{source.title}</p>
								<code className="break-all text-xs text-slate-600">
									{source.path}
								</code>
							</div>
						</Card>
					))}
				</div>
				<div className="mt-6 rounded-2xl bg-emerald-50 p-5 text-xs leading-6 text-emerald-950">
					<p>
						Frozen final protocol SHA-256:{" "}
						<code className="break-all">{research.protocolSha256}</code>
					</p>
					<p>
						Logical research dataset digest:{" "}
						<code className="break-all">{research.datasetDigest}</code>
					</p>
				</div>
				<Link
					to="/dashboard"
					className="mt-8 inline-flex min-h-11 items-center gap-2 font-bold text-emerald-800 hover:text-emerald-950"
				>
					{staticPortfolio
						? "Explore fictional scenarios"
						: "Explore measured locations"}{" "}
					<ArrowDownRight className="size-4" aria-hidden="true" />
				</Link>
			</section>
		</>
	);
}
