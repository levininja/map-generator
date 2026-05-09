import { describe, expect, it } from "vitest";
import {
  BIOMES,
  GENERATION_STATUSES,
  PLATE_TYPES,
  ROCK_TYPES,
  SOIL_TYPES,
  type HexCell,
  type PlateData,
  type WorldParams,
  type WorldState,
} from "./world";

describe("world types contract", () => {
  it("exports required rock, soil, plate, and status values", () => {
    expect(ROCK_TYPES).toContain("basalt");
    expect(ROCK_TYPES).toContain("granite");
    expect(SOIL_TYPES).toContain("alluvial");
    expect(SOIL_TYPES).toContain("glacial_till");
    expect(PLATE_TYPES).toEqual(["continental", "oceanic"]);
    expect(GENERATION_STATUSES).toEqual(["pending", "running", "complete", "failed"]);
  });

  it("exports the full v1 biome set", () => {
    const expectedBiomes = [
      "tropical_rainforest",
      "tropical_dry_forest",
      "savanna",
      "hot_desert",
      "cold_desert",
      "mediterranean_scrub",
      "temperate_broadleaf_forest",
      "temperate_grassland",
      "boreal_forest",
      "tundra",
      "polar_ice",
      "alpine",
      "wetland",
      "mangrove_coast",
      "river_delta",
    ];

    expect(BIOMES).toEqual(expectedBiomes);
  });

  it("supports world model objects that mirror backend structure", () => {
    const params: WorldParams = {
      seed: 42,
      planet_size: 1,
      water_coverage: 0.71,
      axial_tilt: 23,
    };
    const hex: HexCell = {
      q: 0,
      r: 0,
      elevation: 15,
      rock_type: "granite",
      soil_type: "loam",
      biome: "temperate_broadleaf_forest",
      temperature: 12,
      precipitation: 900,
      precip_snow_ratio: 0.1,
      river_id: null,
      is_glaciated: false,
      ocean_current_modifier: 1.2,
    };
    const plate: PlateData = {
      id: 1,
      boundary_hexes: [
        [0, 1],
        [1, 0],
      ],
      direction: [0.6, 0.8],
      speed: 2.5,
      plate_type: "continental",
    };
    const state: WorldState = {
      params,
      hex_grid: [hex],
      status: "running",
      current_step: 5,
      error_message: null,
    };

    expect(state.params.seed).toBe(42);
    expect(state.hex_grid[0].biome).toBe("temperate_broadleaf_forest");
    expect(plate.plate_type).toBe("continental");
  });
});
