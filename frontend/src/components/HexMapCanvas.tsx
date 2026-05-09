import { useMemo, useState } from "react";
import { PolygonLayer } from "@deck.gl/layers";
import DeckGL from "@deck.gl/react";
import { OrthographicView } from "@deck.gl/core";
import { useViewportScale } from "../hooks/useViewportScale";

type DummyHexCell = {
  id: string;
  q: number;
  r: number;
  elevation: number;
  polygon: [number, number][];
};

const HEX_RADIUS = 30;

const LEVEL_ZOOM: Record<string, number> = {
  Z1: 0,
  Z2: 1,
  Z3: 1.8,
};

function axialToPixel(q: number, r: number, radius: number): [number, number] {
  const x = radius * (Math.sqrt(3) * q + (Math.sqrt(3) / 2) * r);
  const y = radius * ((3 / 2) * r);
  return [x, y];
}

function buildHexPolygon(centerX: number, centerY: number, radius: number): [number, number][] {
  return Array.from({ length: 6 }, (_, index) => {
    const angle = (Math.PI / 180) * (60 * index + 30);
    return [centerX + radius * Math.cos(angle), centerY + radius * Math.sin(angle)];
  });
}

function hexColorToRgb(hex: string): [number, number, number] {
  const normalized = hex.replace("#", "");
  const value = Number.parseInt(normalized, 16);
  return [(value >> 16) & 255, (value >> 8) & 255, value & 255];
}

function buildDummyHexes(): DummyHexCell[] {
  const cells: DummyHexCell[] = [];

  for (let q = -3; q <= 3; q += 1) {
    for (let r = -3; r <= 3; r += 1) {
      const [x, y] = axialToPixel(q, r, HEX_RADIUS);
      const elevation = q * 180 + r * 120;
      cells.push({
        id: `${q},${r}`,
        q,
        r,
        elevation,
        polygon: buildHexPolygon(x, y, HEX_RADIUS - 2),
      });
    }
  }

  return cells;
}

export function colorForElevation(elevation: number): string {
  if (elevation < -1) {
    return "#0c4a6e";
  }

  if (elevation < 300) {
    return "#3b82f6";
  }

  if (elevation < 800) {
    return "#84cc16";
  }

  return "#854d0e";
}

export function HexMapCanvas() {
  const { level, scaleKm, canZoomIn, canZoomOut, zoomIn, zoomOut } = useViewportScale();
  const [viewState, setViewState] = useState({
    target: [0, 0, 0] as [number, number, number],
    zoom: LEVEL_ZOOM[level],
  });

  const dummyHexes = useMemo(() => buildDummyHexes(), []);

  const layers = useMemo(
    () => [
      new PolygonLayer<DummyHexCell>({
        id: "dummy-hex-grid",
        data: dummyHexes,
        getPolygon: (cell) => cell.polygon,
        getFillColor: (cell) => hexColorToRgb(colorForElevation(cell.elevation)),
        getLineColor: [15, 23, 42],
        lineWidthMinPixels: 1,
        stroked: true,
        pickable: true,
      }),
    ],
    [dummyHexes],
  );

  const handleZoomIn = () => {
    zoomIn();
    setViewState((current) => ({ ...current, zoom: Math.min(current.zoom + 0.8, LEVEL_ZOOM.Z3) }));
  };

  const handleZoomOut = () => {
    zoomOut();
    setViewState((current) => ({ ...current, zoom: Math.max(current.zoom - 0.8, LEVEL_ZOOM.Z1) }));
  };

  return (
    <div className="bg-white">
      <header className="flex flex-wrap items-center justify-between gap-3 border-b border-slate-200 px-4 py-3">
        <div>
          <p className="text-sm font-semibold text-slate-900">Display Level: {level}</p>
          <p className="text-xs text-slate-600">Viewport Scale: {scaleKm} km</p>
        </div>
        <div className="flex gap-2">
          <button
            type="button"
            onClick={handleZoomOut}
            disabled={!canZoomOut}
            className="rounded border border-slate-300 px-3 py-1 text-sm text-slate-700 disabled:cursor-not-allowed disabled:opacity-50"
          >
            Zoom Out
          </button>
          <button
            type="button"
            onClick={handleZoomIn}
            disabled={!canZoomIn}
            className="rounded border border-slate-300 px-3 py-1 text-sm text-slate-700 disabled:cursor-not-allowed disabled:opacity-50"
          >
            Zoom In
          </button>
        </div>
      </header>

      <div className="h-[576px] overflow-hidden">
        <DeckGL
          views={new OrthographicView({ id: "hex-view" })}
          controller={{ dragPan: true, scrollZoom: false, doubleClickZoom: false, touchZoom: false }}
          viewState={viewState}
          onViewStateChange={(event) => {
            setViewState(event.viewState as { target: [number, number, number]; zoom: number });
          }}
          layers={layers}
          getTooltip={({ object }) => {
            if (!object) {
              return null;
            }
            const cell = object as DummyHexCell;
            return `q=${cell.q}, r=${cell.r}, elevation=${cell.elevation}`;
          }}
        />
      </div>
    </div>
  );
}
