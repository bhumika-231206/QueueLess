export function utcInput(date: Date): string {
	return date.toISOString().slice(0, 16);
}

export function parseUtcInput(value: string): string | null {
	if (!/^\d{4}-\d{2}-\d{2}T\d{2}:\d{2}$/.test(value)) return null;
	const instant = new Date(`${value}Z`);
	return !Number.isNaN(instant.getTime()) && utcInput(instant) === value
		? instant.toISOString()
		: null;
}

export function validatedRange(
	start: string,
	end: string,
	bucket: 15 | 30 | 60,
): { start: string; end: string } | null {
	const startUtc = parseUtcInput(start);
	const endUtc = parseUtcInput(end);
	if (!startUtc || !endUtc) return null;
	const lower = Date.parse(startUtc);
	const upper = Date.parse(endUtc);
	if (!Number.isFinite(lower) || !Number.isFinite(upper) || upper <= lower)
		return null;
	const span = upper - lower;
	if (
		span > 31 * 24 * 60 * 60 * 1000 ||
		Math.ceil(span / (bucket * 60_000)) > 1000
	)
		return null;
	return {
		start: new Date(lower).toISOString(),
		end: new Date(upper).toISOString(),
	};
}
