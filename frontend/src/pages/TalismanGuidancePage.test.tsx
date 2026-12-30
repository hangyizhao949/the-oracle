import { render, screen } from "@testing-library/react";
import { MemoryRouter } from "react-router-dom";
import { beforeEach, describe, expect, it } from "vitest";

import { MockIntentionProvider } from "../data/intentionProvider";
import { TalismanGuidancePage } from "./TalismanGuidancePage";

describe("TalismanGuidancePage", () => {
  beforeEach(() => window.localStorage.clear());

  it("shows the accepted intention, canonical historical layer, and original guidance separately", () => {
    const guidance = new MockIntentionProvider().recommend("示例：团队合作关系");
    window.localStorage.setItem("oracle:talisman-studio:v2", JSON.stringify({
      version: 2,
      intention: "示例：团队合作关系",
      recipeId: guidance.recipeId,
      guidance,
    }));

    render(<MemoryRouter><TalismanGuidancePage /></MemoryRouter>);

    expect(screen.getByRole("heading", { name: /your guidance.*你的引导/i })).toBeInTheDocument();
    expect(screen.queryByRole("heading", { name: /从你的问题开始/ })).not.toBeInTheDocument();
    expect(screen.getAllByText(/示例：团队合作关系/)).toHaveLength(2);
    expect(screen.getAllByText(/历史文本/).length).toBeGreaterThanOrEqual(1);
    expect(screen.getAllByText(/当代编辑解读/).length).toBeGreaterThanOrEqual(1);
    expect(screen.getAllByText(/原创个人题词/).length).toBeGreaterThanOrEqual(1);
    expect(screen.getAllByText(/不是古代引文/)).toHaveLength(2);
    expect(screen.getByLabelText(/六爻结构/)).toBeInTheDocument();
  });

  it("keeps Chinese guidance labels coherent and renders the hexagram top-to-bottom", () => {
    const guidance = new MockIntentionProvider().recommend("示例：稳定的感情");
    window.localStorage.setItem("oracle:talisman-studio:v2", JSON.stringify({
      version: 2,
      intention: "示例：稳定的感情",
      recipeId: guidance.recipeId,
      guidance,
    }));

    render(<MemoryRouter><TalismanGuidancePage /></MemoryRouter>);

    expect(screen.getByText("你的意图")).toBeInTheDocument();
    expect(screen.getByText("历史文本 · 草稿 / 未审核")).toBeInTheDocument();
    const lines = screen.getByLabelText(/六爻结构，从上到下/i).querySelectorAll("li");
    expect(Array.from(lines).map((line) => line.getAttribute("data-line"))).toEqual(
      ["broken", "solid", "solid", "solid", "broken", "broken"],
    );
  });

  it("prefers the accepted snapshot over stale top-level cultural metadata", () => {
    const accepted = new MockIntentionProvider().recommend("示例：保护边界");
    window.localStorage.setItem("oracle:talisman-studio:v2", JSON.stringify({
      version: 2,
      intention: "示例：保护时间和边界",
      recipeId: "growth-sheng-46",
      guidance: accepted,
      acceptedRecommendation: accepted,
    }));

    render(<MemoryRouter><TalismanGuidancePage /></MemoryRouter>);

    expect(screen.getByRole("heading", { name: /艮 \/ gen/i })).toBeInTheDocument();
    expect(screen.queryByRole("heading", { name: /升 \/ sheng/i })).not.toBeInTheDocument();
    expect(screen.getByRole("link", { name: /back to intention|返回意图/i })).toHaveAttribute("href", "/studio/intention");
  });
});
