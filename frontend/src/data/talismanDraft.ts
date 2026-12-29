import type { IntentionRecommendation } from "./intentionProvider";

export const TALISMAN_STORAGE_KEY = "oracle:talisman-studio:v2";
export const TALISMAN_STUDIO_VERSION = 2 as const;

export type PersistedTalismanDraft = {
  version?: number;
  intention?: string;
  acceptedIntention?: string;
  recipeId?: string;
  compositionRecipeId?: string;
  guidance?: IntentionRecommendation;
  acceptedRecommendation?: IntentionRecommendation;
  [key: string]: unknown;
};

export function isRecommendationSnapshot(value: unknown): value is IntentionRecommendation {
  if (!value || typeof value !== "object") return false;
  const candidate = value as Partial<IntentionRecommendation>;
  return candidate.schemaVersion === "talisman-guidance-v1"
    && typeof candidate.recipeId === "string"
    && Array.isArray(candidate.compositionIds)
    && candidate.compositionIds.every((id) => typeof id === "string")
    && typeof candidate.classicalQuotation === "string"
    && typeof candidate.sourceAttribution === "string"
    && (candidate.source === "mock-fallback" || candidate.source === "openai_compatible");
}

/**
 * The accepted recommendation is the only cultural identity that may hydrate
 * a studio draft. `guidance` remains the legacy field for drafts written before
 * the snapshot name was introduced.
 */
export function getAcceptedRecommendation(draft: unknown): IntentionRecommendation | undefined {
  if (!draft || typeof draft !== "object") return undefined;
  const candidate = draft as PersistedTalismanDraft;
  if (isRecommendationSnapshot(candidate.acceptedRecommendation)) return candidate.acceptedRecommendation;
  if (isRecommendationSnapshot(candidate.guidance)) return candidate.guidance;
  return undefined;
}

export function readPersistedTalismanDraft(): PersistedTalismanDraft | null {
  try {
    const parsed = JSON.parse(window.localStorage.getItem(TALISMAN_STORAGE_KEY) ?? "null") as unknown;
    if (!parsed || typeof parsed !== "object") return null;
    const draft = parsed as PersistedTalismanDraft;
    return draft.version === TALISMAN_STUDIO_VERSION ? draft : null;
  } catch {
    return null;
  }
}
