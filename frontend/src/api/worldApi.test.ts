import { describe, expect, it, vi } from "vitest";
import { createWorld, fetchWorldData, listSavedWorlds, pollWorldStatus } from "./worldApi";

describe("worldApi typed stubs", () => {
  it("createWorld rejects with a not-implemented error and does not call fetch", async () => {
    const fetchSpy = vi.spyOn(globalThis, "fetch");
    const promise = createWorld({
      seed: 42,
      planet_size: 1.0,
      water_coverage: 0.71,
      axial_tilt: 23,
    });

    await expect(promise).rejects.toThrow("createWorld is a typed stub");
    expect(fetchSpy).not.toHaveBeenCalled();
    fetchSpy.mockRestore();
  });

  it("pollWorldStatus rejects with a not-implemented error", async () => {
    await expect(pollWorldStatus("world-123")).rejects.toThrow("pollWorldStatus is a typed stub");
  });

  it("fetchWorldData rejects with a not-implemented error", async () => {
    await expect(fetchWorldData("world-123")).rejects.toThrow("fetchWorldData is a typed stub");
  });

  it("listSavedWorlds rejects with a not-implemented error", async () => {
    await expect(listSavedWorlds()).rejects.toThrow("listSavedWorlds is a typed stub");
  });
});
