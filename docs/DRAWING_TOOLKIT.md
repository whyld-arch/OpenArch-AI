# OpenArch-AI v0.2 development preview

This is an experimental drawing-production toolkit, not a compiled Rhino plug-in or AI service. The original four scripts remain available. No new room annotation feature is included. The generic grid was removed from the launcher; the separate v0.1 script remains for compatibility.

## Launch

Download the complete development branch ZIP, extract it, open a **copy** of a Rhino 8 model, and run `scripts/05_drawing_toolkit.py` in Rhino's Python 3 ScriptEditor. A native selection dialog lists eight operations. Keep the other scripts in the same directory. No Codex, MCP, API keys or additional Python packages are needed. No automatic saves or exports.

| Operation | How to use |
| --- | --- |
| Dimension | Snap to two wall/edge/reference points, then pick a third point off the measured line. Creates a native editable dimension using the current document style. |
| OverallDimensions | Select source geometry and enter an offset in metres. Creates up to three world-aligned dimensions outside its bounding box. |
| Plan | Select geometry, enter world-Z cutting elevation in model units, choose clipping orientation and pick the drawing origin. Produces flattened HLD linework. |
| Section | Select geometry, pick two horizontally separated points, choose facing and clipping orientation, then pick drawing origin. Produces a vertical clipped drawing. |
| NamedView | Select geometry and an existing saved camera. Generates a 2D hidden-line drawing without restoring the camera. Existing saved clipping-plane settings are not copied. |
| Level | In Top view of a flattened, full-scale section, pick the zero datum, level point and horizontal label endpoint. Creates a line and editable signed elevation text in metres. |
| LayerSetup | Runs the original 12-layer palette tool. |
| Audit | Read-only report including hidden/locked active objects: invalid geometry, open curves and Breps/extrusions, exact geometry matches and distant bounding boxes. |

Drawings are placed on World XY at Z=0, with their lower-left bounds at the picked XY point. Pick an empty area away from the model and use Top view. Cut, silhouette, projected and optional hidden curves use distinct layers and plot weights; hidden curves are not automatically dashed. A separate uniquely named set of layers is created each time. Nothing from the input geometry is moved or deleted. Output is not associative; rerun after modifying the model. No automatic hatching, layouts, automatic wall recognition, block expansion, or layer-based export is implemented. Perspective output is not a measured orthographic drawing.

Plan/section clipping orientation and Rhino native dialogs require interactive validation; if the opposite half is kept, rerun using Flip. If no cut curves are classified, inspect the output and compare with Rhino's native clipping/Make2D before relying on it. The audit reports candidates, not necessarily errors, and does not remove or select them. Exact duplicate comparison is not a tolerance-based overlap detector. Native Undo and error cleanup must be verified inside Rhino.

## Interactive acceptance checks (not yet performed)

1. In a blank millimetre model create a 10,000 × 8,000 × 3,000 box and a second smaller box above the proposed cut. Save a copy.
2. Snap an individual dimension along its 10,000 mm edge; verify text and editability. Run overall dimensions; verify 10,000 / 8,000 / 3,000 with appropriate document style.
3. Plan at Z=1,200; verify 10,000 × 8,000 cut, correct retained half and cut lineweight; inspect extra box exclusion. Repeat with Flip if reversed.
4. Section through box middle. Verify 3,000 height, cut and projected layer classification, and reverse facing.
5. Save two distinct cameras, including a parallel one; generate each view and compare with native Make2D. Verify active viewport and saved views unchanged.
6. Add a level marker with 3,000 mm datum separation; verify +3.000 m. Run layer setup.
7. Add identical geometry, an open curve and distant object to a test copy. Confirm audit flags these with IDs and layer names but changes no objects.
8. Cancel every prompt; verify no new generated objects. Repeat each tool; confirm independent layers. Verify normal Undo, including consecutive Undo operations.
9. Repeat dimensional and cut checks in a metre-unit test document. Compare source object IDs, geometry, layers and file save state before/after. Record actual failures and fixes rather than claiming unchecked compatibility.

Pure Python tests cover helpers and mocked rollback only; they do not load RhinoCommon or verify drawing generation. Report exact Rhino build and reproduction steps without sharing private models.

API references: [RhinoCommon hidden-line drawing guide](https://developer.rhino3d.com/en/guides/grasshopper/csharp-essentials/3-rhinocommon-geometry/), [LinearDimension](https://developer.rhino3d.com/api/rhinocommon/type/rhino.geometry.lineardimension/).
