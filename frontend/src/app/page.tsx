import Link from "next/link";

export default function HomePage() {
  return (
    <main id="main-content" className="page-shell" tabIndex={-1}>
      <header className="page-header">
        <p className="eyebrow">Voyager mission data</p>
        <h1>Explore the Voyager spacecraft</h1>
      </header>
      <p>View calculated positions, mission timelines, and image galleries.</p>
      <Link className="primary-link" href="/tracker">
        Open the Voyager Tracker
      </Link>
    </main>
  );
}
