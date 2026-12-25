import Link from "next/link";

export function SciencePreview() {
  return (
    <section
      className="science-preview"
      aria-labelledby="science-preview-title"
    >
      <div className="mission-shell science-preview-inner">
        <div>
          <p className="eyebrow">Follow the mission</p>
          <h2 id="science-preview-title">
            From calculated positions to historic encounters
          </h2>
        </div>
        <div className="science-preview-copy">
          <p>
            Explore ephemeris-based spacecraft positions, mission milestones,
            and a curated gallery of Voyager imagery in one place.
          </p>
          <p>
            Position values are calculations from orbital data—not direct
            spacecraft telemetry or a live communications feed.
          </p>
          <Link className="text-link" href="/tracker">
            See the scientific tracker <span aria-hidden="true">→</span>
          </Link>
        </div>
      </div>
    </section>
  );
}
