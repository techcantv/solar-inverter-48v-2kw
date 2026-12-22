# Design review: rev A against the datasheets, rev B switching loops

The rev-A board passed every gating check (ERC, DRC, DFM, DFA), but a datasheet review found it could not work.
This file lists what that review found, what was changed (rev A.1, same board outline), and every bias,
pull-down, timing and divider resistor rechecked the same way, with the numbers. Section 4 is rev B: the
switching loops that rev A.1's floorplan made worse, and the copper the power check still found.

**No board of any revision has been built or powered.** A person experienced with mains-voltage power
electronics must review the design before it is ordered or powered (section 4).

**Where the datasheet figures come from.** The web was not reachable from the design session, so the PDFs were
not reopened. Figures marked **(R)** are from the reviewer's notes. Figures marked **(M)** are quoted from memory
of the datasheet and must be checked against the PDF before the rev-A.1 order (assumption A16). Everything else
is arithmetic on the schematic values.

## 1. Findings from the review and their fixes

### 1.1 The battery switch never closed (fixed)

**Rev A.** U2/U3 (VOM1271) in series, LED string at (15.8 - 2.6) / 2.2k = 6 mA: about 8 uA out (15 uA typical
at 10 mA **(R)**). SW_G was loaded by the four 10k gate-source resistors of Q1 to Q4 (R5, R7, R9, R11), 2.5k in
parallel: 8 uA x 2.5k = 0.02 V. Q1 to Q4 never turned on, and the whole load current would have gone through
the 47 ohm precharge resistor (2 kW: 48 A, far beyond its 5 W).

**Rev A.1** (`hardware/gen_sch.py`, battery switch group):

| Part | Rev A | Rev A.1 | Why |
|---|---|---|---|
| Gate pull-downs on Q1..Q4 | 4 x 10k | none (`fet_with_gate(..., pulldown=False)`) | a microamp source cannot drive 2.5k |
| Gate hold-off | - | R11 10M SW_G -> MID (0603, C7250) | 1.3 uA at 13 V: 10 % of the drive; holds the gates off with no driver |
| LED resistor | 2.2k 0603 | R9 1.5k 1206 (C26030) | (15.8 - 2 x 1.3) / 1.5k = 8.8 mA; 0.12 W in the resistor (1206: 0.25 W) |

**Numbers with the new values.**

- Output current: 15 uA x 8.8 / 10 = 13 uA typical **(R)**, proportional to the LED current **(M)**.
- Gate voltage: two cells of about 8 V open circuit each **(M)**, clamped by D3 (BZT52C15, conducts from about
  13 V at microamps): **SW_G = 13 to 14 V**. IPT015N10N5 Rds(on) is specified at 10 V, Vgs max +-20 V **(M)**.
- Turn-on: Qg about 250 nC per FET to 13 V (211 nC at 10 V, as used in theory 3.2), 4 FETs = 1.0 uC. Net
  charging current 13 - 1.3 = 11.7 uA. **t_on = 85 ms typical**, 200 ms allowed for the falling current near the
  open-circuit voltage. Vth (about 3 V, 0.2 uC) after about 20 ms. The switch closes after precharge, with no
  voltage across it.
- Turn-off: the VOM1271's built-in turn-off circuit **(M)**: milliseconds at 45 to 60 nF of gate capacitance
  (scaled, not measured). Without it, 10M alone: 10M x 60 nF x ln(13 / 2.5) = **1.0 s**. The firmware only
  opens the switch at zero current (safety rule 9).
- Cost in idle and search: 15.8 V x 8.8 mA = 0.14 W, 0.16 W from the battery. Added to theory section 7
  (idle 4.8 W, search 1.09 W).

### 1.2 The LM5164s ran at 40 kHz (fixed)

LM5164 COT: **RON(k) = VOUT x 2500 / FSW(kHz)** **(R)**.

| Rail | Rev A RON | Rev A FSW | Rev A.1 RON | Rev A.1 FSW | Ton at 58.4 V | Inductor ripple at 58.4 V |
|---|---|---|---|---|---|---|
| +15V (15.8 V) | 1M | 39.5 kHz | R14 120k (C25808) | 329 kHz | 822 ns | 0.35 A pp, 100 uH |
| +3V3 (3.34 V) | 220k | 38 kHz | R20 27k (C22967) | 309 kHz | 185 ns | 0.22 A pp, 47 uH |

At rev A's 40 kHz the ripple was 8x larger (2.8 A pp on +15V): the peaks reached the 1.5 A current limit
**(R)**. Rev A.1 peaks: 0.68 A (+15V at 0.5 A) and 0.26 A (+3V3). Minimum on-time 50 ns **(M)**: 185 ns
is 3.7x that.

Ripple injection rechecked at the new frequency (theory 3.10): +15V Rr raised from 100k to **200k** (R17):
53 mV pp at RIP15, about 45 mV at FB, VOUT lifted to about 16.1 V by the valley regulation. +3V3 Rr 100k:
31 mV pp. Both above the 20 mV a COT comparator needs **(M)**, and the +15V rail stays inside the MGJ2's
13.5 to 16.5 V input **(M)**.

### 1.3 The 50 A nets were single 1.5 mm tracks (fixed)

Theory section 9 asked for 30 mm pours on several layers, but `gen_pcb.py` poured only GND and HVN. The router
gave BAT+, BAT_N, VIN... a 1.5 mm Power-class track, and BAT_N changed layer through a single 1.0 / 0.5 mm via
(about 3 A of capacity).

Rev A.1: a new floorplan (studio.toml pins) puts each high-current net's pads in one region, and
`gen_pcb.py` pours every one of BAT+, BAT_N, VIN, MID, SW_A, SW_B, PRI_A, SEC_A, SEC_B, RECT_P, HVP, SW_HF,
LOUT_A, LINE_F, SW_LF, AC_L, AC_N (and PE around its three bolt holes) on two or three layers with solid pad
connections, plus 1004 stitching vias on the placement-only build (the routed board gets a few less where
tracks pass). The battery-side 50 A paths get solder-mask openings for 1.5 mm tinned bus bars (BAT+, VIN, SW_A,
SW_B, BAT_N, MID), each with an F.Cu no-track area 0.6 mm wider than the opening so no other net sits under a
bar (GND has no bar: the In1 plane plus three fills carry it, and a GND strip blocked MCU signals). The region table,
widths and currents are in theory section 9.

Also found while doing it: the zone filler's island removal dropped whole pours when the board's connectivity
had not been built before the fill. `pours()` now builds it first; without that line, VIN, HVP and HVN were
saved empty.

### 1.4 Power nets and creepage steps (fixed or explained)

**Power nets.** The step's config in the build was the template's (VIN 0.1 A at 12 V; the "0.5 A" the
reviewer saw) because it had not rerun after studio.toml changed. Its 14 high findings were with those
currents on rev A's tracks. Rev A.1 sets the real currents in studio.toml (2 kW at 44 V: 48.9 A battery path,
51 A rms switch nodes, 9 A secondary, 16.7 A HV and AC) and adds a second step, **Power nets 4 kW**
(`hardware/power_surge.json`: 98.8 / 104 / 18 / 33.3 A, 40 K allowed for 5 s). Both steps now gate the build
(`ok_when = ["high == 0"]`), so every high finding on the rev-A.1 board either gets fixed or gets a waiver in the
step with its reason, listed in the table below as the routed board reports them.

| Step | Finding | Action |
|---|---|---|
| Power nets 2 kW | (the routed rev-A.1 board's report) | each fixed in layout or waived with its reason here |
| Power nets 4 kW | (the routed rev-A.1 board's report) | each fixed in layout or waived with its reason here |

**Creepage.** The 31 high findings were all under IPC-2221B B2 (uncoated): battery-side nets of 31 to 60 V at
0.2 to 0.43 mm (B2 asks 0.6 mm) and AC_L / AC_N to PE at 1.02 mm (B2 asks 1.25 mm for 151 to 300 V). The board
was always meant to be conformal-coated; that is now explicit: the **whole board, both sides**, is coated
(safety rule 7), and the step runs under **B4** (coated: 0.13 mm up to 100 V, 0.4 mm for 151 to 300 V, 0.8 mm
for 301 to 500 V) with `ok_when = ["high == 0"]`. All 31 pairs pass B4 with margin (0.2 mm against 0.13 mm,
1.02 mm against 0.4 mm). The HV nets keep 1.0 mm (HV class and HV pours), above B4's 0.8 mm for 500 V.

### 1.5 HRTIM timers on PB12 to PB15 (text fixed)

Theory 5.1 said timers E (PB12/PB13) and F (PB14/PB15). On the STM32G474, PB12/PB13/PB14/PB15 carry
HRTIM1_CHC1/CHC2/CHD1/CHD2 on alternate function 13 **(M)**: **timers C and D**. Timer E is on PC8/PC9 and
timer F on PC6/PC7 **(M)**, both unused. The schematic pins were already right; only the text was wrong. The PSFB
legs on PA8 to PA11 are timers A and B (CHA1/CHA2/CHB1/CHB2) **(M)**. Also checked: CS_PSFB on PB0 = COMP4_INP
and IOUT on PB1 = COMP1_INP **(M)**.

### 1.6 COST-1 (recorded as failed)

The estimate is about 496 USD against 450 (theory section 11). requirements.toml now has `status = "failed"`
with the measured estimate, instead of leaving it open.

## 2. Every other bias, pull-down, timing and divider resistor

Refs are from the rev-A.1 BOM. "OK" means the value meets the datasheet condition with the margin shown.

### 2.1 Gate drivers (UCC21520DW: U6, U7, U9, U10)

| Resistor | Value | Check | Result |
|---|---|---|---|
| DT (R40, R42, R65, R66) | 2.2k to GND | t_DT = 10 ns/kohm x R_DT, valid 1.7k to 100k **(M)** | 22 ns hardware floor under the HRTIM's 80 to 200 ns. OK |
| DRV_DIS pull-up (DRV_DIS -> +3V3) | 10k | DIS active high, internal pull-down (about 200k) **(M)**; VIH 0.7 x VCCI = 2.3 V **(M)** | 3.3 x 200 / 210 = 3.1 V: drivers disabled until the MCU pulls low. OK |
| Gate resistors | 4.7 ohm per FET | source 4 A / sink 6 A peak **(M)** | two FETs per output: 15.8 / (4.7 + ~1) / 2 in parallel = 5.5 A demand, the driver limits at 4 A: slightly slower edges, no overstress. OK |
| Gate-source (PSFB, HV legs) | 10k | driver sources amps | 1.6 mA at 15.8 V, negligible. OK (removed only on the battery switch, 1.1) |
| Bootstrap (R41, R43) | 10 ohm + ES1D | peak charge current | 15.8 / 10 = 1.6 A into 10 uF: fine for ES1D (1 A avg, 30 A surge **(M)**). OK |
| VDD | +15V (16.1 V) low side; MGJ2 +18 / -2.5 = 20.5 V HV side | VDD max 25 V, UVLO about 8 V **(M)** | OK |

### 2.2 Aux supplies (LM5164: U4, U5)

| Resistor | Value | Check | Result |
|---|---|---|---|
| RON (R14, R20) | 120k, 27k | RON = VOUT x 2500 / FSW **(R)** | 329 / 309 kHz (section 1.2). Fixed |
| FB (R16 / +15V, R22 / +3V3) | 100k / 8.2k, 100k / 56k | VFB = 1.2 V **(M)** | 15.83 V, 3.34 V. OK |
| EN/UVLO (R12/R13, R18/R19) | 1M / 51k | EN rising threshold about 1.55 V **(M)** | 1.55 x (1 + 1000 / 51) = 31.9 V start, well under the 44 V cutoff. OK |
| Ripple injection Rr | 200k (+15V), 100k (+3V3) | 20 to 50 mV at FB **(M)** | 45 mV and 31 mV (section 1.2). +15V fixed |

### 2.3 Battery side sensing and switching

| Resistor | Value | Check | Result |
|---|---|---|---|
| VBAT divider (R2 / R3) | 200k / 10k | ADC full scale 3.3 V | 60 V -> 2.86 V, 63 V full scale. 0.29 mA, 16 mW. OK |
| IIN filter (R1, C) | 1k, 2.2 nF | ACS758 output drive, ADC sampling | 72 kHz corner. OK |
| ACS758 (U1, U11) at 3.3 V | - | supply range 3.0 to 5.5 V and ratiometric output **(M)**; sensitivity 20 mV/A at 5 V **(M)** | 13.2 mV/A, zero 1.65 V, +-100 A -> 0.33 to 2.97 V. **Verify the supply range in the PDF**: if the part is 4.5 to 5.5 V only, the sensors need a 5 V rail |
| SW_EN pull-down (R10) | 100k | Q5 (AO3400A) off by default | 0 V while the MCU resets: battery switch stays open. OK |
| GDSW divider (+15V / GDSW_G / GDSW_N) | 10k / 10k, AO3401A Vgs max +-12 V **(M)** | Vgs = -15.8 / 2 = -7.9 V on, 0 V off | OK |
| SNS_EN_N pull-up | 100k to +3V3 | AO3401A Vgs -3.3 V, Rds(on) about 85 mOhm at -2.5 V **(M)** | load 76 mA: 0.5 mV drop. Sensors off by default. OK |
| CT burden (R45) | 10 ohm, now 1206 | 0.1 V per secondary amp; COMP limit | 22.2 A secondary (150 A primary) = 2.22 V. Power 0.06 W rated, 0.24 W at surge: rev A's 0603 (0.1 W) was over; now 1206 (C17903). Fixed |
| CS filter | 100 ohm + 100 pF | comparator speed | 16 MHz: no added delay. OK |
| Precharge (R8) | 47 ohm 5 W | inrush and energy | 58.4 / 47 = 1.24 A peak, 6.4 J per connection, tau 177 ms. OK |
| Battery-switch LED (R9), hold-off (R11) | 1.5k, 10M | section 1.1 | Fixed |

### 2.4 HV side sensing

| Resistor | Value | Check | Result |
|---|---|---|---|
| VBUS divider | 3 x 1M + 9.1k (was 10k) | AMC3330 linear input +-1 V **(M)** | 230 V -> 0.70 V, 300 V OV trip -> 0.91 V. Rev A's 10k put the trip at 0.997 V, at the edge of the linear range. Fixed (C23260) |
| VOUT divider | 2 x (3 x 1M) + 10k | +-1 V | 170 V peak -> 0.565 V; 33 A surge at 120 V the same. OK |
| Divider common mode | VO_P, VO_N to HVN through 10k | AMC3330 operating common-mode range **(M, verify)** | VO_P 0 to 0.76 V and VO_N 0 or 0.76 V above HVN as SW_LF switches. **Check the PDF's common-mode limit** |
| 1M 1206 voltage | 77 V each at 230 V | 1206 working voltage 200 V **(M)** | OK |
| Bleeder (R48..R50) | 3 x 75k 1206 | 0.25 W, 200 V each | 1.02 mA, 78 mW and 77 V each; 7.1 min to 60 V. OK |
| AMC3330 DIAG pull-ups | 10k to +3V3_SNS | open-drain **(M)** | 0.33 mA. Reads low while the sensor rail is off: the firmware ignores DIAG then. OK |
| Snubber (R47) | 220 ohm 2512 2 W | C x V^2 x 2 f | 47 pF x 394^2 x 200 k = 1.46 W worst, 0.73 W typical. OK (73 % of rating, hot spot: check on the bench) |

### 2.5 MCU, thermal, fan, relays

| Resistor | Value | Check | Result |
|---|---|---|---|
| NTC pull-ups | 10k | NCP18XH103, B 3380 **(M)** | 25 C: 1.65 V; 95 C: R = 1.16k, 0.34 V (trip). Resolution 6 mV/K at 95 C. OK |
| BOOT0 pull-down | 10k | boot from flash | OK |
| NRST | 100 nF, internal pull-up | | OK |
| REMOTE | 10k pull-up, 1k series, 100 nF | ESD and contact debounce | 100 us. OK |
| LED resistors | 1k | green KT-0603G / red KT-0603R, VF about 2 V **(M)** | 1.3 to 1.4 mA: visible, 4 mW. OK |
| Relay driver (Q, 100 ohm + 100k) | AO3400A | | gate 100 ohm, pull-down 100k: relays off at reset. OK |
| Relay coils | 160 ohm **(M)**, 12 V | 100 % for 100 ms at 16.1 V (134 %), then 38 % PWM | 99 mA each pull-in; hold about 6 V. OK, hold duty is assumption A11 |
| Fan driver | 100 ohm + 100k | | fan off at reset. OK |
| HSE load caps | 2 x 30 pF | X50328MSB2GI CL 20 pF **(M)** | (30 / 2) + about 5 pF stray = 20 pF. OK |

## 3. Open items before the rev-A.1 order

1. Re-read the (M) figures in the PDFs, first: ACS758 supply range at 3.3 V, AMC3330 common-mode range,
   VOM1271 open-circuit voltage and turn-off, LM5164 EN threshold and minimum on-time, HRTIM alternate
   functions.
2. Let the studio route rev A.1, then fix or waive (with the reason, in the step's `waive` and in the table
   of 1.4) every high finding of both power-nets steps.
3. Bench-check the battery switch and the aux frequencies (test plan steps 1 and 2) before any load.

## 4. Rev B: switching loops and the copper the power check still found

**Status: no rev-B board has been built or powered. Every number in this section is a calculation or an
estimate from the placement (pad positions in studio.toml), not a measurement. Before rev B is ordered or
powered, a person experienced with mains-voltage power electronics must review the schematic, the routed
board and this section, and the double-pulse tests of test plan step 3a must pass.**

Rev A.1 fixed the battery-switch drive, the LM5164 frequency and the 50 A pours (1.1 to 1.3), but its floorplan
(high sides in one row at y 92, low sides in a row below at y 108, all ten 2.2 uF caps in one row at y 81.5)
made the PSFB commutation loops long: the power check measured 861 mm2 on SW_A (Q7, Q9, C29) and 516 mm2 on
SW_B (Q10, Q12, C32), against 132 and 249 mm2 on rev A.

### 4.1 PSFB: four half-bridge cells (Q6 to Q13)

Each switch is still two IPT015N10N5 in parallel, but the floorplan now pairs them into **four half-bridge
cells**, each with its own bypass (`CELLS` in hardware/gen_pcb.py, pins in studio.toml, theory section 9):

| Cell | High side (rot 90) | Low side (rot 270) | Bypass (3 x 2.2 uF / 100 V 1210) |
|---|---|---|---|
| A1 (SW_A) | Q6 at x 9.5 | Q8 at x 21.45 | C26, C27, C28 at x 15.475 |
| A2 (SW_A) | Q7 at x 34.65 | Q9 at x 46.6 | C29, C30, C102 at x 40.625 |
| B1 (SW_B) | Q10 at x 65 | Q12 at x 76.95 | C31, C32, C33 at x 70.975 |
| B2 (SW_B) | Q11 at x 90.15 | Q13 at x 102.1 | C34, C35, C103 at x 96.125 |

All eight TOLLs sit in one row at y 100. In a cell, the high side's drain tab (VIN) points up and the low side's
source leads (GND) point up, side by side; the cell's three caps sit right above them at y 90.2, 85.7 and 81.2,
VIN pad on the high side's drain copper and GND pad on the low side's source copper. The high side's source
leads and the low side's drain tab both point down, into the switch-node band (y 102 to 112, F + In2 + B),
which runs under the leg to its bolt pad (J3 for SW_A, J5 for SW_B). Two caps were added (C102, C103: twelve
2.2 uF in all, three per cell) so every cell has the same bypass.

The courtyards are 1.3 mm apart (the board's 1.2 mm placement gap plus the courtyard line width); that sets the
11.95 mm high-to-low pitch.

**Loop area, from the pad positions** (cap VIN pad, high-side tab to die, high-side source leads, the 2.3 mm
switch-node bridge to the low-side tab, low-side die, low-side source leads, cap GND pad):

| Loop | Rev A | Rev A.1 (power check) | Rev B (from pads, nearest cap) |
|---|---|---|---|
| SW_A, each cell | 132 mm2 | 861 mm2 (Q7, Q9, C29) | about 119 mm2 |
| SW_B, each cell | 249 mm2 | 516 mm2 (Q10, Q12, C32) | about 119 mm2 |

The second and third caps of a cell sit 4.5 and 9 mm further up and add about 13 and 27 mm2 for their share of
the current. The power check's own figure for rev B comes from the routed board (it follows the GND return
through the pours); the studio's power report after this commit is the reference. Everything here assumes it
lands within about 10 % of 119 mm2, which is under the 150 mm2 the review asked for. **Unproven until that
report shows it.**

The In1 GND plane is 0.21 mm under the whole loop. It is not the fix (the loop is short by itself) but it
lowers the inductance further, so both numbers are given below.

**Loop inductance and turn-off overshoot.** Turn-off current per FET is set by the output current (the bus is
regulated), so the worst case is the highest battery voltage at the highest power: 58.4 V at the 4 kW surge.

| Item | Value | Basis |
|---|---|---|
| Peak drain current per FET at turn-off | 35 A at 2 kW, 65 A at 4 kW | primary current = turns ratio x Lo current plus magnetising ripple (theory 3.4); about 5.8 x 17.4 A + ripple at 4 kW, shared by two FETs |
| Current fall time t_f | 20 ns nominal, 10 ns worst | **assumption A17**: 4.7 ohm gate resistor, 6 A sink, about 15 nF Ciss |
| TOLL package, 2 in the loop | about 2 x 1 nH | **assumption A18** (Infineon application figure, from memory) |
| 3 x 1210 caps in parallel | about 0.35 nH | about 1 nH ESL each **(A18)** |
| Board loop, 119 mm2 | 1.3 to 3 nH over the In1 plane; about 9 nH in free space | mu0 x h x l / w with h 0.21 mm, l 40 mm, w 5 to 8 mm; free space: loop of equal area, R 6.2 mm, 2 mm conductor |
| **Total L_cell** | **about 3.5 to 5.5 nH nominal; about 11 nH pessimistic** | |

Overshoot V = L x I / t_f, on top of the 58.4 V battery maximum:

| Case | 2 kW (35 A) | 4 kW surge (65 A) | Against 100 V |
|---|---|---|---|
| 4.5 nH, 20 ns | 58.4 + 8 = 66 V | 58.4 + 15 = 73 V | 73 %: inside 80 % derating |
| 4.5 nH, 10 ns | 58.4 + 16 = 74 V | 58.4 + 29 = 88 V | 88 %: above derating, below rating |
| 11 nH, 10 ns (no plane credit, fastest edge) | 58.4 + 38 = 97 V | 58.4 + 72 = 130 V | **over 100 V: avalanche** |
| Rev A.1, 861 mm2 (about 45 nH free space, 6 to 10 nH with plane credit) | 58.4 + 21..35 V | 58.4 + 39..65 V | up to 123 V nominal |

The simple formula overstates the ZVS case: in a PSFB the turning-off FET's current is diverted into the Coss
of the leg (about 2.5 nF per FET, A2), so the drain voltage ramps at I / Coss and the loop current changes
mostly when the opposite body diode takes over, more slowly than a hard current chop. The leading leg turns off
at full current, the lagging leg at a lower one. The table is an upper bound, and the pessimistic row is the
reason the double-pulse test of test plan step 3a is mandatory before the full-power steps.

**What the snubbers do here.** There is **no RC snubber on the PSFB legs**. The only overshoot limiters on
the primary are: the cell bypass caps themselves (each loop closes locally), the FETs' Coss (ZVS), the SS510
clamp diodes D4 / D5 (they clamp PRI_A to VIN and GND, which limits the transformer-side ringing set by Lr and
the winding capacitance, not the FET loop), and the two 5 kW TVS D1 / D2, which sit on the bulk VIN at
y 50 to 62 (behind the cell caps and 30 mm away: they clamp slow battery-cable surges at about 97 V, not
nanosecond spikes). The secondary RC (C46 47 pF / R47 220 ohm) damps the rectifier ringing only. If step 3a
shows more than 80 V on a drain: raise the turn-off gate resistance (a diode-plus-resistor in each gate path;
the 4.7 ohm now sets both edges), or fit a 2.2 nF / 100 V + 2.2 ohm RC across each low-side FET as a bodge;
rev C should get footprints for that RC in each cell.

**Gate drive.** U6 (leg A) and U7 (leg B) sit under the middle of each leg's switch-node band (y 121.5). Each
drives four gates (OUTA both high sides of its leg, OUTB both low sides), each through its own 4.7 ohm at the
gate. Gate trace lengths (Manhattan, pad to driver pin) are about 17 to 48 mm, longer than rev A.1's 31 mm at
the far cells: the price of one cell per FET pair with one driver per leg. The high-side gate pins lie in their
own SW band (gate trace over its source return); the low-side gate traces run down the 2.6 mm channel between
cells over the In1 GND plane, which is their source return (the low-side sources are tied to In1 by 28 vias
per FET). Gate-loop damping: about 10 nH of trace against 15 nF Ciss and 4.7 + 1 ohm gives Q = sqrt(L/C) / R
= 0.14, well damped, so the length costs delay (matched within a leg by symmetry, under 1 ns) but not ringing.
**Unproven:** the routed lengths; a driver per cell is the rev C fix if the delay skew matters.

### 4.2 HV bridge: SW_HF and SW_LF (Q14 to Q17)

The power check does not measure these loops (HVN is not a ground net), so they are computed from the pads.
TO-247 pins are at x, x + 5.45 and x + 10.9 (G, D, S) on y 8. Q14 (HF high) at 178, Q15 (HF low) at 196, Q16
(LF high) at 214, Q17 (LF low) at 232.

Rev A.1 had C61 / C62 (2 x 100 nF / 630 V) at about (204, 25 to 30), 17 to 22 mm below the HF leg's pins, and
**no local bypass for the LF leg** at all: its loop closed through the bus caps C48 / C50, 50 to 80 mm away.

Rev B puts a 100 nF / 630 V 1812 at each end of each leg, right under the pins (y 14.2), and runs HVP on In2
and HVN on In1 under the whole length of both legs, so each leg's forward path (F.Cu, y 8) and its return
(In1 or In2) lie on top of each other:

| Cap (rev B) | Where | Loop closes through | Area from pads |
|---|---|---|---|
| C62 | Q14 drain end: HVP pad on F to Q14 D | HVN pad -> 4 vias -> In1 (0.21 mm under F) -> Q15 S | about 18 mm2 near the cap + 25 mm x 0.21 mm = about 25 mm2 |
| C61 | Q15 source end: HVN pad on F to Q15 S | HVP pad -> 3 vias -> In2 (1.28 mm under F) -> Q14 D | about 18 mm2 + 25 mm x 1.28 mm = about 50 mm2 |
| C104 | Q16 drain end (LF) | as C62 | about 25 mm2 |
| C105 | Q17 source end (LF) | as C61 | about 50 mm2 |

| Loop | Rev A.1 | Rev B |
|---|---|---|
| HF leg (SW_HF), board part | about 238 mm2 | about 25 mm2 (C62) in parallel with about 50 mm2 (C61) |
| LF leg (SW_LF), board part | about 560 mm2 (through C48 / C50) | about 25 mm2 (C104) in parallel with about 50 mm2 (C105) |

Those are the board's part only. The TO-247 packages stand up off the board to the heatsink, and the current
goes up each drain lead to the die and back down the source lead: about 7 to 10 nH per package **(A19)**, two
in each loop. That dominates. Estimated loop inductance: board 3 to 5 nH (cap ESL about 1 nH, vias, plane
paths) plus packages about 15 to 20 nH: **about 24 nH**. Bending the leads short (theory 9) is the only lever
left on the package part.

**Overshoot, HF leg** (SiC IMW65R039M1H, 650 V; the bus is 230 V nominal, 260 V maximum, 300 V OV trip):

| Case | Current at turn-off | di/dt (t_f 15 ns, **A20**) | 24 nH x di/dt | Peak | Against 650 V |
|---|---|---|---|---|---|
| 2 kW, 260 V bus | 16.7 x 1.41 + ripple = about 27 A | 1.8 A/ns | 43 V | 303 V | 47 % |
| 4 kW surge, 260 V bus | about 50 A | 3.3 A/ns | 80 V | 340 V | 52 % |
| 4 kW, 300 V (at the OV trip), 10 ns edge | 50 A | 5 A/ns | 120 V | 420 V | 65 % |

**LF leg** (CFD7 IPW60R018CFD7, 600 V): it commutates at the zero crossings, with the HF leg at duty 0 or 1 and
the inductor current near zero. Assuming at most 10 A commutated in 15 ns: 0.7 A/ns x 24 nH = 17 V, so under
280 V peak (47 %). If the firmware commutated it at full current by mistake, it would see the HF leg's numbers
(up to about 340 V), still under 600 V; the risk there is the body diode's recovery, not voltage (safety.md).

**Snubbers on the HV side.** None on the bridge legs: the 100 nF caps are bypass, not RC snubbers. The 1 uF
films C50 / C51 and the 470 uF bus caps hold the bus at lower frequency. The SiC turn-off is fast but the
voltage margin above is large; an RC snubber is not needed on these numbers.

**HV gate drive (unchanged, an open risk).** U9 / U10 sit at the barrier (x 120.5, y 60 and 78), 60 to 110 mm
from Q14 to Q17. Their gate traces are long; the -2.5 V off-bias holds the SiC gates off against Miller
current, and each gate has its 4.7 ohm at the pin. Rev C should move the HV legs next to the barrier.

### 4.3 The undersized copper the power check found (rev A.1 routed board)

| Finding (rev A.1) | Cause | Rev B fix | At 4 kW (5 s, 40 K) |
|---|---|---|---|
| One 0.6 mm via carries all 9 A of SEC_A | the SEC_B In2 region covered the whole SEC_A area, so `stitch()` put no SEC_A vias there (it skips other nets' regions on any layer), and a track split the F pour | SEC_B In2 cut back to y 16; SEC_A B region extended to y 16.8; a 12-point SEC_A via field at y 18.2 / 20.2 next to the diodes: 9 vias (1.2 / 0.6 mm) on the placement-only board | 18 A over 9 vias: 2 A each |
| SW_B: 2 of 9 vias at 5.7 A | SW_B region was a single 39 x 16 mm rectangle with a bar keepout; the router's vias carried the layer changes | SW_A / SW_B are now 10 mm F + In2 + B bands, each with a 25 to 26 via field (2 mm pitch) along the band, plus stitching | 52 A rms per cell over 25 vias plus three layers in parallel |
| SW_HF through a 1 mm B.Cu track and one 0.5 mm via | not a power path: the check treated the MGJ2 gate supply PS1 (its 0V pin on SW_HF) as a 16.7 A load at the barrier | the high-side supplies' 0V now ends on their own nets SW_HF_K / SW_LF_K, joined to the switch node by a 0 ohm net tie (R94, R95) at the high-side source pin; also a proper Kelvin return for the gate drive. SW_HF also gets a B.Cu region under the leg | (no power current on that path) |
| SW_LF pour: 3 mm neck at (230.2, 4.8) | the F pour had to squeeze between Q17's gate pin and the board edge to reach Q17's drain | SW_LF F region extended below the pins (y 10.5 to 23), plus a B.Cu region under the leg: about 10 mm on two layers past the gate pin | 33.3 A over two layers about 10 mm wide |

**Why the 0 ohm ties are not a way round the check.** PS1 and PS2 are MGJ2D151802SC 2 W modules; their 0V pin
carries the module's output current, at most 2 W / 20.5 V = 0.1 A, and the gate charge (62 nC x 40 kHz = 2.5
mA). The 16.7 A the check assigned to them was never real: the switch-node current goes Q14 S -> Q15 D -> J11
(Lout), all in the SW_HF pour. Splitting the gate-supply return into its own net is good practice anyway (the
driver's VSSA returns at the source pin, not through the power copper). No current was lowered, no limit
widened, no gating changed and no waiver added. The ties are 0603 0 ohm, at the source pin of Q14 and Q16.

**Check at 4 kW.** The power-surge step uses `hardware/power_surge.json` (98.8 / 104 / 18 / 33.3 A, 40 K for
5 s); its sources and loads name refs that did not move to another net (J3, J5, J7, J8, J11, the FETs), so
neither it nor the studio.toml power config needed a change. Its result is in the studio's report after the
rebuild; until then the "At 4 kW" column above is an estimate.

### 4.4 Rev A.1 fixes, checked again on the rev B layout

| Rev A.1 fix | Rev B |
|---|---|
| Battery switch gate drive (1.1): VOM1271 x 2, R9 1.5k, R11 10M only, SW_G 13 to 14 V, t_on about 85 ms | schematic unchanged (gen_sch.py rev B only adds C102 to C105, R94, R95 at the end); Q1 to Q4 pins unchanged |
| LM5164 frequency (1.2): R14 120k (329 kHz), R20 27k (309 kHz) | unchanged (gen_sch.py lines 171 and 190) |
| BAT+ / BAT_N / MID pours (1.3) | regions and bus bars unchanged |
| VIN pour | bulk-cap region now ends at y 79.2; four 10.6 mm columns (F + In2 + B) carry VIN down to the high-side tabs, each with a 19 to 20 via field; about 12 A per column at 2 kW, 25 A at 4 kW |
| SW_A / SW_B bus bars | removed: the band is three layers, and a bar's F.Cu keepout would push the gate traces and via fields out of it |
| 6.4 mm isolation barrier, x 117.3 to 123.7 | keepout and rule areas unchanged; every new part is on its own side (C104, C105, R94, R95 at x > 180); the placement-only DRC has 0 errors |

### 4.6 First routed rev-B board: what the power check found, and the fixes

The studio's first routing of rev B gave 7 high findings in the power step:

| Finding | Cause | Fix |
|---|---|---|
| Loop SW_A (Q6, Q8, C26) 366 mm2, SW_B (Q11, Q13, C34) 400 mm2 | the check walks from the low-side FET to ground through the first pad that leads there; that was the gate pad, through the 10k gate-to-source pull-down, which the placer had put at y 33 (60 mm away). The polygon was gate -> pull-down at y 33 -> C26: not the commutation path (the 10k carries no switching current). The real path through the source leads is the 119 mm2 of 4.1 | the PSFB 10k pull-downs now go from the driver side of each 4.7 ohm to the source (gate to source 10.0047k: the same hold-off when the driver is unpowered). The gate pin is no longer a path to GND, so the check follows the source leads. By the check's own polygon from the pads (cap VIN pad, high-side drain via pad, high-side source, low-side drain, low-side source, cap GND pad): about 111 mm2 per cell |
| SW_B: 13 of 15 vias at up to 12.1 A; SW_B In2 2.65 A/mm; SW_A: 6 of 29 vias at 6.7 A | gate traces (and other nets) crossed the 10 mm switch-node bands on F and B. Each crossing cut the band on that layer, so the leg current changed layer through the few vias the router left (most of the via field could not land between the tracks) | no-track rule areas (vias and fills allowed) over the bands on F.Cu and B.Cu, with a window around each high-side gate pad for its stub to a via: other nets cross on In2 only, F and B (2 oz) stay whole from J3 / J5 to every FET, and the via field lands |
| SW_HF: one 0.5 mm via at 7.8 A (next to R94) | a routed HVN track along y 11.8 on F cut the SW_HF pour between Q14's source and J11, so the current dropped to B through the via the router put at R94 | F.Cu no-track area over the SW_HF pour below the leg, with a window for R94 |
| HVP: one 0.6 mm via at 6.0 A (at C62) | no HVP copper on F between J10 and the C62 / Q14-drain island (y 16.8 to 21.5), so the current changed layer through the router's via at C62 | the HVP F region now runs from Q14's drain through C62 to J10's region (y 10.5 to 22) |

Second routing: the loop areas came out at 111 mm2 (SW_A Q7/Q9/C29, SW_B Q10/Q12/C31: medium, under the 150 mm2
asked for), the SW_A / SW_B / SW_HF via and pour findings were gone, and one high was left: the HVP via at C62 still
carried 5.9 A, because Q16's gate trace (on In2) cuts the HVP In2 pour between J10 and the legs, so the current
to Q16 changes layer on C62's island, and Q14 / Q15's gate traces on B had taken the places of its stitching
vias. Fix: six 1.2 / 0.6 mm HVP vias placed on that island **before** routing (`PRE_VIAS` in gen_pcb.py), so the
router routes around them.

None of these lowers a current, widens a limit, changes gating or adds a waiver.

### 4.5 Still unproven

1. The power check's loop areas, drops and via currents on the **routed** rev B board (the studio's power and
   power-surge reports after this commit).
2. The overshoot table: A17 to A20, and the ZVS argument. Only the double-pulse test (test plan 3a) settles it.
3. Gate trace lengths and the gate signal at the far cells (routed board, then the scope).
4. Whether gate traces cut the switch-node and GND pours badly enough to matter (the pours fill around tracks).
5. Whether the SW_HF_K / SW_LF_K tracks to PS1 / PS2 split a SEC_A or HVP pour on the routed board.
6. The HV gate drive distance (U9 / U10 far from Q14 to Q17).
7. Everything in section 3 still applies.
