import { mkdirSync } from "node:fs";
import path from "node:path";
import { expect, test } from "@playwright/test";

const screenshots = path.resolve("../artifacts/frontend/screenshots");
mkdirSync(screenshots, { recursive: true });

test("landing, discovery, demo detail and explicit synthetic prediction", async ({
	page,
}) => {
	await page.goto("/");
	await expect(
		page.getByRole("heading", { name: /Know before you go/ }),
	).toBeVisible();
	await page.screenshot({
		path: path.join(screenshots, "landing-desktop.png"),
		fullPage: true,
	});
	await page.getByRole("link", { name: /Explore locations/ }).click();
	await expect(
		page.getByText("Fictional Campus Canteen (Synthetic Demo)"),
	).toBeVisible();
	await expect(page.getByText("Synthetic demonstration").first()).toBeVisible();
	await page.screenshot({
		path: path.join(screenshots, "dashboard-desktop.png"),
		fullPage: true,
	});
	await page.locator('a[href="/locations/demo_canteen"]').click();
	await expect(page.getByText(/2026-01-15 12:03 UTC/).first()).toBeVisible();
	await expect(
		page.getByText(/Synthetic demo at its recorded time/),
	).toBeVisible();
	await page
		.getByRole("button", { name: /Estimate for measured state/ })
		.click();
	await expect(
		page.getByText(/Standalone XGBoost · restricted Y15/),
	).toBeVisible();
	await expect(
		page.getByText(/bounds do not apply to standalone XGBoost/),
	).toBeVisible();
	await expect(page.getByRole("progressbar")).toHaveCount(0);
	await expect(
		page.getByRole("status").filter({
			hasText:
				/Unavailable: the independently trained service probability model/,
		}),
	).toBeVisible();
	await page.screenshot({
		path: path.join(screenshots, "location-prediction-desktop.png"),
		fullPage: true,
	});
});

test("research page shows frozen results and limitations", async ({ page }) => {
	await page.goto("/research");
	await expect(
		page.getByRole("heading", { name: /Know what the models can say/ }),
	).toBeVisible();
	await expect(
		page.getByText(/Neither hybrid improved standalone XGBoost MAE/),
	).toBeVisible();
	await expect(
		page.getByText("docs/PHASE3D_EVIDENCE.json", { exact: true }),
	).toBeVisible();
	await expect(page.getByText(/ID test · 8,623 scoreable/)).toBeVisible();
	await expect(page.locator(".recharts-bar-rectangle").first()).toBeVisible();
	await page.screenshot({
		path: path.join(screenshots, "research-desktop.png"),
		fullPage: true,
	});
	await page.getByRole("button", { name: "Explore measured results" }).click();
	await expect(page.locator("#results")).toBeFocused();
	await expect(page.locator("#results")).toBeInViewport();
	await expect(page).toHaveURL("http://127.0.0.1:5175/research");
});

test("operator accesses authorized synthetic analytics then exits", async ({
	page,
}) => {
	const token = process.env.QUEUELESS_E2E_OPERATOR_TOKEN;
	if (!token) throw new Error("Missing ephemeral browser-test token");
	await page.goto("/operator");
	await page.getByLabel("Operator token").fill(token);
	await page.getByRole("button", { name: "Continue securely" }).click();
	await expect(
		page.getByRole("heading", { name: "Historical view" }),
	).toBeVisible();
	await page.getByLabel("Start (UTC)").fill("2026-01-15T12:00");
	await page.getByLabel("End, excluded (UTC)").fill("2026-01-15T13:00");
	await page.getByLabel("Bucket size").selectOption("15");
	await expect(page.getByText("Synthetic demo only")).toBeVisible();
	await expect(
		page.getByRole("heading", { name: "Peak observed periods" }),
	).toBeVisible();
	await expect(
		page.getByRole("heading", { name: /Mean observed queue length/ }),
	).toBeVisible();
	await page.screenshot({
		path: path.join(screenshots, "operator-synthetic-analytics.png"),
		fullPage: true,
	});
	await page.getByRole("button", { name: "Exit operator workspace" }).click();
	await expect(page.getByLabel("Operator token")).toBeEmpty();
	await expect(
		page.getByRole("heading", { name: "Observed queue history" }),
	).toHaveCount(0);
	await page.getByRole("link", { name: "Dashboard" }).click();
	await page.getByRole("link", { name: "Operator" }).click();
	await expect(page.getByLabel("Operator token")).toBeEmpty();
});

test("real-only ingestion uses a controlled browser fixture without writing the demo database", async ({
	page,
}) => {
	const token = process.env.QUEUELESS_E2E_OPERATOR_TOKEN;
	if (!token) throw new Error("Missing ephemeral browser-test token");
	const location = {
		location_id: "fixture_hall",
		display_name: "Controlled Real Location Fixture",
		timezone_label: "UTC",
		configured_counters: 2,
		is_active: true,
		location_kind: "operational",
		created_at: "2026-01-15T11:00:00Z",
	};
	let submitted = 0;
	await page.route("**/api/v1/locations", (route) =>
		route.fulfill({
			status: 200,
			contentType: "application/json",
			body: JSON.stringify([location]),
		}),
	);
	await page.route("**/api/v1/locations/fixture_hall/analytics?*", (route) => {
		const url = new URL(route.request().url());
		const start = url.searchParams.get("start");
		const end = url.searchParams.get("end");
		const bucketMinutes = Number(url.searchParams.get("bucket_minutes"));
		if (!start || !end) throw new Error("Missing analytics fixture window");
		const bucketCount =
			(Date.parse(end) - Date.parse(start)) / (bucketMinutes * 60_000);
		const empty = {
			location_id: "fixture_hall",
			source_type: "real",
			window_start: start,
			window_end: end,
			bucket_minutes: bucketMinutes,
			measurement_count: 0,
			occupied_bucket_count: 0,
			bucket_count: bucketCount,
			queue_length: { mean: null, median: null, maximum: null },
			operational_counters: { mean: null, median: null, maximum: null },
			busy_counters: { mean: null, median: null, maximum: null },
			mean_counter_utilization: null,
			utilization_measurement_count: 0,
			missing_measurement_counts: {
				queue_length: 0,
				operational_counters: 0,
				busy_counters: 0,
			},
			measurement_status_counts: {},
			method_counts: {},
			provenance_counts: {},
			buckets: [],
			peak_periods: [],
			time_weighted_queue_length: null,
			actual_wait_minutes: null,
			throughput: null,
			arrival_rate: null,
			statistics_weighting: "per_observation",
			generated_at: new Date().toISOString(),
		};
		return route.fulfill({
			status: 200,
			contentType: "application/json",
			body: JSON.stringify(empty),
		});
	});
	await page.route("**/api/v1/observations", (route) => {
		submitted += 1;
		const payload = route.request().postDataJSON();
		expect(route.request().headers().authorization).toBe(`Bearer ${token}`);
		expect(payload.location_id).toBe("fixture_hall");
		expect(payload.source_type).toBe("real");
		const response = {
			...payload,
			ingested_at: new Date().toISOString(),
			measurement_status: "complete",
		};
		return route.fulfill({
			status: 201,
			contentType: "application/json",
			body: JSON.stringify(response),
		});
	});
	await page.goto("/operator");
	await page.getByLabel("Operator token").fill(token);
	await page.getByRole("button", { name: "Continue securely" }).click();
	await expect(
		page.getByRole("heading", { name: "Record an aggregate measurement" }),
	).toBeVisible();
	await expect(page.locator("form select").first()).toContainText(
		"Controlled Real Location Fixture",
	);
	await page.getByLabel("Queue length").fill("2");
	await page.getByLabel("Operational counters").fill("2");
	await page.getByLabel("Busy counters").fill("1");
	await page
		.getByLabel("Anonymous provenance UUID")
		.fill("e6b2a198-52f4-4e63-8572-6a45c3f22ac1");
	await page.getByRole("checkbox").check();
	await page
		.getByRole("button", { name: "Submit confirmed measurement" })
		.click();
	await expect(page.getByText(/Measurement saved/)).toBeVisible();
	expect(submitted).toBe(1);
});

test("backend failure stays an error state", async ({ page }) => {
	await page.route("**/api/v1/locations", async (route) => {
		await route.fulfill({
			status: 503,
			contentType: "application/json",
			body: JSON.stringify({
				code: "database_unavailable",
				message: "Database unavailable",
				request_id: "browser-test",
			}),
		});
	});
	await page.goto("/dashboard");
	await expect(
		page.getByRole("heading", { name: "Locations unavailable" }),
	).toBeVisible();
	await expect(
		page.getByText("This service is temporarily unavailable."),
	).toBeVisible();
	await expect(
		page.getByText("Fictional Campus Canteen (Synthetic Demo)"),
	).toHaveCount(0);
});

test("mobile navigation and keyboard skip link remain usable", async ({
	page,
}) => {
	await page.setViewportSize({ width: 390, height: 844 });
	await page.goto("/");
	await page.screenshot({
		path: path.join(screenshots, "landing-mobile.png"),
		fullPage: true,
	});
	await page.keyboard.press("Tab");
	await expect(
		page.getByRole("link", { name: "Skip to content" }),
	).toBeFocused();
	await page.getByRole("button", { name: "Open navigation" }).click();
	await page.getByRole("link", { name: "Dashboard" }).click();
	await expect(
		page.getByRole("heading", { name: "See the queue, with context." }),
	).toBeVisible();
	await page.screenshot({
		path: path.join(screenshots, "dashboard-mobile.png"),
		fullPage: true,
	});
	await page.getByRole("button", { name: "Open navigation" }).click();
	await page.getByRole("link", { name: "Research" }).click();
	await expect(
		page.getByRole("heading", { name: /Know what the models can say/ }),
	).toBeVisible();
	await expect(page.locator(".recharts-bar-rectangle").first()).toBeVisible();
	await page.screenshot({
		path: path.join(screenshots, "research-mobile.png"),
		fullPage: true,
	});
	const overflow = await page.evaluate(
		() => document.documentElement.scrollWidth > window.innerWidth,
	);
	expect(overflow).toBe(false);
});
