import { fireEvent, render, screen, waitFor } from "@testing-library/react";
import { beforeEach, describe, expect, it, vi } from "vitest";

import { TalismanStudioPage } from "./TalismanStudioPage";
import { MockIntentionProvider } from "../data/intentionProvider";

describe("TalismanStudioPage", () => {
  beforeEach(() => window.localStorage.clear());

  it("lets a user choose a motif, edit personal details, undo, and restore a draft", async () => {
    render(<TalismanStudioPage />);

    expect(screen.getByText(/your intention/i)).toBeInTheDocument();
    fireEvent.change(screen.getByLabelText(/your intention/i), { target: { value: "I need patience while this unfolds" } });
    fireEvent.click(screen.getByRole("button", { name: /find a cultural starting point/i }));
    await waitFor(() => expect(screen.getByRole("heading", { name: /patience · 漸 \/ jian/i })).toBeInTheDocument());
    expect(screen.getByText(/patience · 漸/i)).toBeInTheDocument();
    fireEvent.click(screen.getAllByRole("button", { name: /the long journey|still waters/i })[0]);
    fireEvent.click(screen.getByRole("tab", { name: /inscription/i }));
    fireEvent.change(screen.getByLabelText(/personal inscription/i), { target: { value: "My rising path" } });
    fireEvent.click(screen.getByRole("tab", { name: /seal/i }));
    fireEvent.change(screen.getByRole("textbox", { name: /personal seal/i }), { target: { value: "山" } });
    expect(screen.getByTestId("growth-artwork")).toHaveAttribute("data-palette", "celadon");
    expect(screen.getByText(/saved in this browser/i)).toBeInTheDocument();

    fireEvent.click(screen.getByRole("button", { name: /undo/i }));
    expect(screen.getByRole("textbox", { name: /personal seal/i })).toHaveValue("G");

    fireEvent.click(screen.getByRole("button", { name: /finish artwork/i }));
    expect(screen.getByRole("heading", { name: /your finished artwork/i })).toBeInTheDocument();
    fireEvent.click(screen.getByRole("button", { name: /return to editing/i }));
    expect(screen.getByRole("heading", { name: /patience · 漸 \/ jian/i })).toBeInTheDocument();

    window.dispatchEvent(new Event("storage"));
    await waitFor(() => expect(window.localStorage.getItem("oracle:talisman-studio:v2")).toContain("My rising path"));
  });

  it("does not revive a stale v1 draft with the Growth recipe", () => {
    window.localStorage.setItem("oracle:talisman-studio:v1", JSON.stringify({ version: 1, intention: "I need patience", recipeId: "growth-sheng-46", compositionRecipeId: "steady-growth" }));

    render(<TalismanStudioPage />);

    expect(screen.getByText(/your intention/i)).toBeInTheDocument();
    expect(screen.queryByRole("heading", { name: /growth · 升/i })).not.toBeInTheDocument();
  });

  it("reconciles a v2 mock draft whose recipe no longer matches its intention", () => {
    window.localStorage.setItem("oracle:talisman-studio:v2", JSON.stringify({ version: 2, intention: "我愿意等待事情自然展开", recipeId: "growth-sheng-46", compositionRecipeId: "steady-growth", recommendationSource: "mock-fallback" }));

    render(<TalismanStudioPage />);

    expect(screen.getByRole("heading", { name: /patience · 漸 \/ jian/i })).toBeInTheDocument();
    expect(screen.queryByRole("heading", { name: /growth · 升/i })).not.toBeInTheDocument();
  });

  it("uses the accepted recommendation snapshot instead of a stale Growth draft", () => {
    const intention = "我希望保护自己的时间和边界";
    const accepted = new MockIntentionProvider().recommend("我希望保护自己，远离外界干扰");
    expect(accepted.recipeId).toBe("protection-gen-52");
    window.localStorage.setItem("oracle:talisman-studio:v2", JSON.stringify({
      version: 2,
      intention,
      recipeId: "growth-sheng-46",
      compositionRecipeId: "steady-growth",
      recommendationSource: "openai_compatible",
      guidance: accepted,
      acceptedRecommendation: accepted,
    }));

    const fetchSpy = vi.spyOn(window, "fetch");
    render(<TalismanStudioPage />);

    expect(screen.getByRole("heading", { name: /protection · 艮 \/ gen/i })).toBeInTheDocument();
    expect(screen.queryByRole("heading", { name: /growth · 升/i })).not.toBeInTheDocument();
    expect(screen.getByText(accepted.sourceAttribution)).toBeInTheDocument();
    expect(screen.getAllByText(accepted.classicalQuotation).length).toBeGreaterThanOrEqual(1);
    expect(fetchSpy).not.toHaveBeenCalled();
    fetchSpy.mockRestore();
  });

  it("supports selecting, hiding, and transforming a non-primary layer", async () => {
    render(<TalismanStudioPage />);
    fireEvent.change(screen.getByLabelText(/your intention/i), { target: { value: "I need patience" } });
    fireEvent.click(screen.getByRole("button", { name: /find a cultural starting point/i }));
    await waitFor(() => expect(screen.getByRole("heading", { name: /patience · 漸 \/ jian/i })).toBeInTheDocument());

    fireEvent.click(screen.getByRole("button", { name: /composition/i }));
    fireEvent.click(screen.getByRole("button", { name: /select layer.*distant mountain/i }));
    expect(screen.getByText(/selected layer: distant mountain/i)).toBeInTheDocument();
    fireEvent.click(screen.getByRole("checkbox", { name: /show distant mountain/i }));
    fireEvent.change(screen.getByLabelText(/selected layer rotation/i), { target: { value: "14" } });
    expect(JSON.parse(window.localStorage.getItem("oracle:talisman-studio:v2") ?? "{}").assetPlacements["distant-mountain_001"].rotation).toBe(14);
    expect(JSON.parse(window.localStorage.getItem("oracle:talisman-studio:v2") ?? "{}").hiddenAssetIds).toContain("distant-mountain_001");
  });

  it("resets artwork edits without changing the accepted cultural identity", async () => {
    const accepted = new MockIntentionProvider().recommend("我希望保护自己，远离外界干扰");
    window.localStorage.setItem("oracle:talisman-studio:v2", JSON.stringify({
      version: 2,
      intention: "我希望保护自己的时间和边界",
      recipeId: accepted.recipeId,
      compositionRecipeId: accepted.compositionIds[0],
      recommendationSource: accepted.source,
      guidance: accepted,
      acceptedRecommendation: accepted,
    }));

    render(<TalismanStudioPage />);
    expect(screen.getByRole("heading", { name: /艮 \/ gen/i })).toBeInTheDocument();
    fireEvent.click(screen.getByRole("button", { name: /^reset$/i }));
    expect(screen.getByRole("heading", { name: /艮 \/ gen/i })).toBeInTheDocument();
    expect(screen.queryByRole("heading", { name: /升 \/ sheng/i })).not.toBeInTheDocument();
  });
});
