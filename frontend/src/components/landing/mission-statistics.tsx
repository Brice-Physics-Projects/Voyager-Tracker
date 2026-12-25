const missionFacts = [
  { value: "02", label: "spacecraft" },
  { value: "1977", label: "launch year" },
  { value: "04", label: "giant planets explored" },
];

export function MissionStatistics() {
  return (
    <section className="mission-statistics" aria-label="Voyager mission facts">
      <div className="mission-shell statistics-grid">
        {missionFacts.map((fact) => (
          <div className="statistic" key={fact.label}>
            <strong>{fact.value}</strong>
            <span>{fact.label}</span>
          </div>
        ))}
      </div>
    </section>
  );
}
