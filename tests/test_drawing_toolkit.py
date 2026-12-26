import importlib.util
import pathlib
import unittest

path = pathlib.Path(__file__).resolve().parents[1] / "scripts" / "05_drawing_toolkit.py"
spec = importlib.util.spec_from_file_location("drawing", path)
drawing = importlib.util.module_from_spec(spec)
spec.loader.exec_module(drawing)


class DrawingTests(unittest.TestCase):
    def test_launcher_operations(self):
        self.assertEqual(drawing.OPERATIONS, ("Dimension", "OverallDimensions", "Plan",
            "Section", "NamedView", "Level", "LayerSetup", "Audit"))

    def test_unique_layers(self):
        self.assertEqual(drawing.unique_name("OA_PLAN", lambda n: n in {"OA_PLAN", "OA_PLAN_02"}), "OA_PLAN_03")

    def test_horizontal_axis(self):
        self.assertEqual(drawing.horizontal_axis((0,0,100),(3,4,200), .001), (.6,.8,0.0))

    def test_vertical_only_rejected(self):
        with self.assertRaises(ValueError):
            drawing.horizontal_axis((0,0,1),(0,0,10), .001)

    def test_overall_dimensions(self):
        r = drawing.extent_dimensions((1,2,3),(11,22,33),2,.001)
        self.assertEqual(r, [
            ((1,2,3),(11,2,3),(1,0,3)),
            ((1,2,3),(1,22,3),(-1,2,3)),
            ((1,2,3),(1,2,33),(-1,2,3))])

    def test_flat_dimensions(self):
        r = drawing.extent_dimensions((0,0,0),(4,6,0),1,.001)
        self.assertEqual(len(r),2)
        with self.assertRaises(ValueError):
            drawing.extent_dimensions((0,0,0),(4,6,0),0,.001)

    def test_line_classification(self):
        for args, category in [
            (("Visible",True,True),"CUT"),
            (("Visible",False,True),"SILHOUETTE"),
            (("Visible",False,False),"PROJECTION"),
            (("Hidden",True,True),"HIDDEN"),
            (("Duplicate",False,False),None),
        ]:
            self.assertEqual(drawing.segment_category(*args), category)

    def test_rollback_owns_only_new_objects(self):
        calls = []
        class Table:
            def Delete(self, ident, quiet):
                calls.append(ident)
                return True
        class FakeViews:
            def Redraw(self):
                calls.append("redraw")
        class Doc:
            Objects, Layers, Views = Table(), Table(), FakeViews()
            def BeginUndoRecord(self, name):
                return 123
            def EndUndoRecord(self, record):
                calls.append(record)
        class Rs:
            def IsLayer(self, name):
                return False
        with self.assertRaises(RuntimeError):
            with drawing.Output(None, Rs(), Doc(), "OA_PLAN") as out:
                out.ids.extend(["new-1","new-2"])
                out.layers["CUT"] = (9, "OA_PLAN_CUT")
                raise RuntimeError("failed")
        self.assertEqual(calls, ["new-2", "new-1", 9,123,"redraw"])


if __name__ == "__main__":
    unittest.main()
