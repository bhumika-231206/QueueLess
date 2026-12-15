import { mkdirSync } from "node:fs";
import path from "node:path";
import { expect, test } from "@playwright/test";

test("authorized local rich synthetic analytics remains private", async ({
	page,
}) => {
	const token = process.env.QUEUELESS_E2E_OPERATOR_TOKEN;
	if (!token) throw new Error("Missing test-only operator token");
	await page.goto("/operator");
	await page.getByLabel("Operator token").fill(token);
	await page.getByRole("button", { name: "Continue securely" }).click();
	await expect(
		page.getByRole("heading", { name: "Historical view" }),
	).toBeVisible();
	await page.getByLabel("Location").selectOption("demo_history_canteen");
	await page.getByLabel("Start (UTC)").fill("2026-01-15T08:00");
	await page.getByLabel("End, excluded (UTC)").fill("2026-01-15T14:00");
	await page.getByLabel("Bucket size").selectOption("30");
	await expect(page.getByText("Synthetic demo only")).toBeVisible();
	await expect(
		page.getByText("Measurements").first().locator(".."),
	).toContainText("20");
	await expect(
		page.getByRole("img", { name: /Observed queue length chart/ }),
	).toBeVisible();
	const screenshots = path.resolve("../artifacts/frontend/screenshots");
	mkdirSync(screenshots, { recursive: true });
	await page.screenshot({
		path: path.join(screenshots, "operator-rich-synthetic-analytics.png"),
		fullPage: true,
	});
	await page.getByRole("button", { name: "Exit operator workspace" }).click();
	await expect(page.getByLabel("Operator token")).toBeEmpty();
	await expect(
		page.getByRole("heading", { name: "Observed queue history" }),
	).toHaveCount(0);
});
