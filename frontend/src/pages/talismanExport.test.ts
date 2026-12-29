import { describe, expect, it, vi } from "vitest";

import { inlineSvgImages, inlineSvgPresentationStyles, prepareSvgForExport } from "./TalismanStudioPage";

describe("talisman PNG export preparation", () => {
  it("embeds external artwork references before SVG serialization", async () => {
    vi.stubGlobal("fetch", vi.fn(async () => ({ ok: true, blob: async () => ({ type: "image/png", arrayBuffer: async () => new TextEncoder().encode("png-bytes").buffer }) })));
    const svg = document.createElementNS("http://www.w3.org/2000/svg", "svg");
    const image = document.createElementNS("http://www.w3.org/2000/svg", "image");
    image.setAttribute("href", "/assets/talisman/growth/illustrations/bamboo_001.png");
    svg.append(image);

    await inlineSvgImages(svg);

    expect(image.getAttribute("href")).toMatch(/^data:image\/png;base64,/);
  });

  it("removes prototype-only captions from exported artwork", () => {
    const svg = document.createElementNS("http://www.w3.org/2000/svg", "svg");
    const caption = document.createElementNS("http://www.w3.org/2000/svg", "g");
    caption.setAttribute("class", "growth-artwork__caption");
    caption.textContent = "PROTOTYPE / DRAFT CULTURAL CONTENT";
    svg.append(caption);

    const prepared = prepareSvgForExport(svg);
    expect(prepared.querySelector(".growth-artwork__caption")).toBeNull();
    expect(svg.querySelector(".growth-artwork__caption")).not.toBeNull();
  });

  it("keeps export geometry at the same portrait ratio as the live artwork", () => {
    const svg = document.createElementNS("http://www.w3.org/2000/svg", "svg");
    const prepared = prepareSvgForExport(svg);

    expect(prepared).toHaveAttribute("viewBox", "0 0 900 1200");
    expect(prepared).toHaveAttribute("preserveAspectRatio", "xMidYMid meet");
    expect(prepared).toHaveAttribute("width", "1800");
    expect(prepared).toHaveAttribute("height", "2400");
  });

  it("inlines computed SVG presentation styles so export matches the live artwork", () => {
    const svg = document.createElementNS("http://www.w3.org/2000/svg", "svg");
    const paper = document.createElementNS("http://www.w3.org/2000/svg", "rect");
    paper.setAttribute("class", "growth-artwork__paper");
    const inscription = document.createElementNS("http://www.w3.org/2000/svg", "text");
    inscription.setAttribute("class", "growth-artwork__classical-inscription");
    svg.append(paper, inscription);
    const clone = prepareSvgForExport(svg);
    vi.stubGlobal("getComputedStyle", vi.fn((element: Element) => ({
      getPropertyValue: (property: string) => element === paper && property === "fill" ? "rgb(227, 233, 220)" : element === inscription && property === "font-size" ? "19px" : element === inscription && property === "font-family" ? '"Noto Serif CJK SC", serif' : "",
    })));

    inlineSvgPresentationStyles(svg, clone);

    expect(clone.querySelector(".growth-artwork__paper")).toHaveAttribute("fill", "rgb(227, 233, 220)");
    expect(clone.querySelector(".growth-artwork__classical-inscription")).toHaveAttribute("font-size", "19px");
    expect(clone.querySelector(".growth-artwork__classical-inscription")).toHaveAttribute("font-family", '"Noto Serif CJK SC", serif');
  });
});
