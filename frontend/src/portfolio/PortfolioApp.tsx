import { Activity, ArrowRight, Menu, X } from "lucide-react";
import { lazy, Suspense, useEffect, useState } from "react";
import {
	HashRouter,
	Link,
	NavLink,
	Route,
	Routes,
	useLocation,
} from "react-router";
import {
	Card,
	LoadingState,
	PageContainer,
	StatusIndicator,
} from "../components/ui";
import { research } from "../features/research/researchData";
import { ScenarioExplorer } from "./ScenarioExplorer";

const ResearchPage = lazy(() =>
	import("../features/research/ResearchPage").then((module) => ({
		default: module.ResearchPage,
	})),
);

export function repositoryUrl(raw: string | undefined): string | null {
	if (!raw) return null;
	try {
		const url = new URL(raw);
		if (
			url.protocol !== "https:" ||
			url.hostname !== "github.com" ||
			url.username ||
			url.password ||
			url.search ||
			url.hash ||
			!/^\/[A-Za-z0-9_.-]+\/[A-Za-z0-9_.-]+\/?$/.test(url.pathname)
		)
			return null;
		return url.href.replace(/\/$/, "");
	} catch {
		return null;
	}
}

const projectUrl = repositoryUrl(
	import.meta.env.VITE_PORTFOLIO_REPOSITORY_URL ??
		"https://github.com/bhumika-231206/QueueLess",
);
const navLinks = [
	{ to: "/", label: "Overview" },
	{ to: "/dashboard", label: "Explore scenarios" },
	{ to: "/research", label: "Research" },
];

function ProjectLinks() {
	if (!projectUrl)
		return (
			<p className="text-sm text-slate-600">
				Project source and documentation links await a verified repository URL.
			</p>
		);
	return (
		<div className="flex flex-wrap gap-x-6 gap-y-2 text-sm font-semibold">
			<a
				className="text-emerald-800 underline"
				href={projectUrl}
				rel="noopener noreferrer"
			>
				Full project
			</a>
			<a
				className="text-emerald-800 underline"
				href={`${projectUrl}/blob/main/docs/PHASE3D_REPORT.md`}
				rel="noopener noreferrer"
			>
				Research documentation
			</a>
			<a
				className="text-emerald-800 underline"
				href={`${projectUrl}/blob/main/docs/DEMO_GUIDE.md`}
				rel="noopener noreferrer"
			>
				Local Docker instructions
			</a>
		</div>
	);
}

function Landing() {
	return (
		<>
			<section className="bg-slate-ink text-white">
				<div className="mx-auto grid max-w-6xl gap-10 px-5 py-20 sm:px-8 sm:py-28 lg:grid-cols-2 lg:items-center">
					<div>
						<StatusIndicator tone="synthetic">
							Static synthetic portfolio
						</StatusIndicator>
						<h1 className="mt-7 text-5xl font-bold tracking-tight sm:text-6xl">
							Know before <span className="text-teal-300">you go.</span>
						</h1>
						<p className="mt-6 max-w-xl text-lg leading-8 text-slate-200">
							Explore fixed fictional queue states and frozen research-model
							outputs. This site has no live queue feed or browser-side model
							inference.
						</p>
						<Link
							to="/dashboard"
							className="mt-8 inline-flex min-h-12 items-center gap-2 rounded-xl bg-white px-6 py-3 font-bold text-slate-ink hover:bg-teal-50"
						>
							Explore seven scenarios{" "}
							<ArrowRight className="size-5" aria-hidden="true" />
						</Link>
					</div>
					<Card className="text-slate-ink">
						<p className="eyebrow">Frozen synthetic research</p>
						<p className="mt-4 text-4xl font-bold tabular-nums">
							{research.dataset.observations.toLocaleString()}
						</p>
						<p className="mt-2 text-slate-600">
							synthetic observations across {research.dataset.runs} runs and
							seven scenario families
						</p>
						<p className="mt-6 border-t border-slate-200 pt-5 text-sm leading-6 text-slate-600">
							The interactive examples are precomputed illustrations, not a live
							service, scenario-wide evaluation, or evidence of real-world
							predictive accuracy.
						</p>
					</Card>
				</div>
			</section>
			<section className="mx-auto grid max-w-6xl gap-5 px-5 py-14 sm:px-8 md:grid-cols-3">
				<Card>
					<h2 className="text-lg font-bold">Inspect the state</h2>
					<p className="mt-3 text-sm leading-6 text-slate-600">
						Each example exposes its recorded fictional UTC time, queue and
						counter counts.
					</p>
				</Card>
				<Card>
					<h2 className="text-lg font-bold">See bounded predictions</h2>
					<p className="mt-3 text-sm leading-6 text-slate-600">
						Y15 is expected waiting time capped at 15 minutes. A separate model
						supplies its own interval.
					</p>
				</Card>
				<Card>
					<h2 className="text-lg font-bold">Read the limits</h2>
					<p className="mt-3 text-sm leading-6 text-slate-600">
						Inconsistent service probabilities are withheld. All reported
						accuracy is synthetic.
					</p>
				</Card>
			</section>
			<section className="mx-auto max-w-6xl px-5 pb-16 sm:px-8">
				<Card>
					<h2 className="text-xl font-bold">Explore the full project</h2>
					<p className="my-3 text-sm text-slate-600">
						The FastAPI, SQLite and operator experience remains available for
						local use only.
					</p>
					<ProjectLinks />
				</Card>
			</section>
		</>
	);
}

function NotFound() {
	return (
		<PageContainer
			eyebrow="Static portfolio"
			title="This page is unavailable."
			description="The static edition has no operator access, live queue feed or ingestion."
		>
			<Link to="/" className="font-semibold text-emerald-800 underline">
				Return to QueueLess
			</Link>
		</PageContainer>
	);
}

function Metadata() {
	const location = useLocation();
	useEffect(() => {
		document.title = `${location.pathname === "/research" ? "Research" : location.pathname === "/dashboard" ? "Scenario explorer" : "Portfolio"} | QueueLess`;
	}, [location.pathname]);
	return null;
}

function Shell() {
	const [menuOpen, setMenuOpen] = useState(false);
	return (
		<>
			<Metadata />
			<button
				type="button"
				className="skip-link"
				onClick={() => document.getElementById("main-content")?.focus()}
			>
				Skip to content
			</button>
			<div className="app-backdrop flex min-h-screen flex-col">
				<header className="border-b border-slate-200 bg-white">
					<div className="mx-auto flex max-w-6xl flex-wrap items-center justify-between gap-4 px-5 py-4 sm:px-8">
						<Link
							to="/"
							className="inline-flex items-center gap-3 font-bold text-slate-ink"
							aria-label="QueueLess home"
						>
							<span className="brand-mark">
								<Activity className="size-5" aria-hidden="true" />
							</span>
							<span>
								QueueLess
								<span className="block text-xs font-medium text-slate-500">
									Know before you go.
								</span>
							</span>
						</Link>
						<button
							type="button"
							className="inline-flex min-h-11 items-center gap-2 rounded-xl border border-slate-300 px-3 sm:hidden"
							aria-label={menuOpen ? "Close navigation" : "Open navigation"}
							aria-expanded={menuOpen}
							aria-controls="portfolio-navigation"
							onClick={() => setMenuOpen((value) => !value)}
						>
							{menuOpen ? (
								<X aria-hidden="true" />
							) : (
								<Menu aria-hidden="true" />
							)}{" "}
							Menu
						</button>
						<nav
							id="portfolio-navigation"
							aria-label="Primary navigation"
							className={`${menuOpen ? "flex" : "hidden"} w-full flex-col gap-1 border-t border-slate-100 pt-3 sm:ml-auto sm:flex sm:w-auto sm:flex-row sm:items-center sm:border-0 sm:pt-0`}
						>
							{navLinks.map(({ to, label }) => (
								<NavLink
									key={to}
									to={to}
									end={to === "/"}
									className="nav-link"
									onClick={() => setMenuOpen(false)}
								>
									{label}
								</NavLink>
							))}
						</nav>
					</div>
				</header>
				<main id="main-content" className="flex-1" tabIndex={-1}>
					<Routes>
						<Route path="/" element={<Landing />} />
						<Route path="/dashboard" element={<ScenarioExplorer />} />
						<Route
							path="/research"
							element={
								<Suspense fallback={<LoadingState label="Loading research…" />}>
									<ResearchPage staticPortfolio />
								</Suspense>
							}
						/>
						<Route path="*" element={<NotFound />} />
					</Routes>
				</main>
				<footer className="border-t border-slate-200 bg-white">
					<div className="mx-auto flex max-w-6xl flex-wrap justify-between gap-3 px-5 py-6 text-sm text-slate-600 sm:px-8">
						<span>QueueLess · Know before you go.</span>
						<span>Static fictional examples · No live inference</span>
						<ProjectLinks />
					</div>
				</footer>
			</div>
		</>
	);
}

export function PortfolioApp() {
	return (
		<HashRouter>
			<Shell />
		</HashRouter>
	);
}
