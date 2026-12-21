"""Dual motor setup: dual motor mount and chassis plate with a second motor window on the left side, assembly and checks.

* Dual motor mount: the verified motor mount of the speedrun chassis (scripts/cad/generate_driveshaft.py) made
  symmetric: the tall part with the long holes of the motor shaft and of the motor screws on both sides of the bearing
  seat; the hook beside the bearing seat is replaced by the mirrored tall part. Plate 6.0 mm at y = 59.48 to 65.48 mm,
  bearing seat and cap unchanged. Threads M3 from below on H09, H10 and a new hole H37 (H09 mirrored). Aluminium:
  6082-T6 recommended (owner, 2026-12-21; the part was designed in 7075, the stiffness is the same).
  Cooling fins toward End B (owner, 2026-12-21, as on the original mount): horizontal grooves milled into the face
  toward End B over the whole width, the 4 rows in the height of the long holes of the motor shafts go through them;
  no material is added.
* Chassis plate: speedrun chassis plate (wide) with the longer motor window, shortened so that it ends 3.0 mm beyond
  the motors 3652 (owner, 2026-12-19), plus the mirrored motor window on the left side (-x) and the new hole H37. The holes H12 and H15 lie in the new window; the holes H11 and H14 keep a thin
  wall only and their countersinks open into the window: these 4 holes are closed. The holes H13, H16 and H20 (owner,
  2026-12-15) and H18, H19, H22 and H23 (owner, 2026-12-19) are not used in the dual motor setup and are closed as well. Carbon plate 3.0 mm (owner,
  2026-12-15; the speedrun plate is aluminium 6082, 2.0 mm): the top face stays at z = 2.0, the bottom face lies at
  z = -1.0, so all parts on the plate keep their positions. Holes H38 to H45 for the 2 battery trays on the outer
  parts of the plate (generate_battery_trays_dual_motor.py), holes H46 to H49 for the 2 centre shaft supports
  (generate_shaft_support_dual_motor.py). Rear end (owner, 2026-12-19): extended beyond the lower bulkhead End B with
  the shape of the front end, holes H50 to H52 (H34 to H36 mirrored) for the mounting plate of the rear splitter
  (generate_rear_splitter_dual_motor.py).
* Top brace (owner, 2026-12-20): carbon 3.0 mm with the new hole B16 (generate_top_brace_dual_motor.py) instead of the
  speedrun top brace (2.0 mm); fan holder on it (carbon 2.0 mm, a 30 mm fan over each motor;
  generate_fan_holder_dual_motor.py).
* 2 motors Hobbywing QuicRun 3652SL G2 4000KV (simple bodies: can 36 x 52 mm, shaft 3.175 mm;
  specs/electronics/brushless_combo)
  with pinions 47T 48DP (Robinson Racing RRP1347; simplified tooth profile as the spur gear) on the spur gear 64T Kimbrough KIM300 (plastic; the
  spur gear 72T of the speedrun assembly is replaced; specs/mechanics/spec_gearing.yaml): standard centre distance
  plus a backlash of 0.15 mm, motor axes on the height of the pinion axis.

Outputs (below cad/dual_motor, or the root folder given with --root; paths.py):
* motor_mount/dual_motor_mount_without_fins.step / .stl: variant without the cooling fins (owner, 2026-12-21: much
  cheaper to manufacture), otherwise identical, in the same coordinates
* motor_mount/dual_motor_mount.step / .stl: dual motor mount in the part coordinates of the motor mount (x = 0 pinion
  axis, y = 0 middle of the plate of the mount, z = 0 bottom face of the mount)
* chassis_plate/chassis_plate_dual_motor.step / .stl / .dxf (2D milling) and _geometry.json: chassis plate in the
  coordinates of the chassis plate
* assembly/dual_motor_assembly.step: assembly of the speedrun chassis (cad/assembly/speedrun_chassis_T410R.step) with
  the chassis plate, the dual motor mount instead of the motor mount, the spur gear 64T instead of the spur gear 72T,
  the 2 motors, motor shafts and pinions and the
  front splitter of the dual motor setup (generate_front_splitter_dual_motor.py) instead of the speedrun splitter, the
  rear splitter (generate_rear_splitter_dual_motor.py) and
  the centre shaft support of the dual motor setup (generate_shaft_support_dual_motor.py) instead of the speedrun
  support, the top brace of the dual motor setup (generate_top_brace_dual_motor.py) instead of the speedrun top brace
  and the fan holder with the 2 fans (generate_fan_holder_dual_motor.py)
* docs/dual_motor_drawing.png (in the root directory of the repository, or in the folder given with --docs; not a
  CAD model): dual motor mount and chassis plate with the check results (renders of the car: render_dual_motor.py)

The script checks the new and changed parts for interference with all parts of the assembly and reports clearances.

Usage (from the root directory of the repository):
    python scripts/dual_motor/generate_dual_motor.py [--root <folder>] [--no-picture]

Requires the packages cadquery and matplotlib.
"""
import argparse
import json
import math
import os
import sys
import textwrap
import time

import numpy as np
import cadquery as cq

sys.path.insert(0, os.path.abspath("scripts/cad"))
import palette as P  # noqa: E402
from generate_bulkhead_lower import box, cyl_y, cyl_z, load_params  # noqa: E402
from generate_driveshaft import (LOWER, PARAMS, PLATE_T, INCH, layout, motor_axis_range,  # noqa: E402
                                 motor_mount_cap_solid, motor_mount_solid, mount_outline, section_polys,
                                 spur_gear_solid)
from generate_solid import contour_samples, plate_solid  # noqa: E402
from generate_dxf import build_dxf  # noqa: E402
import paths as PA  # noqa: E402

ASSEMBLY = "cad/assembly/speedrun_chassis_T410R.step"
# battery of the speedrun car with its tray and straps: not part of the dual motor setup, which has 2 battery trays
# on the outer parts (generate_battery_trays_dual_motor.py)
BUILD_BATTERY = ("battery", "speedrun_battery_tray", "velcro")
PLATE_GEOM = "cad/speedrun_parts/chassis/chassis_plate_speedrun_wide_motor10/chassis_plate_speedrun_wide_motor10_geometry.json"
SPUR_TEETH = 64                         # spur gear 64T Kimbrough KIM300 (owner, 2026-12-16; spec_gearing.yaml)
PINION_TEETH = 47                       # 47T (RRP1347) on 64T, ratio 1.36 (owner, 2026-12-18; spec_gearing.yaml)
PINION_FACE = 6.0                       # face width of the pinion (assumed)
PINION_HUB = (14.0, 1.8)                # hub of the pinion with the set screw: diameter, length (assumed)
BACKLASH = 0.15                         # centre distance above the standard value (the simplified teeth are clear)
MOTOR_D, MOTOR_L, MOTOR_SHAFT = 36.0, 52.0, 3.175     # Hobbywing QuicRun 3652SL G2 4000KV (spec_brushless_combo.yaml)
MOTOR_SHAFT_LEN = 15.0                  # length of the motor shaft from the face of the motor (3652SL G2)
MOTOR_NAME = "motor 3652SL"
NEW_HOLE = {"id": "H37", "x": -45.333, "y": 62.475}   # H09 mirrored
CLOSED_HOLES = ("H11", "H12", "H14", "H15")       # in or beside the new motor window
# not used in the dual motor setup: closed. H13, H16, H20: owner, 2026-12-15. H18, H19, H22, H23: owner, 2026-12-19 (H22
# and H23 carried the battery tray of the speedrun car, which the dual motor setup does not have).
UNUSED_HOLES = ("H13", "H16", "H18", "H19", "H20", "H22", "H23")
# holes of the 2 battery trays on the outer parts (battery_tray_dual_motor_parameters.json): left tray H38 to H41,
# right tray H42 to H45 (mirrored); at the 2 ends of each tray (screws through washers and the tray plate, hex nuts
# on the tray plate). Carbon plates with 2 straps that cross (owner, 2026-12-20): the holes lie 7.5 mm beyond the ends
# of the battery (y = 105.8 to 201.8), 3.6 mm further out than with the 3D printed trays (y = 101.9 and 205.7), so that
# the slots of the lengthwise strap lie between the battery and the holes. x is unchanged.
# Owner (2026-12-15): the trays as far toward End A as possible without touching the steering. The slanted front edge
# of the earlier outline (that of the speedrun plate) limited them first (outer front corner of the tray 1.0 mm from
# the edge); the larger outline (2026-12-16) leaves the trays in place. 0.6 mm further out than centred between the ESC
# and the plate edge, so the right tray and its straps clear the servo mount.
TRAY_HOLES_X, TRAY_HOLES_Y = (72.1, 88.1), (98.3, 209.3)
BATTERY_HOLES = [{"id": f"H{38 + 4 * k + j}", "x": sx * xh, "y": yh}
                 for k, sx in enumerate((-1, 1))
                 for j, (yh, xh) in enumerate((y, x) for y in TRAY_HOLES_Y for x in TRAY_HOLES_X)]
# holes of the 2 centre shaft supports (shaft_support_dual_motor_parameters.json, supports): on the line of the closed
# holes H13 and H16 (x = -4.5), 8.0 mm in front of and behind each bearing, so that the bearing lies in the middle
# between its holes, as on the speedrun support. Support 1 behind the motors (bearing y = 120.0: with the spur gear
# 64T the motor axes lie up to 1.06 mm nearer to the shaft (pinions 45T: x = 28.99, 47T: 29.52, speed pinions 52T:
# 30.84), the upright stands beside the chamfer of the motor ends),
# support 2 between the ESCs and the servo mount (bearing y = 167.0, 4.5 mm beyond mid-span: the ESCs of the QuicRun
# combos take 39.8 mm along the car; owner, 2026-12-16).
SUPPORT_HOLES = [{"id": "H46", "x": -4.5, "y": 112.0}, {"id": "H47", "x": -4.5, "y": 128.0},
                 {"id": "H48", "x": -4.5, "y": 159.0}, {"id": "H49", "x": -4.5, "y": 175.0}]
# Rear end (owner, 2026-12-19: the rear splitter is mounted as the front splitter, so the plate gets the same 3
# mounting holes at End B as at End A): the narrow part at End B is extended beyond the lower bulkhead with the shape of
# the front end (H34, H35, H36 in front of the lower bulkhead End A), mirrored on the line in the middle between the 2
# bulkheads (MIRROR_HOLES: screws of the lower bulkheads End B and End A). New holes H50, H51, H52 = H34, H35, H36
# mirrored, so the mounting plate of the front splitter fits at End B (generate_rear_splitter_dual_motor.py).
MIRROR_HOLES = ("H03", "H30")
# Motor windows (owner, 2026-12-19: the car runs motors 3652, so the windows are shorter): the window of the speedrun
# plate (+10 mm toward End A for longer motors) ends WINDOW_CLEAR beyond the end of the motors (owner: 3 mm clearance
# with the motors 3652 installed); its end toward End A is moved toward End B for this.
WINDOW_CLEAR = 3.0
REAR_MOUNT_HOLES = {"H50": "H34", "H51": "H35", "H52": "H36"}
NEW_IDS = {"H37"} | {h["id"] for h in BATTERY_HOLES + SUPPORT_HOLES} | set(REAR_MOUNT_HOLES)
# Outline (owner, 2026-12-16: the plate covers more of the space between the axles and keeps enough clearance to the
# wheels; in doubt more clearance). The narrow parts at both ends (bulkheads, pivot blocks) are those of the speedrun
# plate; its 4 slanted edges are replaced by 2 edges per corner (right side, the left side is the mirror image):
# * rear: from the narrow part (x = 32.61, y = REAR_CORNER_Y) to the inner end of the edge across the car (REAR_EDGE),
#   5 mm in front of the drop link of the rear sway bar; the edge across the car runs 5 mm in front of the rear tyre to
#   the side of the plate (x = 99.99);
# * front: the edge across the car (FRONT_EDGE) runs 5 mm behind the front tyre turned up to 45 degrees about the
#   kingpin; from its inner end an edge at 45 degrees (x + y = FRONT_SLANT), 5 mm from the rear edge of the tyre turned
#   by 45 degrees and from the drop link of the front sway bar, to the narrow part (x = 32.57).
# The values are taken from the plan view of the assembly; wheel_clearance checks them (TYRE_CLEAR, PART_CLEAR).
REAR_CORNER_Y = 45.1
REAR_EDGE = (60.5, 64.0)                # inner end (x) and position (y) of the edge across the car at End B
FRONT_EDGE = (62.5, 234.5)              # inner end (x) and position (y) of the edge across the car at End A
FRONT_SLANT = 297.0                     # edge at 45 degrees from the inner end of FRONT_EDGE to the narrow part
OUTLINE_RADII = (5.0, 3.0, 3.0, 3.0, 3.0, 3.0)   # corners from the rear narrow part to the front narrow part
# plan view check of the outline against the wheels (wheels are not in the assembly)
TYRE = (64.0, 30.0)                     # tyres front and rear: diameter, width (spec_tires of the speedrun repository)
HUB_TO_CENTRE = 6.35                    # wheel centre plane inside the outer face of the hex hub (as the battery trays)
STEER = 45.0                            # front tyres turned both ways about the kingpin (as the trays, the front splitter)
TYRE_CLEAR = 5.0                        # plate to the tyres (owner: rather more clearance; trays and splitter: 3.0)
PART_CLEAR = 5.0                        # changed edges to the parts that move with the wheels (speedrun plate: 4.82)
FIXED_AT_CORNER = ("sway bar holder", "inner hinge pin", "body post")   # parts of a corner fixed to the chassis
STEERED = ("steering knuckle", "ball stud of the steering arm", "hex hub", "axle with joint cup", "wheel bearings", "axle pin")
DENSITY = {"6082": 2.70, "7075": 2.81, "carbon": 1.6}       # chassis plate: carbon (owner, 2026-12-15)
MOUNT_ALLOY = "6082"                    # dual motor mount: EN AW-6082-T6 recommended (owner, 2026-12-21)
# chassis plate: carbon plate 3.0 mm (owner, 2026-12-15). Its top face stays where the top face of the speedrun
# plate (2.0 mm) is, so all parts on the plate keep their positions; the bottom face lies 1.0 mm lower (z = -1.0).
PLATE_THICKNESS = 3.0
COLOURS = {"dualmount": P.rgb("study"), "motor": P.rgb("motor"), "motorshaft": (0.75, 0.76, 0.78),   # palette.py
           "pinion": P.rgb("gear"), "fan_holder": P.rgb("splitter"), "fan": P.rgb("servo"),
           "fan_holder_screws": P.rgb("splitter_screws")}
# Cooling fins of the dual motor mount (owner, 2026-12-21: as on the original motor mount, fins toward End B, carved
# out of the mount: no material is added, the face toward End B stays where it is; horizontal fins over the face, as in
# the manual of the Carten T410R). Rows of horizontal grooves are milled into the face toward End B, FIN_GROOVE deep,
# from the top edge down to FIN_Z_MIN; the ribs between them are the fins (fin_rows: the rows through the long holes of
# the motor shafts fill their height). A row that crosses the long hole of a motor shaft goes through it (owner); a row
# that passes near it keeps FIN_WALL. In each row the other keep-out areas split
# the groove into segments: FIN_WALL to the U-notch of the bearing, the threads M3 (from below: H09, H10, H37; cap
# screws from above) and the inner edges of the tall parts above the low part (owner: no grooves open there),
# SCREW_CLEAR to the seats of the motor screw heads (SCREW_HEAD_D along the whole long hole: any motor position). A
# segment that reaches the outer end of the tall part is open there, the others have round ends; segments shorter
# than FIN_MIN_L in the part are left out.
FIN_T, FIN_GAP = 1.5, 2.0               # smallest thickness of a fin, width of a groove (end mill 2.0 mm)
FIN_GROOVE = 3.0                        # depth of the grooves from the face toward End B (plate 6.0 mm: 3.0 mm remain)
FIN_WALL = 1.5                          # material between a groove and a long hole or a thread
FIN_Z_MIN = 5.0                         # lowest point of a groove (chassis plate coordinates; base z = 2.0)
FIN_MIN_L = 4.0                         # shorter grooves are left out
SCREW_HEAD_D = 5.7                      # heads of the motor screws M3 on the face toward End B (button head, largest)
SCREW_CLEAR = 0.5                       # grooves to the seats of the motor screw heads
THREAD_D = 3.0                          # outer diameter of the threads M3 in the mount
TOP_BRACE = "top brace (dual motor)"    # generate_top_brace_dual_motor.py (NAME)
HIDE_IN_CLOSEUP = (TOP_BRACE, "speedrun rear shock tower End B", "speedrun front shock tower End A", "fan holder plate",
                   "fan left", "fan right", "spacer nuts of the fan holder", "nuts of the fan holder",
                   "screws of the fan holder", "nuts of the fans", "screws of the fans")


# ------------------------------------------------------------------ parts
def mirror_seg(seg):
    kind, q = seg
    return kind, [(-x, z) for x, z in reversed(q)]


def dual_outline(p, lay):
    """Symmetric outline in the x-z plane: base, both tall parts (outline of the verified motor mount), top face of
    the low part between them."""
    right = mount_outline(p, lay)[1:8]           # bottom outer corner ... fillet to the top face of the low part
    xb_bot = right[0][1][0][0]                    # x of the start of the bottom outer corner
    xs_fil = right[-1][1][-1]                     # end of the fillet on the top face of the low part
    seg = [("line", [(-xb_bot, PLATE_T), (xb_bot, PLATE_T)])] + right
    seg.append(("line", [xs_fil, (-xs_fil[0], xs_fil[1])]))
    seg += [mirror_seg(s) for s in reversed(right)]
    return seg


def outline_prism(p, lay, y1, length):
    """Symmetric outline of the dual motor mount (dual_outline) extruded from y = y1 toward -y by length."""
    seg = dual_outline(p, lay)
    wp = cq.Workplane("XZ").moveTo(*seg[0][1][0])
    for kind, q in seg:
        if kind == "line":
            wp = wp.lineTo(*q[1])
        else:
            wp = wp.threePointArc(q[1], q[2])
    return wp.close().extrude(length).val().translate(cq.Vector(0, y1, 0))      # XZ: extrusion toward -y


def fin_keepouts(p, lay):
    """Areas of the face toward End B (x-z plane, both sides) that the grooves of the fins keep clear of, with the
    clearance included: list of (name, kind, data). kind "stadium": (x0, x1, z, r), the centre line of a long hole or
    of a circle from x0 to x1 at the height z, widened by r; kind "below": (x0, x1, z_top), from the base up to z_top;
    kind "above": (x0, x1, z_bottom), from z_bottom up through the top; kind "hole": (x0, x1, z, r), a long hole of
    radius r that a groove crosses (owner: the fins go through the long hole of the motor shaft) or keeps FIN_WALL
    from."""
    z = lay["z"]
    dz, up, lo = p["motor_screw_slots"]
    seat = SCREW_HEAD_D / 2 + SCREW_CLEAR
    rt = THREAD_D / 2 + FIN_WALL
    rn = p["mount_notch_d"] / 2 + FIN_WALL
    zt_below = PLATE_T + p["mount_tap_depth"] + FIN_WALL               # threads M3 from below (H09, H10, H37)
    zt_cap = p["mount_low_top"] - p["mount_tap_depth"] - FIN_WALL       # threads M3 of the cap screws from above
    xc = abs(p["cap_screws"][0][0])
    xi = p["mount_step_x"] + FIN_WALL                                 # inner edges of the tall parts above the low part
    keep = [("U-notch of the bearing", "stadium", (0.0, 0.0, z, rn)),
            ("U-notch of the bearing", "above", (-rn, rn, z)),
            ("thread M3 from below (H10)", "below", (-rt, rt, zt_below)),
            ("inner edge of the tall part", "above", (-xi, xi, p["mount_low_top"]))]
    for sx in (1, -1):
        def span(a, b):
            return tuple(sorted((sx * a, sx * b)))
        keep += [("long hole of the motor shaft", "hole", (*span(*p["motor_slot_x"]), z, p["motor_shaft_slot_w"] / 2)),
                 ("seat of the upper motor screw", "stadium", (*span(*up), z + dz, seat)),
                 ("seat of the lower motor screw", "stadium", (*span(*lo), z - dz, seat)),
                 ("thread M3 from below (H09, H37)", "below", span(abs(NEW_HOLE["x"]) - rt, abs(NEW_HOLE["x"]) + rt)
                  + (zt_below,)),
                 ("thread M3 of the cap screw", "above", span(xc - rt, xc + rt) + (zt_cap,))]
    return keep


def keepout_span(kind, data, z0, z1):
    """Part of the x axis that a keep-out area blocks within the band z = z0 to z1: (x0, x1) or None."""
    if kind == "below":
        x0, x1, zt = data
        return (x0, x1) if z0 < zt else None
    if kind == "above":
        x0, x1, zb = data
        return (x0, x1) if z1 > zb else None
    x0, x1, zc, r = data
    d = 0.0 if z0 <= zc <= z1 else min(abs(z0 - zc), abs(z1 - zc))
    if kind == "hole":
        if d < r:
            return None                                                 # the groove crosses the hole
        r += FIN_WALL                                                   # near the hole: wall FIN_WALL
    if d >= r - 1e-9:
        return None
    h = math.sqrt(r * r - d * d)
    return x0 - h, x1 + h


def fin_rows(p, lay):
    """Rows of the grooves (z0, z1), from the top down (owner, 2026-12-21: the rows through the long hole of the motor
    shaft fill its height, the top one flush with its top, the bottom one flush with its bottom). In the height of the
    hole as many grooves as fit with fins of at least FIN_T, the fins between them of equal thickness; above the hole
    grooves up to the top edge with fins of equal thickness (at least FIN_T, one at the top edge); below the hole
    grooves every FIN_GAP + FIN_T down to FIN_Z_MIN."""
    r = p["motor_shaft_slot_w"] / 2
    hb, ht = lay["z"] - r, lay["z"] + r
    n = int((ht - hb + FIN_T) // (FIN_GAP + FIN_T))
    t = (ht - hb - n * FIN_GAP) / (n - 1)
    rows = [(ht - FIN_GAP - k * (FIN_GAP + t), ht - k * (FIN_GAP + t)) for k in range(n)]
    space = p["mount_top"] - ht
    m = int((space - FIN_T) // (FIN_GAP + FIN_T))
    ta = (space - m * FIN_GAP) / (m + 1)
    rows += [(ht + ta + k * (FIN_GAP + ta), ht + ta + k * (FIN_GAP + ta) + FIN_GAP) for k in range(m)]
    z1 = hb - FIN_T
    while z1 - FIN_GAP >= FIN_Z_MIN - 1e-6:
        rows.append((z1 - FIN_GAP, z1))
        z1 -= FIN_GAP + FIN_T
    return sorted(rows, reverse=True)


def fin_grooves(p, lay):
    """Grooves of the cooling fins in the rows of fin_rows, from the top down over the whole width of the mount: list
    of (z0, z1, x0, x1, limit at x0, limit at x1, length in the part). In each row the keep-out areas split the row
    into segments; a segment that reaches the outer end is open there, the others have round ends (end mill). The rows
    in the height of the long holes of the motor shafts cross them. Segments shorter than FIN_MIN_L in the part are
    left out."""
    keep = fin_keepouts(p, lay)
    m0 = lay["mount"][0]
    xe = p["mount_x"][1] + 2.0                                          # beyond the outline: open end
    prism = outline_prism(p, lay, m0 + FIN_GROOVE, FIN_GROOVE)
    out = []
    for z0, z1 in fin_rows(p, lay):
        spans = sorted((sp, nm) for nm, k, d in keep if (sp := keepout_span(k, d, z0, z1)))
        x, lim = -xe, "outline"
        for (b0, b1), nm in spans + [((xe, xe), "outline")]:
            if b0 > x:
                g = groove_solid(lay, z0, z1, x, b0)
                length = g.intersect(prism).Volume() / (FIN_GAP * FIN_GROOVE)
                if length >= FIN_MIN_L:
                    out.append((z0, z1, x, b0, lim, nm, length))
            if b1 > x:
                x, lim = b1, nm
    return out


def groove_solid(lay, z0, z1, x0, x1):
    """One groove from x0 to x1 (round ends) in the band z0 to z1, FIN_GROOVE deep from the face toward End B."""
    m0 = lay["mount"][0]
    return cq.Workplane("XZ").center((x0 + x1) / 2, (z0 + z1) / 2).slot2D(x1 - x0, z1 - z0) \
        .extrude(FIN_GROOVE + 1).val().translate(cq.Vector(0, m0 + FIN_GROOVE, 0))       # XZ: extrusion toward -y


def groove_solids(p, lay):
    """Grooves of the cooling fins as solids to be cut from the mount (chassis plate coordinates)."""
    return [groove_solid(lay, z0, z1, x0, x1) for z0, z1, x0, x1, _, _, _ in fin_grooves(p, lay)]


def dual_mount_solid(p, lay, fins=True):
    """Dual motor mount in chassis plate coordinates, with the cooling fins toward End B (grooves in the plate)."""
    z, (m0, m1) = lay["z"], lay["mount"]
    zl = p["mount_low_top"]
    s = outline_prism(p, lay, m1, m1 - m0)
    for g in (groove_solids(p, lay) if fins else []):
        s = s.cut(g)
    rb, (lw, ld) = p["mount_notch_d"] / 2, p["mount_lip"]
    s = s.cut(cyl_y(rb, m0 - 1, m1 - lw, 0, z)).cut(box(-rb, rb, m0 - 1, m1 - lw, z, zl + 1))   # U notch, bearing
    s = s.cut(cyl_y(ld / 2, m1 - lw - 1, m1 + 1, 0, z)).cut(box(-ld / 2, ld / 2, m1 - lw - 1, m1 + 1, z, zl + 1))  # lip

    def long_hole(x0, x1, zc, w):
        x0, x1 = sorted((x0, x1))
        h = cq.Workplane("XZ").center((x0 + x1) / 2, zc).slot2D(x1 - x0 + w, w).extrude(p["mount_t"] / 2 + 1, both=True)
        return h.val().translate(cq.Vector(0, p["mount_y"], 0))
    dz, up, lo = p["motor_screw_slots"]
    ws, wm = p["motor_screw_slot_w"], p["motor_shaft_slot_w"]
    for sx in (1, -1):
        for (hx0, hx1), hz, w in ((p["motor_slot_x"], z, wm), (up, z + dz, ws), (lo, z - dz, ws)):
            s = s.cut(long_hole(sx * hx0, sx * hx1, hz, w))
    rt, dep = p["tap_d"] / 2, p["mount_tap_depth"]
    for x, y in p["mount_bottom_screws"] + [[NEW_HOLE["x"], NEW_HOLE["y"]]]:
        s = s.cut(cyl_z(rt, PLATE_T - 1, PLATE_T + dep, x, y))
    for x, y in p["cap_screws"]:
        s = s.cut(cyl_z(rt, zl - dep, zl + 1, x, y))
    return s.clean()


def mirrored_contour(contour):
    out = []
    for prim in contour:
        q = dict(prim)
        for key in ("start", "mid", "end", "center"):
            if key in q:
                q[key] = [-q[key][0], q[key][1]]
        out.append(q)
    return out


def fillet_chain(pts, radii):
    """Lines through the points with a fillet of the given radius at each inner point: list of primitives from the
    first to the last point (both kept)."""
    prims, cur = [], np.array(pts[0], float)
    for (a, v, b), r in zip(zip(pts, pts[1:], pts[2:]), radii):
        a, v, b = (np.array(q, float) for q in (a, v, b))
        u1, u2 = (a - v) / np.linalg.norm(a - v), (b - v) / np.linalg.norm(b - v)
        half = math.acos(float(np.clip(u1 @ u2, -1.0, 1.0))) / 2
        t1, t2 = v + u1 * r / math.tan(half), v + u2 * r / math.tan(half)
        c = v + (u1 + u2) / np.linalg.norm(u1 + u2) * r / math.sin(half)
        mid = c + (v - c) / np.linalg.norm(v - c) * r
        prims.append({"type": "line", "start": cur.tolist(), "end": t1.tolist()})
        prims.append({"type": "arc", "start": t1.tolist(), "mid": mid.tolist(), "end": t2.tolist(), "center": c.tolist(),
                      "r": r})
        cur = t2
    prims.append({"type": "line", "start": cur.tolist(), "end": [float(q) for q in pts[-1]]})
    return prims


def mirrored_chain(prims):
    """Mirror image (x -> -x) of a chain of primitives, in the opposite direction."""
    out = []
    for q in reversed(prims):
        m = {"type": q["type"], "start": [-q["end"][0], q["end"][1]], "end": [-q["start"][0], q["start"][1]]}
        if q["type"] == "arc":
            m.update(mid=[-q["mid"][0], q["mid"][1]], center=[-q["center"][0], q["center"][1]], r=q["r"])
        out.append(m)
    return out


def plate_outline(g0):
    """Outline of the chassis plate: the narrow parts of the speedrun plate at both ends, the corners between the axles
    after REAR_CORNER_Y, REAR_EDGE, FRONT_EDGE and FRONT_SLANT (right side, the left side mirrored)."""
    o = g0["outline"]
    assert abs(FRONT_SLANT - FRONT_EDGE[1] - FRONT_EDGE[0]) < 1e-9, "FRONT_EDGE does not lie on FRONT_SLANT"
    rear0, front0 = o[15]["start"], o[23]["end"]           # right side: start of the rear and end of the front narrow edge
    side = o[19]["start"][0]
    xr, xf = rear0[0], front0[0]
    chain = [rear0, (xr, REAR_CORNER_Y), REAR_EDGE, (side, REAR_EDGE[1]), (side, FRONT_EDGE[1]), FRONT_EDGE,
             (xf, FRONT_SLANT - xf), front0]
    right = fillet_chain(chain, OUTLINE_RADII)
    return rear_end(g0, o[4:15]) + right + o[24:39] + mirrored_chain(right)


def mirror_y(g0):
    """Sum s of the y positions of MIRROR_HOLES: y -> s - y maps End A to End B (line in the middle between the lower
    bulkheads)."""
    hy = {h["id"]: h["y"] for h in g0["holes"]}
    return hy[MIRROR_HOLES[0]] + hy[MIRROR_HOLES[1]]


def rear_end(g0, narrow):
    """Narrow part of the plate at End B (primitives of the speedrun plate, counterclockwise from the left side to the
    right side) with the rear end extended: the 2 corners and the end edge are replaced by the shape of the front end
    of the plate (side edges, 2 slanted edges, short end edge, the same radii), mirrored to End B with mirror_y. The
    side edges of the speedrun plate stay separate primitives (plan view check: changed edges)."""
    s = mirror_y(g0)
    nose = [q for q in g0["outline"] if min(q["start"][1], q["end"][1]) > 285.0
            and max(abs(q["start"][0]), abs(q["end"][0])) < 25.0]
    side, arc1, slant, arc2, end = nose[:5]                    # right side of the front end, counterclockwise
    assert [q["type"] for q in nose[:5]] == ["line", "arc", "line", "arc", "line"] and side["start"][0] > 0, \
        "front end of the chassis plate"
    old = [i for i, q in enumerate(narrow) if max(q["start"][1], q["end"][1]) < 3.1]
    assert old == [4, 5, 6], "rear end of the speedrun chassis plate"
    xs, y3 = narrow[7]["start"]                                # right side edge of the narrow part at End B
    (ax, ay), (bx, by) = slant["start"], slant["end"]
    y1 = ay + (xs - ax) * (by - ay) / (bx - ax)                # slanted edge at the side edge of End B
    ye = end["start"][1]
    x2 = ax + (ye - ay) * (bx - ax) / (by - ay)                # slanted edge at the end edge
    pts = [(-xs, y3), (-xs, s - y1), (-x2, s - ye), (x2, s - ye), (xs, s - y1), (xs, y3)]
    return narrow[:4] + fillet_chain(pts, (arc1["r"], arc2["r"], arc2["r"], arc1["r"])) + narrow[7:]


def shortened_window(contour, d):
    """Motor window with its end toward End A moved by d toward End B (primitives of the speedrun plate)."""
    ys = [q[k][1] for q in contour for k in ("start", "end")]
    y_mid = (min(ys) + max(ys)) / 2
    out = []
    for q in contour:
        m = dict(q)
        for key in ("start", "mid", "end", "center"):
            if key in m and m[key][1] > y_mid:
                m[key] = [m[key][0], m[key][1] - d]
        out.append(m)
    return out


def dual_plate_geometry(motor_end):
    """Geometry data of the chassis plate with the motor window that ends WINDOW_CLEAR beyond the end of the motors
    (motor_end: y), the mirrored window, H37, the holes of the battery trays and without the closed holes. Returns
    (geometry of the dual motor setup, original geometry)."""
    with open(PLATE_GEOM, encoding="utf-8") as f:
        g0 = json.load(f)
    g = json.loads(json.dumps(g0))
    shorter = max(q["end"][1] for q in g0["cutouts"]["window"]) - (motor_end + WINDOW_CLEAR)
    assert shorter >= 0, "the motor window of the speedrun plate ends before the motors"
    g["basis"] = ("dual motor setup: " + g0["basis"] + f"; motor window {shorter:.2f} mm shorter at its end toward End A ({WINDOW_CLEAR:g} mm beyond the motors 3652), second motor window on the left side (mirrored), new hole H37 (H09 "
                  "mirrored), holes H11, H12, H14, H15 closed (motor window), holes H13, H16, H18, H19, H20, H22, H23 closed (not used); holes H38 to H45 of the 2 battery trays on the outer parts; holes H46 "
                  "to H49 of the 2 centre shaft supports; rear end extended to y = "
                  f"{mirror_y(g0) - max(q['end'][1] for q in g0['outline']):.2f} with the shape of the front end, holes "
                  "H50 to H52 of the rear splitter (H34 to H36 mirrored); carbon "
                  "plate 3.0 mm, bottom face 1.0 mm below the bottom face of the speedrun plate; outline between the "
                  f"axles extended: full width from y = {REAR_EDGE[1]:g} to {FRONT_EDGE[1]:g} (5 mm to the tyres)")
    g["outline"] = plate_outline(g0)
    g["cutouts"]["window"] = shortened_window(g0["cutouts"]["window"], shorter)
    g["cutouts"]["window_left"] = mirrored_contour(g["cutouts"]["window"])
    g["thickness"] = PLATE_THICKNESS
    g["holes"] = ([h for h in g0["holes"] if h["id"] not in CLOSED_HOLES + UNUSED_HOLES] + [dict(NEW_HOLE)]
                  + [dict(h) for h in BATTERY_HOLES + SUPPORT_HOLES])
    front, s = {h["id"]: h for h in g0["holes"]}, mirror_y(g0)
    g["holes"] += [{"id": new, "x": front[src]["x"], "y": round(s - front[src]["y"], 3)}
                   for new, src in REAR_MOUNT_HOLES.items()]
    return g, g0


def gear_solid(n, m, face, phase, bore):
    """Gear with the simplified trapezoidal tooth profile of generate_driveshaft.spur_gear_solid, axis along +y from
    y = 0 to face, centre x = z = 0. The angle a in the gear plane points in the direction (cos a, 0, -sin a)."""
    rp = n * m / 2
    rt, rr = rp + m, rp - 1.25 * m
    tan20 = np.tan(np.radians(20.0))
    half_tip = (np.pi * m / 4 - m * tan20) / rt
    half_root = (np.pi * m / 4 + 1.25 * m * tan20) / rr
    pts = []
    for k in range(n):
        c = phase + 2 * np.pi * k / n
        for a, r in ((c - half_root, rr), (c - half_tip, rt), (c + half_tip, rt), (c + half_root, rr)):
            pts.append((r * np.cos(a), r * np.sin(a)))
    g = cq.Workplane("XY").polyline(pts).close().extrude(face).val()
    g = g.rotate(cq.Vector(0, 0, 0), cq.Vector(1, 0, 0), -90)
    return g.cut(cyl_y(bore / 2, -1, face + 1, 0, 0)).clean()


def motor_parts(p, lay, sx, centre):
    """Motor (simple body) with shaft and pinion at the side sx (+1 right, -1 left): list of (name, key, solid).
    The motor face lies on the mount; the pinion is centred on the spur gear. Pinion phase: a tooth gap faces the
    spur gear (the spur gear has a tooth at +x and at -x); with an odd number of teeth the phase differs per side."""
    z, (m0, m1) = lay["z"], lay["mount"]
    xm = sx * centre
    side = "right" if sx > 0 else "left"
    r = MOTOR_D / 2
    can = cyl_y(r, m1, m1 + MOTOR_L, xm, z)
    ch = 1.0                                                    # chamfers at both ends of the can
    for y0, dy in ((m1, 1), (m1 + MOTOR_L, -1)):
        ring = cq.Solid.makeCone(r - ch, r + 0.01, ch, cq.Vector(xm, y0, z), cq.Vector(0, dy, 0))
        can = can.cut(cyl_y(r + 1, min(y0, y0 + dy * ch), max(y0, y0 + dy * ch), xm, z).cut(ring))
    m = INCH / p["spur_dp"]
    yp0 = sum(lay["spur"]) / 2 - PINION_FACE / 2
    shaft = cyl_y(MOTOR_SHAFT / 2, yp0, m1, xm, z)              # the shaft leaves the motor at the front face only
    toward_spur = np.pi if sx > 0 else 0.0                     # angle of the direction to the spur gear
    pinion = gear_solid(PINION_TEETH, m, PINION_FACE, toward_spur + np.pi / PINION_TEETH, MOTOR_SHAFT)
    pinion = pinion.fuse(cyl_y(PINION_HUB[0] / 2, PINION_FACE, PINION_FACE + PINION_HUB[1], 0, 0)
                         .cut(cyl_y(MOTOR_SHAFT / 2, PINION_FACE - 1, PINION_FACE + PINION_HUB[1] + 1, 0, 0))).clean()
    pinion = pinion.translate(cq.Vector(xm, yp0, z))
    return [(f"{MOTOR_NAME} {side}", "motor", can.clean()), (f"motor shaft {side}", "motorshaft", shaft.clean()),
            (f"pinion {PINION_TEETH}T {side}", "pinion", pinion)]


def read_assembly(path):
    """Parts of an assembly STEP file: list of (name, shape, colour as linear RGB or None)."""
    from OCP.STEPCAFControl import STEPCAFControl_Reader
    from OCP.TDocStd import TDocStd_Document
    from OCP.XCAFDoc import XCAFDoc_DocumentTool, XCAFDoc_ColorType
    from OCP.TDF import TDF_Label, TDF_LabelSequence
    from OCP.TCollection import TCollection_ExtendedString
    from OCP.TDataStd import TDataStd_Name
    from OCP.Quantity import Quantity_Color
    doc = TDocStd_Document(TCollection_ExtendedString("doc"))
    reader = STEPCAFControl_Reader()
    reader.SetNameMode(True)
    reader.SetColorMode(True)
    reader.ReadFile(path)
    reader.Transfer(doc)
    tool = XCAFDoc_DocumentTool.ShapeTool_s(doc.Main())
    ctool = XCAFDoc_DocumentTool.ColorTool_s(doc.Main())
    kinds = (XCAFDoc_ColorType.XCAFDoc_ColorSurf, XCAFDoc_ColorType.XCAFDoc_ColorGen)
    labels = TDF_LabelSequence()
    tool.GetFreeShapes(labels)
    out = []

    def colour(lab, shape):
        col = Quantity_Color()
        ref = TDF_Label()
        targets = [lab] + ([ref] if tool.GetReferredShape_s(lab, ref) else [])
        for t in targets:
            for ct in kinds:
                if ctool.GetColor_s(t, ct, col):
                    return col.Red(), col.Green(), col.Blue()
        for ct in kinds:
            if ctool.GetColor(shape, ct, col):
                return col.Red(), col.Green(), col.Blue()
        return None

    def walk(lab):
        if tool.IsAssembly_s(lab):
            comps = TDF_LabelSequence()
            tool.GetComponents_s(lab, comps)
            for i in range(1, comps.Length() + 1):
                walk(comps.Value(i))
            return
        name = TDataStd_Name()
        nm = name.Get().ToExtString() if lab.FindAttribute(TDataStd_Name.GetID_s(), name) else ""
        shape = tool.GetShape_s(lab)
        out.append((nm, cq.Shape.cast(shape), colour(lab, shape)))
    for i in range(1, labels.Length() + 1):
        walk(labels.Value(i))
    return out


def srgb(c):
    """Linear RGB of the STEP file to the display colour."""
    return tuple(min(1.0, max(0.0, v)) ** (1 / 2.2) for v in c) if c else (0.6, 0.6, 0.6)


# ------------------------------------------------------------------ pictures
def tess(shape, tol=0.05):
    verts, idx = shape.tessellate(tol, 0.2)
    v = np.array([[q.x, q.y, q.z] for q in verts])
    return v[np.array(idx)]


def mesh(parts, region=None, hidden=(), edge=2.0, tol=0.05):
    """Triangles and colours of the parts, optionally cut to the box region (x0, y0, z0, dx, dy, dz)."""
    from mesh_views import subdivide
    tris, cols = [], []
    reg = cq.Solid.makeBox(region[3], region[4], region[5], cq.Vector(*region[:3])) if region else None
    for name, key, s, col in parts:
        if name in hidden:
            continue
        if reg is not None:
            bb = s.BoundingBox()
            x0, y0, z0, dx, dy, dz = region
            if bb.xmin > x0 + dx or bb.xmax < x0 or bb.ymin > y0 + dy or bb.ymax < y0 or bb.zmin > z0 + dz or bb.zmax < z0:
                continue
            s = s.intersect(reg)
            if s.Volume() < 1e-3:
                continue
        t = subdivide(tess(s, tol), 6.0 if "chassis plate" in name else edge)
        tris.append(t)
        cols.append(np.tile(col, (len(t), 1)))
    return np.concatenate(tris), np.concatenate(cols)


def view(ax, tris, cols, basis, title, pad=2):
    from mesh_views import draw_mesh
    lo, hi = draw_mesh(ax, tris, basis, tri_colors=cols, depth_cue=0.3)
    ax.set_xlim(lo[0] - pad, hi[0] + pad)
    ax.set_ylim(lo[1] - pad, hi[1] + pad)
    ax.set_aspect("equal")
    ax.axis("off")
    ax.set_title(title, fontsize=10, loc="left")
    return lo, hi


def prims_polyline(prims):
    pts = []
    for q in prims:
        pts += [tuple(pt) for pt, _ in contour_samples(q, 2 if q["type"] == "line" else 24)]
    return pts


def drawing(path, r):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    from matplotlib.patches import Circle, Polygon as MPoly
    p, lay, centre, dual, cap, geom, g0 = (r[k] for k in ("p", "lay", "centre", "dual", "cap", "geom", "geom0"))
    m = INCH / p["spur_dp"]
    spur_od, pinion_od = (SPUR_TEETH + 2) * m, (PINION_TEETH + 2) * m
    fig = plt.figure(figsize=(16, 11.3))
    fig.suptitle("Dual motor mount and chassis plate with 2 motor windows", fontsize=13,
                 y=0.985)
    z, yv = lay["z"], p["mount_y"]
    # ---- dual motor mount from the motor side
    ax = fig.add_axes([0.04, 0.47, 0.55, 0.47])
    for solid, col in ((dual, P.hexcolor("study")), (cap, "#b3b8bf")):
        sec = section_polys(solid, "y", yv)
        for outer, poly in sec:
            if outer:
                ax.add_patch(MPoly(poly, closed=True, fc=col, ec="#1d2025", lw=0.6))
        for outer, poly in sec:
            if not outer:
                ax.add_patch(MPoly(poly, closed=True, fc="white", ec="#1d2025", lw=0.6))
    ax.add_patch(Circle((0, z), spur_od / 2, fill=False, ec="#5d636b", lw=0.8, ls="--"))
    dz = p["motor_screw_slots"][0]
    dx = math.sqrt((p["motor_screw_spacing"] / 2) ** 2 - dz ** 2)
    x0, x1 = r["range"]
    for sx in (1, -1):
        xm = sx * centre
        ax.add_patch(Circle((xm, z), MOTOR_D / 2, fill=False, ec="#2c5d8a", lw=0.9, ls=":"))
        ax.add_patch(Circle((xm, z), pinion_od / 2, fill=False, ec=P.hexcolor("gear"), lw=0.8, ls="--"))
        ax.plot([xm], [z], "+", color="#2c5d8a", ms=8)
        for xx, zz in ((xm - sx * dx, z + dz), (xm + sx * dx, z - dz)):        # motor screws on the diagonal
            ax.add_patch(Circle((xx, zz), 1.5, fill=False, ec="#2c5d8a", lw=0.7))
        ax.annotate("", (sx * x0, -4.0), (sx * x1, -4.0), arrowprops=dict(arrowstyle="<->", lw=0.7))
        ax.text(sx * (x0 + x1) / 2, -4.6, f"usable motor axis\n{x0:.2f} to {x1:.2f}", ha="center", va="top",
                fontsize=7.5)
        ax.text(xm, z - pinion_od / 2 - 0.5, f"pinion {PINION_TEETH}T", ha="center", va="top", fontsize=7,
                color="#3d4a5c")
    ax.annotate("", (-centre, 46.0), (centre, 46.0), arrowprops=dict(arrowstyle="<->", lw=0.7))
    ax.text(0, 46.4, f"motor axes {2 * centre:.2f} (x = +-{centre:.2f}), z = {z:.2f}", ha="center", va="bottom",
            fontsize=8)
    bb, bs = dual.BoundingBox(), r["single"].BoundingBox()
    ax.annotate("", (bb.xmin, 53.0), (bb.xmax, 53.0), arrowprops=dict(arrowstyle="<->", lw=0.7))
    ax.text(0, 53.4, f"{bb.xmax - bb.xmin:.1f} (single mount: {bs.xmax - bs.xmin:.1f})", ha="center", va="bottom",
            fontsize=8)
    ax.annotate("", (bb.xmax + 3, PLATE_T), (bb.xmax + 3, bb.zmax), arrowprops=dict(arrowstyle="<->", lw=0.7))
    ax.text(bb.xmax + 3.6, 18.5, f"{bb.zmax - PLATE_T:.1f}", rotation=90, va="center", fontsize=8)
    screws = [(x, "H09" if x > 1 else "H10") for x, _ in p["mount_bottom_screws"]] + [(NEW_HOLE["x"], "H37 (new)")]
    for x, lab in screws:
        ax.plot([x, x], [-1.0, 9.0], color="#c0392b", lw=0.8, ls="-.")
        ax.text(x, -1.3, lab, ha="center", va="top", fontsize=7.5, color="#c0392b")
    ax.text(0, 4.0, "bearing in\nthe U notch", ha="center", va="center", fontsize=7)
    ax.annotate("cap (unchanged, 2 x M3x18 from the top brace)", (-p["cap_w"] / 2 + 1, p["mount_low_top"] + 6),
                (-58, 41), fontsize=7.5, ha="left", va="center", arrowprops=dict(arrowstyle="-", lw=0.5))
    ax.text(centre + 12, z + 21, f"motors 3652SL (dotted),\npinions {PINION_TEETH}T (dashed)", fontsize=7.5, ha="left")
    ax.text(0, z + spur_od / 2 + 0.5, f"spur gear {SPUR_TEETH}T (dashed)", ha="center", va="bottom",
            fontsize=7)
    ax.axhline(PLATE_T, color="#666", lw=0.6)
    ax.axhline(PLATE_T - PLATE_THICKNESS, color="#666", lw=0.6)
    ax.text(-70, PLATE_T - PLATE_THICKNESS / 2, f"chassis plate {PLATE_THICKNESS:g} mm", fontsize=7, va="center")
    ax.set_xlim(-72, 72)
    ax.set_ylim(-12, 58)
    ax.set_aspect("equal")
    ax.grid(True, color="#eeeeee", lw=0.5)
    ax.set_title(f"Dual motor mount from the motor side (section y = {yv:.2f}; the motors are behind the mount)",
                 fontsize=10, loc="left")
    ax.set_xlabel("x [mm] (across the car; + right side)", fontsize=8)
    # ---- chassis plate, top view
    ax = fig.add_axes([0.645, 0.04, 0.35, 0.91])
    ax.add_patch(MPoly(prims_polyline(geom["outline"]), closed=True, fc="#d9dce1", ec="#1d2025", lw=0.8))
    for name, c in geom["cutouts"].items():
        new = name == "window_left"
        ax.add_patch(MPoly(prims_polyline(c), closed=True, fc="white", ec="#c0392b" if new else "#1d2025",
                           lw=1.2 if new else 0.8))
    m0, m1 = lay["mount"]
    ax.add_patch(MPoly([(bb.xmin, m0), (bb.xmax, m0), (bb.xmax, m1), (bb.xmin, m1)], closed=True, fc=P.hexcolor("study"),
                       ec="#1d2025", lw=0.6, alpha=0.45, zorder=1))
    ax.text(bb.xmax + 1.5, m0 - 1.0, "dual motor\nmount", ha="left", va="top", fontsize=7)
    ids = {h["id"] for h in geom["holes"]}
    drawn = [(q["x"], q["y"]) for q in geom["holes"] if q["y"] <= 236]
    for h in (g0["holes"] + [dict(NEW_HOLE)] + [dict(q) for q in BATTERY_HOLES + SUPPORT_HOLES]
              + [q for q in geom["holes"] if q["id"] in REAR_MOUNT_HOLES]):
        if h["y"] > 236:
            continue
        x, y = h["x"], h["y"]
        if h["id"] not in ids:
            ax.plot([x - 2, x + 2], [y - 2, y + 2], color="#c0392b", lw=1.2)
            ax.plot([x - 2, x + 2], [y + 2, y - 2], color="#c0392b", lw=1.2)
            left = x < -30
            ax.text(x - 3.0 if left else x + 3.0, y, h["id"] + "\nclosed", ha="right" if left else "left", va="center",
                    fontsize=7, color="#c0392b", zorder=5)
            continue
        new = h["id"] in NEW_IDS
        ax.add_patch(Circle((x, y), geom["hole_d"] / 2, fc="white", ec="#1e8449" if new else "#1d2025",
                            lw=1.2 if new else 0.7))
        ax.add_patch(Circle((x, y), geom["csk_d"] / 2, fill=False, ec="#888", lw=0.5, ls="--"))
        if abs(x) > 60:                                     # holes of the battery trays: label above the hole
            ax.text(x, y + 4.2, h["id"], fontsize=6.5, ha="center", va="center", color="#1e8449", zorder=5)
            continue
        # label on the left side if another hole lies just right of this one, below the hole if both sides are
        # taken (H49 between H19 and H17)
        right = any(0 < ox - x < 16 and abs(oy - y) < 4 for ox, oy in drawn)
        left = any(0 < x - ox < 22 and abs(oy - y) < 4 for ox, oy in drawn)
        label, col = h["id"] + (" (new)" if new else ""), "#1e8449" if new else "#1d2025"
        if right and left:
            ax.text(x, y - 5.0, label, ha="center", fontsize=7, va="center", color=col, zorder=5)
        else:
            ax.text(x - 3.6 if right else x + 3.6, y + (2.6 if abs(y - NEW_HOLE["y"]) < 1 else 0), label,
                    ha="right" if right else "left", fontsize=7, va="center", color=col, zorder=5)
    for sx in (1, -1):
        xm = sx * centre
        ax.add_patch(MPoly([(xm - MOTOR_D / 2, m1), (xm + MOTOR_D / 2, m1), (xm + MOTOR_D / 2, m1 + MOTOR_L),
                            (xm - MOTOR_D / 2, m1 + MOTOR_L)], closed=True, fill=False, ec="#2c5d8a", lw=0.9, ls=":"))
        ax.text(xm + sx * 3.5, m1 + MOTOR_L / 2 + 3, "motor 3652SL (dotted)", ha="center", va="center", fontsize=7,
                color="#2c5d8a", rotation=90)
    wl = prims_polyline(geom["cutouts"]["window_left"])
    ax.annotate("new motor window\n(window of the right\nside mirrored)",
                (min(q[0] for q in wl), (min(q[1] for q in wl) + max(q[1] for q in wl)) / 2 + 20),
                (-98, 160), fontsize=7.5, color="#c0392b", arrowprops=dict(arrowstyle="-", lw=0.6, color="#c0392b"))
    ax.text(-98, 236, "outer parts: 2 battery trays,\nholes H38 to H45 (new)", fontsize=7.5, va="top", color="#1e8449")
    ax.set_xlim(-102, 102)
    ax.set_ylim(-22, 238)
    ax.set_aspect("equal")
    ax.grid(True, color="#eeeeee", lw=0.5)
    ax.set_title("Chassis plate, y = -17 to 236 mm, top view", fontsize=10, loc="left")
    ax.set_xlabel("x [mm] (+ right side)", fontsize=8)
    ax.set_ylabel("y [mm] (End B at y = 0)", fontsize=8)
    # ---- notes: headings and items ("* ...")
    y = 0.445
    for item in r["notes"]:
        if not item.startswith("*"):
            y -= 0.006
            fig.text(0.04, y, item, fontsize=9.5, va="top", weight="bold")
            y -= 0.024
            continue
        for k, line in enumerate(textwrap.wrap(item[1:].strip(), 142)):
            fig.text(0.04, y, ("- " if k == 0 else "  ") + line, fontsize=8.6, va="top")
            y -= 0.0178
    fig.savefig(path, dpi=110)
    plt.close(fig)


# ------------------------------------------------------------------ plan view check of the outline
def outline_polyline(prims):
    """Closed polyline of an outline (lines exact, arcs with 48 segments)."""
    pts = []
    for q in prims:
        pts += [tuple(pt) for pt, _ in contour_samples(q, 2 if q["type"] == "line" else 49)][:-1]
    return np.array(pts)


def segment_distance(pts, a, b):
    """Smallest distance of each point to the segments a[i]-b[i]."""
    ab = b - a
    l2 = np.maximum((ab * ab).sum(1), 1e-12)
    d = np.empty(len(pts))
    for i in range(0, len(pts), 1000):
        q = pts[i:i + 1000, None, :]
        t = np.clip(((q - a) * ab).sum(2) / l2, 0.0, 1.0)
        d[i:i + 1000] = np.linalg.norm(a + ab * t[..., None] - q, axis=2).min(axis=1)
    return d


def wheel_clearance(by, geom, geom0):
    """Plan view clearance of the outline of the chassis plate (both sides):
    * to the tyres (TYRE as a rectangle in the plan view, at any height of the wheel): rear tyres fixed, front tyres
      turned from -STEER to +STEER degrees about the kingpin (vertical axis, the caster is neglected); whole outline;
    * to the parts that move with the wheels (wishbones, hub carriers, C-hubs, knuckles turned with the steering,
      dampers, sway bar links, drive shafts, camber links): edges that differ from the speedrun plate only (the parts
      above the narrow parts are those of the speedrun chassis). Negative: the part lies over the plate.
    Returns (results, errors); results: list of (item, side, distance, required, where)."""
    from matplotlib.path import Path
    poly, poly0 = outline_polyline(geom["outline"]), outline_polyline(geom0["outline"])
    a, b = poly, np.roll(poly, -1, axis=0)
    a0, b0 = poly0, np.roll(poly0, -1, axis=0)
    same = (segment_distance(a, a0, b0) < 1e-3) & (segment_distance(b, a0, b0) < 1e-3)
    ca, cb = a[~same], b[~same]                                    # changed edges
    inside, inside0 = Path(poly).contains_points, Path(poly0).contains_points
    r, w = TYRE[0] / 2, TYRE[1] / 2
    res, errors = [], []

    def turn(q, centre, ang):
        c, s = math.cos(math.radians(ang)), math.sin(math.radians(ang))
        d = q - centre
        return np.c_[centre[0] + c * d[:, 0] - s * d[:, 1], centre[1] + s * d[:, 0] + c * d[:, 1]]

    def report(item, side, pts, d, need):
        i = int(np.argmin(d))
        res.append((item, side, float(d[i]), need, tuple(pts[i])))
        if d[i] < need:
            errors.append(f"{item} {side}: {d[i]:.2f} mm in the plan view (required {need:g} mm)")

    for side in ("right", "left"):
        sx = 1 if side == "right" else -1
        kp = by[f"running gear kingpins End A {side}"].BoundingBox().center
        kp = np.array([kp.x, kp.y])
        angles = np.arange(-STEER, STEER + 0.01, 1.0)
        for end in ("B", "A"):
            hub = by[f"running gear hex hub 12 End {end} {side}"].BoundingBox()
            xc = hub.xmax - HUB_TO_CENTRE if side == "right" else hub.xmin + HUB_TO_CENTRE
            yc = by[f"running gear wheel bearings 5x10x4 End {end} {side}"].BoundingBox().center.y
            t = np.linspace(-1.0, 1.0, 241)
            rect = np.r_[np.c_[xc + w * t, yc - r + 0 * t], np.c_[xc + w + 0 * t, yc + r * t],
                         np.c_[xc + w * t, yc + r + 0 * t], np.c_[xc - w + 0 * t, yc + r * t]]
            tyre = rect if end == "B" else np.vstack([turn(rect, kp, ang) for ang in angles])
            d = segment_distance(tyre, a, b)
            report(f"tyre End {end}" + (f" (turned +-{STEER:g} deg)" if end == "A" else ""), side, tyre,
                   np.where(inside(tyre), -d, d), TYRE_CLEAR)
            moving = []
            for nm, s in by.items():
                if f"End {end} {side}" not in nm or any(k in nm for k in FIXED_AT_CORNER):
                    continue
                v, _ = s.tessellate(0.2)
                q = np.array([[p.x, p.y] for p in v])
                if end == "A" and any(k in nm for k in STEERED):
                    q = np.vstack([turn(q, kp, ang) for ang in angles[::3]])
                moving.append(q[sx * q[:, 0] > 0])
            q = np.vstack(moving)
            q = q[~inside0(q)]                                         # parts over the speedrun plate: unchanged
            d = segment_distance(q, ca, cb)
            report(f"moving parts End {end}", side, q, np.where(inside(q), -d, d), PART_CLEAR)
    return res, errors


# ------------------------------------------------------------------ main
def build_and_check(out):
    t0 = time.time()
    p, lp = load_params(PARAMS), load_params(LOWER)
    lay = layout(p, lp)
    m = INCH / p["spur_dp"]
    centre = (SPUR_TEETH + PINION_TEETH) / 2 * m + BACKLASH
    x0, x1 = motor_axis_range(p)
    assert x0 <= centre <= x1, f"motor axis {centre:.2f} outside the range {x0:.2f} to {x1:.2f}"
    single, dual, cap = motor_mount_solid(p, lay), dual_mount_solid(p, lay), motor_mount_cap_solid(p, lay)
    motor_end = lay["mount"][1] + MOTOR_L                         # end of the motors (y)
    geom, geom0 = dual_plate_geometry(motor_end)
    plate = plate_solid(geom).val().translate(cq.Vector(0, 0, PLATE_T - PLATE_THICKNESS))   # top face at z = PLATE_T
    plate0 = plate_solid(geom0).val()
    motors = motor_parts(p, lay, 1, centre) + motor_parts(p, lay, -1, centre)
    print(f"motor axes x = +-{centre:.2f} mm, z = {lay['z']:.2f} mm; usable range of the mount {x0:.2f} to {x1:.2f} mm")
    shaft_need = lay["mount"][1] - (sum(lay["spur"]) / 2 - PINION_FACE / 2)
    print(f"motor shaft: {shaft_need:.2f} mm from the face of the motor to the far face of the pinion ({PINION_FACE:g} mm, "
          f"centred on the spur gear); shaft of the motor {MOTOR_SHAFT_LEN:g} mm")
    assert shaft_need <= MOTOR_SHAFT_LEN, "the motor shaft does not reach the far face of the pinion"
    # part files
    with open(PA.out(out, PA.PLATE + "_geometry.json"), "w", encoding="utf-8") as f:
        json.dump(geom, f, indent=1)
    build_dxf(geom).saveas(PA.out(out, PA.PLATE + ".dxf"))    # carbon plate: 2D milling
    to_part = dual.translate(cq.Vector(0, -p["mount_y"], -PLATE_T))       # part coordinates of the motor mount
    no_fins = dual_mount_solid(p, lay, fins=False)                       # variant without the cooling fins
    for name, s in ((PA.MOUNT, to_part), (PA.MOUNT_NO_FINS, no_fins.translate(cq.Vector(0, -p["mount_y"], -PLATE_T))),
                    (PA.PLATE, plate)):
        cq.exporters.export(s, PA.out(out, name + ".step"))
        cq.exporters.export(s, PA.out(out, name + ".stl"), tolerance=0.01, angularTolerance=0.1)
    vol_d, vol_s, vol_p, vol_p0 = (s.Volume() / 1000 for s in (dual, single, plate, plate0))
    bb = dual.BoundingBox()
    print(f"dual motor mount: valid {dual.isValid()}, {bb.xmax - bb.xmin:.1f} x {bb.ymax - bb.ymin:.1f} x "
          f"{bb.zmax - bb.zmin:.1f} mm, {vol_d:.2f} cm3, {MOUNT_ALLOY} {vol_d * DENSITY[MOUNT_ALLOY]:.1f} g "
          f"(7075 {vol_d * DENSITY['7075']:.1f} g; single mount {vol_s:.2f} cm3, {vol_s * DENSITY[MOUNT_ALLOY]:.1f} g)")
    vol_n = no_fins.Volume() / 1000
    print(f"dual motor mount without the cooling fins: valid {no_fins.isValid()}, {vol_n:.2f} cm3, {MOUNT_ALLOY} "
          f"{vol_n * DENSITY[MOUNT_ALLOY]:.1f} g; difference to the mount with fins outside the grooves: "
          f"{no_fins.cut(dual).cut(cq.Compound.makeCompound(groove_solids(p, lay))).Volume():.4f} mm3, material of "
          f"the mount with fins outside the variant: {dual.cut(no_fins).Volume():.4f} mm3")
    print(f"chassis plate: valid {plate.isValid()}, {vol_p:.2f} cm3, carbon {vol_p * DENSITY['carbon']:.0f} g "
          f"(speedrun plate with one motor window {vol_p0:.2f} cm3, 6082 {vol_p0 * DENSITY['6082']:.0f} g)")
    # cooling fins: grooves in the face toward End B; walls to the holes and threads, seats of the screw heads
    m0, m1 = lay["mount"]
    grooves = fin_grooves(p, lay)
    cuts = groove_solids(p, lay)
    vol_g = (no_fins.Volume() - dual.Volume()) / 1000                    # material removed
    rows = sorted({(g[0], g[1]) for g in grooves}, reverse=True)
    print(f"cooling fins: {len(grooves)} grooves in {len(rows)} rows, {FIN_GAP:g} mm wide, {FIN_GROOVE:g} mm deep from "
          f"the face toward End B (y = {m0:.2f} to {m0 + FIN_GROOVE:.2f}; {p['mount_t'] - FIN_GROOVE:g} mm of the plate "
          f"remain), fins at least {FIN_T:g} mm; {vol_g:.2f} cm3 removed, {vol_g * DENSITY[MOUNT_ALLOY]:.1f} g")
    for z0, z1, g0, g1, l0, l1, length in grooves:                     # g0, g1: x0, x1 hold the range of the motor axis
        if g0 + g1 >= 0:
            print(f"  groove: z = {z0:.2f} to {z1:.2f}, x = {max(g0, -p['mount_x'][1]):.2f} ({l0}) to "
                  f"{min(g1, p['mount_x'][1]):.2f} ({l1}), {length:.2f} mm long within the outline")

    def stadium(x0, x1, zc, r, y0, y1):
        return cq.Workplane("XZ").center((x0 + x1) / 2, zc).slot2D(x1 - x0 + 2 * r, 2 * r) \
            .extrude(y1 - y0).val().translate(cq.Vector(0, y1, 0))
    dz, up, lo = p["motor_screw_slots"]
    rb, lw, zl = p["mount_notch_d"] / 2, p["mount_lip"][0], p["mount_low_top"]
    tap = p["mount_tap_depth"]
    checks = [("long hole of the motor shaft", stadium(*p["motor_slot_x"], lay["z"], p["motor_shaft_slot_w"] / 2, m0 - 1,
                                                       m1 + 1), FIN_WALL),
              ("seat of the upper motor screw (head %g mm, any position)" % SCREW_HEAD_D,
               stadium(*up, lay["z"] + dz, SCREW_HEAD_D / 2, m0 - 3.0, m0), SCREW_CLEAR),
              ("seat of the lower motor screw (head %g mm, any position)" % SCREW_HEAD_D,
               stadium(*lo, lay["z"] - dz, SCREW_HEAD_D / 2, m0 - 3.0, m0), SCREW_CLEAR),
              ("thread M3 from below (H09)", cyl_z(THREAD_D / 2, PLATE_T, PLATE_T + tap, abs(NEW_HOLE["x"]),
                                                   NEW_HOLE["y"]), FIN_WALL),
              ("thread M3 from below (H10)", cyl_z(THREAD_D / 2, PLATE_T, PLATE_T + tap,
                                                   *p["mount_bottom_screws"][1]), FIN_WALL),
              ("thread M3 of the cap screw", cyl_z(THREAD_D / 2, zl - tap, zl, *p["cap_screws"][0]), FIN_WALL),
              ("U-notch of the bearing", cyl_y(rb, m0 - 1, m1 - lw, 0, lay["z"])
               .fuse(box(-rb, rb, m0 - 1, m1 - lw, lay["z"], zl + 1)), FIN_WALL)]
    fin_errors, fin_cl = [], {}
    hole = checks[0][1]
    for side in (1, -1):                                                 # the long holes: crossed or FIN_WALL away
        h = hole if side > 0 else hole.mirror("YZ")
        crossing = [g for g in cuts if g.intersect(h).Volume() > 1e-6]
        others = [g for g in cuts if g.intersect(h).Volume() <= 1e-6]
        d = min(g.distance(h) for g in others)
        print(f"  grooves through the long hole of the motor shaft {'right' if side > 0 else 'left'}: {len(crossing)}; "
              f"the others {d:.2f} mm from it (required {FIN_WALL:g} mm)")
        if d < FIN_WALL - 1e-3:
            fin_errors.append(f"grooves to the long hole of the motor shaft {d:.2f} mm")
    hb, ht = lay["z"] - p["motor_shaft_slot_w"] / 2, lay["z"] + p["motor_shaft_slot_w"] / 2
    through = [(z0, z1) for z0, z1 in rows if z0 < ht and z1 > hb]          # rows in the height of the long holes
    flush = abs(min(z0 for z0, _ in through) - hb) < 1e-3 and abs(max(z1 for _, z1 in through) - ht) < 1e-3
    print(f"  rows through the long holes of the motor shafts: {len(through)}, z = {min(z0 for z0, _ in through):.2f} "
          f"to {max(z1 for _, z1 in through):.2f} (long holes {hb:.2f} to {ht:.2f}): "
          f"{'flush' if flush else 'NOT flush'} with their top and bottom")
    if not flush:
        fin_errors.append("rows through the long holes not flush with their top and bottom")
    for nm, solid, need in checks[1:]:
        d = min(g.distance(solid) for g in cuts)
        fin_cl[nm] = d
        print(f"  grooves to the {nm}: {d:.2f} mm (required {need:g} mm)")
        if d < need - 1e-3:
            fin_errors.append(f"grooves to the {nm} {d:.2f} mm")
    # walls of the holes beside the new window
    wl = prims_polyline(geom["cutouts"]["window_left"])
    wx0, wx1 = min(q[0] for q in wl), max(q[0] for q in wl)
    wy0, wy1 = min(q[1] for q in wl), max(q[1] for q in wl)
    walls = {h["id"]: wx0 - h["x"] - geom["hole_d"] / 2 for h in geom0["holes"]
             if h["id"] in CLOSED_HOLES and h["x"] < wx0}
    print("closed holes: " + ", ".join(f"{h} wall {w:.2f} mm" for h, w in walls.items()) + "; the others lie in the window")
    win_clear = wy1 - motor_end
    win_shorter = max(q["end"][1] for q in geom0["cutouts"]["window"]) - wy1
    print(f"motor windows: y = {wy0:.2f} to {wy1:.2f} mm ({wy1 - wy0:.2f} mm long, {win_shorter:.2f} mm shorter than the "
          f"window of the speedrun plate); end of the motors ({MOTOR_L:g} mm) at y = {motor_end:.2f} mm: the windows reach "
          f"{win_clear:.2f} mm beyond it (required {WINDOW_CLEAR:g} mm)")
    # assembly: chassis plate and dual motor mount instead of the parts of the speedrun chassis, motors added
    parts = []
    import generate_front_splitter_dual_motor as FSD
    import generate_shaft_support_dual_motor as SSD
    import generate_rear_splitter_dual_motor as RSD
    import generate_top_brace_dual_motor as TBD
    import generate_fan_holder_dual_motor as FHD
    assert TBD.NAME == TOP_BRACE
    brace = TBD.car_parts()[0][2]
    splitter = FSD.car_parts(PA.plate_geom(out)) + RSD.car_parts(PA.plate_geom(out))
    support = SSD.car_parts(PA.plate_geom(out))
    for nm, s, col in read_assembly(ASSEMBLY):
        if nm.startswith(BUILD_BATTERY):
            continue                       # battery trays of the dual motor setup instead of the speedrun tray
        if nm.startswith(FSD.FS.OWN_PREFIXES):
            continue                       # replaced by the front splitter of the dual motor setup (3.0 mm carbon)
        if nm.replace("_", " ").startswith(SSD.OWN):
            continue                       # replaced by the centre shaft support of the dual motor setup
        if nm == "chassis_plate":
            parts.append(("chassis plate (2 motor windows)", "plate", plate, srgb(col)))
        elif nm == "spur_gear":
            parts.append(("spur gear", "spur", spur_gear_solid(dict(p, spur_teeth=SPUR_TEETH), lay), srgb(col)))
        elif nm == "motor_mount":
            parts.append(("dual motor mount", "dualmount", dual, COLOURS["dualmount"]))
        elif nm.replace("_", " ") == TBD.BASE_NAME:
            parts.append((TOP_BRACE, "brace", brace, srgb(col)))               # carbon 3.0 mm with the hole B16
        else:
            parts.append((nm.replace("_", " "), "base", s, srgb(col)))
    parts += [(n, k, s, COLOURS[k]) for n, k, s in motors]
    parts += [(n, k, s, P.rgb(k)) for n, k, s in splitter + support]         # colours of palette.py (sRGB)
    parts += [(n, k, s, COLOURS[k]) for n, k, s in FHD.car_parts()]          # fan holder, fans, screws and nuts
    # interference: the new and changed parts with all parts
    new = [q for q in parts if q[1] != "base"]
    boxes = [q[2].BoundingBox() for q in parts]
    worst = 0.0
    for i, a in enumerate(parts):
        if a[1] == "base":
            continue
        for j, b in enumerate(parts):
            if j == i or (b[1] != "base" and j < i):
                continue
            ba, bo = boxes[i], boxes[j]
            if ba.xmin > bo.xmax or bo.xmin > ba.xmax or ba.ymin > bo.ymax or bo.ymin > ba.ymax \
                    or ba.zmin > bo.zmax or bo.zmin > ba.zmax:
                continue                                         # bounding boxes apart: no overlap possible
            v = a[2].intersect(b[2]).Volume()
            worst = max(worst, v)
            if v > 1e-4:
                print(f"  interference {a[0]} / {b[0]}: {v:.4f} mm3")
    print(f"interference check of the {len(new)} new or changed parts with all {len(parts)} parts: largest "
          f"{worst:.4f} mm3")
    names = {q[0]: q[2] for q in parts}
    errors = ([f"interference {worst:.4f} mm3"] if worst > 1e-4 else []) + fin_errors
    if win_clear < WINDOW_CLEAR - 1e-6:
        errors.append(f"motor windows {win_clear:.2f} mm beyond the end of the motors (required {WINDOW_CLEAR:g} mm)")
    wheel, wheel_errors = wheel_clearance(names, geom, geom0)
    errors += wheel_errors
    for item, side, d, need, (wx, wy) in wheel:
        print(f"  wheel clearance (plan view) of the chassis plate, {item} {side}: {d:.2f} mm at x = {wx:.1f}, y = {wy:.1f} "
              f"(required {need:g} mm)")
    tyre_min = min(d for item, _, d, _, _ in wheel if item.startswith("tyre"))
    part_min = min(d for item, _, d, _, _ in wheel if item.startswith("moving parts"))
    print(f"wheel clearance of the chassis plate: smallest {tyre_min:.2f} mm to the tyres, {part_min:.2f} mm to the "
          f"moving parts")
    side0 = geom0["outline"][19]
    ml, mr, pl, pt = f"{MOTOR_NAME} left", "dual motor mount", f"pinion {PINION_TEETH}T left", "chassis plate (2 motor windows)"
    cl = {}
    for a, b in ((ml, pt), (ml, TOP_BRACE), (ml, "cup joint End B"), (ml, f"{MOTOR_NAME} right"),
                 (pl, "spur gear"), (pl, mr), (pl, "lower bulkhead End B"), (pl, "upper bulkhead End B"),
                 (mr, TOP_BRACE), (mr, "upper bulkhead End B"), (ml, FHD.PLATE)):
        cl[(a, b)] = names[a].distance(names[b])
        print(f"  clearance {a} / {b}: {cl[(a, b)]:.2f} mm")
    assy = cq.Assembly(name="dual_motor")
    for i, (nm, key, s, col) in enumerate(parts):
        assy.add(s, name=f"{nm.replace(' ', '_')}_{i}", color=cq.Color(*[c ** 2.2 for c in col]))
    from cadquery.occ_impl.exporters.assembly import exportAssembly
    exportAssembly(assy, PA.out(out, PA.ASSEMBLY))
    print(f"wrote the part files and the assembly in {out} ({time.time() - t0:.0f} s)")
    closed = ", ".join(h for h in CLOSED_HOLES if h not in walls)
    thin = " and ".join(walls)
    notes = [
        "Design",
        f"* Dual motor mount: the verified motor mount with the tall part mirrored to the left side instead of the "
        f"hook; plate {p['mount_t']:g} mm (y = {lay['mount'][0]:.2f} to {lay['mount'][1]:.2f} mm), "
        f"{bb.xmax - bb.xmin:.1f} mm wide, {bb.zmax - PLATE_T:.1f} mm above the chassis plate. Bearing seat, cap and "
        f"screws of the cap unchanged. 3 screws M3 from below: H09, H10 and the new hole H37 (H09 mirrored). "
        f"Cooling fins toward End B (owner, 2026-12-21), carved out of the plate: {len(grooves)} horizontal grooves in "
        f"{len(rows)} rows over the face toward End B, {FIN_GAP:g} mm wide and {FIN_GROOVE:g} mm deep, fins at least "
        f"{FIN_T:g} mm, the rows through the long holes of the motor shafts flush with their top and bottom; "
        f"{vol_g * DENSITY[MOUNT_ALLOY]:.1f} g removed. Variant without the fins (otherwise identical): "
        f"dual_motor_mount_without_fins.step, much cheaper to manufacture.",
        f"* Motors: 2 x Hobbywing QuicRun 3652SL G2 4000KV (simple bodies {MOTOR_D:g} x {MOTOR_L:g} mm, shaft {MOTOR_SHAFT:g} mm) at x = "
        f"+-{centre:.2f} mm, z = {lay['z']:.2f} mm (pinion axis); pinions {PINION_TEETH}T on the spur gear "
        f"{SPUR_TEETH}T (ratio {SPUR_TEETH / PINION_TEETH:.2f}), centre distance {centre - BACKLASH:.2f} mm + "
        f"{BACKLASH:.2f} mm backlash. Usable range of the long holes per side: {x0:.2f} to {x1:.2f} mm. Both motors "
        f"turn in the same direction.",
        f"* Chassis plate (carbon 3.0 mm): left motor window = right window mirrored (x = {wx0:.2f} to {wx1:.2f} mm, y = "
        f"{wy0:.2f} to {wy1:.2f} mm). Both windows are {win_shorter:.2f} mm shorter than the window of the speedrun plate "
        f"(motors 3652) and reach {win_clear:.2f} mm beyond the end of the motors. "
        f"{closed.replace(', ', ' and ')} lie in the window; {thin} keep walls of "
        f"{' and '.join(f'{w:.2f}' for w in walls.values())} mm and their countersinks open into the window: these {len(CLOSED_HOLES)} holes "
        f"are closed. {', '.join(UNUSED_HOLES[:-1])} and {UNUSED_HOLES[-1]} are not used and closed. New holes H38 to H45 for the 2 battery trays on the outer parts (x = +-{TRAY_HOLES_X[0]:g} and "
        f"+-{TRAY_HOLES_X[1]:g} mm, y = {TRAY_HOLES_Y[0]:g} and {TRAY_HOLES_Y[1]:g} mm), H46 to H49 for the 2 centre "
        f"shaft supports (x = {SUPPORT_HOLES[0]['x']:g} mm, y = " + ", ".join(f"{h['y']:g}" for h in SUPPORT_HOLES) + " mm). "
        f"Rear end: extended to y = {min(q['end'][1] for q in geom['outline']):.2f} mm with the shape of the front end; "
        f"new holes {', '.join(REAR_MOUNT_HOLES)} for the mounting plate of the rear splitter "
        f"({', '.join(REAR_MOUNT_HOLES.values())} mirrored to End B). "
        f"Outline: the corners between the axles are extended, full width from y = {REAR_EDGE[1]:g} to "
        f"{FRONT_EDGE[1]:g} mm (speedrun plate: {side0['start'][1]:.1f} to {side0['end'][1]:.1f} mm).",
        "Checks",
        f"* No overlap of the new or changed parts (plate, mount, spur gear, 2 motors, 2 shafts, 2 pinions, front "
        f"splitter, rear splitter, 2 centre shaft supports, top brace, fan holder with 2 fans) with the "
        f"{len(parts) - len(new)} other parts of the assembly (largest {worst:.4f} mm3).",
        f"* Wheel clearance of the chassis plate (plan view): {tyre_min:.2f} mm to the tyres (front tyres turned "
        f"+-{STEER:g} deg; required {TYRE_CLEAR:g} mm), {part_min:.2f} mm from the changed edges to the parts that move "
        f"with the wheels (required {PART_CLEAR:g} mm).",
        f"* Clearances: motor to chassis plate {cl[(ml, pt)]:.2f} mm (between the mount face and the window, as with "
        f"the single mount), motor to top brace {cl[(ml, TOP_BRACE)]:.2f} mm, motor to fan holder plate "
        f"{cl[(ml, FHD.PLATE)]:.2f} mm, motor to cup joint End B "
        f"{cl[(ml, 'cup joint End B')]:.2f} mm, between the motors {cl[(ml, f'{MOTOR_NAME} right')]:.1f} mm, pinion to "
        f"spur gear {cl[(pl, 'spur gear')]:.2f} mm, pinion to bulkheads {cl[(pl, 'lower bulkhead End B')]:.2f} mm, "
        f"pinion to mount {cl[(pl, mr)]:.2f} mm, mount to top brace {cl[(mr, TOP_BRACE)]:.2f} mm.",
        f"* Mass: dual mount {vol_d * DENSITY[MOUNT_ALLOY]:.1f} g in {MOUNT_ALLOY} (recommended; without the fins "
        f"{vol_n * DENSITY[MOUNT_ALLOY]:.1f} g; single mount {vol_s * DENSITY[MOUNT_ALLOY]:.1f} g); "
        f"chassis plate {vol_p * DENSITY['carbon']:.0f} g in carbon (speedrun plate with one window in 6082: "
        f"{vol_p0 * DENSITY['6082']:.0f} g).",
        "Open points",
        "* Batteries: 2 shorty packs on edge in 2 trays on the outer parts (generate_battery_trays_dual_motor.py); "
        "the left motor takes the place of the battery of the speedrun car.",
        "* 2 ESCs (or one ESC for 2 motors) with the same throttle signal; torque on the spur gear, the pinion shaft "
        "and the drive line doubles (not evaluated).",
        f"* The motor axes are fixed by the spur gear: x = +-{x0:.2f} to {x1:.2f} mm, so the left window cannot be "
        f"moved clear of H11 to H15.",
    ]
    return {"parts": parts, "p": p, "lay": lay, "centre": centre, "range": (x0, x1), "dual": dual, "single": single,
            "cap": cap, "geom": geom, "geom0": geom0, "notes": notes, "errors": errors}


def main():
    parser = argparse.ArgumentParser(description="Dual motor setup: parts, assembly, checks and drawing picture.")
    parser.add_argument("--root", default=PA.ROOT, help="root folder of the part folders (default: %(default)s)")
    parser.add_argument("--docs", default=PA.DOCS, help="folder of the drawing picture (default: %(default)s)")
    parser.add_argument("--no-picture", action="store_true", help="skip the pictures")
    args = parser.parse_args()
    r = build_and_check(args.root)
    if not args.no_picture:
        png = PA.out(args.docs, PA.DRAWING)
        drawing(png, r)
        print(f"wrote {png}")
    if r["errors"]:
        print("checks: FAILED - " + "; ".join(r["errors"]))
        sys.exit(1)
    print("checks: passed")


if __name__ == "__main__":
    main()
