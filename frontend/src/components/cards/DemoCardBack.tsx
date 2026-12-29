import type { DemoCard } from "../../data/demoReading";
import { ArtworkLayer } from "../art/ArtworkLayer";

export function DemoCardBack({ card, onReveal }: { card: DemoCard; onReveal: () => void }) {
  return (
    <button className="demo-card-back" onClick={onReveal} type="button" aria-label={`Reveal ${card.position}`}>
      <ArtworkLayer assetId="unified_card_back" className="demo-card-back__artwork">
        <span className="demo-card-back__rim" aria-hidden="true"><span>◌</span></span>
      </ArtworkLayer>
      <span className="demo-card-back__label">{card.position}</span>
      <span className="demo-card-back__hint">A neutral demo card</span>
    </button>
  );
}
