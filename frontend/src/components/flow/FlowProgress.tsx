const steps = ["Question", "Draw", "Reveal"];

export function FlowProgress({ active }: { active: string }) {
  return (
    <ol className="flow-progress" aria-label="Demo reading progress">
      {steps.map((step, index) => (
        <li className={step === active ? "is-active" : ""} key={step}>
          <span>{String(index + 1).padStart(2, "0")}</span>{step}
        </li>
      ))}
    </ol>
  );
}
