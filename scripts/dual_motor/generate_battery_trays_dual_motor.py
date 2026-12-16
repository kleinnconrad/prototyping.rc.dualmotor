"""Generate the 2 battery trays of the dual motor setup: shorty LiPo hardcase (2S or 3S) on edge on the outer parts.

Own part, derived from the speedrun battery tray (repository prototyping.rc.speedrun): the geometry is generated with
its script scripts/cad/generate_battery_tray.py (copy, unchanged) and the parameters
cad/dual_motor/battery_tray/battery_tray_dual_motor_parameters.json.

* Left tray on the holes H38 to H41 of the chassis plate, right tray = left tray mirrored on the holes H42 to H45. Each
  tray is fixed with 4 countersunk screws M3x8 from below (chassis plate 3.0 mm) into blind holes in the end stops.
* The battery (up to 96 x 47 x 25 mm) stands on its narrow side between 2 end stops and 2 side walls, outside the
  motor and the ESC of its side; 2 velcro straps 20 mm wrap battery and floor.
* Position (owner, 2026-12-15): as far toward End A as possible without touching the steering; the slanted front edge
  of the earlier outline of the chassis plate limited the trays. The larger outline (2026-12-16) leaves them in place;
  the distance to the edge of the plate is checked (EDGE_MIN).

Checks: the holes of the trays are holes of the chassis plate (right tray: mirrored), the trays lie on the chassis
plate (distance to its edge), no overlap of the trays, the batteries and the straps with the parts of the assembly,
clearances to the servo mount, the servo, the steering and the motors, and the clearance to the front tyre turned over
the steering range (TYRE, STEER; right side, the left side is the mirror image).

Usage (from the root directory of the repository, after generate_dual_motor.py):
    python scripts/dual_motor/generate_battery_trays_dual_motor.py [--root <folder>] [--no-check]

Outputs (chassis plate coordinates, below cad/dual_motor or the root folder given with --root; paths.py):
* battery_tray/battery_tray_dual_motor_left.step / .stl and battery_tray/battery_tray_dual_motor_right.step / .stl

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
import paths as PA  # noqa: E402

DENSITY_PA12 = 1.01
EDGE_MIN = 1.0                 # smallest distance of a tray to the edge of the chassis plate
CLEARANCE_MIN = 0.5            # smallest clearance of the trays, batteries and straps to the other parts
TYRE = (64.0, 30.0)            # front tyre: diameter, width (as the tyre check of the speedrun front splitter)
HUB_TO_CENTRE = 6.35           # wheel centre plane inside the outer face of the hex hub (as the speedrun renders)
STEER = 45.0                   # steering angle checked both ways (degrees; as the speedrun front splitter check)
TYRE_MIN = 3.0                 # smallest clearance to the front tyre
STEERING = ("servo", "steering", "bellcrank", "bridge")          # parts of the steering (names in the assembly)


def params(plate_geom=None):
    """Parameters of the left tray; the hole positions are read from the given geometry data of the chassis plate."""
    BT.PLATE_GEOM = plate_geom or PA.plate_geom()
    return load_params(PA.TRAY_PARAMS)


def layout(p):
    return BT.layout(p)


def car_parts(plate_geom=None):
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


def tyre_clearance(by, own_right):
    """Smallest distance of the front tyre (right side) to the tray, the battery and the straps of the right side,
    with the tyre turned about the kingpin from -STEER to +STEER degrees. Wheel: axis of the wheel bearings, centre
    plane HUB_TO_CENTRE inside the outer face of the hex hub; kingpin: vertical axis through the middle of the
    kingpins (the caster is neglected). Returns (smallest distance, angle)."""
    hub = by["running gear hex hub 12 End A right"].BoundingBox()
    axis = by["running gear wheel bearings 5x10x4 End A right"].BoundingBox().center
    kp = by["running gear kingpins End A right"].BoundingBox().center
    d, w = TYRE
    xw = hub.xmax - HUB_TO_CENTRE
    tyre = cq.Solid.makeCylinder(d / 2, w, cq.Vector(xw - w / 2, axis.y, axis.z), cq.Vector(1, 0, 0))
    best = (1e9, 0.0)
    for ang in np.arange(-STEER, STEER + 0.1, 3.0):
        t = tyre.rotate(cq.Vector(kp.x, kp.y, 0), cq.Vector(kp.x, kp.y, 1), float(ang))
        for s in own_right:
            best = min(best, (t.distance(s), float(ang)))
    return best


def check(own, p, geom, assembly):
    """Overlap with the parts of the assembly, clearances; returns the list of errors."""
    from generate_dual_motor import read_assembly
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
                 ("battery tray left", "motor 3652SL left"), ("battery tray right", "motor 3652SL right")):
        if a in by and b in by:
            d = by[a].distance(by[b])
            print(f"  clearance {a} / {b}: {d:.2f} mm")
            if d < CLEARANCE_MIN:
                errors.append(f"clearance {a} / {b} {d:.2f} mm")
    own_right = [s for n, _, s in own if n.endswith("right")]
    steering = [(bn, b) for bn, b in base if any(k in bn for k in STEERING) and "servo mount" not in bn]
    d, bn = min((min(s.distance(b) for s in own_right), bn) for bn, b in steering)
    print(f"  clearance of the right tray, battery and straps to the steering: {d:.2f} mm ({bn})")
    if d < CLEARANCE_MIN:
        errors.append(f"clearance to the steering {d:.2f} mm")
    d, ang = tyre_clearance(by, own_right)
    print(f"  clearance to the front tyre ({TYRE[0]:g} x {TYRE[1]:g}) over +-{STEER:g} degrees of steering: {d:.2f} mm "
          f"(at {ang:+.0f} degrees)")
    if d < TYRE_MIN:
        errors.append(f"clearance to the front tyre {d:.2f} mm")
    g = layout(p)
    print(f"  battery: x = +-{-g['x_in']:.2f} to +-{-g['x_out']:.2f} mm, y = {g['ym'] - g['L'] / 2:.2f} to "
          f"{g['ym'] + g['L'] / 2:.2f} mm, top {g['zf'] + g['H']:.2f} mm above z = 0; tray y = {g['ty0']:.2f} to "
          f"{g['ty1']:.2f} mm")
    return errors


def main():
    parser = argparse.ArgumentParser(description="Battery trays of the dual motor setup: parts and checks.")
    parser.add_argument("--root", default=PA.ROOT, help="root folder of the part folders (default: %(default)s)")
    parser.add_argument("--no-check", action="store_true", help="skip the checks")
    args = parser.parse_args()
    t0 = time.time()
    p = params(PA.plate_geom(args.root))
    own = car_parts(PA.plate_geom(args.root))
    for name, kind, s in own:
        if kind == "tray":
            stem = PA.out(args.root, f"{PA.TRAY}_{name.rsplit(' ', 1)[1]}")
            cq.exporters.export(s, stem + ".step")
            cq.exporters.export(s, stem + ".stl", tolerance=0.01, angularTolerance=0.1)
    print(f"wrote {PA.TRAY}_left and _right (.step, .stl) below {args.root} ({time.time() - t0:.0f} s)")
    if args.no_check:
        return
    with open(PA.plate_geom(args.root), encoding="utf-8") as f:
        geom = json.load(f)
    errors = check(own, p, geom, PA.assembly(args.root))
    if errors:
        print("checks: FAILED - " + "; ".join(errors))
        sys.exit(1)
    print("checks: passed")


if __name__ == "__main__":
    main()
