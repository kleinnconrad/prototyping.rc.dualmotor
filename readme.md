# Dual motor variant of the Carten T410R

Dual motor variant of the 1:10 onroad speedrun chassis of the repository [prototyping.rc.speedrun](https://github.com/kleinnconrad/prototyping.rc.speedrun) (based on the Carten T410R): 2 motors 3660 on the spur gear, one battery (2S or 3S shorty) on each outer part of the chassis plate, motors and ESCs on the inner part. State: designed, no part is manufactured yet. The whole project is work in progress.

**Warning:** Always make a test print yourself and check it on your car before you order the manufacturing of a part.

![Dual motor variant: complete build with the wheels, view from the front right](renders/1_car.png)

## Table of contents
* [Design](#design)
* [Parts](#parts)
* [Open points](#open-points)
* [Generating the files](#generating-the-files)
* [Copyright](#copyright)

## Design
<p>
<img src="renders/5_dual_motor.png" alt="Dual motor mount with the 2 motors, the pinions and the spur gear" width="49%">
<img src="renders/6_battery_trays.png" alt="Battery tray on the right outer part of the chassis plate" width="49%">
</p>

* **Drive:** 2 motors on one spur gear; both motors turn in the same direction. Selected (owner, 2026-12-16): 2 Castle combos (Mamba X with 1406 4600KV sensored, one 3S pack each), pinions 45T on the steel spur gear 68T (FDR 3.73, theoretical top speed approx. 165 km/h at 11.1 V); specs in [`specs`](specs). The CAD model and the renders still show 2 motors 3660 with pinions 48T on the spur gear 72T (motor axes at x = ±31.90 mm; with 45T on 68T: ±30.05 mm). The mount allows motor axes from 24.60 to 33.85 mm from the pinion axis.
* **Dual motor mount:** the verified motor mount of the speedrun chassis with the tall part mirrored to the left side, aluminium 7075.
* **Chassis plate:** carbon 3.0 mm, the speedrun chassis plate (wide) with a second motor window on the left side and the holes of the battery trays and of the centre shaft support. Its top face lies at the height of the top face of the speedrun plate, so all other parts keep their positions.
* **Batteries:** one shorty pack (2S or 3S, up to 96 x 47 x 25 mm) on its narrow side in a tray on each outer part, as far toward the front as the chassis plate allows; the steering and the front tyres stay clear. The ESCs lie crosswise behind the motors.
* **Centre shaft support:** the speedrun support (bearing 10 x 15 x 4 mm in an O-ring) between the motors, directly behind the ESCs, screwed through the new holes H46 and H47 of the chassis plate, 8.0 mm in front of and behind the bearing. The ESCs take the space at mid-span, so the bearing sits at 0.28 of the shaft length. Critical speed of the shaft approx. 33,500 rpm, 1.26 times the shaft speed at 130 km/h (speedrun support at mid-span: 37,400 rpm). At 165 km/h the shaft reaches this speed: a [second bearing](cad/dual_motor/readme.md#second-bearing-of-the-centre-driveshaft) is required (study).
* **Front splitter:** shape of the splitter of the repository [prototyping.rc.leanbuild](https://github.com/kleinnconrad/prototyping.rc.leanbuild) (straight sides, the outer front corners cut off at an angle), carbon 3.0 mm, flush with the chassis plate.
* **Checks:** the new parts and the bodies of the electronics layout do not overlap with the parts of the assembly.
* Details, check results, electronics layout and technical drawings: [dual motor setup](cad/dual_motor/readme.md). More views: [renders](renders).

## Parts
| Part | Qty | Source | Status | Order | Mass |
|:---|---:|:---|:---|:---|---:|
| [Chassis plate with 2 motor windows](cad/dual_motor/chassis_plate) | 1 | Own part | Designed | Carbon plate 3.0 mm (2D milling, DXF) | 186&nbsp;g |
| [Dual motor mount](cad/dual_motor/motor_mount) | 1 | Own part | Designed | CNC part (aluminium 7075) | 34&nbsp;g |
| [Battery tray](cad/dual_motor/battery_tray) | 2 | Own part, derived from the speedrun battery tray | Designed | MJF 3D print (nylon PA12) | 2&nbsp;x&nbsp;15&nbsp;g |
| [Front splitter plate](cad/dual_motor/front_splitter) | 1 | Own part, holes of the speedrun front splitter | Designed | Carbon plate 3.0 mm (2D milling, DXF) | 73&nbsp;g |
| [Mounting plate of the front splitter](cad/dual_motor/front_splitter) | 1 | Own part, derived from the speedrun front splitter | Designed | Carbon plate 3.0 mm (2D milling, DXF) | 14&nbsp;g |
| [Centre shaft support](cad/dual_motor/shaft_support) | 1 | Own part, derived from the speedrun centre shaft support | Designed | MJF 3D print (nylon PA12); bearing 6700ZZ, split sleeve | 4&nbsp;g |
| [Speedrun top brace](https://github.com/kleinnconrad/prototyping.rc.speedrun/tree/main/cad/speedrun_parts/chassis/top_brace_speedrun) | 1 | Speedrun repository (linked); fits the Carten stock bulkheads (owner) | Verified in the speedrun car | Carbon plate 2.0 mm | 14&nbsp;g |
| All other parts | | Carten stock or hop-up parts | | Purchased | |

## Open points
* **Gearing:** 45T on 68T (owner); the CAD model is not updated yet. No hardened steel 45T pinion with 1/8 inch bore (shaft of the Castle 1406) was found: aluminium pinions (RRP1345) as wear parts on the steel spur gear.
* **Critical speed of the centre driveshaft:** with the bearing between the motors approx. 33,500 rpm (beam model, support stiffness 85 N/mm, estimate), reached at approx. 164 km/h. In front of the ESCs there is no space for a second bearing (servo mount, servo, steering). With the shorter Castle motors and the Mamba X, a layout with bearings at 0.24 and 0.50 of the span fits (check with simple bodies) and gives approx. 40,600 rpm, 1.20 times the shaft speed at 165 km/h; not modelled yet.
* **Chassis plate 3.0 mm:** 1.0 mm less ground clearance than with the speedrun plate at the same ride height; the screws from below are 1.0 mm longer (battery trays M3x8, front splitter M3x10, centre shaft support M3x10 with 7.0 mm of thread).
* **Checks:** the assembly is the one of the speedrun chassis, with its own bulkheads, wishbones and running gear instead of the Carten stock parts.
* **Drive:** 2 motors on one spur gear (synchronisation of the ESCs; the Castle motors are sensored); the torque on the spur gear and the drive line doubles. Diffs and tyres are not evaluated above 130 km/h.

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
uv run python scripts/dual_motor/study_second_shaft_bearing.py
uv run --with bpy python scripts/dual_motor/render_dual_motor.py
```

* With tkit (`.claude/tkit.toml`): the targets `dual-motor`, `dual-motor-battery-trays`, `dual-motor-front-splitter`, `dual-motor-shaft-support` and `dual-motor-electronics` build into `out/dual_motor`, `tkit publish` copies the changed files into `cad/dual_motor`; `dual-motor-drawings` and `renders` run only when named.
* The base files (assembly of the speedrun chassis, parameters of the drive line and the bulkheads, geometry data of the speedrun chassis plate, scripts in `scripts/cad`) are copies from [prototyping.rc.speedrun](https://github.com/kleinnconrad/prototyping.rc.speedrun) (commit `d739045`, drive line parameters `ffdd98d`); they are not updated automatically.
* Dependabot (`.github/dependabot.yml`) checks the Python packages (`pyproject.toml`, `uv.lock`) once a week and opens one pull request with all available updates.

## Copyright
* Copyright (c) 2026 Conrad Kleinn. All rights reserved.
* The designs, CAD files, source code and documentation in this repository are not licensed for use by others. Using, copying, modifying or distributing them requires the written permission of the author.
