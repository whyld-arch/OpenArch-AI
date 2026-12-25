#! python 3
"""Export areas of selected closed planar curves to CSV (square metres)."""
import csv
import math
import os


def square_metres(area, metres_per_unit):
    if not math.isfinite(area) or area < 0:
        raise ValueError("Invalid area")
    if not math.isfinite(metres_per_unit) or metres_per_unit <= 0:
        raise ValueError("Invalid unit scale")
    return area * metres_per_unit ** 2


def spreadsheet_text(value):
    """Protect user-supplied labels from formula interpretation in spreadsheets."""
    text = str(value or "")
    if text.lstrip().startswith(("=", "+", "-", "@")) or text.startswith(("\t", "\r", "\n")):
        return "'" + text
    return text


def collect_areas(rs, ids, scale):
    rows, skipped = [], []
    for object_id in ids:
        try:
            if not (rs.IsCurveClosed(object_id) and rs.IsCurvePlanar(object_id)):
                skipped.append((object_id, "Open or non-planar curve"))
                continue
            result = rs.CurveArea(object_id)
            if result is None:
                raise ValueError("Area calculation failed")
            area = square_metres(float(result[0]), scale)
            rows.append((str(object_id), spreadsheet_text(rs.ObjectName(object_id)),
                         spreadsheet_text(rs.ObjectLayer(object_id)), area))
        except Exception as exc:
            skipped.append((object_id, str(exc)))
    return rows, skipped


def export_csv(path, rows):
    # Exclusive creation prevents silently overwriting an existing schedule.
    with open(path, "x", encoding="utf-8-sig", newline="") as file:
        writer = csv.writer(file)
        writer.writerow(("object_id", "name", "layer", "area_m2"))
        for object_id, name, layer, area in rows:
            writer.writerow((object_id, name, layer, format(area, ".6f")))


def main():
    import rhinoscriptsyntax as rs
    import Rhino
    import scriptcontext as sc

    units = sc.doc.ModelUnitSystem
    if str(units) in ("None", "CustomUnits", "Unset"):
        print("Set a standard model length unit before exporting.")
        return
    scale = Rhino.RhinoMath.UnitScale(units, Rhino.UnitSystem.Meters)
    ids = rs.GetObjects("Select closed planar room or floor boundary curves",
                        rs.filter.curve, preselect=True)
    if not ids:
        return
    rows, skipped = collect_areas(rs, ids, scale)
    for object_id, reason in skipped:
        print("Skipped {}: {}".format(object_id, reason))
    if not rows:
        print("No measurable closed planar boundaries.")
        return
    print("Total of individual areas: {:.3f} m² ({} boundaries).".format(
        sum(row[3] for row in rows), len(rows)))
    path = rs.SaveFileName("Save area schedule (new file)", "CSV files (*.csv)|*.csv||")
    if not path:
        return
    if not os.path.splitext(path)[1]:
        path += ".csv"
    try:
        export_csv(path, rows)
    except OSError as exc:
        print("Could not save CSV: {}".format(exc))
        return
    print("Saved {} rows to {}".format(len(rows), path))


if __name__ == "__main__":
    main()
