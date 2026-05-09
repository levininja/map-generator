import math
import unittest

from backend.core import hex_math


class HexMathTests(unittest.TestCase):
    def test_cube_directions_contract(self) -> None:
        self.assertEqual(len(hex_math.CUBE_DIRECTIONS), 6)
        for q, r, s in hex_math.CUBE_DIRECTIONS:
            self.assertEqual(q + r + s, 0)

    def test_cube_neighbor_returns_expected_offset(self) -> None:
        origin = (0, 0, 0)
        self.assertEqual(hex_math.cube_neighbor(origin, 0), (1, -1, 0))
        self.assertEqual(hex_math.cube_neighbor(origin, 3), (-1, 1, 0))

    def test_cube_neighbor_rejects_invalid_direction(self) -> None:
        with self.assertRaises(ValueError):
            hex_math.cube_neighbor((0, 0, 0), -1)
        with self.assertRaises(ValueError):
            hex_math.cube_neighbor((0, 0, 0), 6)

    def test_cube_neighbors_returns_six_adjacent_hexes(self) -> None:
        center = (2, -1, -1)
        neighbors = hex_math.cube_neighbors(center)
        self.assertEqual(len(neighbors), 6)
        for neighbor in neighbors:
            self.assertEqual(hex_math.cube_distance(center, neighbor), 1)

    def test_cube_distance(self) -> None:
        self.assertEqual(hex_math.cube_distance((0, 0, 0), (0, 0, 0)), 0)
        self.assertEqual(hex_math.cube_distance((0, 0, 0), (2, -1, -1)), 2)
        self.assertEqual(hex_math.cube_distance((1, -3, 2), (-2, 0, 2)), 3)

    def test_cube_linedraw_has_expected_length_and_endpoints(self) -> None:
        start = (0, 0, 0)
        end = (3, -3, 0)
        line = hex_math.cube_linedraw(start, end)
        self.assertEqual(line[0], start)
        self.assertEqual(line[-1], end)
        self.assertEqual(len(line), 4)
        for current, nxt in zip(line, line[1:]):
            self.assertEqual(hex_math.cube_distance(current, nxt), 1)

    def test_cube_ring_radius_zero_returns_center(self) -> None:
        center = (0, 0, 0)
        self.assertEqual(hex_math.cube_ring(center, 0), [center])

    def test_cube_ring_radius_two_contract(self) -> None:
        center = (0, 0, 0)
        ring = hex_math.cube_ring(center, 2)
        self.assertEqual(len(ring), 12)
        self.assertEqual(len(set(ring)), 12)
        for coord in ring:
            self.assertEqual(hex_math.cube_distance(center, coord), 2)

    def test_cube_ring_rejects_negative_radius(self) -> None:
        with self.assertRaises(ValueError):
            hex_math.cube_ring((0, 0, 0), -1)

    def test_cube_range_count_formula(self) -> None:
        center = (0, 0, 0)
        self.assertEqual(len(hex_math.cube_range(center, 0)), 1)
        self.assertEqual(len(hex_math.cube_range(center, 1)), 7)
        self.assertEqual(len(hex_math.cube_range(center, 2)), 19)

    def test_cube_range_rejects_negative_radius(self) -> None:
        with self.assertRaises(ValueError):
            hex_math.cube_range((0, 0, 0), -2)

    def test_wrap_q(self) -> None:
        self.assertEqual(hex_math.wrap_q(10, 10), 0)
        self.assertEqual(hex_math.wrap_q(-1, 10), 9)
        self.assertEqual(hex_math.wrap_q(23, 10), 3)

    def test_wrap_q_rejects_non_positive_width(self) -> None:
        with self.assertRaises(ValueError):
            hex_math.wrap_q(1, 0)

    def test_wrap_cube_q(self) -> None:
        wrapped = hex_math.wrap_cube_q((11, -2, -9), 10)
        self.assertEqual(wrapped, (1, -2, 1))

    def test_cube_to_pixel_pointy_top(self) -> None:
        x, y = hex_math.cube_to_pixel((1, 0, -1), hex_size=1.0)
        self.assertAlmostEqual(x, math.sqrt(3.0), places=7)
        self.assertAlmostEqual(y, 0.0, places=7)

        x2, y2 = hex_math.cube_to_pixel((0, 1, -1), hex_size=1.0)
        self.assertAlmostEqual(x2, math.sqrt(3.0) / 2.0, places=7)
        self.assertAlmostEqual(y2, 1.5, places=7)

    def test_pixel_to_cube_roundtrip(self) -> None:
        original = (4, -3, -1)
        x, y = hex_math.cube_to_pixel(original, hex_size=5.0)
        result = hex_math.pixel_to_cube(x, y, hex_size=5.0)
        self.assertEqual(result, original)

    def test_pixel_conversion_rejects_non_positive_hex_size(self) -> None:
        with self.assertRaises(ValueError):
            hex_math.cube_to_pixel((0, 0, 0), hex_size=0.0)
        with self.assertRaises(ValueError):
            hex_math.pixel_to_cube(0.0, 0.0, hex_size=-1.0)


if __name__ == "__main__":
    unittest.main()
