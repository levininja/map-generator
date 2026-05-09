import { useState } from "react";

export type DisplayLevel = "Z1" | "Z2" | "Z3";

const DISPLAY_LEVELS: DisplayLevel[] = ["Z1", "Z2", "Z3"];
const DISPLAY_SCALE_KM: Record<DisplayLevel, number> = {
  Z1: 1500,
  Z2: 300,
  Z3: 100,
};

function clampLevelIndex(index: number): number {
  return Math.min(Math.max(index, 0), DISPLAY_LEVELS.length - 1);
}

export function useViewportScale(initialLevel: DisplayLevel = "Z1") {
  const initialIndex = DISPLAY_LEVELS.indexOf(initialLevel);
  const [levelIndex, setLevelIndex] = useState(clampLevelIndex(initialIndex));

  const level = DISPLAY_LEVELS[levelIndex];

  const setLevel = (nextLevel: DisplayLevel) => {
    const nextIndex = DISPLAY_LEVELS.indexOf(nextLevel);
    if (nextIndex !== -1) {
      setLevelIndex(nextIndex);
    }
  };

  const zoomIn = () => {
    setLevelIndex((current) => clampLevelIndex(current + 1));
  };

  const zoomOut = () => {
    setLevelIndex((current) => clampLevelIndex(current - 1));
  };

  return {
    level,
    scaleKm: DISPLAY_SCALE_KM[level],
    canZoomIn: levelIndex < DISPLAY_LEVELS.length - 1,
    canZoomOut: levelIndex > 0,
    zoomIn,
    zoomOut,
    setLevel,
  };
}
