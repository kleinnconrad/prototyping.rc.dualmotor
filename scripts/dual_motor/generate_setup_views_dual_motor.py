"""Views of the car for the setup drawing of the dual motor setup (generate_setup_drawing_dual_motor.py).

Uses the functions of scripts/cad/generate_setup_views.py of the repository prototyping.rc.speedrun (copy, unchanged):
views projected with hidden line removal, simplified and written to a JSON file, so that the setup drawing needs only
PyYAML. This script supplies the parts of the dual motor setup:

* Parts: the assembly (cad/dual_motor/assembly/dual_motor_assembly.step) and the simple bodies of the electronics
  layout (generate_dual_motor_electronics.py): 2 ESCs, 2 batteries and the 2 battery trays with their screws.
* Not in the views: the battery straps (they cover the labels of the batteries), the wires, the XT60 connectors and the
  receiver, the spur gear and the pinions (drawn from the setup sheet) and the wheels (not modelled, drawn with the toe
  and camber of the setup sheet).
* Motors: the CAD model has the pinions 47T on the spur gear 64T. The motors are moved across the car to the centre
  distance of the pinion and the spur gear of the latest setup sheet (backlash as in the CAD model). After a change of
  the gearing in a setup sheet, run this script again.
* Heights: z = 0 is the bottom face of the chassis plate, as in the views of the speedrun car. The carbon chassis plate
  of the dual motor setup lies at z = -1.0 to 2.0 in the assembly, so all parts are moved up by 1.0 mm.

Views and coordinates: see scripts/cad/generate_setup_views.py. The 4 views are projected in parallel processes.

Usage (from the root directory of the repository, after generate_dual_motor.py):
    python scripts/dual_motor/generate_setup_views_dual_motor.py

Output: cad/dual_motor/assembly/dual_motor_assembly_setup_views.json. Requires the packages cadquery, numpy and pyyaml.
"""
import concurrent.futures
import json
import multiprocessing
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.abspath("scripts/cad"))
import generate_assembly_drawing_dual_motor as ADD  # noqa: E402  (first: it sets the files of the assembly drawing)
import generate_dual_motor as DM  # noqa: E402
import generate_dual_motor_electronics as E  # noqa: E402
import generate_setup_drawing_dual_motor as SDD  # noqa: E402
import generate_setup_views as SV  # noqa: E402

AD, SD = ADD.AD, SDD.SD
OUT = SDD.VIEWS_FILE.relative_to(SDD.ROOT_DIR).as_posix()
NOT_IN_VIEWS = ("spur_gear", "pinion_47T_")
BODIES = ("esc", "escfan", "battery", "tray", "washer", "nut", "screw")   # electronics layout: keys of the bodies in the views
SIDES = ((1, "right"), (-1, "left"))
SHAPES = {}                                             # view: shapes (read by the processes of the views)


def setup_gearing():
    """Motor type and centre distance of the pinions and the spur gear of the latest setup sheet."""
    setup = SD.load_setup_sheets()[-1]
    kind = str(setup.value("electronics_and_control", "motor_type") or "").strip()
    if kind != f"{DM.MOTOR_D:.0f}{DM.MOTOR_L:.0f}":
        raise SystemExit(f"{setup.path.name}: motor {kind}, CAD model {DM.MOTOR_D:.0f}{DM.MOTOR_L:.0f}")
    pinion, spur = (setup.number_value("drivetrain", k) for k in ("pinion_gear_t", "spur_gear_t"))
    return kind, (pinion + spur) / 2 / SD.GEAR_PITCH_DP * 25.4 + DM.BACKLASH, setup.path.name


def car_parts(motor_x):
    """Parts of the views: list of (name, shape), z = 0 at the bottom face of the chassis plate, and the box of the
    spur gear of the CAD model."""
    raw = [(n, s) for n, s in ADD.drawing_parts() if not n.startswith("battery_tray")]
    raw += [(n.replace(" ", "_"), s) for n, k, s, _ in E.electronics(ADD.PA.plate_geom()) if k in BODIES]
    dz = -SV.box(raw, "chassis_plate")[2]
    parts = []
    for n, s in raw:
        dx = 0.0
        if n.startswith(("motor_3652SL", "motor_shaft")):
            dx = (motor_x - E.MOTOR_X) * (1 if n.endswith("right") else -1)
        parts.append((n, s.translate((dx, 0, dz))))
    gear = SV.box(parts, "spur_gear")
    return [(n, s) for n, s in parts if not n.startswith(NOT_IN_VIEWS)], gear


def project(name):
    return name, SV.view_lines(SHAPES[name], name)


def main():
    kind, motor_x, sheet = setup_gearing()
    parts, gear = car_parts(motor_x)
    v = AD.model_values(parts)
    wheel_y = {e: float(np.mean([v["W"][e][s][1] for s in ("right", "left")])) for e in ("A", "B")}
    middle = sum(wheel_y.values()) / 2

    def half(end):
        keep = []
        for n, s in parts:
            b = AD.bbox(s)
            front = (b[1] + b[4]) / 2 >= middle
            if n.startswith("chassis_plate") or front == (end == "A"):
                keep.append(s)
        return keep

    SHAPES.update(side=[s for _, s in parts], plan=[s for _, s in parts], front=half("A"), rear=half("B"))
    context = multiprocessing.get_context("fork")                     # the processes read the shapes of this process
    with concurrent.futures.ProcessPoolExecutor(min(len(SHAPES), os.cpu_count() or 1), mp_context=context) as pool:
        done = dict(pool.map(project, SHAPES))
    views = {name: done[name] for name in SV.VIEWS}
    for name, lines in views.items():
        print(f"{name}: {len(SHAPES[name])} parts, {len(lines)} lines, {sum(len(q) for q in lines)} points")

    wheels = {}
    for e, end in (("A", "front"), ("B", "rear")):
        w = v["W"][e]
        wheels[end] = {"y": round(wheel_y[e], 2), "z": round(float((w["right"][2] + w["left"][2]) / 2), 2),
                       "x": round(float((w["right"][0] - w["left"][0]) / 2), 2)}
    axis_z = round((gear[2] + gear[5]) / 2, 2)
    motor = SV.box(parts, "motor_3652SL_right")
    model = {
        "wheel_r": v["wheel_r"],
        "wheels": wheels,
        "wheelbase": round(float(v["wheelbase"]), 2),
        "ride_height": {"front": round(float(v["ride"]["A"]), 2), "rear": round(float(v["ride"]["B"]), 2)},
        "plate": SV.box(parts, "chassis_plate"),
        "caster": round(float(v["caster"]), 2),
        "gear": {"axis_z": axis_z, "y": [gear[1], gear[4]]},
        "motor": {"type": kind, "setup_sheet": sheet, "axis_x": round(motor_x, 2), "axis_z": axis_z,
                  "y": [motor[1], motor[4]], "diameter": DM.MOTOR_D},
        "boxes": {key: SV.box(parts, prefix) for key, prefix in (
            ("battery_right", "battery_right"), ("battery_left", "battery_left"), ("esc_right", "ESC_right"),
            ("esc_left", "ESC_left"), ("servo", "running_gear_servo$"),
            ("sway_bar_front", "running_gear_sway_bar_1.4_End_A"), ("sway_bar_rear", "running_gear_sway_bar_1.4_End_B"),
            ("shock_tower_front", "speedrun_front_shock_tower"), ("shock_tower_rear", "speedrun_rear_shock_tower"))},
    }
    data = {"description": __doc__.split("\n\n")[0], "source": AD.STEP,
            "generated_by": "scripts/dual_motor/generate_setup_views_dual_motor.py",
            "frame": "mm; x to the right side of the car, y toward End A (front), z up from the bottom face of the "
                     "chassis plate (z = -1.0 in the assembly)",
            "model": model, "views": views}
    with open(OUT, "w", encoding="utf-8") as f:
        json.dump(data, f, separators=(",", ":"))
        f.write("\n")
    print(f"wrote {OUT} ({os.path.getsize(OUT) / 1024:.0f} KB); wheelbase {model['wheelbase']}, motor axes "
          f"x = +-{motor_x:.2f} (CAD model {E.MOTOR_X:.2f}), wheels {wheels}, ride height {model['ride_height']}")


if __name__ == "__main__":
    main()
