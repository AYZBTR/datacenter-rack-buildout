#!/usr/bin/env python3
"""Compute the power budget for rack A01 and emit docs/power-budget.md."""

from pathlib import Path

# Write output into the repo's docs/ folder, wherever the script is run from.
OUT = Path(__file__).resolve().parent.parent / "docs"
OUT.mkdir(parents=True, exist_ok=True)


DERATE = 0.80          # plan continuous load to 80% of the breaker rating

# device, qty, typical W each, max W each
DEVICES = [
    ("1U compute node (node01-node10)", 10, 400, 650),
    ("2U GPU server, 4x 350 W accelerators (gpu01-gpu02)", 2, 2000, 2600),
    ("Leaf switch, 48x25G + 2x100G", 2, 150, 250),
    ("Management switch, 48x1G", 1, 60, 100),
    ("Patch panel (passive)", 1, 0, 0),
]

typ = sum(q * t for _, q, t, _ in DEVICES)
mx = sum(q * m for _, q, _, m in DEVICES)

# --- option A: single-phase 230 V 32 A per feed (the original design) --------
V1, A1 = 230, 32
feed1 = V1 * A1
use1 = feed1 * DERATE

# --- option B: three-phase 400 V 32 A per feed ------------------------------
V3, A3 = 400, 32
feed3 = (3 ** 0.5) * V3 * A3
use3 = feed3 * DERATE

# how many 1U nodes a single-phase feed could carry with no GPUs
sw_max = 2 * 250 + 100
n_fit = int((use1 - sw_max) // 650)

rows = "\n".join(
    f"| {n} | {q} | {t:,} | {m:,} | {q*t:,} | {q*m:,} |"
    for n, q, t, m in DEVICES)

md = f"""# Power Budget - Rack A01

Sizing the rack against its electrical feeds, and checking that it survives
losing one of them.

## Assumptions

- Figures are typical vendor numbers for this class of hardware, not measured
  values from a specific SKU. Replace them with real nameplate data before
  ordering power.
- Continuous loads are planned to **{DERATE:.0%} of the breaker rating**. This is
  standard capacity-planning practice and is also how most colocation
  providers sell a circuit.
- "Max" is sustained worst case under full load, not inrush at power-on.

## Load per device

| Device | Qty | Typical W each | Max W each | Typical total W | Max total W |
|---|---:|---:|---:|---:|---:|
{rows}
| **Rack total** | | | | **{typ:,}** | **{mx:,}** |

Typical draw is **{typ/1000:.2f} kW**, worst case **{mx/1000:.2f} kW**.

The two GPU servers alone account for **{2*2000/typ:.0%}** of typical draw while
occupying 4U of 42U. Power density, not rack space, is the binding constraint.

## The redundancy rule

Every chassis has power supplies on both feeds. If feed A fails, feed B carries
everything instantly. So the real test is not "does the load fit across two
feeds" but:

> **The entire rack load must fit inside ONE feed's usable capacity.**

Loading both feeds to 70% looks fine on a meter and is not redundant at all,
because losing either one overloads the survivor and trips it.

## Option A - single-phase {V1} V {A1} A per feed (the original specification)

| Quantity | Value |
|---|---:|
| Feed rating | {V1} V x {A1} A = **{feed1:,.0f} W** |
| Usable at {DERATE:.0%} | **{use1:,.0f} W** |
| Rack typical load | {typ:,} W |
| Rack max load | {mx:,} W |

**This fails.** Typical load of {typ:,} W already exceeds the {use1:,.0f} W a
single feed can carry, and worst case is {mx/use1:.1f}x over. The rack would run
only as long as both feeds stayed up, which defeats the whole point of dual
feeds.

Split evenly across both feeds the typical load is {typ/2:,.0f} W per feed, which
fits comfortably. That is exactly the trap: it looks healthy right up until the
first feed failure takes the rack down.

What single-phase {A1} A *can* support, with full redundancy and no GPU servers:
about **{n_fit} compute nodes** plus the three switches.

## Option B - three-phase {V3} V {A3} A per feed (recommended)

| Quantity | Value |
|---|---:|
| Feed rating | sqrt(3) x {V3} V x {A3} A = **{feed3:,.0f} W** |
| Usable at {DERATE:.0%} | **{use3:,.0f} W** |
| Rack max load | {mx:,} W |
| Headroom on one feed | **{use3-mx:,.0f} W ({1-mx/use3:.0%} spare)** |

Worst case sits at **{mx/use3:.0%}** of one feed. Either feed alone carries the
whole rack with room to spare, so the A/B design does what it claims.

Three-phase is the normal choice for any rack carrying accelerators. The
single-phase assumption was the error, not the equipment list.

## Why 21U stays empty

Filling the remaining 21U with 1U compute nodes would add
{21*400:,} W typical and {21*650:,} W max, taking the rack to
**{(mx+21*650)/1000:.1f} kW** worst case. That is past the {use3/1000:.1f} kW a
single three-phase feed can carry, so the rack would lose redundancy again.

The free space is limited by amps, not by rack units. On this feed the rack can
take roughly **{int((use3-mx)//650)} more 1U nodes** before redundancy is gone.

## Cooling

Essentially all of this power becomes heat:

| Load | Heat |
|---|---:|
| Typical {typ/1000:.2f} kW | {typ*3.412:,.0f} BTU/hr |
| Max {mx/1000:.2f} kW | {mx*3.412:,.0f} BTU/hr |

At {mx/1000:.1f} kW this is a high-density rack. Typical colocation racks are
provisioned at 5-10 kW, so this one needs either a high-density area, in-row
cooling, or rear-door heat exchangers. Confirm the per-rack cooling limit with
the facility before installing the GPU servers.

## Conclusions

1. The original single-phase 230 V 32 A feeds **cannot** support this equipment
   list with A/B redundancy. Move to three-phase, or remove the GPU servers.
2. With three-phase {V3} V {A3} A feeds the design works, at {mx/use3:.0%} of one
   feed at worst case.
3. Growth is capped by power at roughly {int((use3-mx)//650)} further 1U nodes,
   well before the 21U of free space runs out.
4. Confirm the facility can cool {mx/1000:.1f} kW in a single rack.
"""

open(OUT / "power-budget.md", "w", encoding="utf-8").write(md)
print(f"typical {typ:,} W   max {mx:,} W")
print(f"single-phase usable/feed {use1:,.0f} W  -> {'FITS' if mx <= use1 else 'OVER'}")
print(f"three-phase  usable/feed {use3:,.0f} W  -> {'FITS' if mx <= use3 else 'OVER'}")
print(f"single-phase supports {n_fit} nodes without GPUs")
print(f"headroom on 3-phase: {use3-mx:,.0f} W = {int((use3-mx)//650)} more 1U nodes")
