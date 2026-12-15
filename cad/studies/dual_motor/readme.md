# Dual motor study

Study of a dual motor setup on the speedrun chassis plate (wide): a dual motor mount for 2 motors on the spur gear, a carbon chassis plate (3.0 mm) with a second motor window on the left side, 2 battery trays for shorty packs on edge on the outer parts of the chassis plate and a front splitter from carbon 3.0 mm. The parts of the speedrun chassis in the assembly `cad/assembly/speedrun_chassis_T410R.step` are not changed. Renders: [renders](../../../renders).

## Table of contents
* [Design](#design)
* [Checks](#checks)
* [Battery trays](#battery-trays)
* [Front splitter](#front-splitter)
* [Electronics layout](#electronics-layout)
* [Open points](#open-points)
* [Technical drawings](#technical-drawings)
* [Files](#files)
* [Regenerating the files](#regenerating-the-files)

## Design
![Dual motor setup: dual motor mount with the 2 motors, the pinions and the spur gear, view from the middle of the car](../../../renders/5_dual_motor.png)

![Dual motor study: dual motor mount from the motor side and the chassis plate with 2 motor windows](dual_motor_study_drawing.png)

Coordinates as for the speedrun chassis plate (x across the car, + right side; y along the car, End B at y = 0; z = 0 bottom face of the speedrun chassis plate, 2.0 mm). The chassis plate of the study (3.0 mm) lies at z = -1.0 to 2.0: its top face is the top face of the speedrun plate, on which all other parts stand.

| Part | Model | Source |
|:---|:---|:---|
| Dual motor mount | The verified motor mount (see [centre driveshaft and drive line](https://github.com/kleinnconrad/prototyping.rc.speedrun/blob/main/cad/docs/drive_line.md) in the speedrun repository) with the tall part mirrored to the left side instead of the hook beside the bearing seat. Aluminium 7075 (owner). Plate 6.0 mm, y = 59.48 to 65.48 mm, 99.0 mm wide (single mount 59.1 mm), 33.0 mm above the chassis plate. Long holes of the motor shaft and of the motor screws on both sides, as on the verified mount: the upper and the lower long hole of the motor screws cover the same range of the motor axis (owner, 2026-12-15), centres of the end radii x = ±19.05 to ±28.30 mm above and ±30.15 to ±39.40 mm below the motor axis. Bearing seat, cap and the 2 screws M3x18 of the cap unchanged. | Verified motor mount, mirrored |
| Fixing of the mount | 3 screws M3 from below: H09, H10 and the new hole H37 at x = -45.33 mm, y = 62.48 mm (H09 mirrored) | Derived |
| Motors | 2 x 3660 (simple bodies: can 36 x 60 mm, shaft 5 mm), face on the mount, motor axes at x = ±31.90 mm, z = 19.20 mm (height of the pinion axis) | `spec_brushless_combo.yaml` |
| Pinions | 48T 48DP, 6.0 mm face width, centred on the spur gear 72T; ratio 1.50, the same as 45T on 68T (over 130 km/h, `spec_gearing.yaml`); centre distance 31.75 mm plus 0.15 mm backlash; teeth with the simplified profile of the spur gear | Spec, assumed (face width, hub) |
| Usable range of the motor axis | 24.60 to 33.85 mm per side (spur gear plus pinion 93 to 127 teeth), as the verified mount | Verified motor mount |
| Direction of rotation | Both pinions mesh with the same spur gear on opposite sides and both motors face End A: both motors turn in the same direction | Derived |
| Chassis plate (study) | Carbon plate 3.0 mm (owner), 2D milling (DXF file). Outline and holes of the speedrun chassis plate (wide) with the longer motor window, plus the right motor window mirrored to the left side: x = -40.06 to -16.59 mm, y = 65.63 to 128.90 mm, corner radius 3.0 mm; new hole H37; new holes H38 to H45 of the 2 battery trays on the outer parts (see [battery trays](#battery-trays)). Countersinks 6.2 mm on the bottom face. | Owner (material, thickness), mirrored, derived (holes of the trays) |
| Closed holes | H12 and H15 lie in the new window. H11 and H14 keep walls of 0.94 mm and 0.85 mm, and their countersinks (6.2 mm on the bottom face) open into the window. These 4 holes are closed in the study plate. | Derived |

## Checks
Results of `generate_dual_motor_study.py`:

| Check | Result |
|:---|:---|
| Interference of the 13 new and changed parts (chassis plate, dual motor mount, 2 motors, 2 motor shafts, 2 pinions, front splitter with screws and body posts) with the 189 other parts of the assembly | 0 mm³ |
| Motor to chassis plate | 0.04 mm (between the face of the mount and the start of the window, the same as with the single mount) |
| Motor to top brace | 4.85 mm |
| Motor to cup joint End B | 9.05 mm |
| Between the motors | 27.8 mm |
| Pinion to spur gear | 0.02 mm (simplified teeth with 0.15 mm backlash on the centre distance) |
| Pinion to bulkheads End B | 5.60 mm |
| Pinion to dual motor mount | 0.55 mm |
| Dual motor mount to top brace | 1.08 mm |
| Mass of the dual motor mount | 34.1 g in 7075 (single mount 18.2 g) |
| Mass of the chassis plate | 185 g in carbon 3.0 mm (speedrun plate with one motor window, 6082 2.0 mm: 217 g) |

## Battery trays
![Battery tray on the right outer part of the chassis plate](../../../renders/6_battery_trays.png)

2 batteries (owner: 2 x 2S or 2 x 3S, shorty packs), one on each outer part of the chassis plate; the motors and the ESCs sit on the inner part (owner). Flat, a shorty pack (47 mm wide) does not fit between the motor and the edge of the chassis plate, so each battery stands on its narrow side (owner) in a tray. The trays are generated by `generate_battery_trays_dual_motor.py` with the script of the [speedrun battery tray](https://github.com/kleinnconrad/prototyping.rc.speedrun/tree/main/cad/speedrun_parts/battery_tray) (`scripts/cad/generate_battery_tray.py`, copy, unchanged) and the parameters `battery_tray_dual_motor_parameters.json`.

| Part | Model | Source |
|:---|:---|:---|
| Battery (2 pieces) | Shorty LiPo hardcase, 2S or 3S, up to 96 x 47 x 25 mm, on edge: x = ±67.0 to ±92.0 mm, y = 95.0 to 191.0 mm, top 53.0 mm above z = 0. Leads at the end toward End B. The 3S pack of the study (95.7 x 46.8 x 24.7 mm, for example Reedy Wolfpack 3S 3000 mAh) fits. | Owner (shorty packs), manufacturer (size) |
| Battery tray (2 pieces) | Design of the speedrun battery tray: floor 4.0 mm on the chassis plate, 2 end stops 8.0 mm high, side walls 2.0 mm thick and 15.0 mm high (speedrun tray: 6.0 mm, the battery stands on edge), 2 velcro straps 20 mm, 50 mm apart, that wrap battery and floor through slots and channels under the floor. Slots 3.0 mm wide across the car (speedrun tray: 4.5 mm), so that the ears of the floor at the inner slots stay clear of the ESCs. Tray x = ±64.5 to ±94.5 mm (ears at the straps ±63.5 to ±95.5 mm), y = 87.1 to 198.9 mm. Right tray = left tray mirrored. MJF 3D print in nylon PA12 (as the speedrun tray), 15.0 g each. | Speedrun battery tray, derived (position) |
| Fixing | 4 countersunk screws M3x8 from below per tray through the chassis plate (3.0 mm) into blind holes 5.5 mm deep in the end stops: left tray H38 (-71.5, 91.1), H39 (-87.5, 91.1), H40 (-71.5, 194.9), H41 (-87.5, 194.9); right tray H42 to H45 (mirrored) | Derived |

Results of `generate_battery_trays_dual_motor.py`:

| Check | Result |
|:---|:---|
| Holes of the trays | H38 to H41 and the mirrored holes H42 to H45 are holes of the chassis plate |
| Distance of the trays to the edge of the chassis plate | 4.79 mm |
| Interference of the trays, the batteries and the straps with the parts of the assembly | 0 mm³ |
| Tray right to floating post of the servo mount | 1.10 mm |
| Tray right to servo | 6.31 mm |
| Battery right to top plate of the servo mount | 3.60 mm |
| Tray to motor | 14.60 mm |
| Tray to ESC (electronics layout) | 1.20 mm (ears at the straps) |

Fit of other battery sizes on the outer parts (footprints with tray walls, ESCs crosswise behind the motors):
* Shorty 96 x 47 x 25 mm on edge: fits on both sides (this design).
* Shorty 96 x 47 x 37 mm (3S) on edge: fits on the left side only with the ESC lengthwise; on the right side the servo mount is in the way.
* Shorty 96 x 47 mm flat: does not fit; the tray would reach 2.4 mm beyond the edge of the chassis plate beside the motor.
* Standard 138 x 47 mm, flat or on edge, and the speedrun battery tray (57 x 153.8 mm): do not fit. The slanted edges of the chassis plate at both ends limit the length on the outer parts (full width from y = 85.9 to 204.6 mm only).

## Front splitter
Front splitter of the dual motor setup (owner, 2026-12-15): the [speedrun front splitter](https://github.com/kleinnconrad/prototyping.rc.speedrun/tree/main/cad/speedrun_parts/front_splitter) from carbon 3.0 mm, so that it matches the chassis plate. Same outlines and holes; generated by `generate_front_splitter_dual_motor.py` with the script of the speedrun front splitter (`scripts/cad/generate_front_splitter.py`, copy, unchanged) and the parameters `front_splitter_dual_motor_parameters.json`. The study builds the same parts into its assembly instead of the speedrun front splitter.

| Part | Model | Source |
|:---|:---|:---|
| Splitter plate | Carbon 3.0 mm in the plane of the chassis plate: bottom faces flush at z = -1.0, top faces at z = 2.0. Outline of the speedrun splitter plate (edge of the body offset outward, notch for the front end of the chassis plate), countersinks on the bottom face. 39.93 cm³, 63.9 g. | Owner (thickness), speedrun front splitter |
| Mounting plate | Carbon 3.0 mm on the top faces of the chassis plate and of the splitter plate (z = 2.0 to 5.0); both plates can be cut from one carbon plate. Holes M1 to M3 on H34, H35 and H36, joints J1 to J5, body posts P1 and P2. 8.91 cm³, 14.3 g. | Speedrun front splitter |
| Screws | Countersunk screws M3x10 from below with hex nuts M3 on the mounting plate (speedrun front splitter: M3x8); the screws of the body posts end in the posts | Derived (2 plates of 3.0 mm and the nut) |
| Body posts | Stock parts on the mounting plate, 1.0 mm higher than on the speedrun front splitter | Speedrun front splitter |

* Check of `generate_front_splitter_dual_motor.py`: no overlap of the plates, the screws and the body posts with each other, with the chassis plate and with the 30 parts of the assembly at End A; the bottom and top faces of the splitter plate and of the chassis plate are flush.
* DXF files for the order: in the frame of each plate (lower left corner of the outline at 0, 0), as for the speedrun front splitter.

## Electronics layout
![Dual motor setup with the electronics layout: ESCs behind the motors, batteries on edge in the trays on the outer parts, receiver on the servo plate](../../../renders/7_electronics.png)

![Wiring of the dual motor setup: 2 batteries, 2 ESCs, 2 motors, Y junction, receiver and servo](dual_motor_study_electronics.png)

One battery and one ESC per motor; both ESCs get the same throttle signal. The ESCs, the batteries and the wires are simple bodies for the layout; they are not in the assembly file. `generate_dual_motor_electronics.py` checks them and draws the wiring diagram; the render shows them in the car.

| Part | Model | Source |
|:---|:---|:---|
| ESC (2 pieces) | Hobbywing QuicRun WP 10BL120 G2, 52.8 x 39.8 x 38.2 mm, with the fan on the top. Crosswise behind each motor (as on the car): x = ±9.5 to ±62.3 mm, y = 129.4 to 169.2 mm. Between the end of the motor and the servo mount there are 43 mm along the car, so the ESC does not fit lengthwise on the right side. | Manufacturer (size) |
| Battery (2 pieces) | Shorty 2S or 3S, up to 96 x 47 x 25 mm, on edge in the trays on the outer parts, outside the ESC: x = ±67.0 to ±92.0 mm, y = 95.0 to 191.0 mm (see [battery trays](#battery-trays)) | Owner, manufacturer (size) |
| Battery leads | Each battery feeds the ESC on its side: leads from the end of the battery (End B side) to an XT60 connector pair beside the motor, from there to the face of the ESC | Simple bodies |
| Motor wires | A, B, C from the face of the ESC over the gap of 3.9 mm to the top of the motor near its end | Simple bodies |
| Receiver | Konect RG4CHWP (4 channels), size 36 x 24 x 14 mm assumed, on the top plate of the servo mount; plugs of channel 1 and 2 on its inner face | Spec (model), assumed (size) |
| Signal cables | Signal cables of both ESCs joined in a Y junction on the top brace, Y cable to channel 2 (throttle); servo cable to channel 1 (steering) | Simple bodies |

* Interference check: the 2 ESCs overlap with the centre shaft support of the speedrun chassis (right ESC 186.5 mm³, left ESC 79.2 mm³), which gets a new design (see [open points](#open-points)). Apart from this, the new parts do not overlap with the parts of the assembly and with each other (each wire touches only the parts at its ends).
* Clearances: ESC to servo mount 1.45 mm, ESC to motor shaft 0.92 mm, ESC to top brace 3.57 mm, ESC to battery tray 1.20 mm, battery to ESC 4.70 mm, battery tray to servo mount 1.10 mm, XT60 to motor 2.79 mm.
* BEC: both ESCs have a BEC output. At the Y junction the red wire (BEC +) of one ESC is removed, so that the 2 BEC outputs do not work in parallel.
* Not modelled: body (190 mm wide), switches of the ESCs, antenna.

## Open points
* Centre shaft support: the 2 ESCs of the electronics layout overlap with the centre shaft support of the speedrun chassis (right ESC 186.5 mm³, left ESC 79.2 mm³). The dual motor setup gets a new design of the centre shaft support (owner); the drive parts of the study are free of interference.
* Body: the batteries stand on edge with their top 53.0 mm above z = 0 and their outer side at |x| = 92.0 mm (trays up to 95.5 mm). The body (190 mm wide) is not modelled; the fit under the body is open.
* Chassis plate 3.0 mm: its bottom face lies 1.0 mm lower than the one of the speedrun plate, so the ground clearance is 1.0 mm less at the same ride height. The screws from below through the plate are 1.0 mm longer than on the speedrun chassis (battery trays M3x8, front splitter M3x10, other parts: length of the speedrun screw plus 1.0 mm).
* Front splitter: the clearance to the front tyres is not checked in this repository (outline of the speedrun front splitter: 3.95 mm at 45 degrees and 4 mm droop there; the bottom face lies 1.0 mm lower).
* Battery trays: not printed and not tested. The slots of the straps are narrower than on the speedrun tray (3.0 mm instead of 4.5 mm). Thicker packs (3S shorty approx. 37 mm) and standard packs (138 mm) do not fit (see [battery trays](#battery-trays)).
* Electronics layout: the gap of 3.9 mm between the motor and the ESC leaves little room for the motor wires and their connectors.
* The motor axes are fixed by the spur gear (x = ±24.60 to 33.85 mm). The left motor window can therefore not be moved clear of the holes H11, H12, H14 and H15.
* Electronics: 2 ESCs (or one ESC for 2 motors) with the same throttle signal; synchronisation of 2 sensorless motors on one spur gear.
* Load: at full power of both motors, the torque on the spur gear, the rear pinion shaft and the drive line doubles (not evaluated).
* The motors, the pinions (face width, hub) and the gaps are simple bodies or assumptions.

## Technical drawings
Technical drawings of the dual motor mount and the chassis plate for a later order (A3, first angle projection; the STEP file is the master geometry, dimensions that are not shown are taken from the model). The views are projected from the STEP files, the hole table is read from them. The cap of the mount is unchanged: drawing in [`cad/generic_parts/motor_mount`](https://github.com/kleinnconrad/prototyping.rc.speedrun/blob/main/cad/generic_parts/motor_mount/readme.md) of the speedrun repository.

**Dual motor mount (study)**, EN AW-7075-T6, scale 2:1. Sheet 1: views, main dimensions, callouts of the U-notch and the long holes, labels of the holes. Sheet 2: hole table (threads M3 from below for H09, H10 and H37, threads M3 from above for the screws of the cap) and notes.

![Dual motor mount (study), technical drawing, sheet 1](dual_motor_mount_study_technical_drawing_sheet_1.png)

![Dual motor mount (study), technical drawing, sheet 2](dual_motor_mount_study_technical_drawing_sheet_2.png)

**Chassis plate for the dual motor setup (study)**, carbon plate 3.0 mm, scale 1:1 (DXF file for the 2D milling: `chassis_plate_dual_motor_study.dxf`). Sheet 1: view from above with the 2 motor windows and the hole names (H11, H12, H14 and H15 closed, H37 and the holes H38 to H45 of the battery trays new). Sheet 2: hole table with the countersinks and notes.

![Chassis plate for the dual motor setup (study), technical drawing, sheet 1](chassis_plate_dual_motor_study_technical_drawing_sheet_1.png)

![Chassis plate for the dual motor setup (study), technical drawing, sheet 2](chassis_plate_dual_motor_study_technical_drawing_sheet_2.png)

**Battery trays**: no technical drawing; the STL files are for the 3D print, the STEP files are the master geometry. **Front splitter**: no technical drawing; the DXF files are for the order (2D milling), the outlines are the ones of the speedrun front splitter.

## Files
| File | Content |
|:---|:---|
| `dual_motor_mount_study.step`, `.stl` | Dual motor mount in the part coordinates of the motor mount (x = 0 pinion axis, y = 0 middle of the plate of the mount, z = 0 bottom face of the mount) |
| `chassis_plate_dual_motor_study.step`, `.stl`, `.dxf` | Chassis plate (study) in the coordinates of the chassis plate (z = -1.0 to 2.0); DXF for the 2D milling |
| `chassis_plate_dual_motor_study_geometry.json` | Geometry data of the chassis plate (study): outline, cutouts, holes, thickness and countersink parameters |
| `dual_motor_study_assembly.step` | Assembly of the speedrun chassis with the chassis plate (study), the dual motor mount instead of the motor mount, the 2 motors, motor shafts and pinions and the front splitter of the dual motor setup (STEP AP214, one solid per part, 202 parts). The battery trays are not in the assembly file. |
| `dual_motor_study_drawing.png` | Dual motor mount from the motor side, chassis plate (study) with the closed holes and the new holes, check results |
| `dual_motor_study_electronics.png` | Wiring diagram of the electronics layout and notes |
| `generate_dual_motor_study.py` | Script that generates the parts, the assembly and the drawing picture |
| `dual_motor_mount_study_technical_drawing.pdf`, `..._sheet_1.png`, `..._sheet_2.png` | Technical drawing of the dual motor mount (2 sheets A3) |
| `chassis_plate_dual_motor_study_technical_drawing.pdf`, `..._sheet_1.png`, `..._sheet_2.png` | Technical drawing of the chassis plate (study), 2 sheets A3 |
| `battery_tray_dual_motor_left.step`, `.stl`, `battery_tray_dual_motor_right.step`, `.stl` | Battery trays in the coordinates of the chassis plate (position in the car) |
| `battery_tray_dual_motor_parameters.json` | Parameters of the battery trays with their sources (left tray; the right tray is mirrored) |
| `generate_battery_trays_dual_motor.py` | Script that generates the battery trays and checks them |
| `front_splitter_dual_motor_plate.step`, `.stl`, `.dxf`, `_geometry.json` | Splitter plate of the front splitter (STEP, STL and geometry data in the position in the car, DXF for the order) |
| `front_splitter_dual_motor_mounting_plate.step`, `.stl`, `.dxf`, `_geometry.json` | Mounting plate of the front splitter (as the splitter plate) |
| `front_splitter_dual_motor_parameters.json` | Parameters of the front splitter with their sources |
| `generate_front_splitter_dual_motor.py` | Script that generates the front splitter and checks it |
| `generate_dual_motor_electronics.py` | Script that checks the electronics layout (assembly of the study and battery trays) and draws the wiring diagram |
| `render_dual_motor.py` | Script of the renders in the directory `renders` of the repository (Cycles) |

## Regenerating the files
The scripts read the parameters of the drive line, the geometry data of the speedrun chassis plate with the longer motor window and the assembly `cad/assembly/speedrun_chassis_T410R.step`. These are copies from the speedrun repository, where `scripts/cad/generate_speedrun_assembly.py` generates the assembly (see [generating the files](../../../readme.md#generating-the-files)). Run the scripts from the root directory of the repository:

```bash
python cad/studies/dual_motor/generate_dual_motor_study.py
python cad/studies/dual_motor/generate_battery_trays_dual_motor.py
python cad/studies/dual_motor/generate_front_splitter_dual_motor.py
python cad/studies/dual_motor/generate_dual_motor_electronics.py
python scripts/cad/generate_technical_drawings.py --part dual_motor_mount
python scripts/cad/generate_technical_drawings.py --part chassis_plate_dual_motor
uv run --with bpy python cad/studies/dual_motor/render_dual_motor.py
```

* Options of `generate_dual_motor_study.py`: `--out <directory>` writes the files to another directory, `--no-picture` skips the drawing picture.
* `generate_battery_trays_dual_motor.py` and `generate_front_splitter_dual_motor.py` read the geometry data of the chassis plate and the assembly of this directory; the options `--plate-geom <json>`, `--assembly <step file>` and `--out <directory>` set other files, `--no-check` skips the checks.
* `generate_dual_motor_electronics.py` reads `dual_motor_study_assembly.step` and the geometry data of the chassis plate of this directory and writes the wiring diagram into this directory; the options `--assembly <step file>`, `--plate-geom <json>` and `--out <png file>` set other files.
* `render_dual_motor.py`: options `--views`, `--size`, `--samples`, `--reuse` (STL files of the last run in `out/render_dual_motor/stl`).
* Run time: approx. 30 s for the study, 20 s for the battery trays, 15 s for the front splitter, 1.5 min for the electronics layout, 15 s for the technical drawings, approx. 15 min for the renders. Requires the packages cadquery and matplotlib, for the renders bpy.
