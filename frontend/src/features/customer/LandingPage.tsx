import {
	Activity,
	ArrowRight,
	CheckCircle2,
	Clock3,
	MapPin,
	ShieldCheck,
	Sparkles,
} from "lucide-react";
import { Link } from "react-router";
import { Card, StatusIndicator } from "../../components/ui";

const steps = [
	{
		number: "01",
		title: "Find a location",
		text: "Browse locations returned by the operational API. An empty list stays empty.",
	},
	{
		number: "02",
		title: "Check the measurement",
		text: "See when queue and counter counts were measured, what is missing, and whether the source is synthetic.",
	},
	{
		number: "03",
		title: "Ask for a scenario estimate",
		text: "Request a prediction for that measured state. The result is a 15-minute restricted research estimate, not a guarantee.",
	},
];

export function LandingPage() {
	return (
		<>
			<section className="relative overflow-hidden border-b border-slate-200/70 bg-slate-ink text-white">
				<div
					className="absolute inset-0 opacity-40"
					aria-hidden="true"
					style={{
						background:
							"radial-gradient(circle at 75% 30%, #0d9488 0, transparent 38%), radial-gradient(circle at 15% 90%, #065f46 0, transparent 32%)",
					}}
				/>
				<div className="relative mx-auto grid max-w-6xl gap-12 px-5 py-20 sm:px-8 sm:py-28 lg:grid-cols-[1.05fr_.95fr] lg:items-center lg:py-32">
					<div>
						<span className="inline-flex items-center gap-2 rounded-full border border-teal-300/40 bg-teal-900/30 px-4 py-2 text-xs font-bold uppercase tracking-[.16em] text-teal-100">
							<Sparkles className="size-4" aria-hidden="true" /> Queue
							intelligence, with context
						</span>
						<h1 className="mt-7 max-w-2xl text-5xl font-bold leading-[1.08] tracking-tight sm:text-6xl lg:text-7xl">
							Know before <span className="text-teal-300">you go.</span>
						</h1>
						<p className="mt-7 max-w-xl text-lg leading-8 text-slate-200">
							See measured queue conditions, their freshness, and a clearly
							bounded current-arrival research estimate—so the information
							behind a visit is visible.
						</p>
						<div className="mt-9 flex flex-wrap items-center gap-4">
							<Link
								to="/dashboard"
								className="inline-flex min-h-12 items-center gap-3 rounded-xl bg-white px-6 py-3 font-bold text-slate-ink transition-colors hover:bg-teal-50"
							>
								Explore locations{" "}
								<ArrowRight className="size-4" aria-hidden="true" />
							</Link>
							<span className="text-sm text-slate-300">
								No live feed or real-world accuracy claim
							</span>
						</div>
					</div>
					<div className="relative">
						<div
							className="absolute -inset-6 rounded-[2.5rem] border border-teal-200/20"
							aria-hidden="true"
						/>
						<div className="relative rounded-[1.75rem] border border-white/15 bg-white/10 p-5 shadow-2xl backdrop-blur sm:p-7">
							<div className="flex items-center justify-between border-b border-white/15 pb-5">
								<div className="flex items-center gap-3">
									<span className="grid size-10 place-items-center rounded-xl bg-teal-300 text-slate-ink">
										<Activity className="size-5" aria-hidden="true" />
									</span>
									<div>
										<p className="text-sm font-bold">QueueLess flow</p>
										<p className="text-xs text-slate-300">
											Illustration · no measured data
										</p>
									</div>
								</div>
								<span
									className="size-2 rounded-full bg-teal-300"
									aria-hidden="true"
								/>
							</div>
							<div className="space-y-3 pt-5">
								{[
									{
										icon: <MapPin className="size-5" />,
										title: "Location",
										detail: "Discover an available place",
									},
									{
										icon: <Clock3 className="size-5" />,
										title: "Measurement",
										detail: "Check timestamp and source",
									},
									{
										icon: <ShieldCheck className="size-5" />,
										title: "Estimate",
										detail: "Read bounded model output",
									},
								].map((item, index) => (
									<div
										key={item.title}
										className="flex items-center gap-4 rounded-xl border border-white/10 bg-slate-950/25 p-4"
									>
										<span
											className="grid size-10 place-items-center rounded-lg bg-white/10 text-teal-200"
											aria-hidden="true"
										>
											{item.icon}
										</span>
										<div className="min-w-0 flex-1">
											<p className="font-semibold">{item.title}</p>
											<p className="text-sm text-slate-300">{item.detail}</p>
										</div>
										<span className="text-xs font-bold text-teal-200">
											0{index + 1}
										</span>
									</div>
								))}
							</div>
						</div>
					</div>
				</div>
			</section>

			<section
				className="mx-auto max-w-6xl px-5 py-20 sm:px-8"
				aria-labelledby="how-title"
			>
				<div className="max-w-2xl">
					<p className="eyebrow">A measured path to context</p>
					<h2
						id="how-title"
						className="mt-3 text-3xl font-bold tracking-tight sm:text-4xl"
					>
						How QueueLess works
					</h2>
					<p className="mt-4 leading-7 text-slate-600">
						The interface keeps observations, model predictions, and research
						evidence distinct.
					</p>
				</div>
				<div className="mt-9 grid gap-4 md:grid-cols-3">
					{steps.map((step) => (
						<Card key={step.number}>
							<span className="text-sm font-bold text-emerald-700">
								{step.number}
							</span>
							<h3 className="mt-5 text-xl font-semibold">{step.title}</h3>
							<p className="mt-3 text-sm leading-7 text-slate-600">
								{step.text}
							</p>
						</Card>
					))}
				</div>
			</section>

			<section className="border-y border-slate-200 bg-white">
				<div className="mx-auto max-w-6xl px-5 py-20 sm:px-8">
					<p className="eyebrow">Built for clarity</p>
					<h2 className="mt-3 text-3xl font-bold tracking-tight sm:text-4xl">
						Know what each number means.
					</h2>
					<div className="mt-8 grid gap-5 md:grid-cols-3">
						{[
							[
								"Measured state",
								"Queue length, counters, timestamp, source, and missing values appear together.",
							],
							[
								"Bounded estimate",
								"The standalone model estimates waiting time restricted to the first 15 minutes.",
							],
							[
								"Separate uncertainty",
								"Interval bounds belong to their own point model; service-start probabilities stay ordered by horizon.",
							],
						].map(([title, text]) => (
							<div key={title} className="flex gap-3">
								<CheckCircle2
									className="mt-1 size-5 shrink-0 text-emerald-700"
									aria-hidden="true"
								/>
								<div>
									<h3 className="font-semibold">{title}</h3>
									<p className="mt-2 text-sm leading-6 text-slate-600">
										{text}
									</p>
								</div>
							</div>
						))}
					</div>
				</div>
			</section>

			<section
				className="mx-auto max-w-6xl px-5 py-20 sm:px-8"
				aria-labelledby="research-title"
			>
				<div className="flex flex-wrap items-end justify-between gap-5">
					<div>
						<p className="eyebrow">Frozen synthetic research</p>
						<h2
							id="research-title"
							className="mt-3 text-3xl font-bold tracking-tight sm:text-4xl"
						>
							Measured in simulation. Not in a campus pilot.
						</h2>
					</div>
					<StatusIndicator tone="synthetic">
						Synthetic test evidence
					</StatusIndicator>
				</div>
				<div className="mt-9 grid gap-4 sm:grid-cols-2">
					<Card>
						<p className="text-sm font-semibold text-slate-600">
							ID test · scoreable Y15 arrivals
						</p>
						<p className="mt-4 text-4xl font-bold tracking-tight text-slate-ink">
							0.5089{" "}
							<span className="text-lg font-medium text-slate-500">
								min MAE
							</span>
						</p>
						<p className="mt-3 text-sm text-slate-600">
							Standalone XGBoost · 8,623 scoreable of 9,099 arrivals.
						</p>
					</Card>
					<Card>
						<p className="text-sm font-semibold text-slate-600">
							Held-configuration OOD test · scoreable Y15 arrivals
						</p>
						<p className="mt-4 text-4xl font-bold tracking-tight text-slate-ink">
							0.5605{" "}
							<span className="text-lg font-medium text-slate-500">
								min MAE
							</span>
						</p>
						<p className="mt-3 text-sm text-slate-600">
							Standalone XGBoost · 22,181 scoreable of 23,388 arrivals.
						</p>
					</Card>
				</div>
				<p className="mt-5 max-w-4xl text-sm leading-6 text-slate-600">
					Source: frozen Phase 3D synthetic evaluation,{" "}
					<code>docs/PHASE3D_REPORT.md</code>. MAE is average absolute error
					among eligible simulated targets. These figures do not establish
					real-world predictive accuracy, individual wait guarantees, or OOD
					coverage for arbitrary new settings. The separate nominal 90% interval
					undercovered nonempty queues.
				</p>
			</section>
		</>
	);
}
