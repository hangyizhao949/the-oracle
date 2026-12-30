import { fireEvent, render, screen } from "@testing-library/react";
import { describe, expect, it, vi } from "vitest";

import { getInscriptionLayouts, GrowthArtwork } from "./GrowthArtwork";
import { growthAssetManifest } from "../../data/talismanLab";
import { artisticCompositions, culturalRecipes } from "../../data/culturalRecipes";

describe("GrowthArtwork", () => {
  it("renders Sheng as six independently addressable lines", () => {
    render(<GrowthArtwork />);

    expect(screen.getAllByTestId(/^hexagram-line-/)).toHaveLength(6);
    const expectedTopToBottom = ["broken", "broken", "broken", "solid", "solid", "broken"];
    expectedTopToBottom.forEach((line, index) => {
      expect(screen.getByTestId(`hexagram-line-${index + 1}`)).toHaveAttribute("data-line", line);
    });
  });

  it("uses one portrait SVG coordinate system that preserves the full artwork", () => {
    render(<GrowthArtwork />);

    const svg = screen.getByRole("img", { name: /growth talisman artwork preview/i });
    expect(svg).toHaveAttribute("viewBox", "0 0 900 1200");
    expect(svg).toHaveAttribute("preserveAspectRatio", "xMidYMid meet");
    expect(svg).toHaveAttribute("width", "900");
    expect(svg).toHaveAttribute("height", "1200");
    expect(svg.querySelector("clipPath rect")).toHaveAttribute("width", "900");
    expect(svg.querySelector("clipPath rect")).toHaveAttribute("height", "1200");
  });

  it("binds the cultural symbol and lines to the active recipe", () => {
    const patience = culturalRecipes.find((recipe) => recipe.id === "patience-jian-53")!;
    render(<GrowthArtwork culturalRecipe={patience} />);

    expect(screen.getByText("漸")).toBeInTheDocument();
    expect(screen.getByText(/Hexagram 53/)).toBeInTheDocument();
    patience.lineStructure.forEach((line, index) => {
      expect(screen.getByTestId(`hexagram-line-${index + 1}`)).toHaveAttribute("data-line", line);
    });
  });

  it("binds every supported cultural recipe without changing its meaning", () => {
    culturalRecipes.forEach((recipe) => {
      const { unmount } = render(<GrowthArtwork culturalRecipe={recipe} classicalInscription={recipe.classicalQuotation} />);
      expect(screen.getByText(recipe.symbol.split(" /")[0])).toBeInTheDocument();
      expect(screen.getByText(new RegExp(`Hexagram ${recipe.hexagramNumber}`))).toBeInTheDocument();
      expect(screen.getByText(recipe.classicalQuotation)).toBeInTheDocument();
      recipe.lineStructure.forEach((line, index) => {
        expect(screen.getByTestId(`hexagram-line-${index + 1}`)).toHaveAttribute("data-line", line);
      });
      unmount();
    });
  });

  it("shows the configured inscription as real SVG text", () => {
    render(<GrowthArtwork inscription="地中生木，升" />);

    expect(screen.getByText("地中生木，升")).toBeInTheDocument();
  });

  it("renders the classical quotation once and omits an empty personal inscription", () => {
    const recipe = culturalRecipes.find((item) => item.id === "patience-jian-53")!;
    const { container } = render(<GrowthArtwork culturalRecipe={recipe} classicalInscription={recipe.classicalQuotation} inscription="" />);

    expect(container.querySelectorAll(".growth-artwork__classical-inscription")).toHaveLength(1);
    expect(container.querySelectorAll(".growth-artwork__inscription")).toHaveLength(0);
  });

  it("keeps prototype disclosures out of the artwork while retaining the hexagram footer", () => {
    const recipe = culturalRecipes.find((item) => item.id === "patience-jian-53")!;
    render(<GrowthArtwork culturalRecipe={recipe} />);

    expect(screen.queryByText("PROTOTYPE / DRAFT CULTURAL CONTENT")).not.toBeInTheDocument();
    expect(screen.queryByText("原型 / 文化内容为草稿")).not.toBeInTheDocument();
    expect(screen.getByText(/Hexagram 53/)).toBeInTheDocument();
  });

  it("keeps the visual layer order behind the cultural symbol, inscription, and seal", () => {
    const { container } = render(<GrowthArtwork inscription="我的方向" />);
    const svg = container.querySelector("svg")!;
    const markup = svg.innerHTML;
    expect(markup.indexOf("growth-artwork__paper")).toBeLessThan(markup.indexOf("growth-artwork__hexagram"));
    expect(markup.indexOf("growth-artwork__hexagram")).toBeLessThan(markup.indexOf("growth-artwork__classical-inscription"));
    expect(markup.indexOf("growth-artwork__classical-inscription")).toBeLessThan(markup.indexOf("growth-artwork__personal-seal"));
    expect(svg.querySelectorAll(".growth-artwork__classical-inscription")).toHaveLength(1);
    expect(svg.querySelectorAll(".growth-artwork__inscription")).toHaveLength(1);
  });

  it("exposes deterministic ink-wash asset slots without requiring supplied files", () => {
    expect(growthAssetManifest.bamboo_001.file).toBe("/assets/talisman/growth/illustrations/bamboo_001.png");
    expect(growthAssetManifest.mountain_001.recoloring).toBe("original-or-grayscale-alpha");
    expect(growthAssetManifest.wash_001.semanticColorRole).toBe("wash");
    expect(growthAssetManifest.paper_001.semanticColorRole).toBe("material");

    render(<GrowthArtwork />);

    expect(screen.getByTestId("growth-artwork")).toHaveAttribute("data-asset-mode", "supplied");
    expect(screen.getByTestId("growth-asset-slot-primary")).toHaveAttribute("data-asset-status", "approved");
  });

  it("allows a composition to swap the primary motif through the manifest", () => {
    render(<GrowthArtwork primaryAssetId="mountain_001" />);

    expect(screen.getByTestId("growth-asset-slot-primary")).toHaveAttribute("data-asset-id", "mountain_001");
  });

  it("applies rotation to an explicitly placed artwork layer", () => {
    const { container } = render(<GrowthArtwork assetPlacements={{ bamboo_001: { rotation: 12 } }} />);
    expect(container.querySelector('[data-asset-id="bamboo_001"]')).toHaveAttribute("data-asset-rotation", "12");
  });

  it("reports pointer dragging for the selected artwork layer", () => {
    const onPositionChange = vi.fn();
    const { container } = render(<GrowthArtwork selectedAssetId="bamboo_001" onAssetPositionChange={onPositionChange} />);
    const svg = screen.getByRole("img", { name: /growth talisman artwork preview/i });
    const layer = container.querySelector('[data-asset-id="bamboo_001"]')!;
    Object.defineProperty(svg, "getBoundingClientRect", { value: () => ({ left: 0, top: 0, width: 900, height: 1200 }) });

    fireEvent.pointerDown(layer, { pointerId: 1 });
    const move = new Event("pointermove", { bubbles: true });
    Object.defineProperties(move, { clientX: { value: 450 }, clientY: { value: 600 } });
    fireEvent(svg, move);
    fireEvent.pointerUp(svg, { pointerId: 1 });

    expect(onPositionChange).toHaveBeenCalledWith("bamboo_001", { x: 0.5, y: 0.5 });
  });

  it("exposes palette recoloring mode without changing the cultural SVG layers", () => {
    render(<GrowthArtwork assetRenderMode="palette" />);

    expect(screen.getByTestId("growth-artwork")).toHaveAttribute("data-asset-render-mode", "palette");
    expect(screen.getByTestId("growth-asset-slot-primary")).toHaveAttribute("data-recoloring", "original-or-grayscale-alpha");
  });

  it("keeps every approved composition on its own scene map with a safe inscription and seal area", () => {
    expect(artisticCompositions).toHaveLength(12);
    const sceneSignatures = artisticCompositions.map((item) => `${item.scene.inscription.x}:${item.scene.inscription.y}:${item.scene.seal.x}:${item.scene.seal.y}`);
    expect(new Set(sceneSignatures).size).toBe(12);
    artisticCompositions.forEach((item) => {
      expect(item.scene.inscription.maxWidth).toBeGreaterThan(200);
      expect(item.scene.seal.x).toBeGreaterThan(0.08);
      expect(item.scene.seal.x).toBeLessThan(0.92);
      expect(item.scene.seal.y).toBeGreaterThan(0.08);
      expect(item.scene.seal.y).toBeLessThan(0.92);
    });
  });

  it("renders the configured contemporary seal without adding a second quotation", () => {
    const recipe = culturalRecipes.find((item) => item.id === "patience-jian-53")!;
    const { container } = render(<GrowthArtwork culturalRecipe={recipe} seal={{ text: "平安喜乐", style: "reversed", shape: "vertical", color: "dark-red", size: 1.1, x: 0.7, y: 0.8, visible: true }} />);
    expect(container.querySelector('[data-testid="personal-seal"]')).toHaveAttribute("data-seal-shape", "vertical");
    expect(container.querySelector('[data-testid="personal-seal"]')).toHaveAttribute("data-seal-style", "reversed");
    expect(container.querySelectorAll(".growth-artwork__classical-inscription")).toHaveLength(1);
  });

  it("keeps product titles outside the artwork canvas", () => {
    const { container } = render(<GrowthArtwork culturalRecipe={culturalRecipes[0]} />);
    expect(container.querySelector("svg")?.textContent).not.toContain("Growth");
    expect(container.querySelector(".growth-artwork__caption strong")).toBeNull();
  });

  it("uses the editable seal position instead of silently overriding it with the scene default", () => {
    const recipe = culturalRecipes.find((item) => item.id === "patience-jian-53")!;
    const { container } = render(<GrowthArtwork culturalRecipe={recipe} compositionScene={artisticCompositions.find((item) => item.id === "long-journey")?.scene} seal={{ text: "山", style: "vermilion", shape: "square", color: "vermilion", size: 1, x: 0.22, y: 0.28, visible: true }} />);
    expect(container.querySelector('[data-testid="personal-seal"]')).toHaveAttribute("transform", expect.stringContaining("translate(167"));
  });

  it("keeps a Latin name intact and expands the seal horizontally", () => {
    const { container } = render(<GrowthArtwork seal={{ text: "Sample Name", style: "vermilion", shape: "square", color: "vermilion", size: 1, x: 0.7, y: 0.8, visible: true }} />);
    const seal = container.querySelector('[data-testid="personal-seal"]')!;
    expect(seal).toHaveAttribute("data-seal-shape", "horizontal");
    expect(seal.textContent).toBe("Sample Name");
    expect(seal.querySelector("text")).toHaveAttribute("style", expect.stringContaining("letter-spacing"));
  });

  it("uses the same explicit seal layout data for preview and export cloning", () => {
    const { container } = render(<GrowthArtwork seal={{ text: "平安喜乐", style: "reversed", shape: "square", layout: "auto", color: "dark-red", size: 1, x: 0.7, y: 0.8, visible: true }} />);
    const seal = container.querySelector('[data-testid="personal-seal"]')!;
    expect(seal).toHaveAttribute("data-seal-layout", "auto");
    expect(seal.querySelectorAll("tspan")).toHaveLength(2);
    expect(seal.querySelector("text")?.getAttribute("style")).toContain("font-size");
  });

  it("keeps historical and personal inscriptions inside safe, separate bounds for every composition", () => {
    const longChinese = "艮其背，不獲其身；行其庭，不見其人。无咎。";
    const longEnglish = "A long personal inscription that should remain measurable and inside the portrait field";

    artisticCompositions.forEach((composition) => {
      const layouts = getInscriptionLayouts(composition.scene.inscription, longChinese, longEnglish);
      expect(layouts.classical.y).toBeGreaterThan(0.08);
      expect(layouts.classical.y).toBeLessThan(0.92);
      expect(layouts.personal.y).toBeGreaterThan(0.08);
      expect(layouts.personal.y).toBeLessThan(0.92);
      expect(layouts.classical.y).not.toBe(layouts.personal.y);
      expect(Math.abs(layouts.classical.y - layouts.personal.y)).toBeGreaterThan(0.04);
      expect(layouts.classical.x).toBeGreaterThan(0.08);
      expect(layouts.classical.x).toBeLessThan(0.92);
    });
  });

  it("uses the same bounded layouts for preview text layers", () => {
    const composition = artisticCompositions.find((item) => item.id === "steady-growth")!;
    const { container } = render(
      <GrowthArtwork
        compositionScene={composition.scene}
        classicalInscription="艮其背，不獲其身；行其庭，不見其人。无咎。"
        inscription="A steady mark"
      />,
    );
    const classical = container.querySelector('[data-testid="classical-inscription"]')!;
    const personal = container.querySelector('[data-testid="personal-inscription"]')!;
    expect(classical).toHaveAttribute("data-inscription-role", "historical");
    expect(personal).toHaveAttribute("data-inscription-role", "personal");
    expect(classical).toHaveAttribute("data-inscription-bounds", expect.stringContaining("safe"));
    expect(personal).toHaveAttribute("data-inscription-bounds", expect.stringContaining("safe"));
    expect(classical.getAttribute("transform")).not.toBe(personal.getAttribute("transform"));
  });
});
