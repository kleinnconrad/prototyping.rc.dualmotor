"""Study: second bearing of the centre driveshaft of the dual motor setup.

The Castle combo (1406 4600KV) with 45T on 68T gives a theoretical top speed of approx. 165 km/h at 11.1 V; the
centre driveshaft then turns at approx. 33,800 rpm, at the critical speed of the shaft with the centre shaft support
between the motors (approx. 33,500 rpm, estimate with 85 N/mm). The study answers two questions:

* Space: where along the shaft is room for an upright with a bearing (the upright of the centre shaft support:
  half width 11.0 mm around the shaft axis, from the chassis plate to 11.0 mm above the axis, 6.0 mm long, 0.5 mm
  clearance)? A test body is moved along the shaft from the front edge of the ESCs to the front cup joint and checked
  for overlap with the parts of the assembly and the bodies of the electronics layout.
* Effect: first bending critical speed of the shaft with 1 or 2 bearings (beam model of the speedrun script
  scripts/cad/generate_shaft_support.py, extended to several springs) for the layouts of the study.

Result (2026-12-16, layout with one support at y = 125.9 and the Hobbywing ESCs): in front of the ESCs a bearing fits
only directly behind the front cup joint (+1 %); layout B (Castle motors, Mamba X, bearings at y = 119.5 and 162.5)
gives approx. 40,500 rpm and is built in the CAD model since then. With the Hobbywing QuicRun combos (owner,
2026-12-16, for the costs; ESC 39.8 mm along the car) and the spur gear 64T the supports stand at y = 120.0 and 167.0
(approx. 40,600 rpm at 85 N/mm, generate_shaft_support_dual_motor.py). Run on the present assembly, the space scan shows the present layout (the
supports are not counted as obstacles).

Usage (from the root directory of the repository, after generate_dual_motor.py):
    python scripts/dual_motor/study_second_shaft_bearing.py [--root <folder>]

Requires the packages cadquery and numpy.
"""
import argparse
import math
import os
import sys

import numpy as np
import cadquery as cq

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.abspath("scripts/cad"))
import generate_shaft_support_dual_motor as SSD  # noqa: E402
import paths as PA  # noqa: E402

HALF_WIDTH, LENGTH, GAP = 11.0, 6.0, 0.5         # upright of the centre shaft support, clearance
SCAN = (165.0, 241.0, 0.5)                       # bearing positions of the space scan (y from, to, step)
STIFFNESS = (85.0, 150.0, 300.0)                 # N/mm per bearing (85: support in series with its O-ring, estimate)
KV, CELLS_V, FDR = 4600, (11.1, 12.6), 68 / 45 * 2.47    # Castle 1406 4600KV, 45T on 68T


def test_body(g, yb):
    """Upright with clearance around the shaft axis at the bearing position yb."""
    r, z0, za = HALF_WIDTH + GAP, SSD.SS.PLATE_T, g["za"]
    lo, hi = yb - LENGTH / 2 - GAP, yb + LENGTH / 2 + GAP
    box = cq.Solid.makeBox(2 * r, hi - lo, za - z0, cq.Vector(-r, lo, z0))
    top = cq.Solid.makeCylinder(r, hi - lo, cq.Vector(0, lo, za), cq.Vector(0, 1, 0))
    return box.fuse(top)


def space_scan(g, root):
    """Bearing positions in SCAN without overlap of the test body; returns (free ranges, blocking parts per y)."""
    from generate_dual_motor import read_assembly
    import generate_dual_motor_electronics as E
    parts = [(nm.replace("_", " ").rsplit(" ", 1)[0], s) for nm, s, _ in read_assembly(PA.assembly(root))]
    parts += [(n, s) for n, k, s, _ in E.electronics(PA.plate_geom(root))]
    skip = ("centre driveshaft", "chassis plate", "centre shaft support", "bearing of the centre shaft support",
            "split sleeve of the centre shaft support")
    near = [(n, s) for n, s in parts if not n.startswith(skip) and s.BoundingBox().xmin < 13 and
            s.BoundingBox().xmax > -13 and s.BoundingBox().ymax > SCAN[0] - 10 and s.BoundingBox().zmin < 31]
    free, blocked = [], {}
    for yb in np.arange(SCAN[0], SCAN[1] + 1e-6, SCAN[2]):
        t = test_body(g, yb)
        tb = t.BoundingBox()
        hits = [n for n, s in near if s.BoundingBox().ymin < tb.ymax and s.BoundingBox().ymax > tb.ymin and
                t.intersect(s).Volume() > 1e-3]
        blocked[round(yb, 1)] = hits
        if not hits:
            free.append(round(yb, 1))
    ranges = []
    for y in free:
        if ranges and abs(y - ranges[-1][1] - SCAN[2]) < 1e-6:
            ranges[-1][1] = y
        else:
            ranges.append([y, y])
    return ranges, blocked


def main():
    parser = argparse.ArgumentParser(description="Study of a second bearing of the centre driveshaft.")
    parser.add_argument("--root", default=PA.ROOT, help="root folder of the part folders (default: %(default)s)")
    args = parser.parse_args()
    p = SSD.setup(PA.plate_geom(args.root))
    g = SSD.SS.layout(SSD.supports(p)[0][1])                     # pins and shaft
    y0, y1 = g["pins"]
    span, mid = y1 - y0, (y0 + y1) / 2
    per_kmh = p["shaft_speed"] / 130.0
    speeds = [KV * v * math.pi * 0.064 * 60 / 1000 / FDR for v in CELLS_V]
    print(f"shaft: pins y = {y0:.2f} and {y1:.2f} mm (span {span:.1f} mm), {per_kmh:.1f} rpm per km/h")
    print(f"Castle 1406 {KV}KV, 45T on 68T (FDR {FDR:.2f}): " + ", ".join(
        f"{v:g} V {s:.0f} km/h (shaft {s * per_kmh:,.0f} rpm)" for v, s in zip(CELLS_V, speeds)))

    ranges, blocked = space_scan(g, args.root)
    print(f"\nspace scan, bearing at y = {SCAN[0]:g} to {SCAN[1]:g} mm (upright {2 * HALF_WIDTH:g} x {LENGTH:g} mm, "
          f"clearance {GAP:g} mm):")
    print("  free bearing positions: " + (", ".join(f"y = {a:.1f} to {b:.1f} mm ({(a - y0) / span:.2f} to "
                                                    f"{(b - y0) / span:.2f} of the span)" for a, b in ranges) or "none"))
    last = None
    for y, hits in blocked.items():
        key = tuple(sorted(set(hits)))
        if key != last:
            print(f"  from y = {y:6.1f} mm: " + (", ".join(key) if key else "free"))
            last = key

    cases = [("1 bearing between the motors and the ESCs (2026-12-15)", [125.9]),
             ("1 bearing at mid-span (speedrun support)", [mid]),
             ("A: 2026-12-15 + bearing behind the front cup joint", [125.9, 237.2]),
             ("B: bearing behind the motors + bearing at mid-span", [119.5, mid]),
             ("B: bearing at 110.0 + bearing at mid-span", [110.0, mid])]
    print("\nfirst bending critical speed of the centre driveshaft (estimate):")
    for k in STIFFNESS:
        print(f"  {k:g} N/mm per bearing")
        for name, ys in cases:
            n = SSD.critical_speed(p, g, [(y, k) for y in ys])
            pos = ", ".join(f"{y:.1f} ({(y - y0) / span:.2f})" for y in ys)
            print(f"    {name:52s} y = {pos:28s} {n:7,.0f} rpm = {n / per_kmh:4.0f} km/h; ratio to the shaft speed "
                  f"at {speeds[0]:.0f} km/h: {n / (speeds[0] * per_kmh):.2f}")


if __name__ == "__main__":
    main()
