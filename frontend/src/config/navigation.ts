export type NavigationItem = {
  label: string;
  href: "/" | "/tracker";
};

export const navigationItems: readonly NavigationItem[] = [
  { label: "Home", href: "/" },
  { label: "Live Tracker", href: "/tracker" },
];

export function isActiveRoute(
  pathname: string,
  href: NavigationItem["href"],
): boolean {
  return href === "/"
    ? pathname === "/"
    : pathname.startsWith(`${href}/`) || pathname === href;
}
