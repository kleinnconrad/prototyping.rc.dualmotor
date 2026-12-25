#!/usr/bin/env python3
"""Setup drawing of the dual motor setup: technical drawing of the latest setup sheet as an SVG file.

Uses scripts/cad/generate_setup_drawing.py of the repository prototyping.rc.speedrun (copy, unchanged): side view, plan
view, front and rear view with the values of the latest setup sheet in setup_sheets, parameter list, revision table and
title block. This script supplies the files and the views of the dual motor setup:

* Views of the car: cad/dual_motor/assembly/dual_motor_assembly_setup_views.json, projected from the CAD model by
  generate_setup_views_dual_motor.py. The wheels, the spur gear and the 2 pinions are drawn from the setup sheet.
* Plan view: 2 motors, 2 pinions, 2 ESCs and 2 batteries.
* Tire diameter: from the setup sheet (tire_diameter_mm; this repository has no tire spec).
* Marker S: values taken over from the setup sheet of the speedrun car (meta: taken_over in the setup sheet), not yet
  confirmed for the dual motor setup. Values that are null are shown as "to be set" (on the car).
* Top speed with fully charged packs: formula of the owner (docs/motor_mount.md, top speed formula) with the exact final
  drive ratio, spur gear / pinion x 42 / 17; the setup sheet has the rounded ratios.
* Wider sheet: the car is longer than the speedrun car (rear splitter).

Usage (from the root directory of the repository):
    python scripts/dual_motor/generate_setup_drawing_dual_motor.py [--output PATH] [--theme light|dark]

Output: docs/dual_motor_setup_drawing.svg (light theme, readme). The workflow deploy_pages.yml generates the drawing in
the dark theme for the GitHub page. Requires the package pyyaml.
"""
import argparse
import copy
import json
import os
import sys
from pathlib import Path

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
ROOT_DIR = Path(HERE).parent.parent
sys.path.insert(0, str(ROOT_DIR / "scripts" / "cad"))
import generate_setup_drawing as SD  # noqa: E402
import paths as PA  # noqa: E402

VIEWS_FILE = ROOT_DIR / PA.ROOT / PA.SETUP_VIEWS
SD.ROOT_DIR = ROOT_DIR
SD.SETUP_DIR = ROOT_DIR / "setup_sheets"
SD.VIEWS_FILE = VIEWS_FILE
SD.SHEET_WIDTH = 1500
AXLE_VIEW_X = SD.SHEET_WIDTH - 235.0            # center line of the front and the rear view
INTERNAL_RATIO = (42, 17)                       # teeth of the ring gear and of the bevel pinion
GEO, DRIVE, ELEC = "suspension_and_geometry", "drivetrain", "electronics_and_control"
S, MARGIN = SD.S, SD.MARGIN
VALUE = {"fill": SD.ACCENT, "font_weight": 700}
SD.KEY_INFO.update({
    "tire_diameter_mm": ("Tire diameter", " mm"),
    "pinion_gear_t": ("Pinions (one per motor)", " T"),
    "lipo_packs": ("LiPo packs (one per motor)", ""),
    "lipo_cells": ("LiPo cells per pack", ""),
    "lipo_capacity_mah": ("LiPo capacity per pack", " mAh"),
    "max_discharge_c": ("Max. discharge per pack", " C"),
    "max_current_a": ("Max. current per pack", " A"),
    "motor_count": ("Motors", ""),
    "esc_count": ("ESCs (one per motor)", ""),
    "esc_a": ("ESC rating (each)", " A"),
})
# Texts of the speedrun car in the unchanged functions of the speedrun script
TEXTS = {"latest setup of the speedrun chassis": "latest setup sheet of the dual motor car",
         ">prototyping.rc.speedrun<": ">prototyping.rc.dualmotor<"}
_format_value, _describe_changes, _derived_rows = SD.format_value, SD.describe_changes, SD.derived_rows


def format_value(key, value):
    """Values that are null are still to be set; a part that is not installed stays "none"."""
    return "to be set" if value is None and key not in SD.COMPONENT_KEYS else _format_value(key, value)


def describe_changes(previous, current):
    """First setup sheet: the note of the sheet."""
    if previous is None and current.meta.get("note"):
        return [str(current.meta["note"])]
    return _describe_changes(previous, current)


def derived_rows(car):
    """Derived values with the exact final drive ratio and the formula of the speed (fully charged packs only)."""
    setup = car.setup
    ring, pinion = INTERNAL_RATIO
    exact = setup.number_value(DRIVE, "spur_gear_t") / setup.number_value(DRIVE, "pinion_gear_t") * ring / pinion
    if abs(exact - setup.number_value(DRIVE, "final_drive_ratio", exact)) > 0.006:
        raise SystemExit(f"{setup.path.name}: final_drive_ratio does not fit the gears ({exact:.2f})")
    car = copy.copy(car)
    car.setup = copy.copy(setup)
    car.setup.properties = {**setup.properties, DRIVE: {**setup.section(DRIVE), "final_drive_ratio": exact}}
    rows = [row for row in _derived_rows(car) if not str(row[0]).startswith("No-load speed, nominal")]
    return rows + [
        (None, f"= motor kV × pack voltage / (spur / pinion × {ring} / {pinion}) × tire circumference", False, False)]


SD.format_value, SD.describe_changes, SD.derived_rows = format_value, describe_changes, derived_rows


def load_vehicle(setup):
    """Views and reference values of the CAD model, tire diameter from the setup sheet."""
    data = json.loads(VIEWS_FILE.read_text(encoding="utf-8"))
    diameter = setup.number_value(GEO, "tire_diameter_mm")
    if diameter is None:
        raise SystemExit(f"{setup.path.name}: tire_diameter_mm is missing")
    return {"views": data["views"], "model": data["model"], "tire_diameter": diameter}


def taken_over(setup):
    """Keys of the values taken over from the speedrun car and the name of their source."""
    data = setup.meta.get("taken_over") or {}
    keys = set(data.get("keys") or ())
    unknown = keys - {key for section in setup.properties.values() for key in section}
    if unknown:
        raise SystemExit(f"{setup.path.name}: taken_over names unknown keys: {', '.join(sorted(unknown))}")
    return keys, str(data.get("source") or "speedrun sheet")


def taken_over_marker(sheet, center, size=6.5):
    sheet.circle(center, size, "revision")
    sheet.text(center[0], center[1] + 3.4, "S", 9, "middle", fill=SD.ACCENT, weight=700)


# ---------------------------------------------------------------------------
# Views
# ---------------------------------------------------------------------------

class SideViewSheet(SD.Sheet):
    """Sheet for the side view: the dimension of the tire diameter lies behind the rear splitter; the diameter is a
    value of the setup sheet."""

    def __init__(self, items, tire_offset):
        super().__init__()
        self.items, self.tire_offset = items, tire_offset

    def dimension(self, a, b, offset, label, **options):
        if label.startswith("Ø"):
            offset, options = self.tire_offset, {**options, "accent": True}
        super().dimension(a, b, offset, label, **options)


class AxleViewSheet(SD.Sheet):
    """Sheet for the front and the rear view: the dimension of the tire width lies above the batteries, a long label of
    the differential lies above the center line instead of beside it."""

    def __init__(self, items, tire_width_offset, label_x0):
        super().__init__()
        self.items, self.tire_width_offset, self.label_x0 = items, tire_width_offset, label_x0

    def dimension(self, a, b, offset, label, accent=False, **options):
        super().dimension(a, b, self.tire_width_offset if accent else offset, label, accent=accent, **options)

    def callout(self, target, elbow, lines, side=1, **options):
        label, value = lines[0]
        if label == "Diff" and elbow[0] - 16 - SD.text_width(f"{label} {value}", 13.5) < self.label_x0:
            elbow = (target[0] + 30, elbow[1] - 11)
        super().callout(target, elbow, lines, side, **options)


def draw_axle_view(sheet, car, axle, ground_y, title_y):
    r, ride_height, tire = car.radius, car.ride_height(axle), car.tire_width(axle)
    top = max(car.model["boxes"][f"battery_{side}"][5] for side in ("right", "left"))
    offset = max(16.0, (top + ride_height - 2 * r) * S + 8) if axle == "rear" else 16.0      # batteries: rear view
    view = AxleViewSheet(sheet.items, offset, AXLE_VIEW_X - (car.wheel_y(axle) - tire / 2) * S + 4)
    return SD.draw_axle_view(view, car, axle, AXLE_VIEW_X, ground_y, title_y)


def draw_plan_view(sheet, car, origin_x, center_y, title_y):
    """Plan view with 2 motors, 2 pinions, 2 ESCs and 2 batteries."""
    proj = SD.Projection(origin_x, center_y)
    wb, r = car.wheelbase, car.radius
    sheet.text(MARGIN + 28, title_y, "Plan view (from above)", 16, weight=700)
    SD.draw_cad(sheet, car.views["plan"], lambda y, x: proj(car.u(y), x))

    # Spur gear and pinions of the setup sheet, seen on edge
    g0, g1 = car.gear_u
    motor_x = car.model["motor"]["axis_x"]
    for center, half in ((0.0, car.spur_diameter / 2), (motor_x, car.pinion_diameter / 2),
                         (-motor_x, car.pinion_diameter / 2)):
        sheet.polygon(proj.poly([(g0, center - half), (g1, center - half), (g1, center + half), (g0, center + half)]),
                      "part")

    # Wheels with toe angle, toe-in positive
    for axle, axle_x in (("front", 0.0), ("rear", wb)):
        toe = car.toe_front if axle == "front" else car.toe_rear
        width, height = 2 * r * S, car.tire_width(axle) * S
        for side in (1, -1):
            center = proj(axle_x, side * car.wheel_y(axle))
            nut_y = center[1] - height / 2 - 2.5 * S if side > 0 else center[1] + height / 2
            reach = width / 2 + 10 * S
            sheet.group([
                SD.tag("rect", x=center[0] - width / 2, y=center[1] - height / 2, width=width, height=height,
                       rx=3 * S, cls="tire"),
                SD.tag("rect", x=center[0] - 4.5 * S, y=nut_y, width=9 * S, height=2.5 * S, cls="part"),
                SD.tag("line", x1=center[0] - reach, y1=center[1], x2=center[0] + reach, y2=center[1],
                       cls="center-accent" if toe else "center"),
            ], -side * toe, center)

    # Center lines
    sheet.line(proj(car.u_min - 8, 0), proj(car.u_max + 8, 0), "center")
    for axle, axle_x in (("front", 0.0), ("rear", wb)):
        reach = car.wheel_y(axle) + car.tire_width(axle) / 2 + 5
        sheet.line(proj(axle_x, -reach), proj(axle_x, reach), "center")

    # Labels inside the batteries and the ESCs
    for side in ("right", "left"):
        x, y = proj(*SD.box_center(car, f"battery_{side}"))
        sheet.text(x, y - 3, ["LiPo ", (f"{car.value(ELEC, 'lipo_cells')} {car.value(ELEC, 'lipo_capacity_mah')}",
                                        VALUE)], 13, "middle")
        sheet.text(x, y + 13, [(f"{car.value(ELEC, 'max_discharge_c')}, max. {car.value(ELEC, 'max_current_a')}",
                                VALUE)], 12, "middle")
        x, y = proj(*SD.box_center(car, f"esc_{side}"))
        sheet.text(x, y - 3, "ESC", 12, "middle")
        sheet.text(x, y + 13, [(car.value(ELEC, "esc_a"), VALUE)], 12, "middle")

    # Callouts above (right side of the car) and below (left side of the car)
    top, bottom = proj(0, car.y_max)[1], proj(0, -car.y_max)[1]
    row = 17.0
    front_wheel = proj(-r + 3, car.wheel_y("front"))
    sheet.callout(front_wheel, (front_wheel[0] - 18, top - 24), [("Toe front", car.value(GEO, "front_toe_deg"))],
                  side=-1)
    (su0, _), (sy0, sy1), _ = car.box("servo")
    servo = proj(su0 + 4, (sy0 + sy1) / 2)
    sheet.callout(servo, (servo[0] - 12, top - 24 - 2 * row),
                  [("Servo", f"{car.value(ELEC, 'steering_type')}, {car.value(ELEC, 'steering_torque_nm')}"),
                   ("Servo saver", car.value(GEO, "servo_saver")), ("Gyro gain", car.value(ELEC, "gyro_gain"))])
    motor = proj(min(car.u(y) for y in car.model["motor"]["y"]) + 5, motor_x)
    sheet.callout(motor, (motor[0] - 8, top - 24 - 2 * row),
                  [(f"Motors {car.value(ELEC, 'motor_count')} x",
                    f"{car.value(ELEC, 'motor_type')}, {car.value(ELEC, 'motor_kv')}")])
    pinion = proj((g0 + g1) / 2, motor_x)
    sheet.callout(pinion, (pinion[0] - 24, top - 24 - row),
                  [(f"Pinions {car.value(ELEC, 'motor_count')} x",
                    f"{car.value(DRIVE, 'pinion_gear_t')}, spur {car.value(DRIVE, 'spur_gear_t')}"),
                   ("Final drive", car.value(DRIVE, "final_drive_ratio"))])

    # The differentials are named in the front and rear view
    sway_label = car.value(GEO, "sway_bars")
    (fu0, _), _, _ = car.box("sway_bar_front")
    front_bar = proj(fu0 + 2, -24)
    sheet.callout(front_bar, (front_bar[0] - 14, bottom + 24), [("Sway bar front", sway_label)], side=-1)
    rear_wheel = proj(wb + r - 3, -car.wheel_y("rear"))
    sheet.callout(rear_wheel, (rear_wheel[0] - 14, bottom + 24), [("Toe rear", car.value(GEO, "rear_toe_deg"))],
                  side=-1)
    (_, ru1), _, _ = car.box("sway_bar_rear")
    rear_bar = proj(ru1 - 2, -24)
    sheet.callout(rear_bar, (rear_bar[0] - 8, bottom + 24 + row + 6), [("Sway bar rear", sway_label)], side=-1)
    return bottom + 24 + row + 6


# ---------------------------------------------------------------------------
# Sheet elements
# ---------------------------------------------------------------------------

def draw_legend(sheet, x, y, setup, has_previous):
    sheet.text(x, y, "Legend", 14, weight=700)
    keys, source = taken_over(setup)
    rows = [("value", "Setup sheet value"), ("cad", "Car (CAD model)"), ("part", "From the setup sheet"),
            ("center", "Center line, axis"), ("center-accent", "Setup sheet angle")]
    if keys:
        rows.insert(1, ("taken_over", f"From {source}"))
    if has_previous:
        rows.insert(1, ("revision", f"Changed in rev. {setup.version}"))
    for index, (kind, text) in enumerate(rows):
        cx, cy = x + index % 2 * 190, y + 22 + index // 2 * 21
        if kind == "value":
            sheet.text(cx + 18, cy + 4.5, [("10°", VALUE)], 13, "middle")
        elif kind == "revision":
            sheet.revision_marker((cx + 18, cy), setup.version)
        elif kind == "taken_over":
            taken_over_marker(sheet, (cx + 18, cy))
        elif kind == "part":
            sheet.rect(cx + 4, cy - 6, 28, 12, "part")
        else:
            sheet.line((cx, cy), (cx + 36, cy), kind)
        sheet.text(cx + 46, cy + 4.5, text, 12.5)


def draw_notes(sheet, x, y, width, car):
    sheet.text(x, y, "Notes", 14, weight=700)
    keys, source = taken_over(car.setup)
    notes = [
        "Dimensions in mm, angles in degrees. Toe and camber are drawn per wheel. Ride height: ground to the bottom face "
        "of the chassis plate.",
        "Car: views of the CAD model (cad/dual_motor/assembly) with the ESCs and the batteries of the electronics layout, "
        f"at the ride heights of the setup sheet. Wheelbase {SD.format_length(car.wheelbase)} mm and track from the CAD "
        "model.",
        "Wheels, spur gear, pinions and angles are drawn from the setup sheet. Not shown: wires, receiver, battery "
        "straps, body.",
        "Generated by scripts/dual_motor/generate_setup_drawing_dual_motor.py. Do not edit manually.",
    ]
    if keys:
        notes.insert(3, f"S: value from {source}, not yet confirmed for the dual motor setup.")
    line_y = y + 22
    for note in notes:
        for line in SD.wrap_items(note.split(" "), width, 12, max_lines=5, separator=" "):
            sheet.text(x, line_y, line, 12, fill=SD.INK_SOFT)
            line_y += 17
        line_y += 3
    # Graphic scale bar, 100 mm at drawing scale
    bar_y = line_y + 6
    for index in range(10):
        sheet.rect(x + index * 10 * S, bar_y, 10 * S, 6, fill=SD.INK if index % 2 == 0 else SD.PAPER)
    sheet.rect(x, bar_y, 100 * S, 6, "grid")
    for value in (0, 50, 100):
        sheet.text(x + value * S, bar_y + 20, str(value), 11, "middle", fill=SD.INK_SOFT)
    sheet.text(x + 100 * S + 14, bar_y + 7, "mm (scale 1:2)", 11, fill=SD.INK_SOFT)
    return bar_y + 26


class TableSheet(SD.Sheet):
    """Sheet for the parameter table: marker S beside the values taken over from the speedrun car. A value changed in
    the latest revision has the revision marker of the speedrun script in the same place."""

    def __init__(self, items, labels):
        super().__init__()
        self.items, self.labels, self.last = items, labels, None

    def text(self, x, y, segments, size=13, anchor="start", **options):
        super().text(x, y, segments, size, anchor, **options)
        if size == 13 and anchor == "start":
            self.last = segments
        elif size == 13 and anchor == "end" and self.last in self.labels:
            taken_over_marker(self, (x + 14, y - 4.5))


def draw_parameter_table(sheet, car, previous, top):
    changed = {key for _, key in SD.changed_keys(previous, car.setup)}
    labels = {SD.describe_key(key)[0] for key in taken_over(car.setup)[0] - changed}
    return SD.draw_parameter_table(TableSheet(sheet.items, labels), car, previous, top)


# ---------------------------------------------------------------------------
# Assembly
# ---------------------------------------------------------------------------

def build_drawing(sheets):
    setup = sheets[-1]
    previous = sheets[-2] if len(sheets) > 1 else None
    car = SD.Car(load_vehicle(setup), setup)
    sheet = SD.Sheet()

    # The side view and the plan view share the horizontal position; the view arrow A sits 36 mm in front of the car
    origin_x, side_ground_y = MARGIN + 24 + (36 - car.u_min) * S, 330.0
    tire_offset = (max(car.u_max, car.wheelbase + car.radius) + 8 - car.wheelbase) * S
    SD.draw_side_view(SideViewSheet(sheet.items, tire_offset), car, origin_x, side_ground_y)
    half_width = max(car.width(axle) for axle in ("front", "rear")) / 2
    right_column_x = AXLE_VIEW_X - half_width * S
    draw_legend(sheet, right_column_x, 58, setup, previous is not None)
    draw_axle_view(sheet, car, "front", side_ground_y, 168)

    plan_title_y = 425.0
    plan_center_y = plan_title_y + 92 + car.y_max * S
    plan_bottom = draw_plan_view(sheet, car, origin_x, plan_center_y, plan_title_y)
    rear_bottom = draw_axle_view(sheet, car, "rear", plan_title_y + 200, plan_title_y)
    notes_bottom = draw_notes(sheet, right_column_x, rear_bottom + 36, SD.SHEET_WIDTH - MARGIN - 14 - right_column_x,
                              car)

    table_bottom = draw_parameter_table(sheet, car, previous, max(plan_bottom + 30, notes_bottom + 24))
    band_top = table_bottom + 22
    title_x0 = SD.SHEET_WIDTH - MARGIN - 520
    revisions_bottom = SD.draw_revision_table(sheet, sheets, MARGIN + 14, band_top, title_x0 - 26)
    bottom = max(revisions_bottom + 18, band_top + 186)
    SD.draw_title_block(sheet, setup, title_x0, bottom, SD.SHEET_WIDTH - MARGIN)
    height = bottom + MARGIN

    frame = SD.Sheet()
    SD.draw_frame(frame, height)
    sheet.items = frame.items + sheet.items
    svg = sheet.render(height)
    for old, new in TEXTS.items():
        if svg.count(old) != 1:
            raise SystemExit(f"text of the speedrun script found {svg.count(old)} times: {old}")
        svg = svg.replace(old, new)
    return svg


def main():
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--output", type=Path, default=ROOT_DIR / PA.DOCS / PA.SETUP_DRAWING,
                        help="path of the SVG file to write")
    parser.add_argument("--theme", choices=("light", "dark"), default="light",
                        help="light for the readme, dark for the GitHub page")
    args = parser.parse_args()
    sheets = SD.load_setup_sheets()
    if not sheets:
        raise SystemExit("no setup sheets found")
    svg = SD.apply_theme(build_drawing(sheets), args.theme)
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(svg, encoding="utf-8")
    print(f"wrote {args.output} from {sheets[-1].path.name}")


if __name__ == "__main__":
    main()
