# Electronics layout

Part of the [CAD documentation](../readme.md).

## Table of contents
* [Layout of the electronics](#layout-of-the-electronics)
* [Checks of the electronics layout](#checks-of-the-electronics-layout)
* [Open points of the electronics](#open-points-of-the-electronics)

## Layout of the electronics
![Dual motor setup with the electronics layout: ESCs behind the motors, batteries on edge in the trays on the outer parts, receiver on the servo plate](../../../renders/7_electronics.png)

![Wiring of the dual motor setup: 2 batteries, 2 ESCs, 2 motors, Y junction, receiver and servo](../../../docs/dual_motor_electronics.png)

One battery and one ESC per motor; both ESCs get the same throttle signal. The ESCs, the batteries and the wires are simple bodies for the layout; they are not in the assembly file. `generate_dual_motor_electronics.py` checks them and draws the wiring diagram; the render shows them in the car.

| Part | Model | Source |
|:---|:---|:---|
| ESC (2 pieces) | Hobbywing QuicRun WP 10BL120 G2, 52.8 x 39.8 x 38.2 mm with the fan shroud, 119 g (manufacturer data; fan shroud 36 x 36 x 8.2 mm, assumed within the height). Crosswise behind each motor: x = ±9.0 to ±61.8 mm, y = 123.5 to 163.3 mm. Support 1 stands between the motors and the ESCs, support 2 between the ESCs and the servo mount. | Manufacturer (size) |
| Battery (2 pieces) | Shorty 3S Ruddog RP-0409 (owner; 3000 mAh, 50C, XT60, 96 x 46.5 x 25 mm, 219 g, spec in [`specs/electronics/battery`](../../../specs/electronics/battery/spec_battery.yaml)), modelled with the largest size of the tray, 96 x 47 x 25 mm, on edge in the trays on the outer parts, outside the ESC: x = ±67.6 to ±92.6 mm, y = 105.8 to 201.8 mm (see [battery trays](battery_tray.md)) | Owner, manufacturer (size) |
| Battery leads | Each battery feeds the ESC on its side: leads from the end of the battery (End B side) behind the XT60 connector pair beside the motor (y = 92.6 to 116.6 mm, x = ±52.5 to ±60.5 mm) and into it, from there to the face of the ESC | Simple bodies |
| Motor wires | A, B, C from the face of the ESC over the gap of 6.0 mm to the top of the motor near its end; the motors are sensorless, there are no sensor cables | Simple bodies |
| Receiver | Konect RG4CHWP (4 channels), size 36 x 24 x 14 mm assumed, on the top plate of the servo mount; plugs of channel 1 and 2 on its inner face | Spec (model), assumed (size) |
| Signal cables | Signal cables of both ESCs joined in a Y junction on the top brace, Y cable to channel 2 (throttle); servo cable to channel 1 (steering) | Simple bodies |

* BEC: both ESCs have a BEC output. At the Y junction the red wire (BEC +) of one ESC is removed, so that the 2 BEC outputs do not work in parallel.
* Not modelled: body (190 mm wide), switches of the ESCs, antenna.

## Checks of the electronics layout
* Interference check: 0 mm³; the new parts do not overlap with the parts of the assembly and with each other (each wire touches only the parts at its ends).
* Clearances: ESC to support 1 0.50 / 0.52 mm, ESC to support 2 0.50 / 0.72 mm, ESC to servo mount top plate 7.35 mm, ESC to motor 6.02 mm, ESC to top brace 3.25 mm, ESC to battery tray 2.30 mm, battery to ESC 5.80 mm, battery tray to floating post of the servo mount 1.70 mm, XT60 to motor 5.68 mm, Y junction to top brace 0.20 mm.

## Open points of the electronics
* Electronics layout: the gap of 5.5 mm between the motor and the ESC has to hold the motor wires and their connectors.
* Electronics: 2 ESCs (or one ESC for 2 motors) with the same throttle signal; synchronisation of 2 sensorless motors on one spur gear; the start from standstill is less smooth than with sensored motors (to be tested). No data logging: check the temperature by hand after each run.
