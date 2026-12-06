# Data Center Rack Buildout — Site HEL1 / Rack A01

A complete physical design for a single 42U data center rack: elevation,
network topology, rear cabling, power budget, cable schedule, and the
step-by-step instructions a remote-hands technician would follow.

> A paper design exercise. No physical hardware was installed. Device power
> figures are typical values for the hardware class, not measured data.

## The rack

| Position | Equipment |
|---|---|
| U42 | Patch panel, 24-port Cat6 |
| U41–U40 | Leaf switches A and B, 48x25G (redundant pair) |
| U39 | Management switch, 48x1G (out-of-band) |
| U38, U27–U26 | Blanking panels |
| U37–U28 | 10 x 1U compute nodes |
| U25–U22 | 2 x 2U GPU servers |
| U21–U1 | Reserved for growth |

Dual A/B power feeds with every chassis cabled to both. Labelling format
`RACK-U-PORT`, e.g. `A01-U37-P1` = rack A01, unit 37, port 1.

## Front elevation

Switches are mounted port-side-rear, so the cold aisle stays clear for drive
access and all cabling sits in the hot aisle.

![Rack A01 front elevation](diagrams/rack-A01-front.png)

## Rear view with cabling

All 74 cables. Everything on the A side runs down the left channel and
everything on the B side down the right, so a single channel incident cannot
take out both redundant paths.

![Rack A01 rear view](diagrams/rack-A01-rear.png)

## Network topology

Leaf-spine fabric. Every node is dual-homed to both leaf switches, so either
switch can fail or be rebooted for firmware with no outage. Management runs on
a physically separate switch and network, reachable even when a server's
operating system is down.

![Network topology](diagrams/topology-A01.png)

## Documents

| Document | Contents |
|---|---|
| [Power budget](docs/power-budget.md) | Load totals, feed sizing, A/B redundancy check, cooling |
| [Cabling guide](docs/cabling-guide.md) | Step-by-step install procedure written for a remote-hands technician: labelling, install order, per-node cabling, verification, stop conditions and completion report |
| [Patch schedule](docs/patch-schedule.csv) | All 74 cables with both end labels, type and colour |

## Key finding

The rack draws **8.36 kW typical** and **12.3 kW worst case**.

Because every chassis is dual-fed, the test is not whether the load fits across
two feeds — it is whether **one feed alone can carry the entire rack**, since a
feed failure moves the whole load onto the survivor instantly.

By that test the originally specified single-phase 230 V 32 A feeds
(5,888 W usable after derating) are **not sufficient**. Three-phase 400 V 32 A
feeds give 17,736 W usable and leave 31% headroom. Full working in the power
budget.

A second consequence: growth is capped by amps, not rack units. Only about
8 more 1U nodes fit before redundancy is lost, well before the 21U of free
space runs out.

## Repository layout

```
.
├── diagrams/     elevation, rear view and topology (PNG + SVG), draw.io source
├── docs/         design documents
└── scripts/      Python generators for the rendered diagrams and the budget
```

## Generating the diagrams and documents

Everything in `diagrams/` and `docs/` is committed, so nothing has to be run to
read this repository. The scripts exist so the design can be changed and the
outputs regenerated without redrawing or recalculating anything by hand.

### Requirements

- **Python 3.8 or newer.** The scripts use only the standard library, so there
  is no `pip install` step.
- **Optional:** `rsvg-convert` (librsvg) or Inkscape, to convert the generated
  SVGs into PNGs. The PNGs in `diagrams/` were produced with `rsvg-convert`.

### What each script does

| Script | Output | Purpose |
|---|---|---|
| `scripts/render_rack.py` | `diagrams/rack-A01-front.svg` | Draws the 42U front elevation: chassis faceplates, drive bays, status LEDs, airflow mesh, mounting holes, U numbering, PDUs and legend. |
| `scripts/render_rear.py` | `diagrams/rack-A01-rear.svg` | Draws the rear view and routes all 74 cables: power to both PDUs, one DAC to each leaf switch, Cat6 to the management switch. |
| `scripts/render_topology.py` | `diagrams/topology-A01.svg` | Draws the leaf-spine fabric: spine uplinks, both leaf switches, 12 dual-homed nodes and the separate management plane. |
| `scripts/power_budget.py` | `docs/power-budget.md` | Totals the rack load from the equipment list, applies the 80% derating, compares single-phase against three-phase feeds, and writes the whole document with those computed figures. |
| `scripts/cable_schedule.py` | `docs/patch-schedule.csv` | Derives all 74 cables from the rack layout, labels both ends, and asserts that no two cables share a switch port and no two cords share a PDU outlet. |

### Running them

```
python scripts/render_rack.py
python scripts/render_rear.py
python scripts/render_topology.py
python scripts/power_budget.py
```

On Windows PowerShell use backslashes, e.g. `python scripts\power_budget.py`.

Each script writes into this repository's own `diagrams/` or `docs/` folder
regardless of which directory it is run from, and overwrites its previous
output. Hand edits to a generated file are lost on the next run.

`power_budget.py` also prints a summary to the terminal:

```
typical 8,360 W   max 12,300 W
single-phase usable/feed 5,888 W  -> OVER
three-phase  usable/feed 17,736 W  -> FITS
single-phase supports 8 nodes without GPUs
headroom on 3-phase: 5,436 W = 8 more 1U nodes
```

### Why generate rather than draw

The elevation contains 42 unit labels, 70 drive bays and 96 switch ports; the
rear view contains 74 individually routed cables. Placing those by hand is slow
and a single misalignment is easy to miss. A loop places them exactly, and
changing the design is a one-line edit followed by a re-run.

The same applies to the power budget. Every figure in it — the 8.36 kW typical
load, the 5,888 W usable per single-phase feed, the eight nodes of remaining
headroom — is calculated at build time rather than typed. To see that, change
the GPU server quantity in the `DEVICES` list at the top of
`scripts/power_budget.py`:

```python
DEVICES = [
    ("1U compute node (node01-node10)", 10, 400, 650),
    ("2U GPU server, 4x 350 W accelerators (gpu01-gpu02)", 2, 2000, 2600),
    ...
]
```

Re-run it, and the totals, the capacity comparison and the conclusions in
`docs/power-budget.md` all update together. A document that recalculates cannot
quietly go stale the way a hand-typed table does.

### Editable elevation

`diagrams/rack-A01.drawio` is the same elevation as an editable draw.io file.
Open it at [app.diagrams.net](https://app.diagrams.net) (File → Open), or in
the draw.io desktop app or VS Code extension. It has two pages: the rack
elevation and a per-node cabling diagram.
