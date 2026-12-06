# Power Budget - Rack A01

Sizing the rack against its electrical feeds, and checking that it survives
losing one of them.

## Assumptions

- Figures are typical vendor numbers for this class of hardware, not measured
  values from a specific SKU. Replace them with real nameplate data before
  ordering power.
- Continuous loads are planned to **80% of the breaker rating**. This is
  standard capacity-planning practice and is also how most colocation
  providers sell a circuit.
- "Max" is sustained worst case under full load, not inrush at power-on.

## Load per device

| Device | Qty | Typical W each | Max W each | Typical total W | Max total W |
|---|---:|---:|---:|---:|---:|
| 1U compute node (node01-node10) | 10 | 400 | 650 | 4,000 | 6,500 |
| 2U GPU server, 4x 350 W accelerators (gpu01-gpu02) | 2 | 2,000 | 2,600 | 4,000 | 5,200 |
| Leaf switch, 48x25G + 2x100G | 2 | 150 | 250 | 300 | 500 |
| Management switch, 48x1G | 1 | 60 | 100 | 60 | 100 |
| Patch panel (passive) | 1 | 0 | 0 | 0 | 0 |
| **Rack total** | | | | **8,360** | **12,300** |

Typical draw is **8.36 kW**, worst case **12.30 kW**.

The two GPU servers alone account for **48%** of typical draw while
occupying 4U of 42U. Power density, not rack space, is the binding constraint.

## The redundancy rule

Every chassis has power supplies on both feeds. If feed A fails, feed B carries
everything instantly. So the real test is not "does the load fit across two
feeds" but:

> **The entire rack load must fit inside ONE feed's usable capacity.**

Loading both feeds to 70% looks fine on a meter and is not redundant at all,
because losing either one overloads the survivor and trips it.

## Option A - single-phase 230 V 32 A per feed (the original specification)

| Quantity | Value |
|---|---:|
| Feed rating | 230 V x 32 A = **7,360 W** |
| Usable at 80% | **5,888 W** |
| Rack typical load | 8,360 W |
| Rack max load | 12,300 W |

**This fails.** Typical load of 8,360 W already exceeds the 5,888 W a
single feed can carry, and worst case is 2.1x over. The rack would run
only as long as both feeds stayed up, which defeats the whole point of dual
feeds.

Split evenly across both feeds the typical load is 4,180 W per feed, which
fits comfortably. That is exactly the trap: it looks healthy right up until the
first feed failure takes the rack down.

What single-phase 32 A *can* support, with full redundancy and no GPU servers:
about **8 compute nodes** plus the three switches.

## Option B - three-phase 400 V 32 A per feed (recommended)

| Quantity | Value |
|---|---:|
| Feed rating | sqrt(3) x 400 V x 32 A = **22,170 W** |
| Usable at 80% | **17,736 W** |
| Rack max load | 12,300 W |
| Headroom on one feed | **5,436 W (31% spare)** |

Worst case sits at **69%** of one feed. Either feed alone carries the
whole rack with room to spare, so the A/B design does what it claims.

Three-phase is the normal choice for any rack carrying accelerators. The
single-phase assumption was the error, not the equipment list.

## Why 21U stays empty

Filling the remaining 21U with 1U compute nodes would add
8,400 W typical and 13,650 W max, taking the rack to
**25.9 kW** worst case. That is past the 17.7 kW a
single three-phase feed can carry, so the rack would lose redundancy again.

The free space is limited by amps, not by rack units. On this feed the rack can
take roughly **8 more 1U nodes** before redundancy is gone.

## Cooling

Essentially all of this power becomes heat:

| Load | Heat |
|---|---:|
| Typical 8.36 kW | 28,524 BTU/hr |
| Max 12.30 kW | 41,968 BTU/hr |

At 12.3 kW this is a high-density rack. Typical colocation racks are
provisioned at 5-10 kW, so this one needs either a high-density area, in-row
cooling, or rear-door heat exchangers. Confirm the per-rack cooling limit with
the facility before installing the GPU servers.

## Conclusions

1. The original single-phase 230 V 32 A feeds **cannot** support this equipment
   list with A/B redundancy. Move to three-phase, or remove the GPU servers.
2. With three-phase 400 V 32 A feeds the design works, at 69% of one
   feed at worst case.
3. Growth is capped by power at roughly 8 further 1U nodes,
   well before the 21U of free space runs out.
4. Confirm the facility can cool 12.3 kW in a single rack.
