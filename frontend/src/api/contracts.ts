// Runtime contracts mirrored from the versioned FastAPI transport schemas.

import { z } from "zod";

const utcTimestamp = z
	.string()
	.refine(
		(value) => /(?:Z|\+00:00)$/.test(value) && !Number.isNaN(Date.parse(value)),
		"Expected a timezone-aware UTC timestamp",
	);
const count = z.number().int().nonnegative();
const nullableCount = count.nullable();
const stats = z.strictObject({
	mean: z.number().nullable(),
	median: z.number().nullable(),
	maximum: nullableCount,
});

export const apiErrorSchema = z.strictObject({
	code: z.string(),
	message: z.string(),
	request_id: z.string(),
	details: z.record(z.string(), z.boolean()).nullable().optional(),
});
export const healthSchema = z.strictObject({ status: z.literal("alive") });
export const readinessSchema = z.strictObject({
	status: z.enum(["ready", "not_ready"]),
	model_available: z.boolean(),
	database_available: z.boolean(),
});
export const predictionRequestSchema = z
	.strictObject({
		arrival_time: utcTimestamp,
		queue_length_at_arrival: nullableCount.optional(),
		active_counters: nullableCount.optional(),
		busy_counters_at_arrival: nullableCount.optional(),
	})
	.superRefine((value, context) => {
		if (
			value.busy_counters_at_arrival != null &&
			(value.active_counters == null ||
				value.busy_counters_at_arrival > value.active_counters)
		) {
			context.addIssue({
				code: "custom",
				message: "Busy counters require sufficient known active counters",
				path: ["busy_counters_at_arrival"],
			});
		}
	});
export const batchPredictionRequestSchema = z.strictObject({
	items: z.array(predictionRequestSchema).min(1).max(1000),
});
const modelHash = z.string().regex(/^[a-f0-9]{64}$/);
const pointEstimate = z.strictObject({
	model_id: z.string(),
	artifact_sha256: modelHash,
	restricted_wait_minutes_15: z.number().min(0).max(15),
});
const intervalEstimate = z
	.strictObject({
		point_model_id: z.string(),
		artifact_sha256: modelHash,
		point_restricted_wait_minutes_15: z.number().min(0).max(15),
		lower_minutes: z.number().min(0).max(15),
		upper_minutes: z.number().min(0).max(15),
		nominal_coverage: z.literal(0.9),
	})
	.refine(
		(value) =>
			value.lower_minutes <= value.point_restricted_wait_minutes_15 &&
			value.point_restricted_wait_minutes_15 <= value.upper_minutes,
		"Interval must contain its associated point",
	);
const probabilities = z
	.strictObject({
		model_id: z.string(),
		artifact_sha256: modelHash,
		service_within_5: z.number().min(0).max(1),
		service_within_15: z.number().min(0).max(1),
		service_within_30: z.number().min(0).max(1),
	})
	.refine(
		(value) =>
			value.service_within_5 <= value.service_within_15 &&
			value.service_within_15 <= value.service_within_30,
		"Service probabilities must be ordered",
	);
export const predictionSchema = z
	.strictObject({
		prediction_available: z.literal(true),
		target: z.literal("restricted_wait_minutes_15"),
		unrestricted_wait_minutes: z.null(),
		standalone_xgboost: pointEstimate,
		interval: intervalEstimate,
		service_probabilities: probabilities.nullable(),
		probability_availability: z.strictObject({
			status: z.enum(["available", "withheld"]),
			reason: z
				.enum([
					"probability_output_unavailable",
					"invalid_probability_output",
					"nonmonotonic_probability_output",
					"standalone_point_incompatible",
				])
				.nullable(),
		}),
		standalone_probability_consistency: z.strictObject({
			status: z.enum(["compatible", "incompatible", "unavailable"]),
			reason: z.string().nullable(),
		}),
		interval_probability_consistency: z.strictObject({
			status: z.enum(["compatible", "incompatible", "unavailable"]),
			reason: z.string().nullable(),
		}),
		feature_version: z.string(),
		missing_measurements: z.array(z.string()),
		limitations: z.array(z.string()),
		source_scope: z.literal("synthetic_research"),
	})
	.superRefine((value, context) => {
		if (
			(value.probability_availability.status === "available") !==
			(value.service_probabilities !== null)
		) {
			context.addIssue({
				code: "custom",
				message: "Probability availability and values disagree",
				path: ["service_probabilities"],
			});
		}
		if (
			(value.probability_availability.status === "available") !==
			(value.probability_availability.reason === null)
		) {
			context.addIssue({
				code: "custom",
				message: "Probability availability reason is inconsistent",
				path: ["probability_availability"],
			});
		}
		if (value.service_probabilities) {
			const f5 = value.service_probabilities.service_within_5;
			const f15 = value.service_probabilities.service_within_15;
			const point = value.standalone_xgboost.restricted_wait_minutes_15;
			if (
				point < 5 * (1 - f5) + 10 * (1 - f15) - 1e-9 ||
				point > 5 + 10 * (1 - f5) + 1e-9 ||
				value.standalone_probability_consistency.status !== "compatible"
			) {
				context.addIssue({
					code: "custom",
					message: "Available probabilities disagree with the standalone point",
					path: ["service_probabilities"],
				});
			}
		}
	});
export const batchPredictionSchema = z.strictObject({
	items: z.array(predictionSchema),
});
export const modelMetadataSchema = z.strictObject({
	model_available: z.boolean(),
	protocol_version: z.literal("phase3d-v1"),
	feature_version: z.string(),
	feature_sha256: modelHash,
	models: z.array(
		z.strictObject({
			model_id: z.string(),
			artifact_sha256: modelHash,
			role: z.enum([
				"restricted_point",
				"interval_point_and_bounds",
				"service_probabilities",
			]),
		}),
	),
	limitations: z.array(z.string()),
	evidence_scope: z.literal("synthetic_research"),
});
export const locationSchema = z.strictObject({
	location_id: z.string(),
	display_name: z.string(),
	timezone_label: z.string(),
	configured_counters: count,
	is_active: z.boolean(),
	location_kind: z.enum(["operational", "synthetic_demo"]),
	created_at: utcTimestamp,
});
export const locationsSchema = z.array(locationSchema);
export const aggregateObservationSchema = z.strictObject({
	observation_id: z.uuid(),
	location_id: z.string(),
	measured_at: utcTimestamp,
	ingested_at: utcTimestamp,
	queue_length: nullableCount,
	operational_counters: nullableCount,
	busy_counters: nullableCount,
	source_type: z.enum(["real", "synthetic"]),
	provenance_ref: z.uuid(),
	measurement_method: z.enum([
		"manual_count",
		"system_counter",
		"synthetic_demo",
	]),
	measurement_status: z.enum(["complete", "partial", "unavailable"]),
});
const uuid4 = z
	.string()
	.regex(
		/^[a-f0-9]{8}-[a-f0-9]{4}-4[a-f0-9]{3}-[89ab][a-f0-9]{3}-[a-f0-9]{12}$/,
	);
export const aggregateObservationRequestSchema = z
	.strictObject({
		observation_id: uuid4,
		location_id: z.string().regex(/^[a-z][a-z0-9_]{0,63}$/),
		measured_at: utcTimestamp,
		queue_length: nullableCount.optional(),
		operational_counters: nullableCount.optional(),
		busy_counters: nullableCount.optional(),
		source_type: z.literal("real"),
		provenance_ref: uuid4,
		measurement_method: z.enum(["manual_count", "system_counter"]),
	})
	.superRefine((value, context) => {
		if (
			value.busy_counters != null &&
			(value.operational_counters == null ||
				value.busy_counters > value.operational_counters)
		) {
			context.addIssue({
				code: "custom",
				message: "Busy counters require sufficient operational counters",
				path: ["busy_counters"],
			});
		}
	});
export const queueStatusSchema = z.strictObject({
	location_id: z.string(),
	location_kind: z.enum(["operational", "synthetic_demo"]),
	checked_at: utcTimestamp,
	latest: aggregateObservationSchema.nullable(),
	measurement_age_seconds: z.number().nonnegative().nullable(),
	freshness_status: z.enum([
		"fresh",
		"stale",
		"partial",
		"missing",
		"synthetic_demo",
		"clock_skew",
		"unavailable",
	]),
	missing_measurements: z.array(z.string()),
});
const analyticsBucket = z.strictObject({
	start: utcTimestamp,
	end: utcTimestamp,
	measurement_count: count,
	queue_measurement_count: count,
	queue_length: stats,
});
export const analyticsSchema = z.strictObject({
	location_id: z.string(),
	source_type: z.enum(["real", "synthetic"]),
	window_start: utcTimestamp,
	window_end: utcTimestamp,
	bucket_minutes: z.union([z.literal(15), z.literal(30), z.literal(60)]),
	measurement_count: count,
	occupied_bucket_count: count,
	bucket_count: count,
	queue_length: stats,
	operational_counters: stats,
	busy_counters: stats,
	mean_counter_utilization: z.number().min(0).max(1).nullable(),
	utilization_measurement_count: count,
	missing_measurement_counts: z.record(z.string(), count),
	measurement_status_counts: z.record(z.string(), count),
	method_counts: z.record(z.string(), count),
	provenance_counts: z.record(z.string(), count),
	buckets: z.array(analyticsBucket),
	peak_periods: z.array(analyticsBucket),
	time_weighted_queue_length: z.null(),
	actual_wait_minutes: z.null(),
	throughput: z.null(),
	arrival_rate: z.null(),
	statistics_weighting: z.literal("per_observation"),
	generated_at: utcTimestamp,
});

export type Health = z.infer<typeof healthSchema>;
export type Readiness = z.infer<typeof readinessSchema>;
export type PredictionRequest = z.infer<typeof predictionRequestSchema>;
export type Prediction = z.infer<typeof predictionSchema>;
export type QueueStatus = z.infer<typeof queueStatusSchema>;
export type Location = z.infer<typeof locationSchema>;
export type Analytics = z.infer<typeof analyticsSchema>;
export type AggregateObservationRequest = z.infer<
	typeof aggregateObservationRequestSchema
>;
