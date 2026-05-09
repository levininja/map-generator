from __future__ import annotations

from enum import Enum
from typing import Optional

from pydantic import BaseModel, Field


class RockType(str, Enum):
    BASALT = "basalt"
    GRANITE = "granite"
    LIMESTONE = "limestone"
    SANDSTONE = "sandstone"
    VOLCANIC_BASALT = "volcanic_basalt"
    METAMORPHIC = "metamorphic"


class SoilType(str, Enum):
    ALLUVIAL = "alluvial"
    PEAT = "peat"
    LATERITE = "laterite"
    DESERT_SAND = "desert_sand"
    VOLCANIC = "volcanic"
    GLACIAL_TILL = "glacial_till"
    LOAM = "loam"
    CLAY = "clay"


class Biome(str, Enum):
    TROPICAL_RAINFOREST = "tropical_rainforest"
    TROPICAL_DRY_FOREST = "tropical_dry_forest"
    SAVANNA = "savanna"
    HOT_DESERT = "hot_desert"
    COLD_DESERT = "cold_desert"
    MEDITERRANEAN_SCRUB = "mediterranean_scrub"
    TEMPERATE_BROADLEAF_FOREST = "temperate_broadleaf_forest"
    TEMPERATE_GRASSLAND = "temperate_grassland"
    BOREAL_FOREST = "boreal_forest"
    TUNDRA = "tundra"
    POLAR_ICE = "polar_ice"
    ALPINE = "alpine"
    WETLAND = "wetland"
    MANGROVE_COAST = "mangrove_coast"
    RIVER_DELTA = "river_delta"


class PlateType(str, Enum):
    CONTINENTAL = "continental"
    OCEANIC = "oceanic"


class GenerationStatus(str, Enum):
    PENDING = "pending"
    RUNNING = "running"
    COMPLETE = "complete"
    FAILED = "failed"


class WorldParams(BaseModel):
    """Planet-level parameters that seed the generation pipeline."""

    seed: int
    planet_size: float = Field(default=1.0, gt=0, description="Earth-radius multiple; 1.0 = Earth-sized")
    water_coverage: float = Field(default=0.71, ge=0.0, le=1.0, description="Fraction of surface covered by ocean")
    axial_tilt: float = Field(default=23.0, description="Degrees; determines insolation bands and season intensity")


class HexCell(BaseModel):
    """Per-hex data produced by the generation pipeline."""

    q: int
    r: int
    elevation: float = Field(default=0.0, description="Metres above sea level; negative for ocean floor")
    rock_type: Optional[RockType] = None
    soil_type: Optional[SoilType] = None
    biome: Optional[Biome] = None
    temperature: Optional[float] = Field(default=None, description="Annual mean temperature in °C")
    precipitation: Optional[float] = Field(default=None, description="Annual precipitation in mm/year")
    precip_snow_ratio: float = Field(default=0.0, ge=0.0, le=1.0, description="Fraction of precipitation that falls as snow")
    river_id: Optional[int] = None
    is_glaciated: bool = False
    ocean_current_modifier: float = Field(default=0.0, description="Temperature modification from ocean current in °C")


class PlateData(BaseModel):
    """Tectonic plate produced by Step 2 of the pipeline."""

    id: int
    boundary_hexes: list[tuple[int, int]] = Field(description="(q, r) pairs of hexes on this plate's boundary")
    direction: tuple[float, float] = Field(description="Normalized (dx, dy) motion vector")
    speed: float = Field(gt=0, description="Plate speed in arbitrary relative units")
    plate_type: PlateType


class WorldState(BaseModel):
    """Complete runtime state of a world at any point during generation."""

    params: WorldParams
    hex_grid: list[HexCell]
    status: GenerationStatus = GenerationStatus.PENDING
    current_step: int = Field(default=0, ge=0, le=17, description="Pipeline step 0 (not started) through 17 (complete)")
    error_message: Optional[str] = None
