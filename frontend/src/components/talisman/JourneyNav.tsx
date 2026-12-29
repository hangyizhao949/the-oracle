const steps = [
  { key: "intention", path: "/studio/intention", en: "Intention", zh: "意图" },
  { key: "guidance", path: "/studio/guidance", en: "Guidance", zh: "引导" },
  { key: "studio", path: "/studio", en: "Studio", zh: "工作室" },
] as const;

export function JourneyNav({ intention = "" }: { intention?: string }) {
  const isChinese = /[\u3400-\u9fff]/u.test(intention);
  const active = window.location.pathname === "/studio/guidance"
    ? "guidance"
    : window.location.pathname === "/studio/intention"
      ? "intention"
      : "studio";
  return (
    <nav className="journey-nav" aria-label={isChinese ? "阅读流程" : "Reading journey"}>
      {steps.map((step, index) => (
        <span className="journey-nav__item" key={step.key}>
          {index > 0 && <span className="journey-nav__divider" aria-hidden="true">/</span>}
          <a
            aria-current={active === step.key ? "step" : undefined}
            className={active === step.key ? "is-active" : undefined}
            href={step.path}
          >
            {isChinese ? step.zh : step.en}
          </a>
        </span>
      ))}
    </nav>
  );
}
