import type { ReactNode } from "react";
import { NavLink, Link, useLocation } from "react-router-dom";

type AppShellProps = { children: ReactNode };

const navItems = [
  { to: "/ask", label: "Ask" },
  { to: "/archive", label: "Archive" },
  { to: "/library", label: "Library" },
];

export function AppShell({ children }: AppShellProps) {
  const location = useLocation();
  const routeClass = location.pathname === "/" ? " app-shell--home" : location.pathname === "/ask" ? " app-shell--ask" : "";
  const studioPreview = location.pathname === "/" || location.pathname.startsWith("/studio");
  return (
    <div className={`app-shell${routeClass}`}>
      <header className="site-header">
        <Link className="brand" to="/" aria-label="The Oracle home">
          <span className="brand__mark" aria-hidden="true" />
          <span className="brand__name">THE ORACLE</span>
        </Link>
        {!studioPreview && <nav className="site-nav" aria-label="Main navigation">
          {navItems.map((item) => <NavLink className={({ isActive }) => `site-nav__link${isActive ? " is-active" : ""}`} key={item.to} to={item.to}>{item.label}</NavLink>)}
        </nav>}
        {!studioPreview && <Link className="text-link site-header__account" to="/auth">Sign in</Link>}
      </header>
      <main>{children}</main>
      <footer className="site-footer">
        <span>Quietly made for honest questions.</span>
        <span>Reflection, not prediction.</span>
      </footer>
    </div>
  );
}
