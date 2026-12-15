"""Generate the 2 battery trays of the dual motor setup: shorty LiPo hardcase (2S or 3S) on edge on the outer parts.

Own part, derived from the speedrun battery tray (repository prototyping.rc.speedrun): the geometry is generated with
its script scripts/cad/generate_battery_tray.py (copy, unchanged) and the parameters of this directory
(battery_tray_dual_motor_parameters.json).

* Left tray on the holes H38 to H41 of the chassis plate of the dual motor study, right tray = left tray mirrored on
  the holes H42 to H45. Each tray is fixed with 4 countersunk screws M3x8 from below (chassis plate 3.0 mm) into blind holes in the end stops.
* The battery (up to 96 x 47 x 25 mm) stands on its narrow side between 2 end stops and 2 side walls, outside the
  motor and the ESC of its side; 2 velcro straps 20 mm wrap battery and floor.

Checks: the holes of the trays are holes of the chassis plate (right tray: mirrored), the trays lie on the chassis
plate (distance to its edge), no overlap of the trays, the batteries and the straps with the parts of the assembly of
the study, clearances to the servo mount, the servo and the motors.

Usage (from the root directory of the repository, after generate_dual_motor_study.py):
    python cad/studies/dual_motor/generate_battery_trays_dual_motor.py [--plate-geom <json>] [--assembly <step>]
        [--out <directory>] [--no-check]

Outputs (chassis plate coordinates, in the directory of this script or the directory given with --out):
* battery_tray_dual_motor_left.step / .stl and battery_tray_dual_motor_right.step / .stl

Requires the packages cadquery and numpy.
"""
import argparse
import json
import os
import sys
import time

import numpy as np
import cadquery as cq

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.abspath("scripts/cad"))
import generate_battery_tray as BT  # noqa: E402
from generate_bulkhead_lower import load_params  # noqa: E402

PARAMS = os.path.join(HERE, "battery_tray_dual_motor_parameters.json")
PLATE_GEOM = os.path.join(HERE, "chassis_plate_dual_motor_study_geometry.json")
ASSEMBLY = os.path.join(HERE, "dual_motor_study_assembly.step")
STEM = "battery_tray_dual_motor"
DENSITY_PA12 = 1.01
EDGE_MIN = 1.0                 # smallest distance of a tray to the edge of the chassis plate
CLEARANCE_MIN = 0.5            # smallest clearance of the trays, batteries and straps to the other parts


def params(plate_geom=PLATE_GEOM):
    """Parameters of the left tray; the hole positions are read from the given geometry data of the chassis plate."""
    BT.PLATE_GEOM = plate_geom
    return load_params(PARAMS)


def layout(p):
    return BT.layout(p)


def car_parts(plate_geom=PLATE_GEOM):
    """Trays, batteries and straps of both sides in chassis plate coordinates: list of (name, kind, solid)."""
    p = params(plate_geom)
    left = [("battery tray left", "tray", BT.tray_solid(p)), ("battery left", "battery", BT.battery_solid(p)),
            ("battery straps left", "strap", BT.straps_solid(p))]
    right = [(n.replace("left", "right"), k, s.mirror("YZ")) for n, k, s in left]
    return left + right


def check_holes(p, geom):
    """The holes of the left tray and the mirrored holes of the right tray are holes of the chassis plate."""
    h = {q["id"]: (q["x"], q["y"]) for q in geom["holes"]}
    errors = []
    for hid in p["mount_holes"]:
        x, y = h[hid]
        match = [k for k, (xq, yq) in h.items() if abs(xq + x) < 0.01 and abs(yq - y) < 0.01]
        print(f"  {hid} ({x:.2f}, {y:.2f}): mirrored hole of the right tray {', '.join(match) or 'missing'}")
        if not match:
            errors.append(f"no mirrored hole of {hid}")
    return errors


def edge_distance(solid, geom):
    """Smallest distance of the bottom face of a tray to the outline of the chassis plate; negative: outside."""
    from matplotlib.path import Path
    pts = []
    for s in geom["outline"]:
        pts += [s["start"]] + ([s["mid"]] if "mid" in s else []) + [s["end"]]
    poly = np.array(pts)
    path = Path(poly)
    seg_a, seg_b = poly, np.roll(poly, -1, axis=0)
    z0 = solid.BoundingBox().zmin
    dmin = 1e9
    for v in solid.Vertices():
        q = np.array([v.X, v.Y])
        if abs(v.Z - z0) > 0.05:
            continue
        ab = seg_b - seg_a
        t = np.clip(((q - seg_a) * ab).sum(1) / np.maximum((ab * ab).sum(1), 1e-12), 0, 1)
        d = np.min(np.hypot(*(seg_a + ab * t[:, None] - q).T))
        dmin = min(dmin, d if path.contains_point(q) else -d)
    return dmin


def check(own, p, geom, assembly):
    """Overlap with the parts of the assembly of the study, clearances; returns the list of errors."""
    sys.path.insert(0, HERE)
    from generate_dual_motor_study import read_assembly
    t0 = time.time()
    base = [(nm.replace("_", " ").rsplit(" ", 1)[0], s) for nm, s, _ in read_assembly(assembly)]
    print(f"read {len(base)} parts of the assembly ({time.time() - t0:.0f} s)")
    errors = check_holes(p, geom)
    for name, kind, s in own:
        if kind == "tray":
            d = edge_distance(s, geom)
            vol = s.Volume() / 1000
            print(f"  {name}: valid {s.isValid()}, {vol:.2f} cm3, PA12 {vol * DENSITY_PA12:.1f} g, distance to the "
                  f"edge of the chassis plate {d:.2f} mm")
            if not s.isValid() or d < EDGE_MIN:
                errors.append(f"{name}: not valid or {d:.2f} mm to the edge of the chassis plate")
    worst = 0.0
    for name, kind, s in own:
        a = s.BoundingBox()
        for bn, b in base:
            bb = b.BoundingBox()
            if a.xmin > bb.xmax or bb.xmin > a.xmax or a.ymin > bb.ymax or bb.ymin > a.ymax or a.zmin > bb.zmax \
                    or bb.zmin > a.zmax:
                continue
            v = s.intersect(b).Volume()
            if v > 1e-3:
                print(f"  interference {name} / {bn}: {v:.3f} mm3")
            worst = max(worst, v)
    print(f"interference check of the {len(own)} new parts with all {len(base)} parts: largest {worst:.4f} mm3")
    if worst > 1e-3:
        errors.append(f"interference {worst:.3f} mm3")
    by = dict(base)
    by.update({n: s for n, _, s in own})
    for a, b in (("battery tray right", "running gear servo mount floating post"), ("battery tray right", "running gear servo"),
                 ("battery right", "running gear servo mount top plate"), ("battery straps right", "running gear servo mount top plate"),
                 ("battery tray left", "motor 3660 left"), ("battery tray right", "motor 3660 right")):
        if a in by and b in by:
            d = by[a].distance(by[b])
            print(f"  clearance {a} / {b}: {d:.2f} mm")
            if d < CLEARANCE_MIN:
                errors.append(f"clearance {a} / {b} {d:.2f} mm")
    g = layout(p)
    print(f"  battery: x = +-{-g['x_in']:.2f} to +-{-g['x_out']:.2f} mm, y = {g['ym'] - g['L'] / 2:.2f} to "
          f"{g['ym'] + g['L'] / 2:.2f} mm, top {g['zf'] + g['H']:.2f} mm above the bottom face of the chassis plate")
    return errors


def main():
    parser = argparse.ArgumentParser(description="Battery trays of the dual motor setup: parts and checks.")
    parser.add_argument("--plate-geom", default=PLATE_GEOM, help="geometry data of the chassis plate of the study")
    parser.add_argument("--assembly", default=ASSEMBLY, help="assembly of the study (for the checks)")
    parser.add_argument("--out", default=HERE, help="output directory (default: the directory of this script)")
    parser.add_argument("--no-check", action="store_true", help="skip the checks")
    args = parser.parse_args()
    os.makedirs(args.out, exist_ok=True)
    t0 = time.time()
    p = params(args.plate_geom)
    own = car_parts(args.plate_geom)
    for name, kind, s in own:
        if kind == "tray":
            stem = os.path.join(args.out, f"{STEM}_{name.rsplit(' ', 1)[1]}")
            cq.exporters.export(s, stem + ".step")
            cq.exporters.export(s, stem + ".stl", tolerance=0.01, angularTolerance=0.1)
    print(f"wrote {STEM}_left and {STEM}_right (.step, .stl) in {args.out} ({time.time() - t0:.0f} s)")
    if args.no_check:
        return
    with open(args.plate_geom, encoding="utf-8") as f:
        geom = json.load(f)
    errors = check(own, p, geom, args.assembly)
    if errors:
        print("checks: FAILED - " + "; ".join(errors))
        sys.exit(1)
    print("checks: passed")


if __name__ == "__main__":
    main()
