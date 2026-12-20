"""Electronics layout of the dual motor setup: simple bodies for the checks, the wiring diagram and the renders.

Adds the electronics to the assembly of the dual motor setup (assembly/dual_motor_assembly.step):
* 2 ESCs (Hobbywing QuicRun WP 10BL120 G2, 52.8 x 39.8 x 38.2 mm with the fan shroud, manufacturer data;
  specs/electronics/brushless_combo), one behind each motor (Hobbywing QuicRun 3652SL G2, 52 mm long), crosswise;
  layout B of the study study_second_shaft_bearing.py: centre shaft support 1 between the motors and the ESCs,
  support 2 between the ESCs and the servo mount.
* 2 batteries shorty 3S Ruddog RP-0409 (owner, 2026-12-16; 96 x 46.5 x 25 mm, modelled with the largest size of
  the tray, 96 x 47 x 25 mm), on edge on the 2 battery trays (carbon plates) on the outer parts of
  the chassis plate (generate_battery_trays_dual_motor.py), outside the ESC and the motor of each side. Each battery
  feeds the ESC on its side (battery leads with an XT60 connector pair).
* Motor wires A, B, C from each ESC to its motor (sensorless motors: no sensor cables).
* Receiver (Konect RG4CHWP, 4 channels; size 36 x 24 x 14 mm assumed) on the top plate of the servo mount.
* Signal cables of both ESCs joined in a Y junction on the top brace, to channel 2 (throttle) of the receiver; servo
  cable to channel 1 (steering).

The wires are tubes along splines through the given points (simple bodies). The script checks the new parts for
interference with the parts of the assembly (each wire may touch the parts at its two ends) and draws the wiring
diagram docs/dual_motor_electronics.png (in the root directory of the repository, or in the folder given with --docs).

Usage (from the root directory of the repository, after generate_dual_motor.py and generate_battery_trays_dual_motor.py):
    python scripts/dual_motor/generate_dual_motor_electronics.py [--root <folder>]

Requires the packages cadquery and matplotlib.
"""
import argparse
import os
import sys
import time

import numpy as np
import cadquery as cq

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.abspath("scripts/cad"))
import palette as P  # noqa: E402
import generate_dual_motor as G  # noqa: E402
import generate_driveshaft as D  # noqa: E402
from generate_bulkhead_lower import load_params  # noqa: E402
from generate_dual_motor import read_assembly, srgb  # noqa: E402
import paths as PA  # noqa: E402
import generate_battery_trays_dual_motor as BTD  # noqa: E402
import generate_top_brace_dual_motor as TBD  # noqa: E402

PLATE_TOP = 2.0
_DP = load_params(D.PARAMS)
_LAY = D.layout(_DP, load_params(D.LOWER))
MOTOR_X = (G.SPUR_TEETH + G.PINION_TEETH) / 2 * D.INCH / _DP["spur_dp"] + G.BACKLASH   # motor axes (47T on 64T): 29.52
MOTOR_Z, MOTOR_R, MOTOR_END = _LAY["z"], G.MOTOR_D / 2, _LAY["mount"][1] + G.MOTOR_L   # end of the motors: y = 114.98
ESC = (52.8, 39.8, 38.2)               # Hobbywing QuicRun WP 10BL120 G2: length, width, height with the fan shroud
ESC_FAN = (36.0, 8.2)                  # fan shroud on the top: size, height (assumed, within the total height)
ESC_X0, ESC_Y0 = 9.0, 123.5            # inner end (beside the bar of the supports) and face toward the motor
XT60 = (8.0, 24.0, 15.5)               # XT60 pair, plugged: thickness (x), length (y), width (z)
XT60_X0, XT60_Y0, XT60_Z0 = 52.5, 92.6, 22.0   # beside the motor, 6.9 mm before the ESC
RECEIVER = (24.0, 36.0, 14.0)          # receiver (x, y, z), assumed
SERVO_PLATE_TOP = 29.2                 # top face of the top plate of the servo mount
RX_X0, RX_Y0 = 32.0, 172.0
PLUG = (14.0, 2.6, 7.6)                # servo plug (length along x, thickness, width)
CH_Y = {1: 200.0, 2: 194.0}            # channel 1 steering, channel 2 throttle (plugs on the inner face)
JUNCTION = (9.0, 12.0, 4.8)            # Y junction (heat shrink) on the top brace
JUNCTION_Y0, BRACE_TOP = 154.0, TBD.z_range()[1]      # top face of the top brace (carbon 3.0 mm): z = 37.6
COLOURS = {"esc": P.rgb("esc"), "escfan": (0.22, 0.22, 0.24), "battery": P.rgb("battery"),           # palette.py
           "tray": P.rgb("battery_tray"), "strap": P.rgb("strap"),
           "xt60": P.rgb("link"), "receiver": P.rgb("receiver"), "plug": (0.15, 0.15, 0.16),
           "junction": P.rgb("ghost"), "motorwire": P.rgb("wire"), "red": (0.85, 0.08, 0.08),
           "black": (0.08, 0.08, 0.09), "signal": P.rgb("signal"), "servocable": P.rgb("swaybar")}
LABELS = {"esc": "ESC (2 x Hobbywing QuicRun WP 10BL120 G2)", "battery": "battery shorty 3S (2 x, on edge)",
          "tray": "battery tray (2 x, carbon)", "strap": "battery straps 20 mm",
          "xt60": "XT60 connector pair", "receiver": "receiver (4 channels) on the servo plate",
          "junction": "Y junction of the ESC signal cables", "motorwire": "motor wires A, B, C",
          "red": "battery lead +", "black": "battery lead -", "signal": "ESC signal cables, Y cable to channel 2",
          "servocable": "servo cable to channel 1"}


# ------------------------------------------------------------------ parts
def rbox(x0, x1, y0, y1, z0, z1, r=1.5):
    """Box with rounded vertical edges."""
    w = cq.Workplane("XY").box(x1 - x0, y1 - y0, z1 - z0).edges("|Z").fillet(r)
    return w.val().translate(cq.Vector((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2))


def span(sx, a, b):
    """Interval from a to b on the side sx (+1 right, -1 left), sorted."""
    return tuple(sorted((sx * a, sx * b)))


def esc(sx):
    """ESC crosswise behind the motor: body and fan on the top."""
    lx, wy, hz = ESC
    fs, fh = ESC_FAN
    x0, x1 = span(sx, ESC_X0, ESC_X0 + lx)
    body = rbox(x0, x1, ESC_Y0, ESC_Y0 + wy, PLATE_TOP, PLATE_TOP + hz - fh, 2.0)
    xc, yc = (x0 + x1) / 2, ESC_Y0 + wy / 2
    fan = rbox(xc - fs / 2, xc + fs / 2, yc - fs / 2, yc + fs / 2, PLATE_TOP + hz - fh, PLATE_TOP + hz, 2.0)
    fan = fan.cut(cq.Solid.makeCylinder(fs / 2 - 2.0, 3.0, cq.Vector(xc, yc, PLATE_TOP + hz - 2.0)))
    return body, fan


def xt60(sx):
    t, ln, w = XT60
    x0, x1 = span(sx, XT60_X0, XT60_X0 + t)
    return rbox(x0, x1, XT60_Y0, XT60_Y0 + ln, XT60_Z0, XT60_Z0 + w, 1.0)


def tube(points, r):
    """Wire: circle of the radius r swept along a spline through the points."""
    path = cq.Wire.assembleEdges([cq.Edge.makeSpline([cq.Vector(*p) for p in points])])
    profile = cq.Wire.makeCircle(r, cq.Vector(*points[0]), path.tangentAt(0))
    s = cq.Solid.sweep(profile, [], path, makeSolid=True, isFrenet=False)
    assert s.isValid(), f"wire through {points[0]} is not valid"
    return s


def mirror_pts(points, sx):
    return [(sx * x, y, z) for x, y, z in points]


def electronics(plate_geom=None):
    """New parts: list of (name, key, solid, names of the parts the wire may touch at its ends)."""
    g = BTD.layout(BTD.params(plate_geom))
    bat_y0 = g["ym"] - g["L"] / 2                          # end of the battery with the leads (toward End B)
    trays = {n: (k, s) for n, k, s in BTD.car_parts(plate_geom)}
    parts = []
    for sx, side in ((1, "right"), (-1, "left")):
        body, fan = esc(sx)
        parts += [(f"ESC {side}", "esc", body, ()), (f"fan of the ESC {side}", "escfan", fan, (f"ESC {side}",)),
                  (f"XT60 {side}", "xt60", xt60(sx), ())]
        parts += [(n, k, s, ()) for n, (k, s) in trays.items() if n.endswith(side)]
        motor = f"{G.MOTOR_NAME} {side}"
        # motor wires A, B, C: from the face of the ESC toward the motor, over the gap to the top of the motor
        gap = ESC_Y0 - MOTOR_END                                   # 6.0 mm (motors 52 mm long)
        zt = MOTOR_Z + MOTOR_R + 2.8                               # top of the arc over the end of the motor
        for k, d in enumerate((-5.0, 0.0, 5.0)):
            x = MOTOR_X + d
            zs = MOTOR_Z + np.sqrt(MOTOR_R ** 2 - d ** 2) + 1.35
            ye, ze = ESC_Y0, PLATE_TOP + ESC[2] - ESC_FAN[1] - 2.0        # face of the ESC, below its top
            pts = [(x, ye, ze), (x, ye - 0.25 * gap, ze + 0.45 * (zt - ze)), (x, ye - 0.47 * gap, ze + 0.85 * (zt - ze)),
                   (x, MOTOR_END + 0.25 * gap, zt), (x, MOTOR_END - 1.5, zt), (x, MOTOR_END - 4.0, zs)]
            parts.append((f"motor wire {'ABC'[k]} {side}", "motorwire", tube(mirror_pts(pts, sx), 1.3),
                          (f"ESC {side}", motor)))
        # battery leads: from the end of the battery to the XT60 pair, from the XT60 pair to the ESC. The lengthwise
        # strap of the tray covers 20 of the 25 mm of the end face of the battery; where the leads leave the case of
        # the pack is not known, so the leads may pass the strap in the model (open point, docs/battery_tray.md)
        xm = XT60_X0 + XT60[0] / 2
        # behind the XT60 pair (End B side): the battery ends in front of its rear face since the trays moved toward End A
        for colour, xb, zl, zb, ym in (("red", 70.0, 33.5, 43.0, XT60_Y0 - 5.0), ("black", 75.0, 26.0, 43.0, XT60_Y0 - 10.5)):
            pts = [(xb, bat_y0, zb), (xb, ym + 2.5, zb), (63.0, ym, (zb + zl) / 2), (xm, ym + 1.5, zl), (xm, XT60_Y0, zl)]
            parts.append((f"battery lead {colour} {side} (battery - XT60)", colour, tube(mirror_pts(pts, sx), 1.65),
                          (f"battery {side}", f"XT60 {side}", f"lengthwise battery strap {side}")))
            pts = [(xm, XT60_Y0 + XT60[1], zl), (xm, (XT60_Y0 + XT60[1] + ESC_Y0) / 2, zl), (xm, ESC_Y0, zl)]
            parts.append((f"battery lead {colour} {side} (XT60 - ESC)", colour, tube(mirror_pts(pts, sx), 1.65),
                          (f"XT60 {side}", f"ESC {side}")))
        # signal cable of the ESC to the Y junction on the top brace
        ys, zs0 = ESC_Y0 + ESC[1] - 2.5, PLATE_TOP + ESC[2] - ESC_FAN[1] - 1.5   # inner end of the ESC, at the front
        # along the inner face of the ESC up to above the top brace (x = +-7.55 at this point), then to the junction
        pts = [(ESC_X0, ys, zs0), (ESC_X0, ys, zs0 + 3.0), (ESC_X0 - 0.1, ys, BRACE_TOP + 0.4),
               (ESC_X0 - 0.6, ys, BRACE_TOP + 2.2), (7.0, ys, BRACE_TOP + 2.8), (JUNCTION[0] / 2, ys, BRACE_TOP + 2.7)]
        parts.append((f"signal cable ESC {side}", "signal", tube(mirror_pts(pts, sx), 1.0),
                      (f"ESC {side}", "Y junction", f"fan of the ESC {side}")))
    zj0 = BRACE_TOP + 0.2
    parts.append(("Y junction", "junction", rbox(-JUNCTION[0] / 2, JUNCTION[0] / 2, JUNCTION_Y0, JUNCTION_Y0 + JUNCTION[1],
                                                zj0, zj0 + JUNCTION[2], 1.5), ()))
    zr = SERVO_PLATE_TOP
    parts.append(("receiver", "receiver", rbox(RX_X0, RX_X0 + RECEIVER[0], RX_Y0, RX_Y0 + RECEIVER[1], zr,
                                               zr + RECEIVER[2], 2.5), ()))
    zp = zr + 3.0 + PLUG[2] / 2
    for ch in (1, 2):
        parts.append((f"plug channel {ch}", "plug", rbox(RX_X0 - PLUG[0], RX_X0, CH_Y[ch] - PLUG[1] / 2,
                                                         CH_Y[ch] + PLUG[1] / 2, zp - PLUG[2] / 2, zp + PLUG[2] / 2, 0.4),
                      ("receiver",)))
    pts = [(0.0, JUNCTION_Y0 + JUNCTION[1], BRACE_TOP + 2.6), (0.0, 171.0, BRACE_TOP + 3.6), (6.0, 182.0, 39.5), (12.0, 191.0, 37.0),
           (RX_X0 - PLUG[0], CH_Y[2], zp)]
    parts.append(("Y cable to channel 2", "signal", tube(pts, 1.0), ("Y junction", "plug channel 2")))
    # behind the servo horn (y > 213.2 since the servo mount was refined on 2026-11-19)
    pts = [(55.0, 212.2, 12.0), (55.5, 215.3, 15.0), (56.0, 215.3, 27.0), (55.0, 216.0, 36.0), (40.0, 216.0, 38.5),
           (26.0, 210.0, 37.5), (21.0, 204.0, 36.2), (RX_X0 - PLUG[0], CH_Y[1], zp)]
    parts.append(("servo cable to channel 1", "servocable", tube(pts, 1.0), ("running gear servo", "plug channel 1")))
    return parts


# ------------------------------------------------------------------ picture
def schematic(ax):
    """Wiring diagram of the electronics."""
    from matplotlib.patches import FancyBboxPatch
    boxes = {"bat_l": (0.02, 0.70, "battery left\nshorty 3S", COLOURS["battery"]),
             "esc_l": (0.30, 0.70, "ESC left\nQuicRun 10BL120", COLOURS["esc"]),
             "mot_l": (0.58, 0.70, "motor left\n3652SL 4000KV", P.rgb("motor")),
             "bat_r": (0.02, 0.10, "battery right\nshorty 3S", COLOURS["battery"]),
             "esc_r": (0.30, 0.10, "ESC right\nQuicRun 10BL120", COLOURS["esc"]),
             "mot_r": (0.58, 0.10, "motor right\n3652SL 4000KV", P.rgb("motor")),
             "y": (0.32, 0.42, "Y junction", COLOURS["junction"]),
             "rx": (0.62, 0.42, "receiver", COLOURS["receiver"]),
             "servo": (0.84, 0.42, "servo", (0.2, 0.2, 0.22))}
    w, h = 0.16, 0.17
    centre = {}
    for k, (x, y, text, col) in boxes.items():
        ww = 0.12 if k in ("y", "servo") else w
        ax.add_patch(FancyBboxPatch((x, y), ww, h, boxstyle="round,pad=0.01", fc=col, ec="#222", lw=0.8))
        light = sum(col) / 3 > 0.55
        ax.text(x + ww / 2, y + h / 2, text, ha="center", va="center", fontsize=8.5,
                color="#111" if light else "white")
        centre[k] = (x, y, ww)

    def link(a, b, col, text="", lw=2.0, ya=0.5, yb=0.5, side_a="r", side_b="l", dy=0.0):
        xa, ya0, wa = centre[a]
        xb, yb0, wb = centre[b]
        pa = (xa + (wa if side_a == "r" else 0), ya0 + ya * h)
        pb = (xb + (wb if side_b == "r" else 0), yb0 + yb * h)
        ax.annotate("", pb, pa, arrowprops=dict(arrowstyle="-", lw=lw, color=col, connectionstyle="arc3,rad=0.0"))
        if text:
            ax.text((pa[0] + pb[0]) / 2, (pa[1] + pb[1]) / 2 + 0.035 + dy, text, ha="center", va="bottom", fontsize=7.5)
    for s in ("l", "r"):
        link(f"bat_{s}", f"esc_{s}", COLOURS["red"], "+ / - (XT60)", lw=2.6, ya=0.62, yb=0.62)
        link(f"bat_{s}", f"esc_{s}", COLOURS["black"], lw=2.6, ya=0.38, yb=0.38)
        for k, yy in enumerate((0.3, 0.5, 0.7)):
            link(f"esc_{s}", f"mot_{s}", COLOURS["motorwire"], "A, B, C" if k == 2 else "", lw=1.6, ya=yy, yb=yy)
    def mid(k, fx, fy):
        x, y, ww = centre[k]
        return x + fx * ww, y + fy * h
    sig, srv = COLOURS["signal"], COLOURS["servocable"]
    for a, b in ((mid("esc_l", 0.5, 0.0), mid("y", 0.5, 1.0)), (mid("esc_r", 0.5, 1.0), mid("y", 0.5, 0.0))):
        ax.plot([a[0], a[0], b[0]], [a[1], (a[1] + b[1]) / 2, b[1]], color=sig, lw=1.4)
    a, b = mid("y", 1.0, 0.5), mid("rx", 0.0, 0.5)
    ax.plot([a[0], b[0]], [a[1], b[1]], color=sig, lw=1.4)
    ax.text((a[0] + b[0]) / 2, a[1] + 0.02, "CH2 (throttle)", fontsize=7.5, ha="center", va="bottom")
    a, b = mid("servo", 0.0, 0.5), mid("rx", 1.0, 0.5)
    ax.plot([a[0], b[0]], [a[1], b[1]], color=srv, lw=1.4)
    ax.text((a[0] + b[0]) / 2, a[1] + 0.02, "CH1", fontsize=7.5, ha="center", va="bottom")
    ax.text(0.31, 0.505, "signal\ncables", fontsize=7.5, ha="right", va="center", color="#444")
    ax.set_xlim(0, 1)
    ax.set_ylim(0, 1)
    ax.axis("off")


def picture(out_png):
    """Wiring diagram and notes (the 3D views of the layout: render_dual_motor.py, view electronics)."""
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    fig = plt.figure(figsize=(16, 6.4))
    fig.suptitle("Dual motor setup: wiring of 2 ESCs, 2 batteries shorty and the receiver (not part of the build)",
                 fontsize=13, y=0.97)
    ax = fig.add_axes([0.02, 0.30, 0.62, 0.58])
    ax.set_title("Wiring (schematic)", fontsize=10, loc="left")
    schematic(ax)
    notes = ("Each battery feeds the ESC on its side; both ESCs get the same throttle signal from channel 2 through the "
             "Y junction.\nRemove the red wire (BEC +) of one ESC at the Y junction: 2 BEC outputs must not work in "
             "parallel.\nESC Hobbywing QuicRun WP 10BL120 G2 52.8 x 39.8 x 38.2 mm (manufacturer data), crosswise behind each motor "
             "(Hobbywing QuicRun 3652SL G2 4000KV, sensorless);\nbattery shorty 3S Ruddog RP-0409 3000 mAh 50C "
             "(96 x 46.5 x 25 mm; modelled with the largest size of the tray, 96 x 47 x 25 mm), on edge on a tray plate "
             "(carbon, 2 straps that cross) on each outer part of the chassis plate (holes H38 to H45).\nBattery leads with an XT60 connector pair beside each "
             "motor; receiver (size assumed) on the top plate of the servo mount.\nNot modelled: body (190 mm wide), "
             "switches of the ESCs, antenna; the wires are simple bodies.")
    fig.text(0.02, 0.24, notes, fontsize=9, va="top", linespacing=1.6)
    fig.savefig(out_png, dpi=100)
    plt.close(fig)


def main():
    parser = argparse.ArgumentParser(description="Dual motor setup: electronics layout, checks and wiring diagram.")
    parser.add_argument("--root", default=PA.ROOT, help="root folder of the part folders (default: %(default)s)")
    parser.add_argument("--docs", default=PA.DOCS, help="folder of the wiring diagram (default: %(default)s)")
    args = parser.parse_args()
    t0 = time.time()
    base = read_assembly(PA.assembly(args.root))
    parts = []
    for nm, s, col in base:
        name = nm.replace("_", " ").rsplit(" ", 1)[0]          # name without the index of the assembly
        parts.append((name, "base", s, srgb(col)))
    new = electronics(PA.plate_geom(args.root))
    print(f"read {len(parts)} parts and built {len(new)} new parts ({time.time() - t0:.0f} s)")
    # interference: new parts with the parts of the assembly and with each other (wires may touch their end parts)
    names = [q[0] for q in parts] + [q[0] for q in new]
    solids = [q[2] for q in parts] + [q[2] for q in new]
    allowed = {q[0]: set(q[3]) for q in new}
    boxes = [s.BoundingBox() for s in solids]
    worst, n0 = 0.0, len(parts)
    for i in range(n0, len(solids)):
        for j in range(len(solids)):
            if j == i or (j >= n0 and j < i):
                continue
            if names[j] in allowed.get(names[i], ()) or names[i] in allowed.get(names[j], ()):
                continue
            a, b = boxes[i], boxes[j]
            if a.xmin > b.xmax or b.xmin > a.xmax or a.ymin > b.ymax or b.ymin > a.ymax or a.zmin > b.zmax \
                    or b.zmin > a.zmax:
                continue
            v = solids[i].intersect(solids[j]).Volume()
            if v > 1e-3:
                print(f"  interference {names[i]} / {names[j]}: {v:.3f} mm3")
            worst = max(worst, v)
    print(f"interference check of the {len(new)} new parts: largest {worst:.4f} mm3")
    by = {q[0]: q[2] for q in parts + [(n, k, s, None) for n, k, s, _ in new]}
    for a, b in (("ESC right", "running gear servo mount top plate"), ("ESC right", TBD.NAME),
                 ("battery tray right", "running gear servo mount floating post"),
                 ("battery tray right", "ESC right"), ("battery tray left", "ESC left"),
                 ("crosswise battery strap right", "ESC right"), ("lengthwise battery strap right", "ESC right"),
                 ("battery right", "ESC right"), ("XT60 right", f"{G.MOTOR_NAME} right"), ("ESC right", "centre shaft support 1"), ("ESC right", "centre shaft support 2"),
                 ("ESC right", f"{G.MOTOR_NAME} right"), ("receiver", TBD.NAME),
                 ("Y junction", TBD.NAME)):
        print(f"  clearance {a} / {b}: {by[a].distance(by[b]):.2f} mm")
    png = PA.out(args.docs, PA.ELECTRONICS)
    picture(png)
    print(f"wrote {png} ({time.time() - t0:.0f} s)")


if __name__ == "__main__":
    main()
