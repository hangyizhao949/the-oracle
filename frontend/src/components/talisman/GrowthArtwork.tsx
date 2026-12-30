import { useRef, useState, type CSSProperties, type PointerEvent, type Ref } from "react";

import { PersonalSeal, defaultPersonalSeal, type PersonalSealConfig } from "./PersonalSeal";
import { BilingualText } from "../ui/BilingualText";
import type { CompositionScene, CulturalRecipe } from "../../data/culturalRecipes";
import { ARTWORK_HEIGHT, ARTWORK_WIDTH, getComposition, getPalette, growthAssetManifest, type CompositionKey, type GrowthAssetPlacement, type LayerKey, type PaletteKey } from "../../data/talismanLab";

type GrowthArtworkProps = {
  palette?: PaletteKey;
  composition?: CompositionKey;
  visibleLayers?: Set<LayerKey>;
  inscription?: string;
  seal?: string | PersonalSealConfig;
  assetPlacements?: Partial<Record<string, GrowthAssetPlacement>>;
  primaryAssetId?: string;
  assetRenderMode?: "original" | "palette";
  visibleAssets?: Set<string>;
  svgRef?: Ref<SVGSVGElement>;
  interactivePrimary?: boolean;
  onPrimaryPositionChange?: (position: { x: number; y: number }) => void;
  selectedAssetId?: string;
  onAssetPositionChange?: (assetId: string, position: { x: number; y: number }) => void;
  inscriptionPlacement?: CompositionScene["inscription"];
  compositionAssetIds?: readonly string[];
  assetLayerOverrides?: Partial<Record<string, LayerKey>>;
  hideLegacyGeometry?: boolean;
  culturalRecipe?: CulturalRecipe;
  classicalInscription?: string;
  compositionScene?: CompositionScene;
};

export type InscriptionLayout = NonNullable<GrowthArtworkProps["inscriptionPlacement"]>;
type InscriptionLayouts = { classical: InscriptionLayout; personal: InscriptionLayout };

const INSCRIPTION_MARGIN = 0.085;
const INSCRIPTION_GAP = 0.045;
const clamp01 = (value: number, min = INSCRIPTION_MARGIN, max = 1 - INSCRIPTION_MARGIN) => {
  if (min > max) return (min + max) / 2;
  return Math.max(min, Math.min(max, value));
};

function estimatedTextExtent(text: string, layout: InscriptionLayout) {
  const chars = Math.max(1, Array.from(text).length);
  const lineHeight = layout.fontSize * 1.18;
  if (layout.orientation === "vertical") return { width: layout.fontSize * 1.8, height: chars * lineHeight };
  const lineCapacity = Math.max(1, Math.floor(layout.maxWidth / Math.max(layout.fontSize * .62, 1)));
  const lines = Math.ceil(chars / lineCapacity);
  return { width: Math.min(layout.maxWidth, chars * layout.fontSize * .62), height: lines * layout.fontSize * 1.45 };
}

/** Computes deterministic, portrait-field-safe positions shared by preview and export. */
export function getInscriptionLayouts(base: InscriptionLayout, classicalText: string, personalText: string): InscriptionLayouts {
  const classicalExtent = estimatedTextExtent(classicalText, base);
  const personalExtent = estimatedTextExtent(personalText || " ", base);
  const toRatio = (pixels: number, total: number) => pixels / total;
  const classicalHalfHeight = toRatio(classicalExtent.height / 2, ARTWORK_HEIGHT);
  const personalHalfHeight = toRatio(personalExtent.height / 2, ARTWORK_HEIGHT);
  const gap = INSCRIPTION_GAP;
  const anchorY = clamp01(base.y);
  const classicalY = clamp01(anchorY, INSCRIPTION_MARGIN + classicalHalfHeight, 1 - INSCRIPTION_MARGIN - classicalHalfHeight);
  const preferredPersonalY = classicalY + classicalHalfHeight + gap + personalHalfHeight;
  const alternatePersonalY = classicalY - classicalHalfHeight - gap - personalHalfHeight;
  const personalY = preferredPersonalY <= 1 - INSCRIPTION_MARGIN - personalHalfHeight
    ? preferredPersonalY
    : alternatePersonalY >= INSCRIPTION_MARGIN + personalHalfHeight
      ? alternatePersonalY
      : clamp01(preferredPersonalY, INSCRIPTION_MARGIN + personalHalfHeight, 1 - INSCRIPTION_MARGIN - personalHalfHeight);
  const xMargin = toRatio(Math.max(classicalExtent.width, personalExtent.width) / 2, ARTWORK_WIDTH);
  const safeX = clamp01(base.x, Math.max(INSCRIPTION_MARGIN, xMargin), 1 - Math.max(INSCRIPTION_MARGIN, xMargin));
  return {
    classical: { ...base, x: safeX, y: classicalY },
    personal: { ...base, x: safeX, y: personalY },
  };
}

// Kept as a compatibility fallback for the original rendering-lab route.
// The Studio always supplies its active cultural recipe explicitly.
const DEFAULT_RECIPE = {
  id: "legacy-growth",
  label: "Growth",
  symbol: "升 / Sheng",
  hexagramNumber: 46,
  lineStructure: ["broken", "broken", "broken", "solid", "solid", "broken"] as const,
  classicalQuotation: "《象》曰：地中生木，升。君子以順德，積小以高大。",
  modernInterpretation: "Legacy rendering-lab fallback; the Studio supplies the active recipe.",
};

export function GrowthArtwork({ palette = "celadon", composition = "scroll", visibleLayers = new Set(["material", "background", "wash", "primary", "supporting", "foreground", "cultural", "inscription", "seal"]), inscription = "", classicalInscription, seal = defaultPersonalSeal, assetPlacements = {}, primaryAssetId = "bamboo_001", assetRenderMode = "original", visibleAssets = new Set(["paper_001", "mountain_001", "wash_001", "bamboo_001"]), svgRef, interactivePrimary = false, onPrimaryPositionChange, selectedAssetId, onAssetPositionChange, inscriptionPlacement, compositionAssetIds, assetLayerOverrides = {}, hideLegacyGeometry = false, culturalRecipe, compositionScene }: GrowthArtworkProps) {
  const recipe = culturalRecipe ?? DEFAULT_RECIPE;
  const selectedPalette = getPalette(palette);
  const selectedComposition = getComposition(composition);
  const show = (layer: LayerKey) => visibleLayers.has(layer);
  const primary = selectedComposition.primary;
  const primaryAsset = growthAssetManifest[primaryAssetId];
  const [draggingAssetId, setDraggingAssetId] = useState<string | null>(null);
  const svgElement = useRef<SVGSVGElement | null>(null);
  const assetIsVisible = (id: string) => visibleAssets.has(id);
  const assetIsAvailable = (id: string) => assetIsVisible(id) && growthAssetManifest[id]?.status === "approved" && Boolean(growthAssetManifest[id]?.file);
  const compositionAssets = compositionAssetIds ?? ["mountain_001", "wash_001", primaryAssetId];
  const assetPlacement = (id: string) => {
    const manifestAsset = growthAssetManifest[id];
    const layerDefaults: Partial<GrowthAssetPlacement> = manifestAsset?.semanticColorRole === "background"
      ? { x: 0.52, y: 0.7, scale: 0.78 }
      : manifestAsset?.semanticColorRole === "wash"
        ? { x: 0.5, y: 0.55, scale: 0.78 }
        : manifestAsset?.semanticColorRole === "supporting"
          ? { x: 0.76, y: 0.76, scale: 0.56 }
          : manifestAsset?.semanticColorRole === "foreground"
            ? { x: 0.25, y: 0.8, scale: 0.55 }
            : {};
    return { ...layerDefaults, ...(compositionScene?.assetPlacements[id] ?? {}), ...(assetPlacements[id] ?? {}) };
  };
  const assetGeometry = (id: string) => {
    const asset = growthAssetManifest[id];
    const placement = assetPlacement(id);
    const scale = Math.min(asset.scale.max, Math.max(asset.scale.min, placement.scale ?? 1));
    const width = asset.nativeDimensions.width * scale;
    const height = asset.nativeDimensions.height * scale;
    const x = Math.min(1, Math.max(0, placement.x ?? asset.anchor.x));
    const y = Math.min(1, Math.max(0, placement.y ?? asset.anchor.y));
    const opacity = Math.min(asset.opacity.max, Math.max(asset.opacity.min, placement.opacity ?? asset.opacity.default));
    return { x: x * ARTWORK_WIDTH - width / 2, y: y * ARTWORK_HEIGHT - height / 2, width, height, opacity, rotation: placement.rotation ?? 0 };
  };
  const interactiveId = selectedAssetId ?? (interactivePrimary ? primaryAssetId : undefined);
  const positionChange = onAssetPositionChange ?? ((assetId: string, position: { x: number; y: number }) => {
    if (assetId === primaryAssetId) onPrimaryPositionChange?.(position);
  });
  const rotationTransform = (geometry: ReturnType<typeof assetGeometry>) =>
    geometry.rotation ? `rotate(${geometry.rotation} ${geometry.x + geometry.width / 2} ${geometry.y + geometry.height / 2})` : undefined;
  const handleAssetPointerDown = (id: string, event: PointerEvent<SVGGElement>) => {
    if (interactiveId !== id || !positionChange) return;
    event.preventDefault();
    event.currentTarget.setPointerCapture?.(event.pointerId);
    setDraggingAssetId(id);
  };
  const handleAssetPointerUp = () => setDraggingAssetId(null);
  const renderAsset = (id: string, layer: LayerKey) => {
    const asset = growthAssetManifest[id];
    const geometry = assetGeometry(id);
    const { rotation: _rotation, ...imageGeometry } = geometry;
    const maskId = `growth-mask-${id}-${palette}`;
    const roleColor = asset.semanticColorRole === "material" ? "var(--growth-paper)" : asset.semanticColorRole === "wash" ? "var(--growth-wash)" : asset.semanticColorRole === "supporting" ? "var(--growth-accent)" : "var(--growth-ink)";
    return <g data-testid={`growth-asset-slot-${layer}`} data-asset-id={id} data-asset-status={asset.status} data-recoloring={asset.recoloring} data-asset-visible={assetIsVisible(id)} data-asset-rotation={geometry.rotation} onPointerDown={(event) => handleAssetPointerDown(id, event)} onPointerUp={handleAssetPointerUp} opacity={geometry.opacity} style={{ order: assetPlacement(id).zIndex ?? asset.zIndex }} transform={rotationTransform(geometry)}>
      {assetIsAvailable(id) && assetRenderMode === "palette" && asset.recoloring !== "none" ? <>
        <mask id={maskId} maskUnits="userSpaceOnUse" x={geometry.x} y={geometry.y} width={geometry.width} height={geometry.height}><image href={asset.file ?? undefined} preserveAspectRatio="xMidYMid meet" {...imageGeometry} /></mask>
        <rect fill={roleColor} height={geometry.height} mask={`url(#${maskId})`} width={geometry.width} x={geometry.x} y={geometry.y} />
      </> : assetIsAvailable(id) && <image aria-label={`${id} artwork`} href={asset.file ?? undefined} preserveAspectRatio="xMidYMid meet" {...imageGeometry} />}
    </g>;
  };
  const updateAssetFromPointer = (event: PointerEvent<SVGSVGElement>) => {
    if (!draggingAssetId || !svgElement.current) return;
    const bounds = svgElement.current.getBoundingClientRect();
    positionChange(draggingAssetId, { x: Math.max(0, Math.min(1, (event.clientX - bounds.left) / bounds.width)), y: Math.max(0, Math.min(1, (event.clientY - bounds.top) / bounds.height)) });
  };
  const sealConfig: PersonalSealConfig = typeof seal === "string" ? { ...defaultPersonalSeal, text: seal } : seal;
  const inscriptionLayout = inscriptionPlacement ?? compositionScene?.inscription ?? { x: selectedComposition.inscription.x / 100, y: selectedComposition.inscription.y / 100, rotation: selectedComposition.inscription.rotation, orientation: "horizontal" as const, fontSize: 22, maxWidth: 320 };
  const historicalText = classicalInscription ?? recipe.classicalQuotation;
  const inscriptionLayouts = getInscriptionLayouts(inscriptionLayout, historicalText, inscription);
  const classicalX = inscriptionLayouts.classical.x * ARTWORK_WIDTH;
  const classicalY = inscriptionLayouts.classical.y * ARTWORK_HEIGHT;
  const personalX = inscriptionLayouts.personal.x * ARTWORK_WIDTH;
  const personalY = inscriptionLayouts.personal.y * ARTWORK_HEIGHT;

  return (
    <div
      className={`growth-artwork growth-artwork--${composition}`}
      data-composition={composition}
      data-palette={palette}
      data-testid="growth-artwork"
      data-cultural-recipe-id={recipe.id ?? "legacy-growth"}
      data-cultural-interpretation={recipe.modernInterpretation}
      data-asset-mode={assetIsAvailable(primaryAsset.id) ? "supplied" : "fallback"}
      data-asset-render-mode={assetRenderMode}
      style={{
        "--growth-paper": selectedPalette.colors.paper,
        "--growth-wash": selectedPalette.colors.wash,
        "--growth-ink": selectedPalette.colors.ink,
        "--growth-accent": selectedPalette.colors.accent,
      } as CSSProperties}
    >
      <svg aria-label={`${recipe.label} talisman artwork preview`} height={ARTWORK_HEIGHT} onPointerMove={updateAssetFromPointer} onPointerUp={handleAssetPointerUp} preserveAspectRatio="xMidYMid meet" ref={(node) => { svgElement.current = node; if (typeof svgRef === "function") svgRef(node); else if (svgRef) (svgRef as { current: SVGSVGElement | null }).current = node; }} role="img" viewBox={`0 0 ${ARTWORK_WIDTH} ${ARTWORK_HEIGHT}`} width={ARTWORK_WIDTH}>
        <defs>
          <pattern id="growth-grain" height="18" patternUnits="userSpaceOnUse" width="18">
            <circle cx="3" cy="4" fill="var(--growth-ink)" opacity=".08" r=".8" />
            <circle cx="14" cy="11" fill="var(--growth-ink)" opacity=".05" r=".65" />
          </pattern>
          {/* The portrait coordinate system is authoritative. Keep the clip at the
              full 900×1200 field so supplied branches and washes are never
              hard-cropped at the legacy inset frame. */}
          <clipPath id="growth-field"><rect height={ARTWORK_HEIGHT} width={ARTWORK_WIDTH} x="0" y="0" /></clipPath>
        </defs>
        {show("material") && <rect className="growth-artwork__paper" height="1200" width="900" />}
        {show("material") && renderAsset("paper_001", "material")}
        {compositionAssets.filter((assetId) => assetId !== primaryAssetId).map((assetId) => {
          const role = assetLayerOverrides[assetId] ?? growthAssetManifest[assetId]?.semanticColorRole ?? "supporting";
          const layer = role as LayerKey;
          return show(layer) ? <g key={`${assetId}-${layer}`}>{renderAsset(assetId, layer)}</g> : null;
        })}
        {show("material") && <rect className="growth-artwork__grain" height="1100" width="780" x="60" y="50" />}
      <g clipPath="url(#growth-field)">
          {show("supporting") && !hideLegacyGeometry && <path className="growth-artwork__soil" d="M88 930 C245 900 311 956 437 930 S660 901 815 935 L815 1100 88 1100Z" />}
          {show("primary") && <g data-testid="growth-asset-slot-primary" data-asset-id={primaryAsset.id} data-asset-status={primaryAsset.status} data-recoloring={primaryAsset.recoloring} data-asset-visible={assetIsVisible(primaryAsset.id)} data-asset-rotation={assetGeometry(primaryAsset.id).rotation} onPointerDown={(event) => handleAssetPointerDown(primaryAsset.id, event)} onPointerUp={handleAssetPointerUp} transform={rotationTransform(assetGeometry(primaryAsset.id))}>
          {assetIsAvailable(primaryAsset.id) ? <image aria-label={`${primaryAsset.id} artwork`} href={primaryAsset.file ?? undefined} preserveAspectRatio="xMidYMid meet" {...(({ rotation: _rotation, ...geometry }) => geometry)(assetGeometry(primaryAsset.id))} /> : <g className="growth-artwork__tree" transform={`translate(${primary.x * 9 - 450} ${primary.y * 12 - 610}) scale(${primary.scale})`}>
            <path d="M455 925 C446 820 450 698 458 590 C466 480 491 391 535 304" />
            <path d="M457 702 C418 647 370 611 318 592 M470 634 C535 594 585 550 630 485 M465 552 C432 493 415 435 417 371" />
            <path d="M451 918 C400 953 364 993 332 1054 M470 920 C515 953 564 1003 600 1060 M458 921 C450 978 452 1028 462 1070" />
            {[{ x: 535, y: 304, r: 45 }, { x: 420, y: 370, r: 35 }, { x: 630, y: 485, r: 36 }, { x: 318, y: 592, r: 28 }].map((branch) => <path key={`${branch.x}-${branch.y}`} d={`M${branch.x - branch.r} ${branch.y} C${branch.x - 20} ${branch.y - branch.r} ${branch.x + 20} ${branch.y - branch.r} ${branch.x + branch.r} ${branch.y}`} />)}
          </g>}
          </g>}
          {show("supporting") && !hideLegacyGeometry && <g className="growth-artwork__botanicals"><path d="M190 920 C163 844 173 764 215 711 C248 670 259 624 250 566" /><path d="M184 807 C220 787 244 759 257 726 M179 770 C147 745 129 718 124 683" /><path d="M730 926 C756 843 746 772 706 716 C679 678 672 635 685 591" /><path d="M738 812 C706 787 686 757 677 725 M739 772 C767 747 785 717 789 680" /></g>}
          {show("cultural") && <g className="growth-artwork__hexagram" aria-label={`${recipe.symbol} hexagram ${recipe.hexagramNumber}`} transform="translate(96 112)"><text className="growth-artwork__hexagram-label" x="0" y="0">{recipe.symbol.slice(0, 1)}</text>{recipe.lineStructure.map((line, index) => <g data-line={line} data-testid={`hexagram-line-${index + 1}`} key={`${line}-${index}`} transform={`translate(0 ${index * 28 + 34})`}>{line === "solid" ? <line x1="0" x2="80" y1="0" y2="0" /> : <><line x1="0" x2="34" y1="0" y2="0" /><line x1="46" x2="80" y1="0" y2="0" /></>}</g>)}</g>}
          {show("inscription") && <>
            <text className={`growth-artwork__classical-inscription growth-artwork__inscription--${inscriptionLayouts.classical.orientation}`} data-inscription-role="historical" data-inscription-bounds="safe" data-testid="classical-inscription" dominantBaseline="middle" fontSize={inscriptionLayouts.classical.fontSize} textAnchor="middle" style={{ writingMode: inscriptionLayouts.classical.orientation === "vertical" ? "vertical-rl" : "horizontal-tb" }} transform={`translate(${classicalX} ${classicalY}) rotate(${inscriptionLayouts.classical.rotation})`}>{historicalText}</text>
            {inscription.trim() && <text className={`growth-artwork__inscription growth-artwork__inscription--${inscriptionLayouts.personal.orientation}`} data-inscription-role="personal" data-inscription-bounds="safe" data-testid="personal-inscription" dominantBaseline="middle" fontSize={inscriptionLayouts.personal.fontSize} textAnchor="middle" style={{ writingMode: inscriptionLayouts.personal.orientation === "vertical" ? "vertical-rl" : "horizontal-tb" }} transform={`translate(${personalX} ${personalY}) rotate(${inscriptionLayouts.personal.rotation})`}>{inscription}</text>}
          </>}
          {show("seal") && <PersonalSeal config={sealConfig} />}
        </g>
      </svg>
      <div className="growth-artwork__caption"><BilingualText english="PROTOTYPE / DRAFT CULTURAL CONTENT" chinese="原型 / 文化内容为草稿" /><small>{recipe.symbol} · Hexagram {recipe.hexagramNumber} / 第 {recipe.hexagramNumber} 卦</small></div>
    </div>
  );
}
