"""Generate the rear splitter of the dual motor setup (End B): short splitter plate (carbon 3.0 mm) and mounting plate (2.0 mm).

Own part (owner, 2026-12-19): a plate as the front splitter, at the rear, about 3 cm long behind the rear wheels; it
keeps clear of the rear wheels and of the dampers. It is mounted as the front splitter:

* Splitter plate 3.0 mm in the plane of the chassis plate (z = -1.0 to 2.0), with a notch for the rear end of the
  chassis plate.
* Mounting plate 2.0 mm on the top faces of the chassis plate and of the splitter plate (z = 2.0 to 4.0): own part
  with the outline and the holes M1 to M3 and J1 to J5 of the mounting plate of the front splitter, mirrored to End B,
  without the 2 holes of the body posts (P1, P2; owner, 2026-12-19: obsolete at the rear, 5 screws are enough for the
  joint; the rear body posts stay on the shock tower). The chassis plate has the holes H50, H51, H52 at End B for it:
  H34, H35, H36 mirrored on the line in the middle between the lower bulkheads (generate_dual_motor.py).
* Countersunk screws M3x10 from below with hex nuts M3 on the mounting plate: 3 through the chassis plate, 5 through the
  splitter plate (joints J1 to J5).

The parts are built with the script of the speedrun front splitter (scripts/cad/generate_front_splitter.py, copy,
unchanged) in the mirrored frame (y -> s - y, s = y of H03 + y of H30), with the values of the front splitter
(cad/dual_motor/front_splitter/front_splitter_dual_motor_parameters.json) and the outline of
cad/dual_motor/rear_splitter/rear_splitter_dual_motor_parameters.json, and mirrored back.

Checks: no overlap of the plates and the screws with each other, with the chassis plate and with the parts of the
assembly at End B; bottom and top faces flush with the chassis plate; plan view clearance to the rear tyres (at any height of the wheel) and to the parts that move
with the rear wheels; the holes of the chassis plate at End B have the pattern of the holes of the front end. The edge
of the body
at the rear (ZooRacing Hellcat) is not measured and not checked.

Usage (from the root directory of the repository, after generate_dual_motor.py):
    python scripts/dual_motor/generate_rear_splitter_dual_motor.py [--root <folder>] [--no-check]

Outputs (below cad/dual_motor or the root folder given with --root; paths.py):
* rear_splitter/rear_splitter_dual_motor_plate.step / .stl / .dxf and _geometry.json
* rear_splitter/rear_splitter_dual_motor_mounting_plate.step / .stl / .dxf and _geometry.json
  (STEP, STL and geometry data in the position in the car; the DXF files for the order in the frame of the plate)

Requires the packages cadquery, ezdxf and matplotlib.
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
import generate_front_splitter as FS  # noqa: E402
from generate_bulkhead_lower import cyl_z, load_params  # noqa: E402
from generate_solid import plate_solid  # noqa: E402
import paths as PA  # noqa: E402

STEM = PA.REAR_SPLITTER + "_plate"
STEM_MOUNT = PA.REAR_SPLITTER + "_mounting_plate"
TOP = 2.0                      # top face of the chassis plate (as the speedrun chassis plate): the other parts stand on it
RUNNING_GEAR = "cad/generic_parts/running_gear_parameters.json"
OWN_PREFIX = "rear_splitter"   # names of these parts in the assembly
NAMES = {"splitter": "rear splitter plate (dual motor) End B",
         "splitter_mount": "rear splitter mounting plate (dual motor) End B",
         "splitter_screws": "rear splitter screws M3 and hex nuts End B"}
FIXED = ("sway bar holder", "inner hinge pin", "body post")     # parts of a corner that are fixed to the chassis
UNUSED = "P"                   # holes of the body posts of the front splitter (P1, P2): not on the plates at the rear


# ------------------------------------------------------------------ mirrored frame
def mirrored(prims, s):
    """Mirror image (y -> s - y) of a chain of primitives, in the opposite direction (a counterclockwise outline stays
    counterclockwise)."""
    out = []
    for q in reversed(prims):
        m = {"type": q["type"], "start": [q["end"][0], s - q["end"][1]], "end": [q["start"][0], s - q["start"][1]]}
        if q["type"] == "arc":
            m.update(mid=[q["mid"][0], s - q["mid"][1]], center=[q["center"][0], s - q["center"][1]], r=q["r"])
        out.append(m)
    return out


def merged(prims):
    """Consecutive line primitives on one straight line as one line (the side edges of the rear end of the chassis
    plate are 2 primitives each)."""
    out = []
    for q in prims:
        if out and q["type"] == "line" and out[-1]["type"] == "line":
            a, b, c = (np.array(v, float) for v in (out[-1]["start"], out[-1]["end"], q["end"]))
            u, v = b - a, c - b
            if abs(u[0] * v[1] - u[1] * v[0]) < 1e-9 * max(1.0, np.linalg.norm(u) * np.linalg.norm(v)) and u @ v > 0:
                out[-1] = dict(out[-1], end=q["end"])
                continue
        out.append(dict(q))
    return out


def setup(plate_geom=None):
    """Parameters and geometry: (parameters of the rear splitter, parameters for the script of the front splitter in the
    mirrored frame, geometry of the chassis plate, its mirror image with the holes of the mounting plate under the
    names of the front holes, s of the mirror y -> s - y)."""
    pf, pr = load_params(PA.SPLITTER_PARAMS), load_params(PA.REAR_SPLITTER_PARAMS)
    with open(plate_geom or PA.plate_geom(), encoding="utf-8") as f:
        geom = json.load(f)
    holes = {h["id"]: (h["x"], h["y"]) for h in geom["holes"]}
    s = holes[pr["mirror_holes"][0]][1] + holes[pr["mirror_holes"][1]][1]
    outline = [[x, s - y, r] for x, y, r in pr["splitter_outline"]]
    assert abs(outline[0][1] - pf["rear_y"]) < 1e-3, "front edge of the rear splitter: not the mirror image of rear_y"
    outline[0][1] = pf["rear_y"]
    pm = dict(pf, splitter_outline=outline)
    geom_m = {"outline": merged(mirrored(geom["outline"], s)),
              "holes": [{"id": front, "x": holes[rear][0], "y": s - holes[rear][1]}
                        for front, rear in zip(pf["mount_holes"], pr["mount_holes"])]}
    return pr, pm, geom, geom_m, s


def mount_deviation(pm, geom, geom_m):
    """Largest distance between the holes of the chassis plate at End B (mirrored) and the holes of the front end that
    carry the mounting plate of the front splitter: 0 if both ends have the same hole pattern."""
    front = {h["id"]: (h["x"], h["y"]) for h in geom["holes"]}
    return max(float(np.hypot(h["x"] - front[h["id"]][0], h["y"] - front[h["id"]][1])) for h in geom_m["holes"])


def geometry_data(pm, which, geom_m, s):
    """Geometry data of a plate in chassis plate coordinates (format of the chassis plates)."""
    g = FS.geometry(pm, which, geom_m)
    g["outline"] = mirrored(g["outline"], s)
    g["holes"] = [dict(h, y=round(s - h["y"], 3)) for h in g["holes"] if not h["id"].startswith(UNUSED)]
    g["basis"] = ("Rear splitter plate of the dual motor setup (End B): carbon 3.0 mm in the plane of the chassis plate "
                  "(z = -1.0 to 2.0 in the car), countersinks on the bottom face" if which == "splitter" else
                  f"Mounting plate of the rear splitter of the dual motor setup (End B): carbon {pm['mount_t']:g} mm on the top "
                  f"faces of the chassis plate and of the splitter plate (z = {TOP:g} to {TOP + pm['mount_t']:g} in the car), "
                  "outline and holes M1 to M3 and J1 to J5 of the mounting plate of the front splitter, mirrored; no holes of "
                  "body posts, no countersinks")
    return g


# ------------------------------------------------------------------ parts
def fasteners(pm, holes):
    """Countersunk screws M3 from below and hex nuts M3 on the mounting plate, on the given holes (one solid, assembly
    only)."""
    length, d, head_d, nut_af, nut_h = pm["screws"]
    z0, z_top = TOP - pm["plate_t"], TOP + pm["mount_t"]
    k = (head_d - d) / 2                                      # height of the 90 degree head
    out = None
    for h in holes:
        x, y = h["x"], h["y"]
        s = cq.Solid.makeCone(head_d / 2, d / 2, k, cq.Vector(x, y, z0), cq.Vector(0, 0, 1))
        s = s.fuse(cyl_z(d / 2, z0 + k - 0.1, z0 + length, x, y)).fuse(FS.hex_z(nut_af, z_top, z_top + nut_h, x, y))
        out = s if out is None else out.fuse(s)
    return out.clean()


def car_parts(plate_geom=None):
    """Splitter plate, mounting plate, screws and nuts (on the holes of the chassis plate and on the joints J1 to J5) in
    chassis plate coordinates: list of (name, kind, solid)."""
    _, pm, _, geom_m, s = setup(plate_geom)
    gs, gm = (geometry_data(pm, which, geom_m, s) for which in ("splitter", "mount"))
    sp = plate_solid(gs).val().translate(cq.Vector(0, 0, TOP - pm["plate_t"]))
    mp = plate_solid(gm).val().translate(cq.Vector(0, 0, TOP))
    return [(NAMES["splitter"], "splitter", sp), (NAMES["splitter_mount"], "splitter_mount", mp),
            (NAMES["splitter_screws"], "splitter_screws", fasteners(pm, gm["holes"]))]


# ------------------------------------------------------------------ checks
def zrange(solid):
    z = [v.Z for v in solid.Vertices()]
    return min(z), max(z)


def plan_distance(points, outline):
    """Smallest distance of each point to the closed polyline outline, negative for points inside it."""
    from matplotlib.path import Path
    a, b = outline, np.roll(outline, -1, axis=0)
    ab = b - a
    l2 = np.maximum((ab * ab).sum(1), 1e-12)
    d = np.empty(len(points))
    for i in range(0, len(points), 1000):
        q = points[i:i + 1000, None, :]
        t = np.clip(((q - a) * ab).sum(2) / l2, 0.0, 1.0)
        d[i:i + 1000] = np.linalg.norm(a + ab * t[..., None] - q, axis=2).min(axis=1)
    return np.where(Path(outline).contains_points(points), -d, d)


def check(own, pr, gs, geom, assembly, deviation):
    """Checks of the rear splitter; returns the errors."""
    plate = plate_solid(geom).val().translate(cq.Vector(0, 0, TOP - geom["thickness"]))
    parts = [(n.replace("_", " "), s) for n, s in FS.assembly_front_parts(assembly, y_min=-1e9)
             if not n.startswith(OWN_PREFIX) and n != "chassis_plate" and not n.startswith("chassis_plate_")]
    by = {n.rsplit(" ", 1)[0] if n.rsplit(" ", 1)[-1].isdigit() else n: s for n, s in parts}
    box = cq.Compound.makeCompound([s for _, _, s in own]).BoundingBox()
    near = [(n, s) for n, s in by.items() if s.BoundingBox().ymin <= box.ymax + 10.0]
    errors, worst = [], 0.0
    for i, (name, kind, s) in enumerate(own):
        a = s.BoundingBox()
        for bn, b in [("chassis plate", plate)] + near + [(n, q) for n, _, q in own[i + 1:]]:
            bb = b.BoundingBox()
            if a.xmin > bb.xmax or bb.xmin > a.xmax or a.ymin > bb.ymax or bb.ymin > a.ymax or a.zmin > bb.zmax \
                    or bb.zmin > a.zmax:
                continue
            v = s.intersect(b).Volume()
            if v > 1e-3:
                print(f"  interference {name} / {bn}: {v:.3f} mm3")
            worst = max(worst, v)
    print(f"interference check of the {len(own)} parts with the chassis plate, each other and {len(near)} parts of the "
          f"assembly at End B: largest {worst:.4f} mm3")
    if worst > 1e-3:
        errors.append(f"interference {worst:.3f} mm3")
    sol = {k: s for _, k, s in own}
    sp, cp = zrange(sol["splitter"]), zrange(plate)                 # vertices: exact (bounding boxes: tolerance)
    print(f"  bottom faces: splitter plate z = {sp[0]:.2f}, chassis plate z = {cp[0]:.2f}; top faces z = {sp[1]:.2f} "
          f"and {cp[1]:.2f}")
    if abs(sp[0] - cp[0]) > 1e-6 or abs(sp[1] - cp[1]) > 1e-6:
        errors.append("splitter plate not flush with the chassis plate")
    print(f"  mounting holes: H50 to H52 at End B have the pattern of H34 to H36 at End A (largest deviation "
          f"{deviation:.4f} mm)")
    if deviation > 1e-3:
        errors.append("the holes at End B do not have the pattern of the holes at End A")
    outline = FS.dense_points(gs["outline"], 0.1)
    # rear tyres: plan view (any height of the wheel) and distance in space
    width, hub_to_centre, need, droop = pr["tyre_check"]
    r = load_params(RUNNING_GEAR)["wheel_r"]
    hub = by["running gear hex hub 12 End B right"].BoundingBox()
    axle = by["running gear wheel bearings 5x10x4 End B right"].BoundingBox().center
    xc = hub.xmax - hub_to_centre
    t = np.linspace(-1.0, 1.0, 241)
    rect = np.r_[np.c_[xc + width / 2 * t, axle.y - r + 0 * t], np.c_[xc - width / 2 + 0 * t, axle.y + r * t],
                 np.c_[xc + width / 2 + 0 * t, axle.y + r * t]]
    plan = float(plan_distance(rect, outline).min())
    space = []
    for dz in (0.0, droop):
        tyre = cq.Solid.makeCylinder(r, width, cq.Vector(xc - width / 2, axle.y, axle.z - dz), cq.Vector(1, 0, 0))
        space.append(sol["splitter"].distance(tyre))
    print(f"  rear tyre ({2 * r:g} x {width:g} mm, x = {xc - width / 2:.2f} to {xc + width / 2:.2f} mm, rear end at y = "
          f"{axle.y - r:.2f} mm): {plan:.2f} mm in the plan view (required {need:g} mm); in space {space[0]:.2f} mm, with "
          f"{droop:g} mm droop {space[1]:.2f} mm")
    if plan < need:
        errors.append(f"rear tyre {plan:.2f} mm in the plan view (required {need:g} mm)")
    # parts that move with the rear wheels: their points that can reach the plane of the plate with droop
    z_low, need = pr["part_check"]
    res = []
    for n, s in by.items():
        if "End B right" not in n or any(k in n for k in FIXED) or s.BoundingBox().zmin >= z_low:
            continue
        v, _ = s.tessellate(0.2)
        low = np.array([[q.x, q.y] for q in v if q.z < z_low])       # e.g. the lower rod end of a damper, not the upper
        res.append((float(plan_distance(low, outline).min()), n))
    dmin, nmin = min(res)
    print(f"  parts that move with the rear wheel, their points lower than z = {z_low:g} mm ({len(res)} parts): smallest "
          f"distance to the outline in the plan view {dmin:.2f} mm ({nmin}; required {need:g} mm)")
    if dmin < need:
        errors.append(f"{nmin} {dmin:.2f} mm in the plan view (required {need:g} mm)")
    return errors


def main():
    parser = argparse.ArgumentParser(description="Rear splitter of the dual motor setup: part and checks.")
    parser.add_argument("--root", default=PA.ROOT, help="root folder of the part folders (default: %(default)s)")
    parser.add_argument("--no-check", action="store_true", help="skip the checks")
    args = parser.parse_args()
    t0 = time.time()
    pr, pm, geom, geom_m, s = setup(PA.plate_geom(args.root))
    own = car_parts(PA.plate_geom(args.root))
    sol = {k: q for _, k, q in own}
    gs, gm = (geometry_data(pm, which, geom_m, s) for which in ("splitter", "mount"))
    for stem_rel, g, kind in ((STEM, gs, "splitter"), (STEM_MOUNT, gm, "splitter_mount")):
        stem = PA.out(args.root, stem_rel)
        origin, size = FS.write_plate(g, sol[kind], stem + "_geometry.json", stem)
        vol = sol[kind].Volume() / 1000
        ys = [q["end"][1] for q in g["outline"]]
        print(f"{stem_rel}: valid {sol[kind].isValid()}, {vol:.2f} cm3, carbon {vol * pr['density']:.1f} g; "
              f"{len(g['holes'])} holes; y = {min(ys):.2f} to {max(ys):.2f} mm; DXF {size[0]:.2f} x {size[1]:.2f} mm, lower "
              f"left corner at ({origin[0]:.3f}, {origin[1]:.3f})")
    print(f"screws: {len(gm['holes'])} countersunk screws M3x{pm['screws'][0]:g} with hex nuts ({len(pr['mount_holes'])} "
          f"through the chassis plate, {len(gs['holes'])} through the splitter plate)")
    print(f"wrote the rear splitter below {args.root} ({time.time() - t0:.0f} s)")
    if args.no_check:
        return
    errors = check(own, pr, gs, geom, PA.assembly(args.root), mount_deviation(pm, geom, geom_m))
    if errors:
        print("checks: FAILED - " + "; ".join(errors))
        sys.exit(1)
    print("checks: passed")


if __name__ == "__main__":
    main()
