# T1 as a catalogue part, in 3-D

**Himag Planar "4kW Transformer" (ER64)**, https://himag.co.uk/products/4kw-transformer/ (read on the Internet Archive's copy of
2025-04-29). No part number, price, stock or leakage inductance is published: ask Himag. It is a candidate; the design still specifies the wound E65 of theory 3.5.

- `himag_er64.wrl`: our own model. 97.5 x 94 mm and the hole layout follow Himag's outline drawing; the height (35 mm) is an estimate.
- `leads.wrl`: J5 and J4 to the 3-turn side (16 mm2), J7 and J8 to the 23-turn side, on 7 mm and 5 mm spacers. Checked for clashes with the parts' 3-D bodies: none.
- `build.wrl`: the rest of the build, view only. Both heatsinks and the 60 mm fan at theory 8's sizes, a chassis tray, and the AC output (J13 L, J14 N, J15 PE)
  on a panel-mount NEMA 5-20R. 20 A because 2 kW at 120 V is 16.7 A, too much for a 15 A outlet. Lr, Lo, Lout, the battery cables and the case are not drawn.
- **Open points the model showed**
  - The 150 x 80 mm battery-side heatsink sits under the bolts of J2 to J5. It needs clearance pockets there (drawn), with insulation: those nets are not GND.
  - The TO-247 tabs sit 0.5 mm further from the HV heatsink than the TO-220 tabs, so one flat heatsink needs two insulator thicknesses or shims.
  - The AC output floats (safety.md 4). A wall-style outlet needs a decision on the neutral bond and a GFCI.
- (from this folder) `python3 er64.py --board ../solar_inverter_48v_2kw/solar_inverter_48v_2kw.kicad_pcb with_t1.kicad_pcb .` writes a view-only copy of the board
  with all three. The fabrication board is not changed.

Rated 4 kW, 380-420 V to 48 V, 23:3 turns, 50-75 kHz, 10.5 A / 88 A rms, 4 kV rms isolation, about 32 W total loss at its rating.
Used backwards here (3 turns on the battery side, n = 7.67 instead of 6.75). Calculated, not measured:

| | wound E65 (now) | ER64 backwards | |
|---|---|---|---|
| Highest bus from 44 V | 249 V | 279 V | needs 230 V: ok |
| Primary current at 2 kW | 51 A rms | 58 A rms | rated 88 A: ok; bridge FET conduction loss +29 % |
| 4 kW surge, 5 s | | about 116 A | above the 88 A rating: ask Himag |
| Rectifier reverse voltage at 58.4 V | 394 V | 448 V + ringing | 650 V diodes: snubber to be re-checked |
| Magnetising inductance, primary | at least 400 uH asked | about 200 uH | test plan limit and current ramp to redo |

Also to redo: Lr (leakage unknown), firmware turns ratio and current limits, a cooled plate under the part, Lo's ripple.
