import { publicAssetPath } from "./publicAsset";

export type PaletteKey = "cinnabar" | "celadon" | "ink" | "midnight" | "dawn";
export type CompositionKey = "scroll" | "seal" | "flow";

export type LayerKey = "material" | "background" | "wash" | "primary" | "supporting" | "foreground" | "cultural" | "inscription" | "seal";

/** The single logical coordinate system shared by the live SVG and PNG export. */
export const ARTWORK_WIDTH = 900;
export const ARTWORK_HEIGHT = 1200;

export type Palette = {
  key: PaletteKey;
  label: string;
  colors: { paper: string; wash: string; ink: string; accent: string };
};

export type Composition = {
  key: CompositionKey;
  label: string;
  description: string;
  primary: { x: number; y: number; scale: number };
  inscription: { x: number; y: number; rotation: number };
  seal: { x: number; y: number };
};

export const palettes: Palette[] = [
  { key: "cinnabar", label: "Cinnabar", colors: { paper: "#F1E6D0", wash: "#A33D32", ink: "#73332B", accent: "#B69A65" } },
  { key: "celadon", label: "Celadon", colors: { paper: "#E3E9DC", wash: "#A6B7A2", ink: "#304E43", accent: "#567C6A" } },
  { key: "ink", label: "Ink", colors: { paper: "#F0EDE5", wash: "#B5B2A8", ink: "#292E2C", accent: "#646A64" } },
  { key: "midnight", label: "Midnight", colors: { paper: "#263745", wash: "#465E72", ink: "#C5AD7C", accent: "#9DAFBB" } },
  { key: "dawn", label: "Dawn", colors: { paper: "#F2E5DB", wash: "#D2AAA0", ink: "#79534E", accent: "#B87F70" } },
];

export const compositions: Composition[] = [
  { key: "scroll", label: "The Scroll", description: "A vertical ascent with the inscription carried upward.", primary: { x: 50, y: 51, scale: 1.05 }, inscription: { x: 50, y: 18, rotation: -4 }, seal: { x: 77, y: 82 } },
  { key: "seal", label: "The Seal", description: "A centered circular field for a compact talismanic mark.", primary: { x: 50, y: 50, scale: 0.82 }, inscription: { x: 50, y: 14, rotation: 0 }, seal: { x: 50, y: 84 } },
  { key: "flow", label: "The Flow", description: "An asymmetric current with negative space for a personal gesture.", primary: { x: 59, y: 51, scale: 0.95 }, inscription: { x: 27, y: 28, rotation: 8 }, seal: { x: 19, y: 80 } },
];

export const growthLayers: { key: LayerKey; label: string; description: string }[] = [
  { key: "material", label: "Material & background", description: "Paper field and restrained textile grain." },
  { key: "background", label: "Background artwork", description: "Independent mineral-pigment environment when supplied." },
  { key: "wash", label: "Ink-wash layer", description: "Translucent brushwork with natural pigment density." },
  { key: "primary", label: "Primary illustration", description: "Independent bamboo or mountain artwork when supplied." },
  { key: "supporting", label: "Supporting motifs", description: "Independent supporting forms and restrained fallback marks." },
  { key: "foreground", label: "Foreground artwork", description: "Independent brush or pigment detail above the primary form." },
  { key: "cultural", label: "Cultural symbol", description: "The active recipe's symbol and six-line structure, rendered programmatically." },
  { key: "inscription", label: "Classical inscription", description: "The active recipe's draft historical quotation, kept separate from personal text." },
  { key: "seal", label: "Personal seal", description: "A contemporary user-provided mark." },
];

export const growthDefaults = {
  palette: "celadon" as PaletteKey,
  composition: "scroll" as CompositionKey,
  inscription: "地中生木，升；君子以順德，積小以高大。",
  seal: "G",
};

export type GrowthAsset = {
  id: string;
  file: string | null;
  format: "png" | "svg" | "webp" | "inline-svg";
  nativeDimensions: { width: number; height: number };
  viewBox: string | null;
  semanticColorRole: "material" | "background" | "wash" | "primary" | "supporting" | "foreground";
  recoloring: "original-or-grayscale-alpha" | "semantic-mask" | "currentColor" | "none";
  channelMap?: { ink?: string; wash?: string; accent?: string };
  anchor: { x: number; y: number };
  scale: { min: number; max: number };
  opacity: { min: number; max: number; default: number };
  zIndex: number;
  allowedZones: string[];
  source: string | null;
  rights: string;
  status: "placeholder" | "approved";
};

export type GrowthAssetPlacement = {
  x?: number;
  y?: number;
  scale?: number;
  opacity?: number;
  rotation?: number;
  zIndex?: number;
};

const suppliedGrowthAsset = (asset: Omit<GrowthAsset, "file" | "status" | "source" | "rights"> & { directory: string; filename?: string }): GrowthAsset => ({
  ...asset,
  file: publicAssetPath(`/assets/talisman/growth/${asset.directory}/${asset.filename ?? `${asset.id}.png`}`),
  source: "User-supplied AI-generated/procedurally prepared MVP test asset; source sheet provenance recorded in README.txt",
  rights: "Approved for internal prototype integration only; commercial clearance and visual QA incomplete",
  status: "approved",
});

export const growthAssetManifest: Record<string, GrowthAsset> & {
  growth_primary_fixture: GrowthAsset;
  bamboo_001: GrowthAsset;
  mountain_001: GrowthAsset;
  wash_001: GrowthAsset;
  paper_001: GrowthAsset;
} = {
  growth_primary_fixture: {
    id: "growth_primary_fixture",
    file: null,
    format: "inline-svg",
    nativeDimensions: { width: 420, height: 540 },
    viewBox: "0 0 420 540",
    semanticColorRole: "primary",
    recoloring: "currentColor",
    allowedZones: ["primary"],
    scale: { min: 0.72, max: 1.25 },
    opacity: { min: 0, max: 1, default: 1 },
    anchor: { x: 0.5, y: 0.5 },
    zIndex: 30,
    status: "placeholder",
    source: null,
    rights: "Pending approved production artwork",
    channelMap: { ink: "var(--growth-ink)", accent: "var(--growth-accent)" },
  },
  bamboo_001: suppliedGrowthAsset({ id: "bamboo_001", directory: "illustrations", format: "png", nativeDimensions: { width: 783, height: 1086 }, viewBox: null, semanticColorRole: "primary", recoloring: "original-or-grayscale-alpha", anchor: { x: 0.5, y: 0.5 }, scale: { min: 0.72, max: 1.25 }, opacity: { min: 0, max: 1, default: 1 }, zIndex: 30, allowedZones: ["primary"] }),
  mountain_001: suppliedGrowthAsset({ id: "mountain_001", directory: "illustrations", format: "png", nativeDimensions: { width: 790, height: 243 }, viewBox: null, semanticColorRole: "primary", recoloring: "original-or-grayscale-alpha", anchor: { x: 0.5, y: 0.5 }, scale: { min: 0.72, max: 1.25 }, opacity: { min: 0, max: 1, default: 1 }, zIndex: 30, allowedZones: ["primary"] }),
  wash_001: suppliedGrowthAsset({ id: "wash_001", directory: "washes", format: "png", nativeDimensions: { width: 780, height: 294 }, viewBox: null, semanticColorRole: "wash", recoloring: "semantic-mask", anchor: { x: 0.5, y: 0.5 }, scale: { min: 0.8, max: 1.2 }, opacity: { min: 0, max: 1, default: 0.8 }, zIndex: 20, allowedZones: ["background", "wash", "foreground"] }),
  paper_001: suppliedGrowthAsset({ id: "paper_001", directory: "textures", format: "png", nativeDimensions: { width: 900, height: 1200 }, viewBox: null, semanticColorRole: "material", recoloring: "original-or-grayscale-alpha", anchor: { x: 0.5, y: 0.5 }, scale: { min: 1, max: 1 }, opacity: { min: 0, max: 1, default: 1 }, zIndex: 0, allowedZones: ["material"] }),
};

// Batch 2 assets are kept in a separate directory so the original studio files
// remain recoverable. Stable recipe IDs below intentionally point at the supplied
// files, preserving existing compositions and local drafts.
const batch2Asset = (id: string, filename: string, nativeDimensions: { width: number; height: number }, semanticColorRole: GrowthAsset["semanticColorRole"], options: Partial<Pick<GrowthAsset, "recoloring" | "anchor" | "scale" | "opacity" | "zIndex">> = {}): GrowthAsset => ({
  id,
  file: publicAssetPath(`/assets/talisman/batch2/${filename}`),
  format: "png",
  nativeDimensions,
  viewBox: null,
  semanticColorRole,
  recoloring: options.recoloring ?? (semanticColorRole === "wash" ? "semantic-mask" : "original-or-grayscale-alpha"),
  anchor: options.anchor ?? { x: 0.5, y: 0.5 },
  scale: options.scale ?? { min: 0.32, max: 1.25 },
  opacity: options.opacity ?? { min: 0, max: 1, default: semanticColorRole === "wash" ? 0.72 : 1 },
  zIndex: options.zIndex ?? ({ material: 0, background: 10, wash: 20, supporting: 25, primary: 30, foreground: 40 }[semanticColorRole] ?? 20),
  allowedZones: [semanticColorRole],
  source: "User-supplied AI-generated/procedurally prepared MVP asset package; see oracle_batch2_assets.zip manifest and README.txt",
  rights: "Prototype/unreviewed; no commercial or cultural approval asserted",
  status: "approved",
});

const batch2Assets: GrowthAsset[] = [
  batch2Asset("crane_001", "crane_001.png", { width: 570, height: 710 }, "primary"),
  batch2Asset("deer_001", "deer_001.png", { width: 460, height: 620 }, "primary"),
  batch2Asset("koi_001", "koi_001.png", { width: 456, height: 545 }, "primary"),
  batch2Asset("birds_001", "birds_001.png", { width: 530, height: 404 }, "supporting"),
  batch2Asset("butterfly_001", "butterfly_001.png", { width: 430, height: 370 }, "primary"),
  batch2Asset("moon_001", "moon_001.png", { width: 550, height: 530 }, "background"),
  batch2Asset("sunrise_001", "sunrise_001.png", { width: 846, height: 490 }, "background"),
  batch2Asset("cloud_001", "cloud_001.png", { width: 760, height: 420 }, "wash"),
  batch2Asset("mist_001", "mist_001.png", { width: 766, height: 464 }, "wash"),
  batch2Asset("distant_mountain_001", "distant_mountain_001.png", { width: 775, height: 280 }, "background"),
  batch2Asset("near_mountain_001", "near_mountain_001.png", { width: 756, height: 325 }, "background"),
  batch2Asset("rocks_001", "rocks_001.png", { width: 750, height: 330 }, "supporting"),
  batch2Asset("flowing_water_001", "flowing_water_001.png", { width: 756, height: 280 }, "background"),
  batch2Asset("water_surface_001", "water_surface_001.png", { width: 760, height: 290 }, "background"),
  batch2Asset("waterfall_001", "waterfall_001.png", { width: 746, height: 384 }, "background"),
  batch2Asset("pine_001", "pine_001.png", { width: 610, height: 500 }, "supporting"),
  batch2Asset("plum_001", "plum_001.png", { width: 500, height: 485 }, "primary"),
  batch2Asset("orchid_001", "orchid_001.png", { width: 486, height: 480 }, "primary"),
  batch2Asset("lotus_001", "lotus_001.png", { width: 470, height: 489 }, "primary"),
  batch2Asset("ginkgo_001", "ginkgo_001.png", { width: 380, height: 470 }, "supporting"),
  batch2Asset("willow_001", "willow_001.png", { width: 450, height: 604 }, "supporting"),
  batch2Asset("young_shoots_001", "young_shoots_001.png", { width: 366, height: 474 }, "primary"),
  batch2Asset("celadon_wash_001", "celadon_wash_001.png", { width: 510, height: 450 }, "wash"),
  batch2Asset("ink_wash_001", "ink_wash_001.png", { width: 500, height: 450 }, "wash"),
  batch2Asset("dawn_wash_001", "dawn_wash_001.png", { width: 516, height: 450 }, "wash"),
  batch2Asset("gold_accents_001", "gold_accents_001.png", { width: 355, height: 470 }, "foreground"),
  batch2Asset("xuan_paper_001", "xuan_paper_001.png", { width: 900, height: 1200 }, "material", { scale: { min: 1, max: 1 }, opacity: { min: 0, max: 1, default: 0.18 }, zIndex: 1 }),
  batch2Asset("aged_paper_001", "aged_paper_001.png", { width: 900, height: 1200 }, "material", { scale: { min: 1, max: 1 }, opacity: { min: 0, max: 1, default: 0.18 }, zIndex: 1 }),
  batch2Asset("silk_001", "silk_001.png", { width: 900, height: 1200 }, "material", { scale: { min: 1, max: 1 }, opacity: { min: 0, max: 1, default: 0.18 }, zIndex: 1 }),
];

for (const asset of batch2Assets) growthAssetManifest[asset.id] = asset;

// Stable recipe aliases. The new package deliberately replaces the contaminated
// mountain/wash crops without changing recipe IDs or saved draft references.
growthAssetManifest.mountain_001 = { ...growthAssetManifest.distant_mountain_001, id: "mountain_001", file: publicAssetPath("/assets/talisman/growth/illustrations/mountain_001.png"), semanticColorRole: "background", zIndex: 10 };
growthAssetManifest.wash_001 = { ...growthAssetManifest.ink_wash_001, id: "wash_001", file: publicAssetPath("/assets/talisman/growth/washes/wash_001.png"), semanticColorRole: "wash", zIndex: 20 };
growthAssetManifest.paper_001 = { ...growthAssetManifest.xuan_paper_001, id: "paper_001", file: publicAssetPath("/assets/talisman/growth/textures/paper_001.png"), semanticColorRole: "material" };
growthAssetManifest["auspicious-clouds_001"] = { ...growthAssetManifest.cloud_001, id: "auspicious-clouds_001" };
growthAssetManifest["clouds_001"] = { ...growthAssetManifest.cloud_001, id: "clouds_001" };
growthAssetManifest["branch_001"] = { ...growthAssetManifest.willow_001, id: "branch_001" };
growthAssetManifest["plants_001"] = { ...growthAssetManifest.young_shoots_001, id: "plants_001" };
growthAssetManifest["ripples_001"] = { ...growthAssetManifest.water_surface_001, id: "ripples_001" };
growthAssetManifest["morning-light_001"] = { ...growthAssetManifest.sunrise_001, id: "morning-light_001" };
growthAssetManifest["plum-blossom_001"] = { ...growthAssetManifest.plum_001, id: "plum-blossom_001" };
growthAssetManifest["young-shoots_001"] = { ...growthAssetManifest.young_shoots_001, id: "young-shoots_001" };
growthAssetManifest["distant-mountain_001"] = { ...growthAssetManifest.distant_mountain_001, id: "distant-mountain_001" };
growthAssetManifest["near-mountain_001"] = { ...growthAssetManifest.near_mountain_001, id: "near-mountain_001" };
growthAssetManifest["flowing-water_001"] = { ...growthAssetManifest.flowing_water_001, id: "flowing-water_001" };
growthAssetManifest["water-surface_001"] = { ...growthAssetManifest.water_surface_001, id: "water-surface_001" };
growthAssetManifest["willow_001"] = { ...growthAssetManifest.willow_001, id: "willow_001" };
growthAssetManifest["celadon-wash_001"] = { ...growthAssetManifest.celadon_wash_001, id: "celadon-wash_001" };
growthAssetManifest["ink-wash_001"] = { ...growthAssetManifest.ink_wash_001, id: "ink-wash_001" };
growthAssetManifest["dawn-wash_001"] = { ...growthAssetManifest.dawn_wash_001, id: "dawn-wash_001" };
growthAssetManifest["xuan-paper_001"] = { ...growthAssetManifest.xuan_paper_001, id: "xuan-paper_001" };
growthAssetManifest["aged-paper_001"] = { ...growthAssetManifest.aged_paper_001, id: "aged-paper_001" };

export function getPalette(key: PaletteKey) {
  return palettes.find((palette) => palette.key === key) ?? palettes[1];
}

export function getComposition(key: CompositionKey) {
  return compositions.find((composition) => composition.key === key) ?? compositions[0];
}
