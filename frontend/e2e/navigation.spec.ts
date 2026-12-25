import { expect, test } from "@playwright/test";

test("desktop navigation exposes active routes", async ({ page }) => {
  await page.setViewportSize({ width: 1280, height: 800 });
  await page.goto("/");

  const homeLink = page
    .getByRole("navigation", { name: "Primary navigation" })
    .getByRole("link", { name: "Home" });
  await expect(homeLink).toHaveAttribute("aria-current", "page");

  await page
    .getByRole("navigation", { name: "Primary navigation" })
    .getByRole("link", { name: "Live Tracker" })
    .click();
  await expect(page).toHaveURL(/\/tracker$/);
  await expect(
    page
      .getByRole("navigation", { name: "Primary navigation" })
      .getByRole("link", { name: "Live Tracker" }),
  ).toHaveAttribute("aria-current", "page");

  await page.goBack();
  await expect(page).toHaveURL(/\/$/);
  await page.goForward();
  await expect(page).toHaveURL(/\/tracker$/);
});

test("mobile navigation opens, closes with Escape and navigates", async ({
  page,
}) => {
  await page.setViewportSize({ width: 390, height: 844 });
  await page.goto("/");

  const openButton = page.locator(".mobile-menu-button");
  await openButton.click();
  await expect(openButton).toHaveAttribute("aria-expanded", "true");

  await page.keyboard.press("Escape");
  await expect(openButton).toBeFocused();
  await expect(openButton).toHaveAttribute("aria-expanded", "false");

  await openButton.click();
  await page
    .getByRole("navigation", { name: "Mobile navigation" })
    .getByRole("link", { name: "Live Tracker" })
    .click();

  await expect(page).toHaveURL(/\/tracker$/);
  await expect(
    page.getByRole("navigation", { name: "Mobile navigation" }),
  ).toHaveCount(0);
});

test("shared footer is visible on both routes", async ({ page }) => {
  for (const route of ["/", "/tracker"]) {
    await page.goto(route);
    await expect(
      page.getByRole("contentinfo").getByText("Voyager Tracker").first(),
    ).toBeVisible();
    await expect(page.getByText(/not an official NASA website/i)).toBeVisible();
  }
});
