import { cleanup, fireEvent, render, screen } from "@testing-library/react";
import { afterEach, describe, expect, it, vi } from "vitest";
import { HexMapCanvas, colorForElevation } from "./HexMapCanvas";

vi.mock("@deck.gl/react", () => ({
  default: () => <div data-testid="deckgl-canvas" />,
}));

vi.mock("@deck.gl/layers", () => ({
  PolygonLayer: class MockPolygonLayer {
    constructor(public readonly props: Record<string, unknown>) {}
  },
}));

afterEach(() => {
  cleanup();
});

describe("HexMapCanvas", () => {
  it("renders with Z1 scale by default", () => {
    render(<HexMapCanvas />);

    expect(screen.getByText("Display Level: Z1")).toBeDefined();
    expect(screen.getByText("Viewport Scale: 1500 km")).toBeDefined();
    expect(screen.getByTestId("deckgl-canvas")).toBeDefined();
  });

  it("updates level when zoom controls are used", () => {
    render(<HexMapCanvas />);

    fireEvent.click(screen.getByRole("button", { name: "Zoom In" }));
    expect(screen.getByText("Display Level: Z2")).toBeDefined();

    fireEvent.click(screen.getByRole("button", { name: "Zoom In" }));
    expect(screen.getByText("Display Level: Z3")).toBeDefined();

    fireEvent.click(screen.getByRole("button", { name: "Zoom Out" }));
    expect(screen.getByText("Display Level: Z2")).toBeDefined();
  });
});

describe("colorForElevation", () => {
  it("maps low, mid, and high elevation values to distinct colors", () => {
    expect(colorForElevation(-10)).toEqual("#0c4a6e");
    expect(colorForElevation(0)).toEqual("#3b82f6");
    expect(colorForElevation(350)).toEqual("#84cc16");
    expect(colorForElevation(900)).toEqual("#854d0e");
  });
});
