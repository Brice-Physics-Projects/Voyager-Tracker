import Image from "next/image";
import Link from "next/link";

const spacecraft = [
  {
    name: "Voyager 1",
    date: "05 SEP 1977",
    image: "/images/spacecraft/voyager-1-launch.jpg",
    alt: "Voyager 1 launching from Cape Canaveral on September 5, 1977.",
    credit: "NASA/KSC",
    fact: "First spacecraft to cross the heliopause into interstellar space.",
    accent: "voyager-one",
  },
  {
    name: "Voyager 2",
    date: "20 AUG 1977",
    image: "/images/spacecraft/voyager-2-launch.jpg",
    alt: "Voyager 2 launching from Cape Canaveral on August 20, 1977.",
    credit: "NASA/JPL-Caltech",
    fact: "The only spacecraft to visit Uranus and Neptune.",
    accent: "voyager-two",
  },
];

export function SpacecraftPreview() {
  return (
    <section
      className="mission-section spacecraft-section"
      aria-labelledby="spacecraft-title"
    >
      <div className="mission-shell">
        <header className="section-heading">
          <p className="eyebrow">Twin explorers</p>
          <h2 id="spacecraft-title">Two spacecraft. Two legacies.</h2>
        </header>
        <div className="spacecraft-preview-grid">
          {spacecraft.map((craft) => (
            <article
              className={`preview-card ${craft.accent}`}
              key={craft.name}
            >
              <div className="preview-image">
                <Image
                  src={craft.image}
                  alt={craft.alt}
                  fill
                  sizes="(max-width: 720px) 100vw, 50vw"
                />
                <span className="preview-date">{craft.date}</span>
              </div>
              <div className="preview-copy">
                <h3>{craft.name}</h3>
                <p>{craft.fact}</p>
                <div className="preview-footer">
                  <span>{craft.credit}</span>
                  <Link href="/tracker" aria-label={`Track ${craft.name}`}>
                    Explore <span aria-hidden="true">→</span>
                  </Link>
                </div>
              </div>
            </article>
          ))}
        </div>
      </div>
    </section>
  );
}
