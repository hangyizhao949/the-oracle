import { afterEach, describe, expect, it, vi } from "vitest";

import { canUseRemoteRecommendation, MockIntentionProvider, recommendIntention } from "./intentionProvider";

describe("MockIntentionProvider", () => {
  it("returns only known recipe and composition identifiers", () => {
    const recommendation = new MockIntentionProvider().recommend("Synthetic protection prompt");
    expect(recommendation.source).toBe("mock-fallback");
    expect(recommendation.recipeId).toBe("protection-gen-52");
    expect(recommendation.compositionIds).toEqual(["mountain-sanctuary", "quiet-shelter"]);
    expect(recommendation.explanation).toMatch(/editorial|composition/i);
  });

  it("keeps deterministic Chinese guidance content in the input language", () => {
    const result = new MockIntentionProvider().recommend("示例：稳定的感情");

    expect(result.language).toBe("zh");
    expect(result.culturalConnection).toContain("历史文本层");
    expect(result.motifGuidance).toContain("原创视觉");
    expect(result.inscriptionMeaning).toContain("古代引文");
    expect(result.modernInterpretation).toContain("当代编辑解读");
    expect(result.sourceAttribution).toContain("草稿/未审核");
    expect(result.suggestedInscription).not.toBe(result.classicalQuotation);
  });
});

afterEach(() => vi.restoreAllMocks());

describe("recommendIntention", () => {
  it("disables remote recommendations for production builds even when a URL is configured", () => {
    expect(canUseRemoteRecommendation({ PROD: true, VITE_API_BASE_URL: "https://example.invalid" })).toBe(false);
    expect(canUseRemoteRecommendation({ PROD: false, VITE_API_BASE_URL: "https://example.invalid" })).toBe(true);
  });

  it("falls back to the deterministic catalog when no API base is configured", async () => {
    const result = await recommendIntention("Synthetic growth prompt");
    expect(result.recipeId).toBe("growth-sheng-46");
    expect(result.source).toBe("mock-fallback");
  });

  it("rejects unknown server recipes and falls back safely", async () => {
    vi.stubEnv("VITE_API_BASE_URL", "http://api.test");
    vi.spyOn(globalThis, "fetch").mockResolvedValue(new Response(JSON.stringify({ recipe_id: "not-allowed", composition_ids: [] }), { status: 200 }));

    const result = await recommendIntention("Synthetic growth prompt");

    expect(result.recipeId).toBe("growth-sheng-46");
    expect(result.source).toBe("mock-fallback");
  });

  it("normalizes one structured server response without accepting provider provenance", async () => {
    vi.stubEnv("VITE_API_BASE_URL", "http://api.test");
    const fetchSpy = vi.spyOn(globalThis, "fetch").mockResolvedValue(new Response(JSON.stringify({
      schema_version: "talisman-guidance-v1",
      recipe_id: "patience-jian-53",
      composition_ids: ["long-journey", "still-waters"],
      language: "en",
      intention_understanding: "I hear the question.",
      recommendation_reason: "This is a specific rationale.",
      cultural_connection: "Historical and modern layers remain distinct.",
      motif_guidance: "The path motif leaves room for choice.",
      suggested_inscription: "Move with care",
      inscription_meaning: "Original personal writing.",
      classical_quotation: "Provider text must not replace canonical data.",
      source: "openai_compatible",
    }), { status: 200 }));

    const result = await recommendIntention("Synthetic patience prompt");

    expect(fetchSpy).toHaveBeenCalledTimes(1);
    expect(result.recipeId).toBe("patience-jian-53");
    expect(result.recommendationReason).toBe("This is a specific rationale.");
    expect(result.classicalQuotation).not.toBe("Provider text must not replace canonical data.");
    expect(result.source).toBe("openai_compatible");
  });
});
