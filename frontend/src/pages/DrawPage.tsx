import { Link, useNavigate } from "react-router-dom";

import { DemoBadge } from "../components/brand/DemoBadge";
import { ArtworkLayer } from "../components/art/ArtworkLayer";
import { FlowProgress } from "../components/flow/FlowProgress";
import { useDemoFlow } from "../components/flow/DemoFlowProvider";
import { BilingualText } from "../components/ui/BilingualText";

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
        <BilingualText as="p" className="eyebrow" english="The manuscript turns a page" chinese="手稿翻过一页" />
        <BilingualText as="h1" english={<>A quiet<br /><em>passage.</em></>} chinese="一段安静的过渡。" />
        <p className="draw-corridor__question">“{question || "A question still taking shape"}”</p>
        <BilingualText as="p" className="draw-corridor__note" english="Three perspectives are waiting in the fold. Nothing here predicts what must happen next." chinese="三种视角正在折页中等待。这里没有任何内容会预言接下来必然发生的事。" />
        <button className="button button--primary" onClick={() => navigate("/reveal")} type="button"><BilingualText english="Skip to reveal" chinese="跳过并揭示" /> <span aria-hidden="true">↗</span></button>
        <Link className="text-link draw-corridor__back" to="/ask"><BilingualText english="Return to the question" chinese="返回问题" /></Link>
      </section>
    </div>
  );
}
