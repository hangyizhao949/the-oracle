import { render, screen } from "@testing-library/react";
import userEvent from "@testing-library/user-event";
import { MemoryRouter, useLocation } from "react-router-dom";
import { describe, expect, it } from "vitest";

import App from "./App";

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

describe("Phase 5A shell", () => {
  it("presents the Talisman Studio landing page with a direct creation action", () => {
    renderApp();

    expect(screen.getByRole("heading", { name: /give your wish a form/i })).toBeInTheDocument();
    expect(screen.getByRole("link", { name: /create your talisman/i })).toHaveAttribute("href", "/studio");
    expect(screen.getByText(/finished artwork examples/i)).toBeInTheDocument();
    expect(screen.queryByRole("link", { name: /^ask$/i })).not.toBeInTheDocument();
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
    expect(screen.getByText(/demo preview/i)).toBeInTheDocument();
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
    expect(screen.getByText(/demo preview/i)).toBeInTheDocument();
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
