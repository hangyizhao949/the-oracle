import { Link } from "react-router-dom";

import { BilingualText } from "../components/ui/BilingualText";
import { JourneyNav } from "../components/talisman/JourneyNav";
import { culturalRecipes } from "../data/culturalRecipes";
import type { IntentionRecommendation } from "../data/intentionProvider";
import { getAcceptedRecommendation, readPersistedTalismanDraft } from "../data/talismanDraft";

type GuidanceDraft = {
  intention?: string;
  acceptedIntention?: string;
  guidance?: IntentionRecommendation;
  recipeId?: string;
};

const pair = (english: string, chinese: string) => ({ english, chinese });

export function TalismanGuidancePage() {
  const draft = readPersistedTalismanDraft() as GuidanceDraft | null;
  const guidance = getAcceptedRecommendation(draft) ?? draft?.guidance;
  const acceptedIntention = draft?.acceptedIntention ?? draft?.intention;
  const recipe = culturalRecipes.find((item) => item.id === (guidance?.recipeId ?? draft?.recipeId));

  if (!acceptedIntention || !guidance || !recipe) {
    return (
      <main className="guidance-page page">
        <section className="guidance-empty container">
          <BilingualText as="p" className="eyebrow" {...pair("THE TALISMAN STUDIO", "护符艺术工作室")} />
          <h1><BilingualText {...pair("Begin with an intention.", "从一个意图开始。")} /></h1>
          <BilingualText as="p" {...pair("Your accepted guidance will appear here before you enter the editor.", "确认后的引导会在进入编辑器前显示在这里。")} />
          <Link className="button button--primary" to="/studio"><BilingualText {...pair("Open the Studio", "打开工作室")} /></Link>
        </section>
      </main>
    );
  }

  const isChinese = /[\u3400-\u9fff]/u.test(acceptedIntention) || guidance.language === "zh";
  const copy = {
    eyebrow: pair("PERSONALIZED CULTURAL GUIDANCE", "个性化文化引导"),
    heading: pair("Your guidance", "你的引导"),
    intention: pair("Your intention", "你的意图"),
    understanding: pair("WHAT I HEAR", "我听见的是"),
    cultural: pair("CULTURAL STARTING POINT", "文化起点"),
    lineLabel: pair("Six-line structure, top to bottom", "六爻结构，从上到下"),
    rationale: pair("WHY THIS LENS", "为什么是这个角度"),
    historical: pair("Historical Source", "历史原文"),
    contemporary: pair("Cultural Interpretation", "文化解读"),
    motif: pair("Artistic Motifs", "艺术意象"),
    personal: pair("Original Inscription", "原创题词"),
    backToIntention: pair("Back to Intention", "返回意图"),
    enter: pair("Enter the Artwork Editor →", "进入艺术编辑器 →"),
    home: pair("Return home", "返回首页"),
  };

  const recommendationEnglish = guidance.language === "zh" ? recipe.explanation : guidance.recommendationReason;
  const recommendationChinese = recipe.explanationZh ?? guidance.recommendationReason;
  const connectionEnglish = guidance.language === "zh" ? recipe.modernInterpretation : guidance.culturalConnection;
  const connectionChinese = recipe.modernInterpretationZh ?? guidance.culturalConnection;
  const motifEnglish = guidance.language === "zh" ? recipe.explanation : guidance.motifGuidance;
  const motifChinese = recipe.motifGuidanceZh ?? guidance.motifGuidance;
  const historicalSourceEnglish = guidance.language === "zh" ? recipe.sourceAttribution : guidance.sourceAttribution || recipe.sourceAttribution;
  const historicalSourceChinese = recipe.sourceAttributionZh ?? historicalSourceEnglish;
  const personalMeaningEnglish = guidance.language === "zh" ? "Original writing created for this Reading." : guidance.inscriptionMeaning;
  const personalMeaningChinese = "为本次阅读创作的原创题词。";

  return (
    <main className="guidance-page page" lang={isChinese ? "zh-Hans" : "en"}>
      <section className="guidance-shell container" aria-labelledby="guidance-heading">
        <header className="guidance-header">
          <div>
            <BilingualText as="p" className="eyebrow" {...copy.eyebrow} />
            <h1 id="guidance-heading"><BilingualText {...copy.heading} /></h1>
            <p className="guidance-intention"><BilingualText {...copy.intention} /> <span>{acceptedIntention}</span></p>
          </div>
        </header>
        <JourneyNav intention={acceptedIntention} />

        <div className="guidance-grid">
          <section className="guidance-card guidance-card--understanding">
            <BilingualText as="p" className="guidance-card__eyebrow" {...copy.understanding} />
            <p className="guidance-card__large">{guidance.intentionUnderstanding}</p>
          </section>
          <section className="guidance-card guidance-card--identity" aria-label="Selected cultural card / 已选择的文化卡片">
            <BilingualText as="p" className="guidance-card__eyebrow" {...copy.cultural} />
            <h2>{recipe.label} <small lang="zh-Hans">{recipe.labelZh ?? recipe.label}</small> <em>/ {recipe.symbol}</em></h2>
            <p className="guidance-symbol" aria-label={`Hexagram ${recipe.hexagramNumber} / 第 ${recipe.hexagramNumber} 卦`}>Hexagram {recipe.hexagramNumber} / 第 {recipe.hexagramNumber} 卦</p>
            <ol className="guidance-lines" aria-label={`${copy.lineLabel.english} / ${copy.lineLabel.chinese}`}>
              {recipe.lineStructure.map((line, index) => <li data-line={line} key={`${line}-${index}`} className={line}>{line} / {line === "solid" ? "阳爻" : "阴爻"}</li>)}
            </ol>
          </section>
          <section className="guidance-card guidance-card--reason">
            <BilingualText as="p" className="guidance-card__eyebrow" {...copy.rationale} />
            <p><BilingualText {...pair(recommendationEnglish, recommendationChinese)} /></p>
            <p><BilingualText {...pair(connectionEnglish, connectionChinese)} /></p>
          </section>
          <section className="guidance-card guidance-card--history">
            <BilingualText as="p" className="guidance-card__eyebrow" {...copy.historical} />
            <blockquote>{recipe.classicalQuotation}</blockquote>
            <p className="guidance-source-detail"><BilingualText {...pair(historicalSourceEnglish, historicalSourceChinese)} /></p>
          </section>
          <section className="guidance-card guidance-card--modern">
            <BilingualText as="p" className="guidance-card__eyebrow" {...copy.contemporary} />
            <p><BilingualText {...pair(guidance.language === "zh" ? recipe.modernInterpretation : guidance.modernInterpretation || recipe.modernInterpretation, recipe.modernInterpretationZh ?? recipe.modernInterpretation)} /></p>
          </section>
          <section className="guidance-card guidance-card--motifs">
            <BilingualText as="p" className="guidance-card__eyebrow" {...copy.motif} />
            <p><BilingualText {...pair(motifEnglish, motifChinese)} /></p>
          </section>
          <section className="guidance-card guidance-card--inscription">
            <BilingualText as="p" className="guidance-card__eyebrow" {...copy.personal} />
            <p className="guidance-inscription">{guidance.suggestedInscription}</p>
            <p><BilingualText {...pair(personalMeaningEnglish, personalMeaningChinese)} /></p>
          </section>
        </div>
        <div className="guidance-actions">
          <Link className="button button--quiet" to="/studio/intention"><BilingualText {...copy.backToIntention} /></Link>
          <Link className="button button--primary" to="/studio"><BilingualText {...copy.enter} /></Link>
          <Link className="button button--quiet" to="/"><BilingualText {...copy.home} /></Link>
        </div>
      </section>
    </main>
  );
}
