#!/usr/bin/env python3
"""Network topology for rack A01: leaf-spine data plane + out-of-band management."""

W, H = 1400, 900
FONT = "DejaVu Sans, Helvetica, Arial, sans-serif"
C_A, C_B = "#2f80ed", "#16a085"          # link colour to LEAF-A / LEAF-B
C_UP, C_MG = "#8e44ad", "#7f8c8d"        # uplinks / management
s = []


def rect(x, y, w, h, fill, stroke="none", rx=0, sw=1, dash=None, op=1.0):
    d = f' stroke-dasharray="{dash}"' if dash else ""
    s.append(f'<rect x="{x:.1f}" y="{y:.1f}" width="{w:.1f}" height="{h:.1f}" '
             f'rx="{rx}" fill="{fill}" stroke="{stroke}" stroke-width="{sw}"{d} '
             f'opacity="{op}"/>')


def text(x, y, t, size=12, fill="#1d2127", anchor="start", weight="normal"):
    s.append(f'<text x="{x:.1f}" y="{y:.1f}" font-family="{FONT}" font-size="{size}" '
             f'fill="{fill}" text-anchor="{anchor}" font-weight="{weight}">{t}</text>')


def line(x1, y1, x2, y2, color, sw=1.4, dash=None, op=1.0):
    d = f' stroke-dasharray="{dash}"' if dash else ""
    s.append(f'<line x1="{x1:.1f}" y1="{y1:.1f}" x2="{x2:.1f}" y2="{y2:.1f}" '
             f'stroke="{color}" stroke-width="{sw}"{d} opacity="{op}"/>')


def device(x, y, w, h, title, sub, fill, stroke, tfill="#ffffff"):
    rect(x, y, w, h, fill, stroke, rx=5, sw=1.5)
    text(x + w / 2, y + (h / 2 - 2 if sub else h / 2 + 5), title, 14, tfill,
         "middle", "bold")
    if sub:
        text(x + w / 2, y + h / 2 + 15, sub, 10, "#cfd6de", "middle")


s.append(f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" '
         f'viewBox="0 0 {W} {H}">')
rect(0, 0, W, H, "#f4f6f8")

text(40, 44, "Network Topology &#8212; Rack A01", 24, "#15181c", weight="bold")
text(40, 70, "Leaf-spine data plane with a physically separate out-of-band "
             "management network", 13, "#5a626c")

# ------------------------------------------------------------ rack frame --
rect(40, 150, 1320, 615, "#ffffff", "#9aa3ad", rx=10, sw=1.6, dash="8 6")
text(58, 174, "RACK A01", 12, "#7b848e", weight="bold")

# ------------------------------------------------------------- the boxes --
SP_Y, SP_H = 86, 46
device(480, SP_Y, 180, SP_H, "SPINE-1", "", "#5b3a86", "#412a61")
device(740, SP_Y, 180, SP_H, "SPINE-2", "", "#5b3a86", "#412a61")
text(950, 115, "&#8592; spine layer, elsewhere in the site", 11, "#7b848e")

PP_Y, PP_H = 196, 38
device(520, PP_Y, 360, PP_H, "PATCH PANEL &#183; A01-PP1", "", "#4a4357", "#332e3d")

LF_Y, LF_H = 296, 58
device(300, LF_Y, 280, LF_H, "LEAF-A &#183; A01-U41", "48 x 25G + 2 x 100G",
       "#1f4f7a", "#14354f")
device(820, LF_Y, 280, LF_H, "LEAF-B &#183; A01-U40", "48 x 25G + 2 x 100G",
       "#14604f", "#0d4136")

SV_Y, SV_H, SV_W, GAP = 456, 62, 95, 10
SV_X0 = (W - (12 * SV_W + 11 * GAP)) / 2
servers = [(f"node{i+1:02d}", f"U{37-i}", False) for i in range(10)]
servers += [("gpu01", "U25", True), ("gpu02", "U23", True)]

MG_Y, MG_H = 650, 48
MG_X, MG_W = 560, 280

# ------------------------------------------------------------- the links --
# leaf -> spine uplinks, through the patch panel
for lx in (440, 960):
    line(lx, LF_Y, lx, PP_Y + PP_H, C_UP, 2.6)
line(600, PP_Y, 570, SP_Y + SP_H, C_UP, 2.6)
line(800, PP_Y, 830, SP_Y + SP_H, C_UP, 2.6)
text(452, LF_Y - 14, "2 x 100G", 10, C_UP, weight="bold")
text(972, LF_Y - 14, "2 x 100G", 10, C_UP, weight="bold")

# server -> both leaves (this is the fabric: every node reaches both switches)
for i, (name, _, _) in enumerate(servers):
    cx = SV_X0 + i * (SV_W + GAP) + SV_W / 2
    line(cx - 16, SV_Y, 440, LF_Y + LF_H, C_A, 1.2, op=0.75)
    line(cx + 16, SV_Y, 960, LF_Y + LF_H, C_B, 1.2, op=0.75)
    line(cx, SV_Y + SV_H, MG_X + MG_W / 2, MG_Y, C_MG, 1.1, dash="4 4", op=0.75)

# ------------------------------------------------------------ draw boxes --
for i, (name, upos, is_gpu) in enumerate(servers):
    x = SV_X0 + i * (SV_W + GAP)
    fill, stroke = ("#8a5a1e", "#5f3d12") if is_gpu else ("#2f6b3d", "#1f4a2a")
    rect(x, SV_Y, SV_W, SV_H, fill, stroke, rx=5, sw=1.5)
    text(x + SV_W / 2, SV_Y + 25, name, 12, "#ffffff", "middle", "bold")
    text(x + SV_W / 2, SV_Y + 41, upos, 10, "#d7dee6", "middle")
    text(x + SV_W / 2, SV_Y + 55, "2x25G + IPMI", 7.5, "#aab6c2", "middle")

device(MG_X, MG_Y, MG_W, MG_H, "MGMT-SW &#183; A01-U39", "", "#4f5a63", "#333c44")
text(MG_X + MG_W / 2, MG_Y + MG_H + 20,
     "out-of-band management &#183; physically separate network", 11, "#5a626c",
     "middle")
text(MG_X + MG_W / 2, MG_Y + MG_H + 36,
     "iDRAC / iLO / IPMI &#8212; reachable even when the OS is down", 10,
     "#7b848e", "middle")

text(58, 206, "12 nodes, each dual-homed:", 11, "#5a626c", weight="bold")
text(58, 222, "one 25G link to LEAF-A,", 11, "#5a626c")
text(58, 238, "one 25G link to LEAF-B.", 11, "#5a626c")

# ---------------------------------------------------------------- legend --
LY = 800
text(40, LY, "Legend", 14, "#15181c", weight="bold")
items = [(C_A, "25G DAC to LEAF-A (NIC port 1)", False),
         (C_B, "25G DAC to LEAF-B (NIC port 2)", False),
         (C_UP, "100G uplink, leaf to spine", False),
         (C_MG, "1G Cat6, IPMI to management switch", True)]
for i, (c, lbl, dash) in enumerate(items):
    x = 40 + (i % 2) * 400
    y = LY + 24 + (i // 2) * 24
    line(x, y - 4, x + 34, y - 4, c, 2.4, dash="4 4" if dash else None)
    text(x + 44, y, lbl, 11, "#3c434c")

text(880, LY, "Why it is built this way", 14, "#15181c", weight="bold")
for i, l in enumerate([
        "Two leaves: either switch can fail or be rebooted for firmware",
        "with no outage, because every node is cabled to both.",
        "Management is on its own switch and its own network, so a",
        "data-plane mistake can never lock you out of the servers."]):
    text(880, LY + 24 + i * 16, l, 11, "#3c434c" if i % 2 == 0 else "#5a626c")

s.append('</svg>')
open("topology-A01.svg", "w", encoding="utf-8").write("\n".join(s))
print(f"wrote topology-A01.svg  {W} x {H}")
