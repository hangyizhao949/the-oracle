import { render, screen, waitFor } from "@testing-library/react";
import userEvent from "@testing-library/user-event";
import { BrowserRouter, MemoryRouter, useLocation } from "react-router-dom";
import { afterEach, beforeEach, describe, expect, it, vi } from "vitest";

import App from "./App";
import { MockIntentionProvider } from "./data/intentionProvider";

function renderApp(initialEntries = ["/"]) {
  return render(
    <MemoryRouter initialEntries={initialEntries}>
      <LocationProbe />
      <App />
    </MemoryRouter>,
  );
}

function LocationProbe() {
  const location = useLocation();
  return <output data-testid="location">{location.pathname}{location.search}</output>;
}

function renderPagesApp(path: string) {
  window.history.replaceState({}, "", path);
  return render(
    <BrowserRouter basename="/the-oracle">
      <App />
    </BrowserRouter>,
  );
}

function saveProtectionDraft() {
  const accepted = new MockIntentionProvider().recommend("Synthetic protection prompt");
  window.localStorage.setItem("oracle:talisman-studio:v2", JSON.stringify({
    version: 2,
    intention: "Synthetic protection prompt",
    acceptedIntention: "Synthetic protection prompt",
    recipeId: accepted.recipeId,
    compositionRecipeId: accepted.compositionIds[0],
    recommendationSource: accepted.source,
    guidance: accepted,
    acceptedRecommendation: accepted,
  }));
}

describe("Phase 5A shell", () => {
  it("presents the Talisman Studio landing page with a direct creation action", () => {
    renderApp();

    expect(screen.getByRole("heading", { name: /give your wish a form/i })).toBeInTheDocument();
    expect(screen.getByRole("link", { name: /create your talisman/i })).toHaveAttribute("href", "/studio/intention");
    expect(screen.getByText(/finished artwork examples/i)).toBeInTheDocument();
    expect(screen.queryByRole("link", { name: /^ask$/i })).not.toBeInTheDocument();
  });

  it("presents the public demo shell bilingually", () => {
    renderApp();

    expect(screen.getByText("Create Your Talisman")).toBeInTheDocument();
    expect(screen.getByText("创作你的护符")).toBeInTheDocument();
    expect(screen.getByText("THE JOURNEY")).toBeInTheDocument();
    expect(screen.getByText("旅程")).toBeInTheDocument();
    expect(screen.queryByText(/Prototype compositions|draft cultural content/i)).not.toBeInTheDocument();
  });

  it("renders the culturally neutral studio landing artwork examples", () => {
    renderApp();
    expect(screen.getByLabelText(/finished talisman studio artwork examples/i)).toBeInTheDocument();
    expect(screen.getAllByAltText("")).toHaveLength(6);
  });

  it("keeps the Ask flow available as a direct route", () => {
    renderApp(["/ask"]);

    expect(screen.getByRole("heading", { name: /tell the oracle your question/i })).toBeInTheDocument();
    expect(screen.getByTestId("location")).toHaveTextContent("/ask");
  });

  it("keeps Oracle Decide as the default and exposes the Ask form state", () => {
    renderApp(["/ask"]);

    expect(screen.getByRole("combobox", { name: /tradition/i })).toHaveValue("oracle_decide");
    expect(screen.getByRole("button", { name: /open your reading/i })).toBeDisabled();
    expect(screen.getByText("0 / 500")).toBeInTheDocument();
    expect(screen.getByText("Public demo · predefined editorial guidance · no live AI")).toBeInTheDocument();
    expect(screen.getByText("公开演示 · 预设编辑引导 · 不使用实时 AI")).toBeInTheDocument();
    expect(screen.getByText("Reflection, not prediction.")).toBeInTheDocument();
    expect(screen.getByText("用于反思，而非预测。")).toBeInTheDocument();
  });

  it("provides placeholders for the later product surfaces", () => {
    renderApp(["/library"]);
    expect(screen.getByRole("heading", { name: /a living library/i })).toBeInTheDocument();
    expect(screen.getByText(/five ways of seeing/i)).toBeInTheDocument();
  });

  it("carries the demo question into the Draw transition and skips to Reveal", async () => {
    const user = userEvent.setup();
    renderApp(["/ask"]);

    await user.type(screen.getByLabelText(/your question/i), "How do I begin again?");

    await user.click(screen.getByRole("button", { name: /open your reading/i }));
    expect(screen.getByTestId("location")).toHaveTextContent("/draw");
    expect(screen.getByRole("heading", { name: /a quiet passage/i })).toBeInTheDocument();
    expect(screen.getByText(/how do i begin again/i)).toBeInTheDocument();

    await user.click(screen.getByRole("button", { name: /skip to reveal/i }));
    expect(screen.getByTestId("location")).toHaveTextContent("/reveal");
    expect(screen.getByRole("heading", { name: /reveal what is waiting/i })).toBeInTheDocument();
    expect(screen.getAllByRole("button", { name: /reveal the/i })).toHaveLength(3);
  });

  it("reveals three neutral card backs independently before continuing", async () => {
    const user = userEvent.setup();
    renderApp(["/reveal"]);

    const cards = screen.getAllByRole("button", { name: /reveal the/i });
    await user.click(cards[0]);
    expect(screen.getByText(/the mountain/i)).toBeInTheDocument();
    expect(screen.getAllByRole("button", { name: /reveal the/i })).toHaveLength(2);

    await user.click(screen.getAllByRole("button", { name: /reveal the/i })[0]);
    await user.click(screen.getAllByRole("button", { name: /reveal the/i })[0]);
    expect(screen.getByRole("link", { name: /continue to reading/i })).toBeInTheDocument();
    expect(screen.queryByText("Public demo · predefined editorial guidance · no live AI")).not.toBeInTheDocument();
    expect(screen.getByText("Reflection, not prediction.")).toBeInTheDocument();
  });

  it("opens a revealed card detail and returns to the three-card composition", async () => {
    const user = userEvent.setup();
    renderApp(["/reveal"]);

    for (const card of screen.getAllByRole("button", { name: /reveal the/i })) await user.click(card);
    await user.click(screen.getAllByRole("button", { name: /open card/i })[0]);

    expect(screen.getByRole("heading", { name: /the mountain/i })).toBeInTheDocument();
    expect(screen.getByText(/what in my life calls for stillness/i)).toBeInTheDocument();
    await user.click(screen.getByRole("button", { name: /back to the three cards/i }));
    expect(screen.getByRole("heading", { name: /reveal what is waiting/i })).toBeInTheDocument();
  });

  it("shows the saved demo reading with individual interpretations", async () => {
    const user = userEvent.setup();
    renderApp(["/reveal"]);
    for (const card of screen.getAllByRole("button", { name: /reveal the/i })) await user.click(card);
    await user.click(screen.getByRole("link", { name: /continue to reading/i }));

    expect(screen.getByRole("heading", { name: /a little room to see clearly/i })).toBeInTheDocument();
    expect(screen.getByText(/original demo verse/i)).toBeInTheDocument();
    expect(screen.getByRole("link", { name: /the mountain/i })).toBeInTheDocument();
  });
});

describe("GitHub Pages Studio navigation", () => {
  beforeEach(() => {
    window.localStorage.clear();
    vi.stubEnv("BASE_URL", "/the-oracle/");
  });
  afterEach(() => {
    vi.unstubAllEnvs();
    window.history.replaceState({}, "", "/");
  });

  it("renders the intention page from Create Your Talisman without a saved draft", async () => {
    const user = userEvent.setup();
    renderPagesApp("/the-oracle/");

    await user.click(screen.getByRole("link", { name: /create your talisman/i }));

    expect(await screen.findByRole("heading", { name: /give your wish a form/i })).toBeInTheDocument();
    expect(screen.getByRole("textbox", { name: /your intention/i })).toBeInTheDocument();
  });

  it("lets Create Your Talisman override an existing draft", async () => {
    const user = userEvent.setup();
    saveProtectionDraft();
    renderPagesApp("/the-oracle/");

    await user.click(screen.getByRole("link", { name: /create your talisman/i }));

    expect(await screen.findByRole("heading", { name: /give your wish a form/i })).toBeInTheDocument();
    expect(screen.getByRole("textbox", { name: /your intention/i })).toHaveValue("Synthetic protection prompt");
  });

  it("lets Edit Intention reach the rendered intention page instead of restoring the editor", async () => {
    const user = userEvent.setup();
    saveProtectionDraft();
    renderPagesApp("/the-oracle/studio");

    expect(screen.getByRole("heading", { name: /艮 \/ gen/i })).toBeInTheDocument();
    await user.click(screen.getByRole("button", { name: /change intention|修改意图/i }));

    expect(await screen.findByRole("heading", { name: /give your wish a form/i })).toBeInTheDocument();
    expect(screen.getByRole("textbox", { name: /your intention/i })).toHaveValue("Synthetic protection prompt");
  });

  it("renders persisted guidance when Back to Guidance is selected", async () => {
    const user = userEvent.setup();
    saveProtectionDraft();
    renderPagesApp("/the-oracle/studio");

    await user.click(screen.getByRole("button", { name: /back to guidance|返回引导/i }));

    expect(await screen.findByRole("heading", { name: /your guidance.*你的引导/i })).toBeInTheDocument();
    expect(screen.getByText("Synthetic protection prompt")).toBeInTheDocument();
    expect(screen.getByRole("heading", { name: /艮 \/ gen/i })).toBeInTheDocument();
  });

  it("preserves studio edits through Guidance and back into Studio", async () => {
    const user = userEvent.setup();
    saveProtectionDraft();
    renderPagesApp("/the-oracle/studio");

    await user.click(screen.getByRole("tab", { name: /inscription/i }));
    await user.clear(screen.getByLabelText(/personal inscription/i));
    await user.type(screen.getByLabelText(/personal inscription/i), "A steady mark");
    await user.click(screen.getByRole("button", { name: /back to guidance|返回引导/i }));
    await user.click(await screen.findByRole("link", { name: /enter the artwork editor/i }));
    await user.click(screen.getByRole("tab", { name: /inscription/i }));

    expect(await screen.findByLabelText(/personal inscription/i)).toHaveValue("A steady mark");
    expect(screen.getByRole("heading", { name: /艮 \/ gen/i })).toBeInTheDocument();
  });

  it("uses the newly submitted intention instead of a stale draft recommendation", async () => {
    const user = userEvent.setup();
    saveProtectionDraft();
    renderPagesApp("/the-oracle/studio/intention");

    await user.clear(screen.getByRole("textbox", { name: /your intention/i }));
    await user.type(screen.getByRole("textbox", { name: /your intention/i }), "Synthetic patience prompt");
    await user.click(screen.getByRole("button", { name: /find a cultural starting point/i }));

    expect(await screen.findByRole("heading", { name: /patience/i })).toHaveTextContent("漸");
    expect(JSON.parse(window.localStorage.getItem("oracle:talisman-studio:v2") ?? "{}").recipeId).toBe("patience-jian-53");
  });

  it.each([
    [/意图|Intention/i, /give your wish a form/i, "/the-oracle/studio/intention"],
    [/引导|Guidance/i, /your guidance.*你的引导/i, "/the-oracle/studio/guidance"],
    [/工作室|Studio/i, /艮 \/ gen/i, "/the-oracle/studio"],
  ] as const)("renders the destination for JourneyNav %s links under the GitHub Pages basename", async (linkName, destinationHeading, expectedHref) => {
    const user = userEvent.setup();
    saveProtectionDraft();
    renderPagesApp("/the-oracle/studio");

    const link = screen.getByRole("link", { name: linkName });
    expect(link).toHaveAttribute("href", expectedHref);
    await user.click(link);

    expect(await screen.findByRole("heading", { name: destinationHeading })).toBeInTheDocument();
    expect(window.location.pathname).toMatch(/^\/the-oracle\/studio(?:\/intention|\/guidance)?$/u);
  });

  it("keeps the rendered recommendation through browser back and forward navigation", async () => {
    const user = userEvent.setup();
    saveProtectionDraft();
    renderPagesApp("/the-oracle/studio");

    await user.click(screen.getByRole("button", { name: /back to guidance/i }));
    expect(await screen.findByRole("heading", { name: /your guidance.*你的引导/i })).toBeInTheDocument();

    window.history.back();
    await waitFor(() => expect(window.location.pathname).toBe("/the-oracle/studio"));
    expect(screen.getByRole("button", { name: /back to guidance/i })).toBeInTheDocument();

    window.history.forward();
    await waitFor(() => expect(window.location.pathname).toBe("/the-oracle/studio/guidance"));
    expect(screen.getByRole("heading", { name: /your guidance.*你的引导/i })).toBeInTheDocument();
  });

  it("rehydrates the same recommendation after a Studio route refresh", () => {
    saveProtectionDraft();
    const view = renderPagesApp("/the-oracle/studio");
    expect(screen.getByRole("heading", { name: /艮 \/ gen/i })).toBeInTheDocument();

    view.unmount();
    renderPagesApp("/the-oracle/studio");

    expect(screen.getByRole("heading", { name: /艮 \/ gen/i })).toBeInTheDocument();
    expect(screen.queryByRole("heading", { name: /升 \/ sheng/i })).not.toBeInTheDocument();
  });
});
