"""Generate the 2 battery trays of the dual motor setup: flat carbon plates for a shorty LiPo hardcase (2S or 3S) on
edge on the outer parts of the chassis plate, with 2 crosswise battery straps each (owner, 2026-12-20).

Own part; parameters: cad/dual_motor/battery_tray/battery_tray_dual_motor_parameters.json.

* Tray plate: carbon 2.0 mm (owner), on 4 spacers above the chassis plate, so that the straps pass under it. Left
  tray on the holes H38 to H41 of the chassis plate, right tray on the holes H42 to H45. The right tray is the left
  tray turned over (mirror image; no countersinks): one DXF file, 2 pieces.
* The battery (up to 96 x 47 x 25 mm) stands on its narrow side on the plate, outside the motor and the ESC of its
  side. 2 straps 20 mm run crosswise: under the plate, up in a notch of the plate edge on each side of the battery,
  closed over the battery. The notches are open toward the side: the plate does not limit the thickness of the strap.
* Each tray is fixed with 4 countersunk screws M3x16 from below through the chassis plate (3.0 mm), a spacer and the
  tray plate into threaded standoffs on the plate. The standoffs are the end stops of the battery along the car.

Checks: the holes of the trays are holes of the chassis plate (right tray: mirrored), the trays lie inside the outline
of the chassis plate, no overlap of the trays, the batteries, the straps, the spacers, the standoffs and the screws
with the parts of the assembly, clearances to the servo mount, the servo, the steering and the motors, the clearance to
the front tyre turned over the steering range (TYRE, STEER; right side, the left side is the mirror image), the gap
under the plate for the strap, the length of the strap, the thread of the screws in the standoffs and the play of the
battery between the standoffs.

Usage (from the root directory of the repository, after generate_dual_motor.py):
    python scripts/dual_motor/generate_battery_trays_dual_motor.py [--root <folder>] [--no-check]

Outputs (below cad/dual_motor or the root folder given with --root; paths.py):
* battery_tray/battery_tray_dual_motor_left.step / .stl and battery_tray/battery_tray_dual_motor_right.step / .stl:
  the plates in chassis plate coordinates
* battery_tray/battery_tray_dual_motor.dxf: outline and holes of the plate for CNC manufacturing, in the frame of the
  plate (left tray seen from above; the right tray is the same plate turned over)
* battery_tray/battery_tray_dual_motor_geometry.json: geometry data of the left tray (format of the chassis plates)

Requires the packages cadquery, ezdxf, matplotlib and numpy.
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
from generate_bulkhead_lower import box, cyl_z, load_params  # noqa: E402
from generate_solid import plate_solid  # noqa: E402
import paths as PA  # noqa: E402

PLATE_GEOM = PA.plate_geom()   # geometry data of the chassis plate (holes); set by params()
PLATE_TOP = 2.0                # top face of the chassis plate
DENSITY = {"carbon": 1.6, "aluminium": 2.7}
EDGE_MIN = 1.0                 # smallest distance of a tray to the edge of the chassis plate
CLEARANCE_MIN = 0.5            # smallest clearance of the trays, batteries and straps to the other parts
TYRE = (64.0, 30.0)            # front tyre: diameter, width (as the tyre check of the speedrun front splitter)
HUB_TO_CENTRE = 6.35           # wheel centre plane inside the outer face of the hex hub (as the speedrun renders)
STEER = 45.0                   # steering angle checked both ways (degrees; as the speedrun front splitter check)
TYRE_MIN = 3.0                 # smallest clearance to the front tyre
STEERING = ("servo", "steering", "bellcrank", "bridge")          # parts of the steering (names in the assembly)
STRAP_GAP_MIN = 0.5            # smallest free height under the plate beside the strap
STRAP_OVERLAP_MIN = 30.0       # shortest overlap of the hook-and-loop closure of a strap
THREAD_MIN = 4.5               # shortest thread M3 used by a screw (1.5 x diameter)
STOP_PLAY = (0.2, 1.5)         # distance of the standoffs to the ends of the battery: smallest, largest


def params(plate_geom=None):
    """Parameters of the left tray; the hole positions are read from the given geometry data of the chassis plate."""
    global PLATE_GEOM
    PLATE_GEOM = plate_geom or PA.plate_geom()
    return load_params(PA.TRAY_PARAMS)


def holes(p):
    with open(PLATE_GEOM, encoding="utf-8") as f:
        h = {q["id"]: (q["x"], q["y"]) for q in json.load(f)["holes"]}
    return [h[k] for k in p["mount_holes"]]


def layout(p):
    """Main coordinates of the left tray: battery, plate, straps, heights."""
    L, W, H, _ = p["battery"]
    hs = holes(p)
    y_r = (hs[0][1] + hs[1][1]) / 2                                          # holes toward End B (H38, H39)
    y_f = (hs[2][1] + hs[3][1]) / 2                                          # holes toward End A (H40, H41)
    ym = (y_r + y_f) / 2
    x_in = p["battery_x_inner"]
    x_out = x_in - W
    mx, my = p["plate_margin"]
    sw, s_len, st, sd = p["strap"]
    zp = PLATE_TOP + p["gap"]                                                # bottom face of the tray plate
    return dict(L=L, W=W, H=H, hs=hs, y_r=y_r, y_f=y_f, ym=ym, x_in=x_in, x_out=x_out, xa=x_out - mx, xb=x_in + mx,
                ty0=y_r - my, ty1=y_f + my, ys=(ym - sd / 2, ym + sd / 2), sw=sw, s_len=s_len, st=st, z0=PLATE_TOP,
                zp=zp, zf=zp + p["plate_t"])


def outline(p):
    """Outline of the left tray plate (lines and arcs, counterclockwise): rectangle with 2 notches in each long edge."""
    g = layout(p)
    nl, nd, nr, nm = p["notch"]
    cr = p["corner_radius"]
    xa, xb, na, nb = g["xa"], g["xb"], g["x_out"] + nd, g["x_in"] - nd
    V = [(xa, g["ty0"], cr), (xb, g["ty0"], cr)]
    for y in g["ys"]:                                                        # inner edge, from End B to End A
        V += [(xb, y - nl / 2, nm), (nb, y - nl / 2, nr), (nb, y + nl / 2, nr), (xb, y + nl / 2, nm)]
    V += [(xb, g["ty1"], cr), (xa, g["ty1"], cr)]
    for y in reversed(g["ys"]):                                              # outer edge, from End A to End B
        V += [(xa, y + nl / 2, nm), (na, y + nl / 2, nr), (na, y - nl / 2, nr), (xa, y - nl / 2, nm)]
    return FS.filleted_polygon([v[:2] for v in V], [v[2] for v in V])


def geometry(p):
    """Geometry data of the left tray plate (format of the chassis plates: outline of lines and arcs, holes)."""
    g = layout(p)
    return {"basis": (f"Battery tray of the dual motor setup, left tray seen from above: carbon {p['plate_t']:g} mm on "
                      f"spacers {p['gap']:g} mm above the chassis plate (z = {g['zp']:g} to {g['zf']:g} in the car), no "
                      "countersinks. The right tray is the same plate turned over."),
            "units": "mm", "thickness": p["plate_t"], "hole_d": p["hole_d"], "csk_d": 0.0, "csk_angle": 90.0,
            "csk_side": "bottom", "outline": outline(p), "cutouts": {},
            "holes": [{"id": hid, "x": round(x, 3), "y": round(y, 3)} for hid, (x, y) in zip(p["mount_holes"], g["hs"])]}


def tray_solid(p):
    return plate_solid(geometry(p)).val().translate(cq.Vector(0, 0, layout(p)["zp"]))


def battery_solid(p):
    g = layout(p)
    b = box(g["x_out"], g["x_in"], g["ym"] - g["L"] / 2, g["ym"] + g["L"] / 2, g["zf"], g["zf"] + g["H"])
    return cq.Workplane().add(b).edges("|Z").fillet(p["battery"][3]).val()


def straps_solid(p):
    """The 2 straps as closed bands: over the battery, down beside it through the notches, under the tray plate."""
    g = layout(p)
    t, zt = g["st"], g["zf"] + g["H"]
    out = []
    for y in g["ys"]:
        y0, y1 = y - g["sw"] / 2, y + g["sw"] / 2
        band = box(g["x_out"] - t, g["x_in"] + t, y0, y1, zt, zt + t)                       # over the battery
        band = band.fuse(box(g["x_in"], g["x_in"] + t, y0, y1, g["zp"] - t, zt + 0.01))       # inner side
        band = band.fuse(box(g["x_out"] - t, g["x_out"], y0, y1, g["zp"] - t, zt + 0.01))     # outer side
        band = band.fuse(box(g["x_out"] - t, g["x_in"] + t, y0, y1, g["zp"] - t, g["zp"]))    # under the tray plate
        out.append(band.clean())
    return cq.Compound.makeCompound(out)


def hardware(p, chassis_t):
    """Stock parts of the left tray: spacers, standoffs and screws (one compound each)."""
    g = layout(p)
    sd, sb = p["spacer"]
    od, ln, core = p["standoff"]
    length, d, head_d = p["screw"]
    zb, k = PLATE_TOP - chassis_t, (head_d - d) / 2          # bottom face of the chassis plate, height of the head
    spacers, standoffs, screws = [], [], []
    for x, y in g["hs"]:
        spacers.append(cyl_z(sd / 2, g["z0"], g["zp"], x, y).cut(cyl_z(sb / 2, g["z0"] - 1, g["zp"] + 1, x, y)))
        post = cyl_z(od / 2, g["zf"], g["zf"] + ln, x, y).cut(cyl_z(core / 2, g["zf"] - 1, g["zf"] + ln + 1, x, y))
        standoffs.append(post)
        s = cq.Solid.makeCone(head_d / 2, d / 2, k, cq.Vector(x, y, zb), cq.Vector(0, 0, 1))
        screws.append(s.fuse(cyl_z(d / 2, zb + k - 0.1, zb + length, x, y)).cut(post).clean())   # thread: in the post
    return [cq.Compound.makeCompound(q) for q in (spacers, standoffs, screws)]


def chassis_thickness():
    with open(PLATE_GEOM, encoding="utf-8") as f:
        return json.load(f)["thickness"]


def car_parts(plate_geom=None):
    """Trays, batteries, straps and stock parts of both sides in chassis plate coordinates: list of (name, kind,
    solid)."""
    p = params(plate_geom)
    spacers, standoffs, screws = hardware(p, chassis_thickness())
    left = [("battery tray left", "tray", tray_solid(p)), ("battery left", "battery", battery_solid(p)),
            ("battery straps left", "strap", straps_solid(p)),
            ("spacers of the battery tray left", "spacer", spacers),
            ("standoffs of the battery tray left", "standoff", standoffs),
            ("screws of the battery tray left", "screw", screws)]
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
    """Smallest distance of the bottom face of a tray to the outline of the chassis plate (plan view); negative:
    outside."""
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


def check_fit(p, by):
    """Strap under the plate, length of the strap, thread of the screws, play of the battery between the standoffs."""
    g = layout(p)
    errors = []
    free = p["gap"] - g["st"]
    print(f"  strap under the tray plate: gap {p['gap']:.1f} mm, strap up to {g['st']:.1f} mm thick, {free:.1f} mm free")
    if free < STRAP_GAP_MIN:
        errors.append(f"{free:.1f} mm free under the plate beside the strap")
    loop = 2 * (g["W"] + g["st"]) + 2 * (g["H"] + p["plate_t"] + g["st"])    # middle line of the band
    over = g["s_len"] - loop
    print(f"  strap {g['sw']:g} x {g['s_len']:g} mm: loop around battery and plate {loop:.0f} mm (strap {g['st']:g} mm "
          f"thick), overlap of the closure {over:.0f} mm")
    if over < STRAP_OVERLAP_MIN:
        errors.append(f"overlap of the strap {over:.0f} mm")
    stack = chassis_thickness() + p["gap"] + p["plate_t"]
    thread = p["screw"][0] - stack
    print(f"  screws M3x{p['screw'][0]:g}: chassis plate, spacer and tray plate {stack:.1f} mm, {thread:.1f} mm of "
          f"thread in the standoff ({p['standoff'][1]:g} mm long)")
    if thread < THREAD_MIN or thread > p["standoff"][1]:
        errors.append(f"thread of the screws in the standoffs {thread:.1f} mm")
    play = by["standoffs of the battery tray right"].distance(by["battery right"])
    print(f"  standoffs (end stops) to the ends of the battery: {play:.2f} mm")
    if not STOP_PLAY[0] <= play <= STOP_PLAY[1]:
        errors.append(f"standoffs {play:.2f} mm from the battery")
    return errors


def check(own, p, geom, assembly):
    """Overlap with the parts of the assembly, clearances; returns the list of errors."""
    from generate_dual_motor import read_assembly
    t0 = time.time()
    base = [(nm.replace("_", " ").rsplit(" ", 1)[0], s) for nm, s, _ in read_assembly(assembly)]
    print(f"read {len(base)} parts of the assembly ({time.time() - t0:.0f} s)")
    errors = check_holes(p, geom)
    alu = 0.0
    for name, kind, s in own:
        if kind == "tray":
            d = edge_distance(s, geom)
            vol = s.Volume() / 1000
            print(f"  {name}: valid {s.isValid()}, {vol:.2f} cm3, carbon {vol * DENSITY['carbon']:.1f} g, distance to "
                  f"the edge of the chassis plate {d:.2f} mm")
            if not s.isValid() or d < EDGE_MIN:
                errors.append(f"{name}: not valid or {d:.2f} mm to the edge of the chassis plate")
        elif kind in ("spacer", "standoff") and name.endswith("left"):
            alu += s.Volume() / 1000 * DENSITY["aluminium"]
    print(f"  spacers and standoffs of one tray: aluminium {alu:.1f} g")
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
    for a, b in (("battery tray right", "running gear servo mount floating post"),
                 ("battery straps right", "running gear servo mount floating post"),
                 ("battery tray right", "running gear servo"), ("battery straps right", "running gear servo"),
                 ("battery right", "running gear servo mount top plate"),
                 ("battery straps right", "running gear servo mount top plate"),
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
    errors += check_fit(p, by)
    g = layout(p)
    print(f"  battery: x = +-{-g['x_in']:.2f} to +-{-g['x_out']:.2f} mm, y = {g['ym'] - g['L'] / 2:.2f} to "
          f"{g['ym'] + g['L'] / 2:.2f} mm, top {g['zf'] + g['H']:.2f} mm above z = 0; tray x = +-{-g['xb']:.2f} to "
          f"+-{-g['xa']:.2f} mm, y = {g['ty0']:.2f} to {g['ty1']:.2f} mm, z = {g['zp']:.2f} to {g['zf']:.2f} mm")
    return errors


def write(p, own, root):
    """STEP and STL of both trays in the position in the car; DXF and geometry data of the plate."""
    for name, kind, s in own:
        if kind == "tray":
            stem = PA.out(root, f"{PA.TRAY}_{name.rsplit(' ', 1)[1]}")
            cq.exporters.export(s, stem + ".step")
            cq.exporters.export(s, stem + ".stl", tolerance=0.01, angularTolerance=0.1)
    data = geometry(p)
    doc, origin, size = FS.dxf_for_order(data)
    data["dxf_frame"] = {"origin_in_chassis_plate_coordinates": [round(origin[0], 4), round(origin[1], 4)],
                         "size": [round(size[0], 3), round(size[1], 3)],
                         "note": "The DXF file is in the frame of the plate: chassis plate coordinates of the left tray "
                                 "minus this origin (lower left corner of the outline at 0, 0)."}
    with open(PA.out(root, PA.TRAY + "_geometry.json"), "w", encoding="utf-8") as f:
        json.dump(data, f, indent=1)
        f.write("\n")
    doc.saveas(PA.out(root, PA.TRAY + ".dxf"))
    return size


def main():
    parser = argparse.ArgumentParser(description="Battery trays of the dual motor setup: parts and checks.")
    parser.add_argument("--root", default=PA.ROOT, help="root folder of the part folders (default: %(default)s)")
    parser.add_argument("--no-check", action="store_true", help="skip the checks")
    args = parser.parse_args()
    t0 = time.time()
    p = params(PA.plate_geom(args.root))
    own = car_parts(PA.plate_geom(args.root))
    size = write(p, own, args.root)
    print(f"wrote {PA.TRAY}_left and _right (.step, .stl), {PA.TRAY}.dxf ({size[0]:.2f} x {size[1]:.2f} mm) and "
          f"_geometry.json below {args.root} ({time.time() - t0:.0f} s)")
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
