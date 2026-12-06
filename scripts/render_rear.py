#!/usr/bin/env python3
"""Rear view of rack A01, showing every power cord and data cable."""

from pathlib import Path

# Write output into the repo's diagrams/ folder, wherever the script is run from.
OUT = Path(__file__).resolve().parent.parent / "diagrams"
OUT.mkdir(parents=True, exist_ok=True)

import math

U = 30
RACK_X, RACK_Y = 150, 100
CH_W = 86                 # vertical cable-manager channel, each side
EQ_W = 560
EQ_X = RACK_X + CH_W
RACK_W = CH_W * 2 + EQ_W
RACK_H = 42 * U
RACK_R = RACK_X + RACK_W
CX = EQ_X + EQ_W / 2
W, H = 1270, RACK_Y + RACK_H + 120

C_PWR_A, C_PWR_B = "#2f80ed", "#eb5757"     # power feed A / B
C_LEAF_A, C_LEAF_B = "#8957e5", "#16a085"   # 25G DAC to LEAF-A / LEAF-B
C_MGMT = "#7f8c8d"                          # Cat6 to MGMT-SW

PDU_A_X, PDU_B_X = RACK_X + 8, RACK_R - 32
TRUNK_A, TRUNK_MG = RACK_X + 44, RACK_X + 68      # left channel data trunks
TRUNK_B = RACK_R - 62                             # right channel data trunk

FONT = "DejaVu Sans, Helvetica, Arial, sans-serif"
body, cables = [], []


def y_of(u):
    return RACK_Y + 10 + (42 - u) * U


def rect(x, y, w, h, fill, stroke="none", rx=0, sw=1, op=1.0, out=None):
    (out if out is not None else body).append(
        f'<rect x="{x:.1f}" y="{y:.1f}" width="{w:.1f}" height="{h:.1f}" rx="{rx}" '
        f'fill="{fill}" stroke="{stroke}" stroke-width="{sw}" opacity="{op}"/>')


def text(x, y, t, size=11, fill="#d8dce1", anchor="start", weight="normal"):
    body.append(f'<text x="{x:.1f}" y="{y:.1f}" font-family="{FONT}" '
                f'font-size="{size}" fill="{fill}" text-anchor="{anchor}" '
                f'font-weight="{weight}">{t}</text>')


def led(x, y, color, r=2.0, out=None):
    (out if out is not None else body).append(
        f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{r}" fill="{color}"/>')


def cable(pts, color, sw=1.6, dash=None, op=0.92):
    """Orthogonal-ish cable run with rounded corners."""
    d = "M " + " L ".join(f"{x:.1f},{y:.1f}" for x, y in pts)
    da = f' stroke-dasharray="{dash}"' if dash else ""
    cables.append(f'<path d="{d}" fill="none" stroke="{color}" stroke-width="{sw}" '
                  f'stroke-linecap="round" stroke-linejoin="round"{da} '
                  f'opacity="{op}"/>')


def outlet(x, y, color):
    cables.append(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="5" fill="#15171a" '
                  f'stroke="{color}" stroke-width="1.6"/>')


# ------------------------------------------------------------- chassis ----
def faceplate(y, h, fill="#2d3137"):
    rect(EQ_X, y + 1, EQ_W, h - 2, fill, "#131518", rx=2)
    rect(EQ_X + 1, y + 2, EQ_W - 2, 1.5, "#4b515a", op=0.5)


def psu(x, y, w=70, h=20):
    """Hot-swap power supply module with a C14 inlet and a fan."""
    rect(x, y, w, h, "#202327", "#4a4f57", rx=2)
    cx0, cy0 = x + 18, y + h / 2
    body.append(f'<circle cx="{cx0:.1f}" cy="{cy0:.1f}" r="7.5" '
                f'fill="#17191c" stroke="#3f444b" stroke-width="1"/>')
    for a in range(6):                       # fan blades
        body.append(f'<line x1="{cx0:.1f}" y1="{cy0:.1f}" '
                    f'x2="{cx0 + 6.5 * math.cos(a * 1.047):.1f}" '
                    f'y2="{cy0 + 6.5 * math.sin(a * 1.047):.1f}" '
                    f'stroke="#343a41" stroke-width="1.2"/>')
    rect(x + 36, y + 5, 20, 11, "#101215", "#5a606a", rx=1)
    rect(x + 39, y + 7.5, 14, 6, "#262a2f", rx=1)
    led(x + 62, y + h / 2, "#3ddc84", 2)
    return x + 46, y + h / 2                 # inlet position


def sfp_port(x, y, color_led="#3ddc84"):
    rect(x, y, 20, 11, "#101215", "#5a606a", rx=1)
    rect(x + 3, y + 2.5, 14, 6, "#1b1e22")
    led(x + 2, y - 1.5, color_led, 1.3)
    return x + 10, y + 5.5


def rj45(x, y):
    rect(x, y, 16, 11, "#141619", "#5a606a", rx=1)
    rect(x + 5, y, 6, 4, "#141619", "#5a606a")
    led(x + 2, y - 1.5, "#3ddc84", 1.3)
    return x + 8, y + 5.5


def vents(x, y, w, h, cols, rows=3):
    dx, dy = w / cols, h / rows
    for r in range(rows):
        for c in range(cols):
            body.append(f'<circle cx="{x + dx * (c + 0.5):.1f}" '
                        f'cy="{y + dy * (r + 0.5):.1f}" r="1.4" fill="#1d2024"/>')


NAMES = {}          # u -> label, drawn outside the rack so cables never cross it


def nameplate(y, h, name, pos, fill="#e8ebef"):
    NAMES[int(round(42 - (y - RACK_Y - 10) / U))] = name


# ---------------------------------------------------------- the devices ---
def server_rear(u, name, idx):
    y = y_of(u)
    faceplate(y, U)
    a_in = psu(EQ_X + 8, y + 5)
    b_in = psu(EQ_X + EQ_W - 78, y + 5)
    vents(EQ_X + 86, y + 7, 140, U - 14, 14)
    vents(EQ_X + 360, y + 7, 120, U - 14, 12)
    n1 = sfp_port(EQ_X + 236, y + 9)
    n2 = sfp_port(EQ_X + 262, y + 9)
    mg = rj45(EQ_X + 292, y + 9)
    nameplate(y, U, name, f"U{u}")
    route(a_in, b_in, n1, n2, mg, idx)


def gpu_rear(u, name, idx):
    y = y_of(u)
    faceplate(y, 2 * U, "#352c22")
    a1 = psu(EQ_X + 8, y + 7, 70, 20)
    a2 = psu(EQ_X + 8, y + 33, 70, 20)
    b1 = psu(EQ_X + EQ_W - 78, y + 7, 70, 20)
    b2 = psu(EQ_X + EQ_W - 78, y + 33, 70, 20)
    vents(EQ_X + 86, y + 9, 140, 42, 14, 4)
    vents(EQ_X + 360, y + 9, 120, 42, 12, 4)
    n1 = sfp_port(EQ_X + 236, y + 24)
    n2 = sfp_port(EQ_X + 262, y + 24)
    mg = rj45(EQ_X + 292, y + 24)
    nameplate(y, 2 * U, name, f"U{u}", "#f2e2cc")
    for p in (a1, a2):
        cable([p, (p[0] - 18, p[1]), (PDU_A_X + 12, p[1])], C_PWR_A, 2.4)
        outlet(PDU_A_X + 12, p[1], C_PWR_A)
    for p in (b1, b2):
        cable([p, (p[0] + 18, p[1]), (PDU_B_X + 12, p[1])], C_PWR_B, 2.4)
        outlet(PDU_B_X + 12, p[1], C_PWR_B)
    data_runs(n1, n2, mg, idx)


def route(a_in, b_in, n1, n2, mg, idx):
    cable([a_in, (a_in[0] - 14, a_in[1]), (PDU_A_X + 12, a_in[1])], C_PWR_A, 2.4)
    outlet(PDU_A_X + 12, a_in[1], C_PWR_A)
    cable([b_in, (b_in[0] + 14, b_in[1]), (PDU_B_X + 12, b_in[1])], C_PWR_B, 2.4)
    outlet(PDU_B_X + 12, b_in[1], C_PWR_B)
    data_runs(n1, n2, mg, idx)


def data_runs(n1, n2, mg, idx):
    """One DAC to each leaf plus a Cat6 to the management switch."""
    ya, yb, ym = y_of(41) + 20, y_of(40) + 20, y_of(39) + 20
    xa = TRUNK_A + idx * 1.7
    xm = TRUNK_MG + idx * 1.7
    xb = TRUNK_B - idx * 1.7
    cable([n1, (n1[0], n1[1] + 7), (xa, n1[1] + 7), (xa, ya + 7),
           (EQ_X + 80 + idx * 2, ya)], C_LEAF_A, 1.3, op=0.8)
    cable([n2, (n2[0], n2[1] + 7), (xb, n2[1] + 7), (xb, yb + 7),
           (EQ_X + EQ_W - 80 - idx * 2, yb)], C_LEAF_B, 1.3, op=0.8)
    cable([mg, (mg[0], mg[1] + 9), (xm, mg[1] + 9), (xm, ym + 7),
           (EQ_X + 80 + idx * 2, ym)], C_MGMT, 1.2, dash="5 3", op=0.8)


def switch_rear(u, name, fill, tfill):
    y = y_of(u)
    faceplate(y, U, fill)
    a_in = psu(EQ_X + 8, y + 5, 60, 20)
    b_in = psu(EQ_X + EQ_W - 68, y + 5, 60, 20)
    px, pw, gap = EQ_X + 76, 12, 2.0
    for row in range(2):
        for c in range(20):
            x = px + c * (pw + gap)
            yy = y + 5 + row * 11
            rect(x, yy, pw, 9, "#101215", "#555b64", rx=1)
            rect(x + 2, yy + 2, pw - 4, 5, "#1b1e22")
    nameplate(y, U, name, f"U{u}", tfill)
    cable([a_in, (a_in[0] - 14, a_in[1]), (PDU_A_X + 12, a_in[1])], C_PWR_A, 2.4)
    outlet(PDU_A_X + 12, a_in[1], C_PWR_A)
    cable([b_in, (b_in[0] + 14, b_in[1]), (PDU_B_X + 12, b_in[1])], C_PWR_B, 2.4)
    outlet(PDU_B_X + 12, b_in[1], C_PWR_B)


def blank(u_top, n=1, note="blanking panel"):
    y = y_of(u_top)
    rect(EQ_X, y + 1, EQ_W, n * U - 2, "#25282d", "#131518", rx=2)
    for i in range(1, n):
        body.append(f'<line x1="{EQ_X + 2}" y1="{y + i * U:.1f}" '
                    f'x2="{EQ_X + EQ_W - 2}" y2="{y + i * U:.1f}" '
                    f'stroke="#1d2024" stroke-width="1"/>')
    text(EQ_X + EQ_W / 2, y + n * U / 2 + 4, note, 10, "#6b727b", anchor="middle")


# ------------------------------------------------------------- assemble ---
out = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" '
       f'viewBox="0 0 {W} {H}">']
rect(0, 0, W, H, "#f4f6f8")
text(RACK_X - 110, 44, "Rack A01 &#8212; Rear View with Cabling", 22, "#15181c",
     weight="bold")
text(RACK_X - 110, 68, "Where the cables actually live: power to both feeds, "
                       "data to both leaves, management on its own run",
     12, "#5a626c")

# frame
rect(RACK_X - 8, RACK_Y - 8, RACK_W + 16, RACK_H + 26, "#17191c", "#0b0c0e", rx=5)
rect(RACK_X, RACK_Y, CH_W, RACK_H + 10, "#1f2226", "#101214")
rect(RACK_R - CH_W, RACK_Y, CH_W, RACK_H + 10, "#1f2226", "#101214")

# PDU bodies
for x, c, lbl in ((PDU_A_X, C_PWR_A, "PDU-A"), (PDU_B_X, C_PWR_B, "PDU-B")):
    rect(x, RACK_Y + 6, 24, RACK_H - 2, "#202327", "#0f1113", rx=3)
    text(x + 12, RACK_Y - 10, lbl, 11, c, anchor="middle", weight="bold")

# (device names are drawn after the equipment, once NAMES is populated)

# equipment, top down
y42 = y_of(42)
faceplate(y42, U, "#342f3c")
vents(EQ_X + 40, y42 + 7, 420, U - 14, 42)
nameplate(y42, U, "PATCH PANEL", "U42 &#183; trunk to site cabling", "#ece6f5")

switch_rear(41, "LEAF-A", "#243f55", "#dceaff")
switch_rear(40, "LEAF-B", "#14473c", "#d6f5ec")
switch_rear(39, "MGMT-SW", "#3a4149", "#e4e9ef")
blank(38)
for i in range(10):
    server_rear(37 - i, f"node{i + 1:02d}", i)
blank(27, 2)
gpu_rear(25, "gpu01", 10)
gpu_rear(23, "gpu02", 11)
blank(21, 21, "blanking panels &#8212; 21U reserved")

# U numbers and device names, outside the rack where no cable can cross them
for u in range(1, 43):
    yy = y_of(u) + U / 2 + 3.5
    nm = NAMES.get(u)
    text(RACK_X - 14, yy, f"U{u}", 9, "#6d757e" if nm else "#9aa2ab", anchor="end",
         weight="bold" if nm else "normal")
    if nm:
        text(RACK_X - 46, yy, nm, 9.5, "#1d2127", anchor="end", weight="bold")

out += body + cables

# ---------------------------------------------------------------- notes ---
body.clear()
ax = RACK_R + 40
text(ax, RACK_Y + 14, "Cable legend", 14, "#15181c", weight="bold")
leg = [(C_PWR_A, "C13 power cord &#8594; PDU-A (feed A)", 2.6, None),
       (C_PWR_B, "C13 power cord &#8594; PDU-B (feed B)", 2.6, None),
       (C_LEAF_A, "25G DAC &#8594; LEAF-A (NIC port 1)", 1.8, None),
       (C_LEAF_B, "25G DAC &#8594; LEAF-B (NIC port 2)", 1.8, None),
       (C_MGMT, "Cat6 &#8594; MGMT-SW (IPMI port)", 1.8, "5 3")]
for i, (c, lbl, sw, da) in enumerate(leg):
    yy = RACK_Y + 40 + i * 24
    d = f' stroke-dasharray="{da}"' if da else ""
    body.append(f'<line x1="{ax}" y1="{yy - 4}" x2="{ax + 32}" y2="{yy - 4}" '
                f'stroke="{c}" stroke-width="{sw}"{d} stroke-linecap="round"/>')
    text(ax + 42, yy, lbl, 10, "#3c434c")

text(ax, RACK_Y + 196, "How it is routed", 14, "#15181c", weight="bold")
for i, l in enumerate([
        "Everything on the A side runs down the",
        "left channel, everything on the B side down",
        "the right. One channel can be damaged or",
        "worked on without touching both paths.",
        "",
        "Power cords stay short and horizontal.",
        "Data cables run up the vertical managers",
        "to the switches at U41, U40 and U39.",
        "",
        "Switches are mounted port-side-rear, so",
        "all cabling is in the hot aisle and the",
        "cold aisle stays clear for drive access.",
        "",
        "Feeds are 3-phase 400 V 32 A. The PDUs",
        "split them into single-phase C13 outlets,",
        "so chassis cabling is unchanged."]):
    text(ax, RACK_Y + 220 + i * 15, l, 10, "#4a525b")

text(ax, RACK_Y + 480, "Cable count", 14, "#15181c", weight="bold")
for i, l in enumerate([
        "10 compute nodes  x 5 cables   = 50",
        "2 GPU servers     x 7 cables   = 14",
        "3 switches        x 2 power    =  6",
        "leaf uplinks      4 x 100G     =  4",
        "                        total  = 74"]):
    text(ax, RACK_Y + 504 + i * 16, l, 10,
         "#15181c" if i == 4 else "#4a525b",
         weight="bold" if i == 4 else "normal")
text(ax, RACK_Y + 604, "Every cable is labelled at both ends", 10, "#6b737d")
text(ax, RACK_Y + 618, "in the format RACK-U-PORT.", 10, "#6b737d")

out += body
out.append('</svg>')
open(OUT / "rack-A01-rear.svg", "w", encoding="utf-8").write("\n".join(out))
print(f"wrote rack-A01-rear.svg  {W} x {H}")
