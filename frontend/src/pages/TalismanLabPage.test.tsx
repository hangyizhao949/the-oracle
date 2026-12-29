import { fireEvent, render, screen } from "@testing-library/react";
import { describe, expect, it } from "vitest";

import { TalismanLabPage } from "./TalismanLabPage";

describe("TalismanLabPage", () => {
  it("switches palette and composition without replacing the artwork state", () => {
    render(<TalismanLabPage />);

    fireEvent.click(screen.getByRole("button", { name: /Cinnabar/i }));
    expect(screen.getByTestId("growth-artwork")).toHaveAttribute("data-palette", "cinnabar");

    fireEvent.click(screen.getByRole("button", { name: /The Seal/i }));
    expect(screen.getByTestId("growth-artwork")).toHaveAttribute("data-composition", "seal");
    expect(screen.getAllByText("Growth").length).toBeGreaterThanOrEqual(1);
  });

  it("toggles independent layer visibility and preserves user text", () => {
    render(<TalismanLabPage />);

    const layerToggle = screen.getByRole("checkbox", { name: /Primary illustration/i });
    expect(layerToggle).toBeChecked();
    fireEvent.click(layerToggle);
    expect(layerToggle).not.toBeChecked();

    const sealInput = screen.getByRole("textbox", { name: "Personal seal" });
    fireEvent.change(sealInput, { target: { value: "林" } });
    expect(screen.getByText("林")).toBeInTheDocument();
  });
});
