"""Generate the 2 centre shaft supports of the dual motor setup: 2 ball bearings on the centre driveshaft.

Own parts, derived from the speedrun centre shaft support (repository prototyping.rc.speedrun, verified in the car):
the same bearing seat (bearing 10 x 15 x 4 in an O-ring), upright, bar and split sleeve, generated with its script
scripts/cad/generate_shaft_support.py (copy, unchanged) and the parameters
cad/dual_motor/shaft_support/shaft_support_dual_motor_parameters.json (one entry per support in "supports").

* Layout B of the study scripts/dual_motor/study_second_shaft_bearing.py (owner, 2026-12-16): support 1 stands behind
  the motors (Hobbywing QuicRun 3652SL G2, 52 mm long), the ESCs (Hobbywing QuicRun WP 10BL120 G2, crosswise, 39.8 mm
  along the car) follow toward End A, support 2 stands between the ESCs and the servo mount, 4.5 mm beyond mid-span
  of the shaft. With the spur gear 64T the motor axes lie up to 1.06 mm nearer to the shaft (pinions 45T): the
  upright of support 1 stands beside the chamfer of the motor ends (bearing y = 120.0; pinions 47T: x = 29.52). In
  front of the ESCs there is no space for a bearing (servo mount, servo, steering).
* Each support: bar below the shaft, fixed with 2 countersunk screws M3x10 from below through 2 holes of the chassis
  plate 8.0 mm in front of and behind the bearing (H46 and H47, H48 and H49; the speedrun script places the bearing in
  the middle between the holes). The blind holes lie below the trough of the bearing path.
* Upright symmetric (owner, 2026-12-16): both side faces run straight down to the chassis plate. The speedrun support
  has a step on the left side below the ring (left face flush with the bar, parameter housing_x_low) for the battery
  tray of the speedrun car; in the dual motor setup the space beside the uprights is free, so the ring stands on its
  full width. support_solid below replaces the function of the speedrun script (otherwise the same steps).
* Critical speed of the shaft with 2 bearings: beam model of the speedrun script, extended to several springs.

Checks: no overlap of the supports, the bearings and the sleeves with the parts of the assembly and with the bodies of
the electronics layout; clearances to the motors, the ESCs, the servo mount, the cup joints, the top brace and the
shaft; wall of the ring, thread of the screws, material between the blind holes and the trough; critical speed for the
support stiffnesses of the parameters.

Usage (from the root directory of the repository, after generate_dual_motor.py and generate_battery_trays_dual_motor.py):
    python scripts/dual_motor/generate_shaft_support_dual_motor.py [--root <folder>] [--no-check]

Outputs (below cad/dual_motor or the root folder given with --root; paths.py):
* shaft_support/shaft_support_dual_motor_1.step / .stl, _2.step / .stl: supports in the coordinates of the chassis plate
* shaft_support/shaft_support_dual_motor_sleeve_half.step / .stl: one half of the split sleeve (axis along y from y = 0)

Requires the packages cadquery and numpy.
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
import generate_shaft_support as SS  # noqa: E402
from generate_bulkhead_lower import load_params  # noqa: E402
import paths as PA  # noqa: E402

PLATE_THICKNESS = 3.0          # carbon chassis plate of the dual motor setup: the screws M3x10 reach 7.0 into the support
SERIES_STIFFNESS = 85.0        # N/mm: support in series with its O-ring seat (speedrun support, estimate of the speedrun repository)
MOTOR_KV, VOLTAGE = 4000.0, 11.1   # motors 3652SL G2 4000KV on 3S, nominal voltage (spec_brushless_combo.yaml): the centre
                                   # driveshaft turns with the spur gear, KV x voltage x pinion / spur (no load)
OWN = ("centre shaft support", "bearing of the centre shaft support", "split sleeve of the centre shaft support")
TOUCHING = {("split sleeve of the centre shaft support", "centre driveshaft"),
            ("split sleeve of the centre shaft support", "bearing of the centre shaft support"),
            ("bearing of the centre shaft support", "centre shaft support")}

def _layout(p):
    """Layout of the speedrun script (holes, shaft axis, bar) with the bearing at bearing_y (the upright and the bore
    follow yc). Without the ear of the speedrun battery tray, which the speedrun layout reads for a relief of its
    upright: the battery trays of the dual motor setup are carbon plates on the outer parts, far from the supports."""
    with open(SS.PLATE_GEOM, encoding="utf-8") as f:
        h = {q["id"]: (q["x"], q["y"]) for q in json.load(f)["holes"]}
    hs = [h[k] for k in p["mount_holes"]]
    dp = load_params(SS.D.PARAMS)
    lay = SS.D.layout(dp, load_params(SS.D.LOWER))
    bl, br, bh, be = p["bar"]
    return dict(hs=hs, yc=p.get("bearing_y", (hs[0][1] + hs[1][1]) / 2), za=lay["z"], pins=lay["pins"],
                shaft_d=dp["shaft_d"], pin=(dp["pin_d"], dp["pin_length"]), z0=SS.PLATE_T, zb=SS.PLATE_T + bh,
                bx=(bl, br), by=(hs[0][1] - be, hs[1][1] + be))


SS.layout = _layout


def support_solid(p):
    """Support (chassis plate coordinates): generate_shaft_support.support_solid with a symmetric upright (both side
    faces straight down to the chassis plate, no step on the left side); bar, chamfers, bore, groove, trough and blind
    holes as in the speedrun script."""
    g = SS.layout(p)
    hl, hr = p["housing"]
    y0, y1 = g["yc"] - hl / 2, g["yc"] + hl / 2
    s = SS.box(g["bx"][0], g["bx"][1], g["by"][0], g["by"][1], g["z0"], g["zb"])       # bar on the chassis plate
    prof = (cq.Workplane("XZ").moveTo(-hr, g["z0"]).lineTo(hr, g["z0"]).lineTo(hr, g["za"])
            .threePointArc((0.0, g["za"] + hr), (-hr, g["za"])).close())
    up = prof.extrude(hl).val().translate(cq.Vector(0.0, y1, 0.0))            # the XZ plane extrudes toward -y
    s = s.fuse(up).clean()
    ch, ang = p["edge_chamfer"]                                               # chamfers before the bore is cut
    keep = [SS.box(-200, 200, -200, 600, SS.PLATE_T - 0.05, SS.PLATE_T + 0.05)]   # bottom face (contact face): sharp
    s, support_solid.edges = SS.ET.treat(s.clean(), ch, None, keep, ang)
    _, od, _ = p["bearing"]
    rb = od / 2 + p["bore_clearance"]
    gd, gw = p["groove"]
    s = s.cut(SS.cyl_y(rb, y0 - 1, y1 + 1, 0.0, g["za"]))                     # bore, groove of the O-ring, chamfers
    s = s.cut(SS.cyl_y(gd / 2, g["yc"] - gw / 2, g["yc"] + gw / 2, 0.0, g["za"]))
    c = p["bore_chamfer"]
    for ye, sgn in ((y0, 1.0), (y1, -1.0)):
        s = s.cut(cq.Solid.makeCone(rb + c + 0.01, rb - 0.01, c + 0.02, cq.Vector(0.0, ye - sgn * 0.01, g["za"]),
                                    cq.Vector(0.0, sgn, 0.0)))
    ic, il = p["insertion_clearance"]                                         # trough: path of the bearing
    for ya, yb in ((y0 - il, y0), (y1, y1 + il)):
        s = s.cut(SS.cyl_y(rb + ic, ya, yb, 0.0, g["za"]))
    d, depth = p["screw_hole"]                                                # blind holes from below
    for hx, hy in g["hs"]:
        s = s.cut(SS.cyl_z(d / 2, g["z0"] - 1, g["z0"] + depth, hx, hy))
    return s.clean()


SS.support_solid = support_solid


def setup(plate_geom=None):
    """Parameters; the speedrun script reads the holes from the chassis plate."""
    SS.PLATE_GEOM = plate_geom or PA.plate_geom()
    return load_params(PA.SUPPORT_PARAMS)


def supports(p):
    """Parameters of each support: list of (name, parameters with bearing_y and mount_holes)."""
    return [(s["name"], dict(p, bearing_y=s["bearing_y"], mount_holes=s["mount_holes"])) for s in p["supports"]]


def car_parts(plate_geom=None):
    """Supports, bearings and split sleeves in chassis plate coordinates: list of (name, kind, solid); the names end
    with the name of the support ("centre shaft support 1", ...)."""
    p = setup(plate_geom)
    return [(f"{n} {name}", k, s) for name, q in supports(p) for n, k, s in SS.car_parts_in_plate(q)]


def base_name(name):
    """Name without the name of the support ("centre shaft support 1" -> ("centre shaft support", "1"))."""
    for n in OWN:
        if name.startswith(n + " "):
            return n, name[len(n) + 1:]
    return name, None


def touching(a, b):
    """True for the parts that touch by design (sleeve on the shaft and in its bearing, bearing in its support)."""
    (na, sa), (nb, sb) = base_name(a), base_name(b)
    if sa is not None and sb is not None and sa != sb:
        return False
    return (na, nb) in TOUCHING or (nb, na) in TOUCHING


def critical_speed(p, g, bearings, n=336):
    """First bending critical speed in rpm of the shaft on its 2 pins with springs (y, k in N/mm) at the bearings: the
    beam model of generate_shaft_support.critical_speed (Euler-Bernoulli beam elements, consistent mass matrix, solid
    rod, rotating mass at each bearing) with several springs. 336 elements of 0.5 mm: the bearings lie on nodes (the
    speedrun script uses 80 elements and the nearest node, up to 1 mm from the bearing)."""
    e, rho = p["shaft_material"]
    d = g["shaft_d"]
    y0, y1 = g["pins"]
    span = y1 - y0
    ei = e * math.pi * d ** 4 / 64
    mu = rho * 1e-9 * math.pi * d ** 2 / 4
    le = span / n
    nd = 2 * (n + 1)
    K, M = np.zeros((nd, nd)), np.zeros((nd, nd))
    ke = ei / le ** 3 * np.array([[12, 6 * le, -12, 6 * le], [6 * le, 4 * le ** 2, -6 * le, 2 * le ** 2],
                                  [-12, -6 * le, 12, -6 * le], [6 * le, 2 * le ** 2, -6 * le, 4 * le ** 2]])
    me = mu * le / 420 * np.array([[156, 22 * le, 54, -13 * le], [22 * le, 4 * le ** 2, 13 * le, -3 * le ** 2],
                                   [54, 13 * le, 156, -22 * le], [-13 * le, -3 * le ** 2, -22 * le, 4 * le ** 2]])
    for i in range(n):
        idx = slice(2 * i, 2 * i + 4)
        K[idx, idx] += ke
        M[idx, idx] += me
    for y, k in bearings:
        nb = round((y - y0) / le)
        M[2 * nb, 2 * nb] += p["rotating_mass"] * 1e-6
        K[2 * nb, 2 * nb] += k
    free = list(range(1, 2 * n)) + [2 * n + 1]                                # the pins hold the displacement
    w2 = np.linalg.eigvals(np.linalg.solve(M[np.ix_(free, free)], K[np.ix_(free, free)])).real
    return math.sqrt(min(v for v in w2 if v > 0)) * 60 / (2 * math.pi)


def check(own, p, assembly, plate_geom):
    """Overlaps, clearances, wall, thread and critical speed; returns the list of errors."""
    from generate_dual_motor import MOTOR_NAME, PINION_TEETH, SPUR_TEETH, read_assembly
    import generate_dual_motor_electronics as E
    from generate_top_brace_dual_motor import NAME as TOP_BRACE
    t0 = time.time()
    base = [(n, s) for n, s in ((nm.replace("_", " ").rsplit(" ", 1)[0], s) for nm, s, _ in read_assembly(assembly))
            if not n.startswith(OWN)]
    elec = [(n, s) for n, k, s, _ in E.electronics(plate_geom)]
    print(f"read {len(base)} parts of the assembly and {len(elec)} bodies of the electronics layout ({time.time() - t0:.0f} s)")
    errors, worst = [], 0.0
    for name, kind, s in own:
        a = s.BoundingBox()
        for bn, b in base + elec + [(n, q) for n, _, q in own if n != name]:
            if touching(name, bn):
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
    _, od, _ = p["bearing"]
    ring = p["housing"][1] - (od / 2 + p["bore_clearance"])
    thread = p["screw"][1] - PLATE_THICKNESS
    print(f"  wall of the ring {ring:.2f} mm; thread M3 in the supports {thread:.1f} mm")
    if ring < SS.MIN_RING or thread < SS.MIN_THREAD:
        errors.append("wall of the ring or thread too short")
    sups = {base_name(n)[1]: s for n, k, s in own if base_name(n)[0] == "centre shaft support"}
    hd, depth = p["screw_hole"]
    rt = od / 2 + p["bore_clearance"] + p["insertion_clearance"][0]
    il, hl = p["insertion_clearance"][1], p["housing"][0]
    bearings = []
    for name, q in supports(p):
        g = SS.layout(q)
        sup = sups[name]
        bearings.append(g["yc"])
        bb = sup.BoundingBox()
        print(f"support {name}: bearing at y = {g['yc']:.2f} mm ({(g['yc'] - g['pins'][0]) / (g['pins'][1] - g['pins'][0]):.2f} "
              f"of the span from the rear pin), z = {g['za']:.2f} mm; holes {' and '.join(q['mount_holes'])}; "
              f"y = {bb.ymin:.2f} to {bb.ymax:.2f} mm")
        for other in (f"{MOTOR_NAME} left", f"{MOTOR_NAME} right", "ESC left", "ESC right",
                      "running gear servo mount fixed post", "cup joint End B", "cup joint End A", TOP_BRACE,
                      "centre driveshaft"):
            d = sup.distance(by[other])
            print(f"  clearance centre shaft support {name} / {other}: {d:.2f} mm")
            if d < SS.MIN_GAP:
                errors.append(f"clearance of support {name} to {other} {d:.2f} mm")
        # blind holes below the trough of the bearing path: material between the end of the hole and the trough
        troughs = ((g["yc"] - hl / 2 - il, g["yc"] - hl / 2), (g["yc"] + hl / 2, g["yc"] + hl / 2 + il))
        for (hx, hy), hole in zip(g["hs"], q["mount_holes"]):
            under = any(ya < hy + hd / 2 and hy - hd / 2 < yb for ya, yb in troughs)
            xe = max(0.0, abs(hx) - hd / 2)                                  # edge of the hole nearest to the shaft axis
            top = g["za"] - math.sqrt(rt ** 2 - xe ** 2) if under and xe < rt else g["zb"]
            rest = top - (g["z0"] + depth)
            print(f"  {hole} (x = {hx:.2f}, y = {hy:.2f} mm, {hy - g['yc']:+.2f} mm from the bearing): blind hole "
                  f"{hd:g} x {depth:g}, {rest:.2f} mm of material to {'the trough' if under else 'the top face of the bar'}")
            if rest < SS.MIN_WALL:
                errors.append(f"material above the hole {hole} {rest:.2f} mm")
        vol = sup.Volume() / 1000
        print(f"  support {name}: valid {sup.isValid()}, {vol:.2f} cm3, PA12 {vol * SS.PA12:.1f} g")
    g = SS.layout(supports(p)[0][1])                                         # pins and shaft (the same for both)
    top = MOTOR_KV * VOLTAGE * PINION_TEETH / SPUR_TEETH
    print(f"critical speed of the centre driveshaft, bearings at y = {', '.join(f'{y:.2f}' for y in bearings)} mm "
          f"(shaft speed {top:,.0f} rpm at {VOLTAGE:g} V: {MOTOR_KV:.0f}KV, pinions {PINION_TEETH}T on {SPUR_TEETH}T, no load):")
    for k in [SERIES_STIFFNESS] + list(p["support_stiffness"]):
        n2 = critical_speed(p, g, [(y, k) for y in bearings])
        n1 = critical_speed(p, g, [(bearings[0], k)])
        print(f"  {k:g} N/mm per bearing: {n2:,.0f} rpm ({n2 / top:.2f} x the shaft speed at {VOLTAGE:g} V; with support 1 "
              f"only {n1:,.0f} rpm)")
        if k == SERIES_STIFFNESS and n2 < 1.2 * top:
            errors.append(f"critical speed {n2:,.0f} rpm less than 1.2 x the shaft speed at {VOLTAGE:g} V")
    return errors


def main():
    parser = argparse.ArgumentParser(description="Centre shaft supports of the dual motor setup: parts and checks.")
    parser.add_argument("--root", default=PA.ROOT, help="root folder of the part folders (default: %(default)s)")
    parser.add_argument("--no-check", action="store_true", help="skip the checks")
    args = parser.parse_args()
    t0 = time.time()
    plate_geom = PA.plate_geom(args.root)
    p = setup(plate_geom)
    own = car_parts(plate_geom)
    g = SS.layout(supports(p)[0][1])
    files = [(f"{PA.SUPPORT}_{base_name(n)[1]}", s) for n, k, s in own if base_name(n)[0] == "centre shaft support"]
    files.append((PA.SUPPORT + "_sleeve_half", SS.sleeve_half(p, g["shaft_d"])))
    for rel, s in files:
        cq.exporters.export(s, PA.out(args.root, rel + ".step"))
        cq.exporters.export(s, PA.out(args.root, rel + ".stl"), tolerance=0.01, angularTolerance=0.1)
    print(f"wrote {', '.join(r for r, _ in files)} (.step, .stl) below {args.root} ({time.time() - t0:.0f} s)")
    if args.no_check:
        return
    errors = check(own, p, PA.assembly(args.root), plate_geom)
    if errors:
        print("checks: FAILED - " + "; ".join(errors))
        sys.exit(1)
    print("checks: passed")


if __name__ == "__main__":
    main()
