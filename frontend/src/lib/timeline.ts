import type { MissionMilestone } from "@/types/api";

export function chronologicalMilestones(
  items: MissionMilestone[],
): MissionMilestone[] {
  return [...items].sort((left, right) => left.date.localeCompare(right.date));
}
