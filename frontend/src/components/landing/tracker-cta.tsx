import Link from "next/link";

export function TrackerCta() {
  return (
    <section className="closing-cta" aria-labelledby="closing-cta-title">
      <div className="mission-shell closing-cta-inner">
        <p className="eyebrow">The journey continues</p>
        <h2 id="closing-cta-title">Take a closer look at the Voyagers.</h2>
        <p>
          Explore the spacecraft, their calculated positions, and the mission
          record that changed our view of the solar system.
        </p>
        <Link className="hero-cta" href="/tracker">
          Launch Tracker <span aria-hidden="true">↗</span>
        </Link>
      </div>
    </section>
  );
}
