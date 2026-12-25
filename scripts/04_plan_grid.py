#! python 3
"""Generate a rectangular architectural reference grid on the World XY plane."""
import math


def letter_label(index):
    if index < 0:
        raise ValueError("Negative grid index")
    result = ""
    index += 1
    while index:
        index, remainder = divmod(index - 1, 26)
        result = chr(65 + remainder) + result
    return result


def grid_geometry(origin, x_bays, y_bays, dx, dy):
    """Return (start, end, label anchor, label) for each grid axis."""
    if not (1 <= x_bays <= 50 and 1 <= y_bays <= 50):
        raise ValueError("Bay count must be between 1 and 50")
    if not all(math.isfinite(v) and v > 0 for v in (dx, dy)):
        raise ValueError("Spacings must be positive and finite")
    x, y, z = origin
    extension = min(dx, dy) * 0.25
    width, depth = x_bays * dx, y_bays * dy
    lines = []
    for i in range(x_bays + 1):
        a = (x+i*dx, y-extension, z)
        b = (x+i*dx, y+depth+extension, z)
        lines.append((a, b, (a[0], a[1]-extension/2, z), str(i+1)))
    for j in range(y_bays + 1):
        a = (x-extension, y+j*dy, z)
        b = (x+width+extension, y+j*dy, z)
        lines.append((a, b, (a[0]-extension/2, a[1], z), letter_label(j)))
    return lines


def main():
    import rhinoscriptsyntax as rs
    import Rhino
    import scriptcontext as sc
    from System.Drawing import Color
    from System import Guid

    units = sc.doc.ModelUnitSystem
    if str(units) in ("None", "CustomUnits", "Unset"):
        print("Set a standard model length unit before generating a grid.")
        return
    x_bays = rs.GetInteger("Number of bays along world X", 4, 1, 50)
    if x_bays is None:
        return
    y_bays = rs.GetInteger("Number of bays along world Y", 3, 1, 50)
    if y_bays is None:
        return
    dx = rs.GetReal("X bay spacing in metres", 6.0, 0.01, 1000.0)
    if dx is None:
        return
    dy = rs.GetReal("Y bay spacing in metres", 6.0, 0.01, 1000.0)
    if dy is None:
        return
    origin = rs.GetPoint("Pick grid origin (grid is horizontal in world XY)")
    if origin is None:
        return
    scale = Rhino.RhinoMath.UnitScale(Rhino.UnitSystem.Meters, units)
    lines = grid_geometry((float(origin.X), float(origin.Y), float(origin.Z)),
                          x_bays, y_bays, dx*scale, dy*scale)

    base = "OA_GRID"
    name, suffix = base, 2
    while rs.IsLayer(name):
        name, suffix = "{}_{:02d}".format(base, suffix), suffix+1
    undo = sc.doc.BeginUndoRecord("OpenArch plan grid")
    layer_index = -1
    created = []
    try:
        layer = Rhino.DocObjects.Layer()
        layer.Name = name
        layer.Color = Color.FromArgb(140, 145, 155)
        layer_index = sc.doc.Layers.Add(layer)
        if layer_index < 0:
            raise RuntimeError("Could not create grid layer")
        attrs = Rhino.DocObjects.ObjectAttributes()
        attrs.LayerIndex = layer_index
        for a, b, label_point, label in lines:
            p = Rhino.Geometry.Point3d
            line_id = sc.doc.Objects.AddLine(p(*a), p(*b), attrs)
            if line_id == Guid.Empty:
                raise RuntimeError("Could not create grid line")
            created.append(line_id)
            dot = Rhino.Geometry.TextDot(label, p(*label_point))
            dot_id = sc.doc.Objects.AddTextDot(dot, attrs)
            if dot_id == Guid.Empty:
                raise RuntimeError("Could not create grid label")
            created.append(dot_id)
        print("Created {} axes and labels on {}".format(len(lines), name))
    except Exception as exc:
        for object_id in created:
            sc.doc.Objects.Delete(object_id, True)
        if layer_index >= 0:
            sc.doc.Layers.Delete(layer_index, True)
        print("Grid creation failed; attempted to remove partial output: {}".format(exc))
    finally:
        if undo:
            sc.doc.EndUndoRecord(undo)
        sc.doc.Views.Redraw()


if __name__ == "__main__":
    main()
