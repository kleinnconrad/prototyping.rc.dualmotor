"""Generate the 2 battery trays of the dual motor setup: flat carbon plates for a shorty LiPo hardcase (2S or 3S) on
edge on the outer parts of the chassis plate, with 2 battery straps each that cross each other (owner, 2026-12-20).

Own part; parameters: cad/dual_motor/battery_tray/battery_tray_dual_motor_parameters.json.

* Tray plate: carbon 2.0 mm (owner), on stacks of washers above the chassis plate (owner), so that the straps pass under
  it. Left tray on the holes H38 to H41 of the chassis plate, right tray on the holes H42 to H45. The right tray is the
  left tray turned over (mirror image; no countersinks): one DXF file, 2 pieces.
* The battery (up to 96 x 47 x 25 mm) stands on its narrow side on the plate, outside the motor and the ESC of its
  side. 2 straps cross on the battery and under the plate (owner: one strap vertical and one strap horizontal in the
  top view). The crosswise strap runs across the car at the middle of the battery: under the plate and up in a notch
  of the plate edge on each side of the battery. The lengthwise strap runs along the car on the centre line of the
  battery: under the plate and up through a slot of the plate at each end of the battery; it holds the battery along
  the car. The lengthwise strap lies on the battery and on the plate, the crosswise strap outside it.
* Each tray is fixed with 4 countersunk screws M3x16 from below through the chassis plate (3.0 mm), the washers and
  the tray plate, tightened with hex nuts M3 on the tray plate (owner).

Checks: the holes of the trays are holes of the chassis plate (right tray: mirrored), the trays lie inside the outline
of the chassis plate, no overlap of the trays, the batteries, the straps, the washers, the nuts and the screws with the
parts of the assembly, clearances to the servo mount, the servo, the steering and the motors, the clearance to the
front tyre turned over the steering range (TYRE, STEER; right side, the left side is the mirror image), the gap under
the plate for the 2 straps, the length of each strap, the length of the screws, the material between the slots and the
holes and the clearances of the washers and the nuts to the lengthwise strap and the battery.

Usage (from the root directory of the repository, after generate_dual_motor.py):
    python scripts/dual_motor/generate_battery_trays_dual_motor.py [--root <folder>] [--no-check]

Outputs (below cad/dual_motor or the root folder given with --root; paths.py):
* battery_tray/battery_tray_dual_motor_left.step / .stl and battery_tray/battery_tray_dual_motor_right.step / .stl:
  the plates in chassis plate coordinates
* battery_tray/battery_tray_dual_motor.dxf: outline, slots and holes of the plate for CNC manufacturing, in the frame of
  the plate (left tray seen from above; the right tray is the same plate turned over)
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
STRAP_GAP_MIN = 0.5            # smallest free height under the plate below the 2 straps where they cross
STRAP_OVERLAP_MIN = 30.0       # shortest overlap of the hook-and-loop closure of a strap
WEB_MIN = 2.0                  # least material between a slot and a hole
PART_MIN = 0.3                 # smallest clearance of the washers and the nuts to the lengthwise strap and the battery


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
    gap = p["washers"][2] * p["washers"][3]                                  # height of a stack of washers
    zp = PLATE_TOP + gap                                                     # bottom face of the tray plate
    return dict(L=L, W=W, H=H, hs=hs, y_r=y_r, y_f=y_f, ym=ym, xm=(x_in + x_out) / 2, x_in=x_in, x_out=x_out,
                xa=x_out - mx, xb=x_in + mx, ty0=y_r - my, ty1=y_f + my, by0=ym - L / 2, by1=ym + L / 2, gap=gap,
                z0=PLATE_TOP, zp=zp, zf=zp + p["plate_t"])


def outline(p):
    """Outline of the left tray plate (lines and arcs, counterclockwise): rectangle with a notch in each long edge for
    the crosswise strap."""
    g = layout(p)
    nl, nd, nr, nm = p["notch"]
    cr = p["corner_radius"]
    xa, xb, na, nb, y = g["xa"], g["xb"], g["x_out"] + nd, g["x_in"] - nd, g["ym"]
    V = [(xa, g["ty0"], cr), (xb, g["ty0"], cr),
         (xb, y - nl / 2, nm), (nb, y - nl / 2, nr), (nb, y + nl / 2, nr), (xb, y + nl / 2, nm),    # inner edge
         (xb, g["ty1"], cr), (xa, g["ty1"], cr),
         (xa, y + nl / 2, nm), (na, y + nl / 2, nr), (na, y - nl / 2, nr), (xa, y - nl / 2, nm)]    # outer edge
    return FS.filleted_polygon([v[:2] for v in V], [v[2] for v in V])


def slot_ranges(p):
    """The 2 slots of the lengthwise strap (toward End B, toward End A): (x0, x1, y0, y1) each."""
    g = layout(p)
    sl, sw, su, _ = p["slot"]
    x0, x1 = g["xm"] - sl / 2, g["xm"] + sl / 2
    return [(x0, x1, g["by0"] + su - sw, g["by0"] + su), (x0, x1, g["by1"] - su, g["by1"] - su + sw)]


def slots(p):
    """Contours of the slots (lines and arcs): dict name -> primitives."""
    r = p["slot"][3]
    return {f"W{k + 1}": FS.filleted_polygon([(x0, y0), (x1, y0), (x1, y1), (x0, y1)], [r] * 4)
            for k, (x0, x1, y0, y1) in enumerate(slot_ranges(p))}


def geometry(p):
    """Geometry data of the left tray plate (format of the chassis plates: outline of lines and arcs, holes)."""
    g = layout(p)
    return {"basis": (f"Battery tray of the dual motor setup, left tray seen from above: carbon {p['plate_t']:g} mm on "
                      f"washers {g['gap']:g} mm above the chassis plate (z = {g['zp']:g} to {g['zf']:g} in the car), no "
                      "countersinks. Notches of the long edges: crosswise strap; slots W1 and W2: lengthwise strap. The "
                      "right tray is the same plate turned over."),
            "units": "mm", "thickness": p["plate_t"], "hole_d": p["hole_d"], "csk_d": 0.0, "csk_angle": 90.0,
            "csk_side": "bottom", "outline": outline(p), "cutouts": slots(p),
            "holes": [{"id": hid, "x": round(x, 3), "y": round(y, 3)} for hid, (x, y) in zip(p["mount_holes"], g["hs"])]}


def tray_solid(p):
    return plate_solid(geometry(p)).val().translate(cq.Vector(0, 0, layout(p)["zp"]))


def battery_solid(p):
    g = layout(p)
    b = box(g["x_out"], g["x_in"], g["ym"] - g["L"] / 2, g["ym"] + g["L"] / 2, g["zf"], g["zf"] + g["H"])
    return cq.Workplane().add(b).edges("|Z").fillet(p["battery"][3]).val()


def strap_solids(p):
    """The 2 straps as closed bands that cross on the battery and under the tray plate: (lengthwise strap, crosswise
    strap). Lengthwise strap: on the battery, down at its ends through the slots, on the bottom face of the plate.
    Crosswise strap: outside the lengthwise strap, down beside the battery through the notches."""
    g = layout(p)
    wc, _, tc = p["strap_cross"]
    wl, _, tl = p["strap_long"]
    zt = g["zf"] + g["H"]
    x0, x1 = g["xm"] - wl / 2, g["xm"] + wl / 2
    y0, y1 = g["by0"] - tl, g["by1"] + tl
    long_ = box(x0, x1, y0, y1, zt, zt + tl)                                               # on the battery
    long_ = long_.fuse(box(x0, x1, y0, g["by0"], g["zp"] - tl, zt + 0.01))                 # end toward End B
    long_ = long_.fuse(box(x0, x1, g["by1"], y1, g["zp"] - tl, zt + 0.01))                 # end toward End A
    long_ = long_.fuse(box(x0, x1, y0, y1, g["zp"] - tl, g["zp"]))                         # under the tray plate
    y0, y1 = g["ym"] - wc / 2, g["ym"] + wc / 2
    zb, zc = g["zp"] - tl - tc, zt + tl                                                    # below / on the other strap
    cross = box(g["x_out"] - tc, g["x_in"] + tc, y0, y1, zc, zc + tc)                      # over the battery
    cross = cross.fuse(box(g["x_in"], g["x_in"] + tc, y0, y1, zb, zc + 0.01))              # inner side
    cross = cross.fuse(box(g["x_out"] - tc, g["x_out"], y0, y1, zb, zc + 0.01))            # outer side
    cross = cross.fuse(box(g["x_out"] - tc, g["x_in"] + tc, y0, y1, zb, zb + tc))          # under the tray plate
    return long_.clean(), cross.clean()


def hardware(p, chassis_t):
    """Stock parts of the left tray: stacks of washers, hex nuts and screws (one compound each)."""
    g = layout(p)
    wd, wb = p["washers"][:2]
    af, nh, core = p["nut"]
    length, d, head_d = p["screw"]
    zb, k = PLATE_TOP - chassis_t, (head_d - d) / 2          # bottom face of the chassis plate, height of the head
    washers, nuts, screws = [], [], []
    for x, y in g["hs"]:
        washers.append(cyl_z(wd / 2, g["z0"], g["zp"], x, y).cut(cyl_z(wb / 2, g["z0"] - 1, g["zp"] + 1, x, y)))
        nut = FS.hex_z(af, g["zf"], g["zf"] + nh, x, y).cut(cyl_z(core / 2, g["zf"] - 1, g["zf"] + nh + 1, x, y))
        nuts.append(nut)
        s = cq.Solid.makeCone(head_d / 2, d / 2, k, cq.Vector(x, y, zb), cq.Vector(0, 0, 1))
        screws.append(s.fuse(cyl_z(d / 2, zb + k - 0.1, zb + length, x, y)).cut(nut).clean())    # thread: in the nut
    return [cq.Compound.makeCompound(q) for q in (washers, nuts, screws)]


def chassis_thickness():
    with open(PLATE_GEOM, encoding="utf-8") as f:
        return json.load(f)["thickness"]


def car_parts(plate_geom=None):
    """Trays, batteries, straps and stock parts of both sides in chassis plate coordinates: list of (name, kind,
    solid)."""
    p = params(plate_geom)
    washers, nuts, screws = hardware(p, chassis_thickness())
    strap_long, strap_cross = strap_solids(p)
    left = [("battery tray left", "tray", tray_solid(p)), ("battery left", "battery", battery_solid(p)),
            ("lengthwise battery strap left", "strap", strap_long),
            ("crosswise battery strap left", "strap", strap_cross),
            ("washers of the battery tray left", "washer", washers),
            ("nuts of the battery tray left", "nut", nuts),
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


def strap_loops(p, tc=None, tl=None):
    """Lengths of the loops of the crosswise and the lengthwise strap (middle line of each band) for the given
    thicknesses (default: the parameters)."""
    g = layout(p)
    tc = p["strap_cross"][2] if tc is None else tc
    tl = p["strap_long"][2] if tl is None else tl
    long_ = 2 * (g["L"] + tl) + 2 * (g["H"] + p["plate_t"] + tl)
    cross = 2 * (g["W"] + tc) + 2 * (g["H"] + p["plate_t"] + 2 * tl + tc)     # outside the lengthwise strap
    return cross, long_


def check_fit(p, by):
    """Straps under the plate, length of the straps, length of the screws, slots, washers and nuts."""
    g = layout(p)
    errors = []
    tc, tl = p["strap_cross"][2], p["strap_long"][2]
    free = g["gap"] - tc - tl
    print(f"  straps under the tray plate: {p['washers'][3]} washers {p['washers'][2]:g} mm, gap {g['gap']:.1f} mm, "
          f"2 straps {tl:g} + {tc:g} mm where they cross, {free:.1f} mm free")
    if free < STRAP_GAP_MIN:
        errors.append(f"{free:.1f} mm free under the plate below the straps")
    for name, q, loop in zip(("crosswise", "lengthwise"), (p["strap_cross"], p["strap_long"]), strap_loops(p)):
        over = q[1] - loop
        print(f"  {name} strap {q[0]:g} x {q[1]:g} mm: loop {loop:.0f} mm (strap {q[2]:g} mm thick), overlap of the "
              f"closure {over:.0f} mm")
        if over < STRAP_OVERLAP_MIN:
            errors.append(f"overlap of the {name} strap {over:.0f} mm")
    stack = chassis_thickness() + g["gap"] + p["plate_t"] + p["nut"][1]
    beyond = p["screw"][0] - stack
    print(f"  screws M3x{p['screw'][0]:g}: chassis plate, washers, tray plate and nut {stack:.1f} mm, the screw ends "
          f"{beyond:.1f} mm above the nut")
    if beyond < 0:
        errors.append(f"screws {-beyond:.1f} mm short")
    web = min(min(abs(y0 - hy), abs(y1 - hy)) for _, _, y0, y1 in slot_ranges(p) for _, hy in g["hs"]) - p["hole_d"] / 2
    print(f"  material between the slots and the holes: {web:.2f} mm")
    if web < WEB_MIN:
        errors.append(f"{web:.2f} mm of material between a slot and a hole")
    for a, b in (("washers of the battery tray right", "lengthwise battery strap right"),
                 ("nuts of the battery tray right", "lengthwise battery strap right"),
                 ("nuts of the battery tray right", "battery right")):
        d = by[a].distance(by[b])
        print(f"  clearance {a} / {b}: {d:.2f} mm")
        if d < PART_MIN:
            errors.append(f"clearance {a} / {b} {d:.2f} mm")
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
        elif kind == "washer" and name.endswith("left"):
            alu += s.Volume() / 1000 * DENSITY["aluminium"]
    print(f"  washers of one tray: aluminium {alu:.1f} g")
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
                 ("lengthwise battery strap right", "running gear servo mount floating post"),
                 ("crosswise battery strap right", "running gear servo mount floating post"),
                 ("battery tray right", "running gear servo"), ("lengthwise battery strap right", "running gear servo"),
                 ("crosswise battery strap right", "running gear servo"),
                 ("battery right", "running gear servo mount top plate"),
                 ("lengthwise battery strap right", "running gear servo mount top plate"),
                 ("crosswise battery strap right", "running gear servo mount top plate"),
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
