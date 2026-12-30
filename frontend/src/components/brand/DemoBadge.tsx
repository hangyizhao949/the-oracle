import { BilingualText } from "../ui/BilingualText";

export function DemoBadge() {
  return <span className="demo-badge"><span className="demo-badge__dot" aria-hidden="true" /> <BilingualText english="Public demo · deterministic mock guidance · no live AI" chinese="公开演示 · 本地模拟引导 · 不调用实时 AI" /></span>;
}
