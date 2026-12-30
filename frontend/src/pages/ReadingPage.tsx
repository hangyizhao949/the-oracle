import { Link } from "react-router-dom";

import { DemoBadge } from "../components/brand/DemoBadge";
import { useDemoFlow } from "../components/flow/DemoFlowProvider";
import { demoCards } from "../data/demoReading";
import { BilingualText } from "../components/ui/BilingualText";

export function ReadingPage() {
  const { question } = useDemoFlow();
  return (
    <div className="page page--reading">
      <section className="reading-page container">
        <div className="reading-page__header"><div><BilingualText as="p" className="eyebrow" english="Your three-card reading" chinese="你的三张牌阅读" /><BilingualText as="h1" english={<>A little room<br /><em>to see clearly.</em></>} chinese="留一点空间，看清楚。" /></div><DemoBadge /></div>
        <p className="reading-page__question">“{question || "A question still taking shape"}”</p>
        <div className="reading-layout">
          <div className="reading-cards">
            {demoCards.map((card) => <Link className={`reading-card reading-card--${card.traditionKey}`} key={card.id} to={`/card/${card.id}`}><span className="reading-card__position">{card.position}</span><span className="reading-card__mark" aria-hidden="true">{card.mark}</span><strong>{card.title}</strong><span>{card.tradition}</span></Link>)}
          </div>
          <div className="reading-copy">
            <section className="reading-panel reading-panel--overall"><BilingualText as="p" className="eyebrow" english="Overall reading" chinese="整体阅读" /><BilingualText as="p" english="Three different kinds of attention gather around your question. The Mountain asks for a pause long enough to separate urgency from what truly needs you. The Emerald Tablet notices the echoes between your inner life and the choices taking shape around you, while reminding you not to flatten difference into a single answer. The Star offers a practical glimmer: one small act can make a future feel more inhabitable. Together they suggest a sequence rather than a prediction—first steady yourself, then look again, then choose the next honest step. You do not need total certainty to move with care." chinese="三种不同的关注聚拢到你的问题周围。山邀请你停一停，把紧迫感与真正需要你的事情分开。翡翠碑留意内在生活与正在形成的选择之间的回声，也提醒你不要把差异压成一个答案。星带来一丝实际的光：一个小行动就能让未来更适合居住。它们共同指向一个次序，而不是预言——先稳住自己，再回望，然后选择诚实的下一步。你不需要完全确定，也可以谨慎前行。" /></section>
            <section className="reading-panel reading-panel--verse"><BilingualText as="p" className="eyebrow" english="The Oracle Verse" chinese="神谕诗句" /><BilingualText as="p" className="reading-verse" english="“Where the world grows loud, let one true thing become still enough to hear.”" chinese="“当世界变得喧闹，让一件真实的事安静到足以被听见。”" /><BilingualText as="p" className="field-hint" english="Original demo verse · created for this Reading" chinese="原创演示诗句 · 为本次阅读创作" /></section>
          </div>
        </div>
        <div className="reading-page__footer"><Link className="text-link" to="/archive"><BilingualText english="Save to your archive (demo)" chinese="保存到档案（演示）" /></Link><Link className="button button--primary" to="/ask"><BilingualText english="Ask another question" chinese="再问一个问题" /> <span aria-hidden="true">↗</span></Link></div>
      </section>
    </div>
  );
}
