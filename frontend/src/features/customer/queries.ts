import { useQuery } from "@tanstack/react-query";
import type { Location, QueueStatus } from "../../api/contracts";
import { ApiClientError } from "../../api/client";
import { api } from "../../api/instance";

export type StatusResult = {
	status: QueueStatus | null;
	error: unknown | null;
};

export async function loadStatusesBounded(
	locations: Location[],
	signal: AbortSignal,
	concurrency = 4,
): Promise<Record<string, StatusResult>> {
	const result: Record<string, StatusResult> = {};
	let next = 0;
	async function worker() {
		while (next < locations.length) {
			const location = locations[next++];
			if (!location) break;
			if (signal.aborted)
				throw new ApiClientError("request_cancelled", "Request cancelled");
			try {
				result[location.location_id] = {
					status: await api.getQueueStatus(location.location_id, { signal }),
					error: null,
				};
			} catch (error) {
				if (signal.aborted) throw error;
				result[location.location_id] = { status: null, error };
			}
		}
	}
	await Promise.all(
		Array.from({ length: Math.min(concurrency, locations.length) }, () =>
			worker(),
		),
	);
	return result;
}

export function useLocations() {
	return useQuery({
		queryKey: ["locations"],
		queryFn: ({ signal }) => api.getLocations({ signal }),
		staleTime: 5 * 60_000,
	});
}

export function useLocationStatuses(locations: Location[] | undefined) {
	return useQuery({
		queryKey: [
			"location-statuses",
			locations?.map((item) => item.location_id).join("|"),
		],
		queryFn: ({ signal }) => loadStatusesBounded(locations ?? [], signal),
		enabled: Boolean(locations?.length),
		staleTime: 30_000,
	});
}

export function useLocation(id: string | undefined) {
	return useQuery({
		queryKey: ["location", id],
		queryFn: ({ signal }) => api.getLocation(id ?? "", { signal }),
		enabled: Boolean(id),
		staleTime: 5 * 60_000,
	});
}

export function useQueueStatus(id: string | undefined) {
	return useQuery({
		queryKey: ["queue-status", id],
		queryFn: ({ signal }) => api.getQueueStatus(id ?? "", { signal }),
		enabled: Boolean(id),
		staleTime: 30_000,
	});
}
