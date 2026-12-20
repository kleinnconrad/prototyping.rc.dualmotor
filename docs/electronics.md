# Electronics layout

Part of the [CAD documentation](../cad/dual_motor/readme.md).

## Table of contents
* [Layout of the electronics](#layout-of-the-electronics)
* [Checks of the electronics layout](#checks-of-the-electronics-layout)
* [Connection and setup of the ESCs](#connection-and-setup-of-the-escs)
* [Open points of the electronics](#open-points-of-the-electronics)

## Layout of the electronics
![Dual motor setup with the electronics layout: ESCs behind the motors, batteries on edge in the trays on the outer parts, receiver on the servo plate](../renders/7_electronics.png)

![Wiring of the dual motor setup: 2 batteries, 2 ESCs, 2 motors, Y junction, receiver and servo](dual_motor_electronics.png)

One battery and one ESC per motor; both ESCs get the same throttle signal. The ESCs, the batteries and the wires are simple bodies for the layout; they are not in the assembly file. `generate_dual_motor_electronics.py` checks them and draws the wiring diagram; the render shows them in the car.

| Part | Model | Source |
|:---|:---|:---|
| ESC (2 pieces) | Hobbywing QuicRun WP 10BL120 G2, 52.8 x 39.8 x 38.2 mm with the fan shroud, 119 g (manufacturer data; fan shroud 36 x 36 x 8.2 mm, assumed within the height). Crosswise behind each motor: x = ±9.0 to ±61.8 mm, y = 123.5 to 163.3 mm. Support 1 stands between the motors and the ESCs, support 2 between the ESCs and the servo mount. | Manufacturer (size) |
| Battery (2 pieces) | Shorty 3S Ruddog RP-0409 (owner; 3000 mAh, 50C, XT60, 96 x 46.5 x 25 mm, 219 g, spec in [`specs/electronics/battery`](../specs/electronics/battery/spec_battery.yaml)), modelled with the largest size of the tray, 96 x 47 x 25 mm, on edge on the tray plates on the outer parts, outside the ESC: x = ±67.6 to ±92.6 mm, y = 105.8 to 201.8 mm, z = 11.0 to 58.0 mm (see [battery trays](battery_tray.md)) | Owner, manufacturer (size) |
| Battery leads | Each battery feeds the ESC on its side: leads from the end of the battery (End B side) behind the XT60 connector pair beside the motor (y = 92.6 to 116.6 mm, x = ±52.5 to ±60.5 mm) and into it, from there to the face of the ESC | Simple bodies |
| Motor wires | A, B, C from the face of the ESC over the gap of 6.0 mm to the top of the motor near its end; the motors are sensorless, there are no sensor cables | Simple bodies |
| Receiver | Konect RG4CHWP (4 channels), size 36 x 24 x 14 mm assumed, on the top plate of the servo mount; plugs of channel 1 and 2 on its inner face | Spec (model), assumed (size) |
| Signal cables | Signal cables of both ESCs joined in a Y junction on the top brace (top face z = 37.6 mm), Y cable to channel 2 (throttle); servo cable to channel 1 (steering) | Simple bodies |

* BEC: both ESCs have a BEC output. At the Y junction the red wire (BEC +) of ESC right is removed, so that the 2 BEC outputs do not work in parallel (see [connection and setup of the ESCs](#connection-and-setup-of-the-escs)).
* Motor fans: the 2 motor fans (30 mm, on the [fan holder](fan_holder.md)) are not part of the electronics layout; their power supply is an open point (see [fan holder](fan_holder.md)).
* Not modelled: body (190 mm wide), switches of the ESCs, antenna.

## Checks of the electronics layout
* Interference check: 0 mm³; the new parts do not overlap with the parts of the assembly and with each other (each wire touches only the parts at its ends).
* Clearances: ESC to support 1 0.50 / 0.52 mm, ESC to support 2 0.50 / 0.72 mm, ESC to servo mount top plate 7.35 mm, ESC to motor 6.02 mm, ESC to top brace 3.25 mm, ESC to battery tray 3.30 mm, straps to ESC 2.80 mm, battery to ESC 5.80 mm, battery tray to floating post of the servo mount 1.70 mm, XT60 to motor 5.15 mm, Y junction to top brace 0.20 mm.
* Current per ESC (estimate, 120 A ESC): at the top speed at 11.1 V approx. 41 to 55 A with the pinions 47T and 56 to 74 A with the speed pinions 52T; wheel load per motor 14.9 %. Battery Ruddog RP-0409: 14 to 18C (pinions 47T), 19 to 25C (speed pinions 52T).

## Connection and setup of the ESCs
Both ESCs get the throttle signal of channel 2 of the receiver through a servo Y cable. The schematic shows the connection of each pin: ESC left supplies the BEC (6.0 V) to the receiver and the servo, the red wire (+) of ESC right is removed. Either ESC can supply the BEC, but only one.

![Y harness: receiver channel 1 to the steering servo, channel 2 through the servo Y cable to the 2 ESCs; red wire of ESC right removed; plug face of a servo plug and the plug of ESC right with the removed contact](dual_motor_y_harness.svg)

* **Y cable:** standard 3-pin JR/Futaba servo plugs, 15 to 30 cm long (estimate, not checked in the CAD model). One plug goes into the receiver, 2 sockets take the signal leads of the ESCs. The names of plug and socket differ between shops (German shops: "1 Stecker auf 2 Buchsen"; Pololu: "female to 2x male"): check that one end fits the receiver and 2 ends take the ESC leads. Approx. EUR 2 to 8 (eBay listings, 2026-12-17), also in packs of 4 to 5.
* **BEC:** the red wire (BEC +) of ESC right is removed: lift the plastic tab of the plug housing, pull out the contact and insulate it with heat shrink; do not cut the wire. Alternative: remove the red contact from socket J2 of the Y cable, so that the ESC stays unchanged. The black wire (ground) and the signal wire stay connected on both ESCs. ESC left powers the receiver and the servo: the receiver connects + and − of all channels.

Setup steps:
1. Program both ESCs with the same settings (program card or set button, see the manual of the ESC), in particular running mode, drag brake, punch and low-voltage cutoff.
2. Calibrate the throttle range with the Y cable connected, so that both ESCs learn the same neutral and end points. Switch both ESCs on for the calibration: ESC right (without the red wire) cannot power the receiver.
3. Check the direction of rotation with the pinions not in mesh with the spur gear: both motors must turn in the direction for forward driving (both in the same direction, see [dual motor mount and drive](motor_mount.md)). If one motor turns the wrong way, swap 2 of its 3 motor wires or change the motor rotation in the settings of its ESC.
4. Switch both ESCs on and off together. With only ESC left on, its motor drags the other motor without power; with only ESC right on, the receiver has no power.
5. First test with the wheels off the ground and low throttle: both motors start at the same time and run without stuttering (sensorless motors, see the open points). Check the temperature of the motors and the ESCs by hand after the first runs.
6. Use 2 packs of the same type and age, charged to the same voltage: each ESC cuts off at the low voltage of its own pack, so a weaker pack gives different power of the motors (see the [battery spec](../specs/electronics/battery/spec_battery.yaml)).

## Open points of the electronics
* Electronics layout: the gap of 5.5 mm between the motor and the ESC has to hold the motor wires and their connectors.
* Battery leads: the lengthwise strap of the battery tray covers 20 of the 25 mm of the end face of the battery with the leads. Where the leads leave the case of the Ruddog RP-0409 is not known. In the electronics layout the leads pass the strap (allowed in its interference check).
* Electronics: 2 ESCs (or one ESC for 2 motors) with the same throttle signal; synchronisation of 2 sensorless motors on one spur gear; the start from standstill is less smooth than with sensored motors (to be tested). No data logging: check the temperature by hand after each run.
