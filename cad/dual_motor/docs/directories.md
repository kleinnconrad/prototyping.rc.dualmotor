# Directories and files

Part of the [CAD documentation](../readme.md).

## Table of contents
* [Part directories](#part-directories)
* [Technical drawings](#technical-drawings)
* [Pictures](#pictures)

## Part directories
| Folder | Files |
|:---|:---|
| `chassis_plate` | `chassis_plate_dual_motor.step`, `.stl`, `.dxf` (2D milling) and `_geometry.json` (outline, cutouts, holes, thickness, countersinks), in the coordinates of the chassis plate (z = -1.0 to 2.0); technical drawing `chassis_plate_dual_motor_technical_drawing.pdf` with the sheets as PNG |
| `motor_mount` | `dual_motor_mount.step`, `.stl` in the part coordinates of the motor mount (x = 0 pinion axis, y = 0 middle of the plate of the mount, z = 0 bottom face of the mount); technical drawing `dual_motor_mount_technical_drawing.pdf` with the sheets as PNG |
| `battery_tray` | `battery_tray_dual_motor_left.step`, `.stl` and `battery_tray_dual_motor_right.step`, `.stl` in the coordinates of the chassis plate (position in the car); parameters `battery_tray_dual_motor_parameters.json` with their sources (left tray; the right tray is mirrored) |
| `front_splitter` | `front_splitter_dual_motor_plate.step`, `.stl`, `.dxf`, `_geometry.json` and `front_splitter_dual_motor_mounting_plate.step`, `.stl`, `.dxf`, `_geometry.json` (STEP, STL and geometry data in the position in the car, DXF for the order); parameters `front_splitter_dual_motor_parameters.json` with their sources |
| `rear_splitter` | `rear_splitter_dual_motor_plate.step`, `.stl`, `.dxf`, `_geometry.json` and `rear_splitter_dual_motor_mounting_plate.step`, `.stl`, `.dxf`, `_geometry.json` (STEP, STL and geometry data in the position in the car, DXF for the order); parameters `rear_splitter_dual_motor_parameters.json` with their sources; technical drawings `rear_splitter_dual_motor_plate_technical_drawing.pdf` and `rear_splitter_dual_motor_mounting_plate_technical_drawing.pdf` with the sheets as PNG |
| `assembly` | `dual_motor_assembly.step`: assembly of the speedrun chassis with the parts of the dual motor setup (see [assembly and checks](assembly.md)); assembly drawing `dual_motor_assembly_technical_drawing.pdf` with the sheet as PNG |
| `shaft_support` | `shaft_support_dual_motor_1.step`, `.stl` and `shaft_support_dual_motor_2.step`, `.stl` (2 identical supports, 47 mm apart) in the coordinates of the chassis plate and `shaft_support_dual_motor_sleeve_half.step`, `.stl` (one half of the split sleeve, axis along y from y = 0); parameters `shaft_support_dual_motor_parameters.json` (list "supports") with their sources; technical drawing `shaft_support_dual_motor_technical_drawing.pdf` with the sheets as PNG |
| `speed_pinion` | `speed_pinion_dual_motor.step`, `.stl`, `.dxf` (tooth profile) in the part coordinates; parameters `speed_pinion_dual_motor_parameters.json`; technical drawing `speed_pinion_dual_motor_technical_drawing.pdf` with the sheets as PNG (drawing number RC-SR-SP-DM) |
| `docs` | Documentation of the parts, the checks, the electronics layout and the scripts |

Each part folder contains a `readme.md` that shows its technical drawing (generated with the drawings).

## Technical drawings
Technical drawings for the order (A3, first angle projection; the STEP file is the master geometry, dimensions that are not shown are taken from the model). The views are projected from the STEP files, the hole tables are read from them. The readme of each folder shows the sheets.

| Part | Material, order | Drawing |
|:---|:---|:---|
| Whole car (assembly) | Views and main dimensions, scale 1:2 | [assembly](../assembly/readme.md) |
| Chassis plate | Carbon 3.0 mm, 2D milling (DXF) | [chassis_plate](../chassis_plate/readme.md) |
| Dual motor mount | EN AW-7075-T6, CNC | [motor_mount](../motor_mount/readme.md) |
| Centre shaft support (2 identical pieces) | Nylon PA12, MJF 3D print | [shaft_support](../shaft_support/readme.md) |
| Speed pinion 52T (optional, 2 identical pieces) | Aluminium 7075-T6, CNC, hard anodised | [speed_pinion](../speed_pinion/readme.md) |
| Battery tray (left as drawn, right mirrored) | Nylon PA12, MJF 3D print | [battery_tray](../battery_tray/readme.md) |
| Front splitter plate and mounting plate | Carbon 3.0 mm (splitter plate) and 2.0 mm (mounting plate), 2D milling (DXF) | [front_splitter](../front_splitter/readme.md) |
| Rear splitter plate and mounting plate | Carbon 3.0 mm (splitter plate) and 2.0 mm (mounting plate), 2D milling (DXF) | [rear_splitter](../rear_splitter/readme.md) |

The cap of the motor mount is unchanged: drawing in [`cad/generic_parts/motor_mount`](https://github.com/kleinnconrad/prototyping.rc.speedrun/blob/main/cad/generic_parts/motor_mount/readme.md) of the speedrun repository.

## Pictures
Pictures that are not CAD models, in [`docs`](../../../docs) in the root directory of the repository:
* `dual_motor_drawing.png`: dual motor mount from the motor side, chassis plate with the closed holes and the new holes, check results (shown in [dual motor mount and drive](motor_mount.md) and [chassis plate](chassis_plate.md)).
* `dual_motor_electronics.png`: wiring diagram of the electronics layout (shown in [electronics layout](electronics.md)).
* `dual_motor_y_harness.svg`: schematic of the Y harness, pin connections of the receiver, the servo Y cable and the 2 ESCs (shown in the [root readme](../../../readme.md#wiring-of-the-escs) and in [electronics layout](electronics.md#connection-and-setup-of-the-escs)).

Renders (Cycles) of the car: [`renders`](../../../renders) in the root directory of the repository.
