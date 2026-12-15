import { useQuery, useQueryClient } from "@tanstack/react-query";
import { KeyRound, LogOut, RefreshCw } from "lucide-react";
import {
	lazy,
	Suspense,
	useCallback,
	useEffect,
	useMemo,
	useState,
} from "react";
import { ApiClientError } from "../../api/client";
import { api } from "../../api/instance";
import {
	Button,
	Card,
	EmptyState,
	ErrorState,
	LoadingState,
	PageContainer,
} from "../../components/ui";
import { failureMessage } from "../customer/format";
import { useLocations } from "../customer/queries";
import { IngestionForm } from "./IngestionForm";
import { utcInput, validatedRange } from "./range";

const privateQuery = (query: { queryKey: readonly unknown[] }) =>
	query.queryKey[0] === "operator-analytics";
const AnalyticsView = lazy(() =>
	import("./AnalyticsView").then((module) => ({
		default: module.AnalyticsView,
	})),
);

export function OperatorPage() {
	const queryClient = useQueryClient();
	const [tokenInput, setTokenInput] = useState("");
	const [token, setToken] = useState<string | null>(null);
	const [accessError, setAccessError] = useState<string | null>(null);
	const [locationId, setLocationId] = useState("");
	const [start, setStart] = useState(() =>
		utcInput(new Date(Date.now() - 24 * 60 * 60 * 1000)),
	);
	const [end, setEnd] = useState(() => utcInput(new Date()));
	const [bucket, setBucket] = useState<15 | 30 | 60>(60);
	const [verified, setVerified] = useState(false);
	const locations = useLocations();
	const selectedLocation = locationId || locations.data?.[0]?.location_id || "";
	const range = useMemo(
		() => validatedRange(start, end, bucket),
		[start, end, bucket],
	);
	const analytics = useQuery({
		queryKey: [
			"operator-analytics",
			selectedLocation,
			range?.start,
			range?.end,
			bucket,
		],
		queryFn: async ({ signal }) => {
			const result = await api.getAnalytics(
				selectedLocation,
				range?.start ?? "",
				range?.end ?? "",
				bucket,
				token ?? "",
				{ signal },
			);
			const kind = locations.data?.find(
				(item) => item.location_id === selectedLocation,
			)?.location_kind;
			if (
				kind &&
				result.source_type !==
					(kind === "synthetic_demo" ? "synthetic" : "real")
			)
				throw new ApiClientError(
					"invalid_response",
					"Analytics source did not match location kind",
				);
			return result;
		},
		enabled: Boolean(token && selectedLocation && range),
		staleTime: 30_000,
		retry: false,
	});
	const exit = useCallback(() => {
		setToken(null);
		setTokenInput("");
		setVerified(false);
		void queryClient.cancelQueries({ predicate: privateQuery });
		queryClient.removeQueries({ predicate: privateQuery });
	}, [queryClient]);
	useEffect(
		() => () => {
			void queryClient.cancelQueries({ predicate: privateQuery });
			queryClient.removeQueries({ predicate: privateQuery });
		},
		[queryClient],
	);
	useEffect(() => {
		if (!token || !analytics.error) return;
		if (
			analytics.error instanceof ApiClientError &&
			[401, 403].includes(analytics.error.status ?? 0)
		) {
			setAccessError(
				analytics.error.status === 403
					? "Operator access is disabled on the backend."
					: "The operator token was not accepted.",
			);
			exit();
		}
	}, [analytics.error, token, exit]);
	useEffect(() => {
		if (token && analytics.isSuccess) setVerified(true);
	}, [token, analytics.isSuccess]);

	function enter(event: React.FormEvent<HTMLFormElement>) {
		event.preventDefault();
		if (!tokenInput.trim()) {
			setAccessError("Enter an operator token.");
			return;
		}
		setAccessError(null);
		setVerified(false);
		setToken(tokenInput);
		setTokenInput("");
	}

	return (
		<PageContainer
			eyebrow="Operator workspace"
			title="Operational context, with provenance."
			description="Authorized historical aggregate measurements. This shared token is a local access boundary, not per-user production authentication."
		>
			{!token ? (
				<Card className="max-w-xl">
					<div className="flex items-center gap-3">
						<KeyRound className="size-6 text-emerald-700" aria-hidden="true" />
						<h2 className="text-xl font-bold">Operator access</h2>
					</div>
					<p className="mt-3 text-sm leading-6 text-slate-600">
						Enter the backend-configured operator token. It stays in this page's
						memory and is sent only in authorization headers. Leaving this page
						clears it and private query data.
					</p>
					<form onSubmit={enter} className="mt-6 space-y-4">
						<label className="block text-sm font-semibold">
							Operator token
							<input
								type="password"
								autoComplete="off"
								value={tokenInput}
								onChange={(event) => setTokenInput(event.target.value)}
								className="mt-2 block min-h-11 w-full rounded-xl border border-slate-300 px-4"
							/>
						</label>
						{accessError && (
							<p role="alert" className="text-sm text-red-800">
								{accessError}
							</p>
						)}
						<Button type="submit">Continue securely</Button>
					</form>
				</Card>
			) : (
				<div className="space-y-7">
					<div className="flex flex-wrap items-center justify-between gap-3">
						<p className="text-sm text-slate-600">
							Private workspace. Exit clears the in-memory token and private
							responses.
						</p>
						<Button variant="secondary" onClick={exit}>
							<LogOut className="size-4" aria-hidden="true" /> Exit operator
							workspace
						</Button>
					</div>
					{locations.isPending ? (
						<LoadingState label="Loading locations…" />
					) : locations.isError ? (
						<ErrorState
							title="Locations unavailable"
							description={failureMessage(locations.error)}
							onRetry={() => void locations.refetch()}
						/>
					) : locations.data.length === 0 ? (
						<EmptyState
							title="No locations available"
							description="Operator access cannot be verified without a location. No measurements are invented."
						/>
					) : (
						<>
							<Card>
								<h2 className="text-xl font-bold">Historical view</h2>
								<div className="mt-5 grid gap-4 sm:grid-cols-2 lg:grid-cols-4">
									<label className="text-sm font-semibold">
										Location
										<select
											value={selectedLocation}
											onChange={(event) => setLocationId(event.target.value)}
											className="mt-2 block min-h-11 w-full rounded-xl border border-slate-300 px-3"
										>
											{locations.data.map((item) => (
												<option key={item.location_id} value={item.location_id}>
													{item.display_name} (
													{item.location_kind === "synthetic_demo"
														? "synthetic"
														: "real"}
													)
												</option>
											))}
										</select>
									</label>
									<label className="text-sm font-semibold">
										Start (UTC)
										<input
											type="datetime-local"
											value={start}
											onChange={(event) => setStart(event.target.value)}
											className="mt-2 block min-h-11 w-full rounded-xl border border-slate-300 px-3"
										/>
									</label>
									<label className="text-sm font-semibold">
										End, excluded (UTC)
										<input
											type="datetime-local"
											value={end}
											onChange={(event) => setEnd(event.target.value)}
											className="mt-2 block min-h-11 w-full rounded-xl border border-slate-300 px-3"
										/>
									</label>
									<label className="text-sm font-semibold">
										Bucket size
										<select
											value={bucket}
											onChange={(event) =>
												setBucket(Number(event.target.value) as 15 | 30 | 60)
											}
											className="mt-2 block min-h-11 w-full rounded-xl border border-slate-300 px-3"
										>
											<option value={15}>15 minutes</option>
											<option value={30}>30 minutes</option>
											<option value={60}>60 minutes</option>
										</select>
									</label>
								</div>
								{!range && (
									<p role="alert" className="mt-4 text-sm text-amber-900">
										Choose increasing UTC times within 31 days and no more than
										1,000 buckets.
									</p>
								)}
								<Button
									variant="secondary"
									className="mt-5"
									disabled={!range || analytics.isFetching}
									onClick={() => void analytics.refetch()}
								>
									<RefreshCw className="size-4" aria-hidden="true" /> Refresh
									analytics
								</Button>
							</Card>
							{analytics.isPending && range ? (
								<LoadingState label="Loading authorized analytics…" />
							) : analytics.isError ? (
								<ErrorState
									title="Analytics unavailable"
									description={failureMessage(analytics.error)}
									onRetry={() => void analytics.refetch()}
								/>
							) : analytics.data && verified ? (
								<Suspense fallback={<LoadingState label="Loading charts…" />}>
									<AnalyticsView data={analytics.data} />
								</Suspense>
							) : null}
							{verified && (
								<IngestionForm
									locations={locations.data}
									token={token}
									onAuthorizationFailure={(disabled) => {
										setAccessError(
											disabled
												? "Operator access is disabled on the backend."
												: "The operator token was not accepted.",
										);
										exit();
									}}
								/>
							)}
						</>
					)}
				</div>
			)}
		</PageContainer>
	);
}
