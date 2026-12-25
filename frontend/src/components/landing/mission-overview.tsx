const missionMilestones = [
  {
    date: "20 AUG 1977",
    title: "Voyager 2 lifts off",
    detail: "The first of the twin spacecraft to launch.",
  },
  {
    date: "05 SEP 1977",
    title: "Voyager 1 follows",
    detail: "A faster trajectory carries it past Jupiter and Saturn first.",
  },
  {
    date: "1979–1989",
    title: "A grand tour of the giants",
    detail:
      "Together they explore Jupiter and Saturn; Voyager 2 continues to Uranus and Neptune.",
  },
  {
    date: "25 AUG 2012",
    title: "Voyager 1 crosses the heliopause",
    detail: "The first spacecraft to enter interstellar space.",
  },
  {
    date: "05 NOV 2018",
    title: "Voyager 2 follows",
    detail: "Its measurements provide a second crossing of the heliopause.",
  },
];

export function MissionOverview() {
  return (
    <section
      className="mission-section overview-section"
      id="mission-overview"
      aria-labelledby="mission-overview-title"
    >
      <div className="mission-shell overview-shell">
        <div className="overview-copy">
          <p className="eyebrow">One mission. Two paths.</p>
          <h2 id="mission-overview-title">A grand tour, then the unknown</h2>
          <p>
            Designed to study Jupiter and Saturn, the twin Voyagers went much
            farther. Voyager 2 visited Uranus and Neptune, making the pair the
            first spacecraft to explore all four giant planets.
          </p>
          <p>
            Both have crossed the heliopause—the outer boundary of the
            Sun&apos;s heliosphere—and entered interstellar space. That boundary
            is not the edge of the entire solar system: the distant Oort Cloud
            lies far beyond it.
          </p>
          <p className="source-links">
            Mission facts:{" "}
            <a
              href="https://science.nasa.gov/mission/voyager/mission-overview/"
              target="_blank"
              rel="noreferrer"
            >
              NASA Voyager mission overview
            </a>{" "}
            ·{" "}
            <a
              href="https://science.nasa.gov/mission/voyager/interstellar-mission/"
              target="_blank"
              rel="noreferrer"
            >
              NASA interstellar mission
            </a>
          </p>
        </div>

        <div className="milestone-column">
          <p className="eyebrow">Selected milestones</p>
          <ol className="milestone-list">
            {missionMilestones.map((milestone) => (
              <li key={milestone.date}>
                <time>{milestone.date}</time>
                <div>
                  <h3>{milestone.title}</h3>
                  <p>{milestone.detail}</p>
                </div>
              </li>
            ))}
          </ol>
        </div>
      </div>
    </section>
  );
}
