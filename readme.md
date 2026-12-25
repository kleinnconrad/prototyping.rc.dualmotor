# Dual motor 1:10 onroad RC car

Dual motor variant of the 1:10 onroad speedrun chassis of the repository [prototyping.rc.speedrun](https://github.com/kleinnconrad/prototyping.rc.speedrun) (based on the Carten T410R): 2 motors QuicRun 3652SL G2 4000KV on one spur gear, one ESC and one 3S shorty battery per motor: 2 x 3S, 6 cells in total.

| Gearing | Final drive | Top speed, 2 x 3S nominal (11.1 V per motor) | Top speed, 2 x 3S fully charged (12.6 V per motor) |
|:---|---:|---:|---:|
| **Pinions 47T on spur gear 60T (in the car)** | 3.15 | **183.1 km/h** | **207.8 km/h** |
| Speed pinions 52T on spur gear 60T (optional) | 2.85 | 202.5 km/h | 229.9 km/h |
| Pinions 47T on spur gear 64T (CAD model) | 3.36 | 171.6 km/h | 194.8 km/h |
| Speed pinions 52T on spur gear 64T (optional) | 3.04 | 189.8 km/h | 215.5 km/h |

Theoretical top speed without load ([RC top speed calculator of SoDialed](https://www.sodialed.com/utilities/rc-top-speed-calculator); internal ratio 2.47, 4000KV, tyre diameter 65 mm); the real speed under load is lower. Gearings, speed of the centre driveshaft and limits: [spur gear 60T](docs/motor_mount.md#spur-gear-60t).

State: designed; the parts for the build are ordered (owner, 2026-12-23, [cost overview](project/costs/cost_overview.md)). The whole project is work in progress.

**Warning:** Always make a test print yourself and check it on your car before you order the manufacturing of a part.

![Dual motor variant: complete build with the wheels, view from the front right](renders/1_car.png)

## Table of contents
* [Design](#design)
* [Assembly drawing](#assembly-drawing)
* [Latest setup](#latest-setup)
* [Wiring of the ESCs](#wiring-of-the-escs)
* [Why one ESC for both motors does not work](#why-one-esc-for-both-motors-does-not-work)
* [Parts](#parts)
* [Generating the files](#generating-the-files)
* [Claude skills](#claude-skills)
* [Copyright](#copyright)

## Design
<p>
<img src="renders/5_dual_motor.png" alt="Dual motor mount with the 2 motors, the pinions and the spur gear" width="49%">
<img src="renders/6_battery_trays.png" alt="Battery tray on the right outer part of the chassis plate" width="49%">
</p>

* **Drive:** 2 Hobbywing QuicRun combos (motor 3652SL G2 4000KV, sensorless), pinions 47T on the Carten spur gear 60T, one 3S shorty pack per combo. [Dual motor mount and drive](docs/motor_mount.md), [electronics](docs/electronics.md)
* **Dual motor mount:** aluminium 6082 (recommended), with horizontal cooling fins or as the variant without them, which is much cheaper to manufacture. [Dual motor mount](docs/motor_mount.md)
* **Chassis plate:** carbon 3.0 mm with 2 motor windows and a larger outline between the axles. [Chassis plate](docs/chassis_plate.md)
* **Battery trays:** carbon 2.0 mm, shorty packs on edge on the outer parts, 2 crossing straps each. [Battery trays](docs/battery_tray.md)
* **Centre shaft supports:** 2 ball bearings on the centre driveshaft. [Centre shaft support](docs/shaft_support.md)
* **Splitters:** front and rear, carbon 3.0 mm, flush with the chassis plate. [Front splitter](docs/front_splitter.md), [rear splitter](docs/rear_splitter.md)
* **Top brace and fan holder:** top brace carbon 3.0 mm; fan holder carbon 2.0 mm with one 30 mm fan over each motor. [Top brace](docs/top_brace.md), [fan holder](docs/fan_holder.md)
* **Body shell:** ZooRacing Hellcat (190 mm, 0.7 mm). [`spec_body.yaml`](specs/mechanics/spec_body.yaml)
* Overview and open points: [dual motor setup](cad/dual_motor/readme.md). Costs: [cost overview](project/costs/cost_overview.md). More views: [renders](renders).

## Assembly drawing
![Speedrun chassis with dual motor setup, assembly drawing: side view, top view, view from End A, main dimensions](cad/dual_motor/assembly/dual_motor_assembly_technical_drawing_sheet_1.png)

Main dimensions and the PDF file: [assembly drawing](cad/dual_motor/assembly/readme.md). Technical drawings of the parts: readme of each part folder (links in the table below).

## Latest setup
![Technical drawing of the latest setup sheet of the dual motor car: side view, plan view, front and rear view, setup parameters, revisions](docs/dual_motor_setup_drawing.svg)

Drawing of the latest setup sheet in [`setup_sheets`](setup_sheets) (format and drawing of the speedrun repository).

* **State:** [`0_setup_sheet.yaml`](setup_sheets/0_setup_sheet.yaml) is the planned setup; the car is not built yet. The marker S shows values taken over from setup sheet 4 of the speedrun car that are not yet confirmed for the dual motor setup. "To be set": the value is determined on the car.
* **Gearing:** the drawing shows the pinions 47T on the spur gear 60T (in the car); the motors are placed at the centre distance of this gearing.
* **No-load speeds:** the drawing calculates them from the motor speed, the final drive and the tyre circumference (196.0 and 172.7 km/h). The calculator used for the table at the top gives approx. 6 % more for the same inputs (207.8 and 183.1 km/h).
* **New setup:** add `<number>_setup_sheet.yaml` with the next number, then run the script of the setup drawing (after a change of the gearing or of the assembly, first the script of the setup views, see [generating the files](#generating-the-files)).

## Wiring of the ESCs
![Y harness: receiver channel 1 to the steering servo, channel 2 through the servo Y cable to the 2 ESCs; red wire of ESC right removed; plug face of a servo plug and the plug of ESC right with the removed contact](docs/dual_motor_y_harness.svg)

Both ESCs get the throttle signal of receiver channel 2 through a servo Y cable. Only ESC left supplies the BEC: the red wire (+) of ESC right is removed. Setup steps: [connection and setup of the ESCs](docs/electronics.md#connection-and-setup-of-the-escs).

## Why one ESC for both motors does not work
A brushless motor is a synchronous machine: the ESC switches the 3 phases according to the position of the rotor. One ESC gives one switching sequence, and it fits one rotor position only.

* **Fixed offset:** the spur gear couples the 2 rotors, so their angle to each other is fixed at the assembly and is not zero in general. One tooth of a pinion 47T is 7.7 degrees at the shaft, with 4 poles 15.3 electrical degrees.
* **Circulating current:** with an offset, the voltages that the 2 turning motors generate (back-EMF) are out of phase. Their difference drives a current from one motor into the other through the common wires. Only the low resistance and inductance of the windings limit it; it produces heat and no drive.
* **Less torque:** the motor with the offset gets its current at the wrong time.
* **Rotor position:** a sensorless ESC measures the back-EMF to find the rotor position. With 2 motors it measures a mix of both voltages and can lose the position.
* **Current:** one ESC would carry the current of both motors.

Each motor therefore has its own ESC, and both ESCs get the same throttle signal.

## Parts
| Part | Qty | Source | Status | Order | Mass |
|:---|---:|:---|:---|:---|---:|
| [Chassis plate with 2 motor windows](cad/dual_motor/chassis_plate) | 1 | Own part | Designed | Carbon plate 3.0 mm (2D milling, DXF) | 199&nbsp;g |
| [Dual motor mount](cad/dual_motor/motor_mount) | 1 | Own part | Designed | CNC part (aluminium 6082 recommended) | 28&nbsp;g |
| [Dual motor mount without cooling fins](cad/dual_motor/motor_mount) | 1 (alternative) | Own part: the dual motor mount without the grooves of the cooling fins, much cheaper to manufacture | Designed | CNC part (aluminium 6082 recommended) | 33&nbsp;g |
| [Battery tray](cad/dual_motor/battery_tray) | 2 | Own part | Designed | Carbon 2.0 mm, 2D milling; washers and hex nuts M3, 2 crossing straps per tray ([`spec_battery_strap.yaml`](specs/mechanics/spec_battery_strap.yaml)) | 2&nbsp;x&nbsp;10&nbsp;g (plates) |
| [Front splitter plate](cad/dual_motor/front_splitter) | 1 | Own part, holes of the speedrun front splitter | Designed | Carbon plate 3.0 mm (2D milling, DXF) | 73&nbsp;g |
| [Mounting plate of the front splitter](cad/dual_motor/front_splitter) | 1 | Own part, derived from the speedrun front splitter | Designed | Carbon plate 2.0 mm (2D milling, DXF) | 10&nbsp;g |
| [Rear splitter plate](cad/dual_motor/rear_splitter) | 1 | Own part | Designed | Carbon plate 3.0 mm (2D milling, DXF) | 31&nbsp;g |
| [Mounting plate of the rear splitter](cad/dual_motor/rear_splitter) | 1 | Own part: outline and hole pattern of the mounting plate of the front splitter, without the holes of the body posts | Designed | Carbon plate 2.0 mm (2D milling, DXF) | 10&nbsp;g |
| [Centre shaft support](cad/dual_motor/shaft_support) | 2 | Own part, derived from the speedrun centre shaft support | Designed | MJF 3D print (nylon PA12); bearing 6700ZZ, split sleeve | 2&nbsp;x&nbsp;4.5&nbsp;g |
| [Speed pinion 52T (optional)](cad/dual_motor/speed_pinion) | 2 | Own part | Designed | CNC part (aluminium 7075, hard anodised; teeth hobbed or wire EDM) | 2&nbsp;x&nbsp;8&nbsp;g |
| [Top brace](cad/dual_motor/top_brace) | 1 | Own part, derived from the speedrun top brace | Designed | Carbon plate 3.0 mm (2D milling, DXF) | 21&nbsp;g |
| [Fan holder](cad/dual_motor/fan_holder) | 1 | Own part | Designed | Carbon plate 2.0 mm (2D milling, DXF); 2 fans 30 mm, screws and hex nuts M3 | 7&nbsp;g |
| All other parts | | Carten stock or hop-up parts | | Purchased | |

## Generating the files
From the root directory of the repository ([uv](https://docs.astral.sh/uv/), Python 3.12 or 3.13):

```bash
uv sync
uv run python scripts/dual_motor/generate_dual_motor.py
uv run python scripts/dual_motor/generate_battery_trays_dual_motor.py
uv run python scripts/dual_motor/generate_front_splitter_dual_motor.py
uv run python scripts/dual_motor/generate_rear_splitter_dual_motor.py
uv run python scripts/dual_motor/generate_shaft_support_dual_motor.py
uv run python scripts/dual_motor/generate_top_brace_dual_motor.py
uv run python scripts/dual_motor/generate_fan_holder_dual_motor.py
uv run python scripts/dual_motor/generate_speed_pinion_dual_motor.py
uv run python scripts/dual_motor/generate_dual_motor_electronics.py
uv run python scripts/dual_motor/generate_y_harness_dual_motor.py
uv run python scripts/cad/generate_technical_drawings.py
uv run python scripts/dual_motor/generate_assembly_drawing_dual_motor.py
uv run python scripts/dual_motor/generate_setup_views_dual_motor.py
uv run python scripts/dual_motor/generate_setup_drawing_dual_motor.py
uv run python scripts/dual_motor/study_second_shaft_bearing.py
uv run --with bpy python scripts/dual_motor/render_dual_motor.py
```

* With tkit (`.claude/tkit.toml`): the targets `dual-motor`, `dual-motor-battery-trays`, `dual-motor-front-splitter`, `dual-motor-rear-splitter`, `dual-motor-shaft-support`, `dual-motor-top-brace`, `dual-motor-fan-holder`, `dual-motor-speed-pinion` (checks both motors with speed pinions against the assembly) and `dual-motor-electronics` build into `out/dual_motor`, `tkit publish` copies the changed files into `cad/dual_motor`; `dual-motor-y-harness` builds the schematic of the Y harness into `out/docs` (published into `docs`); `dual-motor-setup-drawing` builds the setup drawing in the same way; `dual-motor-drawings`, `dual-motor-assembly-drawing`, `dual-motor-setup-views` and `renders` run only when named.
* The base files (assembly of the speedrun chassis, parameters of the drive line and the bulkheads, geometry data of the speedrun chassis plate, scripts in `scripts/cad`) are copies from [prototyping.rc.speedrun](https://github.com/kleinnconrad/prototyping.rc.speedrun) (commit `d739045`; drive line parameters, running gear parameters and `generate_assembly_drawing.py`: `ffdd98d`; assembly of the speedrun chassis, parameters of the upper bulkhead and `generate_bulkhead_upper.py`: `ca7f55b`, support behind the shock tower wall of the upper bulkhead; geometry data of the speedrun top brace `top_brace_speedrun_geometry.json`: `303bcb3`; `generate_setup_drawing.py` and `generate_setup_views.py`: `ec6db8f`); they are not updated automatically.
* Dependabot (`.github/dependabot.yml`) checks the Python packages (`pyproject.toml`, `uv.lock`) and the GitHub Actions of the workflows once a week and opens one pull request per ecosystem with all available updates.
* Releases: [release-please](https://github.com/googleapis/release-please) (`.github/workflows/release-please.yml`, release type `simple`) reads the commit messages on `main` in the [Conventional Commits](https://www.conventionalcommits.org) format and opens a release pull request with the next version and the changelog. Merging it creates the tag, the GitHub release and the entry in `CHANGELOG.md`.

## Claude skills
The design rules and checks of this project are also available as an agent skill for Claude. It is part of the plugin `kleinnconrad-rc-cars` in the repository [utilities.skills](https://github.com/kleinnconrad/utilities.skills):

* [`designing-rc-car-parts`](https://github.com/kleinnconrad/utilities.skills/tree/main/plugins/kleinnconrad-rc-cars/skills/designing-rc-car-parts): parts for RC cars as Python CAD code, with checks of fit, tyre clearance, gearing and driveshaft speed

The plugin can be installed in two ways. Use only one of them, because both editions have the same name:

* **Claude plugin directory:** open [kleinnconrad-rc-cars](https://claude.ai/customize/plugins/id/71100c31-d55a-46a9-bb7c-1cf6bd40be3f%40anthropic-plugin-directory?via=directory), sign in with a Claude account and select **Add**. This text edition contains no scripts.
* **`marketplace.json` of the repository:** full edition with the Python scripts. Enter in a Claude Code session:

```
/plugin marketplace add kleinnconrad/utilities.skills
/plugin install kleinnconrad-rc-cars@kleinnconrad
```

## Copyright
* Copyright (c) 2026 Conrad Kleinn. All rights reserved.
* The designs, CAD files, source code and documentation in this repository are not licensed for use by others. Using, copying, modifying or distributing them requires the written permission of the author.
