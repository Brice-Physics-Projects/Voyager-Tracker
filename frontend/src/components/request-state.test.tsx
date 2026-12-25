// @vitest-environment jsdom

import { render, screen } from "@testing-library/react";
import userEvent from "@testing-library/user-event";
import { describe, expect, it, vi } from "vitest";

import { FailureState } from "./request-state";

describe("FailureState", () => {
  it("renders a controlled error and retry control", async () => {
    const retry = vi.fn();
    render(
      <FailureState
        failure={{
          status: "unavailable",
          title: "Backend unavailable",
          detail: "Try again later.",
        }}
        onRetry={retry}
      />,
    );

    expect(screen.getByRole("alert").textContent).toContain(
      "Backend unavailable",
    );
    await userEvent.click(screen.getByRole("button", { name: "Try again" }));
    expect(retry).toHaveBeenCalledOnce();
  });
});
