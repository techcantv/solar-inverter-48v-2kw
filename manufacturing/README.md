# Manufacturing package, rev B

> **Do not order this to use it.** Rev B has never been built or powered. It carries 230 V DC and 120 V AC and can
> kill. Someone experienced with mains-voltage power electronics must review it first. See [`docs/safety.md`](../docs/safety.md).

| Folder | What | For |
|---|---|---|
| `rev-B/1_pcb/` | `solar_inverter_48v_2kw_gerbers.zip`: Gerbers and drill files | the board house |
| `rev-B/2_assembly/` | `jlc_bom.csv`, `jlc_cpl.csv` (JLCPCB format), `bom.csv` (every part), `hand_solder.csv`, `assembly.md` | assembly |
| `rev-B/3_3d/` | the board as STEP and GLB | mechanical design |
| `rev-B/4_enclosure/` | printable base and lid, STEP and STL | fit check of the bare board only |

The copper, mask, paste and outline in the Gerbers were compared with the KiCad board in `hardware/` and are identical.
KiCad 10 DRC on that board: 0 errors, 0 unconnected.

## Settings that must not be left at the default

| Setting | Value |
|---|---|
| Layers / thickness | 4 layers, 1.6 mm, 258 x 204 mm |
| Stackup | JLC04161H-7628 |
| **Outer copper** | **2 oz.** The current and heat figures assume it. A quote form will default to 1 oz |
| Finish | lead-free HASL |
| After assembly | copper bus bars soldered on BAT+, VIN, BAT_N and MID, then a conformal coat on both sides |

## Known problems in this package

- **The manufacturing check used the 1 oz rules.** The board has 0.15 mm tracks and gaps, and fabs ask for wider ones
  at 2 oz. Ask the fab before ordering; it may need re-routing with wider rules. `review/cost.json` also prices 1 oz.
- **PS1 to PS3:** LCSC C7598614 may be supplied as a pin-compatible copy of the Murata MGJ2D151802SC, not the Murata part. These
  sit on the isolation barrier. Use the genuine part and check its pin order.
- **K1, K2:** the relay's pins have not been checked against its drawing for this footprint.
- **Not in the BOM files:** the transformer, the three inductors, the current transformer, both heatsinks, the
  fan, the bus bars and the battery fuse. `docs/theory.md` has their sizes and winding data.
- **Rotations** in `jlc_cpl.csv` have not been checked in the fab's placement preview.
- **The printed enclosure** fits the bare board only. It has no room for the heatsinks, fan or transformer, and it is
  not a safety enclosure for mains voltage.

Rev A isn't offered here: its battery switch never closed and its battery tracks would have burned.
