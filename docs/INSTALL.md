# Installation and usage

## Requirements

- Rhino 8 for macOS with its built-in Python 3 scripting support.
- A normal model length unit such as millimetres, centimetres, metres, inches or feet.
- The unzipped OpenArch-AI project folder.

1. Open Rhino. Save a copy of a model, or create a new blank document.
2. Run the Rhino command `ScriptEditor`.
3. Let any first-time runtime setup finish.
4. Open an individual script from the scripts directory. Ensure the editor is using Python 3.
5. Run it from Script Editor. You may need to switch back to the Rhino modelling window to respond to prompts.

Official McNeel guides:
- [ScriptEditor command](https://developer.rhino3d.com/en/guides/scripting/scripting-command/)
- [Running scripts from macros](https://developer.rhino3d.com/en/guides/scripting/advanced-scripteditor-macros/)
- [Python 3 in Rhino](https://developer.rhino3d.com/en/guides/rhinopython/python-3-in-rhino/)

## Layer setup

Respond Yes to create missing OA_ layers. Existing layers, their colours and objects are not altered. Layers are flat rather than nested, so they can be used easily with Make2D and exports. Script reports created, existing and failed counts. Running twice should not create duplicates.

## Area schedule

Draw individual closed, planar boundaries, e.g. room polygons. Use Rhino Properties to name each curve if desired. Select curves before or during the script. Open and non-planar curves are skipped with an explanation. The script prints the sum of individual areas and prompts for a new CSV path. It refuses to overwrite existing files. Choose a different filename if necessary. Each row contains one curve's ID, name, layer and area in square metres. Holes and overlaps are not automatically resolved.

## Model extents

Select model geometry before or during the script. Read X width, Y depth and Z height in the Rhino command history. The values are actual world-axis dimensions converted to metres. For a rotated design, a world-axis bounding box may be substantially larger than the design's local rectangular footprint. The script does not produce new geometry.

## Plan grid

Enter the number of bays in X and Y, then the respective spacings in metres. Pick an origin. The script makes numbered X axes and lettered Y axes, with extensions and text dots, on a separate OA_GRID layer. Subsequent runs create OA_GRID_02, OA_GRID_03, etc. It does not move any existing geometry or intentionally change the current layer. Text dots are reference aids, not printed drawing annotations. The grid has no calculated structural properties.

## Troubleshooting

- Python import error outside Rhino: use Script Editor inside Rhino, not Terminal, to run tools.
- Nothing happens: check the Rhino command prompt for a pending selection or input.
- Wrong dimensions: confirm the document's model units and whether the source geometry was modelled to scale.
- Grid not visible: switch to Top view and inspect the newest OA_GRID layer; check that it is visible.
- Undo: use Rhino's Undo after a model-changing script; inspect the result. Keep a saved copy before running. Undo does not remove a CSV file written to disk.
- Unexpected traceback: report the Rhino build, macOS version, script name, exact message and reproduction steps in a GitHub issue, excluding private model data.
