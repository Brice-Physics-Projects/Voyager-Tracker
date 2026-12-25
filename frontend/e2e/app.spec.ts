import { expect, test } from "@playwright/test";

test("does not report unexpected browser or hydration errors", async ({
  page,
}) => {
  const runtimeErrors: string[] = [];

  page.on("pageerror", (error) => runtimeErrors.push(error.message));
  page.on("console", (message) => {
    if (message.type() === "error") runtimeErrors.push(message.text());
  });

  await page.goto("/");
  await page.waitForLoadState("networkidle");
  await page.goto("/tracker");
  await page.waitForLoadState("networkidle");

  const unexpectedErrors = runtimeErrors.filter(
    (message) =>
      !/net::ERR_|failed to fetch|status of 5\d\d|status of 4\d\d/i.test(
        message,
      ),
  );

  expect(unexpectedErrors).toEqual([]);
});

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
  await expect(
    page.getByRole("button", { name: "Combined summary" }),
  ).toBeVisible();
  await expect(
    page.getByRole("button", { name: "Detailed views" }),
  ).toBeVisible();

  await page.keyboard.press("Tab");
  await expect(
    page.getByRole("link", { name: "Skip to main content" }),
  ).toBeFocused();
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

test("renders both routes without horizontal overflow and captures screenshots", async ({
  page,
}) => {
  const viewports = [
    { name: "mobile", width: 390, height: 844 },
    { name: "tablet", width: 768, height: 1024 },
    { name: "desktop", width: 1280, height: 800 },
  ];

  for (const viewport of viewports) {
    await page.setViewportSize(viewport);

    await page.goto("/");
    await page.screenshot({
      path: `test-results/phase-02/landing-${viewport.name}.png`,
      fullPage: true,
    });

    const landingDimensions = await page.evaluate(() => ({
      scrollWidth: document.documentElement.scrollWidth,
      clientWidth: document.documentElement.clientWidth,
    }));

    expect(landingDimensions.scrollWidth).toBeLessThanOrEqual(
      landingDimensions.clientWidth,
    );

    await page.goto("/tracker");
    await page.screenshot({
      path: `test-results/phase-02/tracker-${viewport.name}.png`,
      fullPage: true,
    });

    const dimensions = await page.evaluate(() => ({
      scrollWidth: document.documentElement.scrollWidth,
      clientWidth: document.documentElement.clientWidth,
    }));

    expect(dimensions.scrollWidth).toBeLessThanOrEqual(dimensions.clientWidth);
  }
});
