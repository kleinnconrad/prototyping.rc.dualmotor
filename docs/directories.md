# Directories and files

Part of the [CAD documentation](../cad/dual_motor/readme.md).

## Table of contents
* [Part directories](#part-directories)
* [Technical drawings](#technical-drawings)
* [Pictures](#pictures)

## Part directories
Folders in [`cad/dual_motor`](../cad/dual_motor):

| Folder | Files |
|:---|:---|
| `chassis_plate` | `chassis_plate_dual_motor.step`, `.stl`, `.dxf` (2D milling) and `_geometry.json` (outline, cutouts, holes, thickness, countersinks), in the coordinates of the chassis plate (z = -1.0 to 2.0); technical drawing `chassis_plate_dual_motor_technical_drawing.pdf` with the sheets as PNG |
| `motor_mount` | `dual_motor_mount.step`, `.stl` in the part coordinates of the motor mount (x = 0 pinion axis, y = 0 middle of the plate of the mount, z = 0 bottom face of the mount); technical drawing `dual_motor_mount_technical_drawing.pdf` with the sheets as PNG; variant without the cooling fins: `dual_motor_mount_without_fins.step`, `.stl` (same coordinates) and `dual_motor_mount_without_fins_technical_drawing.pdf` |
| `battery_tray` | `battery_tray_dual_motor_left.step`, `.stl` and `battery_tray_dual_motor_right.step`, `.stl` in the coordinates of the chassis plate (position in the car); `battery_tray_dual_motor.dxf` (milling file, one DXF for both trays) with `battery_tray_dual_motor_geometry.json`; parameters `battery_tray_dual_motor_parameters.json` with their sources (left tray; the right tray is mirrored) |
| `front_splitter` | `front_splitter_dual_motor_plate.step`, `.stl`, `.dxf`, `_geometry.json` and `front_splitter_dual_motor_mounting_plate.step`, `.stl`, `.dxf`, `_geometry.json` (STEP, STL and geometry data in the position in the car, DXF for the order); parameters `front_splitter_dual_motor_parameters.json` with their sources |
| `rear_splitter` | `rear_splitter_dual_motor_plate.step`, `.stl`, `.dxf`, `_geometry.json` and `rear_splitter_dual_motor_mounting_plate.step`, `.stl`, `.dxf`, `_geometry.json` (STEP, STL and geometry data in the position in the car, DXF for the order); parameters `rear_splitter_dual_motor_parameters.json` with their sources; technical drawings `rear_splitter_dual_motor_plate_technical_drawing.pdf` and `rear_splitter_dual_motor_mounting_plate_technical_drawing.pdf` with the sheets as PNG |
| `assembly` | `dual_motor_assembly.step`: assembly of the speedrun chassis with the parts of the dual motor setup (see [assembly and checks](assembly.md)); assembly drawing `dual_motor_assembly_technical_drawing.pdf` with the sheet as PNG; `dual_motor_assembly_setup_views.json`: views of the car for the setup drawing |
| `shaft_support` | `shaft_support_dual_motor_1.step`, `.stl` and `shaft_support_dual_motor_2.step`, `.stl` (2 identical supports, 47 mm apart) in the coordinates of the chassis plate and `shaft_support_dual_motor_sleeve_half.step`, `.stl` (one half of the split sleeve, axis along y from y = 0); parameters `shaft_support_dual_motor_parameters.json` (list "supports") with their sources; technical drawing `shaft_support_dual_motor_technical_drawing.pdf` with the sheets as PNG |
| `top_brace` | `top_brace_dual_motor.step`, `.stl`, `.dxf`, `_geometry.json` (in the coordinates of the speedrun top brace); parameters `top_brace_dual_motor_parameters.json`; technical drawing `top_brace_dual_motor_technical_drawing.pdf` (3 sheets) with the sheets as PNG |
| `fan_holder` | `fan_holder_dual_motor.step` (assembly position), `.stl`, `.dxf` (own frame), `_geometry.json`; parameters `fan_holder_dual_motor_parameters.json`; technical drawing `fan_holder_dual_motor_technical_drawing.pdf` (2 sheets) with the sheets as PNG |
| `speed_pinion` | `speed_pinion_dual_motor.step`, `.stl`, `.dxf` (tooth profile) in the part coordinates; parameters `speed_pinion_dual_motor_parameters.json`; technical drawing `speed_pinion_dual_motor_technical_drawing.pdf` with the sheets as PNG (drawing number RC-SR-SP-DM) |

Each part folder contains a `readme.md` that shows its technical drawing (generated with the drawings).

## Technical drawings
Technical drawings for the order (A3, first angle projection; the STEP file is the master geometry, dimensions that are not shown are taken from the model). The views are projected from the STEP files, the hole tables are read from them. The readme of each folder shows the sheets.

| Part | Material, order | Drawing |
|:---|:---|:---|
| Whole car (assembly) | Views and main dimensions, scale 1:2 | [assembly](../cad/dual_motor/assembly/readme.md) |
| Chassis plate | Carbon 3.0 mm, 2D milling (DXF) | [chassis_plate](../cad/dual_motor/chassis_plate/readme.md) |
| Dual motor mount (with cooling fins; variant without them) | EN AW-6082-T6 (recommended), CNC | [motor_mount](../cad/dual_motor/motor_mount/readme.md) |
| Centre shaft support (2 identical pieces) | Nylon PA12, MJF 3D print | [shaft_support](../cad/dual_motor/shaft_support/readme.md) |
| Top brace | Carbon 3.0 mm, 2D milling (DXF) | [top_brace](../cad/dual_motor/top_brace/readme.md) |
| Fan holder | Carbon 2.0 mm, 2D milling (DXF) | [fan_holder](../cad/dual_motor/fan_holder/readme.md) |
| Speed pinion 52T (optional, 2 identical pieces) | Aluminium 7075-T6, CNC, hard anodised | [speed_pinion](../cad/dual_motor/speed_pinion/readme.md) |
| Battery tray (left as drawn, right mirrored) | Carbon 2.0 mm, 2D milling | [battery_tray](../cad/dual_motor/battery_tray/readme.md) |
| Front splitter plate and mounting plate | Carbon 3.0 mm (splitter plate) and 2.0 mm (mounting plate), 2D milling (DXF) | [front_splitter](../cad/dual_motor/front_splitter/readme.md) |
| Rear splitter plate and mounting plate | Carbon 3.0 mm (splitter plate) and 2.0 mm (mounting plate), 2D milling (DXF) | [rear_splitter](../cad/dual_motor/rear_splitter/readme.md) |

The cap of the motor mount is unchanged: drawing in [`cad/generic_parts/motor_mount`](https://github.com/kleinnconrad/prototyping.rc.speedrun/blob/main/cad/generic_parts/motor_mount/readme.md) of the speedrun repository.

## Pictures
Pictures that are not CAD models, in this folder ([`docs`](.) in the root directory of the repository, the only docs folder), beside the documents:
* `dual_motor_drawing.png`: dual motor mount from the motor side, chassis plate with the closed holes and the new holes, check results (shown in [dual motor mount and drive](motor_mount.md) and [chassis plate](chassis_plate.md)).
* `dual_motor_electronics.png`: wiring diagram of the electronics layout (shown in [electronics layout](electronics.md)).
* `dual_motor_y_harness.svg`: schematic of the Y harness, pin connections of the receiver, the servo Y cable and the 2 ESCs (shown in the [root readme](../readme.md#wiring-of-the-escs) and in [electronics layout](electronics.md#connection-and-setup-of-the-escs)).
* `dual_motor_setup_drawing.svg`: technical drawing of the latest setup sheet in [`setup_sheets`](../setup_sheets) (shown in the [root readme](../readme.md#latest-setup)).

Renders (Cycles) of the car: [`renders`](../renders) in the root directory of the repository. `renders/8_fan_holder.png` shows the fan holder with the 2 fans on the top brace above the motors; `renders/5_dual_motor.png` is rendered without the top brace, the fan holder and the shock towers.

Base file of the top brace: `cad/speedrun_parts/chassis/top_brace_speedrun/top_brace_speedrun_geometry.json` (copy from the speedrun repository, commit `303bcb3`).
