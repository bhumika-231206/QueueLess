// Local production-build acceptance checks; screenshots stay in ignored staging.

import { mkdirSync, readFileSync } from "node:fs";
import path from "node:path";
import { expect, test } from "@playwright/test";
import { parsePortfolioFixture } from "../src/portfolio/data";

const fixture = parsePortfolioFixture(
	JSON.parse(
		readFileSync(
			path.resolve(
				"../artifacts/portfolio/phase8b1/portfolio_predictions_v1.json",
			),
			"utf8",
		),
	) as unknown,
);
const screenshots = path.resolve("../artifacts/portfolio/screenshots");
mkdirSync(screenshots, { recursive: true });

const labels: Record<string, string> = {
	normal_weekday: "Normal weekday",
	lunch_rush: "Lunch rush",
	quiet_afternoon: "Quiet afternoon",
	arrival_burst: "Arrival burst",
	counter_breakdown: "Counter breakdown",
	understaffing: "Understaffing",
	weekend: "Weekend",
};

test("production assets, fixture values, guard, research and links", async ({
	page,
}) => {
	const requests: string[] = [];
	page.on("request", (request) => requests.push(request.url()));
	await page.goto("./");
	await expect(
		page.getByRole("heading", { name: /Know before you go/ }),
	).toBeVisible();
	await page.screenshot({
		path: path.join(screenshots, "landing.png"),
		fullPage: true,
	});
	await expect(
		page.getByRole("link", { name: "Full project" }).first(),
	).toHaveAttribute("href", "https://github.com/bhumika-231206/QueueLess");
	await expect(
		page.getByRole("link", { name: "Research documentation" }).first(),
	).toHaveAttribute(
		"href",
		"https://github.com/bhumika-231206/QueueLess/blob/main/docs/PHASE3D_REPORT.md",
	);
	await expect(
		page.getByRole("link", { name: "Local Docker instructions" }).first(),
	).toHaveAttribute(
		"href",
		"https://github.com/bhumika-231206/QueueLess/blob/main/docs/DEMO_GUIDE.md",
	);
	await page.getByRole("link", { name: /Explore seven scenarios/ }).click();
	await expect(
		page.getByRole("heading", { name: "Normal weekday" }),
	).toBeVisible();
	await page.screenshot({
		path: path.join(screenshots, "scenario-explorer.png"),
		fullPage: true,
	});
	let available = 0;
	let withheld = 0;
	for (const item of fixture.items) {
		await page
			.getByRole("button", { name: labels[item.scenario_family] })
			.click();
		await expect(
			page.getByRole("heading", { name: labels[item.scenario_family] }),
		).toBeVisible();
		const point = page
			.getByRole("heading", { name: "Restricted Y15 prediction" })
			.locator("..");
		await expect(point).toContainText(
			item.response.standalone_xgboost.restricted_wait_minutes_15.toFixed(2),
		);
		const interval = page
			.getByRole("heading", { name: "Separate interval model" })
			.locator("..");
		await expect(interval).toContainText(
			item.response.interval.point_restricted_wait_minutes_15.toFixed(2),
		);
		await expect(interval).toContainText(
			item.response.interval.lower_minutes.toFixed(2),
		);
		await expect(interval).toContainText(
			item.response.interval.upper_minutes.toFixed(2),
		);
		await expect(
			page.getByText(item.request.arrival_time, { exact: false }),
		).toBeVisible();
		for (const [label, value] of [
			["Queue length", item.request.queue_length_at_arrival],
			["Operational counters", item.request.active_counters],
			["Busy counters", item.request.busy_counters_at_arrival],
		] as const) {
			await expect(
				page.getByText(label, { exact: true }).locator(".."),
			).toContainText(String(value));
		}
		await expect(point).toContainText(
			item.response.standalone_xgboost.model_id,
		);
		await expect(interval).toContainText(item.response.interval.point_model_id);
		if (item.response.service_probabilities) {
			available += 1;
			await expect(page.getByRole("progressbar")).toHaveCount(3);
			for (const [label, value] of [
				[
					"Within 5 minutes",
					item.response.service_probabilities.service_within_5,
				],
				[
					"Within 15 minutes",
					item.response.service_probabilities.service_within_15,
				],
				[
					"Within 30 minutes",
					item.response.service_probabilities.service_within_30,
				],
			] as const) {
				await expect(
					page.getByRole("progressbar", { name: label }),
				).toHaveAttribute("aria-valuenow", String(value * 100));
				await expect(
					page.getByText(label, { exact: true }).locator(".."),
				).toContainText(`${(value * 100).toFixed(1)}%`);
			}
			await page
				.getByRole("heading", { name: "Service-start probabilities" })
				.locator("..")
				.screenshot({
					path: path.join(screenshots, "probabilities-available.png"),
				});
		} else {
			withheld += 1;
			await expect(page.getByRole("progressbar")).toHaveCount(0);
			await expect(
				page.getByText(/standalone_point_incompatible/),
			).toBeVisible();
			if (withheld === 1)
				await page
					.getByRole("heading", { name: "Service-start probabilities" })
					.locator("..")
					.screenshot({
						path: path.join(screenshots, "probabilities-withheld.png"),
					});
		}
	}
	expect([available, withheld]).toEqual([1, 6]);
	await page.getByRole("link", { name: "Research", exact: true }).click();
	await expect(
		page.getByRole("img", { name: /Validation MAE chart/ }),
	).toBeVisible();
	await expect(
		page.getByRole("link", { name: "Explore fictional scenarios" }),
	).toBeVisible();
	await expect(
		page.getByText(
			/This static portfolio contains only precomputed fictional examples/,
		),
	).toBeVisible();
	await expect(
		page.getByText(/customer-level.*guarantee/i).first(),
	).toBeVisible();
	await page.screenshot({
		path: path.join(screenshots, "research.png"),
		fullPage: true,
	});
	await page.goBack();
	await expect(
		page.getByRole("heading", { name: "Normal weekday" }),
	).toBeVisible();
	await page.goForward();
	await expect(
		page.getByRole("img", { name: /Validation MAE chart/ }),
	).toBeVisible();
	await page.reload();
	await expect(
		page.getByRole("img", { name: /Validation MAE chart/ }),
	).toBeVisible();
	await page.goto("./#/unknown");
	await expect(
		page.getByRole("heading", { name: "This page is unavailable." }),
	).toBeVisible();
	expect(
		requests.every((url) =>
			url.startsWith(test.info().project.use.baseURL ?? ""),
		),
	).toBe(true);
	expect(requests.some((url) => url.includes("/api/v1"))).toBe(false);
});

test("desktop, tablet and mobile have keyboard focus and no horizontal overflow", async ({
	page,
}) => {
	for (const size of [
		{ width: 1440, height: 900 },
		{ width: 768, height: 1024 },
		{ width: 390, height: 844 },
	]) {
		await page.setViewportSize(size);
		await page.goto("./");
		await expect(
			page.getByRole("heading", { name: /Know before you go/ }),
		).toBeVisible();
		const overflow = await page.evaluate(
			() => document.documentElement.scrollWidth > window.innerWidth,
		);
		expect(overflow, `horizontal overflow at ${size.width}px`).toBe(false);
		if (size.width === 390) {
			await page.screenshot({
				path: path.join(screenshots, "mobile.png"),
				fullPage: true,
			});
		}
		await page.keyboard.press("Tab");
		await expect(
			page.getByRole("button", { name: "Skip to content" }),
		).toBeFocused();
		const outline = await page
			.getByRole("button", { name: "Skip to content" })
			.evaluate((node) => getComputedStyle(node).outlineStyle);
		expect(outline).not.toBe("none");
		await page.goto("./#/research");
		await expect(
			page.getByRole("img", { name: /Validation MAE chart/ }),
		).toBeVisible();
		expect(
			await page.evaluate(
				() => document.documentElement.scrollWidth > window.innerWidth,
			),
			`research horizontal overflow at ${size.width}px`,
		).toBe(false);
	}
});

test("research results control scrolls without changing the static hash route", async ({
	page,
}) => {
	await page.goto("./#/research");
	const control = page.getByRole("button", {
		name: "Explore measured results",
	});
	await control.click();
	await expect(page.locator("#results")).toBeFocused();
	await expect(page.locator("#results")).toBeInViewport();
	await expect(page).toHaveURL(`${test.info().project.use.baseURL}#/research`);
	await page.emulateMedia({ reducedMotion: "reduce" });
	await control.focus();
	await page.keyboard.press("Enter");
	await expect(page.locator("#results")).toBeFocused();
	await expect(page.locator("#results")).toBeInViewport();
});
