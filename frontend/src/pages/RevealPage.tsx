import { Link, useNavigate } from "react-router-dom";

import { DemoBadge } from "../components/brand/DemoBadge";
import { ArtworkLayer } from "../components/art/ArtworkLayer";
import { DemoCardBack } from "../components/cards/DemoCardBack";
import { RevealedDemoCard } from "../components/cards/RevealedDemoCard";
import { FlowProgress } from "../components/flow/FlowProgress";
import { useDemoFlow } from "../components/flow/DemoFlowProvider";
import { demoCards } from "../data/demoReading";

export function RevealPage() {
  const { question, revealedIds, reveal } = useDemoFlow();
  const navigate = useNavigate();
  const activeQuestion = question;
  const complete = revealedIds.length === demoCards.length;

  return (
    <div className="page page--reveal">
      <section className="reveal-page container">
        <ArtworkLayer assetId="reveal_environment" className="reveal-page__environment" />
        <FlowProgress active="Reveal" />
        <DemoBadge />
        <p className="eyebrow">The three positions</p>
        <h1>Reveal what is<br /><em>waiting.</em></h1>
        <p className="lede">Turn each card when you are ready. These are neutral demo cards, created to preview the gesture—not production cultural content.</p>
        <div className="reveal-grid">
          {demoCards.map((card) => revealedIds.includes(card.id)
            ? <RevealedDemoCard card={card} key={card.id} onOpen={() => navigate(`/card/${card.id}`)} />
            : <DemoCardBack card={card} key={card.id} onReveal={() => reveal(card.id)} />)}
        </div>
        {complete && <Link className="button button--primary reveal-page__continue" to="/reading">Continue to reading <span aria-hidden="true">↗</span></Link>}
        <p className="reveal-page__question">Your question: <strong>{activeQuestion || "A question still taking shape"}</strong></p>
      </section>
    </div>
  );
}
