# Theory of operation and design calculations

Every number here comes from the schematic (`hardware/gen_sch.py`) and the part decisions (`parts.toml`).
Assumptions are marked **[A#]** and collected in section 13. "Rated" means 2000 W out, 44 V in, 40 C ambient;
"surge" means 4000 W for 5 s.

## 1. Architecture: why high frequency and not a low-frequency toroid

| | LF: 50 kg-class 60 Hz toroid + 48 V H bridge | HF: PSFB + 230 V bus + HV H bridge (chosen) |
|---|---|---|
| No-load loss of the magnetics | 2 kW toroid magnetising + core loss: 8 to 15 W (typical figures for 2 to 3 kVA units) | T1 (ferrite, 50 kHz) is not powered in search mode; about 1 W when running |
| Idle draw | 10 to 25 W typical | 4.8 W estimated (section 7) |
| Search-mode draw | 2 to 4 W | 1.1 W: the big magnetics are not energised between pulses |
| Mass of the magnetics | 15 to 25 kg | about 1.5 kg (T1, Lr, Lo, Lout) |
| Surge | excellent: 3x for seconds, the iron stores energy | limited by silicon and powder-core roll-off: 2x for 5 s |
| Isolation | the toroid | T1 plus isolated drivers and sensors |
| Complexity | low | high: two control loops, ZVS, isolation barrier |

The idle and search-mode targets decide it. A 2 kVA 60 Hz toroid draws several watts of magnetising and core
loss whenever it is energised, which already spends most of the 8 W idle budget. The search mode can only get
under 2 W if no large magnetic is energised between load-detect pulses. The HF design does that: its ferrite
transformer runs at 50 kHz with a 1 W core loss, and only during operation or a pulse. The HF design is also
4 to 6 points more efficient at 50 % load, because 230 V carries 1/5 of the current of a 48 V bridge feeding a
toroid. The price is surge capability (section 12) and complexity.

## 2. Power stage and operating points

```
BAT+ -- ACS758 -- VIN (3.76 mF) -- PSFB (8x IPT015N10N5) -- Lr -- T1 4:27 -- SiC bridge -- Lo -- 230 V bus (1.41 mF)
BAT- -- back-to-back FET switch (reverse block + on/off, 47 R precharge) -- GND
230 V bus -- SiC HF leg 40 kHz + CFD7 LF leg 60 Hz -- Lout 367 uH -- 6.6 uF X2 -- 2-pole relays -- 120 V AC
```

| Quantity | 44 V, 2 kW | 51.2 V, 1 kW | 44 V, 4 kW surge |
|---|---|---|---|
| Input power (efficiency assumed conservatively: 94 / 95.6 / 92 %) | 2128 W | 1046 W | 4348 W |
| Battery current | 48.4 A | 20.4 A | 98.8 A |
| Primary rms (I_in / sqrt(D_eff ~0.9)) | 51 A | 21.5 A | 104 A |
| Bus current (230 V) | 9.0 A | 4.5 A | 18 A |
| Output current | 16.7 A rms, 23.6 A pk | 8.3 A rms | 33.3 A rms, 47 A pk |

## 3. Stage 1: phase-shifted full bridge, 48 V to 230 V

### 3.1 Switching frequency

The bridge switches at 50 kHz per leg, so the rectified output is at 100 kHz. A higher frequency would shrink T1
and Lo, but at 100 kHz and up the 211 nC gate charge of eight paralleled TOLLs costs 2.5 W of gate drive, and
the duty lost to Lr doubles. A lower frequency would make T1 bigger and push Lo out of the 57 mm MPP size.

### 3.2 MOSFETs: 2 x IPT015N10N5 per switch (Q6 to Q13)

- **Voltage.** The maximum battery voltage is 58.4 V and the TVS clamp is 96.8 V. The turn-off current per FET
  is set by the output current (about 35 A at 2 kW, 65 A at the 4 kW surge), so the worst case is 58.4 V at
  4 kW. Rev B gives each high/low pair its own half-bridge cell with three 2.2 uF right at its drain and source
  (section 9): about 119 mm2 of loop over the In1 plane, about 3.5 to 5.5 nH with the packages and caps
  **[A17, A18]**. At a 20 ns fall: 4.5 nH x 65 A / 20 ns = 15 V, so 73 V (73 %, inside the 80 % derating);
  at 10 ns, 88 V; with no credit for the plane (about 11 nH) and 10 ns, 130 V, which would avalanche. Under ZVS
  the turn-off dv/dt is set by Coss and the real spike is lower, but the double-pulse test (test plan 3a)
  decides. The earlier "2.5 nH at 5 A/ns" figure was rev A's estimate. docs/review.md section 4.1 has the table.
- **Conduction.** At rated load each switch carries 51 / sqrt(2) = 36 A rms, which is 18 A per FET.
  Rds(on) is 2.4 mOhm at Tj 100 C **[A1]**, so P = 18^2 x 2.4 m = 0.78 W per FET and 6.2 W for all eight.
  At 1 kW and 51.2 V: 7.6 A per FET, 0.92 W total.
- **Switching.** The bridge has ZVS above about 20 % load (section 3.4). The leading leg turns off at full
  current, but turn-off is fast and its 30 to 60 ns dv/dt is snubbed by Coss: about 0.15 W per FET at rated
  load. Gate drive is 211 nC x 15.8 V x 50 kHz = 0.17 W per FET, dissipated in the driver and gate resistors.
- **Current rating.** The FET is rated 300 A. At surge each FET carries 37 A rms (52 A peak).
- **Why TOLL.** It has 0.4 K/W junction-to-case, a large flat drain tab that goes to thermal vias, and its
  package inductance (about 1 nH) is low enough for 100 A edges.

### 3.3 Gate drivers: UCC21520DW (U6, U7)

Each driver has two isolated outputs (4 A source, 6 A sink). On the primary, isolation is only used for the
floating high side (bootstrap: ES1D diode, 10 ohm, 10 uF). Every gate has its own 4.7 ohm resistor, so the
paralleled FETs don't oscillate against each other, and a 10k pull-down to the source (on the PSFB, from the driver side of the 4.7 ohm since rev B; fine here: the driver sources amps;
the battery switch, driven by microamps, has none, section 3.9). The 2.2k DT resistor sets a 22 ns
hardware dead-time floor; the HRTIM sets the real dead times, 80 to 200 ns, adaptive with load. DRV_DIS is
pulled up, so every driver stays off until the firmware has configured the HRTIM.

### 3.4 Resonant inductance Lr and the ZVS range

Lr is 0.3 uH in total: T1's leakage plus a small external air-core or ferrite-bead inductor in the SW_A lead.

- **Duty lost to Lr.** dD = 4 x Lr x fs x n x I_o / V_in = 4 x 0.3u x 50k x 6.75 x 9.0 / 44 = 0.083 at
  rated load.
- **ZVS of the lagging leg.** Lr must store enough energy to swing two switch nodes of 2 x Co(er) each
  (Co(er) of about 2.5 nF per FET **[A2]**): 1/2 x 10 nF x 51.2^2 = 13 uJ = 1/2 x Lr x I^2, so I = 9.3 A on
  the primary. That is about 20 % load.
- **Below 20 % load** the lagging leg partly hard-switches. At these currents the loss is about
  1/2 x Coss x V^2 x f = 0.13 W, which is accepted.

The leading leg always has ZVS: Lo reflected to the primary carries it.

Clamp diodes D (SS510 x 2) from PRI_A to VIN and GND stop the secondary ringing that Lr would otherwise drive
into the rectifier.

### 3.5 Transformer T1 (off-board, bolt pads J3 to J5, J7 and J8)

**Core and turns.** Core: EPCOS E65/32/27 in N97 ferrite: Ae = 535 mm^2, Ve = 79 000 mm^3, ungapped.
Turns: Np = 4, Ns = 27, so n = 6.75.

- **Turns ratio check.** At 44 V the maximum effective duty is 0.92 - 0.083 = 0.84, which gives
  44 x 6.75 x 0.84 = 249 V. That is above the 230 V bus, so full power is available from 44 V.
- **Flux, steady state.** B_pk = V x t_on / (2 x Np x Ae).
  - At 44 V, D = 0.85: 44 x 8.5 us / (2 x 4 x 535e-6) = 0.087 T.
  - At 58.4 V, D = 0.58: 0.079 T.
- **Flux, worst case.** A full half period at 58.4 V (9.5 us after dead time): 58.4 x 9.5u / (2 x 4 x 535e-6)
  = 0.130 T. N97 saturates at 0.41 T at 100 C, a 3.2x margin. Peak current-mode control keeps the flux
  symmetric (no DC walk), and each pulse is ended by the current comparator, never by a timeout.
- **Core loss.** Steinmetz fit to the N97 data: about 300 kW/m^3 at 100 kHz, 200 mT and 100 C, with
  alpha 1.4 and beta 2.5 **[A3]**. At 50 kHz and 87 mT: 300 x 0.5^1.4 x 0.435^2.5 = 14 kW/m^3, times
  7.9e-5 m^3 = 1.1 W.
- **Primary winding.** 4 turns of 0.3 x 35 mm copper foil (10.5 mm^2), so J = 51 / 10.5 = 4.9 A/mm^2 at rated
  load. R_ac is about 1.5 mOhm with interleaving (P-S-P sandwich) **[A4]**. Loss: 3.9 W at rated load,
  0.7 W at 1 kW.
- **Secondary winding.** 27 turns of Litz 200 x 0.1 mm (1.57 mm^2). At 50 kHz the skin depth is 0.30 mm, so
  0.1 mm strands are fine. The current is 51 / 6.75 = 7.6 A rms, so J = 4.8 A/mm^2. R is about 60 mOhm at
  100 C (MLT 0.13 m). Loss: 3.5 W rated, 0.6 W at 1 kW.
- **Window fill.** Primary 4 x 10.5 = 42 mm^2. Secondary 27 x (2.0 mm OD)^2 = 108 mm^2. Insulation tape
  (3 layers, triple-insulated for the barrier) brings the total to about 200 mm^2, against a 394 mm^2 bobbin
  window.
- **Isolation.** T1 is the main barrier: triple-insulated wire or 3 layers of 0.05 mm polyester tape between
  primary and secondary, and 6.4 mm margin tape at the bobbin ends **[A5]**.
- **Total T1 loss.** 3.2 W at 1 kW (1.1 core, 0.7 primary, 0.6 secondary, 0.8 proximity contingency).
  8.5 W at 2 kW.

### 3.6 Rectifier: 4 x IDH10G65C6 SiC Schottky (D10 to D13)

- **Voltage.** The worst reverse voltage is 58.4 x 6.75 = 394 V plus ringing, which the RC snubber
  (47 pF / 220 ohm) holds to about 450 V. That is 69 % of 650 V. A silicon fast diode's reverse recovery at
  100 kHz would add about 10 W and ring hard (see section 10).
- **Loss model.** Vf = 0.9 V + 0.06 ohm x I at Tj 100 C **[A6]**.
  - At 1 kW each diode carries 2.25 A average and 3.2 A rms: 2.0 + 0.6 = 2.6 W, so 10.6 W for all four.
  - At 2 kW: 4.5 A average and 6.4 A rms: 6.5 W each, 26 W total.

The rectifier is the largest single loss. Synchronous rectification with 650 V SiC FETs would save about 18 W
at 2 kW, and is the rev-B upgrade.

### 3.7 Output inductor Lo: 407 uH (off-board, J9 and J10)

- **Core and turns.** 58 turns of AWG14 on one 57.2 mm 60u MPP toroid: AL about 121 nH/T^2 **[A7]**, le 14.3 cm.
- **DC bias.** At rated load H = 0.4 x pi x 58 x 9 / 14.3 = 46 Oe, which leaves about 85 % of the
  permeability: about 350 uH.
- **Ripple at 100 kHz.**
  - At 58.4 V: (394 - 230) x 5.84 us / 350 uH = 2.7 A pp.
  - At 44 V: 1.3 A pp.
- **Loss.** Copper: 58 turns at 0.115 m MLT = 6.7 m of AWG14 at 8.3 mOhm/m = 55 mOhm, so 4.5 W at 2 kW and
  1.1 W at 1 kW. Core: about 0.8 W.

### 3.8 The 230 V bus

**Parts.**

- 3 x 470 uF / 400 V Nichicon LGW (C, 105 C, 2.85 A ripple each);
- 2 x 1 uF / 450 V polypropylene;
- 4 x 100 nF / 630 V 1812 at the H bridge;
- a 3 x 75k bleeder.

**Bus voltage.** The bus is regulated at 230 V. The output peak is 170 V. At rated load the minimum
instantaneous bus is 230 - 20.5 / 2 = 220 V, which leaves 50 V of headroom for the Lout drop and the control
margin.

**120 Hz ripple.** A single-phase load draws p(t) = P(1 - cos 2wt). The PSFB loop is slow and delivers
constant power, so the bus absorbs an energy swing of P / w.

- dV_pp = P / (w x C x V) = 2000 / (377 x 1.128 mF x 230) = 20.5 V pp, using C at -20 % tolerance.
- At surge: 41 V pp, so the minimum bus is 210 V, still above 170 V + drop.

**Ripple current.** 120 Hz: 2000 / 230 / sqrt(2) = 6.15 A rms, which is 2.05 A per capacitor against
2.85 A rated. 40 kHz: about 8 A rms, shared with the films. Capacitor hot spot at 2 kW: about 70 C at 60 C
ambient inside the case: L = 3000 h x 2^((105 - 70) / 10) = 34 000 h.

**Energy and discharge.** The bus stores 1/2 x 1.41 mF x 230^2 = 37 J, which is lethal.

- Bleeder: tau = 225k x 1.41 mF = 317 s, so the bus reaches 60 V after 317 x ln(230 / 60) = 426 s = 7.1 min
  (SAFE-2).
- After a commanded shutdown the firmware discharges the bus through the H bridge into Lout in under 10 s.

### 3.9 Battery input and battery switch

- **Input bank.** 8 x 470 uF / 100 V Rubycon ZLH (3.76 mF) plus 12 x 2.2 uF / 100 V X7R, 10 of them in the
  PSFB commutation loops. The PSFB input ripple is about 0.45 x I_in, so 22 A rms at 2 kW, about 2.75 A per
  ZLH: 30 mOhm x 2.75^2 x 8 = 1.8 W.
- **Back-to-back switch (Q1 to Q4).** Q1/Q2 (drain BAT_N) block reverse polarity: their body diodes point
  MID to BAT_N, so a reversed battery finds no path. Q3/Q4 (drain GND) are the on/off switch.
- **Gate drive (rev A could not close the switch; fixed, docs/review.md item 1).** Two VOM1271 photovoltaic
  drivers in series charge SW_G against MID. Their LED string is driven from +15V through 1.5k (1206) by Q5:
  (15.8 - 2 x 1.3) / 1.5k = 8.8 mA. The output is a microamp source: 15 uA typical at 10 mA, about
  proportional to the LED current, so about 13 uA here. The gates therefore have **no** per-FET pull-downs
  (rev A's four 10k, 2.5k in parallel, held SW_G at 8 uA x 2.5k = 0.02 V). One 10M from SW_G to MID
  (1.3 uA at 13 V) keeps the gates off when no driver is active.
  - **Gate voltage.** Open-circuit about 2 x 8 V, clamped by the BZT52C15 (it starts to conduct at about
    13 V at microamps): SW_G settles at 13 to 14 V. Rds(on) is specified at 10 V; Vgs max is +-20 V.
  - **Turn-on.** Four gates, about 250 nC each to 13 V (211 nC at 10 V), so 1.0 uC. Charging current
    13 uA - 1.3 uA (10M) = 11.7 uA, so about 85 ms typical; the current falls near the open-circuit voltage,
    so allow 200 ms worst case. Vth (about 3 V, 0.2 uC) is reached after about 20 ms. The FETs close with
    MID already at GND (precharged), so there is no switching loss.
  - **Turn-off.** With the LED off, the VOM1271's built-in turn-off circuit discharges the gates, in
    milliseconds at this 45 to 60 nF load (scaled from the datasheet's small-load figure, not measured). If that
    circuit failed, the 10M alone takes 10M x 60 nF x ln(13 / 2.5) = 1.0 s.
  - **Consequence.** The switch is not a fault interrupter: the firmware opens it only after the PSFB has
    stopped (zero current). Overcurrent is the PSFB's cycle-by-cycle limit and the external class-T fuse.
  - Loss at rated load: 2 FETs in series per path, 2 in parallel, 24.2 A each: 4 x 24.2^2 x 2.4 m = 5.6 W.
  - At 1 kW: 1.0 W.
- **Precharge.** 47 ohm 5 W from MID to GND. Inrush peak = 58.4 / 47 = 1.24 A (PROT-8), and the resistor
  absorbs 1/2 x C x V^2 = 6.4 J per connection. The aux supplies start through it (LM5164 UVLO at 31 V). The
  firmware closes Q3/Q4 only once VBAT_S has stopped rising (less than 1 V/s, so the bank is within about
  1 V of the battery).
- **Spike protection.** 2 x 5.0SMDJ60A (5 kW).

### 3.10 Auxiliary supplies

2 x LM5164 (100 V, 1 A COT buck) from VIN. The switching frequency of a COT converter is set by RON:
RON(k) = VOUT x 2500 / FSW(kHz). **Rev A had 1M and 220k: 39.5 kHz and 38 kHz, so the inductor ripple was
8x too high and the peaks reached the 1.5 A current limit (docs/review.md item 2).**

| Rail | Use | FB divider | VOUT | RON | FSW | Ton at 58.4 V | L ripple at 58.4 V |
|---|---|---|---|---|---|---|---|
| +15V | gate drivers, MGJ2 inputs, relays, fan, battery-switch LED | 100k / 8.2k | 15.8 V | 120k | 329 kHz | 822 ns | 0.35 A pp (100 uH) |
| +3V3 | MCU and logic | 100k / 56k | 3.34 V | 27k | 309 kHz | 185 ns | 0.22 A pp (47 uH) |

Both on-times are well above the 50 ns minimum; at the 31 V UVLO start the +15V converter runs at
D = 0.51, far from the minimum off-time. Peak inductor current: 0.5 A + 0.18 A on +15V, 0.15 A + 0.11 A on
+3V3, both far under the 1.5 A limit.

**Ripple injection.** Type 3 (Rr from SW, 3.3 nF to VOUT, 100 pF to FB), so the low-ESR ceramics still give the
COT comparator its ripple. Injected ripple = (VIN - VOUT) x Ton / (Rr x Cr):
- +15V: Rr = 200k (was 100k): 42.6 V x 822 ns / 660 us = 53 mV pp, about 45 mV at FB. The valley regulation
  lifts VOUT by about half of that times the divider gain: 15.8 V becomes about 16.1 V (MGJ2 input 13.5 to
  16.5 V, UCC21520 VDD max 25 V: fine).
- +3V3: Rr = 100k: 55 V x 185 ns / 330 us = 31 mV pp.

**Light-load behaviour.** Both converters drop into pulse-skipping at light load, which is what makes the
1.1 W search mode possible.

**Switched rails.**

- **+15V_GD** feeds the gate-drive supplies through an AO3401 load switch (GD_EN).
- **+3V3_SNS** feeds the AMC3330s and ACS758s through a second AO3401 (SNS_EN_N).

Both rails are switched off in search mode.

## 4. Stage 2: H bridge and output filter

### 4.1 Topology: mixed-frequency unipolar

The HF leg (Q14/Q15, SW_HF) switches at 40 kHz. The LF leg (Q16/Q17, SW_LF) switches at the 60 Hz zero
crossings.

- **Positive half-cycle.** Q17 (LF low side) is on, and the HF leg's duty is d = v_ref / V_bus.
- **Negative half-cycle.** Q16 is on, and d = 1 - |v_ref| / V_bus.

Only two devices switch hard, and only one of them at 40 kHz. The output ripple is at 40 kHz with
unipolar-like amplitude, and the LF leg's loss is pure conduction.

### 4.2 HF leg: IMW65R039M1H SiC (Q14, Q15)

- **Voltage.** 650 V against a 260 V bus maximum (300 V OV trip): 2.5x margin. Rev B bypasses each end of the
  leg with a 100 nF / 630 V right under the pins (C62, C61), HVP on In2 and HVN on In1 under the leg: about 25
  and 50 mm2 of board loop, but the two TO-247 packages add 15 to 20 nH **[A19]**, so about 24 nH in all. At
  the 4 kW surge (about 50 A, 15 ns fall **[A20]**: 3.3 A/ns) that is 80 V, so 340 V at 260 V (52 %); 420 V
  at the 300 V trip with a 10 ns edge (65 %). docs/review.md section 4.2.
- **Conduction.** 16.7 A rms flows through one of the two HF FETs at all times. Rds(on) is 55 mOhm at
  Tj 100 C **[A1]**. Rated: 16.7^2 x 0.055 = 15.3 W for the leg. At 1 kW: 3.5 W.
- **Switching.** Eon + Eoff is about 40 uJ at 230 V and 12 A **[A8]**, at an average |i| of 15 A rated:
  about 2.8 W. At 1 kW: about 1.4 W. No reverse-recovery loss, because SiC body-diode Qrr is negligible.
- **Gate drive.** +18 / -2.5 V from an MGJ2D151802SC. The negative turn-off voltage stops Miller turn-on at
  50 V/ns.

### 4.3 LF leg: IPW60R018CFD7 (Q16, Q17)

- **Voltage.** 600 V against 260 V. Own bypass at each end of the leg since rev B (C104, C105); it commutates
  near zero current, so the overshoot is about 17 V (10 A in 15 ns x 24 nH).
- **Conduction.** 27 mOhm hot, so 16.7^2 x 0.027 = 7.5 W rated and 1.9 W at 1 kW.
- **Why CFD7.** At each zero crossing, the body diode of the leg that is turning off carries the reactive
  current for the dead time. CFD7's fast, avalanche-rugged diode survives that; a C7/P7 superjunction's
  recovery charge of about 10 uC does not.
- **Zero-crossing sequence.** The LF leg commutates while the HF leg sits at d = 0 or 1, with the inductor
  current near zero.

### 4.4 Output inductor Lout: 367 uH (off-board, J11 to J12)

- **Core and turns.** 39 turns of 2 x AWG15 in parallel on two stacked 57.2 mm 60u MPP toroids:
  AL = 2 x 121 = 242 nH/T^2, so 39^2 x 242 = 368 uH at zero bias.
- **Roll-off (soft, no hard saturation)** **[A7]**:

  | Point | Current | H | Permeability left | L |
  |---|---|---|---|---|
  | Rated peak | 23.6 A | 0.4 x pi x 39 x 23.6 / 14.3 = 81 Oe | 62 % | 228 uH |
  | Surge peak | 47 A | 161 Oe | 32 % | 117 uH |
  | Current-limit trip | 62 A | 212 Oe | 22 % | 81 uH |

- **Ripple.** dI = V_bus x d(1 - d) / (L x fsw), at its maximum where v = 115 V (d = 0.5).
  - Rated: i = 16 A there, so L = 290 uH and dI = 230 x 0.25 / (290u x 40k) = 5.0 A pp.
  - Surge: L = 150 uH, dI = 9.6 A pp.
  - At the 62 A trip: 17.7 A pp. The comparator still terminates the cycle: di/dt = (230 - 170) / 81 uH =
    0.74 A/us, so 200 ns of delay overshoots by 0.15 A.
- **Winding.** 2 x AWG15 = 3.3 mm^2, so J = 5.0 A/mm^2. Two layers on the 26.4 mm ID; MLT about 0.10 m,
  3.9 m of wire. R = 20 mOhm at 20 C, 25 mOhm at 80 C.
- **Loss.** Copper: 7.0 W rated, 1.7 W at 1 kW. Core: 40 mT peak ripple at 40 kHz, about 10 mW/cm^3 x 57 cm^3,
  so 0.6 to 0.9 W **[A9]**, nearly constant with load.

### 4.5 Output capacitor and filter corner

2 x 3.3 uF X2 polypropylene (TDK B32924) = 6.6 uF from LINE_F to SW_LF.

- **Corner.** f0 = 1 / (2 x pi x sqrt(367u x 6.6u)) = 3.23 kHz at no load, 4.1 kHz at rated peak (L = 228 uH).
- **Attenuation at 40 kHz.** (40 / 4.1)^2 = 95, so 39.6 dB.
- **Switching ripple on the output.** dV = dI / (8 x f x C) = 5 / (8 x 40k x 6.6u) = 2.4 V pp (0.7 % of
  120 V). It is far above the 50th harmonic, so outside the THD band.
- **Reactive current.** 120 x 377 x 6.6u = 0.30 A (36 var), which is negligible.

The LC resonance is damped actively by the inner current loop (section 5.3); there is no lossy damping resistor.

### 4.6 Output disconnect and sensing

**Relays.** Two 30 A relays (Songle SLA-12VDC-SL-A) break line and neutral (SAFE-3). The coils run from
15.8 V: 100 % for 100 ms, then about 38 % PWM. Each coil then holds at about 6 V, half its 12 V nominal and
well above its 1.2 V drop-out: (0.38 x 15.8)^2 / 160 = 0.22 W each.

**Output current.** An ACS758 (U11) sits in series between Lout and LINE_F, upstream of the capacitors, so it
measures the inductor current. It is the inner-loop and cycle-by-cycle sensor. Its isolation (4.8 kV rms
test, basic) is part of the barrier. Its IP+ tab is on LINE_F and IP- on LOUT_A (swapped against rev A so the
LINE_F tab faces K1 in the pour layout): current into the load reads below the 1.65 V zero, and the firmware
inverts the sign.

**Voltages.** Two AMC3330 isolated amplifiers measure the bus (HVP x 9.1k / 3009.1k = HVP / 331: 0.70 V at
230 V, 0.91 V at the 300 V trip) and the output ((LINE_F - SW_LF) / 301: +-0.56 V at 170 V peak). Both
dividers use 3 x 1M 1206 for creepage and voltage rating.

## 5. Control

All control runs on one STM32G474RET6 at 170 MHz from an 8 MHz crystal. A crystal is needed because the
internal HSI is only +-1 %, and PWR-4 asks for 60 Hz +-0.1 %.

### 5.1 PWM

The HRTIM has 184 ps resolution (32 x 170 MHz).

- Timer A (PA8/PA9 = CHA1/CHA2) and timer B (PA10/PA11 = CHB1/CHB2): the two PSFB legs, with the phase shift
  set by a compare.
- Timer C (PB12/PB13 = CHC1/CHC2): the HF leg.
- Timer D (PB14/PB15 = CHD1/CHD2): the LF leg.

Rev A's text said timers E and F for PB12 to PB15. That was wrong: on the STM32G474 the HRTIM outputs on
PB12 to PB15 are timers C and D (alternate function 13); timer E is on PC8/PC9 and timer F on PC6/PC7 (left
unused here). The pins and the schematic were right, only the timer names were wrong (docs/review.md item 5).

**SPWM.** It is regenerated every 40 kHz cycle from a 60 Hz phase accumulator. The duty is
d = v_ref(t) / V_bus(t), with V_bus measured every cycle. This bus-voltage feedforward is essential: without it,
the 20 V pp 120 Hz bus ripple multiplies into the output and creates about 4 % 3rd harmonic.

**Dead-time compensation.** 150 ns of dead time at 40 kHz is 0.6 % of the period. It is added back with the
sign of the measured inductor current.

### 5.2 Stage 1 loop (bus voltage)

**Inner loop: peak current mode.** The CT on T1's secondary lead (1:100, BAT54S full-wave, 10 ohm 1206 burden:
0.06 W rated, 0.24 W in the 4 kW surge) feeds COMP4 (PB0).
Its scale is 0.1 V per secondary amp, or 14.8 mV per primary amp (10 ohm / 100 / 6.75). COMP4 compares it
against DAC3, which carries slope compensation. The comparator also gives symmetric volt-seconds (no flux walk)
and a cycle-by-cycle primary limit of 150 A (2.2 V). That limit sits above the 126 A peak at a 4 kW surge from
44 V: 6.75 x (18 A + 0.65 A ripple).

**Outer loop: bus voltage.** About 10 Hz crossover, with a 120 Hz notch so the bus loop doesn't try to
follow the 120 Hz energy ripple. That keeps the battery current flat (PWR-8: less than 10 % ripple).

**Load-power feedforward.** P = avg(v x i) from the inverter side is fed forward, so a 0 to 4 kW step moves
the bus by less than 25 V.

### 5.3 Stage 2 loops (output voltage)

**Inner loop: inductor current.** Proportional, with about 4 kHz crossover on IOUT (ADC at 80 kS/s, sampled
at the PWM centre). It damps the LC resonance.

**Outer loop: output voltage.**

- Proportional-resonant at 60 Hz (zero steady-state error on amplitude and phase).
- Resonant terms at the 3rd, 5th, 7th and 9th harmonics, to reject harmonic currents from rectifier loads.
- About 500 Hz crossover.

**THD budget at 2 kW resistive** **[A10]**:

| Error source | Remaining after compensation |
|---|---|
| Dead time | 0.8 % |
| Bus ripple (feedforward) | 0.5 % |
| Zero-crossing transition | 0.7 % |
| Sensor and ADC nonlinearity | 0.3 % |
| **Root sum square** | **1.2 %**, against the 3 % limit |

### 5.4 Protections

| Function | Sensor | Action |
|---|---|---|
| Overload 110 / 150 / 200 % | P = avg(v x i), I rms | timed (60 / 10 / 5 s), shutdown, 3 retries after 30 s |
| Short circuit | IOUT on COMP1 | cycle-by-cycle at 62 A; output below 30 V for 200 ms: shutdown |
| PSFB overcurrent | CS_PSFB on COMP4 | cycle-by-cycle at 150 A primary |
| Over-temperature | NTCs on the primary FET block, HV heatsink and T1 | derate 100 % to 0 % from 75 to 90 C heatsink, trip at 95 C, restart below 70 C; T1 trip at 110 C |
| Low battery | VBAT_S (200k / 10k) | 44.0 V for 10 s, or 40.0 V at once; reconnect at 50.0 V stable for 30 s (all configurable) |
| Battery overvoltage | VBAT_S | above 60 V off, restart below 58 V |
| Bus overvoltage | VBUS | 300 V: both stages off |
| DC ripple | IIN and VBUS ripple | derate when the 120 Hz battery current exceeds 25 % or the bus ripple exceeds 50 V pp |
| Reverse polarity | hardware (Q1/Q2) | no current, nothing to do |
| Isolated amplifier fault | AMC3330 DIAG | shutdown |

The comparators act on the HRTIM fault inputs in hardware (less than 100 ns). The firmware only decides
retries and restarts.

### 5.5 Soft start

1. **Battery connection.** The bank charges through the 47 ohm precharge, and the aux supplies start.
2. **Battery switch.** The MCU closes Q3/Q4.
3. **Bus ramp.** The PSFB ramps the bus 0 to 230 V over 300 ms, with the peak-current reference ramped too.
4. **Output ramp.** The output relays close at 0 V. The output then ramps from 0 to 120 V over 500 ms,
   starting at a zero crossing. Loads see no inrush beyond their own (PROT-8).

### 5.6 Search mode (load detection)

**While sleeping.**

- Gate supplies (GD_EN) and sensors (SNS_EN_N) are off.
- The MCU is in Stop mode with LPTIM wake-up.
- The bus is held near 230 V by PSFB bursts. They are only needed every few seconds: the bleeder takes
  0.26 W.
- The output relays are held at the lowest PWM that keeps them closed **[A11]**.

**Each pulse (every 1 s).**

1. Enable +15V_GD and +3V3_SNS, then wait 15 ms for the MGJ2s and the AMC3330s to settle.
2. Output 2 cycles (33 ms) at 120 V.
3. Compute the real power P = avg(v x i) over those cycles.

**How the measurement works.** The ACS758 has an offset and the X2 capacitors draw a reactive current (0.3 A).
Both are rejected by the correlation with v. The ACS758's noise of about 0.6 A rms averages over 1333 samples
to about 17 mA, so the power resolution is about 2 W. A 1 degree phase error between the v and i paths leaks
120 x 0.3 x sin(1 degree) = 0.6 W.

**Wake-up.** The default threshold is 15 W, configurable from 5 to 50 W. Wake-up within 2 s means 2
consecutive pulses above the threshold.

**Limit.** Loads under about 5 W (a phone charger, an LED night light, a clock) will not wake the inverter,
just as on commercial units.

## 6. Loss budget

| Loss | 1000 W, 51.2 V | 2000 W, 44 V |
|---|---|---|
| Battery switch Q1 to Q4 | 1.0 | 5.6 |
| Input capacitors, ACS758, busbars and lugs | 0.8 | 3.6 |
| PSFB FETs: conduction, switching and gates | 2.1 | 7.4 |
| Lr, clamp diodes, snubber | 0.9 | 1.6 |
| T1 | 3.2 | 8.5 |
| Rectifier diodes | 10.6 | 26.0 |
| Lo | 1.9 | 5.3 |
| Bus capacitors (ESR) | 0.6 | 1.8 |
| HF leg: conduction and switching | 4.9 | 18.1 |
| LF leg | 1.9 | 7.5 |
| Lout: copper and core | 2.5 | 7.8 |
| X2 capacitors, ACS758, relay contacts | 0.6 | 1.6 |
| Control, drivers, gate supplies, relays, fan (fan off at 1 kW) | 4.0 | 6.0 |
| **Total** | **35 W** | **101 W** |
| **Efficiency** | **96.6 %** | **95.2 %** |
| **With 20 % contingency** | **42 W: 96.0 %** | **121 W: 94.3 %** |

The 93 % target at 50 % load (PWR-7) holds with about 3 points of margin. The estimate deliberately excludes
nothing large that I know of. The riskiest items are T1 proximity loss **[A4]** and the SiC switching energy at
40 kHz **[A8]**. Measure them first (test plan, steps 6 and 9).

## 7. Idle and search budgets (51.2 V)

**Idle: inverting, 120 V out, no load (PWR-2).**

| Subsystem | W |
|---|---|
| LM5164 x 2, conversion loss at about 2 W out | 0.40 |
| MCU at 170 MHz, HRTIM, ADCs, LEDs | 0.30 |
| UCC21520 x 4, quiescent and HF-leg gate charge | 0.25 |
| MGJ2D151802SC x 3, near no load (0.30 W each) | 0.90 |
| Sensors: 2 x AMC3330, 2 x ACS758 | 0.26 |
| Dividers, NTCs, pull-ups | 0.05 |
| Battery-switch LED drive (VOM1271 x 2, 8.8 mA from +15V, with converter loss) | 0.16 |
| Cooling fan | 0.00 (off below 50 C) |
| **Aux subtotal** | **2.32** (2.52 with converter margin) |
| Relays at the economy duty | 0.45 |
| Lout core loss (40 kHz ripple at no load) | 0.90 |
| HF leg: Coss and ripple-current loss | 0.25 |
| Bus bleeder | 0.26 |
| PSFB burst operation feeding the above, its own loss | 0.40 |
| **Total** | **4.8 W**, against the 8 W limit |

**Search mode (PWR-3).**

| Subsystem | W |
|---|---|
| LM5164 x 2 in pulse-skipping, MCU in Stop 2 | 0.15 |
| Battery divider, UVLO dividers | 0.02 |
| Battery-switch LED drive (the switch stays closed) | 0.16 |
| Relays held at the minimum hold duty **[A11]** | 0.22 |
| Bleeder, plus PSFB bursts to replace it | 0.36 |
| Load-detect pulses: about 3 W for 60 ms every 1 s | 0.18 |
| **Total** | **1.09 W**, budgeted at **1.25 W**, against the 2 W limit |

**Further reductions** if the relay hold is worse than assumed: open the relays in search mode, which saves
0.22 W, but then detect the load through a 1 W, 120 V pulse transformer, as some units do. Or double the
bleeder resistance, which saves 0.13 W but stretches the discharge to 14 min.

## 8. Thermal design

### 8.1 Primary (battery-side) FET block

The twelve TOLLs (Q1 to Q13) sit on F.Cu over arrays of 0.3 mm thermal vias (about 40 per FET). An aluminium
heatsink is clamped to B.Cu through a 0.25 mm, 6 W/mK gap pad.

**Junction to heatsink** **[A12]**: R_jc 0.4 + via array 3.5 + gap pad 2.0 = about 6 K/W per FET.

**Heatsink.** It carries 13 W at rated load (7.4 W PSFB + 5.6 W switch). It is a 150 x 80 x 25 mm extrusion
at 1.2 K/W in the fan's 2 m/s airflow, so T_hs = 40 + 13 x 1.2 = 56 C.

**Junction temperatures.**

- **Rated.** PSFB FET (0.93 W): 56 + 5.6 = 62 C. Battery switch FET (1.4 W): 56 + 8.4 = 64 C.
- **Surge, 5 s at 44 V.** The thermal time constant of the junction-to-heatsink path (about 1 s) is short
  next to 5 s, so use the steady-state rise. The heatsink itself rises only 0.7 K
  (200 J into 270 J/K).
  - PSFB FET at 3.9 W: 56 + 23 = 80 C.
  - Battery switch FET at 49.5 A, 6.4 W: 56 + 38 = 94 C. Call it about 98 C with the hot Rds(on).

These are far below 150 C (ENV-1).

### 8.2 HV heatsink (Q14 to Q17, D10 to D13)

**Mounting.** The parts bolt along the top edge (y = 8 mm) to one earthed heatsink, each through a 1 mm
alumina insulator with grease: about 0.5 K/W for a TO-247 and 0.8 K/W for a TO-220.

**Heatsink.** It dissipates 52.6 W at rated load (26 diodes + 18.1 HF + 7.5 LF + 1 snubber). It must be 0.5 K/W
or better: a 200 x 100 x 40 mm extrusion with the 60 mm fan blowing along its fins **[A13]**. T_hs = 40 + 26.3
= 66 C.

| Part (rated) | Loss | R_jc + insulator | Tj |
|---|---|---|---|
| HF FET IMW65R039M1H | 9.2 W | 0.65 + 0.5 | 77 C |
| LF FET IPW60R018CFD7 | 3.8 W | 0.25 + 0.5 | 69 C |
| SiC diode IDH10G65C6 | 6.5 W | 1.4 + 0.8 | 81 C |

| Part (surge, 5 s, T_hs +1.2 K) | Loss | Tj |
|---|---|---|
| HF FET (33.3 A rms, 65 mOhm hot) | 39 W | 67.5 + 45 = 113 C |
| SiC diode (9 A average, 12.7 A rms) | 17.8 W | 67.5 + 39 = 107 C |
| LF FET | 16.6 W | 80 C |

All parts are below 150 C at surge and 125 C rated (ENV-1).

**Fan.** It is PWM-controlled from FAN_PWM: off below 50 C heatsink, full above 65 C.

**Fan failure.** Natural convection drops the heatsink to about 1.5 K/W, so a 2 kW load would push the heatsink
to 119 C. The NTC derating cuts power at 75 C, giving about 700 W without the fan. The fan is a wear part.

### 8.3 Magnetics

| Part | Loss at rated load | Cooling | Rise (assumed) |
|---|---|---|---|
| T1 | 8.5 W | in the fan's air stream | 45 K, so 85 C, under 110 C trip |
| Lo | 5.3 W | | 35 K |
| Lout | 7.8 W | | 40 K |

The thermal step of the pipeline models only the board copper and the on-board parts. It does not model the
heatsinks or the magnetics. Use the numbers above for those.

## 9. PCB layout rules

**Stackup.** JLC04161H-7628, 1.6 mm, ordered with 2 oz outer copper (MECH-1).

| Layer | Battery side | HV side |
|---|---|---|
| F.Cu | parts | parts |
| In1.Cu | GND plane, 0.21 mm under F.Cu | HVN plane |
| In2.Cu | power | power |
| B.Cu | GND fill, primary heatsink contact | HVN fill |

**Battery-side floorplan (studio.toml pins).** The power path runs down the left half in horizontal bands,
one pour region per net:

```
y   1..17   BAT+ (J1 -> U1 IP+)          VIN from U1 IP- down the left edge
y  38..79   VIN: 8 x 470 uF in two rows, TVS D1/D2
y  79..97   four VIN columns down to the high-side tabs | between them the cell caps and GND islands
y  93..107  one row of eight TOLLs at y 100: four half-bridge cells (rev B)
y 102..112  SW_A band (leg A, to J3 at its left end) | PRI_A (J4, D4, D5) | SW_B band (leg B, to J5)
y 112..146  drivers U6/U7 under the middle of each leg, GND (In1 plane + fills to the switch)
y 146..182  BAT_N (J2, Q1/Q2 drain tabs) | MID (all four sources, R8) | GND (Q3/Q4 drain tabs)
```

**PSFB half-bridge cells (rev B).** Each switch is two FETs in parallel; rev B pairs one high side with one low
side into a cell with its own bypass, four cells in all (`CELLS` in gen_pcb.py):

```
          C28 / C102 / C33 / C103        (3 x 2.2 uF per cell, 4.5 mm apart,
          C27 / C30  / C32 / C35          VIN pad left, GND pad right)
          C26 / C29  / C31 / C34
     [VIN tab ]  [GND leads]
     [ HS rot90] [LS rot270 ]   x: HS, HS + 11.95        cells at x 9.5, 34.65 (leg A), 65, 90.15 (leg B)
     [SW leads]  [SW tab    ]
     ======== SW band, F + In2 + B, y 102..112 ========  -> J3 (SW_A) / J5 (SW_B)
```

The high side's drain tab (VIN) and the low side's source leads (GND) sit side by side at the top, with the
cell's caps straight above them; the switch node joins the two at the bottom. The high-side gate pin lies in its
own SW band (GH_x runs over its source return); the low-side gate trace runs down the 2.6 mm channel between
cells over the In1 GND plane. Each low side's source copper is tied to In1 by 28 vias, each high side's VIN
column by 19 or 20, each switch-node band by 25 or 26 (`FIELDS`).

**Battery-side commutation loops.** Cap VIN pad → high-side tab → die → source leads → SW → low-side tab →
die → source leads → cap GND pad: about 11 x 13 mm, **about 119 mm2** from the pad positions (rev A 132 / 249,
rev A.1 861 / 516 mm2 in the power check). With the In1 plane 0.21 mm under it:

- Board loop: mu0 x h x l / w = 1.26 uH/m x 0.21 mm x 40 mm / 5..8 mm = 1.3 to 2 nH (call it 1.3 to 3); in free
  space the same loop would be about 9 nH.
- TOLL packages: about 1 nH each, two in the loop **[A18]**. Caps: about 1 nH each, three in parallel.
- Total: about 3.5 to 5.5 nH (11 nH with no plane credit). Section 3.2 and docs/review.md 4.1 give the
  overshoot from it.

There is no RC snubber on the PSFB legs: the local caps, Coss (ZVS), the PRI_A clamp diodes (transformer-side
ringing only) and the bulk TVS (slow surges only) are what limit the overshoot.

**HV commutation loops (rev B).** Each leg has a 100 nF / 630 V 1812 under the pins at each end: C62 at Q14's
drain and C61 at Q15's source (HF leg), C104 at Q16's drain and C105 at Q17's source (LF leg). HVP runs on In2
and HVN on In1 under the whole leg, so the forward path (F.Cu, y 8) and its return lie on top of each other:
about 25 mm2 (cap at the drain end, return on In1) and 50 mm2 (cap at the source end, return on In2) of board
loop, against about 238 mm2 (HF) and 560 mm2 (LF, which had no local cap) on rev A.1. The TO-247 packages
add 15 to 20 nH, so the loop is about 24 nH: bend the leads short. The high-side gate supplies' 0V returns on
its own net (SW_HF_K, SW_LF_K) to a 0 ohm tie at the high-side source pin (R94, R95).

**Gate loops.** U6 / U7 sit under the middle of their leg, so the gate traces are about 17 to 48 mm (one driver
for four gates). Each gate trace runs over its own source return: GH_x over SW_x, GL_x over the GND plane, and
each gate has its own 4.7 ohm at the pin; with about 15 nF Ciss the gate loop is well damped (Q about 0.14).
The TO-247 gates use the 4.7 ohm next to the pin; U9 / U10 are at the barrier, 60 to 110 mm away (open item,
docs/review.md 4.5).

**Current capacity: pours, not tracks.** Rev A routed these nets as single 1.5 mm tracks (BAT_N even changed
layer through one via): about 10 A of capacity for a 49 A net. Rev A.1 gives every high-current net its own
pour region (`REGIONS` in `hardware/gen_pcb.py`), solid pad connections, and a stitching-via grid
(1.0 / 0.5 mm vias every 3.5 mm on the battery side, 1.2 / 0.6 mm every 5 mm on the HV side) wherever the net
has copper on two or more layers. Order 2 oz outer and 1 oz inner copper.

| Net | Current, 2 kW / 4 kW 5 s | Layers | Region (min width) |
|---|---|---|---|
| BAT+ | 48.9 / 98.8 A | F, In2, B | 27 x 16 mm, J1 -> U1 |
| VIN | 48.9 / 98.8 A | F, In2, B | 11 mm strip down the left edge, then 100 x 41 mm, then four 10.6 mm columns to the high-side tabs (about 12 / 25 A each) |
| SW_A, SW_B | 51 / 104 A rms (26 / 52 A per cell) | F, In2, B | 10 mm band under each leg, to J3 / J5 at its left end |
| PRI_A | clamp diodes only (the 51 A goes lug to lug on J4's bolt) | F, In2, B | 5.2 x 44 mm between the legs |
| BAT_N, MID | 48.9 / 98.8 A | F, In2, B | 25 x 36 mm, 11 x 36 mm |
| GND | 48.9 / 98.8 A | In1 plane + F, In2, B fills | whole battery side |
| SEC_A, SEC_B | 9 / 18 A | SEC_A F + B (via field of 9 at the diodes), SEC_B F + B + In2 | 17..24 mm wide |
| RECT_P | 9 / 18 A | In2, B | 18 mm |
| HVP | 16.7 / 33.3 A | F, In2, B | 64 x 79 mm (bus capacitors) plus In2 under both legs |
| SW_HF, SW_LF | 16.7 / 33.3 A rms | F + B | about 10 mm past the gate pins on two layers |
| LOUT_A, LINE_F, AC_L, AC_N | 16.7 / 33.3 A rms | F + B | 12..21 mm |
| HVN | 16.7 / 33.3 A | In1 + B | whole HV side |

IPC-2152 puts 2 oz external copper at roughly 2.5 A per mm of width for a 20 K rise at these widths, and 1 oz
internal at about half that, so a 16 mm wide F + In2 + B stack carries about 80 A at 20 K. The 5 s surge is
shorter than the pour's thermal time constant, so it is checked at a 40 K allowance (the power-surge step).
The power-nets steps (2 kW and 4 kW) report the drop, loss and density per net; docs/review.md lists what they
found and what was done about each high finding.

**Bus bars (battery side).** Solder-mask openings (`BUSBARS` in gen_pcb.py) take tinned copper bars, 1.5 mm
thick, soldered flat: BAT+ (J1 -> U1), VIN (U1 down the left edge), BAT_N and MID (along the battery switch).
Rev B has no SW_A / SW_B bars: the three-layer band carries them, and a bar's keepout would push the gate traces
and via fields out of it. GND has no bar: the In1 plane and the F, In2 and B fills carry it.
Each opening has an F.Cu keepout under it so no other net's track can sit under the bar. The HV side has no
openings: its pours carry 33 A for 5 s without bars, and it stays fully coated.

**Isolation barrier.** A copper-free strip at x = 117.3 to 123.7 mm (6.4 mm) on all four layers, enforced by
keepout rule areas (no track, via or fill). Only the isolating parts straddle it:

- UCC21520 (U9, U10) and AMC3330 (U8, U12): 8 mm package creepage.
- ACS758 (U11): its primary conductor is on the HV side.
- MGJ2D151802SC (PS1 to PS3).
- The output relays K1 and K2: coil pads on the battery side, contact pads on the HV side, 10.2 mm of copper
  gap across the strip. The relay's own coil-to-contact insulation is part of the barrier.

`hardware/gen_pcb.py` places the parts in two optimizer passes:

1. **HV domain.** Every part connected to HVN through non-isolating parts, kept right of the strip.
2. **Battery side.** Everything else, kept left of the strip.

The script stops the build if any part lands on the wrong side.

Between the two MGJ2 pin rows the strip narrows to x = 118.1 to 123.6 (5.6 mm pin gap). The barrier is
reinforced (IEC 60664-1, 320 V working, PD2, material group III: 6.4 mm) everywhere except at the MGJ2s, where
it is basic. That is why **the battery negative must be bonded to the chassis and PE** (section 12 and the
safety section): basic insulation plus a protective earth is a valid class-I construction.

**Creepage (IPC-2221B Table 6-1).** The creepage step now runs at condition B4 (external conductors with a
permanent polymer coating), because **the whole board, both sides, is conformal-coated** after assembly (an
acrylic or urethane coat to IPC-CC-830, about 50 um): 0.13 mm up to 100 V, 0.4 mm for 151 to 300 V and 0.8 mm for
301 to 500 V. The HV class uses 1.0 mm, the HV pours 1.0 mm, the battery-side classes 0.2 to 0.3 mm. Masked off
before coating: the bolt pads (J1 to J15, H1 to H4), the bus-bar openings, the headers and the heatsink contact
areas. Under B2 (uncoated) rev A had 31 high findings: battery-side nets at 0.2 to 0.43 mm (B2 asks 0.6 mm from
31 V up) and AC_L / AC_N to PE at 1.02 mm (B2 asks 1.25 mm); all of them pass B4, which is why the coat is
mandatory (SAFE-3) and is now an assembly step, not an option.

**HV divider resistors.** Three 1206 in series (3 x 1M), so each sees at most 87 V and the string is about
9 mm long.

**Sense routing.** CS_PSFB, IIN and the AMC3330 outputs run as differential pairs over unbroken GND, away from
SW_A and SW_B.

## 10. Parts that must not be substituted

| Part | Why a cheaper look-alike breaks it |
|---|---|
| IPT015N10N5 (genuine Infineon) | LCSC lists TOKMAS/HXY parts with the same name: different dies, Rds(on) 2 to 3x, unknown SOA and avalanche rating. Paralleled FETs need matched Vth and Rds(on). A weak die takes the current and fails first. |
| IMW65R039M1H (SiC) | The HF leg hard-switches 230 V at 40 kHz with the body diode commutating. A silicon superjunction FET here has a Qrr of microcoulombs: shoot-through-like recovery loss of tens of watts, then destruction. |
| IPW60R018CFD7 | Needs the CFD7 fast, rugged body diode for the LF-leg commutation (section 4.3). C7/P7 parts fail on hard commutation of their diode. |
| IDH10G65C6 (any 650 V 10 A SiC Schottky with Vf <= 1.5 V) | Silicon ultrafast diodes: 30 to 50 ns recovery at 100 kHz and 390 V adds about 10 W and a ringing snubber can't tame. |
| UCC21520DW | It is part of the reinforced barrier (5.7 kV rms, 8 mm creepage) and has the 100 V/ns CMTI the SiC leg needs. A 2.5 kV or narrow-body driver breaks the barrier. |
| AMC3330DWER | Isolation, plus its built-in isolated supply: no HV-side regulator needed. |
| ACS758LCB-100B (Allegro) | The JSMSEMI copy has a 1.5 mOhm conductor (15x the loss and heat at 50 A) and no documented isolation. |
| MGJ2D151802SC (Murata) | 5.2 kV DC isolation, partial-discharge tested, about 3 pF coupling (CMTI). Pin-compatible clones (the LCSC stock line) are fine for the bench only. |
| Nichicon LGW 470 uF / 400 V (105 C, 2.85 A) | An 85 C or general-purpose capacitor cooks at 2 A of 120 Hz ripple. When a bus capacitor dies, the bus ripple jumps and the inverter derates or the HF leg fails. |
| Rubycon ZLH 470 uF / 100 V | Low ESR, high ripple current. A standard-ESR part overheats from 22 A of PSFB input ripple. |
| TDK B32924 X2 3.3 uF | It sits across the 120 V output. Only a safety-rated, self-healing X2 film is allowed there. |
| 5.0SMDJ60A (5 kW) | A 600 W SMBJ60A doesn't survive a load dump from the battery wiring inductance. |
| 47 ohm 5 W wirewound or cement | 6.4 J per battery connection. A metal-film 5 W resistor cracks after a few. |
| Ferrite N97 or equivalent (PC95, 3C95) | A generic ferrite (unknown loss at 100 C) can run into thermal runaway in T1. |
| 60u MPP or Kool Mu 57 mm cores | Iron-powder (-26 or -52 mix) cores have 5 to 10x the core loss at 40 kHz: +5 W idle and a hot Lout. |

## 11. BOM and one-off cost

The board BOM with LCSC numbers is generated by the schematic step (`bom.csv`) and priced by the cost step.
One-off estimate, December 2026 **[A14]**:

| Item | USD |
|---|---|
| 12 x IPT015N10N5 | 55 |
| 2 x IMW65R039M1H, 2 x IPW60R018CFD7 | 52 |
| 4 x IDH10G65C6 | 12 |
| 4 x UCC21520DW, 2 x AMC3330, 2 x ACS758 | 38 |
| 3 x MGJ2D151802SC (genuine) | 45 |
| STM32G474, 2 x LM5164, crystal, logic | 14 |
| Bus capacitors (3 x 470 uF / 400 V), input capacitors (8 x 470 uF / 100 V), films, X2 | 40 |
| Relays, TVS, passives, connectors | 20 |
| PCB, 4-layer 2 oz 258 x 204 mm (share of 5) plus JLCPCB assembly | 85 |
| T1: E65 N97 pair, bobbin, foil, Litz | 30 |
| Lo, Lout: 3 x 57 mm MPP cores, magnet wire | 50 |
| Lr, current transformer, NTCs, lugs, bus bars | 15 |
| 2 heatsinks, 60 mm fan, insulators, gap pad | 40 |
| **Total** | **about 496** (+-20 %) |

This is about 10 % over the 450 USD target, so **COST-1 is recorded as failed** in requirements.toml (not left
open). The bus bars and the 2 oz board are in the lines above. Ways to get under it in rev B:

- Kool Mu instead of MPP for Lo and Lout: -20 USD, about +0.3 W idle.
- EVISUN gate supplies for the prototype only: -30 USD.
- Shared PCB panel at 10 boards: -25 USD.

The enclosure and the external 150 A class-T fuse and disconnect are not included.

## 12. Honest limits against a commercial unit (e.g. Victron Phoenix / MultiPlus)

- **Surge.** A 60 Hz toroid unit can deliver 2 to 3x rated power for seconds and very high currents for
  milliseconds. This design stops at 2x for 5 s and a 62 A peak. Hard-starting loads (a well pump, an air
  compressor) or large inrush (a microwave transformer) may trip it.
- **Breakers.** A 20 A breaker's magnetic trip needs 100 to 200 A, which this inverter can't deliver. A
  downstream short makes the inverter shut down, but the breaker won't trip. Selectivity is lost.
- **No certification.** It is not tested to UL 458 / UL 1741 / CSA C22.2 No. 107.1 or IEC 62109-1. There is no
  EMC filter on the DC input or the AC output: emissions are unknown and will likely fail FCC Part 15B / CISPR 11
  without a filter. Expect AM-radio interference.
- **No charger, no transfer switch, no grid or generator input, no parallel or 3-phase operation, no ground
  fault (GFCI) protection.** Back-feeding the output from the grid or a generator destroys the bridge.
- **Battery integration.** No BMS communication (CAN / VE.Bus). The low-voltage cutoff uses terminal voltage
  only, with no state-of-charge estimation.
- **Efficiency at full load.** The diode rectifier costs about 1.3 points at 2 kW. Victron's HF units use
  synchronous rectification.
- **Firmware maturity.** None of the control above is field-proven yet. Commercial units have years of
  corner-case fixes: motor regeneration, half-wave loads, cold start at -20 C. The firmware is not part of
  rev A's sources.
- **Reliability.** The electrolytic capacitor life (34 000 h at 70 C) and the fan are the wear parts. Victron
  designs for 10+ years in an enclosure; this design is not yet characterised in an enclosure.

## 13. Assumptions

| # | Assumption | How to check |
|---|---|---|
| A1 | Rds(on) at 100 C = 1.6x (Si) or 1.4x (SiC) the 25 C value | datasheet curves; measure Vds(on) on the bench |
| A2 | Co(er) of IPT015N10N5 about 2.5 nF at 50 V | datasheet; ZVS seen on the scope |
| A3 | N97 Steinmetz alpha 1.4, beta 2.5 from the TDK curves | T1 temperature rise at no load |
| A4 | T1 primary R_ac 1.5 mOhm with a P-S-P interleave | measure R_ac at 50 kHz with an LCR meter |
| A5 | T1 insulation system meets reinforced (3 layers of tape, triple-insulated wire, 6.4 mm margins) | hipot T1 alone at 4 kV |
| A6 | SiC diode Vf = 0.9 V + 0.06 ohm x I at 100 C | datasheet |
| A7 | 60u MPP 57 mm: AL about 121 nH/T^2, roll-off 85 % at 46 Oe, 62 % at 81, 32 % at 161 | measure L against DC bias with a DC supply and an LCR meter |
| A8 | SiC Eon + Eoff about 40 uJ at 230 V and 12 A with 4.7 ohm / -2.5 V | double-pulse test |
| A9 | Lout core loss 0.6 to 0.9 W at no load | no-load input power with the PSFB fed externally |
| A10 | THD contributions in section 5.3 | power analyser |
| A11 | SLA relay holds at about 30 % of 15.8 V | bench, with vibration |
| A12 | Thermal via array about 3.5 K/W per TOLL | IR camera at a known loss |
| A13 | HV heatsink 0.5 K/W with the 60 mm fan | thermocouple, step load |
| A14 | Prices from LCSC, Mouser and DigiKey, single quantity, December 2026 | the cost step |
| A15 | VOM1271: about 8 V open circuit and 15 uA short circuit per device at 10 mA, roughly proportional to the LED current; built-in turn-off discharges 50 nF in milliseconds | measure SW_G and its rise time (test plan step 2) |
| A16 | Datasheet figures quoted from memory in docs/review.md (marked there) | re-read each datasheet before the rev-A.1 order |
| A17 | PSFB turn-off current fall time 20 ns typical, 10 ns fastest (4.7 ohm, 6 A sink, about 15 nF Ciss) | double-pulse test, test plan 3a |
| A18 | TOLL package about 1 nH in the commutation loop; 1210 cap ESL about 1 nH | double-pulse ring frequency with Coss: L = 1 / ((2 pi f)^2 C) |
| A19 | TO-247-3 about 7 to 10 nH per package in the loop, leads bent short | ring frequency on SW_HF at turn-off |
| A20 | SiC turn-off current fall about 15 ns at 4.7 ohm / -2.5 V | double-pulse test on the HF leg |
| A21 | Rev B loop areas computed from pad positions (about 119 mm2 per PSFB cell, 25 / 50 mm2 per HV cap) | the studio power report on the routed board (PSFB); the HV legs are not measured by the check |
