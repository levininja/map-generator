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

