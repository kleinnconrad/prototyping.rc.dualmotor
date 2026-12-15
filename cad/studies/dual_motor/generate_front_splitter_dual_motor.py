"""Generate the front splitter of the dual motor setup (End A): splitter plate and mounting plate from carbon 3.0 mm.

Own part, derived from the speedrun front splitter (repository prototyping.rc.speedrun): the same outlines and holes,
generated with its script scripts/cad/generate_front_splitter.py (copy, unchanged) and the parameters of this directory
(front_splitter_dual_motor_parameters.json). Owner (2026-12-15): the splitter matches the carbon chassis plate of the
dual motor setup (3.0 mm).

* Splitter plate 3.0 mm in the plane of the chassis plate of the study (3.0 mm): bottom faces flush at z = -1.0, top
  faces at z = 2.0 (the top face of the speedrun chassis plate, on which all other parts stand).
* Mounting plate 3.0 mm on the top faces of the chassis plate and of the splitter plate (z = 2.0 to 5.0); both plates
  can be cut from one carbon plate.
* Countersunk screws M3x10 from below with hex nuts M3 on the mounting plate; body posts on the mounting plate (1.0 mm
  higher than on the speedrun front splitter).

Checks: no overlap of the plates, the screws and the body posts with each other, with the chassis plate of the study
and with the parts of the assembly of the study at End A. Not checked here: the clearance to the front tyres (the
outline is the one of the speedrun front splitter: 3.95 mm at 45 degrees and 4 mm droop in the speedrun repository).

Usage (from the root directory of the repository, after generate_dual_motor_study.py):
    python cad/studies/dual_motor/generate_front_splitter_dual_motor.py [--plate-geom <json>] [--assembly <step>]
        [--out <directory>] [--no-check]

Outputs (in the directory of this script or the directory given with --out):
* front_splitter_dual_motor_plate.step / .stl / .dxf and front_splitter_dual_motor_plate_geometry.json
* front_splitter_dual_motor_mounting_plate.step / .stl / .dxf and front_splitter_dual_motor_mounting_plate_geometry.json
  (STEP, STL and geometry data in the position in the car; the DXF files for the order in the frame of the plate)

Requires the packages cadquery and ezdxf.
"""
import argparse
import json
import os
import sys
import time

import cadquery as cq

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.abspath("scripts/cad"))
import generate_front_splitter as FS  # noqa: E402
from generate_bulkhead_lower import load_params  # noqa: E402
from generate_solid import plate_solid  # noqa: E402

PARAMS = os.path.join(HERE, "front_splitter_dual_motor_parameters.json")
PLATE_GEOM = os.path.join(HERE, "chassis_plate_dual_motor_study_geometry.json")
ASSEMBLY = os.path.join(HERE, "dual_motor_study_assembly.step")
STEMS = {"splitter": "front_splitter_dual_motor_plate", "mount": "front_splitter_dual_motor_mounting_plate"}
TOP = 2.0                      # top face of the chassis plate (as the speedrun chassis plate): the other parts stand on it
NAMES = {"splitter": "front splitter plate (dual motor) End A",
         "splitter_mount": "front splitter mounting plate (dual motor) End A",
         "splitter_screws": "front splitter screws M3 and hex nuts End A"}


def setup(plate_geom=PLATE_GEOM):
    """Parameters; the script of the speedrun front splitter builds the parts with the bottom face of the chassis plate
    at z = 0 and its top face at z = plate_t; car_parts moves them down so that the top face lies at TOP."""
    p = load_params(PARAMS)
    FS.PLATE_GEOM = plate_geom
    FS.PLATE_T = p["plate_t"]
    return p


def car_parts(plate_geom=PLATE_GEOM):
    """Splitter plate, mounting plate, screws and nuts, body posts in chassis plate coordinates of the study:
    list of (name, kind, solid)."""
    p = setup(plate_geom)
    dz = cq.Vector(0, 0, TOP - p["plate_t"])
    return [(NAMES.get(kind, name), kind, s.translate(dz)) for name, kind, s in FS.car_parts_in_plate(p)]


def geometry_data(p, which, geom):
    g = FS.geometry(p, which, geom)
    g["basis"] = ("Front splitter plate of the dual motor setup (End A): carbon 3.0 mm in the plane of the chassis plate "
                  "(z = -1.0 to 2.0 in the car), countersinks on the bottom face" if which == "splitter" else
                  "Mounting plate of the front splitter of the dual motor setup (End A): carbon 3.0 mm on the top faces "
                  "of the chassis plate and of the splitter plate (z = 2.0 to 5.0 in the car), no countersinks")
    return g


def zrange(solid):
    z = [v.Z for v in solid.Vertices()]
    return min(z), max(z)


def check(own, p, geom, assembly):
    """Overlaps of the new parts with each other, with the chassis plate and with the parts at End A; returns errors."""
    plate = plate_solid(geom).val().translate(cq.Vector(0, 0, TOP - geom["thickness"]))
    others = [("chassis plate (study)", plate)] + [(n.replace("_", " "), s) for n, s in FS.assembly_front_parts(assembly)]
    errors, worst = [], 0.0
    for i, (name, kind, s) in enumerate(own):
        a = s.BoundingBox()
        for bn, b in others + [(n, q) for n, _, q in own[i + 1:]]:
            bb = b.BoundingBox()
            if a.xmin > bb.xmax or bb.xmin > a.xmax or a.ymin > bb.ymax or bb.ymin > a.ymax or a.zmin > bb.zmax \
                    or bb.zmin > a.zmax:
                continue
            v = s.intersect(b).Volume()
            if v > 1e-3:
                print(f"  interference {name} / {bn}: {v:.3f} mm3")
            worst = max(worst, v)
    print(f"interference check of the {len(own)} new parts with the chassis plate, each other and {len(others) - 1} parts "
          f"of the assembly at End A: largest {worst:.4f} mm3")
    if worst > 1e-3:
        errors.append(f"interference {worst:.3f} mm3")
    by = {n: s for n, _, s in own}
    sp, cp = (zrange(q) for q in (by[NAMES["splitter"]], plate))      # vertices: exact (bounding boxes: tolerance)
    print(f"  bottom faces: splitter plate z = {sp[0]:.2f}, chassis plate z = {cp[0]:.2f}; top faces z = {sp[1]:.2f} "
          f"and {cp[1]:.2f}")
    if abs(sp[0] - cp[0]) > 1e-6 or abs(sp[1] - cp[1]) > 1e-6:
        errors.append("splitter plate not flush with the chassis plate")
    return errors


def main():
    parser = argparse.ArgumentParser(description="Front splitter of the dual motor setup: parts and checks.")
    parser.add_argument("--plate-geom", default=PLATE_GEOM, help="geometry data of the chassis plate of the study")
    parser.add_argument("--assembly", default=ASSEMBLY, help="assembly of the study (for the checks)")
    parser.add_argument("--out", default=HERE, help="output directory (default: the directory of this script)")
    parser.add_argument("--no-check", action="store_true", help="skip the checks")
    args = parser.parse_args()
    os.makedirs(args.out, exist_ok=True)
    t0 = time.time()
    p = setup(args.plate_geom)
    with open(args.plate_geom, encoding="utf-8") as f:
        geom = json.load(f)
    own = car_parts(args.plate_geom)
    by = {k: s for _, k, s in own}
    for which, kind in (("splitter", "splitter"), ("mount", "splitter_mount")):
        stem = os.path.join(args.out, STEMS[which])
        origin, size = FS.write_plate(geometry_data(p, which, geom), by[kind], stem + "_geometry.json", stem)
        vol = by[kind].Volume() / 1000
        print(f"{STEMS[which]}: valid {by[kind].isValid()}, {vol:.2f} cm3, carbon {vol * p['density']:.1f} g; DXF "
              f"{size[0]:.2f} x {size[1]:.2f} mm, lower left corner at ({origin[0]:.3f}, {origin[1]:.3f})")
    print(f"wrote the front splitter in {args.out} ({time.time() - t0:.0f} s)")
    if args.no_check:
        return
    errors = check(own, p, geom, args.assembly)
    if errors:
        print("checks: FAILED - " + "; ".join(errors))
        sys.exit(1)
    print("checks: passed")


if __name__ == "__main__":
    main()
