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

* **Drive:** 2 motors 3660 on the spur gear 72T with pinions 48T (ratio 1.50, as 45T on 68T), motor axes at x = ±31.90 mm. Each motor moves from 24.60 to 33.85 mm from the pinion axis. Both motors turn in the same direction.
* **Dual motor mount:** the verified motor mount of the speedrun chassis with the tall part mirrored to the left side, aluminium 7075.
* **Chassis plate:** carbon 3.0 mm, the speedrun chassis plate (wide) with a second motor window on the left side and the holes of the battery trays. Its top face lies at the height of the top face of the speedrun plate, so all other parts keep their positions.
* **Batteries:** one shorty pack (2S or 3S, up to 96 x 47 x 25 mm) on its narrow side in a tray on each outer part, as far toward the front as the chassis plate allows; the steering and the front tyres stay clear. The ESCs lie crosswise behind the motors.
* **Front splitter:** shape of the splitter of the repository [prototyping.rc.leanbuild](https://github.com/kleinnconrad/prototyping.rc.leanbuild) (straight sides, the outer front corners cut off at an angle), carbon 3.0 mm, flush with the chassis plate.
* **Checks:** the new parts do not overlap with the parts of the assembly; the ESCs overlap with the centre shaft support of the speedrun chassis (see [open points](#open-points)).
* Details, check results, electronics layout and technical drawings: [dual motor setup](cad/dual_motor/readme.md). More views: [renders](renders).

## Parts
| Part | Qty | Source | Status | Order | Mass |
|:---|---:|:---|:---|:---|---:|
| [Chassis plate with 2 motor windows](cad/dual_motor/chassis_plate) | 1 | Own part | Designed | Carbon plate 3.0 mm (2D milling, DXF) | 185&nbsp;g |
| [Dual motor mount](cad/dual_motor/motor_mount) | 1 | Own part | Designed | CNC part (aluminium 7075) | 34&nbsp;g |
| [Battery tray](cad/dual_motor/battery_tray) | 2 | Own part, derived from the speedrun battery tray | Designed | MJF 3D print (nylon PA12) | 2&nbsp;x&nbsp;15&nbsp;g |
| [Front splitter plate](cad/dual_motor/front_splitter) | 1 | Own part, holes of the speedrun front splitter | Designed | Carbon plate 3.0 mm (2D milling, DXF) | 73&nbsp;g |
| [Mounting plate of the front splitter](cad/dual_motor/front_splitter) | 1 | Own part, derived from the speedrun front splitter | Designed | Carbon plate 3.0 mm (2D milling, DXF) | 14&nbsp;g |
| Centre shaft support | 1 | Own part, new design | Open | – | – |
| [Speedrun top brace](https://github.com/kleinnconrad/prototyping.rc.speedrun/tree/main/cad/speedrun_parts/chassis/top_brace_speedrun) | 1 | Speedrun repository (linked); fits the Carten stock bulkheads (owner) | Verified in the speedrun car | Carbon plate 2.0 mm | 14&nbsp;g |
| All other parts | | Carten stock or hop-up parts | | Purchased | |

## Open points
* **Centre shaft support:** new design for the dual motor setup. The ESCs overlap with the speedrun centre shaft support (right 186.5 mm³, left 79.2 mm³).
* **Body:** the batteries stand 53.0 mm high above the bottom face of the speedrun plate, their outer side at |x| = 92.6 mm; the fit under the body (190 mm wide, not modelled) is open.
* **Chassis plate 3.0 mm:** 1.0 mm less ground clearance than with the speedrun plate at the same ride height; the screws from below are 1.0 mm longer (battery trays M3x8, front splitter M3x10).
* **Checks:** the assembly is the one of the speedrun chassis, with its own bulkheads, wishbones and running gear instead of the Carten stock parts. The clearance of the front splitter to the front tyres is not checked here (rear edge as on the speedrun splitter).
* **Drive:** 2 sensorless motors on one spur gear (synchronisation of the ESCs); the torque on the spur gear and the drive line doubles.

## Generating the files
From the root directory of the repository ([uv](https://docs.astral.sh/uv/), Python 3.12 or 3.13):

```bash
uv sync
uv run python scripts/dual_motor/generate_dual_motor.py
uv run python scripts/dual_motor/generate_battery_trays_dual_motor.py
uv run python scripts/dual_motor/generate_front_splitter_dual_motor.py
uv run python scripts/dual_motor/generate_dual_motor_electronics.py
uv run python scripts/cad/generate_technical_drawings.py
uv run --with bpy python scripts/dual_motor/render_dual_motor.py
```

* With tkit (`.claude/tkit.toml`): the targets `dual-motor`, `dual-motor-battery-trays`, `dual-motor-front-splitter` and `dual-motor-electronics` build into `out/dual_motor`, `tkit publish` copies the changed files into `cad/dual_motor`; `dual-motor-drawings` and `renders` run only when named.
* The base files (assembly of the speedrun chassis, parameters of the drive line and the bulkheads, geometry data of the speedrun chassis plate, scripts in `scripts/cad`) are copies from [prototyping.rc.speedrun](https://github.com/kleinnconrad/prototyping.rc.speedrun) (commit `d739045`, drive line parameters `ffdd98d`); they are not updated automatically.

## Copyright
* Copyright (c) 2026 Conrad Kleinn. All rights reserved.
* The designs, CAD files, source code and documentation in this repository are not licensed for use by others. Using, copying, modifying or distributing them requires the written permission of the author.
