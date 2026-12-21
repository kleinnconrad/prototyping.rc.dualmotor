"""Generate the top brace of the dual motor setup: carbon plate 3.0 mm with a new hole for the fan holder.

Own part (owner, 2026-12-20), derived from the speedrun top brace (repository prototyping.rc.speedrun, carbon 2.0 mm,
verified in the speedrun car): the same outline, obround cutout and holes
(cad/speedrun_parts/chassis/top_brace_speedrun/top_brace_speedrun_geometry.json, copy), with

* a thickness of 3.0 mm: the bottom face stays on the contact faces of the upper bulkheads and on the cap of the motor
  mount, the top face lies 1.0 mm higher;
* the new hole B16 on the centre line of the bar between the motors: third screw of the fan holder
  (generate_fan_holder_dual_motor.py), which also uses the holes B07 and B08 (free in the dual motor setup).

Parameters: cad/dual_motor/top_brace/top_brace_dual_motor_parameters.json. The geometry data and the DXF file are in
the coordinates of the speedrun top brace (x = 0 centre line, y = 0 end edge with B01 to B04 at End A); in the car
the top brace lies turned by 180 degrees about z (chassis plate x = -x, y = offset - y).

Checks: the base geometry with 2.0 mm reproduces the speedrun top brace of the assembly of the speedrun chassis
(position in the car); no overlap with the parts of the assembly and the bodies of the electronics layout; material
beside the new holes; thread engagement of the screws through the top brace; clearances.

Usage (from the root directory of the repository, after generate_dual_motor.py and generate_battery_trays_dual_motor.py):
    python scripts/dual_motor/generate_top_brace_dual_motor.py [--root <folder>] [--no-check]

Outputs (below cad/dual_motor or the root folder given with --root; paths.py):
* top_brace/top_brace_dual_motor.step / .stl: top brace in the coordinates of the speedrun top brace
* top_brace/top_brace_dual_motor.dxf (2D milling) and _geometry.json

Requires the packages cadquery, ezdxf and numpy.
"""
import argparse
import copy
import json
import os
import sys
import time

import numpy as np
import cadquery as cq

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.abspath("scripts/cad"))
import generate_top_brace_speedrun as TB  # noqa: E402
from generate_bulkhead_lower import load_params  # noqa: E402
from generate_drawing import contour_points  # noqa: E402
from generate_driveshaft import PLATE_T  # noqa: E402
from generate_dxf import build_dxf  # noqa: E402
from generate_solid import chamfered_plate_solid  # noqa: E402
import paths as PA  # noqa: E402

BASE_GEOM = "cad/speedrun_parts/chassis/top_brace_speedrun/top_brace_speedrun_geometry.json"
BASE_NAME = "speedrun top brace"         # part of the assembly of the speedrun chassis that this part replaces
NAME = "top brace (dual motor)"
DENSITY = 1.6                            # carbon, g/cm3
EDGE_MIN = 2.0                           # material between a new hole and the outline
MIN_GAP = 0.5                            # clearance to the parts that do not touch the top brace
BASE_TOL = 0.5                           # mm3: the base geometry against the speedrun top brace of the assembly
# parts that the top brace touches by design (contact faces, screws) and the signal cables with their Y junction,
# which lie on the top brace: no clearance is required
TOUCHING = ("upper bulkhead", "cap of the motor mount", "spacer nuts of the fan holder", "nuts of the fan holder",
            "screws of the fan holder",
            "Y junction", "Y cable", "signal cable")


def params():
    return load_params(PA.TOP_BRACE_PARAMS)


def base_geometry():
    with open(BASE_GEOM, encoding="utf-8") as f:
        return json.load(f)


def frame(base=None):
    """Position of the top brace in the car: offset c (chassis plate y = c - y of the top brace, x = -x) from the
    screws of both upper bulkheads, and the height of the bottom face (contact faces of the upper bulkheads above the
    top face of the chassis plate, z = PLATE_T)."""
    base = base or base_geometry()
    lp, up = load_params(TB.LOWER), load_params(TB.UPPER)
    c = sum(TB.brace_offset(base, up["deck_screw_y"])) / 2
    return c, PLATE_T + lp["axis_z"] + up["deck_h"]


def z_range(p=None):
    """Bottom and top face of the top brace in the car."""
    z0 = frame()[1]
    return z0, z0 + (p or params())["thickness"]


def geometry(p=None):
    """Geometry data (format of the chassis plates, coordinates of the speedrun top brace): the speedrun top brace with
    the thickness and the new holes of the parameters."""
    p = p or params()
    base = base_geometry()
    c, _ = frame(base)
    g = copy.deepcopy(base)
    g["thickness"] = p["thickness"]
    g["holes"] += [{"id": h["id"], "x": round(-h["x"], 3), "y": round(c - h["y"], 3)} for h in p["new_holes"]]
    g["basis"] = (f"Top brace of the dual motor setup: outline, obround cutout and holes of the speedrun top brace "
                  f"(top_brace_speedrun_geometry.json), thickness {p['thickness']:g} instead of {base['thickness']:g}, new "
                  f"holes {', '.join(h['id'] for h in p['new_holes'])} for the fan holder "
                  f"(generate_top_brace_dual_motor.py). Position in the car: chassis plate x = -x, y = {c:.2f} - y.")
    return g


def holes_in_car(g=None):
    """Holes of the top brace in chassis plate coordinates: id -> (x, y)."""
    g = g or geometry()
    c, _ = frame()
    return {h["id"]: (-h["x"], c - h["y"]) for h in g["holes"]}


def part_solid(g, p):
    """Solid in the coordinates of the top brace, with the chamfers of the speedrun top brace."""
    return chamfered_plate_solid(g, p["edge_chamfer"], p["hole_chamfer"])


def in_car(solid):
    c, z0 = frame()
    return solid.rotate(cq.Vector(0, 0, 0), cq.Vector(0, 0, 1), 180).translate(cq.Vector(0, c, z0))


def car_parts():
    """Top brace in chassis plate coordinates: list of (name, kind, solid)."""
    p = params()
    return [(NAME, "brace", in_car(part_solid(geometry(p), p)))]


def plan_distance(q, prims):
    """Smallest distance of a point to a contour (plan view)."""
    pts = contour_points(prims, 400)
    a, b = pts, np.roll(pts, -1, axis=0)
    ab = b - a
    t = np.clip(((q - a) * ab).sum(1) / np.maximum((ab * ab).sum(1), 1e-12), 0, 1)
    return float(np.min(np.hypot(*(a + ab * t[:, None] - q).T)))


def check(own, p, g, assembly, plate_geom):
    """Base geometry, overlaps, material beside the new holes, threads and clearances; returns the list of errors."""
    import generate_dual_motor as G
    import generate_dual_motor_electronics as E
    t0 = time.time()
    errors = []
    brace = own[0][2]
    # 1. the base geometry in the position of this script against the speedrun top brace of the base assembly
    base = base_geometry()
    ref = [s for nm, s, _ in G.read_assembly(G.ASSEMBLY) if nm.replace("_", " ") == BASE_NAME]
    rebuilt = in_car(chamfered_plate_solid(base, p["edge_chamfer"], p["hole_chamfer"]))
    diff = ref[0].cut(rebuilt).Volume() + rebuilt.cut(ref[0]).Volume() if ref else float("inf")
    c, z0 = frame(base)
    print(f"position in the car: chassis plate y = {c:.2f} - y of the top brace, bottom face z = {z0:.2f} mm, top face "
          f"z = {z0 + p['thickness']:.2f} mm; base geometry ({base['thickness']:g} mm) against the {BASE_NAME} of "
          f"{G.ASSEMBLY}: difference {diff:.3f} mm3")
    if not ref:
        return [f"the assembly {G.ASSEMBLY} has no {BASE_NAME}"]
    if diff > BASE_TOL:
        errors.append(f"base geometry differs from the {BASE_NAME} of the assembly by {diff:.2f} mm3")
    # 2. overlaps and clearances
    parts = [(n, s) for n, s in ((nm.replace("_", " ").rsplit(" ", 1)[0], s) for nm, s, _ in G.read_assembly(assembly))
             if n not in (NAME, BASE_NAME)]
    elec = [(n, s) for n, k, s, _ in E.electronics(plate_geom)]
    print(f"read {len(parts)} parts of the assembly and {len(elec)} bodies of the electronics layout ({time.time() - t0:.0f} s)")
    a, worst, near = brace.BoundingBox(), 0.0, []
    for bn, b in parts + elec:
        bb = b.BoundingBox()
        if a.xmin > bb.xmax + 3 or bb.xmin > a.xmax + 3 or a.ymin > bb.ymax + 3 or bb.ymin > a.ymax + 3 \
                or a.zmin > bb.zmax + 3 or bb.zmin > a.zmax + 3:
            continue
        v = brace.intersect(b).Volume()
        worst = max(worst, v)
        if v > 1e-3:
            print(f"  interference {NAME} / {bn}: {v:.3f} mm3")
        if not bn.startswith(TOUCHING):
            near.append((brace.distance(b), bn))
    print(f"interference check of the top brace with the {len(parts)} parts of the assembly and the {len(elec)} bodies "
          f"of the electronics layout: largest {worst:.4f} mm3")
    if worst > 1e-3:
        errors.append(f"interference {worst:.3f} mm3")
    for d, bn in sorted(near)[:8]:
        print(f"  clearance {NAME} / {bn}: {d:.2f} mm")
        if d < MIN_GAP:
            errors.append(f"clearance to {bn} {d:.2f} mm")
    # 3. new holes: material to the outline, section of the bar
    outline = contour_points(g["outline"], 200)
    new_ids = {h["id"] for h in p["new_holes"]}
    for h in g["holes"]:
        if h["id"] not in new_ids:
            continue
        edge = plan_distance(np.array([h["x"], h["y"]]), g["outline"]) - g["hole_d"] / 2
        nxt = list(outline[1:]) + [outline[0]]                 # width of the outline on the line across the hole
        xs = [a[0] + (b[0] - a[0]) * (h["y"] - a[1]) / (b[1] - a[1]) for a, b in zip(outline, nxt)
              if (a[1] - h["y"]) * (b[1] - h["y"]) < 0]
        width = max(xs) - min(xs)
        net, gross0 = (width - g["hole_d"]) * p["thickness"], width * base["thickness"]
        hx, hy = -h["x"], c - h["y"]
        print(f"new hole {h['id']}: chassis plate x = {hx:.2f}, y = {hy:.2f} mm (top brace x = {h['x']:.2f}, y = "
              f"{h['y']:.2f} mm), diameter {g['hole_d']:g} mm; {edge:.2f} mm of material to the outline (required "
              f"{EDGE_MIN:g} mm); section of the bar at the hole {net:.1f} mm2 ({width:.2f} - {g['hole_d']:g}) x "
              f"{p['thickness']:g} (bar of the speedrun top brace without a hole: {gross0:.1f} mm2)")
        if edge < EDGE_MIN:
            errors.append(f"material beside {h['id']} {edge:.2f} mm")
    # 4. screws through the top brace: thread engagement with the thicker plate
    length, depth = p["bulkhead_screws"]
    eng_b = length - p["thickness"]
    cl, cap_h, cdepth = p["cap_screws"]
    eng_c = cl - p["thickness"] - cap_h
    print(f"screws M3x{length:g} in the upper bulkheads (B01, B02, B14, B15): thread engagement {eng_b:.1f} mm "
          f"({length - base['thickness']:.1f} mm with the speedrun top brace; drill depth {depth:g} mm); screws "
          f"M3x{cl:g} through the cap into the motor mount (B10, B11): thread engagement {eng_c:.1f} mm "
          f"({cl - base['thickness'] - cap_h:.1f} mm with the speedrun top brace; drill depth {cdepth:g} mm); "
          f"required {p['min_thread']:g} mm")
    if min(eng_b, eng_c) < p["min_thread"] or eng_b > depth or eng_c > cdepth:
        errors.append("thread engagement of the screws through the top brace")
    vol = brace.Volume() / 1000
    bb = part_solid(g, p).BoundingBox()
    print(f"top brace: valid {brace.isValid()}, {bb.xlen:.2f} x {bb.ylen:.2f} x {p['thickness']:g} mm, {len(g['holes'])} "
          f"holes, {vol:.2f} cm3, carbon {vol * DENSITY:.1f} g (speedrun top brace {ref[0].Volume() / 1000:.2f} cm3, "
          f"{ref[0].Volume() / 1000 * DENSITY:.1f} g)")
    if not brace.isValid():
        errors.append("solid not valid")
    return errors


def write(p, g, root):
    solid = part_solid(g, p)
    cq.exporters.export(solid, PA.out(root, PA.TOP_BRACE + ".step"))
    cq.exporters.export(solid, PA.out(root, PA.TOP_BRACE + ".stl"), tolerance=0.01, angularTolerance=0.1)
    build_dxf(g).saveas(PA.out(root, PA.TOP_BRACE + ".dxf"))
    with open(PA.out(root, PA.TOP_BRACE + "_geometry.json"), "w", encoding="utf-8") as f:
        json.dump(g, f, indent=1)
        f.write("\n")


def main():
    parser = argparse.ArgumentParser(description="Top brace of the dual motor setup: part files and checks.")
    parser.add_argument("--root", default=PA.ROOT, help="root folder of the part folders (default: %(default)s)")
    parser.add_argument("--no-check", action="store_true", help="skip the checks")
    args = parser.parse_args()
    t0 = time.time()
    p = params()
    g = geometry(p)
    write(p, g, args.root)
    print(f"wrote {PA.TOP_BRACE} (.step, .stl, .dxf) and _geometry.json below {args.root} ({time.time() - t0:.0f} s)")
    if args.no_check:
        return
    errors = check(car_parts(), p, g, PA.assembly(args.root), PA.plate_geom(args.root))
    if errors:
        print("checks: FAILED - " + "; ".join(errors))
        sys.exit(1)
    print("checks: passed")


if __name__ == "__main__":
    main()
