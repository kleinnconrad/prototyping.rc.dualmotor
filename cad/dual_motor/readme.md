# Dual motor setup

## Table of contents
* [Overview](#overview)
* [Directories](#directories)
* [Documentation](#documentation)
* [Regenerating the files](#regenerating-the-files)

## Overview
This directory contains the CAD model of the dual motor setup on the speedrun chassis (wide) of the repository [prototyping.rc.speedrun](https://github.com/kleinnconrad/prototyping.rc.speedrun) (based on the Carten T410R).

![Dual motor setup: complete build without the wheels, view from the front right](../../renders/1_car_no_tyres.png)

* **Dual motor parts:** dual motor mount for 2 motors on the spur gear (with cooling fins toward End B), carbon chassis plate (3.0 mm) with a second motor window on the left side, 2 battery trays (carbon plates on washers, with 2 crossing straps) for shorty packs on edge on the outer parts of the chassis plate, front splitter and rear splitter from carbon 3.0 mm and 2 centre shaft supports (behind the motors and between the ESCs and the servo mount), top brace (carbon 3.0 mm, derived from the speedrun top brace, with a hole for the fan holder) and fan holder (carbon 2.0 mm, for 2 fans 30 mm over the motors). Optional: 2 speed pinions 52T.
* **Speedrun parts:** the parts of the speedrun chassis in the assembly `cad/assembly/speedrun_chassis_T410R.step` are not changed, except the top brace, which the top brace of the dual motor setup replaces.
* **CAD tool:** [CadQuery](https://github.com/CadQuery/cadquery). The scripts in `scripts/dual_motor` generate the parts from parameter files and the geometry data of the speedrun chassis plate.
* **Coordinates:** as for the speedrun chassis plate (x across the car, + right side; y along the car, End B at y = 0; z = 0 bottom face of the speedrun chassis plate, 2.0 mm). The chassis plate of the dual motor setup (3.0 mm) lies at z = -1.0 to 2.0: its top face is the top face of the speedrun plate, on which all other parts stand.
* **Ends of the car:** End A is the front (steering, front splitter), End B the rear (motor mount, spur gear, rear splitter).
* **Picture:** the picture is rendered, without the wheels, and is an illustration, not a source of data. Further views: [renders](../../renders).
* **License:** own files are not licensed for use by others, all rights are reserved (see the [root readme](../../readme.md#copyright)).

## Directories

| Directory | Content | Material, order |
|:---|:---|:---|
| `chassis_plate` | Chassis plate with 2 motor windows | Carbon 3.0 mm, 2D milling (DXF) |
| `motor_mount` | Dual motor mount with cooling fins and the variant without them | EN AW-6082-T6 (recommended), CNC |
| `battery_tray` | 2 battery trays (left as drawn, right mirrored) | Carbon 2.0 mm, 2D milling |
| `front_splitter` | Splitter plate and mounting plate of the front splitter | Carbon 3.0 mm (splitter plate) and 2.0 mm (mounting plate), 2D milling (DXF) |
| `rear_splitter` | Splitter plate and mounting plate of the rear splitter | Carbon 3.0 mm (splitter plate) and 2.0 mm (mounting plate), 2D milling (DXF) |
| `shaft_support` | 2 identical centre shaft supports, half of the split sleeve | Nylon PA12, MJF 3D print |
| `top_brace` | Top brace | Carbon 3.0 mm, 2D milling (DXF) |
| `fan_holder` | Fan holder for 2 fans 30 mm | Carbon 2.0 mm, 2D milling (DXF) |
| `speed_pinion` | 2 optional speed pinions 52T 48dp (identical) | EN AW-7075-T6, CNC, hard anodised |
| `assembly` | Assembly of the speedrun chassis with the dual motor setup (STEP) and assembly drawing | |

The directory of each part contains its STEP and STL files (the plates also DXF files), its parameter file or geometry data and its technical drawing. The full list: [directories and files](../../docs/directories.md).

## Documentation
The documents are in [`docs`](../../docs) in the root directory of the repository.

| Topic | Document |
|:---|:---|
| Dual motor mount, motors, pinions, speed pinion and spur gear | [Dual motor mount and drive](../../docs/motor_mount.md) |
| Chassis plate with 2 motor windows, outline between the axles, wheel clearance, closed and new holes | [Chassis plate with 2 motor windows](../../docs/chassis_plate.md) |
| Assembly file, interference check and clearances | [Assembly and checks](../../docs/assembly.md) |
| Battery trays, fit of other battery sizes | [Battery trays](../../docs/battery_tray.md) |
| Front splitter | [Front splitter](../../docs/front_splitter.md) |
| Rear splitter | [Rear splitter](../../docs/rear_splitter.md) |
| Centre shaft supports, critical speed of the centre driveshaft | [Centre shaft support](../../docs/shaft_support.md) |
| Study of a second bearing of the centre driveshaft | [Second bearing of the centre driveshaft](../../docs/second_shaft_bearing.md) |
| Top brace of 3.0 mm with the hole for the fan holder | [Top brace](../../docs/top_brace.md) |
| Fan holder, 2 fans 30 mm over the motors | [Fan holder](../../docs/fan_holder.md) |
| ESCs, batteries, wiring, setup of the ESCs | [Electronics layout](../../docs/electronics.md) |
| Part folders, technical drawings, pictures | [Directories and files](../../docs/directories.md) |
| Scripts, options and run times | [Scripts](../../docs/scripts.md) |

The technical drawings of a part are shown in the readme of its directory. Open points are listed in the document of each part.

## Regenerating the files
The scripts run from the root directory of the repository:

```bash
uv sync
uv run python scripts/dual_motor/<script>.py
```

The scripts, their order, their options and their outputs are listed in [scripts](../../docs/scripts.md).
