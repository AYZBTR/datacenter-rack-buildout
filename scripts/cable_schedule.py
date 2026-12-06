#!/usr/bin/env python3
"""Generate the cable schedule for rack A01.

Writes docs/patch-schedule.csv: one row per physical cable, both ends
labelled, in the order a technician would install them.
"""

import csv
from pathlib import Path

RACK = "A01"
OUT = Path(__file__).resolve().parent.parent / "docs"
OUT.mkdir(parents=True, exist_ok=True)

LEAF_A, LEAF_B, MGMT, PP = "U41", "U40", "U39", "U42"

# name, top U, size in U, number of PSUs
COMPUTE = [(f"node{i + 1:02d}", 37 - i, 1, 2) for i in range(10)]
GPU = [("gpu01", 25, 2, 4), ("gpu02", 23, 2, 4)]
SWITCHES = [("LEAF-A", 41), ("LEAF-B", 40), ("MGMT-SW", 39)]

rows = []


def add(ctype, colour, frm, frm_port, to, to_port, note=""):
    rows.append({
        "cable_id": f"{RACK}-C{len(rows) + 1:03d}",
        "type": ctype,
        "colour": colour,
        "from_device": frm,
        "from_port": frm_port,
        "from_label": f"{RACK}-{frm}-{frm_port}",
        "to_device": to,
        "to_port": to_port,
        "to_label": f"{RACK}-{to}-{to_port}",
        "notes": note,
    })


# 1. Uplinks first: the rack is useless until it reaches the fabric.
for leaf, u in (("LEAF-A", LEAF_A), ("LEAF-B", LEAF_B)):
    for n in (1, 2):
        add("100G QSFP28", "yellow", u, f"Q{n}", PP, f"P{n if leaf == 'LEAF-A' else n + 2}",
            f"{leaf} uplink {n} to spine via patch panel")

# 2. Switch power, so the network comes up before anything depends on it.
for name, u in SWITCHES:
    add("C13 power", "black", f"U{u}", "PSU1", "PDU-A", f"{u}", f"{name} feed A")
    add("C13 power", "red", f"U{u}", "PSU2", "PDU-B", f"{u}", f"{name} feed B")

# 3. Servers. Port number always matches the chassis U position.
for name, u, size, psus in COMPUTE + GPU:
    add("25G DAC", "purple", f"U{u}", "P1", LEAF_A, f"P{u}",
        f"{name} NIC port 1, left channel")
    add("25G DAC", "teal", f"U{u}", "P2", LEAF_B, f"P{u}",
        f"{name} NIC port 2, right channel")
    add("Cat6", "grey", f"U{u}", "IPMI", MGMT, f"P{u}",
        f"{name} out-of-band management")
    # A 1U chassis has two PSUs, a 2U GPU chassis has four: half on each feed.
    per_feed = psus // 2
    for k in range(per_feed):
        outlet = u - k                      # one outlet per U the chassis occupies
        add("C13 power", "black", f"U{u}", f"PSU{k + 1}", "PDU-A", f"{outlet}",
            f"{name} feed A")
    for k in range(per_feed):
        outlet = u - k
        add("C13 power", "red", f"U{u}", f"PSU{per_feed + k + 1}", "PDU-B",
            f"{outlet}", f"{name} feed B")

path = OUT / "patch-schedule.csv"
with path.open("w", newline="", encoding="utf-8") as fh:
    w = csv.DictWriter(fh, fieldnames=list(rows[0].keys()))
    w.writeheader()
    w.writerows(rows)

# --- checks, so a broken schedule fails here rather than in the rack --------
ends = [(r["to_device"], r["to_port"]) for r in rows
        if r["to_device"] in (LEAF_A, LEAF_B, MGMT)]
assert len(ends) == len(set(ends)), "two cables land on the same switch port"

outlets = [(r["to_device"], r["to_port"]) for r in rows if r["to_device"].startswith("PDU")]
assert len(outlets) == len(set(outlets)), "two cords share a PDU outlet"

by_type = {}
for r in rows:
    by_type[r["type"]] = by_type.get(r["type"], 0) + 1

print(f"wrote {path}")
for t, n in sorted(by_type.items()):
    print(f"  {t:<12} {n:>3}")
print(f"  {'TOTAL':<12} {len(rows):>3}")
print("checks passed: no duplicate switch ports, no shared PDU outlets")
