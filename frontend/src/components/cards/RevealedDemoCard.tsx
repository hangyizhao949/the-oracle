import type { DemoCard } from "../../data/demoReading";
import { ArtworkLayer } from "../art/ArtworkLayer";
import { BilingualText } from "../ui/BilingualText";

const positionZh: Record<string, string> = { "The Root": "根位", "The Veil": "帷幕", "The Way": "道路" };

export function RevealedDemoCard({ card, onOpen }: { card: DemoCard; onOpen?: () => void }) {
  return (
    <article className={`revealed-card revealed-card--${card.traditionKey}`}>
      <ArtworkLayer assetId={card.artworkId} className="revealed-card__artwork">
        <div className="revealed-card__mark" aria-hidden="true">{card.mark}</div>
      </ArtworkLayer>
      <BilingualText as="p" className="eyebrow" english={card.position} chinese={positionZh[card.position] ?? card.position} />
      <h2>{card.title}</h2>
      <p className="revealed-card__tradition">{card.tradition}</p>
      <p>{card.note}</p>
      <BilingualText as="span" className="revealed-card__demo" english="Demo card · editorial preview" chinese="演示卡片 · 编辑预览" />
      <button className="button button--quiet revealed-card__open" onClick={onOpen} type="button"><BilingualText english="Open card" chinese="打开卡片" /> <span aria-hidden="true">↗</span></button>
    </article>
  );
}
