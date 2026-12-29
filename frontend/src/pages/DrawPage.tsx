import { Link, useNavigate } from "react-router-dom";

import { DemoBadge } from "../components/brand/DemoBadge";
import { ArtworkLayer } from "../components/art/ArtworkLayer";
import { FlowProgress } from "../components/flow/FlowProgress";
import { useDemoFlow } from "../components/flow/DemoFlowProvider";

export function DrawPage() {
  const navigate = useNavigate();
  const { question } = useDemoFlow();

  return (
    <div className="page page--draw">
      <section className="draw-corridor container">
        <ArtworkLayer assetId="manuscript_corridor" className="draw-corridor__environment">
          <div className="draw-corridor__light" aria-hidden="true"><span /><span /><span /></div>
        </ArtworkLayer>
        <ArtworkLayer assetId="unfolding_scroll" className="draw-corridor__scroll">
          <div className="scroll-fallback" aria-hidden="true" />
        </ArtworkLayer>
        <FlowProgress active="Draw" />
        <DemoBadge />
        <p className="eyebrow">The manuscript turns a page</p>
        <h1>A quiet<br /><em>passage.</em></h1>
        <p className="draw-corridor__question">“{question || "A question still taking shape"}”</p>
        <p className="draw-corridor__note">Three perspectives are waiting in the fold. Nothing here predicts what must happen next.</p>
        <button className="button button--primary" onClick={() => navigate("/reveal")} type="button">Skip to reveal <span aria-hidden="true">↗</span></button>
        <Link className="text-link draw-corridor__back" to="/ask">Return to the question</Link>
      </section>
    </div>
  );
}
