// @vitest-environment jsdom

import { render, screen } from "@testing-library/react";
import userEvent from "@testing-library/user-event";
import { describe, expect, it, vi } from "vitest";

import { isActiveRoute, navigationItems } from "@/config/navigation";

vi.mock("next/navigation", () => ({
  usePathname: () => "/tracker",
}));

import { Navbar } from "./navbar";

describe("Navbar", () => {
  it("defines only implemented routes and marks the tracker active", () => {
    expect(navigationItems.map((item) => item.href)).toEqual(["/", "/tracker"]);
    expect(isActiveRoute("/", "/")).toBe(true);
    expect(isActiveRoute("/tracker", "/tracker")).toBe(true);
    expect(isActiveRoute("/tracker", "/")).toBe(false);
  });

  it("opens and closes the mobile menu and restores button focus on Escape", async () => {
    render(<Navbar />);

    const navigation = document.getElementById("mobile-navigation");
    expect(navigation?.hasAttribute("hidden")).toBe(true);

    const button = screen.getByRole("button", {
      name: "Open navigation menu",
    });
    await userEvent.click(button);
    expect(navigation?.hasAttribute("hidden")).toBe(false);

    expect(
      screen
        .getByRole("button", { name: "Close navigation menu" })
        .getAttribute("aria-expanded"),
    ).toBe("true");

    await userEvent.keyboard("{Escape}");
    expect(document.activeElement).toBe(
      screen.getByRole("button", { name: "Open navigation menu" }),
    );
    expect(navigation?.hasAttribute("hidden")).toBe(true);
  });
});
