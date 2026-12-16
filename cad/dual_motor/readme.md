# Dual motor setup

Parts of the dual motor setup on the speedrun chassis (wide): a dual motor mount for 2 motors on the spur gear, a carbon chassis plate (3.0 mm) with a second motor window on the left side, 2 battery trays for shorty packs on edge on the outer parts of the chassis plate, a front splitter from carbon 3.0 mm and 2 centre shaft supports (behind the motors and between the ESCs and the servo mount). Every part has its own folder. The parts of the speedrun chassis in the assembly `cad/assembly/speedrun_chassis_T410R.step` are not changed. Renders: [renders](../../renders).

## Table of contents
* [Design](#design)
* [Checks](#checks)
* [Battery trays](#battery-trays)
* [Front splitter](#front-splitter)
* [Centre shaft support](#centre-shaft-support)
* [Second bearing of the centre driveshaft](#second-bearing-of-the-centre-driveshaft)
* [Electronics layout](#electronics-layout)
* [Open points](#open-points)
* [Technical drawings](#technical-drawings)
* [Folders and files](#folders-and-files)
* [Regenerating the files](#regenerating-the-files)

## Design
![Dual motor setup: complete build without the wheels, view from the front right](../../renders/1_car_no_tyres.png)

![Dual motor mount from the motor side and the chassis plate with 2 motor windows](../../docs/dual_motor_drawing.png)

Coordinates as for the speedrun chassis plate (x across the car, + right side; y along the car, End B at y = 0; z = 0 bottom face of the speedrun chassis plate, 2.0 mm). The chassis plate of the dual motor setup (3.0 mm) lies at z = -1.0 to 2.0: its top face is the top face of the speedrun plate, on which all other parts stand.

| Part | Model | Source |
|:---|:---|:---|
| Dual motor mount | The verified motor mount (see [centre driveshaft and drive line](https://github.com/kleinnconrad/prototyping.rc.speedrun/blob/main/cad/docs/drive_line.md) in the speedrun repository) with the tall part mirrored to the left side instead of the hook beside the bearing seat. Aluminium 7075 (owner). Plate 6.0 mm, y = 59.48 to 65.48 mm, 99.0 mm wide (single mount 59.1 mm), 33.0 mm above the chassis plate. Long holes of the motor shaft and of the motor screws on both sides, as on the verified mount: the upper and the lower long hole of the motor screws cover the same range of the motor axis (owner, 2026-12-15), centres of the end radii x = ±19.05 to ±28.30 mm above and ±30.15 to ±39.40 mm below the motor axis. Bearing seat, cap and the 2 screws M3x18 of the cap unchanged. | Verified motor mount, mirrored |
| Fixing of the mount | 3 screws M3 from below: H09, H10 and the new hole H37 at x = -45.33 mm, y = 62.48 mm (H09 mirrored) | Derived |
| Motors | 2 x Hobbywing QuicRun 3652SL G2 4000KV (sensorless, approx. 224 g), name in the model "motor 3652SL" (simple bodies 36 x 52 mm, shaft 3.175 mm, 15 mm long; 14.35 mm are needed from the motor face to the far face of a 6 mm pinion centred on the spur gear), face on the mount, motor axes at x = ±28.99 mm, z = 19.20 mm (height of the pinion axis), motor ends at y = 117.48 mm | [`specs`](../../specs) (QuicRun), derived |
| Spur gear and pinions | 2 pinions 45T 48DP (Robinson Racing RRP1345, hard coated aluminium, 1/8 inch bore) on the plastic spur gear 64T 48DP (Kimbrough Precision Gear KIM300; owner, 2026-12-16) with 2 QuicRun combos (38030208, 3652SL G2 4000KV), see [`specs`](../../specs); 6.0 mm face width, centred on the spur gear; ratio 1.42, FDR 3.51; centre distance 28.84 mm plus 0.15 mm backlash; teeth with the simplified profile of the spur gear. The spur gear 64T replaces the spur gear 72T of the speedrun assembly in `dual_motor_assembly.step` | Owner, assumption (face width) |
| Usable range of the motor axis | 24.60 to 33.85 mm per side (spur gear plus pinion 93 to 127 teeth), as the verified mount; the centre shaft supports do not limit the motor axis (see [centre shaft support](#centre-shaft-support)) | Verified motor mount, derived |
| Direction of rotation | Both pinions mesh with the same spur gear on opposite sides and both motors face End A: both motors turn in the same direction | Derived |
| Chassis plate | Carbon plate 3.0 mm (owner), 2D milling (DXF file). Outline and holes of the speedrun chassis plate (wide) with the longer motor window, plus the right motor window mirrored to the left side: x = -40.06 to -16.59 mm, y = 65.63 to 128.90 mm, corner radius 3.0 mm; new hole H37; new holes H38 to H45 of the 2 battery trays on the outer parts (see [battery trays](#battery-trays)); new holes H46 to H49 of the 2 centre shaft supports (see [centre shaft support](#centre-shaft-support)). Countersinks 6.2 mm on the bottom face. | Owner (material, thickness, holes of the support), mirrored, derived (holes of the trays) |
| Closed holes | H12 and H15 lie in the new window. H11 and H14 keep walls of 0.94 mm and 0.85 mm, and their countersinks (6.2 mm on the bottom face) open into the window. These 4 holes are closed in the chassis plate of the dual motor setup. H13, H16 and H20 are not used in the dual motor setup (owner, 2026-12-15) and stay closed; the supports use the new holes H46 to H49. The plate drawing shows 42 holes. | Derived, owner (H13, H16, H20) |
| Top brace | Speedrun top brace (linked, not copied); it fits the Carten stock bulkheads (owner) | Speedrun repository |

## Checks
Results of `generate_dual_motor.py`:

| Check | Result |
|:---|:---|
| Interference of the 20 new and changed parts (chassis plate, dual motor mount, 2 motors, 2 motor shafts, 2 pinions, spur gear 64T, front splitter with screws and body posts, 2 centre shaft supports with bearings and sleeves) with all 205 parts of the assembly | largest overlap 0 mm³ |
| Motor to chassis plate | 0.04 mm (between the face of the mount and the start of the window, the same as with the single mount) |
| Motor to top brace | 3.01 mm |
| Motor to cup joint End B | 6.14 mm |
| Between the motors | 21.98 mm |
| Pinion to spur gear | 0.02 mm (simplified teeth with 0.15 mm backlash on the centre distance) |
| Pinion to bulkheads End B | 4.37 mm |
| Pinion to dual motor mount | 0.55 mm |
| Dual motor mount to top brace | 1.08 mm |
| Mass of the dual motor mount | 34.1 g in 7075 (single mount 18.2 g) |
| Mass of the chassis plate | 185 g (115.89 cm³) in carbon 3.0 mm (speedrun plate with one motor window, 6082 2.0 mm: 217 g) |

## Battery trays
![Battery tray on the right outer part of the chassis plate](../../renders/6_battery_trays.png)

2 batteries (owner: 2 x 2S or 2 x 3S, shorty packs), one on each outer part of the chassis plate; the motors and the ESCs sit on the inner part (owner). Flat, a shorty pack (47 mm wide) does not fit between the motor and the edge of the chassis plate, so each battery stands on its narrow side (owner) in a tray. The trays sit as far toward End A as possible without touching the steering (owner): the slanted front edge of the chassis plate limits them first, the steering and the front tyres are further away. The trays are generated by `generate_battery_trays_dual_motor.py` with the script of the [speedrun battery tray](https://github.com/kleinnconrad/prototyping.rc.speedrun/tree/main/cad/speedrun_parts/battery_tray) (`scripts/cad/generate_battery_tray.py`, copy, unchanged) and the parameters `battery_tray/battery_tray_dual_motor_parameters.json`.

| Part | Model | Source |
|:---|:---|:---|
| Battery (2 pieces) | Shorty LiPo hardcase, 2S or 3S, up to 96 x 47 x 25 mm, on edge: x = ±67.6 to ±92.6 mm, y = 105.8 to 201.8 mm, top 53.0 mm above z = 0. Leads at the end toward End B. The 3S pack of the electronics layout (95.7 x 46.8 x 24.7 mm, for example Reedy Wolfpack 3S 3000 mAh) fits. | Owner (shorty packs), manufacturer (size) |
| Battery tray (2 pieces) | Design of the speedrun battery tray: floor 4.0 mm on the chassis plate, 2 end stops 8.0 mm high, side walls 2.0 mm thick and 15.0 mm high (speedrun tray: 6.0 mm, the battery stands on edge), 2 velcro straps 20 mm, 50 mm apart, that wrap battery and floor through slots and channels under the floor. Slots 3.0 mm wide across the car (speedrun tray: 4.5 mm), so that the ears of the floor at the inner slots stay clear of the ESCs. Tray x = ±65.1 to ±95.1 mm (ears at the straps ±64.1 to ±96.1 mm), y = 97.9 to 209.7 mm. Right tray = left tray mirrored. MJF 3D print in nylon PA12 (as the speedrun tray), 15.0 g each. | Speedrun battery tray, derived (position) |
| Fixing | 4 countersunk screws M3x8 from below per tray through the chassis plate (3.0 mm) into blind holes 5.5 mm deep in the end stops: left tray H38 (-72.1, 101.9), H39 (-88.1, 101.9), H40 (-72.1, 205.7), H41 (-88.1, 205.7); right tray H42 to H45 (mirrored) | Derived |

Results of `generate_battery_trays_dual_motor.py`:

| Check | Result |
|:---|:---|
| Holes of the trays | H38 to H41 and the mirrored holes H42 to H45 are holes of the chassis plate |
| Distance of the trays to the slanted front edge of the chassis plate | 1.03 mm (limit 1.0 mm: the trays cannot move further toward End A) |
| Interference of the trays, the batteries and the straps with the parts of the assembly | 0 mm³ |
| Tray to front tyre (64 x 30 mm) over ±45 degrees of steering | 30.75 mm (at -45 degrees) |
| Tray, battery and straps to the steering (servo, links, bellcranks, bridge) | 2.90 mm (servo) |
| Tray right to floating post of the servo mount | 1.70 mm |
| Battery right to top plate of the servo mount | 4.20 mm |
| Tray to motor | 18.11 mm |
| Tray to ESC (electronics layout) | 2.30 mm (ears at the straps) |

Fit of other battery sizes on the outer parts (footprints with tray walls, ESCs crosswise behind the motors):
* Shorty 96 x 47 x 25 mm on edge: fits on both sides (this design).
* Shorty 96 x 47 x 37 mm (3S) on edge: fits on the left side only with the ESC lengthwise; on the right side the servo mount is in the way.
* Shorty 96 x 47 mm flat: does not fit; the tray would reach 2.4 mm beyond the edge of the chassis plate beside the motor.
* Standard 138 x 47 mm, flat or on edge, and the speedrun battery tray (57 x 153.8 mm): do not fit. The slanted edges of the chassis plate at both ends limit the length on the outer parts (full width from y = 85.9 to 204.6 mm only).

## Front splitter
Front splitter of the dual motor setup (owner, 2026-12-15): carbon 3.0 mm, so that it matches the chassis plate, in the shape of the splitter of the repository [prototyping.rc.leanbuild](https://github.com/kleinnconrad/prototyping.rc.leanbuild): straight sides and a straight front edge, the outer front corners cut off at an angle. Holes, rear edge and mounting plate as on the [speedrun front splitter](https://github.com/kleinnconrad/prototyping.rc.speedrun/tree/main/cad/speedrun_parts/front_splitter). Generated by `generate_front_splitter_dual_motor.py` with the script of the speedrun front splitter (`scripts/cad/generate_front_splitter.py`, copy, unchanged) and the parameters `front_splitter/front_splitter_dual_motor_parameters.json`. `generate_dual_motor.py` builds the same parts into the assembly instead of the speedrun front splitter.

| Part | Model | Source |
|:---|:---|:---|
| Splitter plate | Carbon 3.0 mm in the plane of the chassis plate: bottom faces flush at z = -1.0, top faces at z = 2.0. Outline: straight side at x = ±102.68 mm and straight front edge at y = 407.65 mm (width and length of the speedrun front splitter), outer front corners cut off 40 mm across and 38 mm along the car (the proportions of the leanbuild splitter), corner radius 3.0 mm; neck beside the front end of the chassis plate with the notch and straight rear edge at y = 330 mm in front of the front tyres, as on the speedrun splitter. Countersinks on the bottom face. 45.69 cm³, 73.1 g. | Owner (thickness, shape), leanbuild splitter (shape), speedrun front splitter (rear edge, holes) |
| Mounting plate | Carbon 3.0 mm on the top faces of the chassis plate and of the splitter plate (z = 2.0 to 5.0); both plates can be cut from one carbon plate. Holes M1 to M3 on H34, H35 and H36, joints J1 to J5, body posts P1 and P2. 8.91 cm³, 14.3 g. | Speedrun front splitter |
| Screws | Countersunk screws M3x10 from below with hex nuts M3 on the mounting plate (speedrun front splitter: M3x8); the screws of the body posts end in the posts | Derived (2 plates of 3.0 mm and the nut) |
| Body posts | Stock parts on the mounting plate, 1.0 mm higher than on the speedrun front splitter | Speedrun front splitter |

* Check of `generate_front_splitter_dual_motor.py`: no overlap of the plates, the screws and the body posts with each other, with the chassis plate and with the 30 parts of the assembly at End A; the bottom and top faces of the splitter plate and of the chassis plate are flush; the edge of the body lies 9.9 mm inside the outline on the centre line, 5.5 mm at the rear end of the sides and 9.9 to 22.8 mm around the front corners.
* DXF files for the order: in the frame of each plate (lower left corner of the outline at 0, 0), as for the speedrun front splitter.

## Centre shaft support
![Dual motor mount, motors and centre shaft supports, view from the middle of the car](../../renders/5_dual_motor.png)

The centre driveshaft needs bearings on its span: without them, its first bending critical speed (25,300 rpm) lies in the range of the shaft speed at 130 km/h (26,600 rpm); the [speedrun centre shaft support](https://github.com/kleinnconrad/prototyping.rc.speedrun/blob/main/cad/docs/shaft_support.md) solved this at mid-span (verified in the car). With the QuicRun combos and 45T on 64T the shaft turns at 31,200 rpm at 152.5 km/h (theoretical top speed at 11.1 V) and at 35,420 rpm at 173.1 km/h (12.6 V, no load), above or near the critical speed of a single bearing behind the motors (earlier layout, see below). The setup therefore has 2 identical supports (layout B, owner, 2026-12-16; study in [second bearing of the centre driveshaft](#second-bearing-of-the-centre-driveshaft)), 47 mm apart:
* Support 1 directly behind the motors (between the motors and the ESCs), bearing at y = 120.0 mm (0.25 of the span from the rear pin), holes H46 and H47, part y = 108.0 to 132.0 mm.
* Support 2 between the ESCs and the servo mount, 4.5 mm toward End A beyond mid-span (the ESC takes 39.8 mm along the car), bearing at y = 167.0 mm (0.53; mid-span y = 162.47 mm), holes H48 and H49, part y = 155.0 to 179.0 mm.
* The supports are fixed through new holes of the chassis plate (owner, 2026-12-15), with the bearing in the middle between the holes as on the speedrun support. Generated by `generate_shaft_support_dual_motor.py` with the script of the speedrun support (`scripts/cad/generate_shaft_support.py`, copy, unchanged) and the parameters `shaft_support/shaft_support_dual_motor_parameters.json` (list "supports"); `generate_dual_motor.py` builds the same parts into the assembly instead of the speedrun support.

| Item | Model | Source |
|:---|:---|:---|
| Fixing | 2 countersunk screws M3x10 from below per support through the new holes of the chassis plate: H46 (-4.5, 112.0) and H47 (-4.5, 128.0) for support 1, H48 (-4.5, 159.0) and H49 (-4.5, 175.0) for support 2, 8.0 mm in front of and behind the bearing, into blind holes 2.5 x 8.5 mm (7.0 mm of thread with the plate of 3.0 mm). The blind holes lie below the trough of the bearing path: 1.39 mm of material between the end of the hole and the trough. | Owner (holes at the support), derived |
| Bearing | 6700ZZ, 10 x 15 x 4 mm, at y = 120.0 mm (support 1) and y = 167.0 mm (support 2), on the shaft axis (z = 19.20 mm); in an O-ring 15 x 1 mm in the bore 15.2 mm of the upright | Speedrun support, derived (position) |
| Upright | 6.0 mm long, 22.0 mm wide, round top (radius 11.0 mm), top 30.2 mm above z = 0; wall of the ring 3.40 mm outside the bore. Symmetric: both side faces run straight down to the chassis plate, so the ring stands on its full width (owner, 2026-12-16; the speedrun support has a step on the left side below the ring for the battery tray of the speedrun car). The upright of support 1 (y = 117.0 to 123.0 mm) stands beside the 1 mm chamfer of the motor ends (motor end y = 117.48 mm) | Speedrun support, derived (symmetric) |
| Bar | On the chassis plate below the shaft, x = -8.5 to 4.0 mm, 12.0 mm high (top face 2.2 mm below the shaft; below the shaft the trough, 4.6 mm from the shaft), 24.0 mm long (4.0 mm beyond the holes); a trough in its top face on both sides of the upright keeps the path of the bearing free and runs out through the ends of the bar | Speedrun support, derived (length) |
| Split sleeve | 10 x 6 x 12 mm in 2 halves between the shaft and the bearing, with 2 O-rings 7 x 1.5 mm; 2 sleeves = 4 halves | Speedrun support |
| Material | MJF 3D print in nylon PA12 (as the speedrun support; the support in the speedrun car is an FDM print in PETG), 4.5 g (4.48 cm³) each, 2 identical parts | Speedrun support |

Results of `generate_shaft_support_dual_motor.py`:

| Check | Result |
|:---|:---|
| Interference of the supports, the bearings and the sleeves with the 199 parts of the assembly and the 34 bodies of the electronics layout | 0 mm³ |
| Support 1 to motors | 0.57 mm |
| Support 1 to ESCs | 0.50 / 0.52 mm |
| Support 2 to ESCs | 0.50 / 0.72 mm |
| Support 2 to the fixed post of the servo mount | 0.65 mm |
| Support 1 and 2 to top brace | 4.40 mm |
| Bar to centre driveshaft | 4.60 mm |
| Support 1 to cup joint End B | 23.93 mm |
| Support 2 to cup joint End A | 61.74 mm |
| Material between the blind holes (H46 to H49) and the trough | 1.39 mm |
| Ring wall, thread | 3.40 mm, 7.0 mm |
| Critical speed at 85 N/mm at least 1.2 times the shaft speed at 152.5 km/h | Passed (1.30 times) |

Critical speed of the centre driveshaft with 2 bearings (beam model of the speedrun script extended to 2 springs, 336 elements with the bearings on nodes: shaft 6.0 mm on 2 joints 168.0 mm apart; estimate). Shaft speed at 152.5 km/h (11.1 V, QuicRun 4000KV, 45T on 64T): 31,200 rpm (the check uses 31,204 rpm); at 173.1 km/h (12.6 V, no load) 35,420 rpm. Bearings at y = 120.0 and 167.0 mm.

| Stiffness of each support | Critical speed | Ratio to the shaft speed at 152.5 km/h |
|:---|---:|---:|
| 50 N/mm | 34,003 rpm (approx. 166 km/h) | 1.09 |
| 85 N/mm (support in series with the O-ring, estimate of the speedrun repository) | 40,635 rpm (approx. 199 km/h) | 1.30 |
| 100 N/mm | 43,141 rpm (approx. 211 km/h) | 1.38 |
| 300 N/mm | 67,207 rpm (approx. 328 km/h) | 2.15 |
| 1000 N/mm | 104,537 rpm (approx. 511 km/h) | 3.35 |

* At 85 N/mm the ratio to the shaft speed at 173.1 km/h is 1.15; at 50 N/mm the ratios are 1.09 (152.5 km/h) and 0.96 (173.1 km/h). With support 1 alone the critical speed is 32,150 rpm (85 N/mm) and 29,138 rpm (50 N/mm).
* The support check fails if the critical speed at 85 N/mm is below 1.2 times the shaft speed at 152.5 km/h.
* The result is sensitive to the estimated stiffness of the bearing seat (O-ring in series): at 50 N/mm the shaft reaches the critical speed with fully charged packs (0.96 times at 173.1 km/h). A stiffer seat is the main lever; a thinner or harder O-ring raises the stiffness but lowers the damping. Not tested; test in the car as for the speedrun support.
* The supports no longer limit the motor axis.

Earlier layout (one support behind the motors at y = 125.90 mm, 0.28 of the span, with the motors 3660; single bearing, critical speed of the beam model, estimate):

| Stiffness of the support | Bearing between the motors | Ratio to the shaft speed at 130 km/h | Speedrun support at mid-span |
|:---|---:|---:|---:|
| None | 25,321 rpm | 0.95 | 25,321 rpm |
| 50 N/mm | 29,924 rpm | 1.12 | 32,063 rpm |
| 85 N/mm | 33,526 rpm | 1.26 | 37,412 rpm |
| 100 N/mm | 34,876 rpm | 1.31 | 39,463 rpm |
| 300 N/mm | 46,558 rpm | 1.75 | 59,744 rpm |
| Rigid | 65,687 rpm | 2.47 | 101,285 rpm |

* With a single bearing at 0.28 of the span the first bending mode has 77 % of its deflection at mid-span, so the spring of the support acts on this mode with approx. 0.6 of its stiffness (0.77²). The single bearing reached its critical speed of 33,500 rpm at approx. 164 km/h (speedrun support: 37,400 rpm at approx. 183 km/h).
* The support with the O-ring is a soft spring (85 N/mm) in the range of the bending stiffness of the shaft itself (aluminium rod 6.0 mm: 44 N/mm at mid-span, 68 N/mm at 0.28 of the span). Only with a stiff support does the position decide: rigid, a single bearing at 0.28 becomes a node of the mode and the critical speed is 35 % lower than at mid-span.

## Second bearing of the centre driveshaft
Study (owner, 2026-12-16: explore a second bearing further toward the front); layout B is built in the CAD model, see [centre shaft support](#centre-shaft-support). Script: `scripts/dual_motor/study_second_shaft_bearing.py`.

In the study, with the Castle combos (1406 4600KV) and 45T on 68T (specs in [`specs`](../../specs)) the theoretical top speed is approx. 165 km/h at 11.1 V. The centre driveshaft then turns at approx. 33,800 rpm, at its critical speed with the single support of the earlier layout (approx. 33,500 rpm, estimate with 85 N/mm).

Space in front of the ESCs (earlier layout): a test body with the size of the upright (22 x 6 mm around the shaft axis, from the chassis plate to 11.0 mm above the axis, 0.5 mm clearance) is moved along the shaft from y = 165 to 241 mm and checked against the parts of the assembly and the electronics layout.

| Bearing position y | Blocked by |
|:---|:---|
| 165.0 to 172.5 mm | ESCs, servo mount (fixed post and top plate) |
| 173.0 to 210.0 mm | Fixed post of the servo mount (inner face 2.5 mm from the shaft), top plate of the servo mount, servo |
| 210.5 to 234.0 mm | Servo link (rod ends, turnbuckle), ball stud of the steering bridge, steering bridge (0.6 mm above the shaft) |
| 234.5 to 237.0 mm | Free (0.93 of the span, directly behind the front cup joint) |
| From 237.5 mm | Cup joint End A |

A bearing 10 x 15 mm (bore 10 mm to pass over the pins of the shaft) does not fit beside the servo mount, the servo or below the steering bridge. In the only free position, directly behind the front cup joint, it raises the critical speed by 1 %.

Layout B: the Castle 1406 is 10.5 mm shorter than the 3660 and the Mamba X takes 35.2 mm along the car instead of 39.8 mm. The first bearing moves behind the motors, the ESCs move toward End B, and the second bearing stands at mid-span between the ESCs and the servo mount (study values with the Castle combos). Check with simple bodies (motors 36 x 49.5 mm at x = ±30.05 mm, Mamba X 54.4 x 35.2 x 30.0 mm crosswise at y = 123.0 to 158.2 mm and x = ±9.0 to ±63.4 mm, 2 uprights with bars as the earlier support) against the parts of the assembly: no overlap.

| Clearance (layout B, simple bodies) | Value |
|:---|---:|
| ESC to battery tray | 0.70 mm |
| Upright behind the motors to motor | 1.85 mm |
| Upright at mid-span to ESC | 1.27 mm |
| Bar at mid-span to the fixed post of the servo mount | 1.53 mm |
| Uprights to top brace | 4.40 mm |
| Motor to ESC (motor wires and sensor cable) | 8.0 mm |

First bending critical speed of the centre driveshaft (beam model of the speedrun script, extended to 2 springs, 336 elements with the bearings on nodes; estimate):

| Bearings (y, fraction of the span) | 85 N/mm | 150 N/mm | 300 N/mm |
|:---|---:|---:|---:|
| 1 bearing, 125.9 mm (0.28), earlier support | 33,370 rpm | 38,489 rpm | 46,147 rpm |
| 1 bearing, 162.5 mm (0.50), speedrun support | 37,412 rpm | 45,565 rpm | 59,744 rpm |
| A: 125.9 mm (0.28) and 237.2 mm (0.94) | 33,783 rpm | 39,299 rpm | 48,015 rpm |
| B: 119.5 mm (0.24) and 162.5 mm (0.50) | 40,536 rpm | 50,223 rpm | 66,183 rpm |

* Layout B gives approx. 40,500 rpm at the estimated stiffness: 1.20 times the shaft speed at 165 km/h (11.1 V), 1.06 times the shaft speed at 187 km/h (12.6 V without load). Built layout with the QuicRun combos: see the next bullet.
* Layout B is built (owner, 2026-12-16): CAD model with the QuicRun motors and ESCs and 2 supports as 2 identical parts, new holes H46 to H49 in the chassis plate. The values above are the study with the Castle combos. The built layout uses the QuicRun combos (selected for the costs): the ESC takes 39.8 mm along the car instead of 35.2 mm, so support 2 stands at y = 167.0 mm (4.5 mm toward End A) and the critical speed is 40,635 rpm at 85 N/mm (see [centre shaft support](#centre-shaft-support)). Open: routing of the motor wires (simple bodies only), check of the real pinions RRP1345 and the real motor screw pattern, test in the car.

## Electronics layout
![Dual motor setup with the electronics layout: ESCs behind the motors, batteries on edge in the trays on the outer parts, receiver on the servo plate](../../renders/7_electronics.png)

![Wiring of the dual motor setup: 2 batteries, 2 ESCs, 2 motors, Y junction, receiver and servo](../../docs/dual_motor_electronics.png)

One battery and one ESC per motor; both ESCs get the same throttle signal. The ESCs, the batteries and the wires are simple bodies for the layout; they are not in the assembly file. `generate_dual_motor_electronics.py` checks them and draws the wiring diagram; the render shows them in the car.

| Part | Model | Source |
|:---|:---|:---|
| ESC (2 pieces) | Hobbywing QuicRun WP 10BL120 G2, 52.8 x 39.8 x 38.2 mm with the fan shroud, 119 g (manufacturer data; fan shroud 36 x 36 x 8.2 mm, assumed within the height). Crosswise behind each motor: x = ±9.0 to ±61.8 mm, y = 123.5 to 163.3 mm. Support 1 stands between the motors and the ESCs, support 2 between the ESCs and the servo mount. | Manufacturer (size) |
| Battery (2 pieces) | Shorty 3S (owner), up to 96 x 47 x 25 mm, on edge in the trays on the outer parts, outside the ESC: x = ±67.6 to ±92.6 mm, y = 105.8 to 201.8 mm (see [battery trays](#battery-trays)) | Owner, manufacturer (size) |
| Battery leads | Each battery feeds the ESC on its side: leads from the end of the battery (End B side) behind the XT60 connector pair beside the motor (y = 92.6 to 116.6 mm, x = ±52.5 to ±60.5 mm) and into it, from there to the face of the ESC | Simple bodies |
| Motor wires | A, B, C from the face of the ESC over the gap of 6.0 mm to the top of the motor near its end; the motors are sensorless, there are no sensor cables | Simple bodies |
| Receiver | Konect RG4CHWP (4 channels), size 36 x 24 x 14 mm assumed, on the top plate of the servo mount; plugs of channel 1 and 2 on its inner face | Spec (model), assumed (size) |
| Signal cables | Signal cables of both ESCs joined in a Y junction on the top brace, Y cable to channel 2 (throttle); servo cable to channel 1 (steering) | Simple bodies |

* Interference check: 0 mm³; the new parts do not overlap with the parts of the assembly and with each other (each wire touches only the parts at its ends).
* Clearances: ESC to support 1 0.50 / 0.52 mm, ESC to support 2 0.50 / 0.72 mm, ESC to servo mount top plate 7.35 mm, ESC to motor 6.02 mm, ESC to top brace 3.25 mm, ESC to battery tray 2.30 mm, battery to ESC 5.80 mm, battery tray to floating post of the servo mount 1.70 mm, XT60 to motor 5.68 mm, Y junction to top brace 0.20 mm.
* BEC: both ESCs have a BEC output. At the Y junction the red wire (BEC +) of one ESC is removed, so that the 2 BEC outputs do not work in parallel.
* Not modelled: body (190 mm wide), switches of the ESCs, antenna.

## Open points
* Gearing: 45T (RRP1345) on the plastic spur gear 64T (KIM300) with 2 QuicRun combos (3652SL G2 4000KV), in the CAD model. To be checked before the order: bore and hole pattern of the Kimbrough gear against the spur gear mount of the T410R (the NBA360 has the standard 1:10 touring car 4-hole mount). The speedrun car changed to steel after damage of plastic gears: with 2 motors check the teeth after each session, keep a spare. Fallback: steel spur gear 68T NBA360 (143.5 km/h at 11.1 V). The Castle combo as alternative needs the steel spur gear 68T, because with 64T its shaft speed would reach the critical speed. No 48dp pinion above 47T with 1/8 inch bore found (largest RRP1347, 47T); a pinion 52T on 64T would give 176 km/h at 11.1 V and reach the critical speed at 12.6 V.
* Centre shaft supports: 2 bearings give approx. 40,635 rpm at 85 N/mm, 1.30 times the shaft speed at 152.5 km/h (1.09 times at 50 N/mm); estimate, sensitive to the stiffness, not printed and not tested (see [centre shaft support](#centre-shaft-support)). Open: routing of the motor wires, check of the real pinions RRP1345 and the real motor screw pattern.
* Chassis plate 3.0 mm: its bottom face lies 1.0 mm lower than the one of the speedrun plate, so the ground clearance is 1.0 mm less at the same ride height. The screws from below through the plate are 1.0 mm longer than on the speedrun chassis (battery trays M3x8, front splitter M3x10, other parts: length of the speedrun screw plus 1.0 mm). The centre shaft supports are fixed with M3x10 (7.0 mm of thread).
* Battery trays: not printed and not tested. The slots of the straps are narrower than on the speedrun tray (3.0 mm instead of 4.5 mm). Thicker packs (3S shorty approx. 37 mm) and standard packs (138 mm) do not fit (see [battery trays](#battery-trays)). The check of the front tyre neglects the caster of the kingpin and the droop.
* Electronics layout: the gap of 5.5 mm between the motor and the ESC has to hold the motor wires and their connectors.
* The motor axes are fixed by the spur gear (x = ±24.60 to 33.85 mm). The left motor window can therefore not be moved clear of the holes H11, H12, H14 and H15.
* Electronics: 2 ESCs (or one ESC for 2 motors) with the same throttle signal; synchronisation of 2 sensorless motors on one spur gear; the start from standstill is less smooth than with sensored motors (to be tested). No data logging: check the temperature by hand after each run.
* Load: at full power of both motors, the torque on the spur gear, the rear pinion shaft and the drive line doubles (not evaluated).
* The motors, the pinions (face width, hub) and the gaps are simple bodies or assumptions.

## Technical drawings
Technical drawings for the order (A3, first angle projection; the STEP file is the master geometry, dimensions that are not shown are taken from the model). The views are projected from the STEP files, the hole tables are read from them. The readme of each folder shows the sheets.

| Part | Material, order | Drawing |
|:---|:---|:---|
| Whole car (assembly) | Views and main dimensions, scale 1:2 | [assembly](assembly/readme.md) |
| Chassis plate | Carbon 3.0 mm, 2D milling (DXF) | [chassis_plate](chassis_plate/readme.md) |
| Dual motor mount | EN AW-7075-T6, CNC | [motor_mount](motor_mount/readme.md) |
| Centre shaft support (2 identical pieces) | Nylon PA12, MJF 3D print | [shaft_support](shaft_support/readme.md) |
| Battery tray (left as drawn, right mirrored) | Nylon PA12, MJF 3D print | [battery_tray](battery_tray/readme.md) |
| Front splitter plate and mounting plate | Carbon 3.0 mm, 2D milling (DXF) | [front_splitter](front_splitter/readme.md) |

The cap of the motor mount is unchanged: drawing in [`cad/generic_parts/motor_mount`](https://github.com/kleinnconrad/prototyping.rc.speedrun/blob/main/cad/generic_parts/motor_mount/readme.md) of the speedrun repository.

## Folders and files
| Folder | Files |
|:---|:---|
| `chassis_plate` | `chassis_plate_dual_motor.step`, `.stl`, `.dxf` (2D milling) and `_geometry.json` (outline, cutouts, holes, thickness, countersinks), in the coordinates of the chassis plate (z = -1.0 to 2.0); technical drawing `chassis_plate_dual_motor_technical_drawing.pdf` with the sheets as PNG |
| `motor_mount` | `dual_motor_mount.step`, `.stl` in the part coordinates of the motor mount (x = 0 pinion axis, y = 0 middle of the plate of the mount, z = 0 bottom face of the mount); technical drawing `dual_motor_mount_technical_drawing.pdf` with the sheets as PNG |
| `battery_tray` | `battery_tray_dual_motor_left.step`, `.stl` and `battery_tray_dual_motor_right.step`, `.stl` in the coordinates of the chassis plate (position in the car); parameters `battery_tray_dual_motor_parameters.json` with their sources (left tray; the right tray is mirrored) |
| `front_splitter` | `front_splitter_dual_motor_plate.step`, `.stl`, `.dxf`, `_geometry.json` and `front_splitter_dual_motor_mounting_plate.step`, `.stl`, `.dxf`, `_geometry.json` (STEP, STL and geometry data in the position in the car, DXF for the order); parameters `front_splitter_dual_motor_parameters.json` with their sources |
| `assembly` | `dual_motor_assembly.step`: assembly of the speedrun chassis with the chassis plate, the dual motor mount instead of the motor mount, the spur gear 64T, the 2 motors, motor shafts and pinions and the front splitter of the dual motor setup (STEP AP214, one solid per part, 205 parts; the battery trays are not in the assembly file) |
| `shaft_support` | `shaft_support_dual_motor_1.step`, `.stl` and `shaft_support_dual_motor_2.step`, `.stl` (2 identical supports, 43 mm apart) in the coordinates of the chassis plate and `shaft_support_dual_motor_sleeve_half.step`, `.stl` (one half of the split sleeve, axis along y from y = 0); parameters `shaft_support_dual_motor_parameters.json` (list "supports") with their sources; technical drawing `shaft_support_dual_motor_technical_drawing.pdf` with the sheets as PNG |

Each folder contains a `readme.md` that shows its technical drawing (generated with the drawings).

Pictures that are not CAD models, in `docs` in the root directory of the repository: `dual_motor_drawing.png` (dual motor mount from the motor side, chassis plate with the closed holes and the new holes, check results) and `dual_motor_electronics.png` (wiring diagram of the electronics layout).

Scripts (`scripts/dual_motor`): `generate_dual_motor.py` (dual motor mount, chassis plate, assembly, drawing picture), `generate_battery_trays_dual_motor.py`, `generate_front_splitter_dual_motor.py`, `generate_shaft_support_dual_motor.py`, `generate_dual_motor_electronics.py` (checks of the electronics layout, wiring diagram), `render_dual_motor.py` (renders in `renders`), `paths.py` (folders and file names).

## Regenerating the files
The scripts read the parameters of the drive line, the geometry data of the speedrun chassis plate with the longer motor window and the assembly `cad/assembly/speedrun_chassis_T410R.step`. These are copies from the speedrun repository, where `scripts/cad/generate_speedrun_assembly.py` generates the assembly (see [generating the files](../../readme.md#generating-the-files)). Run the scripts from the root directory of the repository:

```bash
python scripts/dual_motor/generate_dual_motor.py
python scripts/dual_motor/generate_battery_trays_dual_motor.py
python scripts/dual_motor/generate_front_splitter_dual_motor.py
python scripts/dual_motor/generate_shaft_support_dual_motor.py
python scripts/dual_motor/generate_dual_motor_electronics.py
python scripts/cad/generate_technical_drawings.py
python scripts/dual_motor/generate_assembly_drawing_dual_motor.py
uv run --with bpy python scripts/dual_motor/render_dual_motor.py
```

* All scripts write below `cad/dual_motor`; the option `--root <folder>` sets another root folder with the same part folders (the tkit targets build into `out/dual_motor`). `generate_dual_motor.py` writes the drawing picture and `generate_dual_motor_electronics.py` the wiring diagram to `docs` (option `--docs <folder>`; tkit: `out/docs`). The parameter files are always read from `cad/dual_motor`.
* `generate_dual_motor.py --no-picture` skips the drawing picture; `--no-check` of the scripts of the battery trays, the front splitter and the centre shaft support skips their checks.
* `render_dual_motor.py`: options `--views`, `--size`, `--samples`, `--reuse` (STL files of the last run in `out/render_dual_motor/stl`).
* Run time: approx. 30 s for the dual motor mount, the chassis plate and the assembly, 1 min for the battery trays (with the tyre check), 15 s for the front splitter, the centre shaft support and the electronics layout, 20 s for the technical drawings of the parts, 2 min for the assembly drawing, approx. 15 min for the renders. Requires the packages cadquery and matplotlib, for the renders bpy.
