import { Link } from "react-router-dom";

import { DemoBadge } from "../components/brand/DemoBadge";
import { useDemoFlow } from "../components/flow/DemoFlowProvider";
import { demoCards } from "../data/demoReading";

export function ReadingPage() {
  const { question } = useDemoFlow();
  return (
    <div className="page page--reading">
      <section className="reading-page container">
        <div className="reading-page__header"><div><p className="eyebrow">Your three-card reading</p><h1>A little room<br /><em>to see clearly.</em></h1></div><DemoBadge /></div>
        <p className="reading-page__question">“{question || "A question still taking shape"}”</p>
        <div className="reading-layout">
          <div className="reading-cards">
            {demoCards.map((card) => <Link className={`reading-card reading-card--${card.traditionKey}`} key={card.id} to={`/card/${card.id}`}><span className="reading-card__position">{card.position}</span><span className="reading-card__mark" aria-hidden="true">{card.mark}</span><strong>{card.title}</strong><span>{card.tradition}</span></Link>)}
          </div>
          <div className="reading-copy">
            <section className="reading-panel reading-panel--overall"><p className="eyebrow">Overall reading</p><p>Three different kinds of attention gather around your question. The Mountain asks for a pause long enough to separate urgency from what truly needs you. The Emerald Tablet notices the echoes between your inner life and the choices taking shape around you, while reminding you not to flatten difference into a single answer. The Star offers a practical glimmer: one small act can make a future feel more inhabitable. Together they suggest a sequence rather than a prediction—first steady yourself, then look again, then choose the next honest step. You do not need total certainty to move with care.</p></section>
            <section className="reading-panel reading-panel--verse"><p className="eyebrow">The Oracle Verse</p><p className="reading-verse">“Where the world grows loud, let one true thing become still enough to hear.”</p><p className="field-hint">Original demo verse · created for this Reading</p></section>
          </div>
        </div>
        <div className="reading-page__footer"><Link className="text-link" to="/archive">Save to your archive (demo)</Link><Link className="button button--primary" to="/ask">Ask another question <span aria-hidden="true">↗</span></Link></div>
      </section>
    </div>
  );
}
