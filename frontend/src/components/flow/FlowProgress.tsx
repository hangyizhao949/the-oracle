import { BilingualText } from "../ui/BilingualText";

const steps = [["Question", "问题"], ["Draw", "抽取"], ["Reveal", "揭示"]] as const;

export function FlowProgress({ active }: { active: string }) {
  return (
    <ol className="flow-progress" aria-label="Demo reading progress / 演示阅读进度">
      {steps.map(([english, chinese], index) => (
        <li className={english === active ? "is-active" : ""} key={english}>
          <span>{String(index + 1).padStart(2, "0")}</span><BilingualText english={english} chinese={chinese} />
        </li>
      ))}
    </ol>
  );
}
