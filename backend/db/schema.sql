CREATE TABLE worlds (
    id UUID PRIMARY KEY,
    seed BIGINT NOT NULL,
    params JSONB NOT NULL,
    status TEXT NOT NULL,
    current_step INTEGER NOT NULL DEFAULT 0,
    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

CREATE TABLE world_regions (
    id UUID PRIMARY KEY,
    world_id UUID NOT NULL REFERENCES worlds(id) ON DELETE CASCADE,
    level TEXT NOT NULL,
    region_q INTEGER NOT NULL,
    region_r INTEGER NOT NULL,
    seed BIGINT NOT NULL,
    generated_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    hex_data JSONB NOT NULL
);

CREATE INDEX idx_world_regions_lookup
    ON world_regions (world_id, level, region_q, region_r);
