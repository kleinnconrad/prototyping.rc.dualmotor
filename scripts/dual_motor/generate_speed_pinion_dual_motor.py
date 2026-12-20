"""Generate the speed pinion 52T 48DP of the dual motor setup: optional pinion for the motor shaft 3.175 mm.

Own part (owner, 2026-12-18): no 48DP pinion above 48T with a 1/8 inch bore is available. The speed pinion replaces the
pinions 47T (Robinson Racing RRP1347) on the spur gear 64T (Kimbrough KIM300) for runs above the top speed of the
pinions 47T. Parameters: cad/dual_motor/speed_pinion/speed_pinion_dual_motor_parameters.json.

* Teeth: full depth involute teeth (20 deg, addendum 1.0 m, dedendum 1.25 m, standard tooth thickness), 4.5 wide over
  the spur gear (4.0 wide) with 0.25 on each side. 52 teeth have no undercut (minimum 17 for 20 deg); the root circle
  lies outside the base circle, so the flanks are involutes from the root to the tip.
* Hub toward the motor, diameter 10.0, with a radial thread M3 for a grub screw ISO 4029 M3x3 on the flat of the motor
  shaft. The motor shaft ends 1.65 behind the spur gear, so a hub on the other side would not lie on the shaft. The hub
  reaches 1.5 into the long hole (13.0 wide) of the dual motor mount; the grub screw lies in front of the mount plate.
* Motor axes with the speed pinions: (64 + 52) / 2 x 25.4 / 48 + 0.15 = 30.84 from the pinion axis (long holes of the
  mount: 24.60 to 33.85).

Checks: gear data (tip thickness, contact ratio and root clearance with the spur gear 64T), grub screw (thread length
in the hub, position over the shaft, room for the hex key in front of the mount plate, wall to the teeth), overlap of
the 2 motors with speed pinions (motor axes 30.84) with the parts of the assembly and the bodies of the electronics
layout (without the spur gear: simplified tooth profile; without the motor wires) and the clearances. The speeds, the
speed of the centre driveshaft and its ratio to the critical speed with the centre shaft supports as built are printed
for information (no speeds in km/h: see spec_gearing.yaml): with the speed pinions the shaft reaches the critical
speed with fully charged packs.

Usage (from the root directory of the repository, after generate_dual_motor.py, generate_battery_trays_dual_motor.py
and generate_shaft_support_dual_motor.py):
    python scripts/dual_motor/generate_speed_pinion_dual_motor.py [--root <folder>] [--no-check]

Outputs (below cad/dual_motor or the root folder given with --root; paths.py):
* speed_pinion/speed_pinion_dual_motor.step / .stl: the pinion in its part coordinates (z = 0 outer face of the teeth,
  hub toward +z, grub screw along +x)
* speed_pinion/speed_pinion_dual_motor.dxf: tooth profile (outline of the teeth in the plane z = 0, for wire EDM)

Requires the package cadquery.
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
import generate_dual_motor as G  # noqa: E402
import generate_driveshaft as D  # noqa: E402
from generate_bulkhead_lower import load_params  # noqa: E402
import paths as PA  # noqa: E402

MIN_GAP = 0.3                  # mm: smallest clearance of the motors and the speed pinions to the other parts
MIN_CONTACT = 1.2              # smallest contact ratio
FLANK_POINTS = 12              # points of the spline of each flank


def params():
    return load_params(PA.SPEED_PINION_PARAMS)


def inv(a):
    return math.tan(a) - a


def gear_data(p):
    """Dimensions of the teeth and of the mesh with the spur gear (mm, radians)."""
    n, dp, alpha = p["teeth"], p["diametral_pitch"], math.radians(p["pressure_angle"])
    m = D.INCH / dp
    ha, hf = p["addendum_dedendum"]
    r = n * m / 2
    g = dict(n=n, m=m, alpha=alpha, r=r, ra=r + ha * m, rf=r - hf * m, rb=r * math.cos(alpha), psi=math.pi / (2 * n))
    g["half"] = lambda rho: g["psi"] + inv(alpha) - inv(math.acos(g["rb"] / rho))   # half tooth angle at the radius rho
    g["tip_s"] = 2 * g["ra"] * g["half"](g["ra"])                                     # tooth thickness at the tip
    ns = p["spur_teeth"]
    a0 = (n + ns) * m / 2
    a = a0 + p["backlash"]
    aw = math.acos(a0 * math.cos(alpha) / a)                                          # operating pressure angle
    r2 = ns * m / 2
    ra2, rf2, rb2 = r2 + ha * m, r2 - hf * m, r2 * math.cos(alpha)
    g.update(a0=a0, a=a, aw=aw, ra2=ra2, rf2=rf2,
             eps=(math.sqrt(g["ra"] ** 2 - g["rb"] ** 2) + math.sqrt(ra2 ** 2 - rb2 ** 2) - a * math.sin(aw))
             / (math.pi * m * math.cos(alpha)),
             tip_root=a - g["ra"] - rf2, tip_root2=a - ra2 - g["rf"])
    k = round(n * p["pressure_angle"] / 180 + 0.5)                                    # span measurement over k teeth
    g["span"] = (k, m * math.cos(alpha) * (math.pi * (k - 0.5) + n * inv(alpha)))
    return g


def profile_wire(p, phase=None):
    """Outline of the teeth in the plane z = 0: per tooth a flank (spline), the tip arc, the other flank and the root
    arc to the next tooth. A tooth gap lies on +x (phase pi / n)."""
    g = gear_data(p)
    n, rf, ra = g["n"], g["rf"], g["ra"]
    phase = math.pi / n if phase is None else phase
    rhos = [rf + (ra - rf) * (1 - math.cos(math.pi * i / (2 * (FLANK_POINTS - 1)))) for i in range(FLANK_POINTS)]

    def pt(rho, ang):
        return cq.Vector(rho * math.cos(ang), rho * math.sin(ang), 0.0)
    edges = []
    for i in range(n):
        c = phase + 2 * math.pi * i / n
        right = [pt(rho, c - g["half"](rho)) for rho in rhos]
        left = [pt(rho, c + g["half"](rho)) for rho in reversed(rhos)]
        edges.append(cq.Edge.makeSpline(right))
        edges.append(cq.Edge.makeThreePointArc(right[-1], pt(ra, c), left[0]))
        edges.append(cq.Edge.makeSpline(left))
        c2 = c + 2 * math.pi / n
        nxt = pt(rf, c2 - g["half"](rf))
        edges.append(cq.Edge.makeThreePointArc(left[-1], pt(rf, (c + c2) / 2), nxt))
    return cq.Wire.assembleEdges(edges)


def pinion_solid(p):
    """The speed pinion in its part coordinates; also returns the face of the tooth profile (for the DXF)."""
    face_w = p["face_width"]
    hd, hl = p["hub"]
    bore = p["bore"][0]
    thread, tap, _, _ = p["grub_screw"]
    face = cq.Face.makeFromWires(profile_wire(p))
    teeth = cq.Solid.extrudeLinear(face, cq.Vector(0, 0, face_w))
    hub = cq.Solid.makeCylinder(hd / 2, hl, cq.Vector(0, 0, face_w))
    body = teeth.fuse(hub)
    body = body.cut(cq.Solid.makeCylinder(bore / 2, face_w + hl + 2, cq.Vector(0, 0, -1)))
    body = body.cut(cq.Solid.makeCylinder(tap / 2, hd / 2 + 1, cq.Vector(0, 0, p["grub_screw_z"]), cq.Vector(1, 0, 0)))
    return body.clean(), face


def placement(lay, p):
    """Position of the outer face of the teeth along the car (y) and the motor axis distance."""
    spur_y0, spur_y1 = lay["spur"]
    y0 = spur_y0 - (p["face_width"] - (spur_y1 - spur_y0)) / 2
    return y0, gear_data(p)["a"]


def placed(solid, y0, xm, z):
    """Part coordinates to the chassis plate coordinates: axis z -> +y, outer face of the teeth at y0."""
    return solid.rotate(cq.Vector(0, 0, 0), cq.Vector(1, 0, 0), -90).translate(cq.Vector(xm, y0, z))


def shaft_speeds(p):
    """Speed of the centre driveshaft (no load) for the pinions 47T of the CAD model and the speed pinion 52T: the
    shaft turns with the spur gear, KV x voltage x pinion / spur."""
    kv, v_nom, v_full = p["drive"]
    return {(teeth, v): kv * v * teeth / p["spur_teeth"] for teeth in (G.PINION_TEETH, p["teeth"]) for v in (v_nom, v_full)}


def check(solid, p, root, plate_geom):
    import generate_dual_motor_electronics as E
    import generate_shaft_support_dual_motor as S
    errors = []
    g = gear_data(p)
    m = g["m"]
    print(f"gear data: {g['n']} teeth, 48DP (module {m:.4f}), {p['pressure_angle']:g} deg; pitch circle "
          f"{2 * g['r']:.3f}, tip circle {2 * g['ra']:.3f}, root circle {2 * g['rf']:.3f}, base circle {2 * g['rb']:.3f}")
    k, w = g["span"]
    print(f"  tooth thickness on the pitch circle {math.pi * m / 2:.3f}, at the tip {g['tip_s']:.3f}; span over {k} teeth "
          f"{w:.3f}")
    print(f"  mesh with the spur gear {p['spur_teeth']}T: centre distance {g['a0']:.3f} + {p['backlash']:.2f} = {g['a']:.3f}, "
          f"operating pressure angle {math.degrees(g['aw']):.2f} deg, contact ratio {g['eps']:.2f}, tip to root "
          f"{g['tip_root']:.2f} (pinion) and {g['tip_root2']:.2f} (spur gear)")
    if g["tip_s"] < 0.25 * m or g["eps"] < MIN_CONTACT or min(g["tip_root"], g["tip_root2"]) < 0.1:
        errors.append("gear data")
    # grub screw
    face_w = p["face_width"]
    hd, hl = p["hub"]
    bore = p["bore"][0]
    thread, tap, screw_l, key = p["grub_screw"]
    zs = p["grub_screw_z"]
    drv = load_params(D.PARAMS)
    lay = D.layout(drv, load_params(D.LOWER))
    y0, a = placement(lay, p)
    ys = y0 + zs
    shaft_end = lay["mount"][1] - G.MOTOR_SHAFT_LEN
    mount_face = lay["mount"][0]
    room = {"thread length in the hub": (hd - bore) / 2 - screw_l,
            "screw over the shaft": ys - thread / 2 - shaft_end,
            "hex key to the mount plate": mount_face - (ys + key / 2),
            "thread to the teeth": zs - thread / 2 - face_w,
            "hub beyond the thread": face_w + hl - (zs + thread / 2)}
    print(f"grub screw M{thread:g}x{screw_l:g}: axis {zs:.2f} from the outer face of the teeth (y = {ys:.2f}); thread "
          f"{(hd - bore) / 2:.2f} long in the hub (screw {screw_l:g}); " +
          ", ".join(f"{k} {v:.2f}" for k, v in room.items() if k != "thread length in the hub"))
    if room["thread length in the hub"] < 0.2 or room["screw over the shaft"] < 0.5 or room["hex key to the mount plate"] < 0.3 \
            or room["thread to the teeth"] < 0.05 or room["hub beyond the thread"] < 1.0:
        errors.append("grub screw")
    print(f"position in the car: teeth y = {y0:.2f} to {y0 + face_w:.2f} (spur gear {lay['spur'][0]:.2f} to "
          f"{lay['spur'][1]:.2f}), hub to y = {y0 + face_w + hl:.2f} (mount plate from y = {mount_face:.2f}, face of the "
          f"motor at y = {lay['mount'][1]:.2f}); motor axes x = +-{a:.2f} (long holes 24.60 to 33.85)")
    # variant of the assembly: both motors with speed pinions
    t0 = time.time()
    own = ("motor 3652SL", "motor shaft", "pinion")
    base = [(n, s) for n, s in ((nm.replace("_", " ").rsplit(" ", 1)[0], s)
                                for nm, s, _ in G.read_assembly(PA.path(root, PA.ASSEMBLY))) if not n.startswith(own)]
    elec = [(n, s) for n, k, s, _ in E.electronics(plate_geom) if not n.startswith("motor wire")]
    new = []
    z = lay["z"]
    for sx, side in ((1, "right"), (-1, "left")):
        can, shaft = [s for _, _, s in G.motor_parts(drv, lay, sx, a)[:2]]
        new += [(f"motor 3652SL {side}", can), (f"motor shaft {side}", shaft),
                (f"speed pinion {side}", placed(solid, y0, sx * a, z))]
    print(f"read {len(base)} parts of the assembly and {len(elec)} bodies of the electronics layout ({time.time() - t0:.0f} s)")
    touching = {("motor shaft", "speed pinion"), ("motor 3652SL", "motor shaft")}
    worst = 0.0
    for name, s in new:
        sa = s.BoundingBox()
        others = [(bn, b) for bn, b in base + elec if bn != "spur gear"] + [(bn, b) for bn, b in new if bn != name]
        for bn, b in others:
            side_a, side_b = name.rsplit(" ", 1), bn.rsplit(" ", 1)
            if side_a[1] == side_b[-1] and ((side_a[0], side_b[0]) in touching or (side_b[0], side_a[0]) in touching):
                continue
            bb = b.BoundingBox()
            if sa.xmin > bb.xmax or bb.xmin > sa.xmax or sa.ymin > bb.ymax or bb.ymin > sa.ymax or sa.zmin > bb.zmax \
                    or bb.zmin > sa.zmax:
                continue
            v = s.intersect(b).Volume()
            if v > 1e-3:
                print(f"  interference {name} / {bn}: {v:.3f} mm3")
            worst = max(worst, v)
    print(f"interference check of the 2 motors with speed pinions (motor axes x = +-{a:.2f}) with the {len(base)} parts "
          f"of the assembly and the {len(elec)} bodies of the electronics layout (without the spur gear): largest "
          f"{worst:.4f} mm3")
    if worst > 1e-3:
        errors.append(f"interference {worst:.3f} mm3")
    by = dict(base + elec + new)
    for a_, b_ in (("speed pinion left", "dual motor mount"), ("speed pinion left", "lower bulkhead End B"),
                   ("speed pinion left", "upper bulkhead End B"), ("speed pinion left", "spur gear"),
                   ("motor 3652SL left", "centre shaft support 1"), ("motor 3652SL left", G.TOP_BRACE),
                   ("motor 3652SL left", "fan holder plate"), ("motor 3652SL left", "nuts of the fans"),
                   ("motor 3652SL left", "cup joint End B"), ("motor 3652SL left", "XT60 left"),
                   ("motor 3652SL left", "battery tray left"), ("motor 3652SL left", "motor 3652SL right")):
        if a_ in by and b_ in by:
            d = by[a_].distance(by[b_])
            note = " (simplified tooth profile of the spur gear in the model)" if b_ == "spur gear" else ""
            print(f"  clearance {a_} / {b_}: {d:.2f} mm{note}")
            if d < MIN_GAP and b_ != "spur gear":
                errors.append(f"clearance {a_} / {b_} {d:.2f} mm")
    # speeds and the centre driveshaft (information)
    sp = shaft_speeds(p)
    sup = S.setup(plate_geom)
    gs = S.SS.layout(S.supports(sup)[0][1])
    bearings = [q["bearing_y"] for _, q in S.supports(sup)]
    crit = S.critical_speed(sup, gs, [(y, S.SERIES_STIFFNESS) for y in bearings])
    for teeth in (G.PINION_TEETH, p["teeth"]):
        txt = "; ".join(f"{v:g} V: {shaft:,.0f} rpm (critical speed {crit / shaft:.2f} x the shaft speed)"
                        for (t, v), shaft in sp.items() if t == teeth)
        print(f"centre driveshaft with the pinions {teeth}T on {p['spur_teeth']}T (no load): {txt}")
    need = 1.2 * sp[(p["teeth"], p["drive"][2])]
    k = S.SERIES_STIFFNESS
    while S.critical_speed(sup, gs, [(y, k) for y in bearings]) < need and k < 5000:
        k += 5.0
    print(f"  critical speed of the centre driveshaft with the supports as built (bearings at y = "
          f"{', '.join(f'{y:g}' for y in bearings)}, {S.SERIES_STIFFNESS:g} N/mm): {crit:,.0f} rpm; for 1.2 x the shaft speed "
          f"of the speed pinions at {p['drive'][2]:g} V the supports need approx. {k:.0f} N/mm each")
    return errors


def main():
    parser = argparse.ArgumentParser(description="Speed pinion 52T 48DP of the dual motor setup: part and checks.")
    parser.add_argument("--root", default=PA.ROOT, help="folder of the part files (default cad/dual_motor)")
    parser.add_argument("--no-check", action="store_true")
    args = parser.parse_args()
    t0 = time.time()
    p = params()
    solid, face = pinion_solid(p)
    vol = solid.Volume()
    bb = solid.BoundingBox()
    mat, rho = p["material"]
    print(f"speed pinion: valid {solid.isValid()}, {vol / 1000:.2f} cm3, {mat} {vol / 1000 * rho:.1f} g; "
          f"{bb.xmax - bb.xmin:.2f} x {bb.zmax - bb.zmin:.2f} mm")
    stem = PA.out(args.root, PA.SPEED_PINION)
    cq.exporters.export(cq.Workplane().add(solid), stem + ".step")
    cq.exporters.export(cq.Workplane().add(solid), stem + ".stl", tolerance=0.005, angularTolerance=0.05)
    cq.exporters.export(cq.Workplane("XY").add(face), stem + ".dxf")
    print(f"wrote {PA.SPEED_PINION} (.step, .stl, .dxf) below {args.root} ({time.time() - t0:.0f} s)")
    if args.no_check:
        return 0
    errors = check(solid, p, args.root, PA.plate_geom(args.root))
    print("checks:", "passed" if not errors else "failed (" + "; ".join(errors) + ")")
    return 1 if errors else 0


if __name__ == "__main__":
    sys.exit(main())
