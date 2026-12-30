import { publicAssetPath } from "./publicAsset";

export type ArtworkStatus = "conceptual" | "placeholder" | "approved";
export type ArtworkVisualLanguage = "neutral" | "tradition-specific";
export type ArtworkProvenance = "original-conceptual" | "user-supplied-ai-concept" | "unknown";
export type ArtworkApproval = "prototype-approved" | "pending";

export type ArtworkManifestEntry = {
  id: string;
  path: string | null;
  intendedFor: string;
  status: ArtworkStatus;
  source: string | null;
  rights: string;
  tradition: string | null;
  card: string | null;
  desktopFocalPoint: string;
  mobileFocalPoint: string;
  visualLanguage: ArtworkVisualLanguage;
  provenance: ArtworkProvenance;
  approval: ArtworkApproval;
  mobilePath?: string | null;
};

const placeholder = (entry: Omit<ArtworkManifestEntry, "path" | "status" | "source" | "rights" | "visualLanguage" | "provenance" | "approval">, visualLanguage: ArtworkVisualLanguage = "neutral"): ArtworkManifestEntry => ({
  ...entry,
  path: null,
  status: "placeholder",
  source: null,
  rights: "Pending approval",
  visualLanguage,
  provenance: "unknown",
  approval: "pending",
});

const suppliedPrototype = (entry: Omit<ArtworkManifestEntry, "status" | "source" | "rights" | "visualLanguage" | "provenance" | "approval">): ArtworkManifestEntry => ({
  ...entry,
  status: "approved",
  source: "User-supplied AI-generated/procedurally prepared MVP test asset",
  rights: "Approved for internal prototype integration only; commercial clearance and visual QA incomplete",
  visualLanguage: "tradition-specific",
  provenance: "user-supplied-ai-concept",
  approval: "prototype-approved",
});

export const artworkManifest: Record<string, ArtworkManifestEntry> = {
  hero_environment: {
    id: "hero_environment",
    path: publicAssetPath("/assets/brand/home-hero-background.webp"),
    mobilePath: publicAssetPath("/assets/brand/home-hero-background.webp"),
    intendedFor: "Home / hero environment",
    status: "approved",
    source: "User-supplied AI-generated conceptual artwork",
    rights: "Approved for prototype use only; not historical artwork",
    tradition: null,
    card: null,
    desktopFocalPoint: "center center",
    mobileFocalPoint: "center center",
    visualLanguage: "neutral",
    provenance: "user-supplied-ai-concept",
    approval: "prototype-approved",
  },
  manuscript_environment: {
    id: "manuscript_environment",
    path: publicAssetPath("/assets/atmosphere/manuscript-environment.webp"),
    mobilePath: publicAssetPath("/assets/atmosphere/manuscript-environment.webp"),
    intendedFor: "Ask / manuscript environment",
    status: "approved",
    source: "User-supplied AI-generated conceptual artwork",
    rights: "Approved for prototype use only; not historical artwork",
    tradition: null,
    card: null,
    desktopFocalPoint: "center center",
    mobileFocalPoint: "58% center",
    visualLanguage: "neutral",
    provenance: "user-supplied-ai-concept",
    approval: "prototype-approved",
  },
  manuscript_corridor: placeholder({ id: "manuscript_corridor", intendedFor: "Draw / manuscript corridor", tradition: null, card: null, desktopFocalPoint: "center center", mobileFocalPoint: "center center" }),
  unfolding_scroll: placeholder({ id: "unfolding_scroll", intendedFor: "Draw / unfolding scroll foreground", tradition: null, card: null, desktopFocalPoint: "center center", mobileFocalPoint: "center center" }),
  reveal_environment: placeholder({ id: "reveal_environment", intendedFor: "Reveal / manuscript environment", tradition: null, card: null, desktopFocalPoint: "center center", mobileFocalPoint: "center center" }),
  unified_card_back: placeholder({ id: "unified_card_back", intendedFor: "Reveal / neutral card back", tradition: null, card: null, desktopFocalPoint: "center center", mobileFocalPoint: "center center" }),
  mountain_card_art: placeholder({ id: "mountain_card_art", intendedFor: "Reveal / Reading / The Mountain artwork", tradition: "I Ching", card: "The Mountain", desktopFocalPoint: "center center", mobileFocalPoint: "center center" }, "tradition-specific"),
  emerald_tablet_card_art: placeholder({ id: "emerald_tablet_card_art", intendedFor: "Reveal / Reading / The Emerald Tablet artwork", tradition: "Alchemy / Hermetic", card: "The Emerald Tablet", desktopFocalPoint: "center center", mobileFocalPoint: "center center" }, "tradition-specific"),
  the_star_card_art: placeholder({ id: "the_star_card_art", intendedFor: "Reveal / Reading / The Star artwork", tradition: "Tarot", card: "The Star", desktopFocalPoint: "center center", mobileFocalPoint: "center center" }, "tradition-specific"),
  growth_primary_fixture: placeholder({ id: "growth_primary_fixture", intendedFor: "Studio Lab / Growth primary illustration", tradition: "I Ching", card: "Growth (Sheng / Hexagram 46)", desktopFocalPoint: "center center", mobileFocalPoint: "center center" }, "tradition-specific"),
  growth_bamboo_001: suppliedPrototype({ id: "growth_bamboo_001", path: publicAssetPath("/assets/talisman/growth/illustrations/bamboo_001.png"), intendedFor: "Studio Lab / Growth primary ink-wash illustration", tradition: "I Ching", card: "Growth (Sheng / Hexagram 46)", desktopFocalPoint: "center center", mobileFocalPoint: "center center" }),
  growth_mountain_001: suppliedPrototype({ id: "growth_mountain_001", path: publicAssetPath("/assets/talisman/growth/illustrations/mountain_001.png"), intendedFor: "Studio Lab / Growth mountain ink-wash illustration", tradition: "I Ching", card: "Growth (Sheng / Hexagram 46)", desktopFocalPoint: "center center", mobileFocalPoint: "center center" }),
  growth_wash_001: suppliedPrototype({ id: "growth_wash_001", path: publicAssetPath("/assets/talisman/growth/washes/wash_001.png"), intendedFor: "Studio Lab / Growth translucent mineral wash", tradition: "I Ching", card: "Growth (Sheng / Hexagram 46)", desktopFocalPoint: "center center", mobileFocalPoint: "center center" }),
  growth_paper_001: suppliedPrototype({ id: "growth_paper_001", path: publicAssetPath("/assets/talisman/growth/textures/paper_001.png"), intendedFor: "Studio Lab / Growth paper texture", tradition: "I Ching", card: "Growth (Sheng / Hexagram 46)", desktopFocalPoint: "center center", mobileFocalPoint: "center center" }),
};

const pendingStudioAssets: Array<[string, string]> = [
  ["pine_001", "Pine illustration"], ["plum-blossom_001", "Plum blossom illustration"], ["orchid_001", "Orchid illustration"], ["lotus_001", "Lotus illustration"], ["ginkgo_001", "Ginkgo illustration"], ["willow_001", "Willow illustration"], ["young-shoots_001", "Young shoots illustration"],
  ["distant-mountain_001", "Distant mountain illustration"], ["near-mountain_001", "Near mountain illustration"], ["rocks_001", "Rock illustration"], ["flowing-water_001", "Flowing water illustration"], ["water-surface_001", "Water surface illustration"], ["waterfall_001", "Waterfall illustration"],
  ["moon_001", "Moon illustration"], ["sunrise_001", "Sunrise illustration"], ["auspicious-clouds_001", "Cloud illustration"], ["mist_001", "Mist wash"], ["crane_001", "Crane illustration"], ["deer_001", "Deer illustration"], ["koi_001", "Koi illustration"], ["birds_001", "Birds illustration"], ["butterfly_001", "Butterfly illustration"], ["branch_001", "Branch illustration"], ["plants_001", "Plants illustration"], ["ripples_001", "Water ripples"], ["clouds_001", "Cloud study"], ["morning-light_001", "Morning light wash"],
  ["celadon-wash_001", "Celadon wash"], ["ink-wash_001", "Ink wash"], ["dawn-wash_001", "Dawn wash"], ["gold-accents_001", "Gold accent layer"], ["xuan-paper_001", "Xuan paper material"], ["aged-paper_001", "Aged paper material"], ["silk_001", "Silk material"],
];

for (const [id, label] of pendingStudioAssets) {
  artworkManifest[id] = placeholder({ id, intendedFor: `Talisman Studio / ${label}`, tradition: null, card: null, desktopFocalPoint: "center center", mobileFocalPoint: "center center" });
}

const batch2ArtworkFiles: Record<string, string> = {
  crane_001: "crane_001.png", deer_001: "deer_001.png", koi_001: "koi_001.png", birds_001: "birds_001.png", butterfly_001: "butterfly_001.png",
  moon_001: "moon_001.png", sunrise_001: "sunrise_001.png", mist_001: "mist_001.png", distant_mountain_001: "distant_mountain_001.png", near_mountain_001: "near_mountain_001.png",
  rocks_001: "rocks_001.png", flowing_water_001: "flowing_water_001.png", water_surface_001: "water_surface_001.png", waterfall_001: "waterfall_001.png",
  pine_001: "pine_001.png", plum_001: "plum_001.png", orchid_001: "orchid_001.png", lotus_001: "lotus_001.png", ginkgo_001: "ginkgo_001.png", willow_001: "willow_001.png", young_shoots_001: "young_shoots_001.png",
  celadon_wash_001: "celadon_wash_001.png", ink_wash_001: "ink_wash_001.png", dawn_wash_001: "dawn_wash_001.png", gold_accents_001: "gold_accents_001.png", xuan_paper_001: "xuan_paper_001.png", aged_paper_001: "aged_paper_001.png", silk_001: "silk_001.png", cloud_001: "cloud_001.png",
};
for (const [id, filename] of Object.entries(batch2ArtworkFiles)) {
  artworkManifest[id] = {
    ...(artworkManifest[id] ?? placeholder({ id, intendedFor: `Talisman Studio / ${id}`, tradition: null, card: null, desktopFocalPoint: "center center", mobileFocalPoint: "center center" })),
    path: publicAssetPath(`/assets/talisman/batch2/${filename}`),
    status: "approved",
    source: "User-supplied AI-generated/procedurally prepared MVP asset package; see bundled manifest and README.txt",
    rights: "Prototype/unreviewed; no commercial or cultural approval asserted",
    provenance: "user-supplied-ai-concept",
    approval: "prototype-approved",
  };
}
const recipeArtworkAliases: Record<string, string> = {
  "distant-mountain_001": "distant_mountain_001", "near-mountain_001": "near_mountain_001", "flowing-water_001": "flowing_water_001", "water-surface_001": "water_surface_001", "young-shoots_001": "young_shoots_001", "plum-blossom_001": "plum_001", "auspicious-clouds_001": "cloud_001", "clouds_001": "cloud_001", "branch_001": "willow_001", "plants_001": "young_shoots_001", "ripples_001": "water_surface_001", "morning-light_001": "sunrise_001", "celadon-wash_001": "celadon_wash_001", "ink-wash_001": "ink_wash_001", "dawn-wash_001": "dawn_wash_001", "xuan-paper_001": "xuan_paper_001", "aged-paper_001": "aged_paper_001",
};
for (const [alias, sourceId] of Object.entries(recipeArtworkAliases)) {
  const source = artworkManifest[sourceId];
  if (source) artworkManifest[alias] = { ...source, id: alias, intendedFor: `Talisman Studio / ${alias}` };
}

export function getArtwork(assetId: string) {
  const asset = artworkManifest[assetId];
  if (!asset) throw new Error(`Unknown artwork asset: ${assetId}`);
  return asset;
}
