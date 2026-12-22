# 48 V to 120 V AC, 2 kW solar inverter

![The whole build: the board with its transformer, both heatsinks, the fan and a 20 A outlet](images/whole_build.jpg)

> ## ⚠️ Do not build this yet
> **It can kill you.** There is 230 V DC inside, 120 V AC at the output, and a battery that can feed thousands of amps
> into a short. **Nobody has built or measured this board, and there is no firmware.** Every performance figure here is
> a calculation. It is published so that engineers can check it. Read [`docs/safety.md`](docs/safety.md).

A 48 V battery goes in and a 120 V, 60 Hz sine wave comes out. A viewer, **@gvi341984**, asked for it in a comment, and
Claude designed it in [Product Studio](https://product-studio.ca), a free app. Thank you for the idea!

**Watch how it went wrong and got fixed: https://youtu.be/X6FUhHyT2LI**

The first version passed every required check and would have burned up: its battery switch never closed, its small supplies ran at
the wrong frequency, and 50 A went through 1.5 mm tracks. This is **rev B**, where those faults are fixed on paper.
The full story, with the numbers, is in [`docs/review.md`](docs/review.md).

## How it works

![Battery, 50 kHz bridge, transformer, 230 V bus, inverter](images/how_it_works.jpg)

1. **48 V to 230 V DC.** Eight MOSFETs chop the battery at 50 kHz, a ferrite transformer steps it up, and silicon-carbide
   diodes rectify it.
2. **230 V DC to 120 V AC.** A silicon-carbide leg switching at 40 kHz and a slow 60 Hz leg shape the sine, and a
   filter smooths it.
3. **Control.** An STM32G474 is meant to run both stages. Its pin map is in `fw/`; the firmware is not written.

| | Target | Calculated |
|---|---|---|
| Output | 2,000 W, 4,000 W for 5 s | |
| Idle draw | under 8 W | 4.8 W |
| Search mode | under 2 W | 1.1 W |
| Efficiency at 1 kW | over 93 % | 96 % |
| Distortion (THD) at 2 kW | under 3 % | about 1.2 % |
| Cost of one | | about $500, ±20 %, without a case, battery fuse or shipping |

## The board

258 x 204 mm, 4 layers, 2 oz outer copper. The bare strip down the middle isolates the battery side (left) from the
high-voltage side (right).

![The board from above](images/board_top.jpg)

| Front | Heatsink edge |
|---|---|
| ![Front view](images/board_front.jpg) | ![Heatsink edge](images/board_rear_edge.jpg) |
| **Transformer** (a catalogue part we are considering) | **AC output on a 20 A outlet** |
| ![Transformer](images/transformer_close.jpg) | ![Outlet](images/ac_outlet.jpg) |

The path from battery to outlet, on the real copper:

![Power path](images/power_path.jpg)

The four copper layers:

| Top | Inner 1 |
|---|---|
| ![Top copper](images/copper_1_F_Cu.png) | ![Inner 1](images/copper_2_In1_Cu.png) |
| **Inner 2** | **Bottom** |
| ![Inner 2](images/copper_3_In2_Cu.png) | ![Bottom copper](images/copper_4_B_Cu.png) |

The schematic ([PDF](docs/schematic.pdf)):

![Schematic](images/schematic.png)

All pictures are renders or drawings. There is no photo, because no board exists.

## What's in here

| Folder | What |
|---|---|
| [`hardware/solar_inverter_48v_2kw/`](hardware/solar_inverter_48v_2kw) | the KiCad 10 project: open `solar_inverter_48v_2kw.kicad_pro` |
| [`manufacturing/`](manufacturing) | Gerbers, BOM, pick-and-place, 3-D files, enclosure. **Read its README first** |
| [`docs/`](docs) | [theory and every calculation](docs/theory.md), [safety](docs/safety.md), [test plan](docs/test_plan.md), [design review](docs/review.md), schematic and copper PDFs |
| [`review/`](review) | the automatic check reports: DRC, manufacturing, assembly, test, failure modes, cost |
| [`hardware/transformer/`](hardware/transformer) | 3-D models of the transformer, heatsinks and outlet |
| [`fw/`](fw) | the STM32 pin map |
| `hardware/*.py`, `*.toml` | the scripts and settings that generated the design. They need Product Studio's library, which isn't in this repo. KiCad doesn't need them |

## Known open problems

Help with these is welcome. Please open an issue.

- **Firmware** doesn't exist. As it is, the board would power up and do nothing.
- **2 oz copper.** The board uses 0.15 mm tracks and gaps, and the manufacturing check used the 1 oz rules.
- **Voltage spikes** on the 100 V MOSFETs: 66 to 73 V expected, but over 100 V in the worst case at the 4 kW surge. Only a
  double-pulse test can settle it.
- **High-voltage gate drivers** sit 60 to 110 mm from their transistors.
- **Bottom heatsink** sits under bolts J2 to J5 and needs insulated pockets there.
- **Two transistor packages** on one heatsink have tabs 0.5 mm apart in depth, so they need different insulator thicknesses.
- **The AC output floats.** A wall-style outlet needs a decision on bonding neutral to ground, and a GFCI.
- **Transformer.** The design uses a hand-wound E65. The catalogue part in the pictures covers 2 kW on paper but not the
  4 kW surge ([comparison](hardware/transformer/README.md)).
- **Some datasheet figures** were quoted from memory. They are marked **(M)** in `docs/review.md` and must be checked.
- **None of the 23 requirements** in `requirements.toml` has been proven by a measurement, and the 207 failure-mode rows haven't been reviewed by a person.

## License

Apache 2.0 ([`LICENSE`](LICENSE)). Provided as is, with no warranty.
