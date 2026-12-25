"""Folders and files of the dual motor setup: one subfolder per part in cad/dual_motor.

The scripts write their files below a root folder: cad/dual_motor (default) or another folder with the same
subfolders (the tkit targets build into out/dual_motor and publish into cad/dual_motor). The parameter files are
inputs: they are always read from cad/dual_motor. Pictures that are not CAD models (drawing picture of the mount and the
plate, wiring diagram, schematic of the Y harness, setup drawing) are written to the folder docs in the root directory
of the repository (tkit: out/docs, published into docs), which also holds the documents of the parts: it is the only
docs folder of the repository.
"""
import os

ROOT = "cad/dual_motor"
PLATE = "chassis_plate/chassis_plate_dual_motor"                 # + .step, .stl, .dxf, _geometry.json
MOUNT = "motor_mount/dual_motor_mount"                            # + .step, .stl
MOUNT_NO_FINS = "motor_mount/dual_motor_mount_without_fins"       # + .step, .stl: variant without the cooling fins
TRAY = "battery_tray/battery_tray_dual_motor"                     # + _left / _right .step, .stl
SPLITTER = "front_splitter/front_splitter_dual_motor"             # + _plate / _mounting_plate .step, .stl, .dxf
REAR_SPLITTER = "rear_splitter/rear_splitter_dual_motor"         # + _plate / _mounting_plate .step, .stl, .dxf
SUPPORT = "shaft_support/shaft_support_dual_motor"               # + _1, _2 (supports), _sleeve_half: .step, .stl
SPEED_PINION = "speed_pinion/speed_pinion_dual_motor"           # + .step, .stl, .dxf (tooth profile)
TOP_BRACE = "top_brace/top_brace_dual_motor"                     # + .step, .stl, .dxf, _geometry.json
FAN_HOLDER = "fan_holder/fan_holder_dual_motor"                  # + .step, .stl, .dxf, _geometry.json
ASSEMBLY = "assembly/dual_motor_assembly.step"
SETUP_VIEWS = "assembly/dual_motor_assembly_setup_views.json"    # views of the car for the setup drawing
DOCS = "docs"                                                     # documents, and pictures that are not CAD models
DRAWING = "dual_motor_drawing.png"                                # mount and plate with the check results, in DOCS
ELECTRONICS = "dual_motor_electronics.png"                        # wiring diagram, in DOCS
Y_HARNESS = "dual_motor_y_harness.svg"                            # schematic of the Y harness, in DOCS
SETUP_DRAWING = "dual_motor_setup_drawing.svg"                    # drawing of the latest setup sheet, in DOCS
TRAY_PARAMS = os.path.join(ROOT, "battery_tray", "battery_tray_dual_motor_parameters.json")
SPLITTER_PARAMS = os.path.join(ROOT, "front_splitter", "front_splitter_dual_motor_parameters.json")
REAR_SPLITTER_PARAMS = os.path.join(ROOT, "rear_splitter", "rear_splitter_dual_motor_parameters.json")
SUPPORT_PARAMS = os.path.join(ROOT, "shaft_support", "shaft_support_dual_motor_parameters.json")
SPEED_PINION_PARAMS = os.path.join(ROOT, "speed_pinion", "speed_pinion_dual_motor_parameters.json")
TOP_BRACE_PARAMS = os.path.join(ROOT, "top_brace", "top_brace_dual_motor_parameters.json")
FAN_HOLDER_PARAMS = os.path.join(ROOT, "fan_holder", "fan_holder_dual_motor_parameters.json")


def path(root, rel):
    """File below the root folder (for reading)."""
    return os.path.join(root, rel)


def out(root, rel):
    """File below the root folder (for writing): its folder is created."""
    p = os.path.join(root, rel)
    os.makedirs(os.path.dirname(p), exist_ok=True)
    return p


def plate_geom(root=ROOT):
    return path(root, PLATE + "_geometry.json")


def assembly(root=ROOT):
    return path(root, ASSEMBLY)
