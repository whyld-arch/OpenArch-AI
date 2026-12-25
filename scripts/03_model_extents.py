#! python 3
"""Measure the overall world-axis-aligned extents of selected model objects."""
import math


def extents(points, metres_per_unit):
    if not points:
        raise ValueError("No bounding box points")
    if not math.isfinite(metres_per_unit) or metres_per_unit <= 0:
        raise ValueError("Invalid unit scale")
    axes = list(zip(*points))
    if len(axes) != 3 or any(not math.isfinite(v) for axis in axes for v in axis):
        raise ValueError("Invalid 3D bounding box")
    return tuple((max(axis) - min(axis)) * metres_per_unit for axis in axes)


def main():
    import rhinoscriptsyntax as rs
    import Rhino
    import scriptcontext as sc

    units = sc.doc.ModelUnitSystem
    if str(units) in ("None", "CustomUnits", "Unset"):
        print("Set a standard model length unit before measuring.")
        return
    ids = rs.GetObjects("Select model objects to measure", preselect=True)
    if not ids:
        return
    box = rs.BoundingBox(ids)
    if not box:
        print("Could not calculate a bounding box for this selection.")
        return
    scale = Rhino.RhinoMath.UnitScale(units, Rhino.UnitSystem.Meters)
    x, y, z = extents([(float(p.X), float(p.Y), float(p.Z)) for p in box], scale)
    print("OpenArch | Overall world-axis-aligned extents")
    print("Objects selected: {}".format(len(ids)))
    print("X width: {:.3f} m | Y depth: {:.3f} m | Z height: {:.3f} m".format(x, y, z))
    print("Bounding rectangle: {:.3f} m² (not the building footprint)".format(x*y))


if __name__ == "__main__":
    main()
