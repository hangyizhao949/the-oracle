import { Link, useNavigate } from "react-router-dom";

import { DemoBadge } from "../components/brand/DemoBadge";
import { ArtworkLayer } from "../components/art/ArtworkLayer";
import { DemoCardBack } from "../components/cards/DemoCardBack";
import { RevealedDemoCard } from "../components/cards/RevealedDemoCard";
import { FlowProgress } from "../components/flow/FlowProgress";
import { useDemoFlow } from "../components/flow/DemoFlowProvider";
import { demoCards } from "../data/demoReading";
import { BilingualText } from "../components/ui/BilingualText";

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
        <BilingualText as="p" className="eyebrow" english="The three positions" chinese="三个位置" />
        <BilingualText as="h1" english={<>Reveal what is<br /><em>waiting.</em></>} chinese="揭示正在等待的事物。" />
        <BilingualText as="p" className="lede" english="Turn each card when you are ready. These are neutral demo cards, created to preview the gesture—not production cultural content." chinese="准备好后逐张翻开。这些是用于预览动作的中性演示卡片，不是生产文化内容。" />
        <div className="reveal-grid">
          {demoCards.map((card) => revealedIds.includes(card.id)
            ? <RevealedDemoCard card={card} key={card.id} onOpen={() => navigate(`/card/${card.id}`)} />
            : <DemoCardBack card={card} key={card.id} onReveal={() => reveal(card.id)} />)}
        </div>
        {complete && <Link className="button button--primary reveal-page__continue" to="/reading"><BilingualText english="Continue to reading" chinese="继续阅读" /> <span aria-hidden="true">↗</span></Link>}
        <p className="reveal-page__question"><BilingualText as="span" english="Your question:" chinese="你的问题：" /> <strong>{activeQuestion || "A question still taking shape / 一个仍在成形的问题"}</strong></p>
      </section>
    </div>
  );
}
