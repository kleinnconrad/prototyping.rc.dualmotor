"""Renders (Cycles) of the dual motor setup: the car with the parts of the dual motor setup.

Style of the renders of the speedrun repository and of the repository prototyping.rc.leanbuild: the render stage of
scripts/cad/render_speedrun_assembly.py (copy, unchanged) with its materials, lights and view transform (carbon plates
with a 2x2 twill weave under a clear coat, machined aluminium, grey ground, 3 area lights, AgX). The wheels are simple
bodies for the picture only, as in the speedrun renders; the car stands on its tyres.

Parts: the assembly of the dual motor setup (assembly/dual_motor_assembly.step: speedrun chassis with the chassis plate,
the dual motor mount, the 2 motors and pinions, the front splitter and the rear splitter of the dual motor setup, the
top brace and the fan holder with the 2 fans) and the
2 battery trays
(generate_battery_trays_dual_motor.py: carbon plates with their washers, nuts and screws). Without the batteries
and the straps, as in the speedrun renders; the view
electronics adds the ESCs, the batteries, the straps, the receiver and the wires of the electronics layout
(generate_dual_motor_electronics.py, simple bodies).

Look of the parts (picture only): chassis plate, top brace, fan holder, shock towers, front and rear splitter, battery
trays and the top plate of the servo mount carbon (chassis plate of the dual motor setup: carbon 3.0 mm, owner); dual motor mount, bulkheads, pivot blocks,
wishbones, running gear and steering aluminium; centre shaft support PA12 (grey); motors dark metal.

Outputs (renders/):
* 1_car.png: view from the front right (End A), with the wheels; 1_car_no_tyres.png: the same without the wheels
* 2_top.png: top view (parallel projection, End A at the top); 3_side.png: side view (parallel projection)
* 4_end_b.png: End B with the rear splitter from the outer end, without the wheels
* 5_dual_motor.png: dual motor mount, motors, pinions and spur gear from the middle of the car, without the wheels, the
  top brace, the fan holder and the shock towers
* 6_battery_trays.png: the battery tray of the right side (plate, washers and nuts), without the wheels
* 7_electronics.png: the car with the electronics layout, without the wheels
* 8_fan_holder.png: the fan holder with the 2 fans on the top brace above the motors, without the wheels

Usage (from the root directory of the repository, after generate_dual_motor.py, generate_battery_trays_dual_motor.py and
generate_front_splitter_dual_motor.py):
    uv run --with bpy python scripts/dual_motor/render_dual_motor.py [--reuse] [--views car,top,...]
        [--size 1600x1070] [--samples 64] [--root <folder>]

--reuse renders from the STL files of the last run (out/render_dual_motor/stl). Each view is rendered in its own
process (approx. 1 min per picture on 4 CPU cores).

Requires the packages cadquery and bpy (Blender as a Python module, bpy 5.3 needs Python 3.13).
"""
import argparse
import json
import math
import os
import re
import subprocess
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.abspath("scripts/cad"))
import render_speedrun_assembly as R  # noqa: E402
import paths as PA  # noqa: E402

STL_DIR = "out/render_dual_motor/stl"
# group of a part by its name (first match; the names of the assembly): keys of the speedrun renders
GROUPS = (("fan holder plate", "fan_holder"), ("fan left", "fan"), ("fan right", "fan"),
          ("of the fan holder", "fan_screws"), ("of the fans", "fan_screws"), ("chassis plate", "plate"), ("lower bulkhead", "lower"), ("upper bulkhead", "upper"), ("top brace", "brace"),
          ("front shock tower", "tower_front"), ("rear shock tower", "tower_rear"),
          ("splitter mounting plate", "splitter_mount"), ("splitter plate", "splitter"),
          ("splitter screws", "splitter_screws"), ("body post", "bodypost"), ("battery tray", "battery_tray"),
          ("centre shaft support", "shaft_support"), ("pivot block", "pivot"), ("motor shaft", "drive"),
          ("dual motor mount", "mount"), ("cap of the motor mount", "mount"), ("motor 3652SL", "motor"),
          ("centre driveshaft", "shaft"), ("cup joint", "cup"), ("outdrive", "cup"), ("pinion", "drive"),
          ("spur gear", "drive"), ("bearing", "drive"), ("diff", "diff"), ("spool", "diff"), ("wishbone", "arm"),
          ("hinge pin", "link"), ("rod ends", "rodend"), ("turnbuckle", "link"), ("ball stud", "link"),
          ("ball end", "link"), ("bellcrank ball", "link"), ("damper spring", "spring"), ("damper", "damper"),
          ("spring retainer", "damper"), ("C-hub", "upright"), ("steering knuckle", "upright"),
          ("hub carrier", "upright"), ("hex hub", "axle"), ("axle", "axle"), ("CVD", "cvd"),
          ("sway bar holder", "steer"), ("sway bar", "swaybar"), ("servo mount", "steer"), ("servo horn", "steer"),
          ("servo", "servo"), ("steering post", "steer"), ("bellcrank", "steer"), ("steering bridge", "steer"))
# look of the groups that the speedrun renders do not have, and of the chassis plate of the dual motor setup (carbon)
R.LOOK.update({"fan_holder": "carbon", "fan": "rodend", "fan_screws": "hardware", "plate": "carbon", "battery_tray": "carbon", "motor": "motor", "esc": "motor", "escfan": "hardware", "battery": "rodend",
               "strap": "rodend", "xt60": "spring", "receiver": "pa12", "plug": "rodend", "junction": "cap",
               "motorwire": "hardware", "red": "spring", "black": "rodend", "signal": "pa12", "servocable": "pa12"})
ELEC_KEYS = ("esc", "escfan", "battery", "strap", "xt60", "receiver", "plug", "junction", "motorwire", "red", "black",
             "signal", "servocable")
NO_WHEELS = R.WHEEL_KEYS + ELEC_KEYS
# Positions in the frame of the pictures: x across the car, y along the car from the middle of its length (End A at +y),
# z up. With the rear splitter (2026-12-19) the car is 31.5 mm longer at End B: its middle lies 15.77 mm nearer to End B
# (YS); the views of a part of the car keep their position on the car, the views of the whole car show the longer car.
YS = 15.77
VIEWS = {
    "car": dict(out="renders/1_car.png", hide=ELEC_KEYS, cam=(388, 443, 298), target=(0, 0, 18), lens=50,
                size=(1600, 1070)),
    "carbare": dict(out="renders/1_car_no_tyres.png", hide=NO_WHEELS, cam=(388, 443, 298), target=(0, 0, 18), lens=50,
                    size=(1600, 1070)),
    "top": dict(out="renders/2_top.png", hide=ELEC_KEYS, cam=(0, 0, 800), target=(0, 0, 0), lens=0, scale=535.0,
                size=(1070, 1600), top=True),
    "side": dict(out="renders/3_side.png", hide=ELEC_KEYS, cam=(800, 0, 26), target=(0, 0, 26), lens=0, scale=505.0,
                 size=(1600, 560)),
    "end_b": dict(out="renders/4_end_b.png", hide=NO_WHEELS, cam=(-165, -425, 150), target=(-14, -185, 14), lens=50,
                  size=(1600, 1070)),
    "dual_motor": dict(out="renders/5_dual_motor.png",
                       hide=NO_WHEELS + ("brace", "tower_front", "tower_rear", "fan_holder", "fan", "fan_screws"),
                       cam=(-60, 40 + YS, 230), target=(0, -112 + YS, 20), lens=50, size=(1600, 1070)),
    "battery": dict(out="renders/6_battery_trays.png", hide=NO_WHEELS, cam=(330, 120 + YS, 220),
                    target=(70, -44 + YS, 10), lens=50, size=(1600, 1070)),
    "electronics": dict(out="renders/7_electronics.png", hide=R.WHEEL_KEYS, cam=(195, 255 + YS, 300),
                        target=(0, -50 + YS, 20), lens=50, size=(1600, 1070)),
    "fan_holder": dict(out="renders/8_fan_holder.png", hide=NO_WHEELS, cam=(-150, 50 + YS, 190),
                       target=(0, -95 + YS, 32), lens=50, size=(1600, 1070)),
}
R.VIEWS = VIEWS                    # the render stage of the speedrun script reads the views from its module


def group(name):
    for text, key in GROUPS:
        if text in name:
            return key
    return "link"


def parts(assembly, plate_geom):
    """Parts of the picture: list of (name, key, solid)."""
    from generate_dual_motor import read_assembly
    import generate_battery_trays_dual_motor as BTD
    import generate_dual_motor_electronics as E
    out = []
    for nm, s, _ in read_assembly(assembly):
        name = nm.replace("_", " ").rsplit(" ", 1)[0]               # without the index of the assembly
        out.append((name, group(name), s))
    trays = BTD.car_parts(plate_geom)
    out += [(n, "battery_tray", s) for n, k, s in trays if k == "tray"]
    out += [(n, "link", s) for n, k, s in trays if k in ("washer", "nut", "screw")]            # stock parts of the trays
    out += [(n, k, s) for n, k, s, _ in E.electronics(plate_geom) if k in ELEC_KEYS]
    return out


def export(folder, assembly, plate_geom):
    """One STL file per part (material__number_name.stl) and scene.json, as the speedrun render script."""
    own = parts(assembly, plate_geom)
    extra, centres = R.wheels(own)
    os.makedirs(folder, exist_ok=True)
    for f in os.listdir(folder):
        if f.endswith(".stl"):
            os.remove(os.path.join(folder, f))
    lo, hi, keys = [1e9] * 3, [-1e9] * 3, {}
    for k, (name, key, s) in enumerate(own + extra):
        slug = re.sub(r"[^a-z0-9]+", "_", name.lower()).strip("_")
        file = f"{R.material(name, key)}__{k:03d}_{slug}.stl"
        keys[file] = key
        s.exportStl(os.path.join(folder, file), tolerance=0.02, angularTolerance=0.1)
        if key not in R.WHEEL_KEYS + ELEC_KEYS:        # extent of the car (the bounding box of the solid can be larger)
            v = np.fromfile(os.path.join(folder, file), dtype=R.STL_TRIANGLE, offset=84)["v"].reshape(-1, 3)
            lo = [min(a, float(b)) for a, b in zip(lo, v.min(axis=0))]
            hi = [max(a, float(b)) for a, b in zip(hi, v.max(axis=0))]
    (ya, za), (yb, zb) = centres["End A"], centres["End B"]
    rake = math.atan2(zb - za, ya - yb)                # rotation about x that puts both axles at the same height
    y_mid = (lo[1] + hi[1]) / 2
    scene = {"rake_deg": math.degrees(rake), "y_mid": y_mid, "wheel_centres": centres, "extent": [lo, hi],
             "parts": len(own), "keys": keys,
             "ground_z": (ya - y_mid) * math.sin(rake) + za * math.cos(rake) - R.TYRE[0] / 2}
    with open(os.path.join(folder, "scene.json"), "w", encoding="utf-8") as f:
        json.dump(scene, f, indent=1)
    print(f"Wrote {len(own)} parts and {len(extra)} bodies of the wheels to {folder}: rake {scene['rake_deg']:.2f} deg, "
          f"ground {scene['ground_z']:.1f} mm, middle of the car y = {y_mid:.1f} mm")


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--reuse", action="store_true", help="render from the STL files of the last run")
    ap.add_argument("--views", default=",".join(VIEWS), help="views, separated by commas (default: all): %(default)s")
    ap.add_argument("--size", help="size of the picture in pixels, width x height (default: size of the view)")
    ap.add_argument("--samples", type=int, default=64, help="Cycles samples per pixel")
    ap.add_argument("--stl", default=STL_DIR, help="folder of the STL files")
    ap.add_argument("--root", default=PA.ROOT, help="root folder of the part folders (default: %(default)s)")
    ap.add_argument("--out", help="file of the picture (one view only; default: renders/)")
    ap.add_argument("--render-only", action="store_true", help=argparse.SUPPRESS)   # one view in this process
    a = ap.parse_args()
    views = a.views.split(",")
    if a.render_only:
        size = tuple(int(v) for v in a.size.split("x")) if a.size else VIEWS[views[0]]["size"]
        out = a.out or VIEWS[views[0]]["out"]
        os.makedirs(os.path.dirname(os.path.abspath(out)), exist_ok=True)
        R.render(a.stl, out, views[0], size, a.samples)
        return
    if not a.reuse:
        export(a.stl, PA.assembly(a.root), PA.plate_geom(a.root))
    for v in views:                        # bpy in its own process: one scene per process, apart from cadquery
        cmd = [sys.executable, os.path.abspath(__file__), "--render-only", "--views", v, "--samples", str(a.samples),
               "--stl", a.stl]
        if a.size:
            cmd += ["--size", a.size]
        if a.out:
            cmd += ["--out", a.out]
        subprocess.run(cmd, check=True)


if __name__ == "__main__":
    main()
