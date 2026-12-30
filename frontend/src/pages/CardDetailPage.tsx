import { useState, type CSSProperties, type PointerEvent as ReactPointerEvent } from "react";
import { Link, useNavigate, useParams } from "react-router-dom";

import { DemoBadge } from "../components/brand/DemoBadge";
import { useDemoFlow } from "../components/flow/DemoFlowProvider";
import { demoCards } from "../data/demoReading";
import { BilingualText } from "../components/ui/BilingualText";

export function CardDetailPage() {
  const { slug } = useParams();
  const navigate = useNavigate();
  const { revealedIds } = useDemoFlow();
  const card = demoCards.find((item) => item.id === slug) ?? demoCards[0];
  const [flipped, setFlipped] = useState(false);
  const [tilt, setTilt] = useState({ x: 0, y: 0 });
  const isRevealed = revealedIds.includes(card.id);

  const updateTilt = (event: ReactPointerEvent<HTMLDivElement>) => {
    const bounds = event.currentTarget.getBoundingClientRect();
    setTilt({
      x: ((event.clientX - bounds.left) / bounds.width - 0.5) * 10,
      y: ((event.clientY - bounds.top) / bounds.height - 0.5) * -10,
    });
  };

  return (
    <div className={`page page--card-detail page--card-detail-${card.traditionKey}`}>
      <div className="card-detail__atmosphere" aria-hidden="true"><span /><span /><span /></div>
      <section className="card-detail container">
        <div className="card-detail__topline">
          <button className="text-link" onClick={() => navigate(-1)} type="button"><BilingualText english="← Back to the three cards" chinese="← 返回三张卡片" /></button>
          <DemoBadge />
        </div>
        <div className="card-detail__layout">
          <div className="card-detail__visual-column">
            <div
              className={`card-object${flipped ? " is-flipped" : ""}`}
              onPointerMove={updateTilt}
              onPointerLeave={() => setTilt({ x: 0, y: 0 })}
              style={{ "--card-tilt-x": `${tilt.x}deg`, "--card-tilt-y": `${tilt.y}deg` } as CSSProperties}
            >
              <button aria-label={`${flipped ? "Show front of" : "Turn over"} ${card.title}`} className="card-object__inner" onClick={() => setFlipped((value) => !value)} type="button">
                <span className="card-object__face card-object__front">
                  <span className="card-object__mark" aria-hidden="true">{card.mark}</span>
                  <span className="card-object__title">{card.title}</span>
                  <span className="card-object__tradition">{card.tradition}</span>
                  <span className="card-object__position">{card.position}</span>
                </span>
                <span className="card-object__face card-object__back">
                  <span className="card-object__back-symbol" aria-hidden="true">◌</span>
                  <BilingualText as="span" english="Turn back to the question" chinese="翻回问题" />
                </span>
              </button>
            </div>
            <BilingualText as="p" className="card-detail__gesture" english={isRevealed ? "Move across the card to feel its tilt. Select it to turn it." : "This demo card is shown as a preview."} chinese={isRevealed ? "在卡片上移动，感受它的倾斜。点击即可翻转。" : "这张演示卡片仅作为预览。"} />
          </div>
          <article className="card-detail__copy">
            <BilingualText as="p" className="eyebrow" english={`${card.position} · ${card.tradition}`} chinese={`${card.position} · ${card.tradition}`} />
            <h1>{card.title}</h1>
            <p className="card-detail__essence">{card.essence}</p>
            <div className="card-detail__sections">
              <section><BilingualText as="h2" english="Light" chinese="光明" /><p>{card.light}</p></section>
              <section><BilingualText as="h2" english="Shadow" chinese="阴影" /><p>{card.shadow}</p></section>
              <section><BilingualText as="h2" english="Guidance" chinese="引导" /><p>{card.guidance}</p></section>
            </div>
            <div className="card-detail__reflection"><BilingualText as="span" english="Reflection" chinese="反思" /><p>{card.reflectionQuestion}</p></div>
            <div className="card-detail__actions">
              <Link className="button button--primary" to="/reading"><BilingualText english="See the overall reading" chinese="查看整体阅读" /> <span aria-hidden="true">↗</span></Link>
              <Link className="text-link" to="/reveal"><BilingualText english="Return to all three cards" chinese="返回三张卡片" /></Link>
            </div>
          </article>
        </div>
      </section>
    </div>
  );
}
