# OpenArch-AI

Open source architectural automation tools for Rhino 8, aimed at architecture students, designers and small practices.

OpenArch-AI starts with small, readable Python scripts that remove repetitive modelling tasks without requiring a programming background. This is a **v0.1.0 starter release**, not an AI service: the current tools are deterministic, run locally and do not require a Claude, OpenAI or other API key.

## v0.2 development preview — drawing production

Run `scripts/05_drawing_toolkit.py` inside Rhino 8 ScriptEditor for a single launcher with eight operations: point-to-point and overall dimensions, plan and section drawings, saved-camera 2D linework, level markers, layer setup and model audit.

See [Drawing toolkit usage and interactive acceptance checklist](docs/DRAWING_TOOLKIT.md). New drawing layers and native dimension objects are additive; source geometry is not intentionally modified. This preview is **not yet interactively verified inside Rhino**, and is not an official stable release. No AI, Codex or API key is needed.

The generic reference grid is no longer in the v0.2 launcher. The standalone v0.1 script is retained for existing users only.

## Tools

| Script | What it does | Changes the model? |
| --- | --- | --- |
| `01_layer_setup.py` | Adds 12 architectural layers with a restrained colour palette for site, structure, water, section linework and more. Existing layers are left alone. | Adds missing layers |
| `02_area_schedule.py` | Measures selected closed planar boundaries and exports object IDs, names, layer names and individual areas in m² to CSV. | No geometry changes; writes a new CSV |
| `03_model_extents.py` | Reports overall X, Y and Z dimensions in metres and a bounding rectangle area. | No geometry changes |
| `04_plan_grid.py` (legacy v0.1 only) | Generates a numbered and lettered reference grid at a picked origin using bay spacings in metres. | Adds lines and text dots on a new layer |

These scripts are useful for early design, housing studies, model organisation and drawing preparation. They use Rhino's own geometry tools and standard library only.

## Quick start on macOS

1. Extract the project ZIP into a permanent location such as Documents.
2. Open Rhino 8 and create a blank test model using a standard unit system, e.g. millimetres or metres.
3. Type `ScriptEditor` into Rhino's command prompt and press Return. The first launch may initialise Rhino's Python 3 environment.
4. In Script Editor, open one of the .py files in the scripts folder using File > Open. The first line specifies Python 3.
5. Press the editor's Run button. Follow the prompts within Rhino.
6. Check the result and command history before using a script on a studio project.

No Homebrew, external pip package or virtual environment is required for use inside Rhino.

For more details, see [Installation and usage](docs/INSTALL.md) and [Manual Rhino test checklist](docs/RHINO_SMOKE_TEST.md).

## Example workflow

- Create the layer palette in a blank housing model.
- Draw closed planar room outlines and give each a meaningful object name.
- Run the area schedule and open the CSV in Excel, Numbers or a text editor.
- Select your model geometry and measure its overall extents before preparing a section or drawing.

## Limitations

- Requires desktop Rhino 8 with its Python 3 runtime. macOS is the intended platform; the scripts have not yet been tested in a live Rhino installation on either macOS or Windows.
- Areas are calculated independently in their actual curve planes. Overlapping or nested boundaries are NOT subtracted or combined. They are not automatically gross or net internal areas.
- Extents are world-aligned, not oriented bounding boxes or actual footprints.
- The reference grid is horizontal in world XY, at the Z coordinate of the picked point. It is not a structural engineering design.
- This project does not currently include AI inference, Grasshopper components, MCP servers or environmental simulation. Those are potential future additions.

Always work on a copy of an important model and review the results. No personal data is sent to an external service.

## Development and testing

The standalone unit tests exercise numerical conversions, grid geometry, layer creation behavior, boundary filtering and CSV export with pure Python and a small fake Rhino interface. They do not load RhinoCommon.

From the project directory on a computer with Python 3:

```sh
python3 -m unittest discover -s tests -v
```

GitHub Actions is configured to execute the same tests. A separate manual smoke-test checklist covers the Rhino-specific integration points.

## Roadmap

- Verify all four scripts on Rhino 8 for macOS and record findings.
- Add layer-based schedules and configurable drawing templates.
- Explore Grasshopper integration and optional MCP-based tool access.
- Investigate optional AI assistance with explicit user control, no hard-coded credentials and no automatic upload of design files.

These are planned directions, not completed features.

## Contributing

See [CONTRIBUTING.md](CONTRIBUTING.md). Feedback from architecture students and Rhino users is welcome.

## Licence

MIT. See [LICENSE](LICENSE).
