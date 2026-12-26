#! python 3
"""OpenArch-AI v0.2 development preview. Run inside Rhino 8 ScriptEditor."""
import math
import pathlib
import runpy

PLOT = {
    "CUT": ((35, 35, 35), 0.50),
    "SILHOUETTE": ((65, 65, 65), 0.35),
    "PROJECTION": ((120, 120, 120), 0.18),
    "HIDDEN": ((160, 160, 160), 0.13),
    "DIMENSIONS": ((50, 80, 110), 0.18),
    "LEVELS": ((60, 85, 100), 0.18),
}


def unique_name(base, exists):
    name, index = base, 2
    while exists(name):
        name = "{}_{:02d}".format(base, index)
        index += 1
    return name


def xyz(p):
    return (float(p.X), float(p.Y), float(p.Z))


def horizontal_axis(a, b, tolerance):
    dx, dy = b[0]-a[0], b[1]-a[1]
    length = math.hypot(dx, dy)
    if length <= tolerance:
        raise ValueError("Pick two horizontally separated points.")
    return dx/length, dy/length, 0.0


def extent_dimensions(lo, hi, offset, tolerance):
    """Three world-axis dimensions, placed on XY/XZ planes outside the bounds."""
    x, y, z = lo
    X, Y, Z = hi
    if offset <= tolerance:
        raise ValueError("Dimension offset must exceed tolerance.")
    candidates = [
        ((x,y,z), (X,y,z), (x,y-offset,z)),
        ((x,y,z), (x,Y,z), (x-offset,y,z)),
        ((x,y,z), (x,y,Z), (x-offset,y,z)),
    ]
    return [p for p, length in zip(candidates, (X-x,Y-y,Z-z))
            if length > tolerance]


def segment_category(visibility, section, silhouette):
    if visibility == "Hidden":
        return "HIDDEN"
    if visibility != "Visible":
        return None
    return "CUT" if section else "SILHOUETTE" if silhouette else "PROJECTION"


def metre_scale(Rhino, doc):
    if str(doc.ModelUnitSystem) in ("None", "Unset", "CustomUnits"):
        raise ValueError("Set standard model units first.")
    scale = Rhino.RhinoMath.UnitScale(doc.ModelUnitSystem, Rhino.UnitSystem.Meters)
    if not math.isfinite(scale) or scale <= 0:
        raise ValueError("Invalid model unit conversion.")
    return scale


def selected_geometry(Rhino, rs, doc):
    ids = rs.GetObjects("Select source geometry", preselect=True)
    allowed = (Rhino.Geometry.Brep, Rhino.Geometry.Extrusion,
               Rhino.Geometry.Surface, Rhino.Geometry.Mesh, Rhino.Geometry.Curve)
    result = []
    skipped = 0
    for oid in ids or []:
        obj = doc.Objects.FindId(oid)
        if obj is None or not isinstance(obj.Geometry, allowed) or not obj.Geometry.IsValid:
            skipped += 1
            continue
        result.append(obj)
    if skipped:
        print("Skipped {} invalid or unsupported objects (including blocks).".format(skipped))
    return result


def bounds(Rhino, objects):
    box = Rhino.Geometry.BoundingBox.Empty
    for obj in objects:
        box.Union(obj.Geometry.GetBoundingBox(True))
    if not box.IsValid:
        raise ValueError("No valid model bounds.")
    return box


class Output:
    """Only owns newly created layers and objects; rollback on exceptions."""
    def __init__(self, Rhino, rs, doc, prefix):
        self.Rhino, self.rs, self.doc = Rhino, rs, doc
        self.prefix = unique_name(prefix, lambda name: any(
            rs.IsLayer(name + "_" + key) for key in PLOT))
        self.layers, self.ids = {}, []
        self.undo = 0

    def __enter__(self):
        self.undo = self.doc.BeginUndoRecord(self.prefix)
        return self

    def layer(self, category):
        from System.Drawing import Color
        if category not in self.layers:
            layer = self.Rhino.DocObjects.Layer()
            layer.Name = self.prefix + "_" + category
            rgb, weight = PLOT[category]
            layer.Color = Color.FromArgb(*rgb)
            layer.PlotWeight = weight
            index = self.doc.Layers.Add(layer)
            if index < 0:
                raise RuntimeError("Could not create " + layer.Name)
            self.layers[category] = (index, layer.Name)
        return self.layers[category]

    def attrs(self, category):
        attr = self.Rhino.DocObjects.ObjectAttributes()
        attr.LayerIndex = self.layer(category)[0]
        attr.SetUserString("OpenArch-AI", self.prefix)
        return attr

    def track(self, oid):
        from System import Guid
        if oid is None or oid == Guid.Empty:
            raise RuntimeError("Rhino could not create an output object.")
        self.ids.append(oid)
        return oid

    def curve(self, curve, category):
        self.track(self.doc.Objects.AddCurve(curve, self.attrs(category)))

    def dimension(self, a, b, c):
        dim = self.Rhino.Geometry.LinearDimension.FromPoints(a, b, c)
        if dim is None or not dim.IsValid:
            raise ValueError("Invalid dimension: pick distinct points and an offset.")
        dim.DimensionStyleId = self.doc.DimStyles.Current.Id
        self.track(self.doc.Objects.AddLinearDimension(dim, self.attrs("DIMENSIONS")))

    def __exit__(self, kind, value, traceback):
        try:
            if kind:
                for oid in reversed(self.ids):
                    if not self.doc.Objects.Delete(oid, True):
                        print("Could not roll back output object {}".format(oid))
                for index, name in reversed(list(self.layers.values())):
                    if not self.doc.Layers.Delete(index, True):
                        print("Could not roll back output layer {}".format(name))
            else:
                print("Created {} objects on {} layers: {}".format(
                    len(self.ids), len(self.layers), self.prefix))
        finally:
            if self.undo:
                self.doc.EndUndoRecord(self.undo)
            self.doc.Views.Redraw()
        return False


def dimension_tool(Rhino, rs, doc, overall=False):
    g = Rhino.Geometry
    if overall:
        objs = selected_geometry(Rhino, rs, doc)
        if not objs:
            return
        box = bounds(Rhino, objs)
        offset = rs.GetReal("Dimension offset in metres", 1.0, 0.001)
        if offset is None:
            return
        triples = extent_dimensions(xyz(box.Min), xyz(box.Max),
                                    offset/metre_scale(Rhino, doc), doc.ModelAbsoluteTolerance)
        triples = [tuple(g.Point3d(*p) for p in t) for t in triples]
    else:
        a = rs.GetPoint("Snap to first wall, edge or reference point")
        if a is None:
            return
        b = rs.GetPoint("Snap to second point", a)
        if b is None:
            return
        c = rs.GetPoint("Pick dimension line position off the measured line")
        if c is None:
            return
        triples = [(a, b, c)]
    if not triples:
        return
    with Output(Rhino, rs, doc, "OA_DIM") as out:
        for a, b, c in triples:
            out.dimension(a, b, c)


def hidden_lines(Rhino, doc, objects, viewport, clip=None):
    """Compute using Rhino's hidden-line engine; no changes to source objects."""
    g = Rhino.Geometry
    params = g.HiddenLineDrawingParameters()
    params.AbsoluteTolerance = doc.ModelAbsoluteTolerance
    params.Flatten = True
    params.IncludeHiddenCurves = True
    params.IncludeTangentEdges = False
    params.IncludeTangentSeams = False
    if not params.SetViewport(viewport):
        raise ValueError("Invalid drawing viewport.")
    if clip is not None:
        params.AddClippingPlane(clip)
        params.OccludingSectionOption = True
    accepted = 0
    for obj in objects:
        if params.AddGeometry(obj.Geometry, g.Transform.Identity, str(obj.Id), clip is not None):
            accepted += 1
        else:
            print("HLD skipped {}".format(obj.Id))
    if not accepted:
        raise ValueError("No suitable source objects.")
    drawing = g.HiddenLineDrawing.Compute(params, True)
    if drawing is None:
        raise RuntimeError("Rhino hidden-line computation failed.")
    curves = []
    try:
        flatten = g.Transform.PlanarProjection(g.Plane.WorldXY)
        for seg in drawing.Segments:
            if seg is None or seg.CurveGeometry is None or seg.ParentCurve is None:
                continue
            category = segment_category(str(seg.SegmentVisibility),
                str(seg.ParentCurve.SilhouetteType) == "SectionCut", seg.IsSceneSilhouette)
            if category is None:
                continue
            curve = seg.CurveGeometry.DuplicateCurve()
            if curve and curve.Transform(flatten) and curve.IsValid:
                if curve.GetLength() > doc.ModelAbsoluteTolerance:
                    curves.append((curve, category))
    finally:
        drawing.Dispose()
    return curves


def cut_view(Rhino, doc, box, plane):
    # Detached viewport; never reorient the live user's camera.
    g = Rhino.Geometry
    vp = Rhino.Display.RhinoViewport(doc.Views.ActiveView.ActiveViewport)
    try:
        vp.LockedProjection = False
        if not vp.ChangeToParallelProjection(True):
            raise RuntimeError("Could not set parallel projection.")
        normal = plane.Normal
        direction = -normal
        distance = max(box.Diagonal.Length * 2, doc.ModelAbsoluteTolerance * 100)
        vp.SetCameraDirection(direction, True)
        vp.CameraUp = plane.YAxis
        vp.SetCameraLocation(box.Center + normal * distance, True)
        if not vp.ZoomBoundingBox(box):
            raise RuntimeError("Could not frame drawing.")
        return Rhino.DocObjects.ViewportInfo(vp)
    finally:
        vp.Dispose()


def drawing_tool(Rhino, rs, doc, mode):
    g = Rhino.Geometry
    objects = selected_geometry(Rhino, rs, doc)
    if not objects:
        return
    clip = None
    if mode == "NamedView":
        names = list(rs.NamedViews() or [])
        if not names:
            print("Save a Rhino Named View first.")
            return
        name = rs.ListBox(names, "Choose a saved camera", "OpenArch Named View")
        if name is None:
            return
        idx = doc.NamedViews.FindByName(name)
        if idx < 0:
            raise ValueError("Named View not found.")
        viewport = doc.NamedViews[idx].Viewport
    else:
        if mode == "Plan":
            z = rs.GetReal("World Z cut elevation in model units")
            if z is None:
                return
            plane = g.Plane(g.Point3d(0, 0, z), g.Vector3d.XAxis, g.Vector3d.YAxis)
        else:
            a = rs.GetPoint("Pick first point of vertical section")
            if a is None:
                return
            b = rs.GetPoint("Pick second point of vertical section", a)
            if b is None:
                return
            axis = horizontal_axis(xyz(a), xyz(b), doc.ModelAbsoluteTolerance)
            plane = g.Plane(a, g.Vector3d(*axis), g.Vector3d.ZAxis)
            side = rs.GetString("Section facing (reverse if needed)", "Forward", ["Forward", "Reverse"])
            if side is None:
                return
            if side == "Reverse":
                plane = g.Plane(a, -plane.XAxis, g.Vector3d.ZAxis)
        viewport = cut_view(Rhino, doc, bounds(Rhino, objects), plane)
        # HLD clipping convention differs from clipping-plane display;
        # expose a retry option in this unverified development preview.
        clip = g.Plane(plane)
        side = rs.GetString("Clipping orientation (use Flip if opposite half is kept)",
                            "Default", ["Default", "Flip"])
        if side is None:
            return
        if side == "Default":
            clip.Flip()
    curves = hidden_lines(Rhino, doc, objects, viewport, clip)
    if not curves:
        print("No linework. Check the selected geometry and cut orientation.")
        return
    keep = rs.GetString("Include hidden lines?", "No", ["Yes", "No"])
    if keep is None:
        return
    curves = [(c,k) for c,k in curves if keep == "Yes" or k != "HIDDEN"]
    if not curves:
        print("No visible linework.")
        return
    if clip is not None and not any(k == "CUT" for c,k in curves):
        print("Warning: no cut-classified curves; verify cut height/orientation.")
    bb = g.BoundingBox.Empty
    for c, k in curves:
        bb.Union(c.GetBoundingBox(True))
    target = rs.GetPoint("Pick lower-left location for 2D drawing (World XY, z=0)")
    if target is None:
        return
    shift = g.Transform.Translation(target.X-bb.Min.X, target.Y-bb.Min.Y, 0)
    with Output(Rhino, rs, doc, "OA_" + mode.upper()) as out:
        for curve, category in curves:
            if not curve.Transform(shift):
                raise RuntimeError("Could not place drawing curve.")
            out.curve(curve, category)
    print("Drawing is flattened to world XY. Inspect in Top view.")
    if mode == "NamedView":
        print("Perspective views are not scale drawings; clipping settings are not restored.")


def level_tool(Rhino, rs, doc):
    g = Rhino.Geometry
    datum = rs.GetPoint("Pick zero-level datum on flattened XY section")
    if datum is None:
        return
    p = rs.GetPoint("Pick level point on flattened section")
    if p is None:
        return
    q = rs.GetPoint("Pick horizontal marker endpoint")
    if q is None:
        return
    size = rs.GetReal("Text height in model units", 100.0 if metre_scale(Rhino,doc) < .01 else .1, 0.00001)
    if size is None:
        return
    if abs(q.X-p.X) <= doc.ModelAbsoluteTolerance:
        raise ValueError("Marker requires horizontal length.")
    label = "{:+.3f} m".format((p.Y-datum.Y)*metre_scale(Rhino,doc))
    a, b = g.Point3d(p.X,p.Y,0), g.Point3d(q.X,p.Y,0)
    with Output(Rhino, rs, doc, "OA_LEVEL") as out:
        out.curve(g.LineCurve(a,b), "LEVELS")
        text = g.TextEntity()
        text.Plane = g.Plane(g.Point3d(min(a.X,b.X),p.Y+size*.3,0), g.Vector3d.XAxis, g.Vector3d.YAxis)
        text.DimensionStyleId = doc.DimStyles.Current.Id
        text.PlainText = label
        text.TextHeight = size
        out.track(doc.Objects.AddText(text, out.attrs("LEVELS")))


def audit(Rhino, rs, doc):
    # Scope: all active document objects, including hidden and locked.
    g = Rhino.Geometry
    settings = Rhino.DocObjects.ObjectEnumeratorSettings()
    settings.NormalObjects = True
    settings.HiddenObjects = True
    settings.LockedObjects = True
    objects = list(doc.Objects.GetObjectList(settings))
    scale = metre_scale(Rhino, doc)
    limit = rs.GetReal("Flag geometry farther from world origin than (metres)", 250.0, 0.01)
    if limit is None:
        return
    groups = {}
    counts = dict(invalid=0, open_curves=0, open_solids=0, far=0, exact_duplicates=0)
    for obj in objects:
        geom = obj.Geometry
        layer = doc.Layers[obj.Attributes.LayerIndex].FullPath
        issues = []
        if not geom.IsValid:
            issues.append("invalid")
        if isinstance(geom, g.Curve) and not geom.IsClosed:
            issues.append("open_curves")
        if isinstance(geom, (g.Brep, g.Extrusion)) and not geom.IsSolid:
            issues.append("open_solids")
        bb = geom.GetBoundingBox(True)
        if bb.IsValid:
            if max(c.DistanceTo(g.Point3d.Origin) for c in bb.GetCorners())*scale > limit:
                issues.append("far")
            key = (str(geom.GetType()), xyz(bb.Min), xyz(bb.Max))
            peers = groups.setdefault(key, [])
            if any(g.GeometryBase.GeometryEquals(geom, other) for other in peers):
                issues.append("exact_duplicates")
            else:
                peers.append(geom)
        for issue in issues:
            counts[issue] += 1
        if issues:
            print("{} | {} | {}".format(obj.Id, layer, ", ".join(issues)))
    print("Audit: {} objects; {}".format(len(objects), counts))
    print("Read-only. Open curves/surfaces and far geometry may be intentional.")


def main():
    import Rhino
    import rhinoscriptsyntax as rs
    import scriptcontext as sc
    options = ["Dimension", "OverallDimensions", "Plan", "Section", "NamedView",
               "Grid", "Level", "LayerSetup", "Audit"]
    choice = rs.ListBox(options, "Choose an architectural drawing tool", "OpenArch-AI v0.2 preview")
    if choice is None:
        return
    try:
        if choice in ("Dimension", "OverallDimensions"):
            dimension_tool(Rhino, rs, sc.doc, choice == "OverallDimensions")
        elif choice in ("Plan", "Section", "NamedView"):
            drawing_tool(Rhino, rs, sc.doc, choice)
        elif choice == "Level":
            level_tool(Rhino, rs, sc.doc)
        elif choice == "Audit":
            audit(Rhino, rs, sc.doc)
        elif choice in ("Grid", "LayerSetup"):
            file = "04_plan_grid.py" if choice == "Grid" else "01_layer_setup.py"
            runpy.run_path(str(pathlib.Path(__file__).resolve().parent / file), run_name="__main__")
    except Exception as exc:
        print("OpenArch-AI: {}".format(exc))
        raise


if __name__ == "__main__":
    main()
