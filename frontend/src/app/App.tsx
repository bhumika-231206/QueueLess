import { QueryClient, QueryClientProvider } from "@tanstack/react-query";
import { Activity, ArrowRight, Menu, X } from "lucide-react";
import { lazy, Suspense, useEffect, useState } from "react";
import {
	BrowserRouter,
	Link,
	NavLink,
	Route,
	Routes,
	useLocation,
} from "react-router";
import { LoadingState, PageContainer } from "../components/ui";
import { DashboardPage } from "../features/customer/DashboardPage";
import { LandingPage } from "../features/customer/LandingPage";
import { LocationPage } from "../features/customer/LocationPage";

const OperatorPage = lazy(() =>
	import("../features/operator/OperatorPage").then((module) => ({
		default: module.OperatorPage,
	})),
);
const ResearchPage = lazy(() =>
	import("../features/research/ResearchPage").then((module) => ({
		default: module.ResearchPage,
	})),
);

const links = [
	{ to: "/", label: "Overview", end: true },
	{ to: "/dashboard", label: "Dashboard" },
	{ to: "/operator", label: "Operator" },
	{ to: "/research", label: "Research" },
];

function PageMetadata() {
	const location = useLocation();
	useEffect(() => {
		const path = location.pathname;
		const page =
			path === "/"
				? "Overview"
				: path === "/dashboard"
					? "Locations"
					: path.startsWith("/locations/")
						? "Location details"
						: path === "/operator"
							? "Operator workspace"
							: path === "/research"
								? "Research transparency"
								: "Page not found";
		document.title = `${page} | QueueLess`;
		const description =
			path === "/research"
				? "Frozen synthetic QueueLess research evidence, methods and limitations."
				: "QueueLess — measured queue context and transparent synthetic research.";
		document
			.querySelector('meta[name="description"]')
			?.setAttribute("content", description);
	}, [location.pathname]);
	return null;
}

function Navigation() {
	const [menuOpen, setMenuOpen] = useState(false);
	return (
		<header className="border-b border-slate-200/80 bg-white/90 backdrop-blur">
			<div className="mx-auto flex max-w-6xl flex-wrap items-center justify-between gap-4 px-5 py-4 sm:px-8">
				<Link
					to="/"
					className="inline-flex items-center gap-3 rounded-lg font-bold text-slate-ink"
					aria-label="QueueLess home"
				>
					<span className="brand-mark">
						<Activity className="size-5" aria-hidden="true" />
					</span>
					<span className="text-lg tracking-tight">
						QueueLess
						<span className="block text-[.65rem] font-medium tracking-normal text-slate-500">
							Know before you go.
						</span>
					</span>
				</Link>
				<button
					type="button"
					className="inline-flex min-h-11 items-center gap-2 rounded-xl border border-slate-200 px-3 font-semibold text-slate-ink sm:hidden"
					aria-label={menuOpen ? "Close navigation" : "Open navigation"}
					aria-expanded={menuOpen}
					aria-controls="primary-navigation"
					onClick={() => setMenuOpen((value) => !value)}
				>
					{menuOpen ? (
						<X className="size-5" aria-hidden="true" />
					) : (
						<Menu className="size-5" aria-hidden="true" />
					)}{" "}
					Menu
				</button>
				<nav
					id="primary-navigation"
					aria-label="Primary navigation"
					className={`${menuOpen ? "flex" : "hidden"} w-full flex-col gap-1 border-t border-slate-100 pt-3 sm:ml-auto sm:flex sm:w-auto sm:flex-row sm:items-center sm:border-0 sm:pt-0`}
				>
					{links.map(({ to, label, end }) => (
						<NavLink
							key={to}
							to={to}
							end={end}
							className="nav-link"
							onClick={() => setMenuOpen(false)}
						>
							{label}
						</NavLink>
					))}
				</nav>
			</div>
		</header>
	);
}

function NotFoundPage() {
	return (
		<PageContainer
			eyebrow="404 · page not found"
			title="That route is not available."
			description="The page may have moved, or the address may be incorrect."
		>
			<Link
				to="/"
				className="inline-flex min-h-11 items-center gap-2 font-semibold text-emerald-800 underline underline-offset-4"
			>
				Return to QueueLess home{" "}
				<ArrowRight className="size-4" aria-hidden="true" />
			</Link>
		</PageContainer>
	);
}

export function App() {
	const [queryClient] = useState(
		() =>
			new QueryClient({
				defaultOptions: {
					queries: { retry: false, refetchOnWindowFocus: false },
				},
			}),
	);
	return (
		<QueryClientProvider client={queryClient}>
			<BrowserRouter>
				<PageMetadata />
				<a href="#main-content" className="skip-link">
					Skip to content
				</a>
				<div className="app-backdrop flex min-h-screen flex-col">
					<Navigation />
					<main id="main-content" className="flex-1" tabIndex={-1}>
						<Routes>
							<Route path="/" element={<LandingPage />} />
							<Route path="/dashboard" element={<DashboardPage />} />
							<Route path="/locations/:id" element={<LocationPage />} />
							<Route
								path="/operator"
								element={
									<Suspense
										fallback={
											<LoadingState label="Loading operator workspace…" />
										}
									>
										<OperatorPage />
									</Suspense>
								}
							/>
							<Route
								path="/research"
								element={
									<Suspense
										fallback={
											<LoadingState label="Loading research evidence…" />
										}
									>
										<ResearchPage />
									</Suspense>
								}
							/>
							<Route path="*" element={<NotFoundPage />} />
						</Routes>
					</main>
					<footer className="border-t border-slate-200/80 bg-white/80">
						<div className="mx-auto flex max-w-6xl flex-wrap justify-between gap-2 px-5 py-6 text-sm text-slate-500 sm:px-8">
							<span>© QueueLess · Know before you go.</span>
							<span>Research prototype · No live queue feed</span>
						</div>
					</footer>
				</div>
			</BrowserRouter>
		</QueryClientProvider>
	);
}
