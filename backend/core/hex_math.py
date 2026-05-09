"""Pure cube-coordinate hex math helpers."""

from __future__ import annotations

import math

CubeCoord = tuple[int, int, int]

CUBE_DIRECTIONS: tuple[CubeCoord, ...] = (
    (1, -1, 0),
    (1, 0, -1),
    (0, 1, -1),
    (-1, 1, 0),
    (-1, 0, 1),
    (0, -1, 1),
)


def _validate_cube(cube: CubeCoord) -> None:
    if len(cube) != 3:
        raise ValueError("Cube coordinate must contain exactly three values.")
    q, r, s = cube
    if q + r + s != 0:
        raise ValueError("Invalid cube coordinate: q + r + s must equal 0.")


def _cube_add(a: CubeCoord, b: CubeCoord) -> CubeCoord:
    return (a[0] + b[0], a[1] + b[1], a[2] + b[2])


def _cube_scale(cube: CubeCoord, factor: int) -> CubeCoord:
    return (cube[0] * factor, cube[1] * factor, cube[2] * factor)


def cube_neighbor(cube: CubeCoord, direction: int) -> CubeCoord:
    _validate_cube(cube)
    if direction < 0 or direction >= len(CUBE_DIRECTIONS):
        raise ValueError("Direction must be in range 0..5.")
    return _cube_add(cube, CUBE_DIRECTIONS[direction])


def cube_neighbors(cube: CubeCoord) -> list[CubeCoord]:
    _validate_cube(cube)
    return [cube_neighbor(cube, direction) for direction in range(6)]


def cube_distance(a: CubeCoord, b: CubeCoord) -> int:
    _validate_cube(a)
    _validate_cube(b)
    return max(abs(a[0] - b[0]), abs(a[1] - b[1]), abs(a[2] - b[2]))


def _cube_lerp(a: CubeCoord, b: CubeCoord, t: float) -> tuple[float, float, float]:
    return (
        a[0] + (b[0] - a[0]) * t,
        a[1] + (b[1] - a[1]) * t,
        a[2] + (b[2] - a[2]) * t,
    )


def _cube_round(cube: tuple[float, float, float]) -> CubeCoord:
    qf, rf, sf = cube
    q = round(qf)
    r = round(rf)
    s = round(sf)

    q_diff = abs(q - qf)
    r_diff = abs(r - rf)
    s_diff = abs(s - sf)

    if q_diff > r_diff and q_diff > s_diff:
        q = -r - s
    elif r_diff > s_diff:
        r = -q - s
    else:
        s = -q - r
    return (q, r, s)


def cube_linedraw(start: CubeCoord, end: CubeCoord) -> list[CubeCoord]:
    _validate_cube(start)
    _validate_cube(end)
    distance = cube_distance(start, end)
    if distance == 0:
        return [start]
    return [
        _cube_round(_cube_lerp(start, end, step / distance))
        for step in range(distance + 1)
    ]


def cube_ring(center: CubeCoord, radius: int) -> list[CubeCoord]:
    _validate_cube(center)
    if radius < 0:
        raise ValueError("Radius must be >= 0.")
    if radius == 0:
        return [center]

    results: list[CubeCoord] = []
    cube = _cube_add(center, _cube_scale(CUBE_DIRECTIONS[4], radius))
    for direction in range(6):
        for _ in range(radius):
            results.append(cube)
            cube = cube_neighbor(cube, direction)
    return results


def cube_range(center: CubeCoord, radius: int) -> list[CubeCoord]:
    _validate_cube(center)
    if radius < 0:
        raise ValueError("Radius must be >= 0.")

    results: list[CubeCoord] = []
    for dq in range(-radius, radius + 1):
        for dr in range(max(-radius, -dq - radius), min(radius, -dq + radius) + 1):
            ds = -dq - dr
            results.append((center[0] + dq, center[1] + dr, center[2] + ds))
    return results


def wrap_q(q: int, width: int) -> int:
    if width <= 0:
        raise ValueError("Width must be > 0.")
    return q % width


def wrap_cube_q(cube: CubeCoord, width: int) -> CubeCoord:
    _validate_cube(cube)
    wrapped_q = wrap_q(cube[0], width)
    wrapped_r = cube[1]
    wrapped_s = -wrapped_q - wrapped_r
    return (wrapped_q, wrapped_r, wrapped_s)


def cube_to_pixel(cube: CubeCoord, hex_size: float = 1.0) -> tuple[float, float]:
    _validate_cube(cube)
    if hex_size <= 0:
        raise ValueError("hex_size must be > 0.")
    q, r, _ = cube
    x = hex_size * (math.sqrt(3.0) * q + (math.sqrt(3.0) / 2.0) * r)
    y = hex_size * ((3.0 / 2.0) * r)
    return (x, y)


def pixel_to_cube(x: float, y: float, hex_size: float = 1.0) -> CubeCoord:
    if hex_size <= 0:
        raise ValueError("hex_size must be > 0.")
    q = ((math.sqrt(3.0) / 3.0) * x - (1.0 / 3.0) * y) / hex_size
    r = ((2.0 / 3.0) * y) / hex_size
    s = -q - r
    return _cube_round((q, r, s))
