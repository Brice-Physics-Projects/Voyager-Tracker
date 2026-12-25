import Image from "next/image";
import Link from "next/link";

export function HeroSection() {
  return (
    <section className="hero-section" aria-labelledby="hero-title">
      <Image
        className="hero-image"
        src="/images/backgrounds/voyager-deep-space-artist-concept.jpg"
        alt="Artist's concept of a Voyager spacecraft against a starfield."
        fill
        priority
        sizes="100vw"
      />
      <div className="hero-shade" aria-hidden="true" />
      <div className="hero-starfield" aria-hidden="true" />
      <div className="hero-content">
        <p className="eyebrow">A mission beyond the familiar</p>
        <h1 id="hero-title">Humanity&apos;s Journey Into Interstellar Space</h1>
        <p className="hero-intro">
          Launched in 1977, Voyager 1 and Voyager 2 transformed our view of the
          outer planets. Their journeys beyond the Sun&apos;s heliosphere now
          offer a rare, direct view of interstellar space.
        </p>
        <Link className="hero-cta" href="/tracker">
          Launch Tracker <span aria-hidden="true">↗</span>
        </Link>
        <p className="hero-image-credit">
          Artist&apos;s concept, not a photograph. NASA/JPL-Caltech.
        </p>
      </div>
      <a className="hero-scroll" href="#mission-overview">
        Discover the mission <span aria-hidden="true">↓</span>
      </a>
    </section>
  );
}
