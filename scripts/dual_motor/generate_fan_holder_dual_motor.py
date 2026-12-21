"""Generate the fan holder of the dual motor setup: carbon plate 2.0 mm on the top brace for a 30 mm fan over each motor.

Own part (owner, 2026-12-20). Parameters: cad/dual_motor/fan_holder/fan_holder_dual_motor_parameters.json.

* Plate: flat carbon plate across the car above both motors, symmetric to the centre line. A square part carries the
  2 fans (one over each motor, in the middle of the length of the motors); a tongue toward End B reaches the holes B07
  and B08 of the top brace.
* Mount: 3 screws M3 on the top brace of the dual motor setup (generate_top_brace_dual_motor.py): holes B07 and B08
  (free in the dual motor setup) and the new hole B16 on the centre line of the bar. The screws come from the top and
  are secured with hex nuts from below, under the top brace (owner, 2026-12-21). A hex nut on each screw between the
  plate and the top brace carries the plate (spacer): the motors reach above the bottom face of a plate that lies on
  the top brace.
* Fans: 30 mm, housing 31.2 x 31.2 x 10.5 mm (owner, 2026-12-21), 4 bores 23.0 mm apart (owner), on the plate above a
  round opening; 4 screws M3 from above through the housing and the plate, hex nuts below the plate (owner: the screws
  are secured with hex nuts).
* The heads of the screws of the cap of the motor mount (B10, B11) and the hole B09 (set screw of the bearing) stay
  free in the plan view.

Checks: no overlap of the plate, the fans and the screws and nuts with the parts of the assembly and the bodies of the
electronics layout; clearances to the motors (pinions 47T and speed pinions 52T), the motor mount with its cap, the
centre driveshaft and the centre shaft support; material around the holes and between the openings and the holes; the
holes of the mount are holes of the top brace; length of the screws.

Usage (from the root directory of the repository, after generate_dual_motor.py and generate_battery_trays_dual_motor.py):
    python scripts/dual_motor/generate_fan_holder_dual_motor.py [--root <folder>] [--no-check]

Outputs (below cad/dual_motor or the root folder given with --root; paths.py):
* fan_holder/fan_holder_dual_motor.step / .stl: plate in the position in the car (chassis plate coordinates)
* fan_holder/fan_holder_dual_motor.dxf (2D milling, own frame) and _geometry.json

Requires the packages cadquery, ezdxf, matplotlib and numpy.
"""
import argparse
import json
import math
import os
import sys
import time

import numpy as np
import cadquery as cq

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.abspath("scripts/cad"))
import generate_front_splitter as FS  # noqa: E402
from generate_bulkhead_lower import box, cyl_z, load_params  # noqa: E402
from generate_drawing import contour_points  # noqa: E402
from generate_solid import plate_solid  # noqa: E402
from generate_top_brace_speedrun import filleted_polygon  # noqa: E402
import generate_top_brace_dual_motor as TBD  # noqa: E402
import paths as PA  # noqa: E402

DENSITY = 1.6                  # carbon, g/cm3
EDGE_MIN = 2.0                 # material around a hole and between an opening and a hole
MOTOR_MIN = 1.0                # clearance of the plate and of the nuts and screws of the fans to the motors
CLEARANCE_MIN = 0.5            # clearance to the other parts
ACCESS_MIN = 0.3               # plan view: plate to the heads of the screws and to the holes that stay accessible
PLATE, FANS = "fan holder plate", ("fan left", "fan right")
SPACERS, NUTS, SCREWS = "spacer nuts of the fan holder", "nuts of the fan holder", "screws of the fan holder"
FAN_NUTS, FAN_SCREWS = "nuts of the fans", "screws of the fans"
# pairs that touch by design (contact faces) or pass through a hole of the other part (screws in the top brace)
TOUCHING = {(SPACERS, TBD.NAME), (NUTS, TBD.NAME), (SCREWS, TBD.NAME), (PLATE, SPACERS), (PLATE, SCREWS), (PLATE, FAN_NUTS),
            (PLATE, FANS[0]), (PLATE, FANS[1]), (FAN_SCREWS, FANS[0]), (FAN_SCREWS, FANS[1])}


def params():
    return load_params(PA.FAN_HOLDER_PARAMS)


def layout(p):
    """Positions: holes of the mount on the top brace, centres and holes of the fans, extent of the plate, heights."""
    brace = TBD.holes_in_car()
    hs = [brace[k] for k in p["mount_holes"]]
    fx, fy = p["fan_position"]
    size, ft, pitch, _ = p["fan"]
    half = size / 2 + p["plate_margin"]
    rear = [h for h in hs if h[1] < fy - half]                   # holes behind the square part: on the tongue
    zb0, zb1 = TBD.z_range()
    z0 = zb1 + p["nut"][1]                                       # the plate stands on the nuts on the top brace
    centres = [(-fx, fy), (fx, fy)]                              # left fan, right fan
    fan_holes = [(cx + sx * pitch / 2, cy + sy * pitch / 2) for cx, cy in centres for sy in (-1, 1) for sx in (-1, 1)]
    return dict(hs=hs, centres=centres, fan_holes=fan_holes, half=half, xm=fx + half, y0=fy - half, y1=fy + half,
                xt=max(abs(h[0]) for h in rear) + p["mount_edge"], yr=min(h[1] for h in rear) - p["mount_edge"],
                corner=half - pitch / 2, zb0=zb0, zb1=zb1, z0=z0, z1=z0 + p["plate_t"], zf=z0 + p["plate_t"] + ft)


def outline(p):
    """Outline (lines and arcs, counterclockwise): square part with the tongue toward End B."""
    g = layout(p)
    xt, yr, xm, y0, y1 = g["xt"], g["yr"], g["xm"], g["y0"], g["y1"]
    pts = [(-xt, yr), (xt, yr), (xt, y0), (xm, y0), (xm, y1), (-xm, y1), (-xm, y0), (-xt, y0)]
    e, f, c = p["mount_edge"], p["fillet"], g["corner"]
    return filleted_polygon(pts, [e, e, f, c, c, c, c, f])


def circle(cx, cy, r):
    """Circle as 2 arcs (clockwise, as a cutout of the geometry data)."""
    def arc(a0):
        pts = [(cx + r * math.cos(a0 - k * math.pi / 2), cy + r * math.sin(a0 - k * math.pi / 2)) for k in range(3)]
        return {"type": "arc", "start": [round(v, 6) for v in pts[0]], "mid": [round(v, 6) for v in pts[1]],
                "end": [round(v, 6) for v in pts[2]], "center": [round(cx, 6), round(cy, 6)], "r": r}
    return [arc(0.0), arc(math.pi)]


def geometry(p):
    """Geometry data of the plate (format of the chassis plates, chassis plate coordinates): outline, openings, holes.
    Holes of the mount: names of the holes of the top brace; holes of the fans: F1 to F4 (left fan), F5 to F8 (right
    fan)."""
    g = layout(p)
    holes = [{"id": hid, "x": round(x, 3), "y": round(y, 3)} for hid, (x, y) in zip(p["mount_holes"], g["hs"])]
    holes += [{"id": f"F{k + 1}", "x": round(x, 3), "y": round(y, 3)} for k, (x, y) in enumerate(g["fan_holes"])]
    cut = {f"opening_{side}": circle(cx, cy, p["opening_d"] / 2) for side, (cx, cy) in zip(("left", "right"), g["centres"])}
    return {"basis": (f"Fan holder of the dual motor setup, seen from above: carbon {p['plate_t']:g} mm on hex nuts "
                      f"{p['nut'][1]:g} mm above the top brace (z = {g['z0']:g} to {g['z1']:g} in the car), no "
                      f"countersinks. Holes {', '.join(p['mount_holes'])}: screws M3 of the mount on the holes of the "
                      f"same name of the top brace of the dual motor setup. Holes F1 to F8: screws M3 of the 2 fans "
                      f"(30 mm, bores {p['fan'][2]:g} mm apart). Openings: air flow of the fans."),
            "units": "mm", "thickness": p["plate_t"], "hole_d": p["hole_d"], "csk_d": 0.0, "csk_angle": 90.0,
            "csk_side": "none", "outline": outline(p), "cutouts": cut, "holes": holes}


def plate_in_car(p):
    return plate_solid(geometry(p)).val().translate(cq.Vector(0, 0, layout(p)["z0"]))


def fan_solid(p, cx, cy, z0):
    """Fan (simple body): square housing with the 4 bores and the bore of the rotor, hub on 4 struts."""
    size, ft, pitch, r = p["fan"]
    bore, hub = p["fan_rotor"]
    s = cq.Workplane("XY").rect(size, size).extrude(ft).edges("|Z").fillet(r).val().translate(cq.Vector(cx, cy, z0))
    s = s.cut(cyl_z(bore / 2, z0 - 1, z0 + ft + 1, cx, cy))
    for sx in (-1, 1):
        for sy in (-1, 1):
            s = s.cut(cyl_z(p["hole_d"] / 2, z0 - 1, z0 + ft + 1, cx + sx * pitch / 2, cy + sy * pitch / 2))
    s = s.fuse(cyl_z(hub / 2, z0 + 0.5, z0 + ft - 0.5, cx, cy))
    reach = bore / 2 + 0.5
    for strut in (box(cx - reach, cx + reach, cy - 1.0, cy + 1.0, z0 + 0.5, z0 + 2.0),
                  box(cx - 1.0, cx + 1.0, cy - reach, cy + reach, z0 + 0.5, z0 + 2.0)):
        s = s.fuse(strut)
    return s.clean()


def hardware(p):
    """Stock parts: nuts between the top brace and the plate (spacers), nuts below the top brace, screws of the mount
    (from the top), nuts and screws of the fans (one compound each)."""
    g = layout(p)
    af, nh, core = p["nut"]

    def nut(z, x, y):
        return FS.hex_z(af, z, z + nh, x, y).cut(cyl_z(core / 2, z - 1, z + nh + 1, x, y))
    length, d, hd, hk = p["mount_screw"]
    spacers, nuts, screws = [], [], []
    for x, y in g["hs"]:
        spacer, lower = nut(g["zb1"], x, y), nut(g["zb0"] - nh, x, y)        # on the top brace, below the top brace
        spacers.append(spacer)
        nuts.append(lower)
        s = cyl_z(hd / 2, g["z1"], g["z1"] + hk, x, y).fuse(cyl_z(d / 2, g["z1"] - length, g["z1"] + 0.1, x, y))
        screws.append(s.cut(spacer).cut(lower).clean())                      # thread: in the nuts
    length, d, hd, hk = p["fan_screw"]
    fan_nuts, fan_screws = [], []
    for x, y in g["fan_holes"]:
        n = nut(g["z0"] - nh, x, y)
        fan_nuts.append(n)
        s = cyl_z(hd / 2, g["zf"], g["zf"] + hk, x, y).fuse(cyl_z(d / 2, g["zf"] - length, g["zf"] + 0.1, x, y))
        fan_screws.append(s.cut(n).clean())
    return [cq.Compound.makeCompound(q) for q in (spacers, nuts, screws, fan_nuts, fan_screws)]


def car_parts():
    """Plate, fans and stock parts in chassis plate coordinates: list of (name, kind, solid)."""
    p = params()
    g = layout(p)
    spacers, nuts, screws, fan_nuts, fan_screws = hardware(p)
    fans = [(n, "fan", fan_solid(p, cx, cy, g["z1"])) for n, (cx, cy) in zip(FANS, g["centres"])]
    return [(PLATE, "fan_holder", plate_in_car(p))] + fans + [
        (SPACERS, "fan_holder_screws", spacers), (NUTS, "fan_holder_screws", nuts),
        (SCREWS, "fan_holder_screws", screws), (FAN_NUTS, "fan_holder_screws", fan_nuts),
        (FAN_SCREWS, "fan_holder_screws", fan_screws)]


def inside(q, prims):
    from matplotlib.path import Path
    return bool(Path(contour_points(prims, 400)).contains_point(q))


def check_plate(p, geom):
    """Plan view: holes of the mount on the top brace, material around the holes, access to the screws of the cap."""
    g = layout(p)
    errors = []
    brace = TBD.holes_in_car()
    r = p["hole_d"] / 2
    missing = [k for k in p["mount_holes"] if k not in brace]
    print("holes of the mount: " + ", ".join(f"{k} ({brace[k][0]:.2f}, {brace[k][1]:.2f})" for k in p["mount_holes"]
                                             if k in brace) + " of the top brace of the dual motor setup")
    if missing:
        errors.append(f"holes {', '.join(missing)} are not holes of the top brace")
    edge = {h["id"]: TBD.plan_distance(np.array([h["x"], h["y"]]), geom["outline"]) - r for h in geom["holes"]}
    web = min(math.hypot(x - cx, y - cy) for cx, cy in g["centres"] for x, y in g["fan_holes"]) - p["opening_d"] / 2 - r
    rim = min(TBD.plan_distance(np.array(c), geom["outline"]) for c in g["centres"]) - p["opening_d"] / 2
    low = min(edge, key=edge.get)
    print(f"material around the holes: smallest {edge[low]:.2f} mm to the outline ({low}); between an opening "
          f"(diameter {p['opening_d']:g} mm) and the holes of its fan {web:.2f} mm; between an opening and the outline "
          f"{rim:.2f} mm (required {EDGE_MIN:g} mm)")
    if min(edge[low], web, rim) < EDGE_MIN - 0.01:               # arcs of the outline: polygons
        errors.append(f"material around a hole or an opening below {EDGE_MIN:g} mm")
    acc = p["access"]
    for hid, rad, what in [(k, acc["head_d"] / 2, "head of the screw in") for k in acc["heads"]] + \
                          [(k, r, "hole") for k in acc["holes"]]:
        q = np.array(brace[hid])
        d = TBD.plan_distance(q, geom["outline"]) - rad
        free = not inside(q, geom["outline"])
        print(f"  plan view: plate to the {what} {hid} of the top brace {d if free else -d:.2f} mm (required "
              f"{ACCESS_MIN:g} mm)")
        if not free or d < ACCESS_MIN:
            errors.append(f"{what} {hid} is covered by the plate")
    return errors


def check_screws(p):
    """Length of the screws against the stack they pass through."""
    g = layout(p)
    nh = p["nut"][1]
    stack_m = (g["zb1"] - g["zb0"]) + nh + p["plate_t"] + nh
    stack_f = p["fan"][1] + p["plate_t"] + nh
    over_m, over_f = p["mount_screw"][0] - stack_m, p["fan_screw"][0] - stack_f
    print(f"screws M3x{p['mount_screw'][0]:g} of the mount (from the top): plate {p['plate_t']:g}, nut {nh:g}, top brace "
          f"{g['zb1'] - g['zb0']:g}, nut {nh:g}: the screw ends {over_m:.1f} mm below the nut; screws M3x{p['fan_screw'][0]:g} "
          f"of the fans: housing {p['fan'][1]:g}, plate {p['plate_t']:g}, nut {nh:g}: the screw ends {over_f:.1f} mm "
          f"below the nut")
    return [] if min(over_m, over_f) >= 0 else ["a screw is too short"]


def check(own, p, geom, assembly, plate_geom):
    """Overlaps, clearances, material and screws; returns the list of errors."""
    import generate_dual_motor as G
    import generate_dual_motor_electronics as E
    import generate_speed_pinion_dual_motor as SP
    t0 = time.time()
    names = {n for n, _, _ in own}
    base = [(n, s) for n, s in ((nm.replace("_", " ").rsplit(" ", 1)[0], s) for nm, s, _ in G.read_assembly(assembly))
            if n not in names]
    elec = [(n, s) for n, k, s, _ in E.electronics(plate_geom)]
    print(f"read {len(base)} parts of the assembly and {len(elec)} bodies of the electronics layout ({time.time() - t0:.0f} s)")
    errors, worst = [], 0.0
    for name, kind, s in own:
        a = s.BoundingBox()
        for bn, b in base + elec + [(n, q) for n, _, q in own if n > name]:
            bb = b.BoundingBox()
            if a.xmin > bb.xmax or bb.xmin > a.xmax or a.ymin > bb.ymax or bb.ymin > a.ymax or a.zmin > bb.zmax \
                    or bb.zmin > a.zmax:
                continue
            v = s.intersect(b).Volume()
            if v > 1e-3:
                print(f"  interference {name} / {bn}: {v:.3f} mm3")
            worst = max(worst, v)
    print(f"interference check of the {len(own)} parts of the fan holder with the {len(base)} parts of the assembly and "
          f"the {len(elec)} bodies of the electronics layout: largest {worst:.4f} mm3")
    if worst > 1e-3:
        errors.append(f"interference {worst:.3f} mm3")
    by = dict(base + elec)
    mine = {n: s for n, _, s in own}
    if TBD.NAME not in by:
        errors.append(f"the assembly has no {TBD.NAME}")
        return errors
    # clearances: motors with the pinions of the assembly and with the speed pinions (motor axes further out)
    drv = load_params(G.PARAMS)
    lay = G.layout(drv, load_params(G.LOWER))
    _, axis_sp = SP.placement(lay, SP.params())
    axis = (G.SPUR_TEETH + G.PINION_TEETH) / 2 * G.INCH / drv["spur_dp"] + G.BACKLASH
    motors = {side: by[f"{G.MOTOR_NAME} {side}"] for side in ("left", "right")}
    for label, dx in ((f"pinions {G.PINION_TEETH}T, motor axes x = +-{axis:.2f}", 0.0),
                      (f"speed pinions {SP.params()['teeth']}T, motor axes x = +-{axis_sp:.2f}", axis_sp - axis)):
        cans = [motors["left"].translate(cq.Vector(-dx, 0, 0)), motors["right"].translate(cq.Vector(dx, 0, 0))]
        d = {n: min(mine[n].distance(c) for c in cans) for n in (PLATE, FAN_NUTS, FAN_SCREWS, SCREWS, NUTS)}
        print(f"  clearance to the motors ({label}): plate {d[PLATE]:.2f} mm, nuts of the fans {d[FAN_NUTS]:.2f} mm, "
              f"screws of the fans {d[FAN_SCREWS]:.2f} mm (required {MOTOR_MIN:g} mm), screws of the mount "
              f"{d[SCREWS]:.2f} mm, nuts below the top brace {d[NUTS]:.2f} mm")
        if min(d[PLATE], d[FAN_NUTS], d[FAN_SCREWS]) < MOTOR_MIN or min(d[SCREWS], d[NUTS]) < CLEARANCE_MIN:
            errors.append(f"clearance to the motors ({label})")
    fx, fy = p["fan_position"]
    print(f"  fans: centres x = +-{fx:g}, y = {fy:g} mm; motor axes x = +-{axis:.2f} ({G.PINION_TEETH}T) and "
          f"+-{axis_sp:.2f} mm (speed pinions), middle of the motors y = {lay['mount'][1] + G.MOTOR_L / 2:.2f} mm")
    # clearances to the other parts: the nearest parts of each own part, without the parts it touches
    rows = []
    for name, kind, s in own:
        a = s.BoundingBox()
        for bn, b in base + elec:
            if (name, bn) in TOUCHING or bn.startswith(G.MOTOR_NAME):
                continue
            bb = b.BoundingBox()
            if a.xmin > bb.xmax + 4 or bb.xmin > a.xmax + 4 or a.ymin > bb.ymax + 4 or bb.ymin > a.ymax + 4 \
                    or a.zmin > bb.zmax + 4 or bb.zmin > a.zmax + 4:
                continue
            rows.append((s.distance(b), name, bn))
    for d, name, bn in sorted(rows)[:10]:
        print(f"  clearance {name} / {bn}: {d:.2f} mm")
        if d < CLEARANCE_MIN:
            errors.append(f"clearance {name} / {bn} {d:.2f} mm")
    errors += check_plate(p, geom) + check_screws(p)
    g = layout(p)
    plate = mine[PLATE]
    bb = plate.BoundingBox()
    top = max(s.BoundingBox().zmax for _, _, s in own)
    vol = plate.Volume() / 1000
    print(f"plate: valid {plate.isValid()}, {bb.xlen:.2f} x {bb.ylen:.2f} x {p['plate_t']:g} mm, z = {g['z0']:.2f} to "
          f"{g['z1']:.2f} mm (top brace {g['zb0']:.2f} to {g['zb1']:.2f} mm), {vol:.2f} cm3, carbon {vol * DENSITY:.1f} g; "
          f"fans z = {g['z1']:.2f} to {g['zf']:.2f} mm, heads of their screws to z = {top:.2f} mm; screws of the mount "
          f"down to z = {mine[SCREWS].BoundingBox().zmin:.2f} mm")
    if not plate.isValid():
        errors.append("solid not valid")
    return errors


def write(p, own, root):
    """STEP and STL of the plate in the position in the car; DXF (own frame) and geometry data."""
    plate = [s for n, _, s in own if n == PLATE][0]
    stem = PA.out(root, PA.FAN_HOLDER)
    cq.exporters.export(plate, stem + ".step")
    cq.exporters.export(plate, stem + ".stl", tolerance=0.01, angularTolerance=0.1)
    data = geometry(p)
    doc, origin, size = FS.dxf_for_order(data)
    data["dxf_frame"] = {"origin_in_chassis_plate_coordinates": [round(origin[0], 4), round(origin[1], 4)],
                         "size": [round(size[0], 3), round(size[1], 3)],
                         "note": "The DXF file is in the frame of the plate: chassis plate coordinates minus this origin "
                                 "(lower left corner of the outline at 0, 0)."}
    with open(stem + "_geometry.json", "w", encoding="utf-8") as f:
        json.dump(data, f, indent=1)
        f.write("\n")
    doc.saveas(stem + ".dxf")
    return size


def main():
    parser = argparse.ArgumentParser(description="Fan holder of the dual motor setup: part files and checks.")
    parser.add_argument("--root", default=PA.ROOT, help="root folder of the part folders (default: %(default)s)")
    parser.add_argument("--no-check", action="store_true", help="skip the checks")
    args = parser.parse_args()
    t0 = time.time()
    p = params()
    own = car_parts()
    size = write(p, own, args.root)
    print(f"wrote {PA.FAN_HOLDER} (.step, .stl), .dxf ({size[0]:.2f} x {size[1]:.2f} mm) and _geometry.json below "
          f"{args.root} ({time.time() - t0:.0f} s)")
    if args.no_check:
        return
    errors = check(own, p, geometry(p), PA.assembly(args.root), PA.plate_geom(args.root))
    if errors:
        print("checks: FAILED - " + "; ".join(errors))
        sys.exit(1)
    print("checks: passed")


if __name__ == "__main__":
    main()
