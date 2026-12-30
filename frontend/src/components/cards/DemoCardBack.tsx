import type { DemoCard } from "../../data/demoReading";
import { ArtworkLayer } from "../art/ArtworkLayer";
import { BilingualText } from "../ui/BilingualText";

const positionZh: Record<string, string> = { "The Root": "根位", "The Veil": "帷幕", "The Way": "道路" };

export function DemoCardBack({ card, onReveal }: { card: DemoCard; onReveal: () => void }) {
  return (
    <button className="demo-card-back" onClick={onReveal} type="button" aria-label={`Reveal ${card.position} / 揭示${positionZh[card.position] ?? card.position}`}>
      <ArtworkLayer assetId="unified_card_back" className="demo-card-back__artwork">
        <span className="demo-card-back__rim" aria-hidden="true"><span>◌</span></span>
      </ArtworkLayer>
      <BilingualText as="span" className="demo-card-back__label" english={card.position} chinese={positionZh[card.position] ?? card.position} />
      <BilingualText as="span" className="demo-card-back__hint" english="A card waiting to turn" chinese="等待翻开的卡片" />
    </button>
  );
}
