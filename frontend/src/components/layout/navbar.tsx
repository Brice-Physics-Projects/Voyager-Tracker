"use client";

import Link from "next/link";
import { usePathname } from "next/navigation";
import { useEffect, useRef, useState } from "react";

import { isActiveRoute, navigationItems } from "@/config/navigation";

export function Navbar() {
  const pathname = usePathname();
  const [menuOpen, setMenuOpen] = useState(false);
  const [menuOpenPathname, setMenuOpenPathname] = useState(pathname);
  const menuButtonRef = useRef<HTMLButtonElement>(null);
  const isMenuOpen = menuOpen && menuOpenPathname === pathname;

  useEffect(() => {
    if (!isMenuOpen) return;

    const closeOnEscape = (event: KeyboardEvent) => {
      if (event.key !== "Escape") return;
      setMenuOpen(false);
      menuButtonRef.current?.focus();
    };

    document.addEventListener("keydown", closeOnEscape);
    return () => document.removeEventListener("keydown", closeOnEscape);
  }, [isMenuOpen]);

  return (
    <header className="site-header">
      <div className="navbar-shell">
        <Link className="brand-link" href="/" aria-label="Voyager Tracker home">
          <span className="orbit-mark" aria-hidden="true">
            <span />
          </span>
          <span className="brand-copy">
            <strong>Voyager Tracker</strong>
            <span>After Hours Astrophysics</span>
          </span>
        </Link>

        <nav className="desktop-navigation" aria-label="Primary navigation">
          {navigationItems.map((item) => (
            <Link
              key={item.href}
              href={item.href}
              aria-current={
                isActiveRoute(pathname, item.href) ? "page" : undefined
              }
            >
              {item.label}
            </Link>
          ))}
        </nav>

        <button
          ref={menuButtonRef}
          className="mobile-menu-button"
          type="button"
          aria-expanded={isMenuOpen}
          aria-controls="mobile-navigation"
          aria-label={
            isMenuOpen ? "Close navigation menu" : "Open navigation menu"
          }
          onClick={() => {
            if (isMenuOpen) {
              setMenuOpen(false);
            } else {
              setMenuOpenPathname(pathname);
              setMenuOpen(true);
            }
          }}
        >
          <span aria-hidden="true" />
          <span aria-hidden="true" />
        </button>
      </div>

      {isMenuOpen && (
        <nav
          id="mobile-navigation"
          className="mobile-navigation"
          aria-label="Mobile navigation"
        >
          {navigationItems.map((item) => (
            <Link
              key={item.href}
              href={item.href}
              aria-current={
                isActiveRoute(pathname, item.href) ? "page" : undefined
              }
              onClick={() => setMenuOpen(false)}
            >
              {item.label}
            </Link>
          ))}
        </nav>
      )}
    </header>
  );
}
