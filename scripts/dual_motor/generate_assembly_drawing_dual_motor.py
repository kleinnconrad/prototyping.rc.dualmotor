"""Assembly drawing of the whole car with the dual motor setup: views and main dimensions (one sheet A3, 1:2).

Uses scripts/cad/generate_assembly_drawing.py of the repository prototyping.rc.speedrun (copy, unchanged): views
projected from the STEP files with hidden line removal, main dimensions read from the model (overall length, width and
height, track, wheelbase, overhangs, axle heights, ride height with the tyres as phantom lines, caster, toe, camber).
This script supplies the parts and the texts of the dual motor setup:

* Parts: cad/dual_motor/assembly/dual_motor_assembly.step and the 2 battery trays (cad/dual_motor/battery_tray; not in
  the assembly file). Not shown: the bodies of the electronics layout (ESCs, batteries, wires, receiver), which are
  simple bodies of generate_dual_motor_electronics.py and not part of the build.
* The speedrun script imports generate_speedrun_assembly (not copied: it needs the generators of the running gear) for
  its picture of the assembly; a small module in its place returns the parts unchanged: the drawing shows the parts at
  their positions in the STEP file.
* Names: the index of each part in the STEP file is removed; the plates of the front splitter of the dual motor setup
  are found under the name of the speedrun front splitter (width of the front splitter).
* Title block, notes and readme.md of cad/dual_motor/assembly: texts of the dual motor setup.

Usage (from the root directory of the repository, after generate_dual_motor.py and generate_battery_trays_dual_motor.py):
    python scripts/dual_motor/generate_assembly_drawing_dual_motor.py [--date YYYY-MM-DD]

Outputs (cad/dual_motor/assembly): dual_motor_assembly_technical_drawing.pdf, the sheet as PNG and readme.md.

Requires the packages cadquery and matplotlib.
"""
import argparse
import datetime
import os
import re
import sys
import types

import cadquery as cq

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.abspath("scripts/cad"))
_picture = types.ModuleType("generate_speedrun_assembly")         # in place of the speedrun assembly generator
_picture.PICTURE_SERVO_DZ = 0.0
_picture.picture_parts = lambda parts: list(parts)
sys.modules.setdefault("generate_speedrun_assembly", _picture)
import generate_assembly_drawing as AD  # noqa: E402
import technical_drawing as TD  # noqa: E402
import paths as PA  # noqa: E402

AD.FOLDER = os.path.join(PA.ROOT, "assembly")
AD.STEM = "dual_motor_assembly"
AD.STEP = PA.assembly()
AD.NUMBER = "AS-DM"
TRAYS = (("battery_tray_left", PA.TRAY + "_left.step"), ("battery_tray_right", PA.TRAY + "_right.step"))


def drawing_parts():
    """Parts of the drawing: list of (name, shape) with the names the speedrun script expects."""
    parts = []
    for n, s in AD.read_named_solids(AD.STEP):
        n = re.sub(r"_\d+$", "", n)                                           # index of the part in the STEP file
        if n.startswith("front_splitter"):
            n = "speedrun_" + n                                               # width of the front splitter
        parts.append((n, s))
    for n, rel in TRAYS:
        parts.append((n, cq.importers.importStep(PA.path(PA.ROOT, rel)).val()))
    return parts


def title_rows(v, n_parts, date):
    return {"title": "Speedrun chassis with dual motor setup",
            "subtitle": f"Assembly drawing: views and main dimensions. {AD.STEM}.step (master geometry), {AD.FOLDER}",
            "grid": [
                [("Drawn", TD.AUTHOR), ("Date", date), ("Drawing number", f"RC-SR-{AD.NUMBER}, revision A")],
                [("Drawing type", "Assembly, main dimensions"), ("Parts", f"{n_parts} (assembly and battery trays)"),
                 ("Scale", "1:2 (A3)")],
                [("Materials", "see the part drawings"), ("Tolerances", "see the part drawings"), ("Units", "mm")],
                [("Heights from", "bottom face of the speedrun plate"),
                 ("Tyres", f"not modelled, Ø{2 * v['wheel_r']:.0f} as phantom lines"),
                 ("Projection", "first angle")],
                [("Status", "see the readme"), ("Model", "STEP = master geometry"), ("Ends", "End A front, End B rear")],
            ]}


def note_lines(v, n_parts):
    tr, r = v["track"], v["wheel_r"]
    diff = {e: tr[e] - AD.MEASURED_TRACK for e in AD.ENDS}
    if all(abs(d) < 0.05 for d in diff.values()):
        track = (f"The model has the track measured by the owner on the original car ({AD.MEASURED_TRACK:.1f} front and "
                 "rear).")
    else:
        dev = ", ".join(f"{AD.ENDS[e]} " + ("0.0" if abs(d) < 0.05 else f"{d:+.1f}") for e, d in diff.items())
        track = (f"Track measured by the owner on the original car: {AD.MEASURED_TRACK:.1f} front and rear. Model against "
                 f"the measured track: {dev}.")
    zmin = v["lo"][2]
    return [
        f"The views are projected from the assembly STEP file and the STEP files of the 2 battery trays (hidden line "
        f"removal) and show {n_parts} parts. Not shown: the bodies of the electronics layout (ESCs, batteries, wires, "
        "receiver; simple bodies, not part of the build). The STEP files are the master geometry: dimensions that are not "
        "shown are taken from the model and from the drawings of the parts.",
        "Heights from z = 0, the bottom face of the speedrun chassis plate; the carbon chassis plate and the front "
        f"splitter plate of the dual motor setup lie at z = {zmin:.1f} to 2.0.",
        f"The wheels are not modelled. Side view: tyres Ø{2 * r:.0f} as phantom lines on the wheel centre planes "
        f"({v['wheel_offset']:.2f} inside the outer faces of the hex hubs) and the ground at the wheel radius {r:.0f} "
        f"below the axles: ride height front {v['ride']['A']:.1f}, rear {v['ride']['B']:.1f} (from z = 0).",
        "Track: outer face to outer face of the hex hubs. Wheelbase and overhangs: from the axle axes at the outer "
        "faces of the hex hubs.",
        f"Front: caster {AD.angle(v['caster'])} (kingpin axis, {v['caster_top']}), kingpin axes {v['kingpin_dist']:.1f} "
        f"apart at the height of the axle, {AD.toe_text(v['toe']['A'])}, camber {AD.angle(v['camber']['A'])}. Rear: "
        f"{AD.toe_text(v['toe']['B'])} on each side (axle axes in the top view), camber {AD.angle(v['camber']['B'])}.",
        track,
        f"Overall length: from the {', '.join(v['ext']['ymin'])} (End B) to the {', '.join(v['ext']['ymax'])} "
        f"(End A). Overall width: {', '.join(v['ext']['x'])}. Overall height: top of the {', '.join(v['ext']['zmax'])}.",
        "End A: front (front splitter, steering). End B: rear (2 motors on the spur gear).",
        "Parts, status and check results: readme of the dual motor setup (cad/dual_motor). Technical drawings of the "
        "parts: readme of the directory of each part.",
    ]


def write_readme(v, n_parts):
    def mm(x):
        return f"{x:.1f} mm"
    ride = f"ground to z = 0 (wheel radius {v['wheel_r']:.0f}, wheels not modelled)"
    rows = [("Overall length", mm(v["length"]),
             f"{', '.join(v['ext']['ymin'])} (End B) to {', '.join(v['ext']['ymax'])} (End A)"),
            ("Overall width", mm(v["width"]), ", ".join(v["ext"]["x"])),
            ("Width of the chassis plate", mm(v["plate_width"]), "chassis plate"),
            ("Overall height", mm(v["height"]), f"from z = 0 to the top of the {', '.join(v['ext']['zmax'])}"),
            ("Wheelbase", mm(v["wheelbase"]), "axle axes at the outer faces of the hex hubs"),
            ("Front overhang", mm(v["overhang"]["A"]), f"front axle axis to the {', '.join(v['ext']['ymax'])}"),
            ("Rear overhang", mm(v["overhang"]["B"]), f"rear axle axis to the {', '.join(v['ext']['ymin'])}"),
            ("Track front (End A)", mm(v["track"]["A"]), "outer face to outer face of the hex hubs"),
            ("Track rear (End B)", mm(v["track"]["B"]), "outer face to outer face of the hex hubs"),
            ("Axle height front", mm(v["axle_z"]["A"]), "from z = 0"),
            ("Axle height rear", mm(v["axle_z"]["B"]), "from z = 0"),
            ("Ride height front", mm(v["ride"]["A"]), ride),
            ("Ride height rear", mm(v["ride"]["B"]), ride),
            ("Height of the front shock tower", mm(v["tower_front"][5]), "from z = 0"),
            ("Width of the front splitter", mm(v["splitter_width"]), "front splitter (End A)"),
            ("Distance of the front kingpin axes", mm(v["kingpin_dist"]), "at the height of the front axle"),
            ("Caster", AD.angle(v["caster"]), f"front kingpin axis to the vertical, {v['caster_top']}"),
            ("Toe front", AD.toe_value(v["toe"]["A"]), "axle axes in the top view"),
            ("Toe rear", AD.toe_value(v["toe"]["B"]), "axle axes in the top view, each side"),
            ("Camber front and rear", f"{AD.angle(v['camber']['A'])}, {AD.angle(v['camber']['B'])}",
             "axle axes in the view from the end")]
    lines = ["# Dual motor setup: assembly drawing", "", "## Table of contents", "* [Overview](#overview)",
             "* [Main dimensions](#main-dimensions)", "* [Sheet](#sheet)", "* [Files](#files)",
             "* [Generating the drawing](#generating-the-drawing)", "", "## Overview",
             "* Assembly drawing of the speedrun chassis with the dual motor setup: views and main dimensions, one sheet "
             "A3, first angle projection, scale 1:2.",
             f"* The views are projected from the assembly STEP file and the STEP files of the 2 battery trays (hidden line "
             f"removal) and show {n_parts} parts. Not shown: the bodies of the electronics layout (ESCs, batteries, wires, "
             "receiver), which are not part of the build. All dimensions are read from the model.",
             "* Views: side view from the left side of the car (End A left), top view below it, view from End A (front) "
             "right of it.",
             "* The wheels are not modelled. The side view shows the tyres as phantom lines and the ground, from which the "
             "ride height is measured. Heights are measured from z = 0, the bottom face of the speedrun chassis plate (the "
             "carbon chassis plate of the dual motor setup lies at z = -1.0 to 2.0).",
             "* Description of the parts, status and check results: [dual motor setup](../readme.md). Technical drawings "
             "of the parts: readme of the directory of each part.",
             "* This page is generated by `scripts/dual_motor/generate_assembly_drawing_dual_motor.py`.", "",
             "## Main dimensions", "| Dimension | Value | Reference |", "|:---|:---|:---|"]
    lines += [f"| {a} | {b} | {c[0].upper() + c[1:]} |" for a, b, c in rows]
    lines += ["", f"Track measured by the owner on the original car: {AD.MEASURED_TRACK:.1f} mm front and rear (outer face "
              "to outer face of the hex hubs)." if any(abs(v["track"][e] - AD.MEASURED_TRACK) >= 0.05 for e in AD.ENDS) else
              f"The model has the track measured by the owner on the original car ({AD.MEASURED_TRACK:.1f} mm front and "
              "rear).",
              "", "## Sheet", "",
              f"![Speedrun chassis with dual motor setup, assembly drawing, sheet 1]({AD.STEM}_technical_drawing_sheet_1.png)",
              "", "## Files", "| File | Content |", "|:---|:---|",
              f"| `{AD.STEM}_technical_drawing.pdf` | Assembly drawing, 1 sheet A3 |",
              f"| `{AD.STEM}_technical_drawing_sheet_1.png` | The sheet as an image (150 dpi) |",
              f"| `{AD.STEM}.step` | Assembly (master geometry; the battery trays are not in the assembly file), generated "
              "by `scripts/dual_motor/generate_dual_motor.py` |",
              "", "## Generating the drawing",
              "The drawing is generated from the STEP files (from the root directory of the repository; packages cadquery "
              "and matplotlib). After a change of the assembly or of the battery trays, their generators run first, then:",
              "", "```bash", "python scripts/dual_motor/generate_assembly_drawing_dual_motor.py", "```", "",
              "The option `--date` sets the date in the title block."]
    with open(os.path.join(AD.FOLDER, "readme.md"), "w", encoding="utf-8") as f:
        f.write("\n".join(lines) + "\n")


AD.title_rows = title_rows
AD.note_lines = note_lines


def main():
    parser = argparse.ArgumentParser(description="Assembly drawing of the whole car with the dual motor setup.")
    parser.add_argument("--date", default=datetime.date.today().isoformat())
    args = parser.parse_args()
    parts = drawing_parts()
    v = AD.model_values(parts)
    print(f"{len(parts)} parts; length {v['length']:.2f}, width {v['width']:.2f}, height {v['height']:.2f} "
          f"(lowest point z = {v['lo'][2]:.2f}); wheelbase {v['wheelbase']:.2f}; track front {v['track']['A']:.2f}, "
          f"rear {v['track']['B']:.2f}; plate {v['plate_width']:.2f}; splitter {v['splitter_width']:.2f}; ride height "
          f"front {v['ride']['A']:.2f}, rear {v['ride']['B']:.2f}")
    print("  extremes:", v["ext"])
    fig = AD.draw_sheet(parts, v, args.date)
    pdf = os.path.join(AD.FOLDER, f"{AD.STEM}_technical_drawing.pdf")
    TD.save([fig], pdf, os.path.join(AD.FOLDER, f"{AD.STEM}_technical_drawing"))
    write_readme(v, len(parts))
    print("wrote", pdf, "and", os.path.join(AD.FOLDER, "readme.md"))


if __name__ == "__main__":
    main()
