# Manual Rhino 8 integration test checklist

Status: not yet run in Rhino. This document describes expected behavior, not verified results.

Use a blank model in millimetres. Save a test copy.

- [ ] Layer setup: run once and verify 12 OA_ layers. Change one colour manually and run again; expect 0 newly added and 12 existing, with the changed colour retained.
- [ ] Area schedule: draw a 4000 × 5000 mm closed rectangle in World XY. Name it Room 01. Draw a separate open polyline. Select both. Expect one CSV row at 20 m², the open curve reported as skipped. Inspect the headers and data.
- [ ] Area schedule: try exporting to the same CSV again; expect a refusal and no overwritten file.
- [ ] Extents: draw a 10000 × 8000 × 3000 mm axis-aligned box. Select only that box. Expect 10.000 m X, 8.000 m Y, 3.000 m Z and 80.000 m² bounding rectangle.
- [ ] Grid: enter 4 X bays, 3 Y bays and 6 m spacings. Pick world origin. Expect 5 numbered axes and 4 lettered axes, plus 9 text dots; core grid spans 24000 × 18000 mm excluding extensions.
- [ ] Grid: run again; expect a new separate layer with a suffix and no modifications to the original grid.
- [ ] Grid: cancel at each input stage in separate runs; expect no new grid geometry.
- [ ] Repeat dimensional tests in a metres document with equivalent shapes.
- [ ] Confirm use of Undo for the layer and grid operations in your Rhino build. Verify no unrelated objects are changed.
- [ ] Record tested Rhino build, macOS version, date and actual results in a GitHub issue or release note.

Do not mark a box complete unless the expected result has actually been observed.
