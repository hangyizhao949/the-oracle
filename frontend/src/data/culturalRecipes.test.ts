import { describe, expect, it } from "vitest";

import { culturalRecipes, recommendRecipe, artisticCompositions, getCompositionRecipe } from "./culturalRecipes";
import { growthAssetManifest } from "./talismanLab";

describe("cultural recipe engine", () => {
  it("defines six stable, culturally scoped intention recipes", () => {
    expect(culturalRecipes).toHaveLength(6);
    expect(culturalRecipes.map((recipe) => recipe.id)).toEqual([
      "growth-sheng-46",
      "protection-gen-52",
      "connection-xian-31",
      "transformation-ge-49",
      "renewal-fu-24",
      "patience-jian-53",
    ]);
    expect(culturalRecipes.every((recipe) => recipe.reviewStatus === "draft-unreviewed")).toBe(true);
    expect(culturalRecipes.find((recipe) => recipe.id === "growth-sheng-46")?.classicalQuotation).toContain("地中生木");
  });

  it("recommends deterministically from intention text without inventing records", () => {
    expect(recommendRecipe("I need patience while this unfolds").recipe.id).toBe("patience-jian-53");
    expect(recommendRecipe("I want to grow into new work").recipe.id).toBe("growth-sheng-46");
    expect(recommendRecipe("something I cannot name").recipe.id).toBe("growth-sheng-46");
  });

  it("understands Chinese intention signals and personalizes the fallback explanation", () => {
    const result = recommendRecipe("无法工作的焦虑");
    expect(result.recipe.id).toBe("patience-jian-53");
    expect(result.explanation).toContain("无法工作的焦虑");
    expect(result.explanation).not.toBe(result.recipe.explanation);
  });

  it("keeps compositions separate from cultural recipes and exposes all supplied batch artwork", () => {
    expect(artisticCompositions).toHaveLength(12);
    expect(getCompositionRecipe("steady-growth")?.assetStatus).toBe("available");
    expect(getCompositionRecipe("lotus-harmony")?.assetStatus).toBe("available");
    expect(artisticCompositions.every((composition) => composition.assetStatus === "available")).toBe(true);
    expect(getCompositionRecipe("steady-growth")?.recipeId).toBe("growth-sheng-46");
    expect(artisticCompositions.flatMap((composition) => composition.assetIds).every((id) => growthAssetManifest[id]?.status === "approved")).toBe(true);
    expect(culturalRecipes.every((recipe) => recipe.compositionIds.every((id) => getCompositionRecipe(id)?.recipeId === recipe.id))).toBe(true);
  });

  it("keeps every intention category addressable in English or Chinese", () => {
    const inputs = ["I want to grow", "请保护我的边界", "我想建立连接", "需要改变", "我想重新开始", "无法工作的焦虑"];
    const recipeIds = inputs.map((input) => recommendRecipe(input).recipe.id);

    expect(new Set(recipeIds)).toEqual(new Set(culturalRecipes.map((recipe) => recipe.id)));
  });

  it("does not collapse distinct Chinese intention signals into Growth", () => {
    expect(recommendRecipe("我希望事业有所突破").recipe.id).toBe("growth-sheng-46");
    expect(recommendRecipe("我希望拥有一段稳定的感情").recipe.id).toBe("connection-xian-31");
    expect(recommendRecipe("我想离开现在的工作，换一个方向").recipe.id).toBe("transformation-ge-49");
    expect(recommendRecipe("请给我一点安全感和边界").recipe.id).toBe("protection-gen-52");
    expect(recommendRecipe("我想和伴侣重新建立连接").recipe.id).toBe("connection-xian-31");
    expect(recommendRecipe("我想慢慢恢复，不急着开始").recipe.id).toBe("renewal-fu-24");
    expect(recommendRecipe("我愿意等待事情自然展开").recipe.id).toBe("patience-jian-53");
  });
});
