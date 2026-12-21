"""Technical drawings of the parts of the dual motor setup: dual motor mount, chassis plate, centre shaft support,
battery tray, front splitter and rear splitter (plate and mounting plate each), top brace, fan holder, and a readme.md
per part directory that shows the sheets.

Reduced copy of scripts/cad/generate_technical_drawings.py of the repository prototyping.rc.speedrun: the drawing
functions and the readme of each directory as there, the part definitions contain the parts of the dual motor setup
only (the definitions of the support and the front splitter: adapted from the speedrun parts; the battery tray is a
carbon plate of the dual motor setup).

The views and sections are projected from the STEP files with hidden line removal; the holes are read from the STEP
files (cylinders and countersinks along any axis). The scale and the layout follow from the size of each part. The
STEP file is the master geometry: dimensions that are not shown are taken from the model.

Each part gets 2 sheets A3 (landscape, first angle projection):
    sheet 1: views (3D parts: front view, top view, side view, isometric view; flat parts: view from above and an edge
             view), main dimensions, labels of the holes
    sheet 2: sections (if any), hole table, notes

Usage (from the root directory of the repository, after scripts/dual_motor/generate_dual_motor.py):
    python scripts/cad/generate_technical_drawings.py [--part KEY]

Outputs: <part>_technical_drawing.pdf and <part>_technical_drawing_sheet_1.png / _sheet_2.png in the directory of
each part (cad/dual_motor/motor_mount, chassis_plate, shaft_support, battery_tray, front_splitter, rear_splitter,
top_brace, fan_holder) and readme.md in
each of these directories (only if all parts of the directory are drawn in the run). The assembly drawing of the
whole car: scripts/dual_motor/generate_assembly_drawing_dual_motor.py.

Requires the packages cadquery and matplotlib.
"""
import argparse
import datetime
import json
import math
import os
import sys
import textwrap

import numpy as np
import cadquery as cq

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import technical_drawing as TD  # noqa: E402
from technical_drawing import A3, View, text, linear, leader, centre_line, centre_mark, view_label  # noqa: E402

SCALES = (5.0, 2.0, 1.0, 0.5)
X_LEFT = 52.0                   # left edge of the views (room for the vertical dimensions)
Y_TOP = 262.0                   # top edge of the upper views (room for the dimensions and the label)


def scale_text(s):
    return f"{s:g}:1" if s >= 1 else f"1:{1 / s:g}"


# ------------------------------------------------------------------ part frames
def chassis_names(path="cad/speedrun_parts/chassis/chassis_plate_speedrun_wide_motor10/chassis_plate_speedrun_wide_motor10_geometry.json"):
    d = json.load(open(path))
    return [(h["id"], (h["x"], h["y"], 0.0)) for h in d["holes"]]


def shaft_support_layout():
    """Values of the centre shaft support in its drawing frame (x along the car, y = -x of the car, z up from the top face
    of the chassis plate): parameters, layout, origin (middle between the 2 holes of the support across the car, bearing
    axis along the car, top face of the chassis plate), frame maps."""
    sys.path.insert(0, os.path.abspath("scripts/dual_motor"))
    import generate_shaft_support_dual_motor as SSD
    sups = SSD.supports(SSD.setup())                  # 2 identical supports; the drawing shows support 1
    p = sups[0][1]
    g = SSD.SS.layout(p)
    o = np.array([(g["hs"][0][0] + g["hs"][1][0]) / 2, g["yc"], SSD.SS.PLATE_T])
    return p, g, o, (lambda xc: -(xc - o[0])), (lambda yc: yc - o[1]), sups


def battery_tray_layout():
    """Values of the left battery tray in its drawing frame (axes as in the chassis plate coordinates, origin in the
    middle between the holes H38 to H41 on the bottom face of the tray plate): parameters, layout, origin."""
    sys.path.insert(0, os.path.abspath("scripts/dual_motor"))
    import generate_battery_trays_dual_motor as BTD
    p = BTD.params()
    g = BTD.layout(p)
    o = np.array([np.mean([h[0] for h in g["hs"]]), np.mean([h[1] for h in g["hs"]]), g["zp"]])
    return p, g, o


def splitter_names(name, folder="cad/dual_motor/front_splitter", y0=317.982):
    """Hole names of a plate of the front splitter in its drawing frame (origin between H34 and H35)."""
    with open(f"{folder}/{name}", encoding="utf-8") as f:
        return [(h["id"], (h["x"], h["y"] - y0, 0.0)) for h in json.load(f)["holes"]]


def top_brace_names(path="cad/dual_motor/top_brace/top_brace_dual_motor_geometry.json"):
    """Hole names of the top brace of the dual motor setup (the STEP file is in the coordinates of the top brace)."""
    with open(path, encoding="utf-8") as f:
        return [(h["id"], (h["x"], h["y"], 0.0)) for h in json.load(f)["holes"]]


def fan_holder_layout():
    """Values of the fan holder in its drawing frame (axes as in the chassis plate coordinates, origin on the centre
    line of the car in the middle between the 2 fans, on the bottom face of the plate): parameters, layout, origin,
    hole names in the frame, parameters of the top brace."""
    sys.path.insert(0, os.path.abspath("scripts/dual_motor"))
    import generate_fan_holder_dual_motor as FHD
    p = FHD.params()
    g = FHD.layout(p)
    o = np.array([0.0, p["fan_position"][1], g["z0"]])
    names = [(h["id"], (h["x"] - o[0], h["y"] - o[1], 0.0)) for h in FHD.geometry(p)["holes"]]
    return p, g, o, names, FHD.TBD.params()


SPLITTER_Y0 = 317.982           # holes H34 and H35 of the chassis plate (frame origin of the front splitter)


def rear_splitter_y0(path="cad/dual_motor/chassis_plate/chassis_plate_dual_motor_geometry.json"):
    """y of the holes H50 and H51 of the chassis plate (frame origin of the rear splitter)."""
    with open(path, encoding="utf-8") as f:
        return {h["id"]: h["y"] for h in json.load(f)["holes"]}["H50"]
PLATE_T = 2.0                   # top face of the chassis plate (z); the carbon plate lies at z = -1.0 to 2.0


# ------------------------------------------------------------------ part definitions
GENERAL_CNC = "ISO 2768-mK"
EDGES_BREAK = "break 0.1 to 0.2"
MJF_TOL = "process tolerance (MJF approx. ±0.3)"


def parts():
    ssp, ssg, sso, ssy, ssx, sss = shaft_support_layout()                    # centre shaft support 1: params, layout, frame
    ss_a, ss_z = ssy(0.0), ssg["za"] - sso[2]                                # bearing axis (frame y, height above the plate)
    ss_h = (ssx(ssg["hs"][0][1]), ssx(ssg["hs"][1][1]))                      # holes of the support (frame x)
    ss_n = ssp["mount_holes"]                                                # names of the holes in the chassis plate
    ss_n2, ss_y2 = sss[1][1]["mount_holes"], sss[1][1]["bearing_y"]          # support 2
    ss_t = json.load(open("cad/dual_motor/chassis_plate/chassis_plate_dual_motor_geometry.json"))["thickness"]
    ss_sl = ssp["screw"][1]                                                  # countersunk screws M3 from below: length
    ss_reach = ss_sl - ss_t                                                  # length of the screw in the support
    ss_b = (ssy(ssg["bx"][0]), ssy(ssg["bx"][1]))                            # bar: left and right face of the car (frame y)
    ss_bh = ssp["bar"][2]                                                    # height of the bar
    ss_hl, ss_hr = ssp["housing"]                                            # upright: length, half width
    ss_rb = ssp["bearing"][1] / 2 + ssp["bore_clearance"]                    # bore radius
    ss_gd, ss_gw = ssp["groove"]
    ss_hd, ss_depth = ssp["screw_hole"]
    btp, btg, bto = battery_tray_layout()                                    # left battery tray: params, layout, frame

    def btq(x, y):                                                           # chassis plate coordinates -> frame
        return (x - bto[0], y - bto[1], 0.0)
    bt_nl, bt_nd = btp["notch"][:2]                                          # notches: length, depth beyond the battery
    bt_na, bt_nb = btg["x_out"] + bt_nd, btg["x_in"] - bt_nd                 # bottoms of the notches (outer, inner)
    bt_sl, bt_sw = btp["slot"][:2]                                           # slots: length across, width along the car
    bt_wd, _, bt_wt, bt_wn = btp["washers"]                                  # washers: diameter, bore, thickness, number
    bt_stack = ss_t + btg["gap"] + btp["plate_t"] + btp["nut"][1]            # chassis plate, washers, tray plate, nut
    bt_tc, bt_tl = btp["strap_cross"][2], btp["strap_long"][2]               # thickness of the straps
    rs_y0 = rear_splitter_y0()                                               # rear splitter: frame origin (H50, H51)
    fhp, fhg, fho, fh_names, tbp = fan_holder_layout()                       # fan holder: params, layout, frame, holes
    fh = dict(fh_names)                                                      # hole name -> position in the frame
    fh_nut = fhp["nut"][1]

    def fh_mount(h):                                                         # hole of the mount (on the top brace)?
        return any(np.hypot(h["p"][0] - fh[k][0], h["p"][1] - fh[k][1]) < 0.1 for k in fhp["mount_holes"])
    tb_t = tbp["thickness"]
    out = [
        dict(key="dual_motor_mount", folder="cad/dual_motor/motor_mount", step="dual_motor_mount.step",
             stem="dual_motor_mount", title="Dual motor mount", number="DM-M", material="EN AW-6082-T6",
             density=2.70, density_txt="6082", quantity="1", tol=GENERAL_CNC, edges=EDGES_BREAK,
             status="designed, not manufactured",
             view_callouts=[("F", (0.0, 0.0, 17.2 - 5.3), "U-notch 10.6 (bearing 5x10x4)", (2, 46.2)),
                            ("F", (23.8, 0.0, 17.2 + 6.5), "long holes 13.0 (motor shafts, 2x)", (16, 31.0)),
                            ("F", (25.0, 0.0, 28.4 + 1.6), "long holes 3.2 (motor screws, 4x)", (44, 10.5)),
                            ("F", (47.5, 0.0, 15.37), "grooves 2.0 x 3.0 deep (cooling fins, 16x)", (12, -46))],
             notes=["The verified motor mount of the speedrun chassis (drawing RC-SR-MM) with the tall part "
                    "mirrored to the left side instead of the hook beside the bearing seat; frame of the motor mount "
                    "(x = 0 pinion axis, y = 0 middle of the plate, z = 0 bottom face).",
                    "Long holes of the motor screws as on the verified mount: the upper and the lower ones cover the same "
                    "range of the motor axis (centres of the end radii x = ±19.05 to ±28.30 above, ±30.15 to ±39.40 below).",
                    "U-shaped notch 10.6 wide for the bearing 5x10x4 of the rear pinion shaft, lip 1.0 wide (opening Ø8.0); "
                    "cap (drawing RC-SR-MM-C) and its 2 screws M3x18 unchanged.",
                    "Threads M3 from below for the screws through the holes H09, H10 and H37 of the chassis plate.",
                    "Material EN AW-6082-T6 (owner, 2026-12-21; designed in 7075, same stiffness): tighten the 2 cap "
                    "screws M3x18 (threads A4, A5) by feel, approx. 0.5 to 0.8 Nm.",
                    "Cooling fins: 16 horizontal grooves in 8 rows in the face toward End B (front view), 2.0 wide "
                    "(end mill 2.0, round ends), 3.0 deep (3.0 of the plate remain). Rows at z = 29.23, 25.47, 21.70, "
                    "18.03, 14.37, 10.70, 7.20 and 3.70 (lower edges, 2.0 high); the 4 rows from z = 10.70 to 21.70 go "
                    "through the long holes of the motor shafts, flush with their top and bottom; positions and lengths "
                    "from the STEP model. Walls 1.5 to the U-notch, all threads and the inner edges of the tall parts, "
                    "0.5 to the seats of the motor screw heads (Ø5.7); open where a groove reaches the outer end."]),
        dict(key="chassis_plate_dual_motor", folder="cad/dual_motor/chassis_plate", step="chassis_plate_dual_motor.step",
             stem="chassis_plate_dual_motor", title="Chassis plate for the dual motor setup", number="CP-DM",
             flat=True, rotate=True, material="Carbon plate 3.0 mm", density=1.6, density_txt="carbon",
             quantity="1", tol=GENERAL_CNC, edges="edges broken 0.1 to 0.2", status="designed, not manufactured",
             names=chassis_names("cad/dual_motor/chassis_plate/chassis_plate_dual_motor_geometry.json"), label_names=True,
             end_labels=("End B (rear)", "End A (front)"),
             notes=["The speedrun chassis plate (wide) with the longer motor window "
                    "(drawing RC-SR-CP), with the right motor window mirrored to the left side (x = -40.06 to -16.59, "
                    "y = 65.63 to 120.48, corner radius 3.0) and the new hole H37 (H09 mirrored, x = -45.33). Both windows are "
                    "8.42 shorter than the window of the speedrun plate: they end 3.0 beyond the motors 3652.",
                    "Carbon plate 3.0 mm (owner), 2D milling: outline, windows and holes as in the DXF file "
                    "chassis_plate_dual_motor.dxf; countersinks from the bottom face.",
                    "The holes H11, H12, H14 and H15 are closed (H12 and H15 lie in the new window, the countersinks of "
                    "H11 and H14 would open into it). The holes H13, H16, H18, H19, H20, H22 and H23 are closed (not used in "
                    "the dual motor setup). New holes H38 to H45 for the 2 battery trays on the outer parts and "
                    "H46 to H49 for the 2 centre shaft supports.",
                    "Rear end (End B): extended beyond the lower bulkhead with the shape of the front end; new holes H50, "
                    "H51 and H52 for the mounting plate of the rear splitter (H34, H35 and H36 mirrored on the line in the "
                    "middle between the lower bulkheads, y = 154.433).",
                    "Countersinks Ø6.2 x 90 deg on the bottom face for countersunk screws M3 (ISO 10642). Hole names as "
                    "in the geometry data of the plate."]),
        dict(key="shaft_support", folder="cad/dual_motor/shaft_support", step="shaft_support_dual_motor_1.step",
             stem="shaft_support_dual_motor", title="Centre shaft support for the dual motor setup", number="SS-DM",
             frame=(np.column_stack([(0, 1, 0), (-1, 0, 0), (0, 0, 1)]), sso),
             material="Nylon PA12 (MJF 3D print)", density=1.01, density_txt="PA12", quantity="2",
             tol=MJF_TOL, edges="chamfer 0.3 (modelled)", status="designed, not manufactured", section_gap=10,
             frame_note=f"Drawing frame: origin O on the top face of the chassis plate, in the middle between the holes {ss_n[0]} and "
                        f"{ss_n[1]} across the car and on the bearing axis along the car; x along the car (+x toward End A), y toward "
                        f"the left side of the car, z up. The STEP file of support 1 is in the assembly position: O = ({sso[0]:.2f}, "
                        f"{sso[1]:.2f}, {sso[2]:.2f}).",
             dims=[("F", (ss_h[0], 0, 0), (ss_h[1], 0, 0), "h", "below", f"{ss_h[1] - ss_h[0]:.2f} ({ss_n[0]} to {ss_n[1]})"),
                   ("F", (ss_h[0], 0, 0), (0, 0, 0), "h", "below", f"{-ss_h[0]:.2f}"),
                   ("F", (-ss_hl / 2, 0, ss_z + ss_hr), (ss_hl / 2, 0, ss_z + ss_hr), "h", "above", f"{ss_hl:.2f} (upright)"),
                   ("F", (ss_h[0], 0, 0), (ss_h[0], 0, ss_z), "v", "left", f"{ss_z:.2f} (bearing axis)"),
                   ("F", (ss_h[0], 0, 0), (ss_h[0], 0, ss_bh), "v", "left", f"{ss_bh:.2f} (bar)"),
                   ("T", (ss_h[1], ss_b[0], 0), (ss_h[1], ss_b[1], 0), "v", "right", f"{ss_b[0] - ss_b[1]:.2f} (bar)"),
                   ("S", (0, 0, 0), (0, ss_a, 0), "h", "below", f"{-ss_a:.2f} (holes to axis)")],
             hole_note=lambda h: f"countersunk screw M3x{ss_sl:g} from below through the chassis plate {ss_t:.1f} (tapped M3, "
                                 f"{ss_reach:.1f} of the screw in the hole)",
             sections=[dict(label="B", point=(0, ss_a, 0), d=(0, -1, 0), x=(1, 0, 0), title="Section B-B (bearing axis, along the shaft)",
                            clip=(-11.0, 11.0, -1.5, ss_z + ss_hr + 4.5), scale=3.2, gap_after=60,
                            axes=[((-9.0, ss_a, ss_z), (9.0, ss_a, ss_z))],
                            callouts=[((ss_hl / 2 - 0.25, ss_a, ss_z + ss_rb + 0.25), f"chamfers {ssp['bore_chamfer']:g} x 45 deg",
                                       (36, 6))],
                            dims=[((-ss_hl / 2, ss_a, ss_z - ss_rb), (-ss_hl / 2, ss_a, ss_z + ss_rb), "v", -8, f"Ø{2 * ss_rb:.2f} (bore)"),
                                  ((0, ss_a, ss_z - ss_gd / 2), (0, ss_a, ss_z + ss_gd / 2), "v", 30, f"Ø{ss_gd:.2f} (groove)"),
                                  ((-ss_gw / 2, ss_a, ss_z + ss_gd / 2), (ss_gw / 2, ss_a, ss_z + ss_gd / 2), "h", 10, f"{ss_gw:.2f}"),
                                  ((-ss_hl / 2, ss_a, 0), (ss_hl / 2, ss_a, 0), "h", -6, f"{ss_hl:.2f}"),
                                  ((ss_hl / 2, ss_a, 0), (ss_hl / 2, ss_a, ss_z), "v", 44, f"{ss_z:.2f}")]),
                       dict(label="C", point=(ss_h[1], 0, 0), d=(-1, 0, 0), x=(0, -1, 0), title=f"Section C-C (blind hole {ss_n[1]})",
                            clip=(-ss_b[0] - 4.0, -ss_b[1] + 7.0, -1.5, 16.0), scale=5.0,
                            callouts=[((ss_h[1], ssy(ssg["hs"][1][0]) - 1.25, 6.5),
                                       f"blind hole Ø{ss_hd:g} x {ss_depth:g} (M3x{ss_sl:g} from below)", (50, 16))],
                            dims=[((ss_h[1], ss_b[0], 0), (ss_h[1], ss_b[1], 0), "h", -6, f"{ss_b[0] - ss_b[1]:.2f} (bar)"),
                                  ((ss_h[1], ss_b[0], 0), (ss_h[1], ss_b[0], ss_bh), "v", -14, f"{ss_bh:.2f}"),
                                  ((ss_h[1], ss_b[1], 0), (ss_h[1], ss_b[1], ss_depth), "v", 8, f"{ss_depth:.2f} (depth)")])],
             notes=["2 identical supports of the centre driveshaft of the dual motor setup (the speedrun centre shaft support, "
                    f"drawing RC-SR-SS): support 1 behind the motors on {ss_n[0]} and {ss_n[1]} (bearing at y = {ssg['yc']:.1f}), "
                    f"support 2 between the ESCs and the servo mount on {ss_n2[0]} and {ss_n2[1]} (bearing at y = {ss_y2:.1f}); STEP files "
                    "shaft_support_dual_motor_1.step and _2.step in the assembly positions. Fixing of each support: 2 "
                    f"countersunk screws M3x{ss_sl:g} from below through the chassis plate ({ss_t:.1f} mm) into the blind holes "
                    f"Ø{ss_hd:g} x {ss_depth:g} (tapped M3, {ss_reach:.1f} of the screw in the hole). The bearing lies in the "
                    "middle between the holes.",
                    f"Bearing seat: ball bearing {ssp['bearing_name']} ({ssp['bearing'][0]:g} x {ssp['bearing'][1]:g} x "
                    f"{ssp['bearing'][2]:g}) in an O-ring {ssp['o_ring'][0]:g} x {ssp['o_ring'][1]:g}. Bore Ø{2 * ss_rb:g}, groove "
                    f"Ø{ss_gd:g} x {ss_gw:g} in the middle of the upright. The bearing axis lies {ss_z:.2f} above the top face of "
                    f"the chassis plate and {-ss_a:.2f} beside the line of the holes (toward the right side of the car).",
                    f"Trough in the top face of the bar (radius {ss_rb + ssp['insertion_clearance'][0]:g} around the bearing "
                    "axis): free path of the bearing, which is pushed into the upright along the bore axis. The blind holes "
                    "lie below the trough: tapped depth 0.5 more than the screw, at least 1.0 of material between the end "
                    "of the hole and the trough.",
                    "Print flat on the bottom face. Check after the print: the O-ring holds the bearing without play and the "
                    "bearing slides along the bore axis by hand."]),
        dict(key="battery_tray", folder="cad/dual_motor/battery_tray", step="battery_tray_dual_motor_left.step",
             stem="battery_tray_dual_motor", title="Battery tray for the dual motor setup", number="BT-DM",
             flat=True, rotate=True, edge_view=True, frame=(np.eye(3), bto), material=f"Carbon plate {btp['plate_t']:.1f} mm",
             density=1.6, density_txt="carbon", quantity="2 (right tray: this plate turned over)", tol=GENERAL_CNC,
             edges="edges broken 0.1 to 0.2; notches and slots rounded approx. 0.5", status="designed, not manufactured",
             names=[(h, btq(x, y)) for h, (x, y) in zip(btp["mount_holes"], btg["hs"])], label_names=True,
             end_labels=("End B (rear)", "End A (front)"),
             frame_note=f"Drawing frame: origin O in the middle between the holes {btp['mount_holes'][0]} to "
                        f"{btp['mount_holes'][-1]} of the chassis plate, on the bottom face of the tray plate; axes as in the "
                        f"chassis plate coordinates (the STEP file of the left tray is in the assembly position: "
                        f"O = ({bto[0]:.2f}, {bto[1]:.2f}, {bto[2]:.2f})).",
             dims=[("T", btq(btg["xa"], btg["by0"]), btq(btg["xa"], btg["by1"]), "h", "below",
                    f"{btg['L']:.2f} (battery)"),
                   ("T", btq(btg["xb"], btg["ym"] - bt_nl / 2), btq(btg["xb"], btg["ym"] + bt_nl / 2), "h", "above",
                    f"{bt_nl:.2f} (notch)"),
                   ("T", btq(bt_na, btg["ym"]), btq(bt_nb, btg["ym"]), "v", "left",
                    f"{bt_nb - bt_na:.2f} (between the notches)")],
             hole_note=lambda h: f"through hole for a countersunk screw M3x{btp['screw'][0]:g} from below (chassis plate "
                                 f"{ss_t:.1f}, washers {btg['gap']:g}, tray plate {btp['plate_t']:g}; hex nut M3 on the plate)",
             notes=[f"Carbon plate {btp['plate_t']:.1f} mm (owner, 2026-12-20), 2D milling: outline, slots and holes as in the "
                    "DXF file battery_tray_dual_motor.dxf. No countersinks. Quantity 2: the right tray (holes H42 to H45) is "
                    "this plate turned over (STEP file battery_tray_dual_motor_right.step).",
                    f"The plate sits on washers M3 (owner; {bt_wn} washers Ø{bt_wd:g} x {bt_wt:g} per screw, "
                    f"{btg['gap']:g} high) above the chassis plate, so that the 2 battery straps pass under it. Height of the "
                    f"stack: sum of the thicknesses of the 2 straps ({bt_tl:g} + {bt_tc:g}, assumed) plus 1.0.",
                    f"Fixing: 4 countersunk screws M3x{btp['screw'][0]:g} from below through {', '.join(btp['mount_holes'])} of "
                    f"the chassis plate ({ss_t:.1f} mm), the washers and the tray plate, tightened with hex nuts M3 on the "
                    f"plate (owner): the screw ends {btp['screw'][0] - bt_stack:.1f} above the nut.",
                    f"Battery shorty 3S (owner), up to {btg['L']:g} x {btg['H']:g} x {btg['W']:g}, on its narrow side on the "
                    "plate, between the 2 slots.",
                    f"Straps (owner: they cross, one along and one across the car). Lengthwise strap "
                    f"{btp['strap_long'][0]:g} x {btp['strap_long'][1]:g}: under the plate, up through the slots W1 and W2 "
                    f"({bt_sl:g} x {bt_sw:g}) at the ends of the battery, closed over the battery. Crosswise strap "
                    f"{btp['strap_cross'][0]:g} x {btp['strap_cross'][1]:g}: outside the lengthwise strap, up in the notches "
                    f"({bt_nl:g} long) on both sides of the battery. Between the notches the plate is {bt_nb - bt_na:g} wide, "
                    f"{bt_nd:g} narrower than the battery on each side; each slot reaches {btp['slot'][2]:g} under the end of "
                    "the battery, so that the straps lie on the battery.",
                    "Round the edges of the notches and of the slots by hand (abrasive paper): a sharp carbon edge wears "
                    "the strap."]),
        dict(key="front_splitter_plate", folder="cad/dual_motor/front_splitter", step="front_splitter_dual_motor_plate.step",
             stem="front_splitter_dual_motor_plate", title="Front splitter plate for the dual motor setup", number="FS-P-DM",
             flat=True, frame=(np.eye(3), np.array([0.0, SPLITTER_Y0, PLATE_T - ss_t])), material="Carbon plate 3.0 mm",
             density=1.6, density_txt="carbon", quantity="1", tol=GENERAL_CNC, edges="edges broken 0.1 to 0.2",
             status="designed, not manufactured",
             names=splitter_names("front_splitter_dual_motor_plate_geometry.json"), label_names=True,
             frame_note="Drawing frame: origin O in the middle between the holes H34 and H35 of the chassis plate, on the "
                        "bottom face; axes as in the chassis plate coordinates (the STEP file is in the assembly position: "
                        f"O = (0, {SPLITTER_Y0:g}, {PLATE_T - ss_t:g})).",
             notes=["Carbon plate 3.0 mm, 2D milling: outline and holes as in the DXF file front_splitter_dual_motor_plate.dxf. "
                    "The plate is as thick as the chassis plate and lies in its plane (bottom faces flush); the notch in the "
                    "rear edge takes the front end of the chassis plate.",
                    "Countersinks Ø6.2 x 90 deg on the bottom face for countersunk screws M3 (ISO 10642), as the chassis "
                    "plate (second machining step).",
                    "Holes: J1 to J5 joints to the mounting plate (countersunk screws M3x10 from below, hex nuts M3 on the "
                    "mounting plate), P1 and P2 screws of the body posts.",
                    "Outer form (owner, 2026-12-15): shape of the splitter of the repository prototyping.rc.leanbuild, "
                    "straight sides and a straight front edge, the outer front corners cut off 40 across and 38 along the "
                    "car, corner radius 3.0."]),
        dict(key="front_splitter_mount", folder="cad/dual_motor/front_splitter",
             step="front_splitter_dual_motor_mounting_plate.step", stem="front_splitter_dual_motor_mounting_plate",
             title="Mounting plate of the front splitter for the dual motor setup", number="FS-M-DM", flat=True,
             frame=(np.eye(3), np.array([0.0, SPLITTER_Y0, PLATE_T])), material="Carbon plate 2.0 mm", density=1.6,
             density_txt="carbon", quantity="1", tol=GENERAL_CNC,
             edges="edges broken 0.1 to 0.2", status="designed, not manufactured",
             names=splitter_names("front_splitter_dual_motor_mounting_plate_geometry.json"), label_names=True,
             frame_note="Drawing frame: origin O in the middle between the holes H34 and H35 of the chassis plate, on the "
                        "bottom face of the mounting plate (top face of the chassis plate); axes as in the chassis plate "
                        f"coordinates (the STEP file is in the assembly position: O = (0, {SPLITTER_Y0:g}, {PLATE_T:g})).",
             notes=["Carbon plate 2.0 mm (owner, 2026-12-19; before 3.0 mm), 2D milling: outline and holes as in the DXF file "
                    "front_splitter_dual_motor_mounting_plate.dxf. No countersinks.",
                    "The plate lies on the top faces of the chassis plate and of the splitter plate. Holes: M1 to M3 on "
                    "H34, H35 and H36 of the chassis plate, J1 to J5 joints to the splitter plate, P1 and P2 body posts "
                    "(the posts stand on this plate).",
                    "Screws: countersunk screws M3x10 from below, hex nuts M3 on this plate; the screws of the body posts end "
                    "in the posts."]),
        dict(key="rear_splitter_plate", folder="cad/dual_motor/rear_splitter", step="rear_splitter_dual_motor_plate.step",
             stem="rear_splitter_dual_motor_plate", title="Rear splitter plate for the dual motor setup", number="RS-P-DM",
             flat=True, frame=(np.eye(3), np.array([0.0, rs_y0, PLATE_T - ss_t])), material="Carbon plate 3.0 mm",
             density=1.6, density_txt="carbon", quantity="1", tol=GENERAL_CNC, edges="edges broken 0.1 to 0.2",
             status="designed, not manufactured",
             names=splitter_names("rear_splitter_dual_motor_plate_geometry.json", "cad/dual_motor/rear_splitter", rs_y0),
             label_names=True,
             frame_note="Drawing frame: origin O in the middle between the holes H50 and H51 of the chassis plate, on the "
                        "bottom face; axes as in the chassis plate coordinates (the STEP file is in the assembly position: "
                        f"O = (0, {rs_y0:g}, {PLATE_T - ss_t:g})).",
             notes=["Carbon plate 3.0 mm, 2D milling: outline and holes as in the DXF file rear_splitter_dual_motor_plate.dxf. "
                    "The plate is as thick as the chassis plate and lies in its plane (bottom faces flush); the notch in the "
                    "front edge takes the rear end of the chassis plate.",
                    "Countersinks Ø6.2 x 90 deg on the bottom face for countersunk screws M3 (ISO 10642), as the chassis "
                    "plate (second machining step).",
                    "Holes: J1 to J5 joints to the mounting plate of the rear splitter (drawing RS-M-DM; countersunk "
                    "screws M3x10 from below, hex nuts M3 on the mounting plate).",
                    "Outer form (owner, 2026-12-19): short plate, 30.0 long behind the rear tyres; front edge 9.9 behind the "
                    "rear tyres, straight sides (width of the front splitter) and a straight rear edge, the outer rear "
                    "corners cut off 6 across and 6 along the car, corner radius 3.0."]),
        dict(key="rear_splitter_mount", folder="cad/dual_motor/rear_splitter",
             step="rear_splitter_dual_motor_mounting_plate.step", stem="rear_splitter_dual_motor_mounting_plate",
             title="Mounting plate of the rear splitter for the dual motor setup", number="RS-M-DM", flat=True,
             frame=(np.eye(3), np.array([0.0, rs_y0, PLATE_T])), material="Carbon plate 2.0 mm", density=1.6,
             density_txt="carbon", quantity="1", tol=GENERAL_CNC, edges="edges broken 0.1 to 0.2",
             status="designed, not manufactured",
             names=splitter_names("rear_splitter_dual_motor_mounting_plate_geometry.json", "cad/dual_motor/rear_splitter",
                                  rs_y0), label_names=True,
             frame_note="Drawing frame: origin O in the middle between the holes H50 and H51 of the chassis plate, on the "
                        "bottom face of the mounting plate (top face of the chassis plate); axes as in the chassis plate "
                        f"coordinates (the STEP file is in the assembly position: O = (0, {rs_y0:g}, {PLATE_T:g})).",
             notes=["Carbon plate 2.0 mm, 2D milling: outline and holes as in the DXF file "
                    "rear_splitter_dual_motor_mounting_plate.dxf. No countersinks.",
                    "The plate lies on the top faces of the chassis plate and of the rear splitter plate. Holes: M1 to M3 on "
                    "H50, H51 and H52 of the chassis plate, J1 to J5 joints to the splitter plate.",
                    "Outline and hole pattern of the mounting plate of the front splitter (drawing FS-M-DM), mirrored to "
                    "End B, without the 2 holes of the body posts (P1, P2): the rear body posts stay on the shock tower.",
                    "Screws: 8 countersunk screws M3x10 from below, hex nuts M3 on this plate."]),
        dict(key="top_brace", folder="cad/dual_motor/top_brace", step="top_brace_dual_motor.step",
             stem="top_brace_dual_motor", title="Top brace for the dual motor setup", number="TB-DM", flat=True, rotate=True,
             material=f"Carbon plate {tb_t:.1f} mm", density=1.6, density_txt="carbon", quantity="1", tol=GENERAL_CNC,
             edges=f"chamfers {tbp['edge_chamfer']:g} x 45 deg (outline), {tbp['hole_chamfer']:g} (holes)",
             status="designed, not manufactured", names=top_brace_names(), label_names=True,
             end_labels=("End with B01 to B04 (End A)", "End with B07 to B15 (End B)"),
             details=[dict(title="Detail X (end with B01 to B04)", box=(-18.5, 18.5, -1.5, 30.0), scale=2.0),
                      dict(title="Detail Y (end with B07 to B15)", box=(-18.5, 18.5, 198.0, 244.8), scale=2.0)],
             notes=[f"Carbon plate {tb_t:.1f} mm (owner, 2026-12-20), 2D milling: outline, obround cutout and holes as in "
                    f"the DXF file top_brace_dual_motor.dxf. Edge chamfers {tbp['edge_chamfer']:g} x 45 deg on both faces of "
                    f"the outline and the obround, {tbp['hole_chamfer']:g} x 45 deg on the holes (second machining step).",
                    "Outline, obround cutout and holes B01 to B15 of the speedrun top brace (carbon 2.0 mm, repository "
                    "prototyping.rc.speedrun), unchanged; B05 and B06 are closed as there. The bottom face lies on the upper "
                    "bulkheads and on the cap of the motor mount as before, the top face lies 1.0 higher.",
                    f"New hole {', '.join(h['id'] for h in tbp['new_holes'])} on the centre line of the bar: third screw of "
                    "the fan holder (drawing FH-DM). The fan holder also uses the holes B07 and B08.",
                    f"Screws through the top brace, unchanged: M3x{tbp['bulkhead_screws'][0]:g} in the upper bulkheads (B01, "
                    f"B02, B14, B15), thread engagement {tbp['bulkhead_screws'][0] - tb_t:.1f}; M3x{tbp['cap_screws'][0]:g} "
                    f"through the cap into the motor mount (B10, B11), thread engagement "
                    f"{tbp['cap_screws'][0] - tb_t - tbp['cap_screws'][1]:.1f}.",
                    "Hole names as in the hole table of the speedrun top brace (B01 to B15), B16 new."]),
        dict(key="fan_holder", folder="cad/dual_motor/fan_holder", step="fan_holder_dual_motor.step",
             stem="fan_holder_dual_motor", title="Fan holder for the dual motor setup", number="FH-DM",
             flat=True, edge_view=True, frame=(np.eye(3), fho), material=f"Carbon plate {fhp['plate_t']:.1f} mm",
             density=1.6, density_txt="carbon", quantity="1", tol=GENERAL_CNC, edges="edges broken 0.1 to 0.2",
             status="designed, not manufactured", names=fh_names, label_names=True,
             end_labels=("Left side of the car", "Right side of the car"),
             frame_note="Drawing frame: origin O on the centre line of the car in the middle between the 2 fans, on the "
                        "bottom face of the plate; axes as in the chassis plate coordinates: x to the right side of the "
                        "car, y toward End A (front), the tongue with B07 and B08 points to End B (the STEP file is in the "
                        f"assembly position: O = ({fho[0]:g}, {fho[1]:g}, {fho[2]:g})).",
             dims=[("T", fh["F1"], fh["F2"], "h", "below", f"{fhp['fan'][2]:g} (bores of the fan)"),
                   ("T", fh["F5"], fh["F7"], "v", "left", f"{fhp['fan'][2]:g}"),
                   ("T", (fhp["fan_position"][0] - fhp["opening_d"] / 2, 0.0, 0.0),
                    (fhp["fan_position"][0] + fhp["opening_d"] / 2, 0.0, 0.0), "h", "below",
                    f"Ø{fhp['opening_d']:g} (opening)"),
                   ("T", (-fhp["fan_position"][0], 0.0, 0.0), (fhp["fan_position"][0], 0.0, 0.0), "h", "above",
                    f"{2 * fhp['fan_position'][0]:g} (centres of the fans)")],
             hole_note=lambda h: (f"through hole for a screw M3x{fhp['mount_screw'][0]:g} from above through the hole of "
                                  f"the same name of the top brace (hex nut M3 below the plate and below the top brace)"
                                  if fh_mount(h) else
                                  f"through hole for a screw M3x{fhp['fan_screw'][0]:g} of the fan (hex nut M3 below the "
                                  f"plate)"),
             notes=[f"Carbon plate {fhp['plate_t']:.1f} mm (owner, 2026-12-20), 2D milling: outline, openings and holes as "
                    "in the DXF file fan_holder_dual_motor.dxf. No countersinks.",
                    f"Fans: 2 fans 30 mm, one over each motor, on the plate above the openings Ø{fhp['opening_d']:g}; bores "
                    f"of the housing {fhp['fan'][2]:g} apart (owner). 4 screws M3x{fhp['fan_screw'][0]:g} per fan from above "
                    f"through the housing ({fhp['fan'][0]:g} x {fhp['fan'][0]:g} x {fhp['fan'][1]:g}, owner) and the plate, "
                    f"hex nuts M3 below the plate "
                    "(owner). Holes F1 to F4: left fan, F5 to F8: right fan.",
                    f"Mount (owner, 2026-12-21): 3 screws M3x{fhp['mount_screw'][0]:g} from above through the plate and "
                    f"the holes {', '.join(fhp['mount_holes'])} of the top brace of the dual motor setup (drawing TB-DM, "
                    f"{tb_t:g} thick), secured with hex nuts M3 from below, under the top brace. A hex nut M3 on each screw "
                    f"between the plate and the top brace carries the plate ({fh_nut:g} above the top brace).",
                    f"The plate does not lie on the top brace: the motors reach z = 37.2, the top face of the top brace "
                    f"lies at z = {fhg['zb1']:g}; bottom face of the plate at z = {fhg['z0']:g}.",
                    "The rear edge of the tongue stays in front of the screws of the cap of the motor mount (B10, B11) and "
                    "of the hole B09 of the top brace: they stay accessible with the fan holder mounted."]),
        speed_pinion_part(),
    ]
    # variant of the dual motor mount without the cooling fins (owner, 2026-12-21: much cheaper to manufacture)
    dm = next(c for c in out if c["key"] == "dual_motor_mount")
    nf = dict(dm, key="dual_motor_mount_without_fins", step="dual_motor_mount_without_fins.step",
              stem="dual_motor_mount_without_fins", title="Dual motor mount without cooling fins", number="DM-M-NF",
              view_callouts=[c for c in dm["view_callouts"] if "cooling fins" not in c[2]],
              notes=[n for n in dm["notes"] if not n.startswith("Cooling fins")]
              + ["Variant of drawing RC-SR-DM-M without the cooling fins (grooves) in the face toward End B (owner, "
                 "2026-12-21: much cheaper to manufacture); outline, long holes, U-notch and threads unchanged."])
    out.insert(out.index(dm) + 1, nf)
    return out


def speed_pinion_part():
    """Definition of the drawing of the speed pinion 52T (gear data from generate_speed_pinion_dual_motor.py)."""
    sys.path.insert(0, "scripts/dual_motor")
    import generate_speed_pinion_dual_motor as SP
    p = SP.params()
    g = SP.gear_data(p)
    fw, (hd, hl), bore = p["face_width"], p["hub"], p["bore"]
    thread, tap, screw_l, key = p["grub_screw"]
    zs, ra, total = p["grub_screw_z"], g["ra"], p["face_width"] + p["hub"][1]
    k, w = g["span"]
    grow = 0.02                                                              # tooth thickness grows by the hard anodising
    return dict(
        key="speed_pinion", folder="cad/dual_motor/speed_pinion", step="speed_pinion_dual_motor.step",
        stem="speed_pinion_dual_motor", title="Speed pinion 52T 48DP for the dual motor setup", number="SP-DM",
        material=f"{p['material'][0]}, hard anodised", density=p["material"][1], density_txt="7075",
        quantity="2 (optional, one per motor)", tol=GENERAL_CNC, edges="edges and tooth ends broken 0.1 to 0.2",
        status="designed, not manufactured (optional part)", section_gap=10,
        frame_note="Drawing frame: origin O on the axis in the outer face of the teeth (the face away from the motor), z "
                   "along the axis toward the motor (hub), x toward the grub screw.",
        dims=[("F", (-ra, 0, 0), (ra, 0, 0), "h", "below", f"Ø{2 * ra:.3f} (tip circle)"),
              ("F", (-hd / 2, 0, total), (hd / 2, 0, total), "h", "above", f"Ø{hd:.2f} (hub)"),
              ("F", (ra, 0, 0), (ra, 0, fw), "v", "right", f"{fw:.2f} (teeth)")],
        hole_note=lambda h: (f"grub screw ISO 4029 M{thread:g}x{screw_l:g} with cup point (hex key {key:g}), axis {zs:.2f} "
                             "from the outer face of the teeth; medium-strength threadlocker" if abs(h["dia"] - tap) < 0.01
                             else f"bore for the motor shaft 1/8 inch: Ø{bore[0] + bore[1]:.3f} to Ø{bore[0] + bore[2]:.3f}, "
                                  "reamed (slip fit)"),
        sections=[dict(label="B", point=(0, 0, 0), d=(0, -1, 0), x=(1, 0, 0),
                       title="Section B-B (axis, grub screw)", clip=(-ra - 1.5, ra + 5.0, -2.0, total + 3.0), scale=5.0,
                       axes=[((0, 0, -1.0), (0, 0, total + 1.0)), ((0, 0, zs), (hd / 2 + 1.0, 0, zs))],
                       dims=[((ra, 0, 0), (hd / 2, 0, zs), "v", 8, f"{zs:.2f} (grub screw)"),
                             ((-hd / 2, 0, fw), (-hd / 2, 0, total), "v", -10, f"{hl:.2f} (hub)")])],
        notes=[f"Spur gear teeth, involute: {p['diametral_pitch']} DP (module {g['m']:.4f}), {g['n']} teeth, pressure angle "
               f"{p['pressure_angle']:g} deg, addendum 1.0 and dedendum 1.25 module. Pitch circle Ø{2 * g['r']:.3f}, tip circle "
               f"Ø{2 * ra:.3f}, root circle Ø{2 * g['rf']:.3f}, base circle Ø{2 * g['rb']:.3f}. Tooth thickness on the pitch "
               f"circle {math.pi * g['m'] / 2:.3f}, span over {k} teeth {w:.3f} (finished, after anodising; no allowance: the "
               f"backlash comes from the centre distance {g['a']:.3f} = {g['a0']:.3f} + {p['backlash']:g} to the spur gear "
               f"{p['spur_teeth']}T Kimbrough KIM300; contact ratio {g['eps']:.2f}).",
               f"Manufacturing: turned blank (tip circle Ø{2 * ra:.3f} h9, hub Ø{hd:g}, length {total:.2f}, bore reamed), teeth "
               f"hobbed with a hob {p['diametral_pitch']} DP {p['pressure_angle']:g} deg or cut by wire EDM (tooth profile "
               "speed_pinion_dual_motor.dxf); runout of the tip circle to the bore at most 0.02; gear quality ISO 1328 "
               "class 8 or better. Drill and tap the radial thread after the teeth.",
               f"Hard anodised after the teeth are cut (layer approx. 20 µm, about half of it outward): cut the teeth "
               f"{grow:.2f} thinner (span over {k} teeth {w - grow:.3f} before anodising); bore and thread masked.",
               f"Fitting on the motor shaft 3.175 (Hobbywing QuicRun 3652SL G2): the teeth cover the spur gear "
               f"(4.0 wide) with {(fw - 4.0) / 2:.2f} on both sides; the end of the hub lies 4.5 in front of the face of "
               "the motor (gauge) and reaches 1.5 into the long hole of the dual motor mount. Grub screw on the flat of the "
               "shaft.",
               "Optional part for runs above the top speed of the pinions 47T (Robinson Racing RRP1347). With the speed "
               "pinions the centre driveshaft reaches its critical speed with fully charged packs (12.6 V) and the centre "
               "shaft supports as built: use only with supports of approx. 145 N/mm each or stiffer (not verified)."])


# ------------------------------------------------------------------ layout
def placed_view(d, xdir, bb, scale, left=None, top=None, right=None, bottom=None):
    """View whose paper bounding box touches the given left/top (or right/bottom) edges."""
    v = View(d, xdir, (0, 0), scale=scale)
    x0, y0, x1, y1 = TD.view_box(v, bb)
    dx = (left - x0) if left is not None else (right - x1)
    dy = (top - y1) if top is not None else (bottom - y0)
    return View(d, xdir, (dx, dy), scale=scale)


def layout_3d(bb):
    W, D, H = bb.xlen, bb.ylen, bb.zlen
    s = next((s for s in SCALES if (H + D) * s <= 200 and (W + D) * s <= 305), SCALES[-1])
    F = placed_view((0, -1, 0), (1, 0, 0), bb, s, left=X_LEFT, top=Y_TOP)
    fb = TD.view_box(F, bb)
    T = placed_view((0, 0, 1), (1, 0, 0), bb, s, left=X_LEFT, top=fb[1] - 30)
    S = placed_view((-1, 0, 0), (0, -1, 0), bb, s, left=fb[2] + 38, top=Y_TOP)
    tb = TD.view_box(T, bb)
    sb = TD.view_box(S, bb)
    regions = [(max(tb[2] + 36, 245.0), 74.0, 405.0, min(fb[1], sb[1]) - 22),     # right of the top view
               (max(sb[2] + 30, tb[2] + 36), 74.0, 405.0, 268.0),                 # right of the side view
               (X_LEFT, 26.0, 225.0, tb[1] - 20),                                  # below the top view
               (230.0, 74.0, 405.0, tb[1] - 20)]
    iso = max(regions, key=lambda r: min(r[2] - r[0], r[3] - r[1]))
    return s, {"F": F, "T": T, "S": S}, iso


def layout_flat(bb, rotate, edge_view):
    long_, short = (bb.ylen, bb.xlen) if rotate else (bb.xlen, bb.ylen)
    hmax = 168.0 if edge_view else 201.0
    # 345: the chassis plate with the rear end for the rear splitter (342.4 long) stays at 1:1 (speedrun script: 340)
    s = next((s for s in SCALES if long_ * s <= 345 and short * s <= hmax), SCALES[-1])
    xdir = (0, 1, 0) if rotate else (1, 0, 0)
    h = short * s
    bottom = 74.0 + (hmax - h) / 2 if not edge_view else 80.0
    T = placed_view((0, 0, 1), xdir, bb, s, left=X_LEFT, bottom=bottom)
    views = {"T": T}
    if edge_view:
        tb = TD.view_box(T, bb)
        E = placed_view((1, 0, 0) if rotate else (0, -1, 0), xdir, bb, s, left=X_LEFT, bottom=tb[3] + 30)
        views["E"] = E
    return s, views


# ------------------------------------------------------------------ drawing
def title_rows(cfg, vol, scale, date):
    dens = cfg.get("density")
    mass = f"{vol * dens:.0f} g ({cfg.get('density_txt', 'material')}, {vol:.2f} cm³)" if dens else f"– ({vol:.2f} cm³)"
    return {"title": cfg["title"], "subtitle": f"{cfg['step']} (master geometry), {cfg['folder']}", "grid": [
        [("Drawn", TD.AUTHOR), ("Date", date), ("Drawing number", f"RC-SR-{cfg['number']}, revision A")],
        [("Material", cfg["material"]), ("Quantity", cfg["quantity"]), ("Scale", f"{scale_text(scale)} (A3)")],
        [("General tolerances", cfg["tol"]), ("Mass", mass), ("Units", "mm")],
        [("Edges", cfg["edges"]), ("Threads", "ISO metric, 6H"), ("Projection", "first angle")],
        [("Surface", "Ra 3.2"), ("Model", "STEP = master geometry"), ("Status", cfg["status"])],
    ]}


def note_lines(cfg, has_threads):
    lines = ["The STEP file is the master geometry. Dimensions that are not shown are taken from the model."]
    if cfg.get("frame_note"):
        lines.append(cfg["frame_note"])
    lines.append(f"Material: {cfg['material']}." + (f" {cfg['material_note']}" if cfg.get("material_note") else "") +
                 f" General tolerances: {cfg['tol']}.")
    if has_threads:
        lines.append("Threads ISO metric, tolerance 6H. The model shows the tap drill; thread depth as in the hole table "
                     "(drill depth minus 1.0 for blind holes).")
    lines += cfg.get("notes", [])
    lines.append("Values marked as proposal are confirmed before the order.")
    return lines


def notes_block(ax, cfg, P, has_threads):
    x, y = P
    text(ax, (x, y), "Notes", ha="left", va="top", fs=9, weight="bold")
    y -= 5.0
    for i, s in enumerate(note_lines(cfg, has_threads), 1):
        for j, part in enumerate(textwrap.wrap(s, 112)):
            text(ax, (x + (0 if j == 0 else 4), y), (f"{i}. " if j == 0 else "") + part, ha="left", va="top", fs=7.4)
            y -= 4.0
    return y


HOLE_COLS = [("Id", 10), ("x", 15), ("y", 16), ("z", 13), ("Direction", 40), ("Size", 31), ("Depth", 33), ("Note", 218)]


def section_scale(secs, bb):
    def size(q):
        bx = [TD.view_box(View(sec["d"], sec["x"], (0, 0), scale=q), bb) for sec in secs]
        return sum(b_[2] - b_[0] for b_ in bx) + 50 * (len(secs) - 1), max(b_[3] - b_[1] for b_ in bx)
    q = next((q for q in SCALES if size(q)[0] <= 350 and size(q)[1] <= 190), SCALES[-1])
    return q, size(q)[1]


def find_cutouts(solid, bb):
    """Windows and cutouts of a plate: non-circular inner contours of a section at mid-thickness (edge chamfers do not
    change them). Returns dicts with the id, the bounding box (x0, x1, y0, y1) and the smallest corner radius."""
    zm = (bb.zmin + bb.zmax) / 2
    sec = solid.intersect(cq.Solid.makeBox(bb.xlen + 20, bb.ylen + 20, 0.002, cq.Vector(bb.xmin - 10, bb.ymin - 10, zm - 0.001)))
    cuts = []
    for f in sec.Faces():
        if f.geomType() != "PLANE" or f.normalAt().z < 0.999:
            continue
        for w in f.innerWires():
            es = w.Edges()
            if len(es) == 1 and es[0].geomType() == "CIRCLE":
                continue
            b = w.BoundingBox()
            radii = [e._geomAdaptor().Circle().Radius() for e in es if e.geomType() == "CIRCLE"]
            cuts.append({"box": (b.xmin, b.xmax, b.ymin, b.ymax), "r": min(radii) if radii else None})
    cuts.sort(key=lambda c: (round(c["box"][2], 1), round(c["box"][0], 1)))
    for i, c in enumerate(cuts, 1):
        c["id"] = f"W{i}"
    return cuts


def cutout_rows(cuts):
    return [(c["id"], f"{c['box'][0]:+.2f}", f"{c['box'][1]:+.2f}", f"{c['box'][2]:+.2f}", f"{c['box'][3]:+.2f}",
             f"{c['box'][1] - c['box'][0]:.2f} x {c['box'][3] - c['box'][2]:.2f}",
             f"R{c['r']:.2f}" if c["r"] else "–", "through") for c in cuts]


def draw_cutout(ax, V, c, dims=True):
    """Label and size of a window or cutout in a view from above."""
    x0m, x1m, y0m, y1m = c["box"]
    A, B = V.P((x0m, y0m, 0)), V.P((x1m, y1m, 0))
    px0, px1, py0, py1 = min(A[0], B[0]), max(A[0], B[0]), min(A[1], B[1]), max(A[1], B[1])
    text(ax, ((px0 + px1) / 2, (py0 + py1) / 2), c["id"], va="center", fs=8, weight="bold")
    if not dims:
        return
    if px1 - px0 > 6:
        linear(ax, (px0, py0), (px1, py0), "h", py0 + 4 if py1 - py0 > 14 else py0 - 4, f"{(px1 - px0) / V.s:.2f}",
               inside=(px1 - px0) > 12, shift=0 if (px1 - px0) > 12 else 8)
    if py1 - py0 > 6:
        linear(ax, (px0, py0), (px0, py1), "v", px0 + 4 if px1 - px0 > 14 else px0 - 4, f"{(py1 - py0) / V.s:.2f}",
               inside=(py1 - py0) > 12, shift=0 if (py1 - py0) > 12 else 8, tside="r" if px1 - px0 > 14 else "l")


def in_detail(cfg, c):
    x0m, x1m, y0m, y1m = c["box"]
    return any(d["box"][0] <= x0m and x1m <= d["box"][1] and d["box"][2] <= y0m and y1m <= d["box"][3]
               for d in cfg.get("details", []))


CUT_COLS = [("Id", 10), ("x from", 18), ("x to", 18), ("y from", 18), ("y to", 18), ("Size (x by y)", 32),
            ("Corner radius", 26), ("Depth", 236)]


def draw_sheet1(cfg, solid, bb, rows, tb, n_sheets):
    flat = cfg.get("flat", False)
    if flat:
        s, views = layout_flat(bb, cfg.get("rotate", False), cfg.get("edge_view", False))
        iso = None
    else:
        s, views, iso = layout_3d(bb)
    fig, ax = TD.sheet(tb, 1, n_sheets)
    for k, V in views.items():
        TD.draw_view(ax, solid, V)
    boxes = {k: TD.view_box(V, bb) for k, V in views.items()}
    names = {"F": "Front view (from -y)", "T": "Top view" if not flat else f"View from above (t = {bb.zlen:.1f})",
             "S": "Side view (from the left, -x)", "E": "Edge view"}
    for k, (x0, y0, x1, y1) in boxes.items():
        if k in ("F", "S", "E"):
            view_label(ax, ((x0 + x1) / 2, y1 + 16), names[k])
        else:
            n_above = sum(1 for d_ in cfg.get("dims", []) if d_[0] == k and d_[4] == "above")       # room for dimensions above
            ly = y1 + 14 + 9 * n_above
            text(ax, (24, ly if ly < 280 else y0 - 12), names[k], fs=TD.LABEL_FS, ha="left", weight="bold")
    if flat:
        T = views["T"]
        x0, y0, x1, y1 = boxes["T"]
        if cfg.get("rotate"):
            linear(ax, T.P((0, bb.ymin, 0)), T.P((0, bb.ymax, 0)), "h", y1 + 8, f"{bb.ylen:.2f}")
            linear(ax, T.P((bb.xmax, bb.ymin, 0)), T.P((bb.xmin, bb.ymin, 0)), "v", x0 - 9, f"{bb.xlen:.2f}")
        else:
            linear(ax, T.P((bb.xmin, bb.ymin, 0)), T.P((bb.xmax, bb.ymin, 0)), "h", y0 - 8, f"{bb.xlen:.2f}")
            linear(ax, T.P((bb.xmax, bb.ymin, 0)), T.P((bb.xmax, bb.ymax, 0)), "v", x1 + 9, f"{bb.ylen:.2f}", tside="r")
        if cfg.get("end_labels"):                       # below the view, or in its upper corners if there is no room
            ly, va = (y0 - 6, "top") if y0 - 16 > 74 else (y1 - 2, "top")
            text(ax, (x0 + (0 if va == "top" and ly < y0 else 2), ly), cfg["end_labels"][0], ha="left", va=va, fs=8, color="0.3")
            text(ax, (x1 - (0 if ly < y0 else 2), ly), cfg["end_labels"][1], ha="right", va=va, fs=8, color="0.3")
        if "E" in views:
            E = views["E"]
            ex0 = boxes["E"][0]
            linear(ax, E.P((bb.xmin, bb.ymin, bb.zmin)), E.P((bb.xmin, bb.ymin, bb.zmax)), "v", ex0 - 6, f"{bb.zlen:.2f}",
                   inside=False, shift=6)
    else:
        F, T, S = views["F"], views["T"], views["S"]
        fx0, fy0, fx1, fy1 = boxes["F"]
        linear(ax, F.P((bb.xmin, 0, bb.zmin)), F.P((bb.xmax, 0, bb.zmin)), "h", fy0 - 8, f"{bb.xlen:.2f}")
        linear(ax, F.P((bb.xmin, 0, bb.zmin)), F.P((bb.xmin, 0, bb.zmax)), "v", fx0 - 9, f"{bb.zlen:.2f}")
        tx0, ty0, tx1, ty1 = boxes["T"]
        linear(ax, T.P((bb.xmax, bb.ymin, 0)), T.P((bb.xmax, bb.ymax, 0)), "v", tx1 + 9, f"{bb.ylen:.2f}", tside="r")
        sy0 = boxes["S"][1]
        linear(ax, S.P((0, bb.ymax, bb.zmin)), S.P((0, bb.ymin, bb.zmin)), "h", sy0 - 8, f"{bb.ylen:.2f}")
        origin_P = T.P((0, 0, 0))
        if tx0 - 1 <= origin_P[0] <= tx1 + 1 and ty0 - 1 <= origin_P[1] <= ty1 + 1:
            TD.origin_mark(ax, origin_P)
    for k, V in views.items():                             # holes seen as circles: centre marks and labels
        items = []
        for r in rows:
            h = r["hole"]
            if abs(h["d"] @ V.d) > 0.99:
                Pc = V.P(r["P"])
                centre_mark(ax, Pc, h["dia"] / 2 * V.s)
                items.append((Pc, r["id"]))
        if not items:
            continue
        x0, y0, x1, y1 = boxes[k]
        if cfg.get("label_names"):
            for Pc, lab in items:
                text(ax, (Pc[0] + 1.6, Pc[1] + 1.4), lab, ha="left", va="bottom", fs=6.3, color="0.15")
        else:
            TD.place_balloons(ax, items, ((x0 + x1) / 2, (y0 + y1) / 2), dist=7.0, avoid=[P for P, _ in items])
    if flat:                                               # windows and cutouts: label and size in the view
        for c in find_cutouts(solid, bb):
            draw_cutout(ax, views["T"], c, dims=not in_detail(cfg, c))
    for k, V in views.items():                             # angles of the slanted straight edges (unless given in the notes)
        if k != "E" and cfg.get("auto_angles", True):
            TD.auto_angles(ax, solid, V)
    for r in rows:                                         # tilted holes: label in the view closest to their axis
        h = r["hole"]
        if all(abs(h["d"] @ V.d) <= 0.99 for V in views.values()) and not any(abs(abs(c) - 1) < 1e-3 for c in h["d"]):
            k = min(views, key=lambda q: abs(h["d"] @ views[q].d))
            TD.place_balloons(ax, [(views[k].P(r["P"]), r["id"])], ((boxes[k][0] + boxes[k][2]) / 2, boxes[k][3] + 20))
    used = {("F", "below"): 1, ("F", "left"): 1, ("T", "right"): 1, ("S", "below"): 1, ("T", "above"): 1,
            ("T", "left"): 1, ("T", "below"): 1 if (flat and not cfg.get("rotate")) else 0}
    for vk, p1, p2, axis, side, label in cfg.get("dims", []):
        V, (x0, y0, x1, y1) = views[vk], boxes[vk]
        n = used.get((vk, side), 0)
        at = {"below": y0 - 8 * (n + 1), "above": y1 + 8 * (n + 1), "left": x0 - 9 * (n + 1), "right": x1 + 9 * (n + 1)}[side]
        used[(vk, side)] = n + 1
        val = label or f"{np.linalg.norm(np.asarray(p2, float) - np.asarray(p1, float)):.2f}"
        linear(ax, V.P(p1), V.P(p2), axis, at, val, tside="r" if side == "right" else "l")
    for vk, p3, label, off in cfg.get("view_callouts", []):
        Pf = views[vk].P(p3)
        leader(ax, Pf, Pf + np.asarray(off, float), label, ha="left" if off[0] >= 0 else "right")
    if iso and (iso[2] - iso[0]) > 60 and (iso[3] - iso[1]) > 50:
        TD.iso_inset_solid(fig, solid, [iso[0] / A3[0], iso[1] / A3[1], (iso[2] - iso[0]) / A3[0], (iso[3] - iso[1]) / A3[1]],
                           cfg.get("iso_azim", -55))
        text(ax, ((iso[0] + iso[2]) / 2, iso[1] - 4), "Isometric view (not to scale)", fs=8, color="0.3")
    text(ax, (24, 14), "Dimensions in mm. Dimensions that are not shown are taken from the STEP model. Hole sizes, threads "
         f"and depths: hole table on sheet {n_sheets}.", ha="left", va="bottom", fs=7.5)
    return fig, s


def draw_detail(fig, solid, rows, det, xdir, left, top, label_names, cuts=()):
    """Detail view (enlarged region of the view from above): its own axes clip the drawing to the region."""
    xa, xb, ya, yb = det["box"]
    q = det["scale"]
    V = View((0, 0, 1), xdir, (0, 0), scale=q)
    cs = np.array([V.P((x, y, 0)) for x in (xa, xb) for y in (ya, yb)])
    w, h = np.ptp(cs[:, 0]), np.ptp(cs[:, 1])
    V = View((0, 0, 1), xdir, (left - cs[:, 0].min(), top - h - cs[:, 1].min()), scale=q)
    axd = fig.add_axes([left / A3[0], (top - h) / A3[1], w / A3[0], h / A3[1]])
    axd.set_xlim(left, left + w)
    axd.set_ylim(top - h, top)
    axd.set_aspect("equal")
    axd.axis("off")
    TD.draw_view(axd, solid, V)
    for r in rows:
        if abs(r["hole"]["d"] @ V.d) > 0.99:
            Pc = V.P(r["P"])
            if left <= Pc[0] <= left + w and top - h <= Pc[1] <= top:
                centre_mark(axd, Pc, r["hole"]["dia"] / 2 * q)
                text(axd, (Pc[0] + 1.8, Pc[1] + 1.6), r["id"], ha="left", va="bottom", fs=7.2, color="0.15")
    for c in cuts:
        if xa <= c["box"][0] and c["box"][1] <= xb and ya <= c["box"][2] and c["box"][3] <= yb:
            draw_cutout(axd, V, c)
    return (left, top - h, left + w, top)


def draw_sections(fig, ax, solid, bb, rows, cfg, secs, ss):
    """Sections and detail views, left to right in rows from the top of the sheet; returns the lowest paper y."""
    items = [("sec", s_) for s_ in secs] + [("det", d_) for d_ in cfg.get("details", [])]
    xcur, ytop, y_low = 40.0, 262.0, 262.0
    xdir = (0, 1, 0) if cfg.get("rotate") else (1, 0, 0)
    for kind, it in items:
        if kind == "sec" and it.get("clip"):
            w = (it["clip"][1] - it["clip"][0]) * it["scale"]
        elif kind == "sec":
            V0 = View(it["d"], it["x"], (0, 0), scale=ss)
            bx = TD.view_box(V0, bb)
            w = bx[2] - bx[0]
        else:
            V0 = View((0, 0, 1), xdir, (0, 0), scale=it["scale"])
            cs = np.array([V0.P((x, y, 0)) for x in it["box"][:2] for y in it["box"][2:]])
            w = np.ptp(cs[:, 0])
        if xcur + w > 405 and xcur > 40:
            xcur, ytop = 40.0, y_low - 24
        if kind == "sec" and it.get("clip"):              # partial section: own axes clip it to the region
            ua, ub, va, vb = it["clip"]
            q = it["scale"]
            V = View(it["d"], it["x"], (xcur - q * ua, ytop - q * vb), scale=q)
            x0, y0, x1, y1 = xcur, ytop - (vb - va) * q, xcur + (ub - ua) * q, ytop
            axd = fig.add_axes([x0 / A3[0], y0 / A3[1], (x1 - x0) / A3[0], (y1 - y0) / A3[1]])
            axd.set_xlim(x0, x1)
            axd.set_ylim(y0, y1)
            axd.set_aspect("equal")
            axd.axis("off")
            TD.draw_section(axd, solid, V, np.asarray(it["point"], float))
            ax.add_patch(TD.plt.Rectangle((x0 - 2, y0 - 2), x1 - x0 + 4, y1 - y0 + 4, fill=False, lw=TD.THIN, ls="--", zorder=8))
            view_label(ax, ((x0 + x1) / 2, y1 + 6), it["title"] + f" ({scale_text(q)})")
        elif kind == "sec":
            V = placed_view(it["d"], it["x"], bb, ss, left=xcur, top=ytop)
            TD.draw_section(ax, solid, V, np.asarray(it["point"], float))
            x0, y0, x1, y1 = TD.view_box(V, bb)
            view_label(ax, ((x0 + x1) / 2, y1 + 8), it["title"] + f" ({scale_text(ss)})")
        if kind == "sec":
            for p0, p1 in it.get("axes", []):
                centre_line(ax, V.P(p0), V.P(p1))
            for p0, p1, axis, off, txt in it.get("dims", []):
                Q0, Q1 = V.P(p0), V.P(p1)
                k = 1 if axis == "h" else 0
                at = (min(Q0[k], Q1[k]) + off) if off < 0 else (max(Q0[k], Q1[k]) + off)
                linear(ax, Q0, Q1, axis, at, txt, tside="r" if (axis == "v" and off > 0) else "l")
            for p3, txt, off in it.get("callouts", []):
                Pf = V.P(p3)
                if it.get("labels_right"):                  # labels in a column right of the view (mirrored parts)
                    leader(ax, Pf, np.array([x1 + 10.0, Pf[1] + off[1]]), txt, ha="left")
                else:
                    leader(ax, Pf, Pf + np.asarray(off, float), txt, ha="left" if off[0] >= 0 else "right")
        else:
            x0, y0, x1, y1 = draw_detail(fig, solid, rows, it, xdir, xcur, ytop, cfg.get("label_names"),
                                         find_cutouts(solid, bb) if cfg.get("flat") else ())
            ax.add_patch(TD.plt.Rectangle((x0 - 2, y0 - 2), x1 - x0 + 4, y1 - y0 + 4, fill=False, lw=TD.THIN, ls="--", zorder=8))
            view_label(ax, ((x0 + x1) / 2, y1 + 5), it["title"] + f" ({scale_text(it['scale'])})")
        xcur = x1 + it.get("gap_after", 45)
        y_low = min(y_low, y0)
    return y_low


def draw_part(cfg, date):
    solid = cq.importers.importStep(f"{cfg['folder']}/{cfg['step']}").val()
    if cfg.get("frame") is not None:
        solid = TD.to_frame(solid, *cfg["frame"])
    bb = solid.BoundingBox()
    vol = solid.Volume() / 1000
    holes = TD.find_holes(solid, cfg.get("max_hole_d", 6.5))
    table, rows = TD.hole_rows_generic(holes, names=cfg.get("names"), use=cfg.get("hole_note"),
                                       centroid=np.array(solid.Center().toTuple()))
    has_threads = any(r[5].startswith("M") for r in table)
    secs = cfg.get("sections", [])
    dets = cfg.get("details", [])
    cuts = find_cutouts(solid, bb) if cfg.get("flat") else []
    table_h = (len(table) + 1) * 4.6 + 14 + ((len(cuts) + 1) * 4.6 + 14 if cuts else 0)
    notes_h = 4.0 * sum(len(textwrap.wrap(s, 112)) for s in note_lines(cfg, has_threads)) + 16
    full = [s_ for s_ in secs if not s_.get("clip")]
    ss, sec_h = section_scale(full, bb) if full else (2.0, 0.0)
    for s_ in secs:
        if s_.get("clip"):
            sec_h = max(sec_h, (s_["clip"][3] - s_["clip"][2]) * s_["scale"])
    for d_ in dets:
        sec_h = max(sec_h, (d_["box"][1] - d_["box"][0] if cfg.get("rotate") else d_["box"][3] - d_["box"][2]) * d_["scale"])
    if secs and dets:
        sec_h += 24 + max((d_["box"][1] - d_["box"][0] if cfg.get("rotate") else d_["box"][3] - d_["box"][2]) * d_["scale"]
                          for d_ in dets)
    n_sheets = 3 if cfg.get("sheets") == 3 or ((secs or dets) and sec_h + 30 + table_h + notes_h > 255) else 2
    s = layout_flat(bb, cfg.get("rotate", False), cfg.get("edge_view", False))[0] if cfg.get("flat") else layout_3d(bb)[0]
    tb = title_rows(cfg, vol, s, date)
    fig1, s = draw_sheet1(cfg, solid, bb, rows, tb, n_sheets)
    figs = [fig1]
    fig, ax = TD.sheet(tb, 2, n_sheets)
    figs.append(fig)
    y_table = 275.0
    if secs or dets:
        y_low = draw_sections(fig, ax, solid, bb, rows, cfg, secs, ss)
        if n_sheets == 3:
            fig, ax = TD.sheet(tb, 3, n_sheets)
            figs.append(fig)
        else:
            y_table = y_low - 16 - cfg.get("section_gap", 0)
    text(ax, (24, y_table + 3), "Holes (x, y, z of the start point in the drawing frame; O: origin of the drawing frame)",
         ha="left", fs=8, weight="bold")
    y_end = TD.hole_table(ax, 24, y_table, table, cols=HOLE_COLS) if table else y_table - 6
    if cuts:
        text(ax, (24, y_end - 8), "Windows and cutouts (inner contours of the plate; x, y in the drawing frame)",
             ha="left", fs=8, weight="bold")
        y_end = TD.hole_table(ax, 24, y_end - 11, cutout_rows(cuts), cols=CUT_COLS)
    notes_block(ax, cfg, (24, min(y_end - 10, max(150.0, 14 + notes_h))), has_threads)
    pdf = f"{cfg['folder']}/{cfg['stem']}_technical_drawing.pdf"
    TD.save(figs, pdf, f"{cfg['folder']}/{cfg['stem']}_technical_drawing")
    return pdf, s, table, n_sheets


# ------------------------------------------------------------------ readme per directory
FOLDERS = {
    "cad/dual_motor/chassis_plate": ("Chassis plate for the dual motor setup: technical drawing", "../../../docs/chassis_plate.md"),
    "cad/dual_motor/motor_mount": ("Dual motor mount: technical drawing", "../../../docs/motor_mount.md"),
    "cad/dual_motor/battery_tray": ("Battery trays for the dual motor setup: technical drawing", "../../../docs/battery_tray.md"),
    "cad/dual_motor/front_splitter": ("Front splitter for the dual motor setup: technical drawings",
                                      "../../../docs/front_splitter.md"),
    "cad/dual_motor/rear_splitter": ("Rear splitter for the dual motor setup: technical drawings",
                                     "../../../docs/rear_splitter.md"),
    "cad/dual_motor/shaft_support": ("Centre shaft supports for the dual motor setup: technical drawing",
                                     "../../../docs/shaft_support.md"),
    "cad/dual_motor/speed_pinion": ("Speed pinion 52T for the dual motor setup: technical drawing",
                                    "../../../docs/motor_mount.md"),
    "cad/dual_motor/top_brace": ("Top brace for the dual motor setup: technical drawing", "../../../docs/top_brace.md"),
    "cad/dual_motor/fan_holder": ("Fan holder for the dual motor setup: technical drawing", "../../../docs/fan_holder.md"),
}
SHEET_TEXT = {1: "views, main dimensions, labels of the holes",
              2: "sections and detail views, hole table and notes",
              3: "hole table and notes"}
# extra rows of the file table of a directory readme
FOLDER_EXTRA = {
    "cad/dual_motor/chassis_plate": [
        "| `chassis_plate_dual_motor.stl` | Mesh of the part |",
        "| `chassis_plate_dual_motor.dxf` | Outline, windows and holes for the order (2D milling) |",
        "| `chassis_plate_dual_motor_geometry.json` | Geometry data: outline, cutouts, holes, thickness, countersinks |"],
    "cad/dual_motor/motor_mount": [
        "| `dual_motor_mount.stl` | Mesh of the part |",
        "| `dual_motor_mount_without_fins.stl` | Mesh of the variant without the cooling fins |",
        "| Cap of the motor mount | Unchanged speedrun part: drawing in [`cad/generic_parts/motor_mount`]"
        "(https://github.com/kleinnconrad/prototyping.rc.speedrun/blob/main/cad/generic_parts/motor_mount/readme.md) "
        "of the speedrun repository |"],
    "cad/dual_motor/battery_tray": [
        "| `battery_tray_dual_motor_left.stl` | Mesh of the left tray |",
        "| `battery_tray_dual_motor_right.step`, `.stl` | Right tray in the assembly position: the same plate turned over |",
        "| `battery_tray_dual_motor.dxf` | Outline, slots and holes for the order (2D milling), 2 pieces |",
        "| `battery_tray_dual_motor_geometry.json` | Geometry data of the left tray: outline, slots, holes, thickness |",
        "| `battery_tray_dual_motor_parameters.json` | Parameters of the trays with their sources |"],
    "cad/dual_motor/front_splitter": [
        "| `front_splitter_dual_motor_plate.stl`, `front_splitter_dual_motor_mounting_plate.stl` | Meshes of the plates |",
        "| `front_splitter_dual_motor_plate.dxf`, `front_splitter_dual_motor_mounting_plate.dxf` | Outlines and holes for "
        "the order (2D milling) |",
        "| `front_splitter_dual_motor_plate_geometry.json`, `front_splitter_dual_motor_mounting_plate_geometry.json` | "
        "Geometry data of the plates |",
        "| `front_splitter_dual_motor_parameters.json` | Parameters of the front splitter with their sources |"],
    "cad/dual_motor/rear_splitter": [
        "| `rear_splitter_dual_motor_plate.stl`, `rear_splitter_dual_motor_mounting_plate.stl` | Meshes of the plates |",
        "| `rear_splitter_dual_motor_plate.dxf`, `rear_splitter_dual_motor_mounting_plate.dxf` | Outlines and holes for "
        "the order (2D milling) |",
        "| `rear_splitter_dual_motor_plate_geometry.json`, `rear_splitter_dual_motor_mounting_plate_geometry.json` | "
        "Geometry data of the plates |",
        "| `rear_splitter_dual_motor_parameters.json` | Parameters of the rear splitter with their sources |"],
    "cad/dual_motor/shaft_support": [
        "| `shaft_support_dual_motor_1.stl` | Mesh of the support (3D print, 2 pieces) |",
        "| `shaft_support_dual_motor_2.step`, `.stl` | Support 2: the same part between the ESCs and the servo mount (assembly position) |",
        "| `shaft_support_dual_motor_sleeve_half.step`, `.stl` | One half of the split sleeve (4 halves for 2 supports) |",
        "| `shaft_support_dual_motor_parameters.json` | Parameters of the supports with their sources |"],
    "cad/dual_motor/speed_pinion": [
        "| `speed_pinion_dual_motor.stl` | Mesh of the part |",
        "| `speed_pinion_dual_motor.dxf` | Tooth profile in the outer face of the teeth (wire EDM) |",
        "| `speed_pinion_dual_motor_parameters.json` | Parameters of the speed pinion with their sources |"],
    "cad/dual_motor/top_brace": [
        "| `top_brace_dual_motor.stl` | Mesh of the part |",
        "| `top_brace_dual_motor.dxf` | Outline, obround cutout and holes for the order (2D milling) |",
        "| `top_brace_dual_motor_geometry.json` | Geometry data: outline, cutout, holes, thickness |",
        "| `top_brace_dual_motor_parameters.json` | Parameters of the top brace with their sources |"],
    "cad/dual_motor/fan_holder": [
        "| `fan_holder_dual_motor.stl` | Mesh of the part |",
        "| `fan_holder_dual_motor.dxf` | Outline, openings and holes for the order (2D milling) |",
        "| `fan_holder_dual_motor_geometry.json` | Geometry data: outline, openings, holes, thickness |",
        "| `fan_holder_dual_motor_parameters.json` | Parameters of the fan holder with their sources |"],
}


def anchor(title):
    s = "".join(c for c in title.lower() if c.isalnum() or c in " -_")
    return s.replace(" ", "-")


def write_readmes(results):
    """readme.md per directory: the sheets of each part, generated from the part definitions."""
    for folder, (title, link) in FOLDERS.items():
        items = [(cfg, r) for cfg, r in results if cfg["folder"] == folder]
        if not items:
            continue
        lines = [f"# {title}", "", "## Table of contents", "* [Overview](#overview)"]
        lines += [f"* [{cfg['title']}](#{anchor(cfg['title'])})" for cfg, _ in items]
        lines += ["* [Files](#files)", "* [Generating the drawings](#generating-the-drawings)"]
        lines += ["", "## Overview",
                  "* Technical drawings for manufacturing. The views and sections are projected from the STEP files (hidden "
                  "line removal); the hole table is read from the STEP files.",
                  "* The STEP file is the master geometry. Dimensions that are not shown on the drawing are taken from the model.",
                  "* Format: A3 landscape, first angle projection, scale per part (title block). The PDF files are for printing "
                  "and for the order, the PNG files show the sheets on this page.",
                  f"* Description, sources and check results of the parts: [dual motor setup]({link}).",
                  "* This page is generated by `scripts/cad/generate_technical_drawings.py`."]
        for cfg, (pdf, s, table, n) in items:
            lines += ["", f"## {cfg['title']}",
                      f"Material: {cfg['material']}. Quantity: {cfg['quantity']}. Status: {cfg['status']}. Scale of the views: "
                      f"{scale_text(s)}. {len(table)} holes in the hole table."]
            extra = " and ".join(w for w, on in (("sections", cfg.get("sections")), ("detail views", cfg.get("details"))) if on)
            for k in range(1, n + 1):
                txt = SHEET_TEXT[3 if (k == 2 and n == 2 and not extra) else k]
                if k == 2 and extra:
                    txt = extra + ("" if n == 3 else ", hole table and notes")
                lines += ["", f"**Sheet {k}:** {txt}", "",
                          f"![{cfg['title']}, technical drawing, sheet {k}]({cfg['stem']}_technical_drawing_sheet_{k}.png)"]
        lines += ["", "## Files", "| File | Content |", "|:---|:---|"]
        for cfg, (pdf, s, table, n) in items:
            pngs = ", ".join(f"`{cfg['stem']}_technical_drawing_sheet_{k}.png`" for k in range(1, n + 1))
            lines += [f"| `{cfg['stem']}_technical_drawing.pdf` | {cfg['title']}: technical drawing, {n} sheets A3 |",
                      f"| {pngs} | The sheets as images (150 dpi) |",
                      f"| `{cfg['step']}` | Master geometry of the part |"]
        lines += FOLDER_EXTRA.get(folder, [])
        lines += ["", "## Generating the drawings",
                  "The drawings are generated from the STEP files (from the root directory of the repository; packages "
                  "cadquery and matplotlib). After a change of a part, its generator runs first, then:", "", "```bash",
                  "python scripts/cad/generate_technical_drawings.py", "```", "",
                  "The option `--part` generates the drawings of the given parts (keys separated by commas: " +
                  ", ".join(f"`{cfg['key']}`" for cfg, _ in items) + "), the option `--date` sets the date in the title block."]
        with open(f"{folder}/readme.md", "w", encoding="utf-8") as f:
            f.write("\n".join(lines) + "\n")


def main():
    parser = argparse.ArgumentParser(description="Technical drawings of the parts of the dual motor setup.")
    parser.add_argument("--part", help="keys of the parts, separated by commas (default: all)")
    parser.add_argument("--date", default=datetime.date.today().isoformat())
    args = parser.parse_args()
    keys = set(args.part.split(",")) if args.part else None
    cfgs = parts()
    results = []
    for cfg in cfgs:
        if keys and cfg["key"] not in keys:
            continue
        res = draw_part(cfg, args.date)
        results.append((cfg, res))
        print(f"{cfg['key']}: scale {scale_text(res[1])}, {len(res[2])} holes, {res[3]} sheets -> {res[0]}")
    done = {cfg["key"] for cfg, _ in results}               # readme of a directory only if all of its parts are drawn
    complete = [(cfg, r) for cfg, r in results if all(c["key"] in done for c in cfgs if c["folder"] == cfg["folder"])]
    write_readmes(complete)
    print("wrote the readme files of the directories:", sorted({cfg["folder"] for cfg, _ in complete}))


if __name__ == "__main__":
    main()
