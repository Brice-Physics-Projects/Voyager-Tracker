// @vitest-environment jsdom

import { render, screen, waitFor } from "@testing-library/react";
import userEvent from "@testing-library/user-event";
import { beforeEach, describe, expect, it, vi } from "vitest";

vi.mock("@/lib/api", () => ({
  getImages: vi.fn(),
}));

import { getImages } from "@/lib/api";
import { ImageGallery } from "./image-gallery";

describe("ImageGallery", () => {
  beforeEach(() => {
    vi.mocked(getImages).mockReset();
  });

  it("renders missing metadata defensively and bounds pagination", async () => {
    vi.mocked(getImages).mockResolvedValue({
      spacecraft: "Voyager 1",
      source: "NASA Image and Video Library",
      page: 1,
      page_size: 12,
      total_hits: 13,
      items: [
        {
          nasa_id: "TEST-1",
          title: "Test asset",
          description: null,
          date_created: null,
          center: null,
          credit: null,
          source_url: "https://images.nasa.gov/details/TEST-1",
          image_url: "https://images.nasa.gov/test.jpg",
          thumbnail_url: null,
        },
      ],
    });

    render(<ImageGallery />);

    await waitFor(() => expect(screen.getByText("Test asset")).toBeTruthy());
    expect(screen.getByText("Description unavailable.")).toBeTruthy();
    expect(screen.getByText("Date unavailable")).toBeTruthy();
    expect(screen.getAllByText("Not provided")).toHaveLength(2);
    expect(screen.getByText("Thumbnail unavailable")).toBeTruthy();

    const previous = screen.getByRole("button", { name: "Previous" });
    expect((previous as HTMLButtonElement).disabled).toBe(true);
    await userEvent.click(screen.getByRole("button", { name: "Next" }));
  });
});
