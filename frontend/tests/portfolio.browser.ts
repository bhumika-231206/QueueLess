import { expect, test } from "@playwright/test";

test("seven precomputed scenarios retain guarded outputs and research charts", async ({
	page,
}) => {
	const requests: string[] = [];
	page.on("request", (request) => requests.push(request.url()));
	await page.goto("./#/dashboard");
	await expect(
		page.getByRole("heading", { name: "Normal weekday" }),
	).toBeVisible();
	await expect(page.getByRole("progressbar")).toHaveCount(3);
	for (const family of [
		"Lunch rush",
		"Quiet afternoon",
		"Arrival burst",
		"Counter breakdown",
		"Understaffing",
		"Weekend",
	]) {
		await page.getByRole("button", { name: family }).click();
		await expect(page.getByRole("heading", { name: family })).toBeVisible();
		await expect(page.getByText(/standalone_point_incompatible/)).toBeVisible();
		await expect(page.getByRole("progressbar")).toHaveCount(0);
	}
	await page.getByRole("link", { name: "Research", exact: true }).click();
	await expect(
		page.getByRole("heading", { name: /Know what the models can say/ }),
	).toBeVisible();
	expect(requests.some((url) => url.includes("/api/v1"))).toBe(false);
});

test("mobile navigation, refresh and operator isolation", async ({ page }) => {
	await page.setViewportSize({ width: 390, height: 844 });
	await page.goto("./");
	await expect(
		page.getByRole("heading", { name: /Know before you go/ }),
	).toBeVisible();
	await page.keyboard.press("Tab");
	await expect(
		page.getByRole("button", { name: "Skip to content" }),
	).toBeFocused();
	await page.keyboard.press("Enter");
	await expect(page.locator("#main-content")).toBeFocused();
	await page.getByRole("button", { name: "Open navigation" }).click();
	await page.getByRole("link", { name: "Explore scenarios" }).click();
	await expect(
		page.getByRole("heading", { name: "Normal weekday" }),
	).toBeVisible();
	await page.reload();
	await expect(
		page.getByRole("heading", { name: "Normal weekday" }),
	).toBeVisible();
	await page.goto("./#/operator");
	await expect(
		page.getByRole("heading", { name: "This page is unavailable." }),
	).toBeVisible();
	await expect(page.getByLabel("Operator token")).toHaveCount(0);
});
