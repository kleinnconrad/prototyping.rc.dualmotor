"""Y harness of the dual motor setup: pin connections of the receiver, the servo Y cable and the 2 ESCs (SVG schematic).

Style of the wiring schematic of the repository embedded.rc.telemetry (schematic/create_schematic.py): dotted sheet,
component boxes with reference designators, one colour per net, orthogonal wires, a dot marks a junction.

Content:
* Receiver A1 (Konect RG4CHWP): channel 1 to the steering servo M1, channel 2 to the plug P1 of the servo Y cable W1.
  The receiver connects + and - of all channels.
* Servo Y cable W1: the 3 wires S, + and - of P1 are spliced to the sockets J1 (ESC left) and J2 (ESC right).
* ESC left U1 supplies the BEC (6.0 V) to the receiver and the servo. At ESC right U2 the red wire (+) is removed
  (contact pulled out of its plug and insulated), so that the 2 BEC outputs do not work in parallel; S and - stay
  connected.
* Details: plug face of a servo plug (JR / Futaba) and the plug of ESC right with the removed contact.

Usage (from the root directory of the repository; standard library only):
    python scripts/dual_motor/generate_y_harness_dual_motor.py [--docs <folder>]

Writes docs/dual_motor_y_harness.svg (or the file in the folder given with --docs).
"""
import argparse
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import paths as PA  # noqa: E402

# ------------------------------------------------------------------ palette (embedded.rc.telemetry)
C_SIG = "#1565c0"     # throttle signal S
C_BEC = "#e65100"     # BEC + (6.0 V) of ESC left
C_GND = "#263238"     # ground -
C_BAT = "#c62828"     # battery + (XT60)
C_MOT = "#78909c"     # motor phases A, B, C

INK = "#263238"       # primary text
MUTED = "#78909c"     # secondary text
BODY_FILL, BODY_STROKE = "#fffbe6", "#8b1a1a"   # component bodies
REF = "#0b5394"       # reference designators
PIN = "#546e7a"       # pin stubs
MONO = "Consolas, 'Courier New', monospace"
MINUS = "\u2212"

S = []


def add(s):
    S.append(s)


def text(x, y, s, size=12, fill=INK, anchor="start", weight=None, style=None, family=None):
    t = f'<text x="{x}" y="{y}" font-size="{size}" fill="{fill}" text-anchor="{anchor}"'
    if weight:
        t += f' font-weight="{weight}"'
    if style:
        t += f' font-style="{style}"'
    if family:
        t += f' font-family="{family}"'
    add(t + f'>{s}</text>')


def wire(points, color, width=2.5, dash=None):
    d = "M " + " L ".join(f"{x} {y}" for x, y in points)
    extra = f' stroke-dasharray="{dash}"' if dash else ""
    add(f'<path d="{d}" fill="none" stroke="{color}" stroke-width="{width}" '
        f'stroke-linejoin="round" stroke-linecap="round"{extra}/>')


def dot(x, y, color):
    add(f'<circle cx="{x}" cy="{y}" r="4" fill="{color}"/>')


def cross(x, y, color, r=7):
    """Removed contact."""
    wire([(x - r, y - r), (x + r, y + r)], color, 2.5)
    wire([(x - r, y + r), (x + r, y - r)], color, 2.5)


def open_end(x, y, color):
    """Pin that is not connected."""
    add(f'<circle cx="{x}" cy="{y}" r="4.5" fill="#ffffff" stroke="{color}" stroke-width="2"/>')


def module(x, y, w, h, ref, title, sub, sub2=None, left=(), right=()):
    """Component box with pin stubs. left/right: list of (label, abs_y)."""
    add(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="3" '
        f'fill="{BODY_FILL}" stroke="{BODY_STROKE}" stroke-width="2"/>')
    text(x, y - 8, ref, 13, REF, weight="bold")
    text(x + w / 2, y + 22, title, 15, INK, anchor="middle", weight="bold")
    if sub:
        text(x + w / 2, y + 38, sub, 11, MUTED, anchor="middle")
    if sub2:
        text(x + w / 2, y + 54, sub2, 11, MUTED, anchor="middle")
    for label, py in left:
        add(f'<line x1="{x - 20}" y1="{py}" x2="{x}" y2="{py}" stroke="{PIN}" stroke-width="2"/>')
        text(x + 8, py + 4, label, 12, INK, family=MONO, weight="bold")
    for label, py in right:
        add(f'<line x1="{x + w}" y1="{py}" x2="{x + w + 20}" y2="{py}" stroke="{PIN}" stroke-width="2"/>')
        text(x + w - 8, py + 4, label, 12, INK, anchor="end", family=MONO, weight="bold")


def connector(x, rows, ref, note):
    """Narrow connector box (plug or socket of the Y cable). rows: list of (label, abs_y, colour)."""
    top, bottom = rows[0][1] - 18, rows[-1][1] + 18
    add(f'<rect x="{x}" y="{top}" width="36" height="{bottom - top}" rx="3" '
        f'fill="{BODY_FILL}" stroke="{BODY_STROKE}" stroke-width="2"/>')
    text(x, top - 8, ref, 13, REF, weight="bold")
    for label, py, col in rows:
        text(x + 18, py + 5, label, 13, col, anchor="middle", family=MONO, weight="bold")
    text(x + 18, bottom + 16, note, 10, MUTED, anchor="middle", style="italic")


def plug_face(x0, y0, removed):
    """Plug body with 3 contacts S, +, - (left to right) and its wires; removed: + contact pulled out."""
    add(f'<rect x="{x0 + 20}" y="{y0}" width="120" height="44" rx="4" '
        f'fill="{BODY_FILL}" stroke="{BODY_STROKE}" stroke-width="2"/>')
    for i, (lbl, col) in enumerate((("S", C_SIG), ("+", C_BEC), (MINUS, C_GND))):
        cx = x0 + 45 + 35 * i
        empty = removed and lbl == "+"
        style = 'stroke="#b0bec5" stroke-dasharray="3 3"' if empty else f'stroke="{PIN}"'
        add(f'<rect x="{cx - 12}" y="{y0 + 10}" width="24" height="24" rx="2" fill="#ffffff" '
            f'{style} stroke-width="1.5"/>')
        if not empty:
            text(cx, y0 + 27, lbl, 13, col, anchor="middle", family=MONO, weight="bold")
            wire([(cx, y0 + 44), (cx, y0 + 95)], col, 3)
            text(cx, y0 + 112, lbl, 12, col, anchor="middle", family=MONO, weight="bold")
    if removed:
        cx = x0 + 80
        wire([(cx, y0 + 95), (cx, y0 + 72), (x0 + 150, y0 + 58)], C_BEC, 3)
        add(f'<rect x="{x0 + 150}" y="{y0 + 52}" width="34" height="12" rx="2" fill="#b0bec5" '
            f'stroke="{PIN}" stroke-width="1.5"/>')
        text(x0 + 167, y0 + 80, "heat shrink", 10, MUTED, anchor="middle", style="italic")
        text(cx, y0 + 112, "+", 12, C_BEC, anchor="middle", family=MONO, weight="bold")


# ------------------------------------------------------------------ sheet
def sheet():
    add('<?xml version="1.0" encoding="UTF-8"?>')
    add('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1500 1060" '
        "font-family=\"'Segoe UI', Arial, sans-serif\">")
    add('<defs><pattern id="dots" width="25" height="25" patternUnits="userSpaceOnUse">'
        '<circle cx="1" cy="1" r="1" fill="#e3e7ea"/></pattern></defs>')
    add('<rect width="100%" height="100%" fill="#ffffff"/>')
    add('<rect width="100%" height="100%" fill="url(#dots)"/>')
    add('<rect x="25" y="25" width="1450" height="1010" fill="none" stroke="#78909c" stroke-width="1.5"/>')

    # --- heading + notes ------------------------------------------------
    text(45, 68, "CARTEN T410R DUAL MOTOR", 22, INK, weight="bold")
    text(45, 92, "Y harness \u00b7 receiver channel 2 to 2 ESCs QuicRun WP 10BL120 G2 \u00b7 one BEC", 13, MUTED)
    text(840, 62, "Both ESCs get the throttle signal of receiver channel 2 through the servo Y cable W1.",
         11.5, "#607d8b")
    text(840, 80, f"Only ESC left supplies the BEC (6.0 V): the red wire (+) of ESC right is removed; S and {MINUS} "
                  "stay connected.", 11.5, "#607d8b")
    text(840, 98, f"The receiver connects + and {MINUS} of all channels: the BEC supplies the receiver and the servo.",
         11.5, "#607d8b")

    # --- rows -----------------------------------------------------------
    yc = 520                                    # + row of the receiver, axis of symmetry of the 2 ESCs
    r_s, r_p, r_m = yc - 36, yc, yc + 36        # receiver rows S, +, -
    u1 = (250, 286, 322)                        # ESC left: S, +, -
    u2 = tuple(2 * yc - v for v in u1)          # ESC right (mirrored): S 790, + 754, - 718

    # --- steering servo, receiver ----------------------------------------
    module(50, 420, 190, 180, "M1", "Steering servo", "Sav\u00f6x SC-1252MG+", "4.8 to 6.0 V",
           right=[("S", r_s), ("+", r_p), (MINUS, r_m)])
    module(330, 400, 230, 220, "A1", "RC receiver", "Konect RG4CHWP \u00b7 4 channels",
           left=[("S", r_s), ("+", r_p), (MINUS, r_m)], right=[("S", r_s), ("+", r_p), (MINUS, r_m)])
    text(338, 466, "CH1", 11, MUTED, style="italic")
    text(552, 466, "CH2 throttle", 11, MUTED, anchor="end", style="italic")
    for py in (r_p, r_m):                       # + and - of all channels connected inside the receiver
        wire([(360, py), (530, py)], MUTED, 1.5, dash="4 4")
    text(445, 600, "+ and " + MINUS + " connected inside", 10, MUTED, anchor="middle", style="italic")
    add('<path d="M 520 400 C 530 370, 550 375, 560 348" fill="none" stroke="#607d8b" stroke-width="2"/>')
    add('<circle cx="560" cy="346" r="3" fill="#607d8b"/>')
    for py, col in ((r_s, C_SIG), (r_p, C_BEC), (r_m, C_GND)):
        wire([(260, py), (310, py)], col, 3)    # servo to CH1

    # --- servo Y cable W1 ----------------------------------------------
    add('<rect x="588" y="205" width="300" height="635" rx="6" fill="none" stroke="#90a4ae" '
        'stroke-width="1.5" stroke-dasharray="6 4"/>')
    text(588, 197, "W1", 13, REF, weight="bold")
    text(614, 197, "servo Y cable \u00b7 JR / Futaba \u00b7 15 to 30 cm", 11, MUTED)
    connector(600, [("S", r_s, C_SIG), ("+", r_p, C_BEC), (MINUS, r_m, C_GND)], "P1", "plug")
    connector(830, [("S", u1[0], C_SIG), ("+", u1[1], C_BEC), (MINUS, u1[2], C_GND)], "J1", "socket")
    connector(830, [(MINUS, u2[2], C_GND), ("+", u2[1], C_BEC), ("S", u2[0], C_SIG)], "J2", "socket")
    for py, col in ((r_s, C_SIG), (r_p, C_BEC), (r_m, C_GND)):
        wire([(580, py), (600, py)], col, 3)    # CH2 pins into P1
    x_s, x_p, x_m = 690, 725, 760               # splice of each wire
    wire([(830, u1[0]), (x_s, u1[0]), (x_s, u2[0]), (830, u2[0])], C_SIG)
    wire([(830, u1[1]), (x_p, u1[1]), (x_p, u2[1]), (830, u2[1])], C_BEC)
    wire([(830, u1[2]), (x_m, u1[2]), (x_m, u2[2]), (830, u2[2])], C_GND)
    for (x, py, col) in ((x_s, r_s, C_SIG), (x_p, r_p, C_BEC), (x_m, r_m, C_GND)):
        wire([(636, py), (x, py)], col)
        dot(x, py, col)
    text(800, 524, "Y splice", 10.5, MUTED, anchor="middle", style="italic")
    text(588, 860, "Alternative: remove the red contact from socket J2; ESC right stays unchanged.",
         10.5, MUTED)

    # --- ESCs -------------------------------------------------------------
    module(1030, 160, 240, 240, "U1", "ESC left", "Hobbywing QuicRun WP 10BL120 G2",
           "BEC 6.0 V \u2192 receiver, servo",
           left=[("S", u1[0]), ("+ BEC", u1[1]), (MINUS, u1[2])],
           right=[("BAT +", 250), (f"BAT {MINUS}", 280), ("A", 320), ("B", 350), ("C", 380)])
    module(1030, 640, 240, 240, "U2", "ESC right", "Hobbywing QuicRun WP 10BL120 G2", "BEC not connected",
           left=[(MINUS, u2[2]), ("+ BEC", u2[1]), ("S", u2[0])],
           right=[("BAT +", 730), (f"BAT {MINUS}", 760), ("A", 800), ("B", 830), ("C", 860)])
    # signal leads of the ESCs into J1 and J2
    for py, col in ((u1[0], C_SIG), (u1[1], C_BEC), (u1[2], C_GND), (u2[0], C_SIG), (u2[2], C_GND)):
        wire([(866, py), (1010, py)], col, 3)
    text(950, 240, "signal lead of ESC left", 10, MUTED, anchor="middle", style="italic")
    text(950, 808, "signal lead of ESC right", 10, MUTED, anchor="middle", style="italic")
    cross(880, u2[1], C_BEC)                    # red contact removed from the plug of ESC right
    text(945, u2[1] + 4, "red wire removed", 10, C_BEC, anchor="middle", weight="bold")
    open_end(1010, u2[1], C_BEC)
    # battery and motor of each ESC (not part of the harness)
    for bat, mot, side in (((250, 280), (320, 350, 380), "left"), ((730, 760), (800, 830, 860), "right")):
        wire([(1290, bat[0]), (1325, bat[0])], C_BAT, 3)
        wire([(1290, bat[1]), (1325, bat[1])], C_GND, 3)
        for py in mot:
            wire([(1290, py), (1325, py)], C_MOT, 2.5)
        text(1332, (bat[0] + bat[1]) / 2 + 4, f"battery {side} (XT60)", 10.5, MUTED)
        text(1332, mot[1] + 4, f"motor {side}", 10.5, MUTED)

    # --- details ----------------------------------------------------------
    text(50, 670, "PLUG FACE", 11, INK, weight="bold")
    text(50, 686, "servo plug JR / Futaba, 2.54 mm pitch", 10.5, MUTED)
    plug_face(50, 700, removed=False)
    for i, line in enumerate(("S: white or orange wire", "+: red wire, in the middle",
                              f"{MINUS}: black or brown wire", f"Align {MINUS} with the {MINUS} mark of the receiver.")):
        text(50, 845 + 17 * i, line, 10.5, INK if i < 3 else MUTED)
    text(320, 670, "PLUG OF ESC RIGHT", 11, INK, weight="bold")
    text(320, 686, "red contact removed", 10.5, MUTED)
    plug_face(320, 700, removed=True)
    for i, line in enumerate(("Lift the plastic tab, pull out the contact,", "insulate it with heat shrink.",
                              "Do not cut the wire.")):
        text(320, 845 + 17 * i, line, 10.5, INK)

    # --- legend -----------------------------------------------------------
    text(45, 962, "NET COLORS", 11, INK, weight="bold")
    text(140, 962, "\u00b7 a dot marks a junction \u2014 crossings without a dot are not connected", 10, MUTED)
    legend = [("Signal S \u00b7 white or orange wire", C_SIG), ("BEC + 6.0 V \u00b7 red wire", C_BEC),
              (f"GND {MINUS} \u00b7 black or brown wire", C_GND), ("Battery + (XT60)", C_BAT),
              ("Motor phases A, B, C", C_MOT)]
    for i, (lbl, col) in enumerate(legend):
        lx, ly = 45 + (i % 3) * 240, 984 + (i // 3) * 23
        wire([(lx, ly - 4), (lx + 22, ly - 4)], col, 3)
        text(lx + 28, ly, lbl, 11, INK)
    cross(45 + 2 * 240 + 6, 1003, C_BEC, r=5)
    open_end(45 + 2 * 240 + 22, 1003, C_BEC)
    text(45 + 2 * 240 + 34, 1007, "contact removed \u00b7 pin not connected", 11, INK)

    # --- title block ------------------------------------------------------
    add('<rect x="1015" y="945" width="460" height="90" fill="#ffffff" stroke="#78909c" stroke-width="1.5"/>')
    text(1035, 972, "CARTEN T410R DUAL MOTOR", 15, INK, weight="bold")
    text(1035, 991, "Y harness \u2014 pin connections of receiver, Y cable and ESCs", 11.5, MUTED)
    add('<line x1="1015" y1="1002" x2="1475" y2="1002" stroke="#78909c" stroke-width="1"/>')
    text(1035, 1021, "Date 2026-12-17", 10.5, MUTED)
    text(1210, 1021, "Rev 1.0", 10.5, MUTED)
    text(1330, 1021, "Sheet 1 / 1", 10.5, MUTED)
    add('</svg>')
    return "\n".join(S)


def main():
    parser = argparse.ArgumentParser(description="Dual motor setup: schematic of the Y harness (SVG).")
    parser.add_argument("--docs", default=PA.DOCS, help="folder of the schematic (default: %(default)s)")
    args = parser.parse_args()
    svg = PA.out(args.docs, PA.Y_HARNESS)
    with open(svg, "w", encoding="utf-8") as f:
        f.write(sheet() + "\n")
    print(f"wrote {svg}")


if __name__ == "__main__":
    main()
