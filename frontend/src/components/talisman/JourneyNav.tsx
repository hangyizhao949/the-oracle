import { Link, useLocation } from "react-router-dom";

import { BilingualText } from "../ui/BilingualText";

const steps = [
  { key: "intention", path: "/studio/intention", en: "Intention", zh: "意图" },
  { key: "guidance", path: "/studio/guidance", en: "Guidance", zh: "引导" },
  { key: "studio", path: "/studio", en: "Studio", zh: "工作室" },
] as const;

export function JourneyNav({ intention = "" }: { intention?: string }) {
  const location = useLocation();
  const active = location.pathname === "/studio/guidance"
    ? "guidance"
    : location.pathname === "/studio/intention"
      ? "intention"
      : "studio";
  return (
    <nav className="journey-nav" aria-label="Reading journey / 阅读流程">
      {steps.map((step, index) => (
        <span className="journey-nav__item" key={step.key}>
          {index > 0 && <span className="journey-nav__divider" aria-hidden="true">/</span>}
          <Link
            aria-current={active === step.key ? "step" : undefined}
            className={active === step.key ? "is-active" : undefined}
            to={step.path}
          >
            <BilingualText english={step.en} chinese={step.zh} />
          </Link>
        </span>
      ))}
    </nav>
  );
}
