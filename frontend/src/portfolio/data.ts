/** Read-only static adapter. No API endpoint or model is available in this mode. */
import { z } from "zod";
import { predictionRequestSchema, predictionSchema } from "../api/contracts";
import { PORTFOLIO_FIXTURE_SHA256 } from "../../portfolio-fixture-identity";

export const scenarioFamilies = [
	"normal_weekday",
	"lunch_rush",
	"quiet_afternoon",
	"arrival_burst",
	"counter_breakdown",
	"understaffing",
	"weekend",
] as const;

const itemSchema = z.strictObject({
	scenario_family: z.enum(scenarioFamilies),
	scenario_configuration_fingerprint: z.string().regex(/^[0-9a-f]{64}$/),
	input_kind: z.literal("curated_fictional_arrival_state"),
	simulation_seed: z.null(),
	request: predictionRequestSchema,
	response: predictionSchema,
});

export const portfolioSchema = z
	.strictObject({
		schema_version: z.literal("portfolio_predictions_v1"),
		generator_version: z.literal("phase8b1_v1"),
		source_type: z.literal("synthetic_curated"),
		items: z.array(itemSchema).length(7),
	})
	.superRefine((value, context) => {
		const families = new Set(value.items.map((item) => item.scenario_family));
		if (families.size !== scenarioFamilies.length) {
			context.addIssue({
				code: "custom",
				message: "Every scenario family must occur once",
				path: ["items"],
			});
		}
		for (const item of value.items) {
			if (
				item.response.standalone_xgboost.model_id !==
					"phase3b_v1_standalone_xgboost" ||
				item.response.interval.point_model_id !==
					"phase3c_stage3_v1_interval_point" ||
				item.response.feature_version !== "arrival_ml_v1" ||
				item.response.limitations.length < 5
			) {
				context.addIssue({
					code: "custom",
					message: "Frozen model identity or limitation mismatch",
					path: ["items"],
				});
			}
		}
	});

export type PortfolioFixture = z.infer<typeof portfolioSchema>;
export type PortfolioItem = PortfolioFixture["items"][number];

export class PortfolioDataError extends Error {
	constructor(message: string) {
		super(message);
		this.name = "PortfolioDataError";
	}
}

export function parsePortfolioFixture(value: unknown): PortfolioFixture {
	const parsed = portfolioSchema.safeParse(value);
	if (!parsed.success) {
		throw new PortfolioDataError("The synthetic example file is incompatible.");
	}
	return parsed.data;
}

export async function sha256(bytes: ArrayBuffer): Promise<string> {
	const hash = await crypto.subtle.digest("SHA-256", bytes);
	return Array.from(new Uint8Array(hash), (value) =>
		value.toString(16).padStart(2, "0"),
	).join("");
}

export async function loadPortfolioFixture(
	fetchImpl: typeof fetch = fetch,
	hashImpl: (bytes: ArrayBuffer) => Promise<string> = sha256,
): Promise<PortfolioFixture> {
	let response: Response;
	try {
		response = await fetchImpl(
			`${import.meta.env.BASE_URL}portfolio_predictions_v1.json`,
			{ cache: "no-store" },
		);
	} catch {
		throw new PortfolioDataError("Synthetic examples are unavailable.");
	}
	if (!response.ok) {
		throw new PortfolioDataError("Synthetic examples are unavailable.");
	}
	try {
		const bytes = await response.arrayBuffer();
		if (bytes.byteLength > 64_000) throw new Error("oversized fixture");
		if ((await hashImpl(bytes)) !== PORTFOLIO_FIXTURE_SHA256) {
			throw new Error("checksum mismatch");
		}
		return parsePortfolioFixture(
			JSON.parse(new TextDecoder().decode(bytes)) as unknown,
		);
	} catch {
		throw new PortfolioDataError(
			"The synthetic example file failed integrity or schema validation.",
		);
	}
}
