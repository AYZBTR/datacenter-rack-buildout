#!/usr/bin/env python3
"""Realistic front-view render of rack A01 as SVG."""

from pathlib import Path

# Write output into the repo's diagrams/ folder, wherever the script is run from.
OUT = Path(__file__).resolve().parent.parent / "diagrams"
OUT.mkdir(parents=True, exist_ok=True)


U = 30                      # pixels per rack unit
RACK_X, RACK_Y = 120, 100   # top-left of the rack frame
POST_W = 46                 # width of the left/right mounting posts
EQ_X = RACK_X + POST_W      # equipment starts here
EQ_W = 610
RACK_W = POST_W * 2 + EQ_W
RACK_H = 42 * U
LBL_R = EQ_X + EQ_W - 12    # right edge of the on-chassis label
W, H = 1070, RACK_Y + RACK_H + 110

FONT = "DejaVu Sans, Helvetica, Arial, sans-serif"
s = []


def y_of(u):
    return RACK_Y + 10 + (42 - u) * U


def rect(x, y, w, h, fill, stroke="none", rx=0, sw=1, op=1.0):
    s.append(f'<rect x="{x:.1f}" y="{y:.1f}" width="{w:.1f}" height="{h:.1f}" '
             f'rx="{rx}" fill="{fill}" stroke="{stroke}" stroke-width="{sw}" '
             f'opacity="{op}"/>')


def text(x, y, t, size=11, fill="#d8dce1", anchor="start", weight="normal"):
    s.append(f'<text x="{x:.1f}" y="{y:.1f}" font-family="{FONT}" font-size="{size}" '
             f'fill="{fill}" text-anchor="{anchor}" font-weight="{weight}">{t}</text>')


def nameplate(y, h, name, pos, name_fill="#e8ebef"):
    """Bold device name plus its U position, right-aligned on the faceplate."""
    s.append(
        f'<text x="{LBL_R}" y="{y + h / 2 + 4:.1f}" font-family="{FONT}" '
        f'font-size="11" text-anchor="end" fill="#868d97">'
        f'<tspan fill="{name_fill}" font-weight="bold">{name}</tspan>'
        f'<tspan>&#160;&#183;&#160;{pos}</tspan></text>')


def led(x, y, color, r=2.0):
    s.append(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{r}" fill="{color}"/>')


# ----------------------------------------------------------- faceplates ---
def faceplate(y, h, fill="#3a3e45"):
    rect(EQ_X, y + 1, EQ_W, h - 2, fill, "#15171a", rx=2)
    rect(EQ_X + 1, y + 2, EQ_W - 2, 1.5, "#565c66", op=0.55)


def ears(y, h):
    """Rack ears with power button and status LEDs."""
    rect(EQ_X + 3, y + 3, 34, h - 6, "#30343a", "#1b1d21", rx=1)
    cy = y + h / 2
    s.append(f'<circle cx="{EQ_X + 12:.1f}" cy="{cy - 4:.1f}" r="4.5" '
             f'fill="#23262b" stroke="#50555d" stroke-width="1"/>')
    led(EQ_X + 12, cy - 4, "#3ddc84", 1.8)
    led(EQ_X + 26, cy - 5, "#4da3ff", 1.8)
    led(EQ_X + 26, cy + 3, "#2a2d32", 1.8)


def drive_bays(x, y, h, n, bw, gap=4):
    for i in range(n):
        bx = x + i * (bw + gap)
        rect(bx, y, bw, h, "#1d1f23", "#4a4f57", rx=1)
        rect(bx + 3, y + 3, bw - 14, h - 6, "#26292e", rx=1)
        led(bx + bw - 5, y + 5, "#3ddc84", 1.6)
        led(bx + bw - 5, y + h - 5, "#2b2e33", 1.6)


def vents(x, y, w, h, cols=10, rows=3):
    dx, dy = w / cols, h / rows
    for r in range(rows):
        for c in range(cols):
            s.append(f'<circle cx="{x + dx * (c + 0.5):.1f}" '
                     f'cy="{y + dy * (r + 0.5):.1f}" r="1.5" fill="#22252a"/>')


def server_1u(u, name):
    y = y_of(u)
    faceplate(y, U)
    ears(y, U)
    drive_bays(EQ_X + 44, y + 6, U - 12, 7, 40)
    vents(EQ_X + 360, y + 7, 76, U - 14, 8, 3)
    nameplate(y, U, name, f"A01-U{u}")


def gpu_2u(u, name):
    y = y_of(u)
    faceplate(y, 2 * U, "#413629")
    ears(y, 2 * U)
    drive_bays(EQ_X + 44, y + 9, 19, 4, 40)
    rect(EQ_X + 44, y + 34, 172, 18, "#2a2219", "#5c4a33", rx=1)
    text(EQ_X + 52, y + 47, "GPU 0 &#8211; 3", 9, "#c9a469")
    vents(EQ_X + 232, y + 10, 200, 42, 20, 4)
    nameplate(y, 2 * U, name, f"A01-U{u}", "#f4e6d2")


def switch(u, name, kind="sfp", ports=False):
    """Switches are mounted port-side-rear, so the front is a plain bezel."""
    y = y_of(u)
    faceplate(y, U, "#2f3942")
    rect(EQ_X + 3, y + 3, 28, U - 6, "#27303a", "#1b1d21", rx=1)
    led(EQ_X + 11, y + 9, "#3ddc84", 1.8)
    led(EQ_X + 11, y + 17, "#ffb300", 1.8)
    if not ports:
        vents(EQ_X + 38, y + 7, 300, U - 14, 30, 3)
        text(EQ_X + 352, y + U / 2 + 4, "ports and cabling at rear", 9, "#737b85")
        nameplate(y, U, name, f"A01-U{u}", "#e6f0ff")
        return
    px, pw, gap, ph = EQ_X + 38, 13, 2.2, 9
    for row in range(2):
        for c in range(24):
            x = px + c * (pw + gap)
            yy = y + 5 + row * (ph + 2.5)
            rect(x, yy, pw, ph, "#101215", "#555b64", rx=1)
            if kind == "sfp":
                rect(x + 2, yy + 2, pw - 4, ph - 4, "#1b1e22")
            else:
                rect(x + 3.8, yy, 5.4, 3.5, "#141619", "#555b64")
            led(x + 1.5, yy - 1.3, "#3ddc84" if (c + row) % 3 else "#2b2e33", 1.1)
    ux = px + 24 * (pw + gap) + 8
    for c in range(2):
        rect(ux + c * 21, y + 7, 17, 14, "#0e1013", "#6a717b", rx=1)
        rect(ux + c * 21 + 3, y + 10, 11, 8, "#1b1e22")
    nameplate(y, U, name, f"A01-U{u}", "#e6f0ff")


def patch_panel(u, name):
    y = y_of(u)
    faceplate(y, U, "#3c3744")
    px, pw, gap = EQ_X + 38, 13, 2.2
    for c in range(24):
        x = px + c * (pw + gap)
        rect(x, y + 9, pw, 13, "#17141b", "#6c6478", rx=1)
        rect(x + 3.8, y + 9, 5.4, 4.5, "#17141b", "#6c6478")
        text(x + pw / 2, y + 7, str(c + 1), 5, "#9a93a6", anchor="middle")
    nameplate(y, U, name, "A01-PP1", "#ece6f5")


def blank(u_top, n=1, note="blanking panel"):
    y = y_of(u_top)
    rect(EQ_X, y + 1, EQ_W, n * U - 2, "#2b2e33", "#15171a", rx=2)
    rect(EQ_X + 1, y + 2, EQ_W - 2, 1.5, "#474c54", op=0.5)
    for i in range(1, n):                       # seams between stacked panels
        yy = y + i * U
        s.append(f'<line x1="{EQ_X + 2}" y1="{yy:.1f}" x2="{EQ_X + EQ_W - 2}" '
                 f'y2="{yy:.1f}" stroke="#212428" stroke-width="1"/>')
    text(EQ_X + EQ_W / 2, y + n * U / 2 + 4, note, 11, "#767d87", anchor="middle")


def pdu(x, label, color):
    rect(x, RACK_Y + 6, 26, RACK_H - 2, "#202327", "#0f1113", rx=3)
    rect(x + 1, RACK_Y + 8, 24, 2, "#3d424a", op=0.6)
    n, step = 26, (RACK_H - 40) / 26
    for i in range(n):
        cy = RACK_Y + 26 + i * step
        s.append(f'<circle cx="{x + 13:.1f}" cy="{cy:.1f}" r="7" fill="#15171a" '
                 f'stroke="{color}" stroke-width="1.5"/>')
        led(x + 13, cy - 2.6, color, 1.3)
        led(x + 10, cy + 2.2, color, 1.1)
        led(x + 16, cy + 2.2, color, 1.1)
    text(x + 13, RACK_Y - 10, label, 11, color, anchor="middle", weight="bold")


# ------------------------------------------------------------- drawing ----
s.append(f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" '
         f'viewBox="0 0 {W} {H}">')
s.append('<defs>'
         '<marker id="ab" markerWidth="8" markerHeight="8" refX="7" refY="4" '
         'orient="auto"><path d="M0,0 L8,4 L0,8 z" fill="#2f80ed"/></marker>'
         '<marker id="ar" markerWidth="8" markerHeight="8" refX="7" refY="4" '
         'orient="auto"><path d="M0,0 L8,4 L0,8 z" fill="#eb5757"/></marker>'
         '</defs>')
rect(0, 0, W, H, "#f4f6f8")

text(RACK_X - 44, 44, "Rack A01 &#8212; Site HEL1", 22, "#15181c", weight="bold")
text(RACK_X - 44, 68, "42U front elevation &#183; dual A/B power &#183; "
                      "redundant leaf pair", 12, "#5a626c")

rect(RACK_X - 8, RACK_Y - 8, RACK_W + 16, RACK_H + 26, "#17191c", "#0b0c0e", rx=5)
rect(RACK_X, RACK_Y, POST_W, RACK_H + 10, "#23262a", "#101214")
rect(RACK_X + POST_W + EQ_W, RACK_Y, POST_W, RACK_H + 10, "#23262a", "#101214")

for u in range(1, 43):                         # square mounting holes
    yy = y_of(u)
    for k in (6, 14, 22):
        rect(RACK_X + POST_W - 11, yy + k - 2, 5, 5, "#0d0e10", rx=1)
        rect(RACK_X + POST_W + EQ_W + 6, yy + k - 2, 5, 5, "#0d0e10", rx=1)

for u in range(1, 43):                         # U numbers
    yy = y_of(u)
    text(RACK_X + 28, yy + U / 2 + 3.5, f"U{u}", 9,
         "#b3bac4" if u % 5 == 0 else "#6d747d", anchor="end",
         weight="bold" if u % 5 == 0 else "normal")

patch_panel(42, "PATCH PANEL")
switch(41, "LEAF-A", "sfp")
switch(40, "LEAF-B", "sfp")
switch(39, "MGMT-SW", "rj45")
blank(38)
for i in range(10):
    server_1u(37 - i, f"node{i + 1:02d}")
blank(27, 2)
gpu_2u(25, "gpu01")
gpu_2u(23, "gpu02")
blank(21, 21, "blanking panels &#8212; 21U reserved for growth")

pdu(RACK_X - 44, "PDU-A", "#2f80ed")
pdu(RACK_X + RACK_W + 18, "PDU-B", "#eb5757")

# ------------------------------------------------------------ side notes --
ax = RACK_X + RACK_W + 76
text(ax, RACK_Y + 14, "Airflow", 14, "#15181c", weight="bold")
s.append(f'<path d="M {ax} {RACK_Y+36} L {ax+92} {RACK_Y+36}" stroke="#2f80ed" '
         f'stroke-width="3" marker-end="url(#ab)"/>')
text(ax, RACK_Y + 56, "cold aisle &#8594; front", 10, "#2f80ed")
s.append(f'<path d="M {ax} {RACK_Y+80} L {ax+92} {RACK_Y+80}" stroke="#eb5757" '
         f'stroke-width="3" marker-end="url(#ar)"/>')
text(ax, RACK_Y + 100, "rear &#8594; hot aisle", 10, "#eb5757")

text(ax, RACK_Y + 148, "Legend", 14, "#15181c", weight="bold")
legend = [("#3a3e45", "1U compute node"), ("#413629", "2U GPU server"),
          ("#2f3942", "switch (48 ports)"), ("#3c3744", "patch panel (24x Cat6)"),
          ("#2b2e33", "blanking panel")]
for i, (c, lbl) in enumerate(legend):
    yy = RACK_Y + 168 + i * 26
    rect(ax, yy, 22, 15, c, "#15171a", rx=2)
    text(ax + 30, yy + 12, lbl, 10, "#3c434c")

text(ax, RACK_Y + 334, "Power", 14, "#15181c", weight="bold")
for i, (c, lbl) in enumerate([("#2f80ed", "PDU-A &#183; feed A"),
                              ("#eb5757", "PDU-B &#183; feed B")]):
    yy = RACK_Y + 358 + i * 22
    led(ax + 7, yy - 4, c, 5)
    text(ax + 20, yy, lbl, 10, "#3c434c")
for i, line in enumerate([
        "Each feed: 3-phase 400 V 32 A",
        "22.2 kW; 17.7 kW usable at 80%"]):
    text(ax, RACK_Y + 406 + i * 14, line, 10, "#3c434c")
for i, line in enumerate([
        "Every chassis has two PSUs, one",
        "on each feed. Either feed alone",
        "carries the whole rack."]):
    text(ax, RACK_Y + 448 + i * 14, line, 10, "#6b737d")
for i, line in enumerate([
        "PDUs are 0U and rear-mounted;",
        "drawn here for reference only."]):
    text(ax, RACK_Y + 504 + i * 14, line, 10, "#99a1aa")

text(ax, RACK_Y + 556, "Labelling", 14, "#15181c", weight="bold")
for i, line in enumerate(["RACK-U-PORT", "e.g. A01-U37-P1 =", "rack A01, unit 37, port 1"]):
    text(ax, RACK_Y + 578 + i * 15, line, 10,
         "#3c434c" if i == 0 else "#6b737d",
         weight="bold" if i == 0 else "normal")

s.append('</svg>')
open(OUT / "rack-A01-front.svg", "w", encoding="utf-8").write("\n".join(s))
print(f"wrote rack-A01-front.svg  {W} x {H}")
