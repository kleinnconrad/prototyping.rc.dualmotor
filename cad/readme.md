# CAD files

## Table of contents
* [Overview](#overview)
* [Directories](#directories)

## Overview
* **Parts:** only `dual_motor` holds parts of this repository: the parts of the dual motor setup, their technical drawings and the assembly of the whole car. Description of the parts: [dual motor setup](dual_motor/readme.md).
* **Base files:** `assembly`, `generic_parts` and `speedrun_parts` hold no parts to manufacture. They hold copies of files of the repository [prototyping.rc.speedrun](https://github.com/kleinnconrad/prototyping.rc.speedrun) (source commits: [generating the files](../readme.md#generating-the-files)). The scripts read them to build the parts, the assembly, the checks, the drawings and the renders of the dual motor setup. They are not changed in this repository and not updated automatically.
* **Parts of the speedrun chassis:** the parts themselves (STEP, STL, drawings) are in the speedrun repository.

## Directories

| Directory | Content | Used for |
|:---|:---|:---|
| `dual_motor` | Parts of the dual motor setup (one folder per part), assembly `dual_motor_assembly.step` with the assembly drawing, documentation in `docs` in the root directory | Parts for the order, assembly, renders |
| `assembly` | `speedrun_chassis_T410R.step`: assembly of the speedrun chassis (copy) | Base of the dual motor assembly; interference checks of all new parts |
| `speedrun_parts/chassis` | Geometry data of the speedrun chassis plate (wide) with the longer motor window (copy) | Outline and holes of the dual motor chassis plate |
| `speedrun_parts/chassis/top_brace_speedrun` | Geometry data of the speedrun top brace (copy) | Outline and holes of the dual motor top brace |
| `speedrun_parts/bulkhead` | Parameter files of the lower and the upper bulkhead (copies) | Position of the drive line (shaft axis, pinion axis) |
| `generic_parts/driveshaft` | Parameter file of the drive line (copy) | Dual motor mount, spur gear, pinions, centre driveshaft, critical speed |
| `generic_parts` | Parameter file of the running gear (copy) | Wheels and running gear in the assembly drawing |
