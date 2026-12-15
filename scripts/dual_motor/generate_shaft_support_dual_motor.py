"""Generate the centre shaft support of the dual motor setup: one ball bearing on the centre driveshaft between the motors.

Own part, derived from the speedrun centre shaft support (repository prototyping.rc.speedrun, verified in the car): the
same bearing seat (bearing 10 x 15 x 4 in an O-ring), upright, bar and split sleeve, generated with its script
scripts/cad/generate_shaft_support.py (copy, unchanged) and the parameters
cad/dual_motor/shaft_support/shaft_support_dual_motor_parameters.json.

* The speedrun support at mid-span overlaps with the ESCs of the dual motor setup (crosswise behind the motors, only
  19 mm apart). The support stands between the 2 motors (27.8 mm apart): the upright directly behind the ESCs
  (parameter bearing_y), the bar below the shaft between the ends of the motors and the ESCs, fixed with 2
  countersunk screws M3x10 from below
  through the holes H46 and H47 of the chassis plate, 8.0 mm in front of and behind the bearing (the speedrun script
  places the bearing in the middle between the 2 holes). The blind holes lie below the trough of the bearing path.
* The bearing is 0.28 of the span away from the rear pin instead of at mid-span: the critical speed of the shaft is
  calculated with the beam model of the speedrun script.

Checks: no overlap of the support, the bearing and the sleeve with the parts of the assembly and with the bodies of
the electronics layout (ESCs); clearances to the motors, the ESCs, the cup joint, the top brace and the shaft; wall of
the ring, thread of the screws, material between the blind holes and the trough; critical speed for the support
stiffnesses of the parameters.

Usage (from the root directory of the repository, after generate_dual_motor.py and generate_battery_trays_dual_motor.py):
    python scripts/dual_motor/generate_shaft_support_dual_motor.py [--root <folder>] [--no-check]

Outputs (below cad/dual_motor or the root folder given with --root; paths.py):
* shaft_support/shaft_support_dual_motor.step / .stl: support in the coordinates of the chassis plate
* shaft_support/shaft_support_dual_motor_sleeve_half.step / .stl: one half of the split sleeve (axis along y from y = 0)

Requires the packages cadquery and numpy.
"""
import argparse
import math
import os
import sys
import time

import cadquery as cq

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.abspath("scripts/cad"))
import generate_shaft_support as SS  # noqa: E402
import generate_battery_tray as BT  # noqa: E402
from generate_bulkhead_lower import load_params  # noqa: E402
import paths as PA  # noqa: E402

PLATE_THICKNESS = 3.0          # carbon chassis plate of the dual motor setup: the screws M3x10 reach 7.0 into the support
MOTOR_GAP = 0.5               # clearance of the motors to the upright (smallest motor axis, see check)
SERIES_STIFFNESS = 85.0        # N/mm: support in series with its O-ring seat (speedrun support, estimate of the speedrun repository)
OWN = ("centre shaft support", "bearing of the centre shaft support", "split sleeve of the centre shaft support")
TOUCHING = {("split sleeve of the centre shaft support", "centre driveshaft"),
            ("split sleeve of the centre shaft support", "bearing of the centre shaft support"),
            ("bearing of the centre shaft support", "centre shaft support")}

_speedrun_layout = SS.layout


def _layout(p):
    """Layout of the speedrun script with the bearing at bearing_y (the upright and the bore follow yc)."""
    g = _speedrun_layout(p)
    g["yc"] = p.get("bearing_y", g["yc"])
    return g


SS.layout = _layout


def setup(plate_geom=None):
    """Parameters; the speedrun script reads the holes from the chassis plate and the ear of the battery tray (far
    from the support in the dual motor setup) from the battery tray of the dual motor setup."""
    geom = plate_geom or PA.plate_geom()
    SS.PLATE_GEOM = geom
    BT.PLATE_GEOM = geom
    BT.PARAMS = PA.TRAY_PARAMS
    return load_params(PA.SUPPORT_PARAMS)


def car_parts(plate_geom=None):
    """Support, bearing and split sleeve in chassis plate coordinates: list of (name, kind, solid)."""
    return SS.car_parts_in_plate(setup(plate_geom))


def check(own, p, assembly, plate_geom):
    """Overlaps, clearances, wall, thread and critical speed; returns the list of errors."""
    from generate_dual_motor import read_assembly
    import generate_dual_motor_electronics as E
    t0 = time.time()
    base = [(n, s) for n, s in ((nm.replace("_", " ").rsplit(" ", 1)[0], s) for nm, s, _ in read_assembly(assembly))
            if n not in OWN]
    elec = [(n, s) for n, k, s, _ in E.electronics(plate_geom)]
    print(f"read {len(base)} parts of the assembly and {len(elec)} bodies of the electronics layout ({time.time() - t0:.0f} s)")
    errors, worst = [], 0.0
    for name, kind, s in own:
        a = s.BoundingBox()
        for bn, b in base + elec + [(n, q) for n, _, q in own if n != name]:
            if (name, bn) in TOUCHING or (bn, name) in TOUCHING:
                continue
            bb = b.BoundingBox()
            if a.xmin > bb.xmax or bb.xmin > a.xmax or a.ymin > bb.ymax or bb.ymin > a.ymax or a.zmin > bb.zmax \
                    or bb.zmin > a.zmax:
                continue
            v = s.intersect(b).Volume()
            if v > 1e-3:
                print(f"  interference {name} / {bn}: {v:.3f} mm3")
            worst = max(worst, v)
    print(f"interference check of the {len(own)} parts with the {len(base)} parts of the assembly and the "
          f"{len(elec)} bodies of the electronics layout: largest {worst:.4f} mm3")
    if worst > 1e-3:
        errors.append(f"interference {worst:.3f} mm3")
    by = dict(base + elec)
    sup = own[0][2]
    for other in ("motor 3660 left", "motor 3660 right", "ESC left", "ESC right", "cup joint End B", "speedrun top brace",
                  "centre driveshaft"):
        d = sup.distance(by[other])
        print(f"  clearance centre shaft support / {other}: {d:.2f} mm")
        if d < SS.MIN_GAP:
            errors.append(f"clearance to {other} {d:.2f} mm")
    g = SS.layout(p)
    _, od, _ = p["bearing"]
    ring = p["housing"][1] - (od / 2 + p["bore_clearance"])
    thread = p["screw"][1] - PLATE_THICKNESS
    print(f"  bearing: y = {g['yc']:.2f} mm ({(g['yc'] - g['pins'][0]) / (g['pins'][1] - g['pins'][0]):.2f} of the span "
          f"from the rear pin, mid-span y = {(g['pins'][0] + g['pins'][1]) / 2:.2f} mm), z = {g['za']:.2f} mm; wall of "
          f"the ring {ring:.2f} mm; thread M3 in the support {thread:.1f} mm")
    if ring < SS.MIN_RING or thread < SS.MIN_THREAD:
        errors.append("wall of the ring or thread too short")
    # blind holes below the trough of the bearing path: material between the end of the hole and the trough
    hd, depth = p["screw_hole"]
    rt = od / 2 + p["bore_clearance"] + p["insertion_clearance"][0]
    il, hl = p["insertion_clearance"][1], p["housing"][0]
    troughs = ((g["yc"] - hl / 2 - il, g["yc"] - hl / 2), (g["yc"] + hl / 2, g["yc"] + hl / 2 + il))
    for (hx, hy), name in zip(g["hs"], p["mount_holes"]):
        under = any(ya < hy + hd / 2 and hy - hd / 2 < yb for ya, yb in troughs)
        xe = max(0.0, abs(hx) - hd / 2)                                      # edge of the hole nearest to the shaft axis
        top = g["za"] - math.sqrt(rt ** 2 - xe ** 2) if under and xe < rt else g["zb"]
        rest = top - (g["z0"] + depth)
        print(f"  {name} (x = {hx:.2f}, y = {hy:.2f} mm, {hy - g['yc']:+.2f} mm from the bearing): blind hole "
              f"{hd:g} x {depth:g}, {rest:.2f} mm of material to {'the trough' if under else 'the top face of the bar'}")
        if rest < SS.MIN_WALL:
            errors.append(f"material above the hole {name} {rest:.2f} mm")
    # the upright overlaps the ends of the motors along the car: it limits the centre distance of spur gear and pinion
    x_min = p["housing"][1] + MOTOR_GAP + E.MOTOR_R
    teeth = math.ceil(x_min * 2 * 48 / 25.4)
    print(f"  smallest motor axis beside the support: x = +-{x_min:.2f} mm (spur gear plus pinion at least {teeth} teeth "
          f"48DP; the long holes of the mount allow 93 to 127 teeth; the gearing is not fixed yet)")
    vol = sup.Volume() / 1000
    print(f"  support: valid {sup.isValid()}, {vol:.2f} cm3, PA12 {vol * SS.PA12:.1f} g")
    speed = p["shaft_speed"]
    mid = dict(g, yc=(g["pins"][0] + g["pins"][1]) / 2)
    for k in [None, SERIES_STIFFNESS] + list(p["support_stiffness"]) + [math.inf]:
        n, n_mid = SS.critical_speed(p, g, k), SS.critical_speed(p, mid, k)
        label = "none" if k is None else "rigid" if math.isinf(k) else f"{k:g} N/mm"
        print(f"  critical speed, support {label}: {n:,.0f} rpm ({n / speed:.2f} x the shaft speed at 130 km/h; at "
              f"mid-span {n_mid:,.0f} rpm)")
    return errors


def main():
    parser = argparse.ArgumentParser(description="Centre shaft support of the dual motor setup: parts and checks.")
    parser.add_argument("--root", default=PA.ROOT, help="root folder of the part folders (default: %(default)s)")
    parser.add_argument("--no-check", action="store_true", help="skip the checks")
    args = parser.parse_args()
    t0 = time.time()
    plate_geom = PA.plate_geom(args.root)
    p = setup(plate_geom)
    own = car_parts(plate_geom)
    g = SS.layout(p)
    for rel, s in ((PA.SUPPORT, own[0][2]), (PA.SUPPORT + "_sleeve_half", SS.sleeve_half(p, g["shaft_d"]))):
        cq.exporters.export(s, PA.out(args.root, rel + ".step"))
        cq.exporters.export(s, PA.out(args.root, rel + ".stl"), tolerance=0.01, angularTolerance=0.1)
    print(f"wrote {PA.SUPPORT} and the sleeve half (.step, .stl) below {args.root} ({time.time() - t0:.0f} s)")
    if args.no_check:
        return
    errors = check(own, p, PA.assembly(args.root), plate_geom)
    if errors:
        print("checks: FAILED - " + "; ".join(errors))
        sys.exit(1)
    print("checks: passed")


if __name__ == "__main__":
    main()
