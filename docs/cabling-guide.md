# Cabling Guide — Rack A01, Site HEL1

Instructions for a technician cabling rack A01. Written so it can be followed
by someone who has never seen this rack and was not involved in its design.

**Read the whole document before starting.** If anything in the rack does not
match what is written here, stop and contact the requester. Do not improvise —
a cable in the wrong port is harder to find later than an unfinished job.

- Full cable list: [`patch-schedule.csv`](patch-schedule.csv) (74 cables)
- Rack layout: [`../diagrams/rack-A01-front.png`](../diagrams/rack-A01-front.png)
- Cable routing: [`../diagrams/rack-A01-rear.png`](../diagrams/rack-A01-rear.png)

---

## 1. Before you start

Confirm all of the following. If any is missing, stop and report it.

- [ ] You are at **site HEL1**, at the rack labelled **A01**
- [ ] You have the cable schedule, either printed or on a device
- [ ] Cables are on site and match the schedule's types and counts
- [ ] A label printer is available, or pre-printed labels were supplied
- [ ] You have an anti-static (ESD) wrist strap
- [ ] A second person is available for anything heavier than 20 kg
- [ ] You can contact the requester during the work

**Tools:** Phillips screwdriver, cage-nut tool, ESD strap, label printer,
hook-and-loop (Velcro) cable ties, torch.

**Expected duration:** about 30 minutes per compute node, 45 per GPU server,
for a full build of roughly 8 hours with two people.

---

## 2. Safety and handling

**Power**
- Treat both feeds as live at all times. The rack is fed from two separate
  circuits; switching one off does **not** make the rack safe.
- Never remove a PDU or work inside one. That is electrician work.
- If you smell burning, feel excessive heat, or see scorching or damaged
  insulation: stop, do not connect anything further, and call immediately.

**Lifting**
- A 1U compute node is about 18 kg. Two people above chest height.
- A 2U GPU server is about 35 kg. **Always two people.**
- Fit the rails first and test them empty before loading a chassis.
- Load the rack from the bottom of its populated section upward where you have
  a choice, and never extend more than one chassis from the rack at a time.

**Cables**
- Never force a connector. If it does not seat with light pressure, something
  is wrong. See section 7.
- Remove a DAC cable by pulling its **pull tab**, never the cable body.
- Do not bend Cat6 tighter than about 25 mm radius, or any DAC tighter than
  its printed minimum.
- Use hook-and-loop ties only. Zip ties crush cable and change its electrical
  characteristics.
- Leave roughly 150 mm of slack (a service loop) at each chassis so it can be
  slid out without unplugging.
- Keep bundles out of the airflow path at the rear of each chassis.

---

## 3. How to read the labels

Every label follows **`RACK-U-PORT`**:

```
A01 - U37 - P1
 |     |     |
 |     |     port 1 on that device
 |     unit 37, counted from the BOTTOM of the rack
 rack A01
```

Unit numbers are printed on the rack's own mounting rails. **U1 is at the
bottom**, U42 at the top. A 2U chassis is named by its *top* unit, so `gpu01`
at `U25` physically occupies U25 and U24.

Power outlets are labelled `A01-PDU-A-33`, meaning outlet 33 on PDU-A.

**The port rule:** every server connects to the switch port that matches its
own unit number. A server in U33 goes to port 33 on every switch, and outlet
33 on both PDUs. If you ever have to work a port number out, it is the U
number — there are no exceptions in this rack.

---

## 4. Installation order

Work in this order. It exists so that each stage can be verified before the
next one depends on it.

| Stage | What | Why this order |
|---|---|---|
| 1 | Patch panel and switch uplinks | Nothing in the rack is reachable until the rack reaches the fabric |
| 2 | Switch power | The network must be up before anything that depends on it |
| 3 | Mount chassis and fit blanking panels | Mechanical work before delicate cabling |
| 4 | Data cables, node by node | One node at a time, verified before the next |
| 5 | Management cables | Proves remote access works |
| 6 | Power cables, node by node | Last, so nothing powers on before it is cabled |
| 7 | Dress and tie cables | Only once everything is confirmed working |

Do not cable all twelve servers and then test. **Finish and verify one node
completely before starting the next.** If something is wrong with your method,
it is far cheaper to find it on node01 than on node10.

---

## 5. Procedure: cable one compute node

This is the core procedure, repeated for each of node01 to node10. The worked
example uses **node05**, which sits at **U33**. For any other node, substitute
its own unit number everywhere — nothing else changes.

### 5.1 Label every cable first

Label **both ends** of each cable before installing it. A cable installed
unlabelled will not get labelled later.

| # | Cable | Colour | This end | Other end |
|---|---|---|---|---|
| 1 | 25G DAC | purple | `A01-U33-P1` | `A01-U41-P33` |
| 2 | 25G DAC | teal | `A01-U33-P2` | `A01-U40-P33` |
| 3 | Cat6 | grey | `A01-U33-IPMI` | `A01-U39-P33` |
| 4 | C13 power | black | `A01-U33-PSU1` | `A01-PDU-A-33` |
| 5 | C13 power | red | `A01-U33-PSU2` | `A01-PDU-B-33` |

### 5.2 Data cables

1. At the **rear** of the chassis in U33, find the two SFP28 ports. They are
   side by side in the middle of the chassis, marked **P1** and **P2**.
2. Take the **purple** DAC. Insert one end into **P1** until it clicks. Tug it
   gently — it must not come out.
3. Route it to the **left** vertical cable channel, then up to **LEAF-A** at
   U41. Insert into **port 33**. Switch ports are numbered left to right on
   the rear face.
4. Take the **teal** DAC. Insert into **P2** on the chassis.
5. Route it to the **right** vertical channel, up to **LEAF-B** at U40,
   **port 33**.

> **Why left and right:** everything on the A path runs down the left channel
> and everything on the B path down the right. If both ran together, one
> damaged bundle would take out both redundant paths. Keep them separated.

### 5.3 Management cable

6. Find the **IPMI** port on the chassis rear. It is a single RJ45, usually
   marked IPMI, iDRAC or MGMT, separate from the SFP28 ports.
7. Insert the **grey** Cat6 cable until it clicks.
8. Route it up the **left** channel to **MGMT-SW** at U39, **port 33**.

### 5.4 Power cables

9. The chassis has two power supplies at the rear, **PSU1** and **PSU2**.
10. Connect the **black** cord from PSU1 to **PDU-A outlet 33**. PDU-A is the
    vertical strip on the **left** of the rack rear.
11. Connect the **red** cord from PSU2 to **PDU-B outlet 33**, the strip on
    the **right**.
12. Check that both cords are fully seated. Some PDUs have a locking clip —
    engage it if present.

> **Never put both cords on the same PDU.** It will work, and it will look
> fine, and the server will drop the moment that feed is lost. This is the
> single most common cabling mistake and the hardest to spot afterwards.

### 5.5 Verify before moving on

| Check | Expected |
|---|---|
| Both PSU LEDs | Solid green. Amber or flashing means stop |
| Chassis NIC LEDs, P1 and P2 | Both lit |
| IPMI port LED | Lit |
| LEAF-A port 33 | Link up |
| LEAF-B port 33 | Link up |
| MGMT-SW port 33 | Link up |

Ask the requester to confirm they can reach the node's IPMI address. **Do not
start the next node until they confirm.**

---

## 6. Procedure: cable a GPU server

Same as section 5 with two differences:

- **Four** power supplies instead of two. PSU1 and PSU2 go to **PDU-A**,
  PSU3 and PSU4 to **PDU-B**. Two per feed, never three and one.
- The chassis occupies **two** units, so it uses two outlets on each PDU. For
  `gpu01` at U25: PDU-A outlets 25 and 24, PDU-B outlets 25 and 24.

Data and management cabling is unchanged: P1 to LEAF-A, P2 to LEAF-B, IPMI to
MGMT-SW, all on the chassis's **top** unit number.

Exact labels are in [`patch-schedule.csv`](patch-schedule.csv).

---

## 7. When to stop and call

**Stop immediately and contact the requester** if any of these occur. Do not
work around them.

| Situation | Why it matters |
|---|---|
| The target port already has a cable in it | Something else is using it. Unplugging it could take a live service down |
| An existing label does not match the schedule | The rack and the documentation disagree; one of them is wrong |
| A connector will not seat with light pressure | Forcing it damages the port, which is far more expensive than a delay |
| No link light after re-seating once | Could be a dead cable, a dead port, or a disabled port |
| A PSU LED is amber or red | Possible PSU or feed fault |
| Burning smell, heat, scorching, damaged insulation | Potential fire or shock risk |
| The rack does not match the elevation diagram | You may be at the wrong rack |
| Anything you are unsure about | Asking costs minutes, a mistake costs an outage |

A delayed job is a normal outcome. An undocumented change to a live rack is
not.

---

## 8. Finishing up

1. Fit a **blanking panel** in every empty U. Open gaps let hot air from the
   rear recirculate to the front, and the servers above and below then breathe
   warm air.
2. Dress the cables with hook-and-loop ties, A path left and B path right,
   service loops intact, nothing blocking a fan exhaust.
3. Check that every chassis can slide out without tension on any cable.
4. Remove all packaging, offcuts and labels from the rack and the aisle.
5. Close the rack doors.

---

## 9. Completion report

Send the requester:

- [ ] Photographs: rack front, rack rear, and a close-up of each cable bundle
- [ ] The list of **cable IDs** installed, from the schedule
- [ ] Any deviation from this document, and why
- [ ] Anything you stopped on, with a photograph
- [ ] Serial numbers of any hardware installed or removed
- [ ] Start and finish time

Do not treat the job as complete until the requester confirms every node is
reachable on both its data links and its management interface.

---

## Appendix: full cable list

[`patch-schedule.csv`](patch-schedule.csv) contains all 74 cables with both
end labels:

| Type | Count |
|---|---|
| 100G QSFP28 uplinks | 4 |
| 25G DAC | 24 |
| Cat6 management | 12 |
| C13 power | 34 |
| **Total** | **74** |

The file is generated by `scripts/cable_schedule.py`, which checks that no two
cables land on the same switch port and that no two power cords share a PDU
outlet. If the rack design changes, regenerate it rather than editing the CSV
by hand.
