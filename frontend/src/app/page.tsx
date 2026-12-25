import type { Metadata } from "next";

import { HeroSection } from "@/components/landing/hero-section";
import { MissionOverview } from "@/components/landing/mission-overview";
import { MissionStatistics } from "@/components/landing/mission-statistics";
import { SciencePreview } from "@/components/landing/science-preview";
import { SpacecraftPreview } from "@/components/landing/spacecraft-preview";
import { TrackerCta } from "@/components/landing/tracker-cta";

export const metadata: Metadata = {
  title: "Humanity's Journey Into Interstellar Space | Voyager Tracker",
  description:
    "Discover the Voyager missions, their historic outer-planet encounters, and the science behind their journeys into interstellar space.",
  openGraph: {
    title: "Humanity's Journey Into Interstellar Space",
    description:
      "Explore the history and science of NASA's Voyager 1 and Voyager 2 missions.",
  },
  twitter: {
    card: "summary",
  },
};

export default function HomePage() {
  return (
    <main id="main-content" className="mission-page" tabIndex={-1}>
      <HeroSection />
      <MissionOverview />
      <MissionStatistics />
      <SpacecraftPreview />
      <SciencePreview />
      <TrackerCta />
    </main>
  );
}
