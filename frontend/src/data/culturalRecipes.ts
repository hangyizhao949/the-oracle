import type { GrowthAssetPlacement } from "./talismanLab";

export type RecipeReviewStatus = "draft-unreviewed";
export type AssetStatus = "available" | "pending-assets";

export type CulturalRecipe = {
  id: string;
  version: string;
  intention: string;
  label: string;
  labelZh?: string;
  tradition: "I Ching";
  symbol: string;
  hexagramNumber: number;
  lineStructure: readonly ("solid" | "broken")[];
  classicalQuotation: string;
  sourceAttribution: string;
  historicalStatus: "source-recorded-unreviewed";
  modernInterpretation: string;
  motifIds: readonly string[];
  explanation: string;
  suggestedInscription: string;
  explanationZh?: string;
  sourceAttributionZh?: string;
  modernInterpretationZh?: string;
  motifGuidanceZh?: string;
  compositionIds: readonly string[];
  reviewStatus: RecipeReviewStatus;
}

export type ArtisticCompositionRecipe = {
  id: string;
  name: string;
  nameZh: string;
  intention: string;
  recipeId: string;
  assetIds: readonly string[];
  assetStatus: AssetStatus;
  description: string;
  descriptionZh: string;
  focalPoint: string;
  negativeSpace: string;
  layerOrder: readonly string[];
  compatiblePalettes: readonly string[];
  scene: CompositionScene;
}

export type CompositionScene = {
  assetPlacements: Readonly<Record<string, GrowthAssetPlacement>>;
  inscription: { x: number; y: number; rotation: number; orientation: "horizontal" | "vertical"; fontSize: number; maxWidth: number };
  seal: { x: number; y: number; size: number };
};

const shengLines = ["broken", "broken", "broken", "solid", "solid", "broken"] as const;

export const culturalRecipes: CulturalRecipe[] = [
  {
    id: "growth-sheng-46", version: "knowledge-v1", intention: "growth", label: "Growth", labelZh: "渐进", tradition: "I Ching", symbol: "升 / Sheng", hexagramNumber: 46,
    lineStructure: shengLines, classicalQuotation: "《象》曰：地中生木，升。君子以順德，積小以高大。", sourceAttribution: "Existing Phase 1 I Ching record for Hexagram 46; quotation remains draft/unreviewed.", historicalStatus: "source-recorded-unreviewed",
    modernInterpretation: "A contemporary reflection on patient accumulation, timing, and the dignity of small steps; it is not a historical talisman formula.", motifIds: ["bamboo_001", "mountain_001", "wash_001"], explanation: "The record's tree-growing-from-earth image supports a visual language of incremental ascent while keeping historical evidence separate from the studio's original composition.", suggestedInscription: "一步一稳", explanationZh: "这段历史材料与现代编辑解读都保留在草稿状态；本次只把渐进发展作为反思角度，而不是预言。", sourceAttributionZh: "《象》传，第四十六卦（编辑来源记录；草稿/未审核）", modernInterpretationZh: "关于循序积累、时机与小步前进的当代编辑解读；不是历史上的护符公式。", motifGuidanceZh: "层叠的根、向上的枝干和开阔的垂直空间，是原创视觉隐喻，不是历史证据。", compositionIds: ["steady-growth", "rising-beyond"], reviewStatus: "draft-unreviewed",
  },
  {
    id: "protection-gen-52", version: "knowledge-v1", intention: "protection", label: "Protection", labelZh: "守静", tradition: "I Ching", symbol: "艮 / Gen", hexagramNumber: 52,
    lineStructure: ["solid", "broken", "broken", "solid", "broken", "broken"], classicalQuotation: "艮其背，不獲其身；行其庭，不見其人。无咎。", sourceAttribution: "Existing Phase 1 Cultural Knowledge 001 source record; draft/unreviewed.", historicalStatus: "source-recorded-unreviewed",
    modernInterpretation: "A contemporary reflection on boundaries and purposeful stillness, not a claim that the historical text prescribes modern self-care.", motifIds: ["mountain_001", "pine_001", "mist_001"], explanation: "Mountain and shelter motifs are editorial associations for a protective atmosphere, not historical proof of a talisman design.", suggestedInscription: "给自己留白", explanationZh: "这段历史材料与现代编辑解读保持分开；本次只把停留与边界作为可观察的反思角度。", sourceAttributionZh: "《周易》艮卦（编辑来源记录；草稿/未审核）", modernInterpretationZh: "关于边界与有目的的静止的当代编辑解读；不是说历史文本规定了现代自我照护。", motifGuidanceZh: "山的轮廓与被保护的留白是原创视觉隐喻，不是古代护符实践的证据。", compositionIds: ["mountain-sanctuary", "quiet-shelter"], reviewStatus: "draft-unreviewed",
  },
  {
    id: "connection-xian-31", version: "knowledge-v1", intention: "connection", label: "Connection", labelZh: "相感", tradition: "I Ching", symbol: "咸 / Xian", hexagramNumber: 31,
    lineStructure: ["broken", "solid", "solid", "solid", "broken", "broken"], classicalQuotation: "《象》曰：山上有澤，咸。君子以虛受人。", sourceAttribution: "Existing Batch 01A / 01B I Ching record; draft/unreviewed.", historicalStatus: "source-recorded-unreviewed",
    modernInterpretation: "A contemporary reflection on mutual responsiveness and listening, not a universal relationship doctrine.", motifIds: ["birds_001", "branch_001", "wash_001"], explanation: "Paired forms and open space are original visual metaphors for receptivity.", suggestedInscription: "听见彼此", explanationZh: "这次推荐把相互回应作为现代反思角度；历史文本、当代编辑文字和个人题词彼此分开。", sourceAttributionZh: "《周易》咸卦（编辑来源记录；草稿/未审核）", modernInterpretationZh: "关于相互回应与倾听的当代编辑解读；不是对关系结果的确定性承诺。", motifGuidanceZh: "成对的形态与开放空间是原创视觉隐喻，用来表达互相靠近时仍保有差异。", compositionIds: ["together-in-flight", "lotus-harmony"], reviewStatus: "draft-unreviewed",
  },
  {
    id: "transformation-ge-49", version: "knowledge-v1", intention: "transformation", label: "Transformation", labelZh: "变革", tradition: "I Ching", symbol: "革 / Ge", hexagramNumber: 49,
    lineStructure: ["solid", "solid", "broken", "solid", "solid", "broken"], classicalQuotation: "《象》曰：澤中有火，革。君子以治曆明時。", sourceAttribution: "Existing Batch 01A / 01B I Ching record; draft/unreviewed.", historicalStatus: "source-recorded-unreviewed",
    modernInterpretation: "A contemporary reflection on timely change and responsible revision, not a mandate for rupture.", motifIds: ["sunrise_001", "flowing-water_001", "dawn-wash_001"], explanation: "Breaking light and water are original composition choices for transition.", suggestedInscription: "为变化留门", explanationZh: "这次推荐把改变理解为需要辨认时机的过程；它不是对未来结果的保证。", sourceAttributionZh: "《周易》革卦（编辑来源记录；草稿/未审核）", modernInterpretationZh: "关于及时改变与负责地修订的当代编辑解读；不是要求断裂或冲动转向。", motifGuidanceZh: "破晓的光线与流动的水面是原创视觉隐喻，让下一种形态有空间出现。", compositionIds: ["breaking-dawn", "wings-of-change"], reviewStatus: "draft-unreviewed",
  },
  {
    id: "renewal-fu-24", version: "knowledge-v1", intention: "renewal", label: "Renewal", labelZh: "复归", tradition: "I Ching", symbol: "復 / Fu", hexagramNumber: 24,
    lineStructure: ["broken", "broken", "broken", "broken", "broken", "solid"], classicalQuotation: "《象》曰：雷在地中，復。先王以至日閉關。", sourceAttribution: "Existing Batch 01A / 01B I Ching record; draft/unreviewed.", historicalStatus: "source-recorded-unreviewed",
    modernInterpretation: "A contemporary reflection on return and recommitment, not a promised timetable for personal recovery.", motifIds: ["young-shoots_001", "mist_001", "dawn-wash_001"], explanation: "New shoots and morning light are original visual metaphors for re-emergence.", suggestedInscription: "从今天再起", explanationZh: "这次推荐把回返与重新投入作为反思角度；它不对康复、财务或时间表作预测。", sourceAttributionZh: "《周易》复卦（编辑来源记录；草稿/未审核）", modernInterpretationZh: "关于回返与重新专注的当代编辑解读；不是对个人恢复时间的承诺。", motifGuidanceZh: "回返的路径与新芽是原创视觉隐喻，承认已经走过的时间，也为下一步留出空间。", compositionIds: ["returning-spring", "plum-in-bloom"], reviewStatus: "draft-unreviewed",
  },
  {
    id: "patience-jian-53", version: "knowledge-v1", intention: "patience", label: "Patience", labelZh: "循序", tradition: "I Ching", symbol: "漸 / Jian", hexagramNumber: 53,
    lineStructure: ["solid", "broken", "broken", "solid", "solid", "broken"], classicalQuotation: "《象》曰：山上有木，漸。君子以居賢德善俗。", sourceAttribution: "Existing Batch 01A / 01B I Ching record; draft/unreviewed.", historicalStatus: "source-recorded-unreviewed",
    modernInterpretation: "A contemporary reflection on sequence and maturation, not a guarantee that waiting produces a desired outcome.", motifIds: ["birds_001", "distant-mountain_001", "clouds_001"], explanation: "A long horizon and measured spacing are original studio choices for gradual development.", suggestedInscription: "慢一点也在路上", explanationZh: "这次推荐把顺序与时机作为现代反思角度；慢下来并不等于任何情况下都应该等待。", sourceAttributionZh: "《周易》渐卦（编辑来源记录；草稿/未审核）", modernInterpretationZh: "关于顺序与成熟的当代编辑解读；不是保证等待一定带来想要的结果。", motifGuidanceZh: "远方的路径与有节奏的标记是原创视觉隐喻，用来呈现渐进，而不是规定结局。", compositionIds: ["long-journey", "still-waters"], reviewStatus: "draft-unreviewed",
  },
];

const compositionRows: readonly (readonly [string, string, string, readonly string[], AssetStatus, string, string, string, readonly string[]])[] = [
  ["steady-growth", "Steady Growth", "growth", ["bamboo_001", "mountain_001", "rocks_001", "mist_001"], "available", "Bamboo rises from a quiet mountain horizon, with a low atmospheric wash leaving room for the inscription.", "upper-left bamboo / low mountain horizon", "open center for inscription", ["material", "background", "wash", "primary", "foreground", "cultural", "inscription", "seal"]],
  ["rising-beyond", "Rising Beyond", "growth", ["pine_001", "mountain_001", "sunrise_001", "clouds_001"], "pending-assets", "A higher horizon and morning light suggest an outward movement beyond the current frame.", "right-weighted horizon", "left-center inscription field", ["material", "background", "atmosphere", "primary", "cultural", "inscription", "seal"]],
  ["mountain-sanctuary", "Mountain Sanctuary", "protection", ["mountain_001", "pine_001", "mist_001"], "pending-assets", "A sheltered mountain composition with restrained depth and a protected central field.", "deep center horizon", "centered quiet field", ["material", "background", "wash", "primary", "cultural", "inscription", "seal"]],
  ["quiet-shelter", "Quiet Shelter", "protection", ["pine_001", "rocks_001", "auspicious-clouds_001"], "pending-assets", "A low sheltering arrangement, composed for stillness rather than spectacle.", "lower-right shelter", "upper-left breathing room", ["material", "background", "primary", "atmosphere", "cultural", "inscription", "seal"]],
  ["together-in-flight", "Together in Flight", "connection", ["birds_001", "branch_001", "wash_001"], "pending-assets", "Two light gestures share a field without collapsing into one shape.", "diagonal paired movement", "center-left open space", ["material", "wash", "supporting", "primary", "cultural", "inscription", "seal"]],
  ["lotus-harmony", "Lotus Harmony", "connection", ["lotus_001", "water-surface_001", "ripples_001"], "pending-assets", "A horizontal water composition that lets relation emerge through reflected space.", "low waterline", "upper field for inscription", ["material", "background", "wash", "primary", "cultural", "inscription", "seal"]],
  ["breaking-dawn", "Breaking Dawn", "transformation", ["sunrise_001", "mountain_001", "flowing-water_001", "dawn-wash_001"], "pending-assets", "A bright threshold where water and light change the direction of the field.", "right horizon", "left-center inscription field", ["material", "background", "atmosphere", "primary", "cultural", "inscription", "seal"]],
  ["wings-of-change", "Wings of Change", "transformation", ["butterfly_001", "plants_001", "ink-wash_001"], "pending-assets", "A small moving form against a larger atmospheric field.", "upper-right gesture", "lower-left quiet field", ["material", "wash", "primary", "foreground", "cultural", "inscription", "seal"]],
  ["returning-spring", "Returning Spring", "renewal", ["young-shoots_001", "mist_001", "morning-light_001"], "pending-assets", "Small shoots return through a pale, breathable morning field.", "lower-left growth", "center mist opening", ["material", "background", "wash", "primary", "cultural", "inscription", "seal"]],
  ["plum-in-bloom", "Plum in Bloom", "renewal", ["plum-blossom_001", "rocks_001", "ink-wash_001"], "pending-assets", "A winter branch carries a restrained sign of returning color.", "upper-left branch", "right-center inscription field", ["material", "background", "primary", "wash", "cultural", "inscription", "seal"]],
  ["long-journey", "The Long Journey", "patience", ["birds_001", "distant-mountain_001", "clouds_001"], "pending-assets", "A distant horizon and measured flight hold time open.", "small birds / far horizon", "large lower field", ["material", "background", "atmosphere", "primary", "cultural", "inscription", "seal"]],
  ["still-waters", "Still Waters", "patience", ["flowing-water_001", "rocks_001", "willow_001"], "pending-assets", "Water moves quietly around what does not need to move.", "low horizontal flow", "upper-center inscription field", ["material", "background", "wash", "primary", "cultural", "inscription", "seal"]],
];

const compositionTranslations: Record<string, { nameZh: string; descriptionZh: string }> = {
  "steady-growth": { nameZh: "稳定生长", descriptionZh: "竹影从安静的山际升起，为题词留下呼吸的空间。" },
  "rising-beyond": { nameZh: "向上而行", descriptionZh: "更高的地平线与晨光，指向画面之外的前行。" },
  "mountain-sanctuary": { nameZh: "山中安所", descriptionZh: "有节制的山景保持深度，也守住中央的安静。" },
  "quiet-shelter": { nameZh: "静默庇护", descriptionZh: "低处的庇护构图为静止而作，而不是为了炫目。" },
  "together-in-flight": { nameZh: "同行而飞", descriptionZh: "两道轻盈的姿态共享空间，却不必合成一个形状。" },
  "lotus-harmony": { nameZh: "莲与和鸣", descriptionZh: "水面的回响让关系在映照的空间中慢慢出现。" },
  "breaking-dawn": { nameZh: "破晓", descriptionZh: "水与光在明亮的门槛处改变画面的方向。" },
  "wings-of-change": { nameZh: "变化之翼", descriptionZh: "一处微小的移动，停留在更大的气息之中。" },
  "returning-spring": { nameZh: "春回", descriptionZh: "新芽在淡而通透的晨间重新出现。" },
  "plum-in-bloom": { nameZh: "梅枝初绽", descriptionZh: "冬枝承载着一丝克制而回返的色彩。" },
  "long-journey": { nameZh: "长路", descriptionZh: "远方的地平线与有节奏的飞行，让时间保持开放。" },
  "still-waters": { nameZh: "静水", descriptionZh: "水在不必移动之物周围安静地流过。" },
};

const compositionScenes: Record<string, CompositionScene> = {
  "steady-growth": { assetPlacements: { bamboo_001: { x: 0.3, y: 0.57, scale: 0.84, opacity: 0.96 }, mountain_001: { x: 0.63, y: 0.72, scale: 0.94, opacity: 0.76 }, rocks_001: { x: 0.7, y: 0.84, scale: 0.58, opacity: 0.74 }, mist_001: { x: 0.55, y: 0.56, scale: 0.9, opacity: 0.36 } }, inscription: { x: 0.66, y: 0.2, rotation: -3, orientation: "vertical", fontSize: 21, maxWidth: 260 }, seal: { x: 0.79, y: 0.86, size: 0.92 } },
  "rising-beyond": { assetPlacements: { pine_001: { x: 0.73, y: 0.52, scale: 0.88, opacity: 0.9 }, mountain_001: { x: 0.44, y: 0.74, scale: 1.08, opacity: 0.7 }, sunrise_001: { x: 0.7, y: 0.27, scale: 0.75, opacity: 0.55 }, clouds_001: { x: 0.37, y: 0.43, scale: 0.78, opacity: 0.34 } }, inscription: { x: 0.25, y: 0.27, rotation: 0, orientation: "horizontal", fontSize: 20, maxWidth: 340 }, seal: { x: 0.19, y: 0.82, size: 0.88 } },
  "mountain-sanctuary": { assetPlacements: { mountain_001: { x: 0.5, y: 0.66, scale: 1.03, opacity: 0.78 }, pine_001: { x: 0.77, y: 0.5, scale: 0.62, opacity: 0.82 }, mist_001: { x: 0.47, y: 0.52, scale: 1.02, opacity: 0.42 } }, inscription: { x: 0.5, y: 0.2, rotation: 0, orientation: "vertical", fontSize: 20, maxWidth: 260 }, seal: { x: 0.77, y: 0.87, size: 0.8 } },
  "quiet-shelter": { assetPlacements: { pine_001: { x: 0.72, y: 0.67, scale: 0.86, opacity: 0.88 }, rocks_001: { x: 0.65, y: 0.82, scale: 0.72, opacity: 0.82 }, "auspicious-clouds_001": { x: 0.3, y: 0.3, scale: 0.68, opacity: 0.3 } }, inscription: { x: 0.27, y: 0.2, rotation: -5, orientation: "vertical", fontSize: 19, maxWidth: 250 }, seal: { x: 0.24, y: 0.86, size: 0.86 } },
  "together-in-flight": { assetPlacements: { birds_001: { x: 0.66, y: 0.42, scale: 0.78, opacity: 0.9 }, branch_001: { x: 0.26, y: 0.67, scale: 0.7, opacity: 0.76 }, wash_001: { x: 0.56, y: 0.72, scale: 0.82, opacity: 0.34 } }, inscription: { x: 0.27, y: 0.25, rotation: 6, orientation: "horizontal", fontSize: 20, maxWidth: 330 }, seal: { x: 0.78, y: 0.84, size: 0.82 } },
  "lotus-harmony": { assetPlacements: { lotus_001: { x: 0.33, y: 0.7, scale: 0.74, opacity: 0.9 }, "water-surface_001": { x: 0.58, y: 0.77, scale: 0.94, opacity: 0.7 }, "ripples_001": { x: 0.62, y: 0.83, scale: 0.74, opacity: 0.45 } }, inscription: { x: 0.63, y: 0.24, rotation: 0, orientation: "vertical", fontSize: 20, maxWidth: 255 }, seal: { x: 0.21, y: 0.85, size: 0.84 } },
  "breaking-dawn": { assetPlacements: { sunrise_001: { x: 0.72, y: 0.3, scale: 0.82, opacity: 0.72 }, mountain_001: { x: 0.53, y: 0.65, scale: 0.98, opacity: 0.68 }, flowing_water_001: { x: 0.5, y: 0.82, scale: 0.9, opacity: 0.62 }, dawn_wash_001: { x: 0.56, y: 0.48, scale: 0.78, opacity: 0.3 } }, inscription: { x: 0.25, y: 0.24, rotation: -4, orientation: "horizontal", fontSize: 20, maxWidth: 340 }, seal: { x: 0.8, y: 0.84, size: 0.86 } },
  "wings-of-change": { assetPlacements: { butterfly_001: { x: 0.7, y: 0.38, scale: 0.68, opacity: 0.9 }, plants_001: { x: 0.32, y: 0.72, scale: 0.82, opacity: 0.82 }, "ink-wash_001": { x: 0.5, y: 0.6, scale: 0.84, opacity: 0.36 } }, inscription: { x: 0.26, y: 0.24, rotation: 7, orientation: "vertical", fontSize: 18, maxWidth: 240 }, seal: { x: 0.78, y: 0.85, size: 0.82 } },
  "returning-spring": { assetPlacements: { "young-shoots_001": { x: 0.32, y: 0.71, scale: 0.9, opacity: 0.9 }, mist_001: { x: 0.58, y: 0.55, scale: 0.94, opacity: 0.4 }, "morning-light_001": { x: 0.7, y: 0.28, scale: 0.72, opacity: 0.5 } }, inscription: { x: 0.67, y: 0.22, rotation: 0, orientation: "vertical", fontSize: 21, maxWidth: 240 }, seal: { x: 0.22, y: 0.87, size: 0.82 } },
  "plum-in-bloom": { assetPlacements: { "plum-blossom_001": { x: 0.28, y: 0.48, scale: 0.9, opacity: 0.9 }, rocks_001: { x: 0.67, y: 0.8, scale: 0.62, opacity: 0.72 }, "ink-wash_001": { x: 0.5, y: 0.57, scale: 0.8, opacity: 0.32 } }, inscription: { x: 0.68, y: 0.24, rotation: -2, orientation: "vertical", fontSize: 19, maxWidth: 240 }, seal: { x: 0.78, y: 0.86, size: 0.82 } },
  "long-journey": { assetPlacements: { birds_001: { x: 0.7, y: 0.4, scale: 0.58, opacity: 0.88 }, "distant-mountain_001": { x: 0.5, y: 0.7, scale: 1.02, opacity: 0.68 }, clouds_001: { x: 0.45, y: 0.5, scale: 0.76, opacity: 0.28 } }, inscription: { x: 0.28, y: 0.22, rotation: 0, orientation: "horizontal", fontSize: 20, maxWidth: 360 }, seal: { x: 0.8, y: 0.85, size: 0.84 } },
  "still-waters": { assetPlacements: { flowing_water_001: { x: 0.5, y: 0.78, scale: 0.98, opacity: 0.76 }, rocks_001: { x: 0.67, y: 0.79, scale: 0.62, opacity: 0.78 }, willow_001: { x: 0.25, y: 0.62, scale: 0.72, opacity: 0.82 } }, inscription: { x: 0.65, y: 0.21, rotation: 0, orientation: "vertical", fontSize: 19, maxWidth: 245 }, seal: { x: 0.23, y: 0.86, size: 0.82 } },
};

export const artisticCompositions: ArtisticCompositionRecipe[] = compositionRows.map(([id, name, intention, assetIds, _assetStatus, description, focalPoint, negativeSpace, layerOrder]) => ({ id, name, nameZh: compositionTranslations[id]?.nameZh ?? name, intention, recipeId: culturalRecipes.find((recipe) => recipe.intention === intention)?.id ?? "growth-sheng-46", assetIds, assetStatus: "available", description, descriptionZh: compositionTranslations[id]?.descriptionZh ?? description, focalPoint, negativeSpace, layerOrder, compatiblePalettes: ["celadon", "ink", "dawn", "cinnabar", "midnight"], scene: compositionScenes[id] ?? compositionScenes["steady-growth"] }));

export function recommendRecipe(input: string): { recipe: CulturalRecipe; confidence: "direct" | "fallback"; matchedTheme: string; explanation: string } {
  const text = input.toLocaleLowerCase().trim();
  const matches = [
    ["growth-sheng-46", ["grow", "growth", "career", "build", "progress", "事业", "发展", "成长", "工作机会"]],
    ["protection-gen-52", ["protect", "safe", "boundary", "rest", "defend", "保护", "边界", "安全", "休息"]],
    ["connection-xian-31", ["connect", "relationship", "love", "friend", "belong", "关系", "连接", "感情", "恋爱", "伴侣", "孤独"]],
    ["transformation-ge-49", ["change", "transform", "leave", "transition", "different", "改变", "转变", "换工作", "换一个方向"]],
    ["renewal-fu-24", ["renew", "return", "again", "recover", "begin again", "恢复", "重新", "重来"]],
    ["patience-jian-53", ["patience", "wait", "slow", "timing", "unfold", "焦虑", "无法工作", "等一等", "等待", "慢下来", "展开"]],
  ] as const;
  for (const [id, keywords] of matches) {
    const keyword = keywords.find((word) => text.includes(word));
    if (keyword) {
      const recipe = culturalRecipes.find((item) => item.id === id)!;
      return { recipe, confidence: "direct", matchedTheme: keyword, explanation: `${recipe.explanation} Your intention — “${input.trim()}” — points toward this starting place without treating the hexagram as a prediction.` };
    }
  }
  const recipe = culturalRecipes[0];
  return { recipe, confidence: "fallback", matchedTheme: "open intention", explanation: `${recipe.explanation} Your intention — “${input.trim()}” — is held as a reflective starting point, not a prediction.` };
}

export function getCompositionRecipe(id: string) {
  return artisticCompositions.find((composition) => composition.id === id);
}
