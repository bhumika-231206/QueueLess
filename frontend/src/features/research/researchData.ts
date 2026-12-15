// Curated display values from frozen reports. Tests compare them with tracked evidence JSON.
export const research = {
	dataset: {
		observations: 97_238,
		runs: 700,
		configurations: 35,
		scenarios: 7,
		train: 55_639,
		validation: 9_112,
		id: 9_099,
		ood: 23_388,
	},
	validation: [
		{ name: "Queue-state mean", family: "Historical baseline", mae: 0.6638 },
		{ name: "Workload", family: "Mathematical heuristic", mae: 0.7479 },
		{ name: "Random forest", family: "Standalone ML", mae: 0.4858 },
		{ name: "XGBoost", family: "Standalone ML · preselected", mae: 0.4892 },
	],
	mmcValidation: { mae: 4.4186, predictionCoverage: 0.9383 },
	hybrids: [
		{
			name: "Workload + residual XGBoost",
			validationMae: 0.4928,
			rawClipping: 0.2884,
		},
		{
			name: "Queue-state + residual XGBoost",
			validationMae: 0.4917,
			rawClipping: 0.245,
		},
	],
	xgbRawClipping: 0.3254,
	final: [
		{ name: "Queue-state mean", id: 0.6266, ood: 1.0457 },
		{ name: "Workload", id: 0.7415, ood: 0.695 },
		{ name: "Random forest", id: 0.4972, ood: 0.5547 },
		{ name: "XGBoost · preselected", id: 0.5089, ood: 0.5605 },
	],
	scoreable: { id: 8_623, ood: 22_181 },
	primaryComparison: {
		idDifference: -0.1177,
		idCi: [-0.129, -0.1064],
		oodDifference: -0.4853,
		oodCi: [-0.6512, -0.334],
		threshold: -0.05,
	},
	interval: {
		nominal: 90,
		validation: 89.94,
		id: 89.63,
		ood: 87.84,
		idNonemptyShort: 78.93,
		idNonemptyLong: 79.06,
		oodNonemptyShort: 71.24,
		oodNonemptyLong: 85.92,
	},
	ordering: [
		{ split: "Validation", arrivals: 9_112, independent: 3_256, coherent: 0 },
		{ split: "ID test", arrivals: 9_099, independent: 3_330, coherent: 0 },
		{ split: "OOD test", arrivals: 23_388, independent: 3_741, coherent: 0 },
	],
	brier: [
		{ split: "ID", horizon: 5, independent: 0.023777, coherent: 0.023777 },
		{ split: "ID", horizon: 15, independent: 0.017637, coherent: 0.017699 },
		{ split: "ID", horizon: 30, independent: 0.025665, coherent: 0.025365 },
		{ split: "OOD", horizon: 5, independent: 0.028739, coherent: 0.028739 },
		{ split: "OOD", horizon: 15, independent: 0.026392, coherent: 0.026068 },
		{ split: "OOD", horizon: 30, independent: 0.033962, coherent: 0.033432 },
	],
	protocolSha256:
		"8486aced37f4eb2ce18497f32871e29f3b8b0b8951d4493b1a1e1c5ae1547ff9",
	datasetDigest:
		"7dfa8cb9631e33303ddaa34c771a9b02540038e6d8d087ed7bd90977d9232e27",
} as const;

export const sources = [
	{ title: "Mathematical baselines", path: "docs/PHASE3A_REPORT.md" },
	{ title: "Standalone ML and selection", path: "docs/PHASE3B_REPORT.md" },
	{ title: "Residual, intervals, survival", path: "docs/PHASE3C_REPORT.md" },
	{ title: "Protected final evaluation", path: "docs/PHASE3D_REPORT.md" },
	{ title: "Frozen final evidence", path: "docs/PHASE3D_EVIDENCE.json" },
	{ title: "Model card", path: "docs/MODEL_CARD.md" },
	{ title: "Dataset card", path: "docs/DATASET_CARD.md" },
	{ title: "Backend verification", path: "docs/BACKEND_REPORT.md" },
] as const;
