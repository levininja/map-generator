# Planet Map Generator

A procedural planet generator that produces realistic hex-based maps with tectonic geology, climate systems (Coriolis bands, ocean currents, monsoon patterns), and biomes. Designed for simulation, world building, and game use.

## Quickstart (Docker)

Use this path when you want to build and run the full stack quickly (Postgres + backend + frontend).

1. Start Docker Desktop (or otherwise ensure the Docker daemon is running).
2. Build images:
   `docker compose build`
3. Start services:
   `docker compose up -d`
4. Open:
   frontend `http://localhost:5173`
   backend health check `http://localhost:8000/health`
5. Stop everything when done:
   `docker compose down`

## Architecture

| Layer | Technology | Responsibility |
|---|---|---|
| Computation | Python 3.12+ / FastAPI | All simulation: tectonics, climate, biomes, noise |
| Frontend | React / TypeScript | Menu pages, map viewer, world browser |
| Database | PostgreSQL | Saved worlds (seed + parameters), cached region data |
| Rendering | deck.gl | WebGL hex rendering; handles 1M+ hexes, native zoom support |

## Key Technical Decisions

Core choices include 
 - cube-coordinate hex math, 
 - cylindrical projection with polar exclusion, 
 - multi-level generation/display zoom strategy, 
 - tectonic-first terrain simulation, and 
 - a fixed 17-step generation pipeline with async status polling.

For full rationale and detailed rules, see [KEY_TECHNICAL_DECISIONS.md](KEY_TECHNICAL_DECISIONS.md).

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

Copyright (c) 2026 Levi Hobbs

Permission is hereby granted, free of charge, to any person obtaining a copy of this software and associated documentation files (the "Software"), to deal in the Software without restriction, including without limitation the rights to use, copy, modify, merge, publish, distribute, sublicense, and/or sell copies of the Software, and to permit persons to whom the Software is furnished to do so, subject to the following conditions:

The above copyright notice and this permission notice shall be included in all copies or substantial portions of the Software.

THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY, FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM, OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN THE SOFTWARE.
