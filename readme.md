# Dual motor 1:10 onroad RC car

Dual motor variant of the 1:10 onroad speedrun chassis of the repository [prototyping.rc.speedrun](https://github.com/kleinnconrad/prototyping.rc.speedrun) (based on the Carten T410R): 2 motors QuicRun 3652SL G2 4000KV on the spur gear, one 3S shorty battery on each outer part of the chassis plate, motors and ESCs on the inner part. State: designed, no part is manufactured yet. The whole project is work in progress.

**Warning:** Always make a test print yourself and check it on your car before you order the manufacturing of a part.

![Dual motor variant: complete build with the wheels, view from the front right](renders/1_car.png)

## Table of contents
* [Design](#design)
* [Assembly drawing](#assembly-drawing)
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

* **Drive:** 2 Hobbywing QuicRun combos (motors 3652SL G2 4000KV, sensorless) with 2 pinions 47T (Robinson Racing RRP1347) on the spur gear 64T (ratio 1.36, final drive 3.36). Theoretical top speed with the pinions 47T: approx. 194.8 km/h at 12.6 V (fully charged) and approx. 171.6 km/h at 11.1 V, without load (source: [RC top speed calculator of SoDialed](https://www.sodialed.com/utilities/rc-top-speed-calculator); inputs: spur 64T, internal ratio 2.47, 4000KV, tyre diameter 65 mm; the real speed under load is lower). Details: [dual motor mount and drive](docs/motor_mount.md), specs in [`specs`](specs).
* **Spur gear 60T:** the car uses the Carten CNC Delrin spur gear 60T (NBA390) instead of the spur gear 64T (owner, 2026-12-22). With the pinions 47T: ratio 1.28, final drive 3.15, theoretical top speed approx. 207.8 km/h at 12.6 V (owner, [RC top speed calculator of SoDialed](https://www.sodialed.com/utilities/rc-top-speed-calculator), inputs as above with spur 60T) and approx. 183.1 km/h at 11.1 V (scaled with the voltage), without load. The CAD model and the documents still use the spur gear 64T. Open points of the spur gear 60T (estimate, not yet checked in the CAD model): the motor axes lie 1.06 mm nearer to the middle of the car (x = ±28.46 mm instead of ±29.52 mm), so the motors reach centre shaft support 1; the centre driveshaft turns at 34,780 rpm at 11.1 V and 39,480 rpm at 12.6 V, and its critical speed with the supports as built (85 N/mm) is 1.17 and 1.03 times this speed (required: 1.2 times at 11.1 V), so the supports have to be stiffer (approx. 95 to 100 N/mm each).
* **Speed pinion (optional):** 2 speed pinions 52T 48dp (aluminium 7075, hard anodised, own part) instead of the pinions 47T. With the spur gear 64T the optional speed pinion is required to get the car past 200 km/h: with the pinions 47T the theoretical top speed at 12.6 V is 194.8 km/h, with the speed pinions 52T 215.5 km/h (189.8 km/h at 11.1 V; [RC top speed calculator of SoDialed](https://www.sodialed.com/utilities/rc-top-speed-calculator), without load). Condition: with the speed pinions the centre driveshaft reaches its critical speed with fully charged packs and the supports as built (0.99 times at 12.6 V, 85 N/mm); use the speed pinions only with centre shaft supports of approx. 145 N/mm each or stiffer (estimate, not verified). With the spur gear 60T the pinions 47T already reach 207.8 km/h at 12.6 V; the speed pinions on the spur gear 60T would run the centre driveshaft above its critical speed (0.93 times at 12.6 V, 85 N/mm; estimate). Differentials and tyres are not evaluated at these speeds. Details: [dual motor mount and drive](docs/motor_mount.md#speed-pinion), [speed pinion](cad/dual_motor/speed_pinion/readme.md).
* **Dual motor mount:** the verified motor mount of the speedrun chassis with the tall part mirrored to the left side, aluminium 6082 recommended; horizontal cooling fins over the face toward End B, carved into the plate as on the original motor mount. Variant without the fins: much cheaper to manufacture. Details: [dual motor mount and drive](docs/motor_mount.md).
* **Chassis plate:** carbon 3.0 mm, the speedrun chassis plate (wide) with a second motor window and a larger outline between the axles. Details: [chassis plate](docs/chassis_plate.md).
* **Centre shaft supports:** 2 supports with one ball bearing each on the centre driveshaft, behind the motors and between the ESCs and the servo mount. Details: [centre shaft support](docs/shaft_support.md).
* **Front splitter:** carbon 3.0 mm, flush with the chassis plate, in the shape of the splitter of the repository [prototyping.rc.leanbuild](https://github.com/kleinnconrad/prototyping.rc.leanbuild). Details: [front splitter](docs/front_splitter.md).
* **Rear splitter:** carbon 3.0 mm, flush with the chassis plate, a short plate (30 mm) behind the rear tyres with the width of the front splitter; mounted as the front splitter. Details: [rear splitter](docs/rear_splitter.md).
* **Top brace:** carbon 3.0 mm, the speedrun top brace with a larger thickness and one new hole for the fan holder. Details: [top brace](docs/top_brace.md).
* **Fan holder:** carbon plate 2.0 mm on the top brace that carries one 30 mm fan over each motor. Details: [fan holder](docs/fan_holder.md).
* **Body shell:** ZooRacing Hellcat (190 mm, 0.7 mm), as on the speedrun car. Spec: [`spec_body.yaml`](specs/mechanics/spec_body.yaml).
* Overview, documents of the parts and their open points: [dual motor setup](cad/dual_motor/readme.md). More views: [renders](renders).

## Assembly drawing
![Speedrun chassis with dual motor setup, assembly drawing: side view, top view, view from End A, main dimensions](cad/dual_motor/assembly/dual_motor_assembly_technical_drawing_sheet_1.png)

Main dimensions and the PDF file: [assembly drawing](cad/dual_motor/assembly/readme.md). Technical drawings of the parts: readme of each part folder (links in the table below).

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
uv run python scripts/dual_motor/study_second_shaft_bearing.py
uv run --with bpy python scripts/dual_motor/render_dual_motor.py
```

* With tkit (`.claude/tkit.toml`): the targets `dual-motor`, `dual-motor-battery-trays`, `dual-motor-front-splitter`, `dual-motor-rear-splitter`, `dual-motor-shaft-support`, `dual-motor-top-brace`, `dual-motor-fan-holder`, `dual-motor-speed-pinion` (checks both motors with speed pinions against the assembly) and `dual-motor-electronics` build into `out/dual_motor`, `tkit publish` copies the changed files into `cad/dual_motor`; `dual-motor-y-harness` builds the schematic of the Y harness into `out/docs` (published into `docs`); `dual-motor-drawings`, `dual-motor-assembly-drawing` and `renders` run only when named.
* The base files (assembly of the speedrun chassis, parameters of the drive line and the bulkheads, geometry data of the speedrun chassis plate, scripts in `scripts/cad`) are copies from [prototyping.rc.speedrun](https://github.com/kleinnconrad/prototyping.rc.speedrun) (commit `d739045`; drive line parameters, running gear parameters and `generate_assembly_drawing.py`: `ffdd98d`; assembly of the speedrun chassis, parameters of the upper bulkhead and `generate_bulkhead_upper.py`: `ca7f55b`, support behind the shock tower wall of the upper bulkhead; geometry data of the speedrun top brace `top_brace_speedrun_geometry.json`: `303bcb3`); they are not updated automatically.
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
