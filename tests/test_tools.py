import csv
import importlib.util
import pathlib
import tempfile
import unittest

SCRIPTS = pathlib.Path(__file__).resolve().parents[1] / "scripts"


def load(name):
    spec = importlib.util.spec_from_file_location(name, SCRIPTS / (name + ".py"))
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


layers = load("01_layer_setup")
areas = load("02_area_schedule")
model = load("03_model_extents")
grid = load("04_plan_grid")


class FakeLayers:
    def __init__(self):
        self.layers = {layers.LAYERS[0][0]: (1, 2, 3)}

    def IsLayer(self, name):
        return name in self.layers

    def AddLayer(self, name, color):
        self.layers[name] = color
        return name


class FakeCurves:
    def IsCurveClosed(self, obj):
        return obj != "open"

    def IsCurvePlanar(self, obj):
        return obj != "nonplanar"

    def CurveArea(self, obj):
        return None if obj == "bad" else (20_000_000, 0)

    def ObjectName(self, obj):
        return "=formula"

    def ObjectLayer(self, obj):
        return "OA_WALLS"


class ToolTests(unittest.TestCase):
    def test_layers_preserve_and_repeat(self):
        rs = FakeLayers()
        made, old, failed = layers.create_layers(rs)
        self.assertEqual((len(made), len(old), len(failed)), (11, 1, 0))
        self.assertEqual(rs.layers[layers.LAYERS[0][0]], (1, 2, 3))
        made, old, failed = layers.create_layers(rs)
        self.assertEqual((len(made), len(old), len(failed)), (0, 12, 0))

    def test_mm_to_square_metres(self):
        self.assertAlmostEqual(areas.square_metres(20_000_000, .001), 20)

    def test_metre_area(self):
        self.assertAlmostEqual(areas.square_metres(20, 1), 20)

    def test_invalid_area_or_scale(self):
        for area, scale in [(-1, 1), (1, 0), (float("nan"), 1)]:
            with self.assertRaises(ValueError):
                areas.square_metres(area, scale)

    def test_area_filter_and_formula_protection(self):
        rows, skipped = areas.collect_areas(FakeCurves(), ["room", "open", "nonplanar", "bad"], .001)
        self.assertEqual(len(rows), 1)
        self.assertEqual(len(skipped), 3)
        self.assertEqual(rows[0][1], "'=formula")
        self.assertAlmostEqual(rows[0][3], 20)

    def test_csv_roundtrip_and_no_overwrite(self):
        with tempfile.TemporaryDirectory() as path:
            target = pathlib.Path(path) / "area.csv"
            areas.export_csv(target, [("id", "Room, 01", "OA", 20.0)])
            with target.open(encoding="utf-8-sig", newline="") as file:
                content = list(csv.DictReader(file))
            self.assertEqual(content[0]["name"], "Room, 01")
            self.assertEqual(float(content[0]["area_m2"]), 20.0)
            with self.assertRaises(FileExistsError):
                areas.export_csv(target, [])
            self.assertEqual(len(content), 1)

    def test_extents(self):
        points = [(-5000, -4000, 0), (5000, 4000, 3000)]
        self.assertEqual(model.extents(points, .001), (10, 8, 3))

    def test_extents_empty(self):
        with self.assertRaises(ValueError):
            model.extents([], 1)

    def test_grid_count_spacing_and_labels(self):
        lines = grid.grid_geometry((100, 200, 10), 4, 3, 6000, 6000)
        self.assertEqual(len(lines), 9)
        self.assertEqual([line[3] for line in lines], list("12345ABCD"))
        self.assertEqual(lines[4][0][0] - lines[0][0][0], 24000)
        self.assertEqual(lines[-1][0][1] - lines[5][0][1], 18000)
        self.assertEqual(lines[0][0][2], 10)

    def test_grid_excel_style_labels(self):
        self.assertEqual([grid.letter_label(i) for i in (0, 25, 26, 50)],
                         ["A", "Z", "AA", "AY"])

    def test_invalid_grid(self):
        for bays, spacing in [(0, 6), (51, 6), (4, -1)]:
            with self.assertRaises(ValueError):
                grid.grid_geometry((0, 0, 0), bays, 3, spacing, 6)


if __name__ == "__main__":
    unittest.main()
