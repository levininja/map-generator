# Planet Map Generator

A procedural planet generator that produces realistic hex-based maps with tectonic geology, climate systems (Coriolis bands, ocean currents, monsoon patterns), and biomes. Designed for simulation, worldbuilding, and game use.

## Architecture

| Layer | Technology | Responsibility |
|---|---|---|
| Computation | Python 3.12+ / FastAPI | All simulation: tectonics, climate, biomes, noise |
| Frontend | React / TypeScript | Menu pages, map viewer, world browser |
| Database | PostgreSQL | Saved worlds (seed + parameters), cached region data |
| Rendering | deck.gl | WebGL hex rendering; handles 1M+ hexes, native zoom support |

## Key Technical Decisions

### Hex coordinate system
Cube coordinates (q, r, s) where q + r + s = 0, stored as (q, r) with s computed as -q - r. Every spatial algorithm (wind propagation, rain shadow, river routing, flood fill, plate boundary detection) benefits from constant 6-neighbor offsets — no row-parity branching anywhere in the codebase.

### Planet projection
Cylindrical / equirectangular: east and west edges wrap. Top and bottom 20% of latitudes are excluded — polar regions where hex geometry degrades toward a degenerate pole point. Effective latitude range is approximately ±72°.

### Grid resolution and zoom

**Generation levels** (what gets computed):

| Level | Resolution | Hex count (Earth-size) | When generated |
|---|---|---|---|
| Gen L1 | 100 km/hex | ~100k | At world creation; whole planet |
| Gen L2 | 10 km/hex | ~1.5M total (per region) | Background, for current viewport; lazy for other regions |
| Gen L3 | 1 km/hex | ~500M total (per region) | On demand per region, with user prompt |

**Display zoom levels** (what the user navigates):

| Display Level | Viewport Scale | Data Source | When Available |
|---|---|---|---|
| Z1 | 1500 km | Gen L1 | After world creation |
| Z2 | 300 km | Gen L1 | After world creation |
| Z3 | 100 km | Gen L1 | After world creation |
| Z4 | 10 km | Gen L2 | After L2 generated for region |
| Z5 | 1 km | Gen L3 | After L3 generated for region (prompted) |

Z1–Z3 are viewport scaling of the same Gen L1 data — no new generation. Z4 and Z5 require finer data and load lazily per region.

**UX flow:**
1. World creation → Gen L1 computed → user sees planet at Z1; can navigate Z1–Z3 freely
2. Gen L2 generates in background for current viewport region; when done, Z4 unlocks with notification
3. User zooms to Z4 → alert: "Generate 1 km detail for this region?" — user confirms to trigger Gen L3
4. Surrounding viewport regions preloaded automatically for smooth scrolling
5. Fuzzy downsampled placeholder shown when region data not yet available (fast scroll or minimap jump)
6. Gen L2/L3 seeds stored in DB per region (`hash(world_seed + level + region_q + region_r)`) — revisiting same area reproduces identical detail

### Tectonic simulation
Voronoi-based plate decomposition with power-law size distribution (few large plates, many small microplates — matching Earth's profile). Each plate assigned direction and speed. Boundary types determine terrain:

- **Convergent (continental-continental)** → mountain range; age variation produces older eroded ranges alongside younger sharp ones
- **Convergent (oceanic subduction)** → subduction trench
- **Divergent** → rift valley (land) or mid-ocean ridge (ocean)
- **Transform** → fault line, minor relief variation

Single-pass simulation. Central-Asian-style complexity comes from multiple plates colliding a central landmass from different directions simultaneously — well-captured by irregular Voronoi boundaries. True sequential orogeny (obliterated ancient ranges) deferred to v2.

### Generation pipeline

Steps 1–17 run sequentially at L1, then at L2. L3 refines within L2 constraints.

```
1.  Map size             — planet size → gravity → equatorial circumference → hex count per row;
                           map height = hex_count_equator × 0.4 (±72° latitude range)
2.  Tectonic plates      — Voronoi partition with power-law size distribution
3.  Plate motion         — direction, speed, and boundary type per plate pair
4.  Elevation            — mountains, rifts, trenches, plains from boundary types;
                           mountain age variation (older = lower, more eroded)
5.  Asteroid bombardment — power-law crater size distribution; craters modify elevation map;
                           large impacts create basins (potential crater lakes at step 9)
6.  Volcanic hotspots    — mantle plume island chains in ocean plates;
                           calderas; volcanic basalt rock type assigned
7.  Water level          — apply cutoff to elevation → land/ocean delineation;
                           resolves: mountain range vs. archipelago, rift valley vs. ocean rift,
                           impact basin vs. crater lake
8.  Parent rock type     — geology from plate type and boundary proximity
                           (basalt near ridges/hotspots, granite in continental cores, limestone in
                           ancient shallow seas, etc.)
9.  Tectonic/volcanic/   — place water bodies that don't require precipitation:
    crater lakes           rift lakes, calderas, impact basins below local drainage level
10. Coriolis bands       — base wind patterns from latitude (Hadley/Ferrel/Polar cells);
                           modified by major mountain ranges and high plateaus
                           (range deflection, plateau-driven monsoon thermal gradients);
                           output: prevailing wind direction per hex + monsoon zone flag
11. Ocean currents       — simplified Coriolis gyres (clockwise NH, counterclockwise SH);
                           warm western boundary currents, cold eastern boundary currents;
                           output: temperature modifier (±°C) per coastal hex
12. Temperature          — latitude insolation curve + elevation lapse rate (−6.5°C/1000m)
                           + maritime proximity modifier + ocean current modifier
13. Glaciation           — permanent ice where temperature below threshold (high latitude)
                           or above snowline (high elevation); modify terrain: U-shaped
                           valleys, fjords at coast; adjust sea level; flag glaciated hexes
                           (no liquid rivers; distinct biome category)
14. Precipitation        — wind bands carry moisture over ocean, dry over land;
                           orographic: windward precipitation + leeward rain shadow;
                           monsoon zones: wet/dry seasonal patterns;
                           temperature → classify as rain / mixed / snow (ratio per hex)
15. Rivers               — flow routing: steepest descent to ocean or lake;
                           width proportional to catchment area × precipitation;
                           skip glaciated hexes;
                           major rivers at L1/L2; tributaries at L3 within L2 drainage basins;
                           delta flagged where large rivers reach coast
16. Soil modification    — parent rock + water effects → actual soil type:
                           alluvial (river floodplains), peat (waterlogged lowlands),
                           laterite (hot-wet tropics), desert sand/pavement, volcanic fertile soil,
                           glacial till (post-glacial zones)
17. Biome assignment     — latitude + elevation + temperature + precipitation + rain/snow ratio
                           + soil + coastal proximity + river/lake presence + glaciation flag
                           → biome classification (tropical rainforest, savanna, desert,
                           mediterranean, temperate forest, taiga, tundra, alpine,
                           polar ice, wetland, mangrove coast, river delta, and more)
```

### Async generation
REST polling. After world creation request, client polls `GET /api/worlds/{id}/status` which returns current pipeline step (1–17), step name, and completion percentage.

## Planet Parameters

| Parameter | Default | Notes |
|---|---|---|
| Axial tilt | 23° | Locked in v1; determines insolation bands and season intensity |
| Water coverage | ~71% | Earth default; sets water-level cutoff applied to the elevation map |
| Planet size | Earth-sized | Sets gravity → max mountain height; lower bound = minimum size for geothermal activity |

### Gravity and map size
Planet size → assume Earth-like density → derive surface gravity. Gravity caps maximum mountain height (higher gravity → lower max elevation). Equatorial circumference for the given planet size → hex count per row. Map height = hex_count_equator × 0.4 (accounts for ±72° latitude range after pole exclusion).

## Pages

- **New World** — parameter input → generate planet → view and optionally save with seed
- **Saved Worlds** — browse worlds stored in PostgreSQL by seed; load any saved world
- **Map Viewer** — interactive hex map; layer toggles (elevation, biomes, temperature, precipitation, tectonic plates, ocean currents); zoom Z1→Z5 with lazy region loading and fuzzy placeholder

## Development Status

Architecture and design phase. See `MILESTONES.md` for implementation plan.

---

## License

MIT License

Copyright (c) 2026 levininja

Permission is hereby granted, free of charge, to any person obtaining a copy of this software and associated documentation files (the "Software"), to deal in the Software without restriction, including without limitation the rights to use, copy, modify, merge, publish, distribute, sublicense, and/or sell copies of the Software, and to permit persons to whom the Software is furnished to do so, subject to the following conditions:

The above copyright notice and this permission notice shall be included in all copies or substantial portions of the Software.

THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY, FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM, OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN THE SOFTWARE.
