# Scripts

Part of the [CAD documentation](../cad/dual_motor/readme.md).

## Table of contents
* [Overview of the scripts](#overview-of-the-scripts)
* [Regenerating the files](#regenerating-the-files)
* [Options and run times](#options-and-run-times)

## Overview of the scripts
The own scripts are in `scripts/dual_motor`; the scripts in `scripts/cad` are copies from the speedrun repository.

| Script | Output |
|:---|:---|
| `generate_dual_motor.py` | Dual motor mount, chassis plate, assembly, drawing picture, checks of the assembly and of the wheel clearance of the chassis plate |
| `generate_battery_trays_dual_motor.py` | Battery trays and their checks |
| `generate_front_splitter_dual_motor.py` | Splitter plate and mounting plate and their checks |
| `generate_rear_splitter_dual_motor.py` | Splitter plate of the rear splitter and its checks (runs after `generate_dual_motor.py`; tkit target `dual-motor-rear-splitter`) |
| `generate_shaft_support_dual_motor.py` | Centre shaft supports, sleeve half and their checks |
| `generate_top_brace_dual_motor.py` | Top brace (carbon 3.0 mm) from the parameter file and the geometry data of the speedrun top brace, and its checks (runs after `generate_dual_motor.py`; tkit target `dual-motor-top-brace`) |
| `generate_fan_holder_dual_motor.py` | Fan holder plate and its checks (runs after `generate_dual_motor.py`; tkit target `dual-motor-fan-holder`) |
| `generate_speed_pinion_dual_motor.py` | Speed pinion 52T (STEP, STL, DXF tooth profile) from the parameter file, the assembly in the root folder and the plate geometry; checks both motors with speed pinions against the assembly (tkit target `dual-motor-speed-pinion`) |
| `generate_dual_motor_electronics.py` | Checks of the electronics layout, wiring diagram |
| `generate_y_harness_dual_motor.py` | Schematic of the Y harness (SVG, style of the wiring schematic of the repository embedded.rc.telemetry) |
| `scripts/cad/generate_technical_drawings.py` | Technical drawings of the parts and the readme of each part folder |
| `generate_assembly_drawing_dual_motor.py` | Assembly drawing and the readme of `cad/dual_motor/assembly` |
| `generate_setup_views_dual_motor.py` | Views of the car for the setup drawing (JSON file in `cad/dual_motor/assembly`), projected from the assembly and the electronics layout; the motors stand at the centre distance of the gearing of the latest setup sheet (tkit target `dual-motor-setup-views`) |
| `generate_setup_drawing_dual_motor.py` | Setup drawing (SVG) of the latest setup sheet in `setup_sheets` (tkit target `dual-motor-setup-drawing`) |
| `study_second_shaft_bearing.py` | Study of a second bearing of the centre driveshaft (see [second bearing of the centre driveshaft](second_shaft_bearing.md)) |
| `render_dual_motor.py` | Renders in `renders` |
| `paths.py` | Folders and file names (helper module) |

## Regenerating the files
The scripts read the parameters of the drive line, the geometry data of the speedrun chassis plate with the longer motor window and the assembly `cad/assembly/speedrun_chassis_T410R.step`. These are copies from the speedrun repository, where `scripts/cad/generate_speedrun_assembly.py` generates the assembly (see [generating the files](../readme.md#generating-the-files)). Run the scripts from the root directory of the repository:

```bash
python scripts/dual_motor/generate_dual_motor.py
python scripts/dual_motor/generate_battery_trays_dual_motor.py
python scripts/dual_motor/generate_front_splitter_dual_motor.py
python scripts/dual_motor/generate_rear_splitter_dual_motor.py
python scripts/dual_motor/generate_shaft_support_dual_motor.py
python scripts/dual_motor/generate_top_brace_dual_motor.py
python scripts/dual_motor/generate_fan_holder_dual_motor.py
python scripts/dual_motor/generate_speed_pinion_dual_motor.py
python scripts/dual_motor/generate_dual_motor_electronics.py
python scripts/dual_motor/generate_y_harness_dual_motor.py
python scripts/cad/generate_technical_drawings.py
python scripts/dual_motor/generate_assembly_drawing_dual_motor.py
python scripts/dual_motor/generate_setup_views_dual_motor.py
python scripts/dual_motor/generate_setup_drawing_dual_motor.py
uv run --with bpy python scripts/dual_motor/render_dual_motor.py
```

## Options and run times
* All scripts write below `cad/dual_motor`; the option `--root <folder>` sets another root folder with the same part folders (the tkit targets build into `out/dual_motor`). `generate_dual_motor.py` writes the drawing picture and `generate_dual_motor_electronics.py` the wiring diagram to `docs`, `generate_y_harness_dual_motor.py` the schematic of the Y harness (option `--docs <folder>`; tkit: `out/docs`). `generate_setup_drawing_dual_motor.py` writes the setup drawing to `docs` (options `--output <file>` and `--theme dark`). After a push to `main` that changes a setup sheet, the workflow `.github/workflows/deploy_pages.yml` generates the drawing in the dark theme and publishes it with the page in `pages` on GitHub Pages. The parameter files are always read from `cad/dual_motor`.
* `generate_dual_motor.py --no-picture` skips the drawing picture; `--no-check` of the scripts of the battery trays, the front splitter, the rear splitter, the centre shaft support, the top brace and the fan holder skips their checks.
* `render_dual_motor.py`: options `--views`, `--size`, `--samples`, `--reuse` (STL files of the last run in `out/render_dual_motor/stl`).
* Run time: approx. 30 s for the dual motor mount, the chassis plate and the assembly, 1 min for the battery trays (with the tyre check), 15 s for the front splitter, 30 s for the rear splitter, 15 s for the centre shaft support and the electronics layout, 20 s for the technical drawings of the parts, 2 min for the assembly drawing, 45 s for the views of the setup drawing (4 processes), approx. 15 min for the renders. Requires the packages cadquery and matplotlib, for the renders bpy; the schematic of the Y harness uses only the standard library and the setup drawing only pyyaml (less than 1 s each).
