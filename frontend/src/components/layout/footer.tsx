import Link from "next/link";

import { navigationItems } from "@/config/navigation";

export function Footer() {
  return (
    <footer className="site-footer">
      <div className="footer-shell">
        <div>
          <strong>Voyager Tracker</strong>
          <p>An independent project by After Hours Astrophysics.</p>
        </div>

        <nav aria-label="Footer navigation">
          {navigationItems.map((item) => (
            <Link key={item.href} href={item.href}>
              {item.label}
            </Link>
          ))}
        </nav>

        <div className="source-attribution">
          <p>
            Position data: NASA/JPL Horizons. Mission history: NASA Voyager
            Mission Timeline.
          </p>
          <p>
            Image assets: NASA Image and Video Library. Voyager Tracker is not
            an official NASA website and does not imply NASA endorsement.
          </p>
        </div>
      </div>
    </footer>
  );
}
