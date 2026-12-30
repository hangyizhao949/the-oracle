import { culturalRecipes, getCompositionRecipe, recommendRecipe, type CulturalRecipe } from "./culturalRecipes";

export type GuidanceLanguage = "zh" | "en" | "mixed";

export type IntentionRecommendation = {
  schemaVersion: "talisman-guidance-v1";
  recipeId: string;
  compositionIds: string[];
  explanation: string;
  suggestedInscription: string;
  inscriptionMeaning: string;
  intentionUnderstanding: string;
  recommendationReason: string;
  culturalConnection: string;
  motifGuidance: string;
  language: GuidanceLanguage;
  classicalQuotation: string;
  sourceAttribution: string;
  modernInterpretation: string;
  source: "mock-fallback" | "openai_compatible";
};

export interface IntentionProvider {
  recommend(intention: string): IntentionRecommendation;
}

function detectLanguage(intention: string): GuidanceLanguage {
  const hasCjk = /[\u3400-\u9fff]/u.test(intention);
  const hasLatin = /[A-Za-z]/u.test(intention);
  if (hasCjk && hasLatin) return "mixed";
  return hasCjk ? "zh" : "en";
}

function validateRecommendation(
  recipe: CulturalRecipe,
  compositionIds: string[],
  payload: Partial<IntentionRecommendation> = {},
): IntentionRecommendation {
  const validCompositionIds = compositionIds.filter((id) => getCompositionRecipe(id)?.recipeId === recipe.id);
  if (validCompositionIds.length !== 2 || !recipe.id) throw new Error("intention recommendation contains unknown recipe or composition");
  const language = payload.language ?? "en";
  const isChinese = language === "zh";
  const explanation = payload.recommendationReason ?? (isChinese ? recipe.explanationZh ?? recipe.explanation : recipe.explanation);
  const modernInterpretation = payload.modernInterpretation ?? (isChinese ? recipe.modernInterpretationZh ?? recipe.modernInterpretation : recipe.modernInterpretation);
  const sourceAttribution = payload.sourceAttribution ?? (isChinese ? recipe.sourceAttributionZh ?? recipe.sourceAttribution : recipe.sourceAttribution);
  const motifGuidance = payload.motifGuidance ?? (isChinese ? recipe.motifGuidanceZh ?? recipe.explanation : recipe.explanation);
  return {
    schemaVersion: "talisman-guidance-v1",
    recipeId: recipe.id,
    compositionIds: [...recipe.compositionIds],
    explanation,
    suggestedInscription: payload.suggestedInscription ?? recipe.suggestedInscription,
    inscriptionMeaning: payload.inscriptionMeaning ?? "Original personal writing for this Reading, not an ancient quotation.",
    intentionUnderstanding: payload.intentionUnderstanding ?? "",
    recommendationReason: payload.recommendationReason ?? explanation,
    culturalConnection: payload.culturalConnection ?? (isChinese ? recipe.explanationZh ?? recipe.explanation : recipe.modernInterpretation),
    motifGuidance: payload.motifGuidance ?? motifGuidance,
    language,
    classicalQuotation: recipe.classicalQuotation,
    sourceAttribution,
    modernInterpretation,
    source: payload.source ?? "mock-fallback",
  };
}

export class MockIntentionProvider implements IntentionProvider {
  recommend(intention: string): IntentionRecommendation {
    const result = recommendRecipe(intention);
    const language = detectLanguage(intention);
    const understanding = language === "zh"
      ? `我把你的问题理解为：${intention.trim()}`
      : language === "mixed"
        ? `我把你的问题理解为 / I hear your question as: ${intention.trim()}`
        : `I hear your question as: “${intention.trim()}”`;
    const reason = language === "zh"
      ? "这个文化起点为你的问题提供一个原创编辑反思角度，而不是预言。你可以从当下能做的一步开始。"
      : `${result.recipe.label} offers an original editorial composition frame for this question, not a prediction. Begin with one step you can observe or choose now.`;
    return validateRecommendation(result.recipe, [...result.recipe.compositionIds], {
      language,
      intentionUnderstanding: understanding,
      recommendationReason: reason,
      culturalConnection: language === "zh"
        ? "历史文本层与现代编辑解读保持分开；这次推荐只提供一个可以观察和反思的角度。"
        : result.recipe.explanation,
      motifGuidance: language === "zh"
        ? result.recipe.motifGuidanceZh ?? `${result.recipe.label}的视觉素材是原创工作室隐喻，留出空间让你形成自己的理解。`
        : `The ${result.recipe.label.toLowerCase()} motifs are original studio metaphors that leave room for your own meaning.`,
      suggestedInscription: result.recipe.suggestedInscription,
      inscriptionMeaning: language === "zh"
        ? "这是本次阅读的原创个人题词，不是古代引文。"
        : "Original personal writing for this Reading, not an ancient quotation.",
      source: "mock-fallback",
      modernInterpretation: language === "zh" ? result.recipe.modernInterpretationZh : undefined,
      sourceAttribution: language === "zh" ? result.recipe.sourceAttributionZh : undefined,
    });
  }
}

export const intentionProvider: IntentionProvider = new MockIntentionProvider();

export function canUseRemoteRecommendation(env: { PROD?: boolean; VITE_API_BASE_URL?: string } = import.meta.env): boolean {
  return env.PROD !== true && Boolean(env.VITE_API_BASE_URL?.trim());
}

/** Uses one server request when configured; all failures use the deterministic catalog without retries. */
export async function recommendIntention(input: string): Promise<IntentionRecommendation> {
  const baseUrl = import.meta.env.VITE_API_BASE_URL?.trim();
  if (!canUseRemoteRecommendation() || !baseUrl) return intentionProvider.recommend(input);
  try {
    const response = await fetch(`${baseUrl.replace(/\/$/u, "")}/api/v1/talisman/recommend`, {
      body: JSON.stringify({ intention: input }),
      headers: { "Content-Type": "application/json" },
      method: "POST",
    });
    if (!response.ok) throw new Error("recommendation request failed");
    const payload = await response.json() as Record<string, unknown>;
    const recipeId = (payload.recipeId ?? payload.recipe_id) as string | undefined;
    const compositionIds = (payload.compositionIds ?? payload.composition_ids) as string[] | undefined;
    const recipe = culturalRecipes.find((item) => item.id === recipeId);
    if (!recipe || !compositionIds) throw new Error("recommendation recipe is not allowlisted");
    return validateRecommendation(recipe, compositionIds, {
      schemaVersion: (payload.schemaVersion ?? payload.schema_version) as IntentionRecommendation["schemaVersion"] | undefined,
      language: payload.language as GuidanceLanguage | undefined,
      intentionUnderstanding: (payload.intentionUnderstanding ?? payload.intention_understanding) as string | undefined,
      recommendationReason: (payload.recommendationReason ?? payload.recommendation_reason) as string | undefined,
      culturalConnection: (payload.culturalConnection ?? payload.cultural_connection) as string | undefined,
      motifGuidance: (payload.motifGuidance ?? payload.motif_guidance) as string | undefined,
      suggestedInscription: (payload.suggestedInscription ?? payload.suggested_inscription) as string | undefined,
      inscriptionMeaning: (payload.inscriptionMeaning ?? payload.inscription_meaning) as string | undefined,
      modernInterpretation: (payload.modernInterpretation ?? payload.modern_interpretation) as string | undefined,
      sourceAttribution: (payload.sourceAttribution ?? payload.source_attribution) as string | undefined,
      source: payload.source === "mock-fallback" ? "mock-fallback" : "openai_compatible",
    });
  } catch {
    return intentionProvider.recommend(input);
  }
}
