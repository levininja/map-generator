import { act, renderHook } from "@testing-library/react";
import { describe, expect, it } from "vitest";
import { useViewportScale } from "./useViewportScale";

describe("useViewportScale", () => {
  it("starts at Z1 with 1500km scale", () => {
    const { result } = renderHook(() => useViewportScale());

    expect(result.current.level).toBe("Z1");
    expect(result.current.scaleKm).toBe(1500);
    expect(result.current.canZoomOut).toBe(false);
    expect(result.current.canZoomIn).toBe(true);
  });

  it("zooms in and clamps at Z3", () => {
    const { result } = renderHook(() => useViewportScale());

    act(() => result.current.zoomIn());
    expect(result.current.level).toBe("Z2");
    expect(result.current.scaleKm).toBe(300);

    act(() => result.current.zoomIn());
    expect(result.current.level).toBe("Z3");
    expect(result.current.scaleKm).toBe(100);
    expect(result.current.canZoomIn).toBe(false);

    act(() => result.current.zoomIn());
    expect(result.current.level).toBe("Z3");
  });

  it("zooms out and clamps at Z1", () => {
    const { result } = renderHook(() => useViewportScale());

    act(() => {
      result.current.setLevel("Z3");
      result.current.zoomOut();
    });
    expect(result.current.level).toBe("Z2");

    act(() => {
      result.current.zoomOut();
      result.current.zoomOut();
    });
    expect(result.current.level).toBe("Z1");
  });
});
