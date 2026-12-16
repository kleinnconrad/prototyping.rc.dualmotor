# Dual motor 1:10 onroad RC car

Dual motor variant of the 1:10 onroad speedrun chassis of the repository [prototyping.rc.speedrun](https://github.com/kleinnconrad/prototyping.rc.speedrun) (based on the Carten T410R): 2 motors QuicRun 3652SL G2 4000KV on the spur gear, one 3S shorty battery on each outer part of the chassis plate, motors and ESCs on the inner part. State: designed, no part is manufactured yet. The whole project is work in progress.

**Warning:** Always make a test print yourself and check it on your car before you order the manufacturing of a part.

![Dual motor variant: complete build with the wheels, view from the front right](renders/1_car.png)

## Table of contents
* [Design](#design)
* [Assembly drawing](#assembly-drawing)
* [Parts](#parts)
* [Open points](#open-points)
* [Generating the files](#generating-the-files)
* [Copyright](#copyright)

## Design
<p>
<img src="renders/5_dual_motor.png" alt="Dual motor mount with the 2 motors, the pinions and the spur gear" width="49%">
<img src="renders/6_battery_trays.png" alt="Battery tray on the right outer part of the chassis plate" width="49%">
</p>

* **Drive:** 2 motors on one spur gear; both motors turn in the same direction. 2 Hobbywing QuicRun combos 38030208 (ESC QuicRun WP 10BL120 G2 with motor QuicRun 3652SL G2 4000KV, sensorless, one 3S pack each), pinions 2 x Robinson Racing RRP1345 45T 48dp (hard coated aluminium, 1/8 inch bore) on the plastic spur gear 64T 48dp Kimbrough Precision Gear KIM300 (ratio 1.42, FDR 3.51, theoretical top speed approx. 152.5 km/h at 11.1 V and approx. 173.1 km/h at 12.6 V without load); specs in [`specs`](specs). The QuicRun combos are selected for the costs: EUR 87 to 99 per combo against approx. USD 300 per Castle combo. The alternative (kept, not built) is the Castle combo (Mamba X with 1406 4600KV sensored, with the steel spur gear 68T NBA360), spec `specs/electronics/brushless_combo/spec_brushless_combo_alternative_castle.yaml`. In the CAD model the motor axes are at x = ±28.99 mm. The mount allows motor axes from 24.60 to 33.85 mm from the pinion axis.
* **Dual motor mount:** the verified motor mount of the speedrun chassis with the tall part mirrored to the left side, aluminium 7075.
* **Chassis plate:** carbon 3.0 mm, the speedrun chassis plate (wide) with a second motor window on the left side and the holes of the battery trays and of the 2 centre shaft supports. The corners between the axles are extended: full width from y = 64.0 to 234.5 mm, at least 5 mm from the tyres (front tyres turned ±45 degrees) and from the parts that move with the wheels, in the plan view. Its top face lies at the height of the top face of the speedrun plate, so all other parts keep their positions.
* **Batteries:** one shorty pack 3S Ruddog RP-0409 (3000 mAh, 50C, XT60, 96 x 46.5 x 25 mm, 219 g; owner, spec in [`specs/electronics/battery`](specs/electronics/battery/spec_battery.yaml); the trays take packs up to 96 x 47 x 25 mm, also 2S) on its narrow side in a tray on each outer part, as far toward the front as the chassis plate allows; the steering and the front tyres stay clear. The ESCs lie crosswise behind the motors.
* **Centre shaft support:** 2 identical speedrun supports (bearing 10 x 15 x 4 mm in an O-ring), screwed through the new holes H46 to H49 of the chassis plate: support 1 directly behind the motors (bearing at y = 120.0 mm, 0.25 of the shaft length), support 2 between the ESCs and the servo mount, 4.5 mm beyond mid-span (y = 167.0 mm, 0.53). Critical speed of the shaft with 2 bearings approx. 40,635 rpm (estimate, 85 N/mm), 1.30 times the shaft speed at 152.5 km/h and 1.15 times at 173.1 km/h (see [centre shaft support](cad/dual_motor/docs/shaft_support.md)); sensitive to the stiffness (50 N/mm: 1.09 and 0.96 times).
* **Front splitter:** shape of the splitter of the repository [prototyping.rc.leanbuild](https://github.com/kleinnconrad/prototyping.rc.leanbuild) (straight sides, the outer front corners cut off at an angle), carbon 3.0 mm, flush with the chassis plate.
* **Checks:** the new parts and the bodies of the electronics layout do not overlap with the parts of the assembly; the chassis plate keeps 5 mm to the tyres in the plan view.
* Details, check results, electronics layout and technical drawings: [dual motor setup](cad/dual_motor/readme.md). More views: [renders](renders).

## Assembly drawing
![Speedrun chassis with dual motor setup, assembly drawing: side view, top view, view from End A, main dimensions](cad/dual_motor/assembly/dual_motor_assembly_technical_drawing_sheet_1.png)

Main dimensions and the PDF file: [assembly drawing](cad/dual_motor/assembly/readme.md). Technical drawings of the parts: readme of each part folder (links in the table below).

## Parts
| Part | Qty | Source | Status | Order | Mass |
|:---|---:|:---|:---|:---|---:|
| [Chassis plate with 2 motor windows](cad/dual_motor/chassis_plate) | 1 | Own part | Designed | Carbon plate 3.0 mm (2D milling, DXF) | 194&nbsp;g |
| [Dual motor mount](cad/dual_motor/motor_mount) | 1 | Own part | Designed | CNC part (aluminium 7075) | 34&nbsp;g |
| [Battery tray](cad/dual_motor/battery_tray) | 2 | Own part, derived from the speedrun battery tray | Designed | MJF 3D print (nylon PA12) | 2&nbsp;x&nbsp;15&nbsp;g |
| [Front splitter plate](cad/dual_motor/front_splitter) | 1 | Own part, holes of the speedrun front splitter | Designed | Carbon plate 3.0 mm (2D milling, DXF) | 73&nbsp;g |
| [Mounting plate of the front splitter](cad/dual_motor/front_splitter) | 1 | Own part, derived from the speedrun front splitter | Designed | Carbon plate 3.0 mm (2D milling, DXF) | 14&nbsp;g |
| [Centre shaft support](cad/dual_motor/shaft_support) | 2 | Own part, derived from the speedrun centre shaft support | Designed | MJF 3D print (nylon PA12); bearing 6700ZZ, split sleeve | 2&nbsp;x&nbsp;4.5&nbsp;g |
| [Speedrun top brace](https://github.com/kleinnconrad/prototyping.rc.speedrun/tree/main/cad/speedrun_parts/chassis/top_brace_speedrun) | 1 | Speedrun repository (linked); fits the Carten stock bulkheads (owner) | Verified in the speedrun car | Carbon plate 2.0 mm | 14&nbsp;g |
| All other parts | | Carten stock or hop-up parts | | Purchased | |

## Open points
* **Gearing:** 45T (RRP1345) on the plastic spur gear 64T (KIM300) (owner), in the CAD model. No hardened steel 45T pinion with 1/8 inch bore (shaft of the motor 3652SL, 3.175 mm) was found; on the plastic spur gear the hard coated aluminium pinions are used. To be checked before the order: bore and hole pattern of the Kimbrough gear against the spur gear mount. The speedrun car changed to steel after damage of plastic gears: check the teeth after each session, keep a spare. Fallback: steel spur gear 68T NBA360 (143.5 km/h at 11.1 V).
* **Critical speed of the centre driveshaft:** with the 2 bearings (0.25 and 0.53 of the span) approx. 40,635 rpm (beam model, support stiffness 85 N/mm, estimate), 1.30 times the shaft speed at 152.5 km/h and 1.15 times at 173.1 km/h. The result is sensitive to the stiffness (50 N/mm: 1.09 and 0.96 times); not tested.
* **Chassis plate 3.0 mm:** 1.0 mm less ground clearance than with the speedrun plate at the same ride height; the screws from below are 1.0 mm longer (battery trays M3x8, front splitter M3x10, centre shaft support M3x10 with 7.0 mm of thread).
* **Checks:** the assembly is the one of the speedrun chassis, with its own bulkheads, wishbones and running gear instead of the Carten stock parts.
* **Drive:** 2 motors on one spur gear (synchronisation of the ESCs; the QuicRun motors are sensorless, so the start from standstill is less smooth than with sensored motors, to be tested; no data logging, check the temperature by hand after each run); the torque on the spur gear and the drive line doubles. Diffs and tyres are not evaluated above 130 km/h.

## Generating the files
From the root directory of the repository ([uv](https://docs.astral.sh/uv/), Python 3.12 or 3.13):

```bash
uv sync
uv run python scripts/dual_motor/generate_dual_motor.py
uv run python scripts/dual_motor/generate_battery_trays_dual_motor.py
uv run python scripts/dual_motor/generate_front_splitter_dual_motor.py
uv run python scripts/dual_motor/generate_shaft_support_dual_motor.py
uv run python scripts/dual_motor/generate_dual_motor_electronics.py
uv run python scripts/cad/generate_technical_drawings.py
uv run python scripts/dual_motor/generate_assembly_drawing_dual_motor.py
uv run python scripts/dual_motor/study_second_shaft_bearing.py
uv run --with bpy python scripts/dual_motor/render_dual_motor.py
```

* With tkit (`.claude/tkit.toml`): the targets `dual-motor`, `dual-motor-battery-trays`, `dual-motor-front-splitter`, `dual-motor-shaft-support` and `dual-motor-electronics` build into `out/dual_motor`, `tkit publish` copies the changed files into `cad/dual_motor`; `dual-motor-drawings`, `dual-motor-assembly-drawing` and `renders` run only when named.
* The base files (assembly of the speedrun chassis, parameters of the drive line and the bulkheads, geometry data of the speedrun chassis plate, scripts in `scripts/cad`) are copies from [prototyping.rc.speedrun](https://github.com/kleinnconrad/prototyping.rc.speedrun) (commit `d739045`; drive line parameters, running gear parameters and `generate_assembly_drawing.py`: `ffdd98d`); they are not updated automatically.
* Dependabot (`.github/dependabot.yml`) checks the Python packages (`pyproject.toml`, `uv.lock`) once a week and opens one pull request with all available updates.

## Copyright
* Copyright (c) 2026 Conrad Kleinn. All rights reserved.
* The designs, CAD files, source code and documentation in this repository are not licensed for use by others. Using, copying, modifying or distributing them requires the written permission of the author.
