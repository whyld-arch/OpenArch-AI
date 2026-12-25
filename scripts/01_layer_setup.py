#! python 3
"""Create a starter architectural layer palette without changing existing layers."""

LAYERS = (
    ("OA_01_SITE", (110, 110, 110)),
    ("OA_02_STRUCTURE", (80, 80, 80)),
    ("OA_03_WALLS", (45, 45, 45)),
    ("OA_04_OPENINGS", (70, 120, 160)),
    ("OA_05_FLOORS", (130, 105, 80)),
    ("OA_06_FURNITURE", (145, 145, 145)),
    ("OA_07_LANDSCAPE", (90, 135, 90)),
    ("OA_08_WATER", (50, 125, 175)),
    ("OA_09_SECTION_CUT", (30, 30, 30)),
    ("OA_10_PROJECTION", (170, 170, 170)),
    ("OA_11_ANNOTATION", (90, 90, 90)),
    ("OA_12_REFERENCE", (190, 140, 70)),
)


def create_layers(rs):
    created, existing, failed = [], [], []
    for name, color in LAYERS:
        if rs.IsLayer(name):
            existing.append(name)
            continue
        try:
            if rs.AddLayer(name, color):
                created.append(name)
            else:
                failed.append(name)
        except Exception as exc:
            failed.append("{} ({})".format(name, exc))
    return created, existing, failed


def main():
    import rhinoscriptsyntax as rs

    if rs.GetString("Create 12 OpenArch architectural layers?", "Yes",
                    ["Yes", "No"]) != "Yes":
        return
    created, existing, failed = create_layers(rs)
    print("Created: {} | Existing: {} | Failed: {}".format(
        len(created), len(existing), len(failed)))
    for name in failed:
        print("Could not create: " + name)


if __name__ == "__main__":
    main()
