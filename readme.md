# Dual motor variant of the Carten T410R

This repository holds the dual motor variant of the 1:10 onroad RC car Carten T410R with the speedrun chassis of the repository [prototyping.rc.speedrun](https://github.com/kleinnconrad/prototyping.rc.speedrun): 2 motors on the spur gear, a dual motor mount and a chassis plate with a second motor window. The starting point is the dual motor study of the speedrun repository.

**Warning:** Always make a test print yourself and check it on your car before you order the manufacturing of a part.

![Dual motor study: complete build, top view of End B, spur gear with 2 pinions, view from below](cad/studies/dual_motor/dual_motor_study_assembly.png)

## Table of contents
* [Status](#status)
* [Parts list](#parts-list)
* [Repository structure](#repository-structure)
* [Origin of the files](#origin-of-the-files)
* [Setup](#setup)
* [Generating the files](#generating-the-files)
* [Working with Claude Code (tkit)](#working-with-claude-code-tkit)

## Status
* State of the study: dual motor mount, chassis plate with 2 motor windows, assembly with 2 motors 3660 and 2 pinions 48T, checks, electronics layout and technical drawings of the 2 parts. Design, check results and open points: [dual motor study](cad/studies/dual_motor/readme.md).
* The study files are unchanged copies of the speedrun repository. The base assembly of the speedrun chassis in this repository is newer than the one the study was made with (see [origin of the files](#origin-of-the-files)). A run of the generators with the new base assembly gives:
  * Dual motor mount and chassis plate (study): the same geometry as the copied files.
  * Assembly of the study: 202 parts, now with the centre shaft support. No interference of the new and changed parts, the same clearances and masses as in the study readme.
  * Electronics layout: the 2 ESCs overlap with the centre shaft support (right ESC 186.5 mm³, left ESC 79.2 mm³). The centre shaft support is not in the assembly the study was made with. Changed clearances: ESC right to servo mount top plate 1.45 mm, battery right to floating post of the servo mount 2.60 mm.
* The copied files are not updated. After a change of the speedrun chassis, the changed base files are copied again.

## Parts list
Parts of the dual motor variant. The parts of the speedrun repository are linked, not copied: their files, drawings and status are kept in the speedrun repository only.

| Part | Source | Files | Status |
|:---|:---|:---|:---|
| Dual motor chassis plate | Own part, this repository | [`cad/studies/dual_motor`](cad/studies/dual_motor/readme.md) | Study |
| Dual motor mount | Own part, this repository | [`cad/studies/dual_motor`](cad/studies/dual_motor/readme.md) | Study |
| Centre shaft support | Own part, this repository (new design for the dual motor setup) | Not designed yet. Reference: [speedrun centre shaft support](https://github.com/kleinnconrad/prototyping.rc.speedrun/tree/main/cad/speedrun_parts/shaft_support) ([description](https://github.com/kleinnconrad/prototyping.rc.speedrun/blob/main/cad/docs/shaft_support.md)) | Open |
| Top brace | Speedrun repository | [Speedrun top brace](https://github.com/kleinnconrad/prototyping.rc.speedrun/tree/main/cad/speedrun_parts/chassis/top_brace_speedrun) ([description](https://github.com/kleinnconrad/prototyping.rc.speedrun/blob/main/cad/docs/top_brace.md)) | Verified in the speedrun car |
| Battery tray | Speedrun repository | [Speedrun battery tray](https://github.com/kleinnconrad/prototyping.rc.speedrun/tree/main/cad/speedrun_parts/battery_tray) ([description](https://github.com/kleinnconrad/prototyping.rc.speedrun/blob/main/cad/docs/battery_tray.md)) | Verified in the speedrun car, see the open points below |
| Front splitter (splitter plate and mounting plate) | Speedrun repository | [Speedrun front splitter](https://github.com/kleinnconrad/prototyping.rc.speedrun/tree/main/cad/speedrun_parts/front_splitter) ([description](https://github.com/kleinnconrad/prototyping.rc.speedrun/blob/main/cad/docs/front_splitter.md)) | Verified, not tested in the car |
| All other parts | Carten stock or hop-up parts | - | Purchased |

Open points of the parts list:
* Battery tray: the speedrun battery tray lies on the left side of the car (x = -58.0 to -12.0 mm, y = 76.2 to 214.2 mm) and is fixed through H11, H12, H22 and H23. In the dual motor setup the left motor takes this place: overlap of the left motor with the tray 4.0 cm³, with the battery 46.1 cm³, with the straps 0.4 cm³ (check with the assembly of the speedrun chassis and the assembly of the study). H11 and H12 are closed in the dual motor chassis plate. A new position of the battery is needed; the electronics layout of the study uses 2 batteries 3S shorty instead.
* Top brace: according to its [description](https://github.com/kleinnconrad/prototyping.rc.speedrun/blob/main/cad/docs/top_brace.md), the speedrun top brace fits only the bulkheads of the speedrun repository (its ends lie on the flat contact faces of these upper bulkheads). With Carten stock bulkheads the fit is open.
* Centre shaft support: the speedrun centre shaft support (on H16 and H20) overlaps with the 2 ESCs of the electronics layout of the study (see [status](#status)).
* Assembly for the checks: the base assembly in this repository is the assembly of the speedrun chassis. It contains the own parts of the speedrun repository (bulkheads, shock towers, drive line, pivot blocks, wishbones, running gear), not the Carten stock parts. The checks of the study refer to these parts.

## Repository structure
| Path | Content |
|:---|:---|
| `cad/studies/dual_motor/` | Dual motor study: parts (STEP, STL), geometry data of the chassis plate, assembly, pictures, technical drawings, generators and [readme](cad/studies/dual_motor/readme.md) |
| `cad/assembly/speedrun_chassis_T410R.step` | Assembly of the speedrun chassis (base of the study) |
| `cad/generic_parts/driveshaft/driveshaft_parameters.json` | Parameters of the drive line (motor mount, spur gear, pinion) |
| `cad/speedrun_parts/bulkhead/` | Parameters of the lower and the upper bulkhead |
| `cad/speedrun_parts/chassis/chassis_plate_speedrun_wide_motor10/` | Geometry data of the speedrun chassis plate (wide) with the longer motor window |
| `scripts/cad/` | Scripts of the speedrun chassis that the generators of the study import (parts, helpers, technical drawings) |
| `.claude/` | Configuration of Claude Code and of the token toolkit (tkit) |
| `pyproject.toml`, `uv.lock` | Python environment (uv) |

## Origin of the files
* Source: [prototyping.rc.speedrun](https://github.com/kleinnconrad/prototyping.rc.speedrun), commit `d739045` (2026-12-15).
* The study folder `cad/studies/dual_motor/` was made with the speedrun assembly of commit `61401f7` (2026-12-04). The base assembly `cad/assembly/speedrun_chassis_T410R.step` is the version of commit `a3f44cc` (2026-12-13).
* Unchanged copies: the parts, pictures and drawings of the study, the base files in `cad/` and the scripts in `scripts/cad/`, except:
  * `scripts/cad/generate_technical_drawings.py`: reduced to the 2 parts of the study (dual motor mount, chassis plate). The drawing functions are unchanged.
  * `cad/studies/dual_motor/generate_dual_motor_electronics.py`: options `--assembly` and `--out` added (defaults as before).
* The scripts in `scripts/cad/` are used as libraries by the generators of the study. Their own outputs (the parts of the speedrun chassis) are in the speedrun repository, not in this repository.
* `CLAUDE.md`, `pyproject.toml` and `uv.lock` are taken over from the speedrun repository (project name and description changed).

## Setup
Python 3.12 or 3.13 and [uv](https://docs.astral.sh/uv/). From the root directory of the repository:

```bash
uv sync
```

## Generating the files
From the root directory of the repository, in this order:

```bash
uv run python cad/studies/dual_motor/generate_dual_motor_study.py
uv run python cad/studies/dual_motor/generate_dual_motor_electronics.py
uv run python scripts/cad/generate_technical_drawings.py
```

* Run time: approx. 1.5 min per generator of the study, 15 s for the technical drawings.
* Options and details: [regenerating the files](cad/studies/dual_motor/readme.md#regenerating-the-files).
* With tkit the same steps run as targets: `tkit run dual-motor-study dual-motor-electronics` builds into `out/` and checks the result, `tkit publish` copies the files whose geometry changed into `cad/studies/dual_motor/`, then `tkit run dual-motor-drawings`.
* The targets fail if a new or changed part overlaps with a part of the assembly. `dual-motor-electronics` therefore fails until the ESCs are moved clear of the centre shaft support (see [status](#status)).
* `bulkhead-lower` and `bulkhead-upper` run the functional check of the bulkheads (`CLAUDE.md`, CAD rules). Their outputs stay in `out/bulkhead/`.

## Working with Claude Code (tkit)
The repository uses the token toolkit [utilities.toolkit.token](https://github.com/kleinnconrad/utilities.toolkit.token) (tkit 1.6.0, profile `cad`), the same setup as the speedrun repository.

* `.claude/tkit.toml`: targets of the builds and checks, inputs and publish mappings.
* `.claude/settings.json`: hooks, permission rules and status line of tkit.
* `.claude/agents/`, `.claude/skills/`: subagents and skills of the toolkit.
* Update to a newer version of the toolkit: `token-toolkit update .` (see the README of the toolkit).
