import type { ReactNode } from "react";
import { NavLink, Link, useLocation } from "react-router-dom";
import { BilingualText } from "../ui/BilingualText";

type AppShellProps = { children: ReactNode };

const navItems = [
  { to: "/ask", en: "Ask", zh: "提问" },
  { to: "/archive", en: "Archive", zh: "档案" },
  { to: "/library", en: "Library", zh: "文化库" },
];

export function AppShell({ children }: AppShellProps) {
  const location = useLocation();
  const routeClass = location.pathname === "/" ? " app-shell--home" : location.pathname === "/ask" ? " app-shell--ask" : "";
  const studioPreview = location.pathname === "/" || location.pathname.startsWith("/studio");
  return (
    <div className={`app-shell${routeClass}`}>
      <header className="site-header">
        <Link className="brand" to="/" aria-label="The Oracle home / 神谕首页">
          <span className="brand__mark" aria-hidden="true" />
          <span className="brand__name">THE ORACLE</span>
        </Link>
        {!studioPreview && <nav className="site-nav" aria-label="Main navigation">
          {navItems.map((item) => <NavLink className={({ isActive }) => `site-nav__link${isActive ? " is-active" : ""}`} key={item.to} to={item.to}><BilingualText english={item.en} chinese={item.zh} /></NavLink>)}
        </nav>}
        {!studioPreview && <Link className="text-link site-header__account" to="/auth"><BilingualText english="Sign in" chinese="登录" /></Link>}
      </header>
      <main>{children}</main>
      <footer className="site-footer">
        <BilingualText english="Quietly made for honest questions." chinese="为真诚的问题安静而作。" />
        <BilingualText english="Reflection, not prediction." chinese="用于反思，而非预测。" />
      </footer>
    </div>
  );
}
