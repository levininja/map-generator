# Project Milestones

## How to use this document

- Work streams within a milestone can run in parallel (separate agents, each touching separate files)
- File paths were marked **[TBD]** before M1 completion and are now filled with concrete targets
- Do not begin a milestone until all listed dependencies are complete
- Tests are written before implementation per TDD; test file paths are listed explicitly

---

## M0 — Design and Architecture ✅ Complete

**Deliverables:** `README.md`, `MILESTONES.md`

---

## M1 — Scaffolding

**Goal:** Establish the full project structure. Milestone complete once scaffold exists and milestone paths are concrete before starting M2.

**Dependencies:** M0

### Stream A — Python backend
- Initialize FastAPI project at `backend/`
- `requirements.txt` (or `pyproject.toml`); virtual environment setup
- **Install:** `fastapi`, `uvicorn[standard]`, `sqlalchemy[asyncio]`, `asyncpg`, `pydantic`, `numpy`, `scipy`, `opensimplex`, `pytest`, `httpx`
- Empty FastAPI app with a `GET /health` route
- Create empty folders: `backend/core/`, `backend/models/`, `backend/api/`, `backend/generation/`, `backend/db/`

### Stream B — React/TypeScript frontend
- Initialize Vite + React + TypeScript project at `frontend/`
- **Install runtime:** `deck.gl`, `@deck.gl/react`, `react-router-dom`, tailwindcss (or preferred CSS approach)
- **Install dev:** `vitest`, `@testing-library/react`, `@testing-library/user-event`, `@types/react`
- Basic app shell with placeholder routes for three pages (New World, Saved Worlds, Map Viewer)
- Create empty folders: `frontend/src/pages/`, `frontend/src/components/`, `frontend/src/types/`, `frontend/src/api/`, `frontend/src/hooks/`

### Stream C — Config and database schema
- `.env.example` — database URL, backend secret key, frontend API base URL
- `backend/db/schema.sql` — plain SQL `CREATE TABLE` statements for `worlds` and `world_regions`
- Root `Makefile` with commands: `dev` (start backend + frontend locally), `build`, `test`

**→ M1 explicit deliverable:** All milestone path placeholders replaced with real paths before starting M2. Each sub-milestone below references exact files.

---

## M2 — Core Data Structures and Hex Foundation

**Goal:** Define the shared types and algorithms that all generation and rendering code depends on. All streams are independent of each other.

**Dependencies:** M1

### Stream A — Python hex math library
Files: `backend/core/hex_math.py`, tests: `tests/backend/core/test_hex_math.py`

Pure functions only — no world state:
- Cube coordinate neighbor lookup (6 constant offsets)
- Distance between two hexes
- Hex line drawing (used for rain shadow and river-of-sight calculations)
- Ring and range queries
- Cylindrical east-west wrap (modulo on q axis)
- Cube ↔ pixel screen coordinate conversion

### Stream B — Python world data models
Files: `backend/models/world.py`, tests: `tests/backend/models/test_world_models.py`

Pydantic or dataclass models for:
- `WorldParams` — planet size, water coverage %, axial tilt, seed
- `HexCell` — q, r, elevation, rock_type, soil_type, biome, temperature, precipitation, precip_snow_ratio, river_id, is_glaciated, ocean_current_modifier, ...
- `PlateData` — id, boundary hex set, direction vector, speed, type (continental/oceanic)
- `WorldState` — params + full hex grid + generation step progress

### Stream C — TypeScript types and API client stub
Files: `frontend/src/types/world.ts`, `frontend/src/api/worldApi.ts`

Mirror Python data models as TypeScript interfaces. Stub async functions for: create world, poll status, fetch hex data for viewport, list saved worlds. No real network calls yet — just the typed shell.

### Stream D — deck.gl hex render component (static)
Files: `frontend/src/components/HexMapCanvas.tsx`, `frontend/src/hooks/useViewportScale.ts`

Renders a hex grid from hardcoded dummy data. Supports pan and zoom at display levels Z1–Z3 (1500km, 300km, 100km viewport scales — all showing the same data at different scales). Color mapped from a single data field. No real data yet. This is the canvas all later map work builds on.

---

## M3 — Generation: Tectonics and Terrain (Pipeline Steps 1–9)

**Goal:** Produce an elevation map with geology classification and initial lakes, accessible from the UI.

**Dependencies:** M2 (data models must define shared types before any stream starts)

All streams are pure functions: well-defined inputs and outputs. Agree on I/O types from M2 before starting any stream; then all can run in parallel.

### Stream A — Map size and plate generation (Steps 1–2)
Files: `backend/generation/steps/step01_map_size.py`, `backend/generation/steps/step02_plate_generation.py`, tests: `tests/backend/generation/steps/test_step01_map_size.py`, `tests/backend/generation/steps/test_step02_plate_generation.py`

- Step 1: Derive hex-count-per-row from planet params (planet size → equatorial circumference at assumed Earth density; apply ±72° latitude range after pole exclusion)
- Step 2: Voronoi plate generation with power-law size distribution (few large plates, many small ones, matching Earth's plate count profile)

### Stream B — Plate motion and elevation (Steps 3–4)
Files: `backend/generation/steps/step03_plate_motion.py`, `backend/generation/steps/step04_elevation.py`, tests: `tests/backend/generation/steps/test_step03_plate_motion.py`, `tests/backend/generation/steps/test_step04_elevation.py`

- Step 3: Assign direction and speed per plate; classify each boundary as convergent (continental or oceanic), divergent, or transform
- Step 4: Generate elevation per hex from boundary type — convergent continental → mountain range; convergent oceanic → subduction trench; divergent → rift valley or mid-ocean ridge; transform → fault with minor relief. Include "mountain age" variation (older ranges = lower, more eroded)

### Stream C — Asteroid bombardment (Step 5)
Files: `backend/generation/steps/step05_asteroid_bombardment.py`, tests: `tests/backend/generation/steps/test_step05_asteroid_bombardment.py`

- Power-law crater size distribution (many small, few large)
- Circular crater shape applied as an elevation depression to the existing map
- Large impacts create basins deep enough to become lakes at Step 9

### Stream D — Volcanic hotspot activity (Step 6)
Files: `backend/generation/steps/step06_hotspots.py`, tests: `tests/backend/generation/steps/test_step06_hotspots.py`

- Place mantle hotspot locations (prefer ocean plates)
- Generate linear island chain in direction opposite to plate motion
- Assign volcanic basalt rock type to hotspot hexes
- Create calderas (bowl-shaped elevation depressions) at each hotspot

### Stream E — Water level, rock type, and initial lakes (Steps 7–9)
Files: `backend/generation/steps/step07_water_level.py`, `backend/generation/steps/step08_rock_type.py`, `backend/generation/steps/step09_initial_lakes.py`, tests: `tests/backend/generation/steps/test_step07_water_level.py`, `tests/backend/generation/steps/test_step08_rock_type.py`, `tests/backend/generation/steps/test_step09_initial_lakes.py`

- Step 7: Apply water-level cutoff to elevation map → land/ocean classification. This resolves: mountain range vs. archipelago, rift valley vs. ocean rift, impact basin vs. crater lake
- Step 8: Assign parent rock type per hex (basalt near ocean ridges and hotspots, granite in continental cores, limestone in shallow ancient seas, etc.)
- Step 9: Place tectonic, volcanic, and crater lakes — land-surface depressions below local drainage level that hold water without requiring precipitation

---

## M4 — Generation: Climate System (Pipeline Steps 10–14)

**Goal:** Compute wind patterns, currents, temperature, glaciation, and precipitation including snow/rain classification.

**Dependencies:** M3

### Stream A — Coriolis bands and monsoon zones (Step 10)
Files: `backend/generation/steps/step10_wind_bands.py`, tests: `tests/backend/generation/steps/test_step10_wind_bands.py`

- Base wind bands from latitude: Hadley cells (trade winds, ~0–30°), Ferrel cells (westerlies, ~30–60°), Polar cells (polar easterlies, ~60–72°)
- Modify base bands using mountain range and plateau data from Step 4: large ranges deflect winds; high plateaus with adjacent ocean create monsoon thermal gradient
- Output per hex: prevailing wind direction vector; monsoon zone flag (true if seasonal wind reversal applies)

### Stream B — Ocean currents (Step 11)
Files: `backend/generation/steps/step11_ocean_currents.py`, tests: `tests/backend/generation/steps/test_step11_ocean_currents.py`

- Simplified Coriolis gyres: clockwise in northern hemisphere, counterclockwise in southern
- Warm western boundary currents (poleward along west sides of ocean basins); cold eastern boundary currents (equatorward along east sides)
- Output: temperature modifier (±°C) per coastal and near-coastal hex

### Stream C — Temperature (Step 12)
Files: `backend/generation/steps/step12_temperature.py`, tests: `tests/backend/generation/steps/test_step12_temperature.py`

- Base from latitude: insolation curve peaking at equator
- Lapse rate: −6.5°C per 1000m elevation
- Maritime modifier: distance from ocean (continental interiors have larger seasonal swings and lower mean in cold seasons)
- Apply ocean current modifiers from Stream B
- Output: annual mean temperature and seasonal range per hex

### Stream D — Glaciation (Step 13)
Files: `backend/generation/steps/step13_glaciation.py`, tests: `tests/backend/generation/steps/test_step13_glaciation.py`

- Classify as permanently glaciated: high-latitude hexes where annual mean temperature below threshold, and high-elevation hexes above snowline
- Modify terrain: carve U-shaped valleys along former ice flow paths; create fjords where glaciated valleys meet coastline; slight sea-level reduction proportional to total ice volume
- Flag glaciated hexes (liquid rivers cannot form here; specific biome category)

### Stream E — Precipitation (Step 14)
Files: `backend/generation/steps/step14_precipitation.py`, tests: `tests/backend/generation/steps/test_step14_precipitation.py`

- Wind bands carry moisture (air over ocean = loaded; air over land = drying with distance)
- Orographic effect: air rises on windward side of mountains → condenses → precipitation; leeward rain shadow
- Use temperature from Step 12 to classify precipitation: above freezing = rain; mixed zone; below freezing = snow
- Monsoon zones: apply seasonal reversal pattern (wet season / dry season precipitation amounts)
- Output per hex: annual precipitation total; rain/snow ratio

---

## M5 — Generation: Rivers, Soil, and Biomes (Pipeline Steps 15–17)

**Goal:** Complete the pipeline with rivers, soil modification, and biome classification.

**Dependencies:** M4

### Stream A — Rivers (Step 15)
Files: `backend/generation/steps/step15_rivers.py`, tests: `tests/backend/generation/steps/test_step15_rivers.py`

- Flow routing: from each land hex, follow steepest descent to lowest neighbor until reaching ocean or lake
- Accumulate drainage area upstream; river width/volume proportional to catchment area and precipitation
- Skip glaciated hexes
- At L1: major rivers only. At L2: secondary rivers within L1 drainage basins. At L3: tributaries
- Mark delta hexes where large rivers reach coast (affects soil and biome)

### Stream B — Soil modification (Step 16)
Files: `backend/generation/steps/step16_soil.py`, tests: `tests/backend/generation/steps/test_step16_soil.py`

- Begin with parent rock type from Step 8
- Apply modifiers: alluvial soil along river floodplains; peat in waterlogged lowlands; laterite in hot wet tropics; desert sand/pavement in arid zones; volcanic fertile soil near hotspots; glacial till in post-glacial zones
- Output: soil type per hex

### Stream C — Biome assignment (Step 17)
Files: `backend/generation/steps/step17_biomes.py`, tests: `tests/backend/generation/steps/test_step17_biomes.py`

Classify biome from: latitude, elevation, temperature, precipitation total, rain/snow ratio, soil type, coastal proximity, river/lake presence, glaciation flag.

Biome set (minimum for v1):
tropical rainforest, tropical dry forest, savanna, hot desert, cold desert, mediterranean scrub, temperate broadleaf forest, temperate grassland/steppe, boreal forest (taiga), tundra, polar ice/glacier, alpine, wetland/marsh, mangrove coast, river delta

---

## M6 — Backend API

**Goal:** FastAPI endpoints for world creation, generation status, data retrieval, and region generation.

**Dependencies:** M2 (data models). Can run in parallel with M3–M5.

### Stream A — Database schema and ORM models
Files: `backend/db/schema.sql`, `backend/models/db.py`, `backend/models/entities.py`

Tables:
- `worlds` — id, seed, params (JSON), status, current_step, created_at
- `world_regions` — id, world_id, level (L1/L2/L3), region_q, region_r, seed, generated_at, hex_data (binary/JSON)

### Stream B — World creation and generation job
Files: `backend/api/worlds.py`, `backend/generation/pipeline_runner.py`, `backend/core/jobs.py`

- `POST /api/worlds` → create world row, enqueue background generation task, return world ID immediately
- Background task runs pipeline steps 1–17 in sequence; updates `worlds.status` and `current_step` after each step
- On completion: status = "complete"; on error: status = "failed" + error message

### Stream C — Status polling and hex data endpoints
Files: `backend/api/worlds.py`, `backend/api/status.py`

- `GET /api/worlds/{id}/status` → status, current_step (1–17), completion %, step name
- `GET /api/worlds/{id}/data` → L1 hex data for entire world
- `GET /api/worlds` → list all worlds (id, seed, params summary, status, created_at)
- `GET /api/worlds/{id}` → single world metadata

### Stream D — Region generation endpoints
Files: `backend/api/regions.py`, `backend/generation/region_jobs.py`

- `POST /api/worlds/{id}/regions` → body: `{level, region_q, region_r}` → triggers L2 or L3 generation for that region; returns region job ID
- `GET /api/worlds/{id}/regions/{level}/{q}/{r}/status` → generation status for that region
- Region seed = `hash(world_seed + level + region_q + region_r)`; stored in `world_regions` on completion for reproducibility

---

## M7 — Frontend: Core Pages

**Goal:** New World and Saved Worlds pages, wired to real API endpoints.

**Dependencies:** M1, M6 Stream C (list/get endpoints must exist)

### Stream A — New World page
Files: `frontend/src/pages/NewWorldPage.tsx`, `frontend/src/hooks/useCreateWorld.ts`, `frontend/src/api/worldApi.ts`

- Parameter input form: planet size slider, water coverage slider, optional seed input with "randomize" button
- Submit → `POST /api/worlds` → navigate to map viewer at `/map/{world_id}`
- Generation progress screen: poll status, show current step name and progress bar
- "Cancel" option during generation

### Stream B — Saved Worlds page
Files: `frontend/src/pages/SavedWorldsPage.tsx`, `frontend/src/hooks/useSavedWorlds.ts`, `frontend/src/api/worldApi.ts`

- Fetch and list all saved worlds
- Each entry: world thumbnail (L1 biome preview image or placeholder), seed, creation date, planet size, water %
- "Open" button → navigate to `/map/{world_id}`
- "Delete" option with confirmation

---

## M8 — Frontend: Map Viewer and Zoom

**Goal:** Interactive hex map with layers, multi-level zoom, viewport preloading, and fuzzy placeholder.

**Dependencies:** M2 Stream D (hex render scaffold), M6 (all streams), M7 (routing exists)

### Stream A — Map viewer page and layer system
Files: `frontend/src/pages/MapViewerPage.tsx`, `frontend/src/components/LayerPanel.tsx`, `frontend/src/components/HexMapCanvas.tsx`

- Page wired to world ID from route; fetches L1 data on mount
- Layer toggles panel: elevation, biomes, climate (temperature), climate (precipitation), tectonic plates, ocean currents
- Each layer maps a HexCell field to a deck.gl color scale
- Minimap: small fixed overlay showing full L1 map with viewport rectangle indicator; click to jump

### Stream B — Zoom level management
Files: `frontend/src/hooks/useZoomLevel.ts`, `frontend/src/hooks/useRegionAvailability.ts`, `frontend/src/components/ZoomControls.tsx`

> **M2 debt:** `HexMapCanvas` (M2 Stream D) tracks DeckGL `viewState.zoom` and `useViewportScale` level independently. Whoever implements this stream must unify them — the logical display level should drive DeckGL zoom, not be coupled only by button-click handlers.

- Manage display levels Z1 (1500km) → Z2 (300km) → Z3 (100km): viewport scale only, same L1 data, no API calls
- Z4 (10km): disabled until L2 data available for current region; triggers region data fetch on unlock
- Z5 (1km): disabled until L3 data available; shows alert before triggering generation: "Generate 1km detail for this region? (estimated Xs)"
- Zoom in/out controls; scroll wheel zoom; touch pinch

### Stream C — Viewport preloading and fuzzy placeholder
Files: `frontend/src/hooks/useRegionPreload.ts`, `frontend/src/components/FuzzyRegionPlaceholder.tsx`

- Track current viewport region + buffer of N surrounding regions
- Pre-trigger `POST /api/worlds/{id}/regions` for buffer regions not yet generated at current zoom level
- When data not yet available for a hex region: render fuzzy placeholder (parent-level data downsampled and blurred)
- On minimap jump or fast scroll: immediately show fuzzy; swap to real data when region generation completes

---

## M9 — Integration and Testing

**Goal:** End-to-end validation of the full pipeline and UI flow.

**Dependencies:** M5, M6, M7, M8

### Stream A — End-to-end generation test
- Create world via API → poll to completion → fetch L1 hex data → assert all 17 pipeline steps ran → assert biome sanity checks (no tropical rainforest at poles, no tundra at equator, rivers flow to coast)

### Stream B — Unit test audit
- Confirm all generation modules have unit tests; cover happy path, edge cases, boundary values
- Hex math: neighbor lookup, distance, cylindrical wrap, line drawing
- Each pipeline step: known seed → deterministic output; verify idempotent (run twice = same result)

### Stream C — Performance baseline
- Measure wall time for: L1 world generation; L2 single-region generation; L3 single-region generation
- Targets: L1 < 15s; L2 region < 5s; L3 region < 10s
- Document top bottlenecks; flag anything 2× over target for optimization before release

### Stream D — Visual validation
- Generate 5 worlds at varied params (small/large planet, high/low water coverage, different seeds)
- Manually verify: continental shapes plausible, mountain ranges at plate boundaries, biome latitude banding, rivers reach coast, island chains near hotspots, archipelagos near convergent ocean margins
- Screenshot and annotate failures for follow-up

---

## Dependency summary

```
M0 → M1 → M2 ──────────────────────────────── M3 → M4 → M5 ──┐
            └─── M6 (can start after M2) ──────────────────────┤
            └─── M7 (can start after M1) ──────────────────────┤
            └─── M2.StreamD → M8 (needs M6 + M7 too) ─────────┴── M9
```
