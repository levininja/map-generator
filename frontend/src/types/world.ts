export const ROCK_TYPES = [
  "basalt",
  "granite",
  "limestone",
  "sandstone",
  "volcanic_basalt",
  "metamorphic",
] as const;

export const SOIL_TYPES = [
  "alluvial",
  "peat",
  "laterite",
  "desert_sand",
  "volcanic",
  "glacial_till",
  "loam",
  "clay",
] as const;

export const BIOMES = [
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
] as const;

export const PLATE_TYPES = ["continental", "oceanic"] as const;
export const GENERATION_STATUSES = ["pending", "running", "complete", "failed"] as const;

export type RockType = (typeof ROCK_TYPES)[number];
export type SoilType = (typeof SOIL_TYPES)[number];
export type Biome = (typeof BIOMES)[number];
export type PlateType = (typeof PLATE_TYPES)[number];
export type GenerationStatus = (typeof GENERATION_STATUSES)[number];

export interface WorldParams {
  seed: number;
  planet_size: number;
  water_coverage: number;
  axial_tilt: number;
}

export interface HexCell {
  q: number;
  r: number;
  elevation: number;
  rock_type: RockType | null;
  soil_type: SoilType | null;
  biome: Biome | null;
  temperature: number | null;
  precipitation: number | null;
  precip_snow_ratio: number;
  river_id: number | null;
  is_glaciated: boolean;
  ocean_current_modifier: number;
}

export interface PlateData {
  id: number;
  boundary_hexes: Array<[number, number]>;
  direction: [number, number];
  speed: number;
  plate_type: PlateType;
}

export interface WorldState {
  params: WorldParams;
  hex_grid: HexCell[];
  status: GenerationStatus;
  current_step: number;
  error_message: string | null;
}
