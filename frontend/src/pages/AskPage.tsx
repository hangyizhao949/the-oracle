import { useState } from "react";
import { useNavigate } from "react-router-dom";

import { ArtworkLayer } from "../components/art/ArtworkLayer";
import { DemoBadge } from "../components/brand/DemoBadge";
import { QuestionForm } from "../components/question/QuestionForm";
import { TraditionSelector } from "../components/question/TraditionSelector";
import { useDemoFlow } from "../components/flow/DemoFlowProvider";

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
          <p className="eyebrow">YOUR QUESTION</p>
          <h1>Tell the Oracle <br /><em>Your Question</em></h1>
          <p className="lede">Refine your question, or let it stand as it is.</p>
          <div className="ask-manuscript__sheet">
            <QuestionForm arrow="→" footerContent={<TraditionSelector onChange={setTradition} value={tradition} />} label="Your question" maxLength={500} onChange={updateQuestion} onSubmit={previewReading} placeholder="What would you like to ask?" showCharacterCount submitLabel="Open Your Reading" value={question} />
          </div>
        </div>
      </section>
    </div>
  );
}
