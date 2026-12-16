# Dual motor setup

Parts of the dual motor setup on the speedrun chassis (wide): a dual motor mount for 2 motors on the spur gear, a carbon chassis plate (3.0 mm) with a second motor window on the left side, 2 battery trays for shorty packs on edge on the outer parts of the chassis plate, a front splitter from carbon 3.0 mm and a centre shaft support between the motors. Every part has its own folder. The parts of the speedrun chassis in the assembly `cad/assembly/speedrun_chassis_T410R.step` are not changed. Renders: [renders](../../renders).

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

![Dual motor mount from the motor side and the chassis plate with 2 motor windows](assembly/dual_motor_drawing.png)

Coordinates as for the speedrun chassis plate (x across the car, + right side; y along the car, End B at y = 0; z = 0 bottom face of the speedrun chassis plate, 2.0 mm). The chassis plate of the dual motor setup (3.0 mm) lies at z = -1.0 to 2.0: its top face is the top face of the speedrun plate, on which all other parts stand.

| Part | Model | Source |
|:---|:---|:---|
| Dual motor mount | The verified motor mount (see [centre driveshaft and drive line](https://github.com/kleinnconrad/prototyping.rc.speedrun/blob/main/cad/docs/drive_line.md) in the speedrun repository) with the tall part mirrored to the left side instead of the hook beside the bearing seat. Aluminium 7075 (owner). Plate 6.0 mm, y = 59.48 to 65.48 mm, 99.0 mm wide (single mount 59.1 mm), 33.0 mm above the chassis plate. Long holes of the motor shaft and of the motor screws on both sides, as on the verified mount: the upper and the lower long hole of the motor screws cover the same range of the motor axis (owner, 2026-12-15), centres of the end radii x = ±19.05 to ±28.30 mm above and ±30.15 to ±39.40 mm below the motor axis. Bearing seat, cap and the 2 screws M3x18 of the cap unchanged. | Verified motor mount, mirrored |
| Fixing of the mount | 3 screws M3 from below: H09, H10 and the new hole H37 at x = -45.33 mm, y = 62.48 mm (H09 mirrored) | Derived |
| Motors | 2 x 3660 (simple bodies: can 36 x 60 mm, shaft 5 mm), face on the mount, motor axes at x = ±31.90 mm, z = 19.20 mm (height of the pinion axis); selected for the car: Castle 1406 4600KV (36 x 49.5 mm, shaft 3.17 mm), not yet in the CAD model | Speedrun `spec_brushless_combo.yaml` (3660), [`specs`](../../specs) (Castle) |
| Spur gear and pinions | Selected (owner, 2026-12-16): 2 pinions 45T on the steel spur gear 68T with 2 Castle combos (Mamba X, 1406 4600KV), see [`specs`](../../specs); not yet in the CAD model. Assumed for the present layout: pinions 48T 48DP, 6.0 mm face width, centred on the spur gear 72T; ratio 1.50, the same as 45T on 68T (over 130 km/h, `spec_gearing.yaml`); centre distance 31.75 mm plus 0.15 mm backlash; teeth with the simplified profile of the spur gear | Assumption |
| Usable range of the motor axis | 24.60 to 33.85 mm per side (spur gear plus pinion 93 to 127 teeth), as the verified mount; with the centre shaft support from 29.50 mm (at least 112 teeth, see [centre shaft support](#centre-shaft-support)) | Verified motor mount, derived |
| Direction of rotation | Both pinions mesh with the same spur gear on opposite sides and both motors face End A: both motors turn in the same direction | Derived |
| Chassis plate | Carbon plate 3.0 mm (owner), 2D milling (DXF file). Outline and holes of the speedrun chassis plate (wide) with the longer motor window, plus the right motor window mirrored to the left side: x = -40.06 to -16.59 mm, y = 65.63 to 128.90 mm, corner radius 3.0 mm; new hole H37; new holes H38 to H45 of the 2 battery trays on the outer parts (see [battery trays](#battery-trays)); new holes H46 and H47 of the centre shaft support (see [centre shaft support](#centre-shaft-support)). Countersinks 6.2 mm on the bottom face. | Owner (material, thickness, holes of the support), mirrored, derived (holes of the trays) |
| Closed holes | H12 and H15 lie in the new window. H11 and H14 keep walls of 0.94 mm and 0.85 mm, and their countersinks (6.2 mm on the bottom face) open into the window. These 4 holes are closed in the chassis plate of the dual motor setup. H13, H16 and H20 are not used in the dual motor setup (owner, 2026-12-15) and are closed as well. | Derived, owner (H13, H16, H20) |
| Top brace | Speedrun top brace (linked, not copied); it fits the Carten stock bulkheads (owner) | Speedrun repository |

## Checks
Results of `generate_dual_motor.py`:

| Check | Result |
|:---|:---|
| Interference of the 16 new and changed parts (chassis plate, dual motor mount, 2 motors, 2 motor shafts, 2 pinions, front splitter with screws and body posts, centre shaft support with bearing and sleeve) with the 186 other parts of the assembly | 0 mm³ |
| Motor to chassis plate | 0.04 mm (between the face of the mount and the start of the window, the same as with the single mount) |
| Motor to top brace | 4.85 mm |
| Motor to cup joint End B | 9.05 mm |
| Between the motors | 27.8 mm |
| Pinion to spur gear | 0.02 mm (simplified teeth with 0.15 mm backlash on the centre distance) |
| Pinion to bulkheads End B | 5.60 mm |
| Pinion to dual motor mount | 0.55 mm |
| Dual motor mount to top brace | 1.08 mm |
| Mass of the dual motor mount | 34.1 g in 7075 (single mount 18.2 g) |
| Mass of the chassis plate | 186 g in carbon 3.0 mm (speedrun plate with one motor window, 6082 2.0 mm: 217 g) |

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
| Tray to motor | 15.20 mm |
| Tray to ESC (electronics layout) | 1.80 mm (ears at the straps) |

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
![Dual motor mount, motors and centre shaft support between the motors, view from the middle of the car](../../renders/5_dual_motor.png)

The centre driveshaft needs a bearing on its span: without it, its first bending critical speed (25,300 rpm) lies in the range of the shaft speed at 130 km/h (26,600 rpm); the [speedrun centre shaft support](https://github.com/kleinnconrad/prototyping.rc.speedrun/blob/main/cad/docs/shaft_support.md) solved this at mid-span (verified in the car). In the dual motor setup the ESCs lie crosswise behind the motors and leave only 19 mm across the car at mid-span; the upright with the bearing in its O-ring needs 22 mm. In front of the ESCs the fixed post of the servo mount and the servo take the space beside the shaft. The new support therefore stands between the 2 motors (27.8 mm apart), with the upright directly behind the ESCs. It is fixed through 2 new holes of the chassis plate at its position (owner, 2026-12-15), with the bearing in the middle between the holes as on the speedrun support. Generated by `generate_shaft_support_dual_motor.py` with the script of the speedrun support (`scripts/cad/generate_shaft_support.py`, copy, unchanged) and the parameters `shaft_support/shaft_support_dual_motor_parameters.json`; `generate_dual_motor.py` builds the same parts into the assembly instead of the speedrun support.

| Item | Model | Source |
|:---|:---|:---|
| Fixing | 2 countersunk screws M3x10 from below through the new holes H46 (-4.5, 117.9) and H47 (-4.5, 133.9) of the chassis plate, 8.0 mm in front of and behind the bearing, into blind holes 2.5 x 8.5 mm (7.0 mm of thread with the plate of 3.0 mm). The blind holes lie below the trough of the bearing path: 1.39 mm of material between the end of the hole and the trough. | Owner (holes at the support), derived |
| Bearing | 6700ZZ, 10 x 15 x 4 mm, at y = 125.90 mm (0.28 of the span from the rear pin; mid-span y = 162.47 mm), on the shaft axis (z = 19.20 mm); in an O-ring 15 x 1 mm in the bore 15.2 mm of the upright | Speedrun support, derived (position) |
| Upright | 6.0 mm long, 22.0 mm wide, round top (radius 11.0 mm), top 30.2 mm above z = 0; wall of the ring 3.4 mm outside the bore; it ends 0.5 mm before the ESCs | Speedrun support |
| Bar | On the chassis plate below the shaft, x = -8.5 to 4.0 mm, 12.0 mm high (top face 2.2 mm below the shaft; below the shaft the trough, 4.6 mm from the shaft), 24.0 mm long (4.0 mm beyond the holes, y = 113.9 to 137.9 mm); a trough in its top face on both sides of the upright keeps the path of the bearing free and runs out through the ends of the bar | Speedrun support, derived (length) |
| Split sleeve | 10 x 6 x 12 mm in 2 halves between the shaft and the bearing, with 2 O-rings 7 x 1.5 mm | Speedrun support |
| Material | MJF 3D print in nylon PA12 (as the speedrun support; the support in the speedrun car is an FDM print in PETG), 4.3 g (4.30 cm³) | Speedrun support |

Results of `generate_shaft_support_dual_motor.py`:

| Check | Result |
|:---|:---|
| Interference of the support, the bearing and the sleeve with the parts of the assembly and the bodies of the electronics layout | 0 mm³ |
| Support to motors | 2.90 mm |
| Support to ESCs | 0.62 mm |
| Support to top brace | 4.40 mm |
| Bar to centre driveshaft | 4.60 mm |
| Support to cup joint End B | 29.79 mm |
| Material between the blind holes (H46, H47) and the trough | 1.39 mm |
| Smallest motor axis beside the upright (radius of the motor 18.0 mm, clearance 0.5 mm) | x = ±29.50 mm: spur gear plus pinion at least 112 teeth 48DP |

Critical speed of the centre driveshaft (beam model of the speedrun script: shaft 6.0 mm on 2 joints 168.0 mm apart, spring at the bearing; estimate):

| Stiffness of the support | Bearing between the motors | Ratio to the shaft speed at 130 km/h | Speedrun support at mid-span |
|:---|---:|---:|---:|
| None | 25,321 rpm | 0.95 | 25,321 rpm |
| 50 N/mm | 29,924 rpm | 1.12 | 32,063 rpm |
| 85 N/mm (support in series with the O-ring, estimate of the speedrun repository) | 33,526 rpm | 1.26 | 37,412 rpm |
| 100 N/mm | 34,876 rpm | 1.31 | 39,463 rpm |
| 300 N/mm | 46,558 rpm | 1.75 | 59,744 rpm |
| Rigid | 65,687 rpm | 2.47 | 101,285 rpm |

Effect of the position (estimate, not tested):

* Gain: at the estimated stiffness the bearing between the motors raises the critical speed by 32 % (mid-span: 48 %), approx. two thirds of the gain at mid-span; the critical speed is approx. 10 % lower than with the speedrun support. At 0.28 of the span the first bending mode has 77 % of its deflection at mid-span, so the spring of the support acts on this mode with approx. 0.6 of its stiffness (0.77²).
* Reason for the small loss: the support with the O-ring is a soft spring (85 N/mm) in the range of the bending stiffness of the shaft itself (aluminium rod 6.0 mm: 44 N/mm at mid-span, 68 N/mm at 0.28 of the span). Only with a stiff support does the position decide: rigid, the bearing becomes a node of the mode and the critical speed is 35 % lower than at mid-span.
* Speed range: the shaft speed is set by the speed of the car and the diff ratio, not by the motor gearing (26,600 rpm at 130 km/h). The shaft reaches the critical speed of 33,500 rpm at approx. 164 km/h (speedrun support: 37,400 rpm at approx. 183 km/h). A margin of 20 % below the critical speed holds up to approx. 136 km/h (speedrun support: approx. 152 km/h).
* Assessment: the support is effective for the target of 130 km/h (margin 26 %), with less reserve than the speedrun support. The result depends on the stiffness of the bearing seat, which is an estimate. A stiffer seat is the main lever at this position (300 N/mm: 46,600 rpm, approx. 228 km/h); a thinner or harder O-ring raises the stiffness but lowers the damping. Test in the car as for the speedrun support.
* The upright overlaps the ends of the motors (2.6 mm along the car): the motor axes must stay at least 29.50 mm from the pinion axis.

## Second bearing of the centre driveshaft
Study, not modelled (owner, 2026-12-16: explore a second bearing further toward the front). Script: `scripts/dual_motor/study_second_shaft_bearing.py`.

With the Castle combos (1406 4600KV) and 45T on 68T (specs in [`specs`](../../specs)) the theoretical top speed is approx. 165 km/h at 11.1 V. The centre driveshaft then turns at approx. 33,800 rpm, at its critical speed with the present support (approx. 33,500 rpm, estimate with 85 N/mm).

Space in front of the ESCs (present layout): a test body with the size of the upright (22 x 6 mm around the shaft axis, from the chassis plate to 11.0 mm above the axis, 0.5 mm clearance) is moved along the shaft from y = 165 to 241 mm and checked against the parts of the assembly and the electronics layout.

| Bearing position y | Blocked by |
|:---|:---|
| 165.0 to 172.5 mm | ESCs, servo mount (fixed post and top plate) |
| 173.0 to 210.0 mm | Fixed post of the servo mount (inner face 2.5 mm from the shaft), top plate of the servo mount, servo |
| 210.5 to 234.0 mm | Servo link (rod ends, turnbuckle), ball stud of the steering bridge, steering bridge (0.6 mm above the shaft) |
| 234.5 to 237.0 mm | Free (0.93 of the span, directly behind the front cup joint) |
| From 237.5 mm | Cup joint End A |

A bearing 10 x 15 mm (bore 10 mm to pass over the pins of the shaft) does not fit beside the servo mount, the servo or below the steering bridge. In the only free position, directly behind the front cup joint, it raises the critical speed by 1 %.

Layout B: the Castle 1406 is 10.5 mm shorter than the 3660 and the Mamba X takes 35.2 mm along the car instead of 39.8 mm. The first bearing moves behind the motors, the ESCs move toward End B, and the second bearing stands at mid-span between the ESCs and the servo mount. Check with simple bodies (motors 36 x 49.5 mm at x = ±30.05 mm, Mamba X 54.4 x 35.2 x 30.0 mm crosswise at y = 123.0 to 158.2 mm and x = ±9.0 to ±63.4 mm, 2 uprights with bars as the present support) against the parts of the assembly: no overlap.

| Clearance (layout B, simple bodies) | Value |
|:---|---:|
| ESC to battery tray | 0.70 mm |
| Upright behind the motors to motor | 1.85 mm |
| Upright at mid-span to ESC | 1.27 mm |
| Bar at mid-span to the fixed post of the servo mount | 1.53 mm |
| Uprights to top brace | 4.40 mm |
| Motor to ESC (motor wires and sensor cable) | 8.0 mm |

First bending critical speed of the centre driveshaft (beam model of the speedrun script, extended to 2 springs; estimate):

| Bearings (y, fraction of the span) | 85 N/mm | 150 N/mm | 300 N/mm |
|:---|---:|---:|---:|
| 1 bearing, 125.9 mm (0.28), present support | 33,526 rpm | 38,744 rpm | 46,558 rpm |
| 1 bearing, 162.5 mm (0.50), speedrun support | 37,412 rpm | 45,565 rpm | 59,744 rpm |
| A: 125.9 mm (0.28) and 237.2 mm (0.94) | 33,849 rpm | 39,381 rpm | 48,047 rpm |
| B: 119.5 mm (0.24) and 162.5 mm (0.50) | 40,638 rpm | 50,369 rpm | 66,366 rpm |

* Layout B gives approx. 40,600 rpm at the estimated stiffness: 1.20 times the shaft speed at 165 km/h (11.1 V), 1.06 times the shaft speed at 187 km/h (12.6 V without load).
* Open for layout B: CAD model with the Castle motors, the Mamba X and the 2 supports (one part with 2 uprights or 2 parts), new holes in the chassis plate (H46 and H47 lie under the present support), routing of the motor wires and the sensor cables, check of the 45T pinions (gear mesh, bulkhead), test in the car.

## Electronics layout
![Dual motor setup with the electronics layout: ESCs behind the motors, batteries on edge in the trays on the outer parts, receiver on the servo plate](../../renders/7_electronics.png)

![Wiring of the dual motor setup: 2 batteries, 2 ESCs, 2 motors, Y junction, receiver and servo](electronics/dual_motor_electronics.png)

One battery and one ESC per motor; both ESCs get the same throttle signal. The ESCs, the batteries and the wires are simple bodies for the layout; they are not in the assembly file. `generate_dual_motor_electronics.py` checks them and draws the wiring diagram; the render shows them in the car.

| Part | Model | Source |
|:---|:---|:---|
| ESC (2 pieces) | Hobbywing QuicRun WP 10BL120 G2, 52.8 x 39.8 x 38.2 mm, with the fan on the top. Crosswise behind each motor (as on the car): x = ±9.5 to ±62.3 mm, y = 129.4 to 169.2 mm. Between the end of the motor and the servo mount there are 43 mm along the car, so the ESC does not fit lengthwise on the right side. | Manufacturer (size) |
| Battery (2 pieces) | Shorty 2S or 3S, up to 96 x 47 x 25 mm, on edge in the trays on the outer parts, outside the ESC: x = ±67.6 to ±92.6 mm, y = 105.8 to 201.8 mm (see [battery trays](#battery-trays)) | Owner, manufacturer (size) |
| Battery leads | Each battery feeds the ESC on its side: leads from the end of the battery (End B side) behind the XT60 connector pair beside the motor and into it, from there to the face of the ESC | Simple bodies |
| Motor wires | A, B, C from the face of the ESC over the gap of 3.9 mm to the top of the motor near its end | Simple bodies |
| Receiver | Konect RG4CHWP (4 channels), size 36 x 24 x 14 mm assumed, on the top plate of the servo mount; plugs of channel 1 and 2 on its inner face | Spec (model), assumed (size) |
| Signal cables | Signal cables of both ESCs joined in a Y junction on the top brace, Y cable to channel 2 (throttle); servo cable to channel 1 (steering) | Simple bodies |

* Interference check: the new parts do not overlap with the parts of the assembly and with each other (each wire touches only the parts at its ends).
* Clearances: ESC to centre shaft support 0.62 mm, ESC to servo mount 1.45 mm, ESC to motor shaft 0.92 mm, ESC to top brace 3.57 mm, ESC to battery tray 1.80 mm, battery to ESC 5.30 mm, battery tray to servo mount 1.70 mm, XT60 to motor 2.79 mm.
* BEC: both ESCs have a BEC output. At the Y junction the red wire (BEC +) of one ESC is removed, so that the 2 BEC outputs do not work in parallel.
* Not modelled: body (190 mm wide), switches of the ESCs, antenna.

## Open points
* Gearing: selected 45T on 68T with 2 Castle combos (1406 4600KV, Mamba X); the CAD model still uses 2 motors 3660 with 48T on 72T. No hardened steel 45T pinion with 1/8 inch bore found: aluminium pinions as wear parts on the steel spur gear.
* Centre shaft support: the bearing between the motors gives a critical speed approx. 10 % lower than the speedrun support at mid-span; margin of 20 % up to approx. 136 km/h (see [centre shaft support](#centre-shaft-support)); not printed and not tested. With the Castle combos and 45T on 68T (approx. 165 km/h at 11.1 V) a second bearing is required: see [second bearing of the centre driveshaft](#second-bearing-of-the-centre-driveshaft).
* Chassis plate 3.0 mm: its bottom face lies 1.0 mm lower than the one of the speedrun plate, so the ground clearance is 1.0 mm less at the same ride height. The screws from below through the plate are 1.0 mm longer than on the speedrun chassis (battery trays M3x8, front splitter M3x10, other parts: length of the speedrun screw plus 1.0 mm). The centre shaft support is fixed with M3x10 (7.0 mm of thread).
* Battery trays: not printed and not tested. The slots of the straps are narrower than on the speedrun tray (3.0 mm instead of 4.5 mm). Thicker packs (3S shorty approx. 37 mm) and standard packs (138 mm) do not fit (see [battery trays](#battery-trays)). The check of the front tyre neglects the caster of the kingpin and the droop.
* Electronics layout: the gap of 3.9 mm between the motor and the ESC leaves little room for the motor wires and their connectors.
* The motor axes are fixed by the spur gear (x = ±24.60 to 33.85 mm). The left motor window can therefore not be moved clear of the holes H11, H12, H14 and H15.
* Electronics: 2 ESCs (or one ESC for 2 motors) with the same throttle signal; synchronisation of 2 sensorless motors on one spur gear.
* Load: at full power of both motors, the torque on the spur gear, the rear pinion shaft and the drive line doubles (not evaluated).
* The motors, the pinions (face width, hub) and the gaps are simple bodies or assumptions.

## Technical drawings
Technical drawings of the dual motor mount, the chassis plate and the centre shaft support for the order (A3, first angle projection; the STEP file is the master geometry, dimensions that are not shown are taken from the model). The views are projected from the STEP files, the hole table is read from them. The cap of the mount is unchanged: drawing in [`cad/generic_parts/motor_mount`](https://github.com/kleinnconrad/prototyping.rc.speedrun/blob/main/cad/generic_parts/motor_mount/readme.md) of the speedrun repository.

**Dual motor mount**, EN AW-7075-T6, scale 2:1. Sheet 1: views, main dimensions, callouts of the U-notch and the long holes, labels of the holes. Sheet 2: hole table (threads M3 from below for H09, H10 and H37, threads M3 from above for the screws of the cap) and notes.

![Dual motor mount, technical drawing, sheet 1](motor_mount/dual_motor_mount_technical_drawing_sheet_1.png)

![Dual motor mount, technical drawing, sheet 2](motor_mount/dual_motor_mount_technical_drawing_sheet_2.png)

**Chassis plate for the dual motor setup**, carbon plate 3.0 mm, scale 1:1 (DXF file for the 2D milling: `chassis_plate/chassis_plate_dual_motor.dxf`). Sheet 1: view from above with the 2 motor windows and the hole names (H11, H12, H13, H14, H15, H16 and H20 closed, H37, the holes H38 to H45 of the battery trays and the holes H46 and H47 of the centre shaft support new). Sheet 2: hole table with the countersinks and notes.

![Chassis plate for the dual motor setup, technical drawing, sheet 1](chassis_plate/chassis_plate_dual_motor_technical_drawing_sheet_1.png)

![Chassis plate for the dual motor setup, technical drawing, sheet 2](chassis_plate/chassis_plate_dual_motor_technical_drawing_sheet_2.png)

**Centre shaft support for the dual motor setup**, nylon PA12 (MJF 3D print), scale 2:1 (drawing frame: origin on the top face of the chassis plate, on the bearing axis along the car, x along the car). Sheet 1: views, main dimensions (H46 to H47, hole to the bearing axis, height of the bearing axis), labels of the holes. Sheet 2: section B-B through the bearing axis (bore, groove of the O-ring, chamfers) and section C-C through the blind hole H47 (with the trough above the hole). Sheet 3: hole table and notes. The STL file is for the 3D print.

![Centre shaft support for the dual motor setup, technical drawing, sheet 1](shaft_support/shaft_support_dual_motor_technical_drawing_sheet_1.png)

![Centre shaft support for the dual motor setup, technical drawing, sheet 2](shaft_support/shaft_support_dual_motor_technical_drawing_sheet_2.png)

![Centre shaft support for the dual motor setup, technical drawing, sheet 3](shaft_support/shaft_support_dual_motor_technical_drawing_sheet_3.png)

**Battery trays**: no technical drawing; the STL files are for the 3D print, the STEP files are the master geometry. **Front splitter**: no technical drawing; the DXF files are for the order (2D milling).

## Folders and files
| Folder | Files |
|:---|:---|
| `chassis_plate` | `chassis_plate_dual_motor.step`, `.stl`, `.dxf` (2D milling) and `_geometry.json` (outline, cutouts, holes, thickness, countersinks), in the coordinates of the chassis plate (z = -1.0 to 2.0); technical drawing `chassis_plate_dual_motor_technical_drawing.pdf` with the sheets as PNG |
| `motor_mount` | `dual_motor_mount.step`, `.stl` in the part coordinates of the motor mount (x = 0 pinion axis, y = 0 middle of the plate of the mount, z = 0 bottom face of the mount); technical drawing `dual_motor_mount_technical_drawing.pdf` with the sheets as PNG |
| `battery_tray` | `battery_tray_dual_motor_left.step`, `.stl` and `battery_tray_dual_motor_right.step`, `.stl` in the coordinates of the chassis plate (position in the car); parameters `battery_tray_dual_motor_parameters.json` with their sources (left tray; the right tray is mirrored) |
| `front_splitter` | `front_splitter_dual_motor_plate.step`, `.stl`, `.dxf`, `_geometry.json` and `front_splitter_dual_motor_mounting_plate.step`, `.stl`, `.dxf`, `_geometry.json` (STEP, STL and geometry data in the position in the car, DXF for the order); parameters `front_splitter_dual_motor_parameters.json` with their sources |
| `assembly` | `dual_motor_assembly.step`: assembly of the speedrun chassis with the chassis plate, the dual motor mount instead of the motor mount, the 2 motors, motor shafts and pinions and the front splitter of the dual motor setup (STEP AP214, one solid per part, 202 parts; the battery trays are not in the assembly file); `dual_motor_drawing.png`: dual motor mount from the motor side, chassis plate with the closed holes and the new holes, check results |
| `shaft_support` | `shaft_support_dual_motor.step`, `.stl` in the coordinates of the chassis plate and `shaft_support_dual_motor_sleeve_half.step`, `.stl` (one half of the split sleeve, axis along y from y = 0); parameters `shaft_support_dual_motor_parameters.json` with their sources; technical drawing `shaft_support_dual_motor_technical_drawing.pdf` with the sheets as PNG |
| `electronics` | `dual_motor_electronics.png`: wiring diagram of the electronics layout and notes |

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
uv run --with bpy python scripts/dual_motor/render_dual_motor.py
```

* All scripts write below `cad/dual_motor`; the option `--root <folder>` sets another root folder with the same part folders (the tkit targets build into `out/dual_motor`). The parameter files are always read from `cad/dual_motor`.
* `generate_dual_motor.py --no-picture` skips the drawing picture; `--no-check` of the scripts of the battery trays, the front splitter and the centre shaft support skips their checks.
* `render_dual_motor.py`: options `--views`, `--size`, `--samples`, `--reuse` (STL files of the last run in `out/render_dual_motor/stl`).
* Run time: approx. 30 s for the dual motor mount, the chassis plate and the assembly, 1 min for the battery trays (with the tyre check), 15 s for the front splitter, the centre shaft support and the electronics layout, 15 s for the technical drawings, approx. 15 min for the renders. Requires the packages cadquery and matplotlib, for the renders bpy.
