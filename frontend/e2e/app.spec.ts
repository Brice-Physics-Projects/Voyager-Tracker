import { expect, test } from "@playwright/test";

test("renders the key spacecraft route in a narrow viewport", async ({
  page,
}) => {
  await page.setViewportSize({ width: 390, height: 844 });
  await page.goto("/");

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
