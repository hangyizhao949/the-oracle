/**
 * The UI talks to this boundary rather than importing backend details directly.
 * Batch 1 deliberately uses the mock adapter; a published-content adapter can
 * be wired here when the authenticated Reading flow is ready.
 */
export type TraditionKey =
  | "iching"
  | "alchemy_hermetic"
  | "tarot"
  | "nordic_runes_mythology"
  | "western_astrology";

export type PublishedCardSummary = {
  id: string;
  slug: string;
  title: string;
  tradition: TraditionKey;
};

export type CulturalApiAdapter = {
  listPublishedCards: () => Promise<PublishedCardSummary[]>;
};

export const mockApiAdapter: CulturalApiAdapter = {
  async listPublishedCards() {
    return [];
  },
};

export function createCulturalApiAdapter(): CulturalApiAdapter {
  // No network calls are made in Batch 1. Keep the seam explicit for later use.
  return mockApiAdapter;
}
