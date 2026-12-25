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
    page.getByRole("heading", {
      name: "Humanity's Journey Into Interstellar Space",
    }),
  ).toBeVisible();
  await page.getByRole("link", { name: "Launch Tracker" }).first().click();
  await expect(page).toHaveURL(/\/tracker$/);
  await expect(
    page.getByRole("heading", { name: "Voyager Tracker" }),
  ).toBeVisible();
});

test("renders mission content and NASA images without requiring the backend", async ({
  page,
}) => {
  const backendRequests: string[] = [];
  page.on("request", (request) => {
    if (request.url().startsWith("http://localhost:8000/")) {
      backendRequests.push(request.url());
    }
  });
  await page.route("http://localhost:8000/**", (route) => route.abort());
  await page.goto("/");

  await expect(
    page.getByRole("heading", { name: "A grand tour, then the unknown" }),
  ).toBeVisible();
  await expect(
    page.getByRole("heading", { name: "Two spacecraft. Two legacies." }),
  ).toBeVisible();
  await expect(
    page.getByRole("heading", {
      name: "From calculated positions to historic encounters",
    }),
  ).toBeVisible();
  await expect(page.locator('.mission-page a[href="/tracker"]')).toHaveCount(5);
  const missionImages = page.locator(".mission-page img");
  await expect(missionImages).toHaveCount(3);
  await expect(
    page.getByRole("img", { name: /Artist's concept of a Voyager spacecraft/ }),
  ).toBeVisible();
  await expect(
    page.getByRole("img", { name: /Voyager 1 launching/ }),
  ).toHaveAttribute("alt", /September 5, 1977/);
  await expect(
    page.getByRole("img", { name: /Voyager 2 launching/ }),
  ).toHaveAttribute("alt", /August 20, 1977/);
  await expect(
    page.getByText("Artist's concept, not a photograph. NASA/JPL-Caltech."),
  ).toBeVisible();
  await expect(page.getByText("NASA/KSC", { exact: true })).toBeVisible();
  await expect(
    page.getByText("NASA/JPL-Caltech", { exact: true }).first(),
  ).toBeVisible();

  for (const image of await missionImages.all()) {
    await image.scrollIntoViewIfNeeded();
    await expect
      .poll(() =>
        image.evaluate((element) => (element as HTMLImageElement).naturalWidth),
      )
      .toBeGreaterThan(0);
  }
  expect(backendRequests).toEqual([]);

  await page.keyboard.press("Tab");
  await expect(
    page.getByRole("link", { name: "Skip to main content" }),
  ).toBeFocused();
  for (let tab = 0; tab < 4; tab += 1) {
    await page.keyboard.press("Tab");
  }
  await expect(
    page.getByRole("link", { name: "Launch Tracker" }).first(),
  ).toBeFocused();
});

test("renders routes without horizontal overflow and captures Phase 06 screenshots", async ({
  page,
}) => {
  const viewports = [
    { name: "mobile", width: 375, height: 812 },
    { name: "tablet", width: 768, height: 1024 },
    { name: "desktop", width: 1440, height: 900 },
  ];

  for (const viewport of viewports) {
    await page.setViewportSize(viewport);

    await page.goto("/");
    for (const image of await page.locator(".mission-page img").all()) {
      await image.scrollIntoViewIfNeeded();
      await expect
        .poll(() =>
          image.evaluate(
            (element) => (element as HTMLImageElement).naturalWidth,
          ),
        )
        .toBeGreaterThan(0);
    }
    await page.evaluate(() => window.scrollTo(0, 0));
    await page.screenshot({
      path: `test-results/phase-06/landing-${viewport.name}.png`,
      fullPage: true,
    });

    const landingDimensions = await page.evaluate(() => ({
      scrollWidth: document.documentElement.scrollWidth,
      clientWidth: document.documentElement.clientWidth,
      layoutShift: performance
        .getEntriesByType("layout-shift")
        .reduce((total, entry) => {
          const shift = entry as PerformanceEntry & {
            hadRecentInput: boolean;
            value: number;
          };
          return total + (shift.hadRecentInput ? 0 : shift.value);
        }, 0),
    }));

    expect(landingDimensions.scrollWidth).toBeLessThanOrEqual(
      landingDimensions.clientWidth,
    );
    expect(landingDimensions.layoutShift).toBeLessThan(0.1);

    await page.goto("/tracker");
    await page.screenshot({
      path: `test-results/phase-06/tracker-${viewport.name}.png`,
      fullPage: true,
    });

    const dimensions = await page.evaluate(() => ({
      scrollWidth: document.documentElement.scrollWidth,
      clientWidth: document.documentElement.clientWidth,
      layoutShift: performance
        .getEntriesByType("layout-shift")
        .reduce((total, entry) => {
          const shift = entry as PerformanceEntry & {
            hadRecentInput: boolean;
            value: number;
          };
          return total + (shift.hadRecentInput ? 0 : shift.value);
        }, 0),
    }));

    expect(dimensions.scrollWidth).toBeLessThanOrEqual(dimensions.clientWidth);
    expect(dimensions.layoutShift).toBeLessThan(0.1);
  }
});

test("respects reduced motion without hiding landing content", async ({
  page,
}) => {
  await page.emulateMedia({ reducedMotion: "reduce" });
  await page.goto("/");

  await expect(
    page.getByRole("heading", {
      name: "Humanity's Journey Into Interstellar Space",
    }),
  ).toBeVisible();
  await expect(
    page.getByRole("heading", { name: "Two spacecraft. Two legacies." }),
  ).toBeVisible();

  const animationName = await page
    .locator(".hero-starfield")
    .evaluate((element) => getComputedStyle(element, "::before").animationName);
  expect(animationName).toBe("none");
});

test("renders mission content when JavaScript is unavailable", async ({
  browser,
}) => {
  const context = await browser.newContext({
    javaScriptEnabled: false,
    viewport: { width: 390, height: 844 },
  });
  const page = await context.newPage();

  try {
    await page.goto("/");
    await expect(
      page.getByRole("heading", {
        name: "Humanity's Journey Into Interstellar Space",
      }),
    ).toBeVisible();
    await expect(
      page.getByRole("heading", { name: "Two spacecraft. Two legacies." }),
    ).toBeVisible();
    await expect(
      page.getByRole("link", { name: "Launch Tracker" }).first(),
    ).toBeVisible();
  } finally {
    await context.close();
  }
});
