# Assembly and checks of the dual motor setup

Part of the [CAD documentation](../cad/dual_motor/readme.md).

## Table of contents
* [Assembly file](#assembly-file)
* [Checks of the assembly](#checks-of-the-assembly)
* [Open points of the assembly](#open-points-of-the-assembly)

## Assembly file
* **File:** `dual_motor_assembly.step` in [`assembly`](../cad/dual_motor/assembly/readme.md): assembly of the speedrun chassis with the chassis plate, the dual motor mount instead of the motor mount, the spur gear 64T, the 2 motors, motor shafts and pinions, the front splitter, the [rear splitter](rear_splitter.md) (splitter plate, mounting plate and screws) and the 2 centre shaft supports of the dual motor setup, the [top brace](top_brace.md) of the dual motor setup instead of the speedrun top brace and the [fan holder](fan_holder.md) (plate, 2 fans with their screws and nuts, screws and nuts of the mount) (STEP AP214, one solid per part, 216 parts; the battery trays are not in the assembly file).
* **Base:** the assembly `cad/assembly/speedrun_chassis_T410R.step` of the speedrun chassis (copy from the speedrun repository); its parts are not changed.
* **Top brace:** own part "top brace (dual motor)", carbon 3.0 mm (bottom face z = 34.6 mm, top face z = 37.6 mm), derived from the speedrun top brace, which fits the Carten stock bulkheads (owner); details: [top brace](top_brace.md).
* **Assembly drawing:** views and main dimensions, scale 1:2: [assembly](../cad/dual_motor/assembly/readme.md).

## Checks of the assembly
Results of `generate_dual_motor.py`:

| Check | Result |
|:---|:---|
| Interference of the 32 new and changed parts (chassis plate, dual motor mount, 2 motors, 2 motor shafts, 2 pinions, spur gear 64T, front splitter with screws and body posts, rear splitter with its mounting plate and screws, 2 centre shaft supports with bearings and sleeves, top brace, fan holder plate, 2 fans with screws and nuts, screws and nuts of the mount) with all 216 parts of the assembly | largest overlap 0 mm³ |
| Motor to chassis plate | 0.04 mm (between the face of the mount and the start of the window, the same as with the single mount) |
| Motor to top brace | 3.33 mm |
| Motor to fan holder plate | 2.80 mm |
| Motor to cup joint End B | 6.67 mm |
| Between the motors | 23.04 mm |
| Pinion to spur gear | 0.02 mm (simplified teeth with 0.15 mm backlash on the centre distance) |
| Pinion to bulkheads End B | 4.37 mm |
| Pinion to dual motor mount | 0.55 mm |
| Dual motor mount to top brace | 1.08 mm |
| Mass of the dual motor mount | 28.1 g in 6082 with the cooling fins, 32.8 g without them (in 7075: 29.2 g; single mount 18.2 g in 7075) |
| Mass of the chassis plate | 199 g (124.16 cm³) in carbon 3.0 mm (speedrun plate with one motor window, 6082 2.0 mm: 217 g) |
| Chassis plate to the tyres (plan view, front tyres turned ±45 degrees) | 5.14 mm (required 5.0 mm; see [outline between the axles](chassis_plate.md#outline-between-the-axles)) |
| Changed edges of the chassis plate to the parts that move with the wheels (plan view) | 5.14 mm (required 5.0 mm) |

Checks of the other parts: [battery trays](battery_tray.md#checks-of-the-battery-trays), [front splitter](front_splitter.md#checks-of-the-front-splitter), [rear splitter](rear_splitter.md#checks-of-the-rear-splitter), [top brace](top_brace.md#checks-of-the-top-brace), [fan holder](fan_holder.md#checks-of-the-fan-holder), [centre shaft support](shaft_support.md#checks-of-the-centre-shaft-support), [electronics layout](electronics.md#checks-of-the-electronics-layout).

## Open points of the assembly
* The checks use the assembly of the speedrun chassis, with its own bulkheads, wishbones and running gear instead of the Carten stock parts.
