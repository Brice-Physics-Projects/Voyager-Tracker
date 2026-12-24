import { describe, expect, it } from "vitest";

import type { MissionMilestone } from "@/types/api";
import { chronologicalMilestones } from "./timeline";

describe("chronologicalMilestones", () => {
  it("sorts dates chronologically without mutating input", () => {
    const items: MissionMilestone[] = [
      {
        spacecraft: "Voyager 2",
        date: "2018-11-05",
        title: "Later",
        description: "Later event",
        source_url: "https://example.com/later",
      },
      {
        spacecraft: "Voyager 1",
        date: "1977-09-05",
        title: "Earlier",
        description: "Earlier event",
        source_url: "https://example.com/earlier",
      },
    ];

    expect(chronologicalMilestones(items).map((item) => item.title)).toEqual([
      "Earlier",
      "Later",
    ]);
    expect(items[0].title).toBe("Later");
  });
});
