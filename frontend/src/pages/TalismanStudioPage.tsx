import { useEffect, useMemo, useRef, useState } from "react";
import { useLocation, useNavigate } from "react-router-dom";

import { GrowthArtwork } from "../components/talisman/GrowthArtwork";
import { JourneyNav } from "../components/talisman/JourneyNav";
import { BilingualText } from "../components/ui/BilingualText";
import {
  defaultPersonalSeal,
  normalizeSealText,
  type PersonalSealConfig,
} from "../components/talisman/PersonalSeal";
import {
  artisticCompositions,
  culturalRecipes,
  getCompositionRecipe,
  recommendRecipe,
} from "../data/culturalRecipes";
import {
  recommendIntention,
  type IntentionRecommendation,
} from "../data/intentionProvider";
import {
  getAcceptedRecommendation,
  readPersistedTalismanDraft,
  TALISMAN_STORAGE_KEY,
  TALISMAN_STUDIO_VERSION,
} from "../data/talismanDraft";
import {
  ARTWORK_HEIGHT,
  ARTWORK_WIDTH,
  compositions,
  getPalette,
  growthAssetManifest,
  growthDefaults,
  palettes,
  type CompositionKey,
  type GrowthAssetPlacement,
  type PaletteKey,
} from "../data/talismanLab";

type StudioConfig = {
  version: typeof TALISMAN_STUDIO_VERSION;
  palette: PaletteKey;
  composition: CompositionKey;
  primaryAssetId: string;
  backgroundAssetId: string;
  supportingAssetId: string;
  foregroundAssetId: string;
  supportingWash: boolean;
  inscription: string;
  seal: PersonalSealConfig;
  primaryPlacement: Required<GrowthAssetPlacement>;
  assetPlacements: Record<string, GrowthAssetPlacement>;
  hiddenAssetIds: string[];
  inscriptionPlacement: {
    x: number;
    y: number;
    rotation: number;
    orientation: "horizontal" | "vertical";
    fontSize: number;
    maxWidth: number;
  };
  intention: string;
  acceptedIntention?: string;
  recipeId: string;
  compositionRecipeId: string;
  recommendationSource: "mock-fallback" | "openai_compatible";
  guidance?: IntentionRecommendation;
  acceptedRecommendation?: IntentionRecommendation;
};
const initialConfig: StudioConfig = {
  version: TALISMAN_STUDIO_VERSION,
  palette: growthDefaults.palette,
  composition: growthDefaults.composition,
  primaryAssetId: "bamboo_001",
  backgroundAssetId: "mountain_001",
  supportingAssetId: "rocks_001",
  foregroundAssetId: "wash_001",
  supportingWash: true,
  inscription: "",
  seal: { ...defaultPersonalSeal, x: 0.79, y: 0.86, size: 0.92 },
  primaryPlacement: { x: 0.3, y: 0.57, scale: 0.84, opacity: 0.96, rotation: 0, zIndex: 30 },
  assetPlacements: {
    bamboo_001: { x: 0.3, y: 0.57, scale: 0.84, opacity: 0.96, rotation: 0, zIndex: 30 },
  },
  hiddenAssetIds: [],
  inscriptionPlacement: { x: 0.66, y: 0.2, rotation: -3, orientation: "vertical", fontSize: 21, maxWidth: 260 },
  intention: "",
  recipeId: "growth-sheng-46",
  compositionRecipeId: "steady-growth",
  recommendationSource: "mock-fallback",
};

function normalizeSavedSeal(value: unknown): PersonalSealConfig {
  if (typeof value === "string")
    return { ...defaultPersonalSeal, text: normalizeSealText(value) };
  if (!value || typeof value !== "object") return defaultPersonalSeal;
  const saved = value as Partial<PersonalSealConfig>;
  return {
    ...defaultPersonalSeal,
    ...saved,
    text: normalizeSealText(
      typeof saved.text === "string" ? saved.text : defaultPersonalSeal.text,
    ),
    layout: saved.layout === "single-line" || saved.layout === "multiline" || saved.layout === "auto"
      ? saved.layout
      : defaultPersonalSeal.layout,
    size: Number.isFinite(saved.size)
      ? Math.max(0.65, Math.min(1.35, Number(saved.size)))
      : defaultPersonalSeal.size,
    x: Number.isFinite(saved.x)
      ? Math.max(0.08, Math.min(0.92, Number(saved.x)))
      : defaultPersonalSeal.x,
    y: Number.isFinite(saved.y)
      ? Math.max(0.08, Math.min(0.92, Number(saved.y)))
      : defaultPersonalSeal.y,
  };
}

function withCompositionDefaults(
  draft: StudioConfig,
  recommendation: IntentionRecommendation,
  compositionId = recommendation.compositionIds[0],
): StudioConfig {
  const composition = getCompositionRecipe(compositionId) ?? artisticCompositions[0];
  const [primaryAssetId, backgroundAssetId, supportingAssetId, foregroundAssetId] = composition.assetIds;
  return {
    ...draft,
    recipeId: recommendation.recipeId,
    compositionRecipeId: composition.id,
    recommendationSource: recommendation.source,
    guidance: recommendation,
    acceptedRecommendation: recommendation,
    primaryAssetId,
    backgroundAssetId: backgroundAssetId ?? primaryAssetId,
    supportingAssetId: supportingAssetId ?? backgroundAssetId ?? primaryAssetId,
    foregroundAssetId: foregroundAssetId ?? supportingAssetId ?? backgroundAssetId ?? primaryAssetId,
    inscription: draft.inscription.trim() || recommendation.suggestedInscription,
    assetPlacements: { ...composition.scene.assetPlacements },
    hiddenAssetIds: [],
    inscriptionPlacement: { ...composition.scene.inscription },
    primaryPlacement: {
      ...initialConfig.primaryPlacement,
      ...(composition.scene.assetPlacements[primaryAssetId] ?? {}),
    },
  };
}

function loadDraft(): StudioConfig {
  const saved = readPersistedTalismanDraft() as (Partial<StudioConfig> & { seal?: unknown }) | null;
  if (!saved) return initialConfig;
  const merged: StudioConfig = {
    ...initialConfig,
    ...saved,
    seal: normalizeSavedSeal(saved.seal),
    primaryPlacement: { ...initialConfig.primaryPlacement, ...saved.primaryPlacement },
    assetPlacements: { ...initialConfig.assetPlacements, ...(saved.assetPlacements ?? {}) },
    hiddenAssetIds: Array.isArray(saved.hiddenAssetIds) ? saved.hiddenAssetIds : initialConfig.hiddenAssetIds,
    inscriptionPlacement: { ...initialConfig.inscriptionPlacement, ...(saved.inscriptionPlacement ?? {}) },
  };

  const accepted = getAcceptedRecommendation(saved);
  const acceptedRecipe = accepted && culturalRecipes.find((recipe) => recipe.id === accepted.recipeId);
  const canonicalAccepted = accepted && acceptedRecipe
    ? { ...accepted, compositionIds: [...acceptedRecipe.compositionIds] }
    : undefined;
  if (canonicalAccepted && acceptedRecipe) {
    const storedComposition = getCompositionRecipe(merged.compositionRecipeId);
    const compositionIsAllowed = storedComposition
      && canonicalAccepted.compositionIds.includes(storedComposition.id)
      && storedComposition.recipeId === acceptedRecipe.id;
    const roleAssets = [
      merged.primaryAssetId,
      merged.backgroundAssetId,
      merged.supportingAssetId,
      merged.foregroundAssetId,
    ];
    const roleAssetsAreAllowed = Boolean(storedComposition)
      && roleAssets.every((assetId) => storedComposition?.assetIds.includes(assetId));
    // Preserve user artwork edits when the composition is still allowed. Only
    // identity and invalid composition metadata are reconciled from the snapshot.
    if (compositionIsAllowed && roleAssetsAreAllowed) {
      return {
        ...merged,
        intention: merged.intention.trim() || canonicalAccepted.intentionUnderstanding,
        acceptedIntention: merged.acceptedIntention || merged.intention,
        recipeId: acceptedRecipe.id,
        recommendationSource: canonicalAccepted.source,
        guidance: canonicalAccepted,
        acceptedRecommendation: canonicalAccepted,
      };
    }
    return withCompositionDefaults(
      { ...merged, intention: merged.intention.trim() || canonicalAccepted.intentionUnderstanding, acceptedIntention: merged.acceptedIntention || merged.intention },
      canonicalAccepted,
      canonicalAccepted.compositionIds[0],
    );
  }

  if (!merged.intention.trim()) return merged;
  const recommendation = recommendRecipe(merged.intention).recipe;
  if (recommendation.id === merged.recipeId && recommendation.compositionIds.includes(merged.compositionRecipeId))
    return merged;
  return withCompositionDefaults(merged, {
    schemaVersion: "talisman-guidance-v1",
    recipeId: recommendation.id,
    compositionIds: [...recommendation.compositionIds],
    explanation: recommendation.explanation,
    suggestedInscription: recommendation.suggestedInscription,
    inscriptionMeaning: "Original personal writing for this Reading, not an ancient quotation.",
    intentionUnderstanding: "",
    recommendationReason: recommendation.explanation,
    culturalConnection: recommendation.modernInterpretation,
    motifGuidance: recommendation.explanation,
    language: "en",
    classicalQuotation: recommendation.classicalQuotation,
    sourceAttribution: recommendation.sourceAttribution,
    modernInterpretation: recommendation.modernInterpretation,
    source: "mock-fallback",
  }, recommendation.compositionIds[0]);
}

export async function inlineSvgImages(svg: SVGSVGElement): Promise<void> {
  await Promise.all(
    Array.from(svg.querySelectorAll("image")).map(async (image) => {
      const href =
        image.getAttribute("href") ??
        image.getAttributeNS("http://www.w3.org/1999/xlink", "href");
      if (!href || href.startsWith("data:")) return;
      const response = await fetch(new URL(href, document.baseURI).href);
      if (!response.ok) throw new Error(`Artwork asset unavailable: ${href}`);
      const blob = await response.blob();
      const bytes = new Uint8Array(await blob.arrayBuffer());
      let binary = "";
      for (const byte of bytes) binary += String.fromCharCode(byte);
      image.setAttribute(
        "href",
        `data:${blob.type || "image/png"};base64,${btoa(binary)}`,
      );
      image.removeAttributeNS("http://www.w3.org/1999/xlink", "href");
    }),
  );
}
const SVG_PRESENTATION_PROPERTIES = [
  "fill",
  "stroke",
  "stroke-width",
  "stroke-linecap",
  "stroke-linejoin",
  "stroke-miterlimit",
  "opacity",
  "font-family",
  "font-size",
  "font-weight",
  "letter-spacing",
  "text-anchor",
] as const;
export function inlineSvgPresentationStyles(
  source: SVGSVGElement,
  target: SVGSVGElement,
): void {
  const sourceElements = [source, ...Array.from(source.querySelectorAll("*"))];
  const targetElements = [target, ...Array.from(target.querySelectorAll("*"))];
  sourceElements.forEach((sourceElement, index) => {
    const targetElement = targetElements[index];
    if (!targetElement) return;
    const computed = getComputedStyle(sourceElement);
    for (const property of SVG_PRESENTATION_PROPERTIES) {
      const value = computed.getPropertyValue(property);
      if (value && value !== "none" && value !== "normal")
        targetElement.setAttribute(property, value);
    }
  });
}
export function prepareSvgForExport(svg: SVGSVGElement): SVGSVGElement {
  const clone = svg.cloneNode(true) as SVGSVGElement;
  clone
    .querySelectorAll(".growth-artwork__caption")
    .forEach((caption) => caption.remove());
  clone.setAttribute("viewBox", `0 0 ${ARTWORK_WIDTH} ${ARTWORK_HEIGHT}`);
  clone.setAttribute("preserveAspectRatio", "xMidYMid meet");
  clone.setAttribute("width", "1800");
  clone.setAttribute("height", "2400");
  return clone;
}
export async function exportArtworkPng(
  svg: SVGSVGElement,
  palette: PaletteKey,
): Promise<Blob> {
  const clone = prepareSvgForExport(svg);
  inlineSvgPresentationStyles(svg, clone);
  clone.setAttribute("xmlns", "http://www.w3.org/2000/svg");
  clone.setAttribute("xmlns:xlink", "http://www.w3.org/1999/xlink");
  await inlineSvgImages(clone);
  const url = URL.createObjectURL(
    new Blob([new XMLSerializer().serializeToString(clone)], {
      type: "image/svg+xml;charset=utf-8",
    }),
  );
  try {
    const image = new Image();
    image.decoding = "async";
    image.src = url;
    await image.decode();
    const canvas = document.createElement("canvas");
    canvas.width = 1800;
    canvas.height = 2400;
    const context = canvas.getContext("2d");
    if (!context)
      throw new Error("Canvas export is unavailable in this browser.");
    context.drawImage(image, 0, 0, 1800, 2400);
    const exported = await new Promise<Blob>((resolve, reject) =>
      canvas.toBlob(
        (result) =>
          result ? resolve(result) : reject(new Error("PNG export failed")),
        "image/png",
      ),
    );
    const download = document.createElement("a");
    download.download = "the-oracle-growth-talisman.png";
    download.href = URL.createObjectURL(exported);
    download.click();
    window.setTimeout(() => URL.revokeObjectURL(download.href), 1000);
    return exported;
  } finally {
    URL.revokeObjectURL(url);
  }
}

export function TalismanStudioPage() {
  const navigate = useNavigate();
  const location = useLocation();
  const [config, setConfig] = useState<StudioConfig>(loadDraft);
  const [past, setPast] = useState<StudioConfig[]>([]);
  const [future, setFuture] = useState<StudioConfig[]>([]);
  const [finished, setFinished] = useState(false);
  const [saved, setSaved] = useState(false);
  const [started, setStarted] = useState(() =>
    location.pathname !== "/studio/intention" && Boolean(config.intention.trim()),
  );
  const [isRecommending, setIsRecommending] = useState(false);
  const [activeTab, setActiveTab] = useState<"composition" | "palette" | "inscription" | "seal">("composition");
  const [previewExpanded, setPreviewExpanded] = useState(false);
  const [selectedLayerId, setSelectedLayerId] = useState(config.primaryAssetId);
  const artworkRef = useRef<SVGSVGElement>(null);
  const selectedRecipe =
    culturalRecipes.find((recipe) => recipe.id === config.recipeId) ??
    culturalRecipes[0];
  const acceptedIntention = config.acceptedIntention ?? config.intention;
  const selectedCompositionRecipe =
    getCompositionRecipe(config.compositionRecipeId) ?? artisticCompositions[0];
  const compositionAssetIds = selectedCompositionRecipe.assetIds;
  const roleAssetIds = useMemo(
    () =>
      [
        config.backgroundAssetId,
        config.supportingAssetId,
        config.primaryAssetId,
        config.foregroundAssetId,
      ].filter((id, index, all) => id && all.indexOf(id) === index),
    [
      config.backgroundAssetId,
      config.supportingAssetId,
      config.primaryAssetId,
      config.foregroundAssetId,
    ],
  );
  const visibleAssets = useMemo(
    () =>
      new Set([
        "paper_001",
        ...compositionAssetIds,
        ...roleAssetIds,
        ...(config.supportingWash ? ["wash_001"] : []),
      ].filter((id) => !config.hiddenAssetIds.includes(id))),
    [compositionAssetIds, roleAssetIds, config.supportingWash, config.hiddenAssetIds],
  );
  const layerIds = useMemo(
    () => Array.from(new Set([...roleAssetIds, ...compositionAssetIds])),
    [roleAssetIds, compositionAssetIds],
  );
  const selectedLayerPlacement: Required<GrowthAssetPlacement> = {
    x: 0.5,
    y: 0.5,
    scale: 1,
    opacity: 1,
    rotation: 0,
    zIndex: 20,
    ...(selectedCompositionRecipe.scene.assetPlacements[selectedLayerId] ?? {}),
    ...(config.assetPlacements[selectedLayerId] ?? {}),
  };
  useEffect(() => {
    window.localStorage.setItem(TALISMAN_STORAGE_KEY, JSON.stringify(config));
    setSaved(true);
    const timer = window.setTimeout(() => setSaved(false), 1200);
    return () => window.clearTimeout(timer);
  }, [config]);
  const update = (patch: Partial<StudioConfig>) => {
    setPast((items) => [...items.slice(-19), config]);
    setFuture([]);
    setConfig((current) => ({ ...current, ...patch }));
  };
  const selectComposition = (item: (typeof artisticCompositions)[number]) => {
    const [
      primaryAssetId,
      backgroundAssetId,
      supportingAssetId,
      foregroundAssetId,
    ] = item.assetIds;
    update({
      compositionRecipeId: item.id,
      primaryAssetId,
      backgroundAssetId: backgroundAssetId ?? primaryAssetId,
      supportingAssetId:
        supportingAssetId ?? backgroundAssetId ?? primaryAssetId,
      foregroundAssetId:
        foregroundAssetId ??
        supportingAssetId ??
        backgroundAssetId ??
        primaryAssetId,
      primaryPlacement: {
        ...initialConfig.primaryPlacement,
        ...(getCompositionRecipe(item.id)?.scene.assetPlacements[primaryAssetId] ?? {}),
      },
      assetPlacements: { ...(getCompositionRecipe(item.id)?.scene.assetPlacements ?? {}) },
      hiddenAssetIds: [],
      inscriptionPlacement: { ...(getCompositionRecipe(item.id)?.scene.inscription ?? initialConfig.inscriptionPlacement) },
      seal: { ...config.seal, ...(getCompositionRecipe(item.id)?.scene.seal ?? {}) },
    });
    setSelectedLayerId(primaryAssetId);
  };
  const updatePlacement = (patch: Partial<GrowthAssetPlacement>) => {
    const nextPlacement = { ...selectedLayerPlacement, ...patch };
    update({
      assetPlacements: { ...config.assetPlacements, [selectedLayerId]: nextPlacement },
      ...(selectedLayerId === config.primaryAssetId ? { primaryPlacement: { ...config.primaryPlacement, ...nextPlacement } } : {}),
    });
  };
  const toggleLayer = (id: string) => {
    const hiddenAssetIds = config.hiddenAssetIds.includes(id)
      ? config.hiddenAssetIds.filter((item) => item !== id)
      : [...config.hiddenAssetIds, id];
    update({ hiddenAssetIds });
  };
  const restoreRecommended = () => {
    const scene = selectedCompositionRecipe.scene;
    update({
      assetPlacements: { ...scene.assetPlacements },
      primaryPlacement: { ...initialConfig.primaryPlacement, ...(scene.assetPlacements[config.primaryAssetId] ?? {}) },
      hiddenAssetIds: [],
      inscriptionPlacement: { ...scene.inscription },
      seal: { ...config.seal, x: scene.seal.x, y: scene.seal.y, size: scene.seal.size },
    });
  };
  const updateInscriptionPlacement = (patch: Partial<StudioConfig["inscriptionPlacement"]>) =>
    update({ inscriptionPlacement: { ...config.inscriptionPlacement, ...patch } });
  const updateSeal = (patch: Partial<PersonalSealConfig>) =>
    update({ seal: { ...config.seal, ...patch } });
  const recommend = async () => {
    const intention =
      config.intention.trim() || "I am open to a grounded starting point";
    if (isRecommending) return;
    setIsRecommending(true);
    try {
      const result = await recommendIntention(intention);
      const recipe =
        culturalRecipes.find((item) => item.id === result.recipeId) ??
        culturalRecipes[0];
      const compositionRecipeId =
        result.compositionIds.find(
          (id) => getCompositionRecipe(id)?.assetStatus === "available",
        ) ?? result.compositionIds[0];
      const firstAvailable =
        recipe.motifIds.find(
          (id) => growthAssetManifest[id]?.status === "approved",
        ) ?? recipe.motifIds[0];
      const composition =
        getCompositionRecipe(compositionRecipeId) ?? artisticCompositions[0];
      const nextConfig = {
        ...config,
        intention,
        acceptedIntention: intention,
        recipeId: recipe.id,
        compositionRecipeId,
        inscription: result.suggestedInscription,
        recommendationSource: result.source,
        guidance: result,
        acceptedRecommendation: result,
        primaryAssetId: firstAvailable,
        backgroundAssetId: composition.assetIds[0],
        supportingAssetId: composition.assetIds[1] ?? composition.assetIds[0],
        foregroundAssetId:
          composition.assetIds.at(-1) ?? composition.assetIds[0],
        assetPlacements: { ...composition.scene.assetPlacements },
        hiddenAssetIds: [],
        inscriptionPlacement: { ...composition.scene.inscription },
        primaryPlacement: {
          ...initialConfig.primaryPlacement,
          ...(composition.scene.assetPlacements[firstAvailable] ?? {}),
        },
        seal: { ...config.seal, ...composition.scene.seal },
      };
      // A new recommendation is a new cultural snapshot, not an artwork edit.
      // Do not put the previous identity into the artistic undo stack.
      setPast([]);
      setFuture([]);
      setConfig(nextConfig);
      window.localStorage.setItem(TALISMAN_STORAGE_KEY, JSON.stringify(nextConfig));
      setStarted(true);
      navigate("/studio/guidance");
    } finally {
      setIsRecommending(false);
    }
  };
  const undo = () => {
    const previous = past.at(-1);
    if (!previous) return;
    setFuture((items) => [...items, config]);
    setPast((items) => items.slice(0, -1));
    setConfig(previous);
  };
  const redo = () => {
    const next = future.at(-1);
    if (!next) return;
    setPast((items) => [...items, config]);
    setFuture((items) => items.slice(0, -1));
    setConfig(next);
  };
  const reset = () => {
    const accepted = config.acceptedRecommendation ?? config.guidance;
    if (accepted && culturalRecipes.some((recipe) => recipe.id === accepted.recipeId)) {
      const allowedComposition = accepted.compositionIds.includes(config.compositionRecipeId)
        ? config.compositionRecipeId
        : accepted.compositionIds[0];
      const restored = withCompositionDefaults(
        {
          ...initialConfig,
          intention: config.intention,
          acceptedIntention: config.acceptedIntention,
          palette: config.palette,
        },
        accepted,
        allowedComposition,
      );
      setSelectedLayerId(restored.primaryAssetId);
      update(restored);
      return;
    }
    setSelectedLayerId(initialConfig.primaryAssetId);
    update({
      ...initialConfig,
      intention: config.intention,
      acceptedIntention: config.acceptedIntention,
      recipeId: config.recipeId,
      recommendationSource: config.recommendationSource,
      compositionRecipeId: config.compositionRecipeId,
      guidance: config.guidance,
      acceptedRecommendation: config.acceptedRecommendation,
    });
  };
  const artwork = (
    <GrowthArtwork
      culturalRecipe={selectedRecipe}
      classicalInscription={selectedRecipe.classicalQuotation}
      composition={config.composition}
      inscription={config.inscription}
      palette={config.palette}
      seal={config.seal}
      compositionScene={selectedCompositionRecipe.scene}
      primaryAssetId={config.primaryAssetId}
      compositionAssetIds={Array.from(
        new Set([...roleAssetIds, ...compositionAssetIds]),
      )}
      assetLayerOverrides={{
        [config.backgroundAssetId]: "background",
        [config.supportingAssetId]: "supporting",
        [config.primaryAssetId]: "primary",
        [config.foregroundAssetId]: "foreground",
      }}
      visibleAssets={visibleAssets}
      assetPlacements={config.assetPlacements}
      selectedAssetId={selectedLayerId}
      onAssetPositionChange={(assetId, position) => {
        setSelectedLayerId(assetId);
        const currentPlacement: Required<GrowthAssetPlacement> = {
          x: 0.5, y: 0.5, scale: 1, opacity: 1, rotation: 0, zIndex: 20,
          ...(selectedCompositionRecipe.scene.assetPlacements[assetId] ?? {}),
          ...(config.assetPlacements[assetId] ?? {}),
        };
        update({
          assetPlacements: { ...config.assetPlacements, [assetId]: { ...currentPlacement, ...position } },
          ...(assetId === config.primaryAssetId ? { primaryPlacement: { ...config.primaryPlacement, ...position } } : {}),
        });
      }}
      inscriptionPlacement={config.inscriptionPlacement}
      hideLegacyGeometry
      interactivePrimary
      svgRef={artworkRef}
    />
  );
  if (finished)
    return (
      <main className="studio page">
        <section className="studio-finish container">
          <BilingualText as="p" className="eyebrow" english="YOUR FINISHED ARTWORK" chinese="你的完成作品" />
          <h1><BilingualText english="Your finished artwork" chinese="你的完成作品" /></h1>
          <p className="studio-finish__title">
            {selectedRecipe.label} <em>/ {selectedRecipe.symbol}</em>
          </p>
          <p className="studio-finish__lede">
            <BilingualText english={`A personal composition inspired by ${selectedRecipe.label}, ${selectedRecipe.symbol}. The arrangement is your own creative work, not a historical talisman formula.`} chinese={`受${selectedRecipe.labelZh}（${selectedRecipe.symbol}）启发的个人构图。这个安排是你的创作，不是历史上的护符公式。`} />
          </p>
          <div className="studio-finish__art">{artwork}</div>
          <div className="studio-finish__actions">
            <button
              className="button button--primary"
              onClick={() =>
                artworkRef.current &&
                void exportArtworkPng(artworkRef.current, config.palette)
              }
              type="button"
            >
              <BilingualText english="Download PNG · 1800 × 2400" chinese="下载 PNG · 1800 × 2400" />
            </button>
            <button
              className="button button--quiet"
              onClick={() => setFinished(false)}
              type="button"
            >
              <BilingualText english="Return to editing" chinese="返回编辑" />
            </button>
          </div>
          <p className="studio-finish__note">
            <BilingualText english="The source quotation and personal inscription remain separate. This prototype uses AI-generated MVP artwork with prototype provenance." chinese="来源引文与个人题词彼此分开。本原型使用 AI 生成的 MVP 艺术素材，并保留原型来源说明。" />
          </p>
        </section>
      </main>
    );
  if (!started)
    return (
      <main className="studio page studio--intention">
        <header className="studio__header container">
          <div>
          <BilingualText as="p" className="eyebrow" english="THE TALISMAN STUDIO" chinese="护符艺术工作室" />
            <h1><BilingualText english={<><span>Give your wish</span> <em>a form.</em></>} chinese="让你的愿望成形。" /></h1>
            <p className="studio__lede">
              <BilingualText english="Begin with a real intention. The Oracle offers a grounded cultural starting point, then keeps the artistic decisions in your hands." chinese="从真实的意图开始。神谕提供有文化背景的起点，而创作的决定始终在你手中。" />
            </p>
          </div>
          <span className="studio__saved" aria-live="polite">
            <BilingualText english={saved ? "Saved in this browser" : "Public demo · mock guidance"} chinese={saved ? "已保存在此浏览器" : "公开演示 · 模拟引导"} />
          </span>
        </header>
        <JourneyNav intention={config.intention} />
        <section
          className="studio-intention studio-intention--landing container"
          aria-label="Personal intention"
        >
          <label className="studio-intention__field">
            <BilingualText as="span" english="Your intention" chinese="你的意图" />
            <textarea
              aria-label="Your intention"
              maxLength={500}
              onChange={(event) =>
                setConfig((current) => ({
                  ...current,
                  intention: event.target.value,
                }))
              }
              placeholder="What are you moving toward, carrying, or trying to understand?"
              value={config.intention}
            />
          </label>
          <div
            className="studio-theme-picker"
            aria-label="Browse intention themes"
          >
            {culturalRecipes.map((recipe) => (
              <button
                className="studio-theme"
                key={recipe.id}
                onClick={() =>
                  setConfig((current) => ({
                    ...current,
                    intention: recipe.label,
                  }))
                }
                type="button"
              >
                <BilingualText as="strong" english={recipe.label} chinese={recipe.labelZh ?? recipe.label} />
                <small>{recipe.symbol}</small>
              </button>
            ))}
          </div>
          <button
            className="button button--primary"
            disabled={isRecommending}
            onClick={() => void recommend()}
            type="button"
          >
            {isRecommending
              ? <BilingualText english="Finding a starting point…" chinese="正在寻找文化起点……" />
              : <BilingualText english="Find a cultural starting point" chinese="寻找文化起点" />}
          </button>
          <p className="studio-intention__note">
            <BilingualText english="Recommendations are reflective editorial prompts, not predictions. Cultural records remain draft/unreviewed." chinese="推荐是用于反思的编辑提示，而非预言。文化记录仍为草稿 / 未审核。" />
          </p>
        </section>
      </main>
    );
  const recommended = artisticCompositions.filter(
    (item) => item.recipeId === selectedRecipe.id,
  );
  return (
    <main className="studio page">
      <header className="studio__header container studio__toolbar">
        <div>
          <BilingualText as="p" className="eyebrow" english="THE TALISMAN STUDIO · EDITING" chinese="护符艺术工作室 · 编辑" />
          <h2 className="studio__toolbar-title">
            {selectedRecipe.label} · <em>{selectedRecipe.symbol}</em> <small lang="zh-Hans">{selectedRecipe.labelZh}</small>
          </h2>
        </div>
        <div className="studio__toolbar-actions">
          <button
            className="button button--quiet"
            onClick={() => navigate("/studio/guidance")}
            type="button"
          >
            <BilingualText english="Back to Guidance" chinese="返回引导" />
          </button>
          <span className="studio__saved" aria-live="polite">
            <BilingualText english={saved ? "Saved in this browser" : "Public demo · mock guidance"} chinese={saved ? "已保存在此浏览器" : "公开演示 · 模拟引导"} />
          </span>
          <button
            className="button button--quiet"
            onClick={() => navigate("/studio/intention")}
            type="button"
          >
            <BilingualText english="Change intention" chinese="修改意图" />
          </button>
        </div>
      </header>
      <JourneyNav intention={config.intention} />
      <section
        className="studio-intention studio-intention--compact container"
        aria-label="Current intention"
      >
        <div>
          <BilingualText as="span" className="studio-intention__label" english="Your intention" chinese="你的意图" />
          <p>{acceptedIntention || <BilingualText english="Open intention" chinese="开始意图" />}</p>
        </div>
        <span className="studio-intention__source">
          <BilingualText
            english={config.recommendationSource === "openai_compatible" ? "Personalized guidance" : "Deterministic editorial fallback"}
            chinese={config.recommendationSource === "openai_compatible" ? "个性化引导" : "确定性的编辑后备内容"}
          />
        </span>
      </section>
      <div className="studio__workspace container">
        <aside
          className="studio-panel studio-panel--motifs"
          aria-label="Cultural recommendation"
        >
          <BilingualText as="p" className="studio-panel__eyebrow" english="01 · CULTURAL STARTING POINT" chinese="01 · 文化起点" />
          <p className="studio-panel__title">
            {selectedRecipe.label} <small lang="zh-Hans">{selectedRecipe.labelZh}</small> · {selectedRecipe.symbol}
          </p>
          <p className="studio-panel__copy"><BilingualText english={selectedRecipe.explanation} chinese={selectedRecipe.explanationZh ?? selectedRecipe.explanation} /></p>
          <div className="studio-recommendation">
            <BilingualText as="strong" english="Why it is here" chinese="为什么是这个角度" />
            <p><BilingualText english={config.guidance?.recommendationReason ?? selectedRecipe.explanation} chinese={selectedRecipe.explanationZh ?? selectedRecipe.explanation} /></p>
          </div>
          {config.guidance && <button className="studio-guidance-link" onClick={() => navigate("/studio/guidance")} type="button"><BilingualText english="Read the complete guidance →" chinese="阅读完整引导 →" /></button>}
          <div className="studio-culture">
            <BilingualText as="strong" english="Historical layer · draft/unreviewed" chinese="历史文本 · 草稿 / 未审核" />
            <p>{selectedRecipe.classicalQuotation}</p>
            <small>{(() => {
              const sourceEnglish = config.guidance?.sourceAttribution ?? selectedRecipe.sourceAttribution;
              const sourceChinese = selectedRecipe.sourceAttributionZh ?? selectedRecipe.sourceAttribution;
              return sourceEnglish === sourceChinese
                ? <BilingualText english={sourceEnglish} chinese={`历史来源：${sourceChinese}`} />
                : <BilingualText english={`Historical source: ${sourceEnglish}`} chinese={`历史来源：${sourceChinese}`} />;
            })()}</small>
          </div>
          <div className="studio-motif-meanings">
            <BilingualText as="strong" english="Motif language" chinese="视觉隐喻" />
            <p><BilingualText english={config.guidance?.modernInterpretation ?? selectedRecipe.modernInterpretation} chinese={selectedRecipe.modernInterpretationZh ?? selectedRecipe.modernInterpretation} /></p>
          </div>
        </aside>
        <section className={`studio__preview${previewExpanded ? " studio__preview--expanded" : ""}`} aria-label="Artwork preview">
          {previewExpanded && <button className="studio-preview-close button button--quiet" onClick={() => setPreviewExpanded(false)} type="button"><BilingualText english="Close enlarged preview" chinese="关闭放大预览" /></button>}
          {artwork}
          <button className="studio-preview-expand button button--quiet" onClick={() => setPreviewExpanded((value) => !value)} type="button">
            <BilingualText english={previewExpanded ? "Close preview" : "Enlarge preview"} chinese={previewExpanded ? "关闭预览" : "放大预览"} />
          </button>
          <p className="studio__preview-note">
            <BilingualText english={`${selectedCompositionRecipe.name} · prototype artwork`} chinese={`${selectedCompositionRecipe.nameZh} · 原型作品`} />
          </p>
        </section>
        <aside
          className="studio-panel studio-panel--controls"
          aria-label="Artwork customization"
        >
          <div className="studio-control-tabs" role="tablist" aria-label="Artwork controls / 艺术控制">
            {(["composition", "palette", "inscription", "seal"] as const).map((tab) => (
              <button aria-controls={`studio-panel-${tab}`} aria-selected={activeTab === tab} className={`studio-control-tab${activeTab === tab ? " is-selected" : ""}`} key={tab} onClick={() => setActiveTab(tab)} role="tab" type="button">
                <BilingualText english={tab[0].toUpperCase() + tab.slice(1)} chinese={{ composition: "构图", palette: "色彩", inscription: "题词", seal: "印记" }[tab]} />
              </button>
            ))}
          </div>
          <div className="studio-controls">
            {activeTab === "composition" && <div id="studio-panel-composition" role="tabpanel">
              <fieldset>
                <legend><BilingualText english="Recommended compositions" chinese="推荐构图" /></legend>
                <div className="studio-composition-grid">
                  {recommended.map((item) => (
                    <button
                      className={`studio-choice studio-choice--art${config.compositionRecipeId === item.id ? " is-selected" : ""}`}
                      key={item.id}
                      onClick={() => selectComposition(item)}
                      type="button"
                    >
                      <img
                        alt=""
                        src={growthAssetManifest[item.assetIds[0]]?.file ?? ""}
                      />
                      <BilingualText as="span" english={item.name} chinese={item.nameZh} />
                      <BilingualText as="small" english={item.description} chinese={item.descriptionZh} />
                    </button>
                  ))}
                </div>
              </fieldset>
              <fieldset>
                <legend><BilingualText english="Composition arrangement" chinese="构图排列" /></legend>
                <div className="studio-choice-list">
                  {compositions.map((item) => (
                    <button
                      className={`studio-choice${config.composition === item.key ? " is-selected" : ""}`}
                      key={item.key}
                      onClick={() => update({ composition: item.key })}
                      type="button"
                    >
                      <BilingualText english={item.label} chinese={item.label === "Scroll" ? "卷轴" : item.label === "Panel" ? "画面" : item.label} />
                    </button>
                  ))}
                </div>
              </fieldset>
              <fieldset>
                <legend><BilingualText english="Editable layers" chinese="可编辑图层" /></legend>
                <div className="studio-layer-list">
                  {layerIds.map((id) => {
                    const label = id.replace(/_001$/u, "").replace(/[-_]/gu, " ");
                    return (
                      <div className={`studio-layer${selectedLayerId === id ? " is-selected" : ""}`} key={id}>
                        <button className="studio-layer__select" onClick={() => setSelectedLayerId(id)} type="button" aria-pressed={selectedLayerId === id}>
                          <img alt="" src={growthAssetManifest[id]?.file ?? ""} />
                          <BilingualText as="span" english={`Select layer · ${label}`} chinese={`选择图层 · ${label}`} />
                        </button>
                        <label className="studio-layer__visibility">
                          <input aria-label={`Show ${label}`} checked={!config.hiddenAssetIds.includes(id)} onChange={() => toggleLayer(id)} type="checkbox" />
                          <span aria-hidden="true">{config.hiddenAssetIds.includes(id) ? "○" : "◉"}</span>
                          <span className="sr-only">{config.hiddenAssetIds.includes(id) ? "Hidden" : "Visible"}</span>
                        </label>
                      </div>
                    );
                  })}
                </div>
                <p className="studio-selected-layer"><BilingualText english={`Selected layer: ${selectedLayerId.replace(/_001$/u, "").replace(/[-_]/gu, " ")}`} chinese={`已选图层：${selectedLayerId.replace(/_001$/u, "").replace(/[-_]/gu, " ")}`} /></p>
                <label><BilingualText english="Horizontal" chinese="水平" /><input aria-label="Selected layer horizontal position" max="1" min="0" onChange={(event) => updatePlacement({ x: Number(event.target.value) })} step="0.01" type="range" value={selectedLayerPlacement.x} /></label>
                <label><BilingualText english="Vertical" chinese="垂直" /><input aria-label="Selected layer vertical position" max="1" min="0" onChange={(event) => updatePlacement({ y: Number(event.target.value) })} step="0.01" type="range" value={selectedLayerPlacement.y} /></label>
                <label><BilingualText english="Scale" chinese="缩放" /><input aria-label="Selected layer scale" max="1.35" min="0.45" onChange={(event) => updatePlacement({ scale: Number(event.target.value) })} step="0.01" type="range" value={selectedLayerPlacement.scale} /></label>
                <label><BilingualText english="Rotation" chinese="旋转" /><input aria-label="Selected layer rotation" max="24" min="-24" onChange={(event) => updatePlacement({ rotation: Number(event.target.value) })} step="1" type="range" value={selectedLayerPlacement.rotation} /></label>
                <label><BilingualText english="Opacity" chinese="不透明度" /><input aria-label="Selected layer opacity" max="1" min="0" onChange={(event) => updatePlacement({ opacity: Number(event.target.value) })} step="0.01" type="range" value={selectedLayerPlacement.opacity} /></label>
                <button className="button button--quiet studio-restore-button" onClick={restoreRecommended} type="button"><BilingualText english="Restore recommended composition" chinese="恢复推荐构图" /></button>
              </fieldset>
            </div>}
            {activeTab === "palette" && <div id="studio-panel-palette" role="tabpanel">
              <fieldset>
                <legend><BilingualText english="Palette" chinese="色彩" /></legend>
                <div className="studio-palette-list">
                  {palettes.map((item) => (
                    <button
                      aria-label={item.label}
                      className={`studio-palette${config.palette === item.key ? " is-selected" : ""}`}
                      key={item.key}
                      onClick={() => update({ palette: item.key })}
                      type="button"
                    >
                      <i style={{ background: item.colors.ink }} />
                      <BilingualText as="span" english={item.label} chinese={{ celadon: "青瓷", ink: "淡墨", dawn: "朝霞", cinnabar: "朱砂", midnight: "夜色" }[item.key] ?? item.label} />
                    </button>
                  ))}
                </div>
              </fieldset>
            </div>}
            {activeTab === "inscription" && <div id="studio-panel-inscription" role="tabpanel">
              <fieldset>
                <legend><BilingualText english="Classical and personal inscription placement" chinese="历史题词与个人题词位置" /></legend>
                <label><BilingualText english="Horizontal" chinese="水平" /><input aria-label="Inscription horizontal position" max="1" min="0" onChange={(event) => updateInscriptionPlacement({ x: Number(event.target.value) })} step="0.01" type="range" value={config.inscriptionPlacement.x} /></label>
                <label><BilingualText english="Vertical" chinese="垂直" /><input aria-label="Inscription vertical position" max="1" min="0" onChange={(event) => updateInscriptionPlacement({ y: Number(event.target.value) })} step="0.01" type="range" value={config.inscriptionPlacement.y} /></label>
                <label><BilingualText english="Rotation" chinese="旋转" /><input aria-label="Inscription rotation" max="24" min="-24" onChange={(event) => updateInscriptionPlacement({ rotation: Number(event.target.value) })} step="1" type="range" value={config.inscriptionPlacement.rotation} /></label>
              </fieldset>
              <label className="studio-field">
                <BilingualText as="span" english="Personal inscription" chinese="个人题词" />
                <textarea
                  aria-label="Personal inscription"
                  maxLength={120}
                  onChange={(event) =>
                    update({ inscription: event.target.value })
                  }
                  value={config.inscription}
                />
              </label>
              <BilingualText as="p" className="studio-control-help" english="The classical quotation is kept separate from your personal inscription. The composition's safe area supports horizontal or traditional vertical text." chinese="历史引文与个人题词彼此分开。构图安全区支持横排或传统竖排文字。" />
            </div>}
            {activeTab === "seal" && <div id="studio-panel-seal" role="tabpanel">
              <label className="studio-field">
                <BilingualText as="span" english="Personal seal" chinese="个人印记" />
                <input
                  aria-label="Personal seal"
                  maxLength={32}
                  onChange={(event) => updateSeal({ text: normalizeSealText(event.target.value) })}
                  value={config.seal.text}
                />
              </label>
              <BilingualText as="p" className="studio-control-help" english="1–6 Chinese characters or up to 32 Latin/Unicode characters. Contemporary prototype mark; not a historically authentic seal." chinese="支持 1–6 个汉字，或最多 32 个拉丁 / Unicode 字符。这是当代原型印记，并非历史上的真实印章。" />
              <label className="studio-toggle"><input checked={config.seal.visible} onChange={(event) => updateSeal({ visible: event.target.checked })} type="checkbox" /> <BilingualText english="Show personal seal" chinese="显示个人印记" /></label>
              <fieldset>
                <legend><BilingualText english="Seal style" chinese="印记样式" /></legend>
                <div className="studio-choice-list">
                {(["vermilion", "reversed"] as const).map((style) => <button className={`studio-choice${config.seal.style === style ? " is-selected" : ""}`} key={style} onClick={() => updateSeal({ style })} type="button"><BilingualText english={style === "vermilion" ? "Vermilion characters" : "Reversed white characters"} chinese={style === "vermilion" ? "朱砂文字" : "反白文字"} /></button>)}
                </div>
              </fieldset>
              <fieldset>
                <legend><BilingualText english="Seal shape" chinese="印记形状" /></legend>
                <div className="studio-choice-list">
                {(["square", "horizontal", "vertical", "circle"] as const).map((shape) => <button className={`studio-choice${config.seal.shape === shape ? " is-selected" : ""}`} key={shape} onClick={() => updateSeal({ shape })} type="button"><BilingualText english={shape[0].toUpperCase() + shape.slice(1)} chinese={{ square: "方形", horizontal: "横向", vertical: "竖向", circle: "圆形" }[shape]} /></button>)}
                </div>
              </fieldset>
              <fieldset>
                <legend><BilingualText english="Text arrangement" chinese="文字排列" /></legend>
                <div className="studio-choice-list">
                {(["auto", "single-line", "multiline"] as const).map((layout) => <button className={`studio-choice${(config.seal.layout ?? "auto") === layout ? " is-selected" : ""}`} key={layout} onClick={() => updateSeal({ layout })} type="button"><BilingualText english={layout === "single-line" ? "Single line" : layout === "multiline" ? "Intentional multiline" : "Auto"} chinese={layout === "single-line" ? "单行" : layout === "multiline" ? "有意换行" : "自动"} /></button>)}
                </div>
                <BilingualText as="p" className="studio-control-help" english="Latin names stay intact in Auto. Multiline wrapping is only used when you explicitly choose it." chinese="自动模式会保持拉丁姓名完整。只有明确选择时才会换行。" />
              </fieldset>
              <fieldset>
                <legend><BilingualText english="Seal color and placement" chinese="印记颜色与位置" /></legend>
                {(["vermilion", "dark-red", "ink"] as const).map((color) => <button className={`studio-choice${config.seal.color === color ? " is-selected" : ""}`} key={color} onClick={() => updateSeal({ color })} type="button"><BilingualText english={color === "vermilion" ? "Vermilion" : color === "dark-red" ? "Dark red" : "Ink"} chinese={color === "vermilion" ? "朱砂" : color === "dark-red" ? "深红" : "墨色"} /></button>)}
                <label><BilingualText english="Size" chinese="大小" /><input aria-label="Seal size / 印记大小" max="1.35" min="0.65" onChange={(event) => updateSeal({ size: Number(event.target.value) })} step="0.01" type="range" value={config.seal.size} /></label>
                <label><BilingualText english="Horizontal" chinese="水平" /><input aria-label="Seal horizontal position / 印记水平位置" max="0.92" min="0.08" onChange={(event) => updateSeal({ x: Number(event.target.value) })} step="0.01" type="range" value={config.seal.x} /></label>
                <label><BilingualText english="Vertical" chinese="垂直" /><input aria-label="Seal vertical position / 印记垂直位置" max="0.92" min="0.08" onChange={(event) => updateSeal({ y: Number(event.target.value) })} step="0.01" type="range" value={config.seal.y} /></label>
              </fieldset>
            </div>}
            </div>
          <div className="studio-history">
            <button
              className="button button--quiet"
              disabled={!past.length}
              onClick={undo}
              type="button"
            >
              <BilingualText english="Undo" chinese="撤销" />
            </button>
            <button
              className="button button--quiet"
              disabled={!future.length}
              onClick={redo}
              type="button"
            >
              <BilingualText english="Redo" chinese="重做" />
            </button>
            <button
              className="button button--quiet"
              onClick={reset}
              type="button"
            >
              <BilingualText english="Reset" chinese="重置" />
            </button>
          </div>
          <button
            className="button button--primary studio-finish-button"
            onClick={() => setFinished(true)}
            type="button"
          >
            <BilingualText english="Finish Artwork" chinese="完成作品" />
          </button>
        </aside>
      </div>
    </main>
  );
}
