import { useState } from "react";
import { useNavigate } from "react-router-dom";

import { ArtworkLayer } from "../components/art/ArtworkLayer";
import { DemoBadge } from "../components/brand/DemoBadge";
import { QuestionForm } from "../components/question/QuestionForm";
import { TraditionSelector } from "../components/question/TraditionSelector";
import { useDemoFlow } from "../components/flow/DemoFlowProvider";
import { BilingualText } from "../components/ui/BilingualText";

export function AskPage() {
  const navigate = useNavigate();
  const { question: flowQuestion, setQuestion: saveQuestion, setTradition: saveTradition } = useDemoFlow();
  const [question, setQuestion] = useState(flowQuestion);
  const [tradition, setTradition] = useState("oracle_decide");

  const updateQuestion = (value: string) => {
    setQuestion(value);
  };

  const previewReading = () => {
    saveQuestion(question.trim());
    saveTradition(tradition);
    navigate("/draw");
  };

  return (
    <div className="page page--ask page--ask-art">
      <ArtworkLayer assetId="manuscript_environment" className="ask-page__background" alt="Open blank manuscript in warm natural light">
        <div aria-hidden="true" className="ask-environment-fallback" />
      </ArtworkLayer>
      <div aria-hidden="true" className="ask-page__wash" />
      <section className="ask-manuscript container">
        <div className="ask-manuscript__content">
          <DemoBadge />
          <BilingualText as="p" className="eyebrow" english="YOUR QUESTION" chinese="你的问题" />
          <BilingualText as="h1" english={<>Tell the Oracle<br /><em>Your Question</em></>} chinese="告诉神谕你的问题" />
          <BilingualText as="p" className="lede" english="Refine your question, or let it stand as it is." chinese="可以修改你的问题，也可以让它保持原样。" />
          <div className="ask-manuscript__sheet">
          <QuestionForm arrow="→" footerContent={<TraditionSelector onChange={setTradition} value={tradition} />} hint={<BilingualText english="A question can be practical, personal, or still taking shape." chinese="问题可以关乎现实、个人，也可以仍在成形。" />} label="Your question / 你的问题" maxLength={500} onChange={updateQuestion} onSubmit={previewReading} placeholder="What would you like to ask? / 你想问什么？" showCharacterCount submitLabel="Open Your Reading / 打开你的阅读" value={question} />
          </div>
        </div>
      </section>
    </div>
  );
}
