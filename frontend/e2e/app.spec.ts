import { expect, test } from "@playwright/test";

test("renders the key spacecraft route in a narrow viewport", async ({
  page,
}) => {
  await page.setViewportSize({ width: 390, height: 844 });
  await page.goto("/tracker");

  await expect(
    page.getByRole("heading", { name: "Voyager Tracker" }),
  ).toBeVisible();
  await expect(page.getByText("Voyager 1").first()).toBeVisible();
  await expect(page.getByText("Voyager 2").first()).toBeVisible();
  await expect(page.getByRole("button", { name: "Combined summary" })).toBeVisible();
  await expect(page.getByRole("button", { name: "Detailed views" })).toBeVisible();

  await page.keyboard.press("Tab");
  await expect(page.getByRole("link", { name: "Skip to main content" })).toBeFocused();
});

test("navigates from the introduction to the tracker", async ({ page }) => {
  await page.goto("/");

  await expect(
    page.getByRole("heading", { name: "Explore the Voyager spacecraft" }),
  ).toBeVisible();
  await page.getByRole("link", { name: "Open the Voyager Tracker" }).click();
  await expect(page).toHaveURL(/\/tracker$/);
  await expect(
    page.getByRole("heading", { name: "Voyager Tracker" }),
  ).toBeVisible();
});

test("renders the tracker without horizontal overflow", async ({ page }) => {
  for (const viewport of [
    { width: 390, height: 844 },
    { width: 768, height: 1024 },
    { width: 1280, height: 800 },
  ]) {
    await page.setViewportSize(viewport);
    await page.goto("/tracker");

    const dimensions = await page.evaluate(() => ({
      scrollWidth: document.documentElement.scrollWidth,
      clientWidth: document.documentElement.clientWidth,
    }));

    expect(dimensions.scrollWidth).toBeLessThanOrEqual(dimensions.clientWidth);
  }
});
