import type { GenerationStatus, HexCell, WorldParams } from "../types/world";

export interface CreateWorldResponse {
  world_id: string;
}

export interface WorldStatusResponse {
  world_id: string;
  status: GenerationStatus;
  current_step: number;
  completion_percent: number;
  step_name: string;
}

export interface WorldDataResponse {
  world_id: string;
  hexes: HexCell[];
}

export interface SavedWorldSummary {
  id: string;
  seed: number;
  params: Pick<WorldParams, "planet_size" | "water_coverage" | "axial_tilt">;
  status: GenerationStatus;
  created_at: string;
}

const typedStubError = (operation: string): Error => new Error(`${operation} is a typed stub`);

export async function createWorld(_params: WorldParams): Promise<CreateWorldResponse> {
  return Promise.reject(typedStubError("createWorld"));
}

export async function pollWorldStatus(_worldId: string): Promise<WorldStatusResponse> {
  return Promise.reject(typedStubError("pollWorldStatus"));
}

export async function fetchWorldData(_worldId: string): Promise<WorldDataResponse> {
  return Promise.reject(typedStubError("fetchWorldData"));
}

export async function listSavedWorlds(): Promise<SavedWorldSummary[]> {
  return Promise.reject(typedStubError("listSavedWorlds"));
}
