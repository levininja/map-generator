import unittest

from pydantic import ValidationError

from backend.models.world import (
    Biome,
    GenerationStatus,
    HexCell,
    PlateData,
    PlateType,
    RockType,
    SoilType,
    WorldParams,
    WorldState,
)


class WorldParamsTests(unittest.TestCase):
    def test_construct_with_required_field(self) -> None:
        params = WorldParams(seed=42)
        self.assertEqual(params.seed, 42)

    def test_defaults(self) -> None:
        params = WorldParams(seed=0)
        self.assertAlmostEqual(params.planet_size, 1.0)
        self.assertAlmostEqual(params.water_coverage, 0.71)
        self.assertAlmostEqual(params.axial_tilt, 23.0)

    def test_explicit_values_accepted(self) -> None:
        params = WorldParams(seed=99, planet_size=0.5, water_coverage=0.5, axial_tilt=15.0)
        self.assertAlmostEqual(params.planet_size, 0.5)
        self.assertAlmostEqual(params.water_coverage, 0.5)
        self.assertAlmostEqual(params.axial_tilt, 15.0)

    def test_water_coverage_below_zero_rejected(self) -> None:
        with self.assertRaises(ValidationError):
            WorldParams(seed=1, water_coverage=-0.01)

    def test_water_coverage_above_one_rejected(self) -> None:
        with self.assertRaises(ValidationError):
            WorldParams(seed=1, water_coverage=1.01)

    def test_water_coverage_boundary_values_accepted(self) -> None:
        WorldParams(seed=1, water_coverage=0.0)
        WorldParams(seed=1, water_coverage=1.0)

    def test_planet_size_zero_rejected(self) -> None:
        with self.assertRaises(ValidationError):
            WorldParams(seed=1, planet_size=0.0)

    def test_planet_size_negative_rejected(self) -> None:
        with self.assertRaises(ValidationError):
            WorldParams(seed=1, planet_size=-1.0)

    def test_serialization_roundtrip(self) -> None:
        params = WorldParams(seed=7, planet_size=1.5, water_coverage=0.6, axial_tilt=10.0)
        data = params.model_dump()
        restored = WorldParams.model_validate(data)
        self.assertEqual(restored, params)


class HexCellTests(unittest.TestCase):
    def test_construct_with_coordinates(self) -> None:
        cell = HexCell(q=2, r=-1)
        self.assertEqual(cell.q, 2)
        self.assertEqual(cell.r, -1)

    def test_defaults(self) -> None:
        cell = HexCell(q=0, r=0)
        self.assertAlmostEqual(cell.elevation, 0.0)
        self.assertAlmostEqual(cell.precip_snow_ratio, 0.0)
        self.assertAlmostEqual(cell.ocean_current_modifier, 0.0)
        self.assertFalse(cell.is_glaciated)

    def test_optional_fields_default_to_none(self) -> None:
        cell = HexCell(q=0, r=0)
        self.assertIsNone(cell.rock_type)
        self.assertIsNone(cell.soil_type)
        self.assertIsNone(cell.biome)
        self.assertIsNone(cell.temperature)
        self.assertIsNone(cell.precipitation)
        self.assertIsNone(cell.river_id)

    def test_full_construction(self) -> None:
        cell = HexCell(
            q=3,
            r=-2,
            elevation=2500.0,
            rock_type=RockType.GRANITE,
            soil_type=SoilType.ALLUVIAL,
            biome=Biome.TEMPERATE_BROADLEAF_FOREST,
            temperature=12.5,
            precipitation=900.0,
            precip_snow_ratio=0.1,
            river_id=5,
            is_glaciated=False,
            ocean_current_modifier=1.5,
        )
        self.assertEqual(cell.q, 3)
        self.assertEqual(cell.r, -2)
        self.assertAlmostEqual(cell.elevation, 2500.0)
        self.assertEqual(cell.rock_type, RockType.GRANITE)
        self.assertEqual(cell.biome, Biome.TEMPERATE_BROADLEAF_FOREST)
        self.assertEqual(cell.river_id, 5)

    def test_precip_snow_ratio_below_zero_rejected(self) -> None:
        with self.assertRaises(ValidationError):
            HexCell(q=0, r=0, precip_snow_ratio=-0.01)

    def test_precip_snow_ratio_above_one_rejected(self) -> None:
        with self.assertRaises(ValidationError):
            HexCell(q=0, r=0, precip_snow_ratio=1.01)

    def test_precip_snow_ratio_boundary_values_accepted(self) -> None:
        HexCell(q=0, r=0, precip_snow_ratio=0.0)
        HexCell(q=0, r=0, precip_snow_ratio=1.0)

    def test_serialization_roundtrip(self) -> None:
        cell = HexCell(q=1, r=-1, elevation=100.0, biome=Biome.SAVANNA, is_glaciated=True)
        data = cell.model_dump()
        restored = HexCell.model_validate(data)
        self.assertEqual(restored, cell)


class PlateDataTests(unittest.TestCase):
    def test_construct_continental(self) -> None:
        plate = PlateData(
            id=1,
            boundary_hexes=[(0, 1), (1, 0), (-1, 1)],
            direction=(0.6, 0.8),
            speed=2.5,
            plate_type=PlateType.CONTINENTAL,
        )
        self.assertEqual(plate.id, 1)
        self.assertEqual(plate.plate_type, PlateType.CONTINENTAL)
        self.assertAlmostEqual(plate.speed, 2.5)

    def test_construct_oceanic(self) -> None:
        plate = PlateData(
            id=2,
            boundary_hexes=[],
            direction=(-1.0, 0.0),
            speed=5.0,
            plate_type=PlateType.OCEANIC,
        )
        self.assertEqual(plate.plate_type, PlateType.OCEANIC)

    def test_boundary_hexes_empty_accepted(self) -> None:
        plate = PlateData(id=3, boundary_hexes=[], direction=(1.0, 0.0), speed=1.0, plate_type=PlateType.OCEANIC)
        self.assertEqual(plate.boundary_hexes, [])

    def test_speed_zero_rejected(self) -> None:
        with self.assertRaises(ValidationError):
            PlateData(id=1, boundary_hexes=[], direction=(1.0, 0.0), speed=0.0, plate_type=PlateType.OCEANIC)

    def test_speed_negative_rejected(self) -> None:
        with self.assertRaises(ValidationError):
            PlateData(id=1, boundary_hexes=[], direction=(1.0, 0.0), speed=-1.0, plate_type=PlateType.OCEANIC)

    def test_serialization_roundtrip(self) -> None:
        plate = PlateData(
            id=10,
            boundary_hexes=[(1, 2), (3, 4)],
            direction=(0.0, 1.0),
            speed=3.0,
            plate_type=PlateType.CONTINENTAL,
        )
        data = plate.model_dump()
        restored = PlateData.model_validate(data)
        self.assertEqual(restored, plate)


class WorldStateTests(unittest.TestCase):
    def _make_params(self) -> WorldParams:
        return WorldParams(seed=1)

    def test_construct_minimal(self) -> None:
        state = WorldState(params=self._make_params(), hex_grid=[])
        self.assertEqual(state.status, GenerationStatus.PENDING)
        self.assertEqual(state.current_step, 0)
        self.assertIsNone(state.error_message)

    def test_full_construction(self) -> None:
        cell = HexCell(q=0, r=0)
        state = WorldState(
            params=self._make_params(),
            hex_grid=[cell],
            status=GenerationStatus.RUNNING,
            current_step=5,
            error_message=None,
        )
        self.assertEqual(len(state.hex_grid), 1)
        self.assertEqual(state.current_step, 5)

    def test_current_step_below_zero_rejected(self) -> None:
        with self.assertRaises(ValidationError):
            WorldState(params=self._make_params(), hex_grid=[], current_step=-1)

    def test_current_step_above_seventeen_rejected(self) -> None:
        with self.assertRaises(ValidationError):
            WorldState(params=self._make_params(), hex_grid=[], current_step=18)

    def test_current_step_boundary_values_accepted(self) -> None:
        WorldState(params=self._make_params(), hex_grid=[], current_step=0)
        WorldState(params=self._make_params(), hex_grid=[], current_step=17)

    def test_failed_status_with_error_message(self) -> None:
        state = WorldState(
            params=self._make_params(),
            hex_grid=[],
            status=GenerationStatus.FAILED,
            current_step=3,
            error_message="Step 3 crashed",
        )
        self.assertEqual(state.status, GenerationStatus.FAILED)
        self.assertEqual(state.error_message, "Step 3 crashed")

    def test_serialization_roundtrip(self) -> None:
        state = WorldState(
            params=self._make_params(),
            hex_grid=[HexCell(q=0, r=0, biome=Biome.TUNDRA)],
            status=GenerationStatus.COMPLETE,
            current_step=17,
        )
        data = state.model_dump()
        restored = WorldState.model_validate(data)
        self.assertEqual(restored.status, GenerationStatus.COMPLETE)
        self.assertEqual(restored.current_step, 17)
        self.assertEqual(len(restored.hex_grid), 1)


class EnumTests(unittest.TestCase):
    def test_rock_type_values_include_core_types(self) -> None:
        values = {m.value for m in RockType}
        self.assertIn("basalt", values)
        self.assertIn("granite", values)
        self.assertIn("limestone", values)

    def test_soil_type_values_include_core_types(self) -> None:
        values = {m.value for m in SoilType}
        self.assertIn("alluvial", values)
        self.assertIn("peat", values)
        self.assertIn("laterite", values)
        self.assertIn("desert_sand", values)
        self.assertIn("volcanic", values)
        self.assertIn("glacial_till", values)

    def test_biome_values_include_all_v1_biomes(self) -> None:
        values = {m.value for m in Biome}
        expected = {
            "tropical_rainforest",
            "tropical_dry_forest",
            "savanna",
            "hot_desert",
            "cold_desert",
            "mediterranean_scrub",
            "temperate_broadleaf_forest",
            "temperate_grassland",
            "boreal_forest",
            "tundra",
            "polar_ice",
            "alpine",
            "wetland",
            "mangrove_coast",
            "river_delta",
        }
        self.assertTrue(expected.issubset(values), f"Missing biomes: {expected - values}")

    def test_plate_type_values(self) -> None:
        self.assertIn("continental", {m.value for m in PlateType})
        self.assertIn("oceanic", {m.value for m in PlateType})

    def test_generation_status_values(self) -> None:
        values = {m.value for m in GenerationStatus}
        self.assertIn("pending", values)
        self.assertIn("running", values)
        self.assertIn("complete", values)
        self.assertIn("failed", values)


if __name__ == "__main__":
    unittest.main()
