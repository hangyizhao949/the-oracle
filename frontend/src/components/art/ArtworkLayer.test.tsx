import { render, screen } from "@testing-library/react";
import { describe, expect, it } from "vitest";

import { ArtworkLayer } from "./ArtworkLayer";
import { artworkManifest } from "../../data/artworkManifest";

describe("artwork integration", () => {
  it("describes the future Draw and Reveal asset slots without inventing provenance", () => {
    expect(artworkManifest.manuscript_corridor).toMatchObject({
      path: null,
      status: "placeholder",
      source: null,
      rights: "Pending approval",
    });
    expect(artworkManifest.unified_card_back).toMatchObject({
      path: null,
      intendedFor: "Reveal / neutral card back",
      visualLanguage: "neutral",
    });
  });

  it("keeps global surfaces neutral while reserving specificity for card art", () => {
    expect(artworkManifest.manuscript_corridor.visualLanguage).toBe("neutral");
    expect(artworkManifest.reveal_environment.visualLanguage).toBe("neutral");
    expect(artworkManifest.mountain_card_art.visualLanguage).toBe("tradition-specific");
    expect(artworkManifest.mountain_card_art.tradition).toBe("I Ching");
  });

  it("renders a supplied asset when available and exposes its manifest identity", () => {
    render(<ArtworkLayer alt="Home conceptual artwork" assetId="hero_environment" />);

    expect(screen.getByTestId("artwork-layer")).toHaveAttribute("data-artwork-status", "approved");
    expect(screen.getByTestId("artwork-layer")).toHaveAttribute("data-artwork-provenance", "user-supplied-ai-concept");
    expect(screen.getByRole("img")).toHaveAttribute("src", "/assets/brand/home-hero-background.webp");
  });

  it("keeps a missing asset on the explicit fallback path", () => {
    render(<ArtworkLayer assetId="manuscript_corridor"><span>Corridor fallback</span></ArtworkLayer>);

    expect(screen.getByTestId("artwork-layer")).toHaveAttribute("data-artwork-status", "placeholder");
    expect(screen.getByText("Corridor fallback")).toBeInTheDocument();
    expect(screen.queryByRole("img")).not.toBeInTheDocument();
  });
});
