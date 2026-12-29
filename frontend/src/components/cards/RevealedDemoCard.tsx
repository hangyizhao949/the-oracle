import type { DemoCard } from "../../data/demoReading";
import { ArtworkLayer } from "../art/ArtworkLayer";

export function RevealedDemoCard({ card, onOpen }: { card: DemoCard; onOpen?: () => void }) {
  return (
    <article className={`revealed-card revealed-card--${card.traditionKey}`}>
      <ArtworkLayer assetId={card.artworkId} className="revealed-card__artwork">
        <div className="revealed-card__mark" aria-hidden="true">{card.mark}</div>
      </ArtworkLayer>
      <p className="eyebrow">{card.position}</p>
      <h2>{card.title}</h2>
      <p className="revealed-card__tradition">{card.tradition}</p>
      <p>{card.note}</p>
      <span className="revealed-card__demo">Demo card · editorial preview</span>
      <button className="button button--quiet revealed-card__open" onClick={onOpen} type="button">Open card <span aria-hidden="true">↗</span></button>
    </article>
  );
}
