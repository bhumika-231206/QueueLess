import type { Location, Prediction, QueueStatus } from "../src/api/contracts";

export const demoLocation: Location = {
	location_id: "demo_canteen",
	display_name: "Fictional Campus Canteen (Synthetic Demo)",
	timezone_label: "UTC",
	configured_counters: 3,
	is_active: true,
	location_kind: "synthetic_demo",
	created_at: "2026-01-15T11:00:00Z",
};

export const operationalLocation: Location = {
	location_id: "campus_hall",
	display_name: "Campus Hall Test Fixture",
	timezone_label: "UTC",
	configured_counters: 2,
	is_active: true,
	location_kind: "operational",
	created_at: "2026-01-15T11:00:00Z",
};

export const demoStatus: QueueStatus = {
	location_id: demoLocation.location_id,
	location_kind: "synthetic_demo",
	checked_at: "2026-12-15T00:00:00Z",
	measurement_age_seconds: 28_000_000,
	freshness_status: "synthetic_demo",
	missing_measurements: [],
	latest: {
		observation_id: "b222c913-1b46-4b61-8bf6-95ee58c85fa2",
		location_id: demoLocation.location_id,
		measured_at: "2026-01-15T12:03:00Z",
		ingested_at: "2026-01-15T12:04:00Z",
		queue_length: 4,
		operational_counters: 3,
		busy_counters: 3,
		source_type: "synthetic",
		provenance_ref: "f6b2a198-52f4-4e63-8572-6a45c3f22ac1",
		measurement_method: "synthetic_demo",
		measurement_status: "complete",
	},
};

export const staleStatus: QueueStatus = {
	location_id: operationalLocation.location_id,
	location_kind: "operational",
	checked_at: "2026-01-15T13:00:00Z",
	measurement_age_seconds: 3600,
	freshness_status: "stale",
	missing_measurements: ["busy_counters"],
	latest: {
		observation_id: "c222c913-1b46-4b61-8bf6-95ee58c85fa2",
		location_id: operationalLocation.location_id,
		measured_at: "2026-01-15T12:00:00Z",
		ingested_at: "2026-01-15T12:01:00Z",
		queue_length: 2,
		operational_counters: 2,
		busy_counters: null,
		source_type: "real",
		provenance_ref: "e6b2a198-52f4-4e63-8572-6a45c3f22ac1",
		measurement_method: "manual_count",
		measurement_status: "partial",
	},
};

export const predictionFixture: Prediction = {
	prediction_available: true,
	target: "restricted_wait_minutes_15",
	unrestricted_wait_minutes: null,
	standalone_xgboost: {
		model_id: "standalone_xgboost",
		artifact_sha256: "a".repeat(64),
		restricted_wait_minutes_15: 6.5,
	},
	interval: {
		point_model_id: "separate_interval_point",
		artifact_sha256: "b".repeat(64),
		point_restricted_wait_minutes_15: 4.8,
		lower_minutes: 3.2,
		upper_minutes: 6.4,
		nominal_coverage: 0.9,
	},
	service_probabilities: {
		model_id: "coherent_survival",
		artifact_sha256: "c".repeat(64),
		service_within_5: 0.5,
		service_within_15: 0.8,
		service_within_30: 0.9,
	},
	probability_availability: { status: "available", reason: null },
	standalone_probability_consistency: { status: "compatible", reason: null },
	interval_probability_consistency: { status: "compatible", reason: null },
	feature_version: "arrival_ml_v1",
	missing_measurements: [],
	limitations: ["Synthetic research only", "No individual interval guarantee"],
	source_scope: "synthetic_research",
};
