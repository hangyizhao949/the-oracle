import { BilingualText } from "../ui/BilingualText";

export function DemoBadge() {
  return <span className="demo-badge"><span className="demo-badge__dot" aria-hidden="true" /> <BilingualText english="Public demo · predefined editorial guidance · no live AI" chinese="公开演示 · 预设编辑引导 · 不使用实时 AI" /></span>;
}
