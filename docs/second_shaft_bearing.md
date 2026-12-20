# Second bearing of the centre driveshaft

Part of the [CAD documentation](../cad/dual_motor/readme.md).

## Table of contents
* [Purpose of the study](#purpose-of-the-study)
* [Space in front of the ESCs](#space-in-front-of-the-escs)
* [Layout B](#layout-b)
* [Critical speed of the layouts](#critical-speed-of-the-layouts)

## Purpose of the study
Study (owner, 2026-12-16: explore a second bearing further toward the front); layout B is built in the CAD model, see [centre shaft support](shaft_support.md). Script: `scripts/dual_motor/study_second_shaft_bearing.py`.

In the study, with the Castle combos (1406 4600KV) and 45T on 68T (specs in [`specs`](../specs)) the theoretical top speed is approx. 165 km/h at 11.1 V. The centre driveshaft then turns at approx. 33,800 rpm, at its critical speed with the single support of the earlier layout (approx. 33,500 rpm, estimate with 85 N/mm).

## Space in front of the ESCs
Space in front of the ESCs (earlier layout): a test body with the size of the upright (22 x 6 mm around the shaft axis, from the chassis plate to 11.0 mm above the axis, 0.5 mm clearance) is moved along the shaft from y = 165 to 241 mm and checked against the parts of the assembly and the electronics layout.

| Bearing position y | Blocked by |
|:---|:---|
| 165.0 to 172.5 mm | ESCs, servo mount (fixed post and top plate) |
| 173.0 to 210.0 mm | Fixed post of the servo mount (inner face 2.5 mm from the shaft), top plate of the servo mount, servo |
| 210.5 to 234.0 mm | Servo link (rod ends, turnbuckle), ball stud of the steering bridge, steering bridge (0.6 mm above the shaft) |
| 234.5 to 237.0 mm | Free (0.93 of the span, directly behind the front cup joint) |
| From 237.5 mm | Cup joint End A |

A bearing 10 x 15 mm (bore 10 mm to pass over the pins of the shaft) does not fit beside the servo mount, the servo or below the steering bridge. In the only free position, directly behind the front cup joint, it raises the critical speed by 1 %.

## Layout B
Layout B: the Castle 1406 is 10.5 mm shorter than the 3660 and the Mamba X takes 35.2 mm along the car instead of 39.8 mm. The first bearing moves behind the motors, the ESCs move toward End B, and the second bearing stands at mid-span between the ESCs and the servo mount (study values with the Castle combos). Check with simple bodies (motors 36 x 49.5 mm at x = ±30.05 mm, Mamba X 54.4 x 35.2 x 30.0 mm crosswise at y = 123.0 to 158.2 mm and x = ±9.0 to ±63.4 mm, 2 uprights with bars as the earlier support) against the parts of the assembly: no overlap.

| Clearance (layout B, simple bodies) | Value |
|:---|---:|
| ESC to battery tray | 0.70 mm (3D printed trays, study of 2026-12-16). Carbon trays: 1.70 mm to the tray plate, 1.20 mm to the crosswise strap at the middle of the battery, 3.0 mm thick (derived from the tray geometry, not recomputed) |
| Upright behind the motors to motor | 1.85 mm |
| Upright at mid-span to ESC | 1.27 mm |
| Bar at mid-span to the fixed post of the servo mount | 1.53 mm |
| Uprights to top brace | 4.40 mm |
| Motor to ESC (motor wires and sensor cable) | 8.0 mm |

## Critical speed of the layouts
First bending critical speed of the centre driveshaft (beam model of the speedrun script, extended to 2 springs, 336 elements with the bearings on nodes; estimate):

| Bearings (y, fraction of the span) | 85 N/mm | 150 N/mm | 300 N/mm |
|:---|---:|---:|---:|
| 1 bearing, 125.9 mm (0.28), earlier support | 33,370 rpm | 38,489 rpm | 46,147 rpm |
| 1 bearing, 162.5 mm (0.50), speedrun support | 37,412 rpm | 45,565 rpm | 59,744 rpm |
| A: 125.9 mm (0.28) and 237.2 mm (0.94) | 33,783 rpm | 39,299 rpm | 48,015 rpm |
| B: 119.5 mm (0.24) and 162.5 mm (0.50) | 40,536 rpm | 50,223 rpm | 66,183 rpm |

* Layout B gives approx. 40,500 rpm at the estimated stiffness: 1.20 times the shaft speed at 165 km/h (11.1 V), 1.06 times the shaft speed at 187 km/h (12.6 V without load). Built layout with the QuicRun combos: see the next bullet.
* Layout B is built (owner, 2026-12-16): CAD model with the QuicRun motors and ESCs and 2 supports as 2 identical parts, new holes H46 to H49 in the chassis plate. The values above are the study with the Castle combos. The built layout uses the QuicRun combos (selected for the costs): the ESC takes 39.8 mm along the car instead of 35.2 mm, so support 2 stands at y = 167.0 mm (4.5 mm toward End A) and the critical speed is 40,635 rpm at 85 N/mm (see [centre shaft support](shaft_support.md#critical-speed-of-the-centre-driveshaft)). Open: routing of the motor wires (simple bodies only), check of the real pinions RRP1347 and the real motor screw pattern, test in the car.
