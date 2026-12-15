import { useMutation, useQueryClient } from "@tanstack/react-query";
import { useEffect, useRef, useState } from "react";
import { ApiClientError } from "../../api/client";
import type {
	AggregateObservationRequest,
	Location,
} from "../../api/contracts";
import { aggregateObservationRequestSchema } from "../../api/contracts";
import { api } from "../../api/instance";
import { Button, Card } from "../../components/ui";
import { failureMessage } from "../customer/format";
import { parseUtcInput, utcInput } from "./range";

function nullableCount(value: string): number | null {
	return value.trim() === "" ? null : Number(value);
}

export function IngestionForm({
	locations,
	token,
	onAuthorizationFailure,
}: {
	locations: Location[];
	token: string;
	onAuthorizationFailure: (disabled: boolean) => void;
}) {
	const realLocations = locations.filter(
		(item) => item.location_kind === "operational" && item.is_active,
	);
	const [locationId, setLocationId] = useState(
		realLocations[0]?.location_id ?? "",
	);
	const [measuredAt, setMeasuredAt] = useState(utcInput(new Date()));
	const [queue, setQueue] = useState("");
	const [operational, setOperational] = useState("");
	const [busy, setBusy] = useState("");
	const [provenance, setProvenance] = useState("");
	const [method, setMethod] = useState<"manual_count" | "system_counter">(
		"manual_count",
	);
	const [confirmed, setConfirmed] = useState(false);
	const [error, setError] = useState<string | null>(null);
	const controller = useRef<AbortController | null>(null);
	useEffect(() => () => controller.current?.abort(), []);
	const queryClient = useQueryClient();
	const mutation = useMutation({
		mutationFn: ({
			payload,
			signal,
		}: {
			payload: AggregateObservationRequest;
			signal: AbortSignal;
		}) => api.postObservation(payload, token, { signal }),
		retry: false,
		onSuccess: (snapshot) => {
			setConfirmed(false);
			void queryClient.invalidateQueries({ queryKey: ["operator-analytics"] });
			void queryClient.invalidateQueries({
				queryKey: ["queue-status", snapshot.location_id],
			});
		},
		onError: (failure) => {
			if (
				failure instanceof ApiClientError &&
				[401, 403].includes(failure.status ?? 0)
			)
				onAuthorizationFailure(failure.status === 403);
		},
	});

	function submit(event: React.FormEvent<HTMLFormElement>) {
		event.preventDefault();
		setError(null);
		if (!realLocations.some((item) => item.location_id === locationId)) {
			setError("Select an active real location.");
			return;
		}
		if (!confirmed) {
			setError("Confirm that this is a real aggregate measurement.");
			return;
		}
		const measuredUtc = parseUtcInput(measuredAt);
		const payload = {
			observation_id: crypto.randomUUID(),
			location_id: locationId,
			measured_at: measuredUtc ?? "",
			queue_length: nullableCount(queue),
			operational_counters: nullableCount(operational),
			busy_counters: nullableCount(busy),
			source_type: "real",
			provenance_ref: provenance.trim(),
			measurement_method: method,
		};
		const parsed = aggregateObservationRequestSchema.safeParse(payload);
		if (!parsed.success) {
			setError(
				"Check the UTC time, anonymous provenance UUID, and nonnegative counter counts. Busy cannot exceed operational counters.",
			);
			return;
		}
		controller.current?.abort();
		controller.current = new AbortController();
		mutation.mutate({
			payload: parsed.data,
			signal: controller.current.signal,
		});
	}

	return (
		<Card>
			<h2 className="text-2xl font-bold">Record an aggregate measurement</h2>
			<p className="mt-2 text-sm leading-6 text-slate-600">
				Authorized real locations only. Count people, not identities. The server
				sets ingestion time. Blank counts mean not measured, never zero.
			</p>
			{realLocations.length === 0 ? (
				<p className="mt-5 text-amber-900">
					No active real location is available. Synthetic demo locations cannot
					accept real ingestion.
				</p>
			) : (
				<form onSubmit={submit} className="mt-6 grid gap-4 sm:grid-cols-2">
					<label className="text-sm font-semibold">
						Real location
						<select
							value={locationId}
							onChange={(event) => setLocationId(event.target.value)}
							className="mt-2 block min-h-11 w-full rounded-xl border border-slate-300 px-3"
						>
							{realLocations.map((item) => (
								<option key={item.location_id} value={item.location_id}>
									{item.display_name}
								</option>
							))}
						</select>
					</label>
					<label className="text-sm font-semibold">
						Measured at (UTC)
						<input
							type="datetime-local"
							required
							value={measuredAt}
							onChange={(event) => setMeasuredAt(event.target.value)}
							className="mt-2 block min-h-11 w-full rounded-xl border border-slate-300 px-3"
						/>
					</label>
					<label className="text-sm font-semibold">
						Queue length
						<input
							type="number"
							min="0"
							step="1"
							value={queue}
							onChange={(event) => setQueue(event.target.value)}
							placeholder="Not measured"
							className="mt-2 block min-h-11 w-full rounded-xl border border-slate-300 px-3"
						/>
					</label>
					<label className="text-sm font-semibold">
						Operational counters
						<input
							type="number"
							min="0"
							step="1"
							value={operational}
							onChange={(event) => setOperational(event.target.value)}
							placeholder="Not measured"
							className="mt-2 block min-h-11 w-full rounded-xl border border-slate-300 px-3"
						/>
					</label>
					<label className="text-sm font-semibold">
						Busy counters
						<input
							type="number"
							min="0"
							step="1"
							value={busy}
							onChange={(event) => setBusy(event.target.value)}
							placeholder="Not measured"
							className="mt-2 block min-h-11 w-full rounded-xl border border-slate-300 px-3"
						/>
					</label>
					<label className="text-sm font-semibold">
						Measurement method
						<select
							value={method}
							onChange={(event) =>
								setMethod(event.target.value as typeof method)
							}
							className="mt-2 block min-h-11 w-full rounded-xl border border-slate-300 px-3"
						>
							<option value="manual_count">Manual count</option>
							<option value="system_counter">System counter</option>
						</select>
					</label>
					<label className="text-sm font-semibold sm:col-span-2">
						Anonymous provenance UUID
						<input
							value={provenance}
							onChange={(event) => setProvenance(event.target.value)}
							required
							autoComplete="off"
							placeholder="UUID4 for the measurement source record"
							className="mt-2 block min-h-11 w-full rounded-xl border border-slate-300 px-3"
						/>
					</label>
					<label className="flex items-start gap-3 text-sm sm:col-span-2">
						<input
							type="checkbox"
							checked={confirmed}
							onChange={(event) => setConfirmed(event.target.checked)}
							className="mt-1"
						/>
						<span>
							I confirm this is an actual aggregate count at the stated UTC time
							for this real location. No personal information is included.
						</span>
					</label>
					{error && (
						<p role="alert" className="text-sm text-red-800 sm:col-span-2">
							{error}
						</p>
					)}
					{mutation.isError && (
						<p role="alert" className="text-sm text-red-800 sm:col-span-2">
							Submission failed: {failureMessage(mutation.error)}
						</p>
					)}
					{mutation.isSuccess && (
						<p role="status" className="text-sm text-emerald-800 sm:col-span-2">
							Measurement saved. Anonymous observation ID:{" "}
							{mutation.data.observation_id}
						</p>
					)}
					<div className="sm:col-span-2">
						<Button type="submit" disabled={mutation.isPending || !confirmed}>
							{mutation.isPending ? "Saving…" : "Submit confirmed measurement"}
						</Button>
					</div>
				</form>
			)}
		</Card>
	);
}
