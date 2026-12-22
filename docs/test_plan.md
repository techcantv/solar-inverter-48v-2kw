# Test plan: Solar inverter 48V 2kW rev B

Requirement IDs refer to `requirements.toml`. Follow `safety.md` for every step that energises the HV side.
No board has been built yet: this plan has not been run on hardware. Have it reviewed, with the design, by a
person experienced with mains-voltage power electronics before the first power-up.

## Equipment

**Power.**

- Bench supply, 0 to 60 V and at least 10 A, with an adjustable current limit. For full power: the 16S battery
  through a 150 A class-T fuse and a 100 A / 50 mV shunt.
- Programmable DC supply or electronic load able to ramp 40 to 62 V (for PROT-4 and PROT-5).

**Measurement.**

- Power analyser with at least two channels, DC and AC, 0.1 % basic accuracy, with a harmonics option
  (Yokogawa WT310E or WT500, Keysight PA2201A, or similar): efficiency, idle and THD.
- Oscilloscope with two differential probes (1000 V or more) and a current probe (100 A or more, 10 MHz or more).
- IR camera, thermocouples (K type, Kapton tape).
- LCR meter (for T1, Lo and Lout), plus a DC-bias supply for the roll-off check.
- Hipot tester (3 kV AC) and insulation tester (500 / 1000 V DC).

**Loads.** Resistive load bank, 4 kW at 120 V in 250 W steps (heaters, or a 3.6 ohm bank). A real fridge or
freezer compressor, and a 1/2 hp induction motor.

## 0. Before power: assembled board

1. Visual inspection of the TOLL solder joints (X-ray if available), the barrier strip (no solder or flux
   bridges) and the conformal coat coverage. All twelve 2.2 uF cell caps (C26 to C35, C102, C103) and the four
   100 nF / 630 V HV bypass caps (C61, C62, C104, C105) fitted and uncracked; R94 / R95 (0 ohm) fitted: under
   1 ohm from Q14 source to PS1 0V and from Q16 source to PS2 0V.
2. Insulation resistance at 1000 V DC from the battery side to the AC side: at least 100 Mohm.
3. Hipot at 3000 V AC for 60 s (SAFE-1). Insulators: tab to heatsink at 500 V DC, at least 100 Mohm each.
4. Magnetics on the LCR meter.
   - T1: Lm at least 400 uH on the primary, leakage 0.15 to 0.3 uH, turns ratio 6.75.
   - Lo: 407 uH +-10 % at zero bias.
   - Lout: 367 uH +-10 % at zero bias, and at least 200 uH at 24 A DC (assumption A7).

## 1. Aux supplies and MCU

**Setup.** 48 V from the bench supply, 100 mA limit, drivers disabled (DRV_DIS high by default).

1. +15V = 15.8 to 16.2 V (the ripple injection lifts it about 0.3 V), +3V3 = 3.34 V +-2 %.
2. **Switching frequency** (rev A ran at 40 kHz, docs/review.md item 2): scope on SW15 and SW3 at 48 V.
   +15V: 329 kHz +-15 %; +3V3: 309 kHz +-15 %. Inductor current (current probe on L1 / L2, or the ripple on
   the output): +15V ripple about 0.3 A pp, +3V3 about 0.2 A pp, no sign of current limit at 0.5 A load.
   Repeat at 44 V and 58.4 V.
3. Input current at least 30 mA with the MCU idle.
4. Program the firmware over SWD.
5. Check the HRTIM outputs at the driver outputs with the power rails off: dead time and phase. PSFB legs on
   timers A/B (PA8 to PA11), HF leg on timer C (PB12/PB13), LF leg on timer D (PB14/PB15).

## 2. Battery switch and protections without load

1. **Precharge inrush.** Measure it with a current probe on BAT-: peak at most 2 A (PROT-8).
2. **Battery switch gate** (rev A never closed it, docs/review.md item 1). Differential probe SW_G to MID,
   battery-side GND referenced supply:
   - SW_EN high: LED current through R9 (1.5k) 8 to 9.5 mA (voltage across R9 12 to 14 V).
   - SW_G rises to 12.5 to 15 V; 10 % to 90 % in 50 to 200 ms (theory 3.9: about 85 ms typical).
   - Then, at 5 A through the switch from the bench supply, Vds of Q3/Q4 below 25 mV (both pairs fully on).
   - SW_EN low: SW_G below 2 V within 100 ms (the VOM1271 turn-off), and below 2 V within 1.5 s with U2/U3
     removed (the 10M alone; only on one board).
   - If SW_G stays below 10 V: the photovoltaic drivers deliver less than assumed (A15). Do not run the
     inverter above 1 A: the current would flow through the 47 ohm precharge resistor.
3. **Reverse polarity** (PROT-6). Apply -60 V through a 1 A current limit. The supply must show 0 A, and
   nothing on the board warms.
4. **Low-voltage cutoff and reconnect** (PROT-4). Ramp the supply down at 0.1 V/s: the inverter stops at
   44.0 V +-0.2 V after 10 s, and at 40.0 V at once. It reconnects at 50.0 V after 30 s.
5. **Overvoltage** (PROT-5). Off at 60.0 V, back on at 58.0 V.

## 3a. Double-pulse tests (rev B, before any PSFB power)

The rev B switching loops are calculated, not measured (docs/review.md 4.1, 4.2; assumptions A17 to A21). Test
each half-bridge cell on its own before the PSFB runs. **Equipment:** 58.4 V supply with at least 10 mF of
extra low-ESR capacitance at the board's VIN, an air-core inductor of about 10 uH rated 100 A (from the cell's
switch node to VIN, for a low-side test), a 200 MHz or faster probe on Vds at the FET pins with a ground
spring under 10 mm, the current probe on the inductor lead.

1. **Per cell (A1 Q6/Q8, A2 Q7/Q9, B1 Q10/Q12, B2 Q11/Q13),** only that cell's gates driven (lift the other
   cell's 4.7 ohm gate resistors, or drive the HRTIM test pattern with the others held off). First pulse long
   enough to build 35 A in the inductor, off for 2 us, second pulse 1 us. Then repeat at 65 A (the 4 kW
   surge current per FET).
2. Record the low side's Vds at turn-off of the first pulse and the high side's Vds at the second turn-on.
   **Pass:** peak Vds at most 80 V at 65 A and 58.4 V (80 % of 100 V). Between 80 and 90 V: fit the turn-off
   gate-resistor change or the RC snubber of docs/review.md 4.1, then repeat. Above 90 V: stop; the loop is
   worse than calculated.
3. From the ring frequency f and Coss (A2), estimate the loop inductance L = 1 / ((2 pi f)^2 C) and write it in
   docs/review.md 4.1 against the 3.5 to 5.5 nH estimate.
4. Check every cell gives the same overshoot within 10 %. One that does not has a cap missing, cracked or a poor
   joint on a TOLL lead (X-ray).
5. **HV legs** (bus from the isolated 60 V supply, then 230 V; differential probes only, safety rule 2): the
   same test on Q14/Q15 at 27 A and 50 A, with the inductor from SW_HF to HVP. **Pass:** Vds at most 400 V at
   260 V bus and 50 A (A19, A20; about 340 V calculated). Check the LF leg at 10 A only (it commutates at the
   zero crossing).

## 3. PSFB at low voltage, then at full voltage

1. **12 V in, 2 A limit, T1 fitted, bus loaded with 2.2 kohm.** Bus at about 75 V.
   - Check the switch nodes with differential probes: lagging-leg ZVS appears as the load rises.
   - No ringing above 1.5x the bus voltage on SEC_A to SEC_B.
2. **48 V, bus regulated at 230 V into a 53 ohm 1 kW load.**
   - Tune the secondary snubber until the overshoot is below 450 V.
   - Check the CS_PSFB scale with the current probe: 0.1 V per secondary amp. The 10 ohm burden (R45, 1206)
     must stay below 60 C at 1 kW (IR camera).
3. **Step load 0 to 1 kW.** Bus deviation below 25 V; battery 120 Hz current ripple at most 10 % (PWR-8).

## 4. Inverter stage

1. **Bus from an external isolated 60 V supply** (the PSFB off), with a 100 W resistive load.
   - Check the SPWM, the dead time on SW_HF, and the LF-leg commutation at the zero crossings: no spikes over
     10 % of the bus.
2. **Full bus (230 V) from the PSFB**, output into a resistive load: 120 V rms +-3 %, 60 Hz +-0.06 Hz
   (PWR-4).
3. **Soft start.** Record a capture of the 500 ms ramp from a zero crossing.

## 5. Idle and search-mode draw (PWR-2, PWR-3)

- Battery at 51.2 V (a bench supply). Measure input power with the power analyser on the DC input, in
  **integration mode over at least 60 s**. A multimeter or a supply's display does not average the 1 s search
  pulses correctly.
- **Idle.** Inverting, no load: at most 8 W (estimate 4.8 W).
- **Search mode.** At most 2 W (estimate 1.09 W, budget 1.25 W).
- **Wake-up.** Connect a 15 W resistive load (a 15 W incandescent lamp): the inverter wakes within 2 s.
  A 5 W load must not wake it at the default setting.
- **Breakdown, if over budget.** Record +15V and +3V3 currents with GD_EN and SNS_EN_N toggled, and the relay
  hold current, and compare them with theory section 7.

## 6. Efficiency (PWR-7)

- Power analyser across both DC in and AC out, simultaneously, with the shunt in the battery line.
- Loads: 10, 25, 50, 75 and 100 % at 44, 51.2 and 58.4 V, each after 30 min of thermal soak (the losses rise
  hot).
- **Pass:** at least 93 % at 1000 W and 51.2 V.
- If below 95 %, record the HV heatsink, T1 and Lout temperatures. The rectifier diodes and T1 are the first
  suspects (theory section 6).

## 7. THD (PWR-4)

- Power analyser harmonics to the 50th harmonic at 0, 25, 50 and 100 % resistive. **Pass:** below 3 % at
  2000 W.
- Also record THD with an IEC 62040-3 rectifier reference load (information only): expect 3 to 5 %.
- If THD is high at full load, look at the 3rd harmonic first. That is bus feedforward or 120 Hz bus ripple.

## 8. Thermal (ENV-1)

- 2000 W at 44 V, 40 C ambient (in an enclosure or a heated box), fan running, 2 h. Thermocouples on the
  heatsinks, T1 and Lout. IR camera on the FET block, the lugs, the bus bars and every pour region of
  theory section 9: no copper hot spot more than 30 K above the board around it.
- Voltage drop at 2000 W, 44 V (4-wire, needle probes on the bars): J1 to the VIN bus below 50 mV, J2 to GND
  below 60 mV (switch included), SW_A / SW_B bar to J3 / J5 below 20 mV. Compare with the power-nets step.
- Derive Tj from the heatsink temperature plus loss x R_th and compare with theory section 8.
- Block the fan: derating must start at 75 C heatsink with no trip (PROT-3).

## 9. Surge (PWR-6) and overload (PROT-1)

1. **4000 W resistive for 5 s.** Pre-heat the heater bank: cold elements draw several times their rated power.
   - Output stays above 108 V rms.
   - Bus minimum above 200 V.
   - Lout peak current below 62 A.
2. **Fridge compressor start, 10 times, at 44 V.** Record the inrush current and the output voltage dip.
3. **Overload profile.** 2200 W (110 %) for 60 s, 3000 W for 10 s, 4000 W for 5 s, then a timed shutdown.
   Check 3 retries.

## 10. Short circuit (PROT-2)

1. Bolted short through a 63 A contactor at 120 V output, then power-up into a short.
2. **Pass:** the current is limited (62 A peak), the inverter shuts down within 200 ms, nothing is damaged,
   and it restarts after the short is removed.

Do this last: it is the test most likely to destroy the HF leg if the comparator path is wrong.

## 11. Production test (each board)

Steps 0 to 2, plus 3a at 35 A on one cell per leg, plus 5 and 6 at a single point (1000 W, 51.2 V), plus 7 at 2000 W, plus 10 at reduced bus
voltage. The studio's production test skeleton (`prodtest.py`) covers the scripted part.

## First failure modes to check

1. **Aux supplies.** LM5164 RON (120k / 27k) and ripple injection: verify 329 / 309 kHz and stability with
   TI's calculator and on the bench before anything else (step 1).
2. **Battery switch.** SW_G at 13 to 14 V before any current above 1 A (step 2).
2. **Gate drive.** Verify every MGJ2 output (+18 / -2.5 V, measured between pins 5, 6 and 7) before fitting the
   HV FETs.
3. **Driver dead time** at the gates (not at the MCU pins).
4. **T1.** Phase and leakage, before the PSFB runs at full voltage.
5. **Current sensors.** ACS758 sensitivity and offset at 3.3 V: about 13.2 mV/A, offset 1.65 V. U11 reads
   negative for current into the load (IP+ on LINE_F): check the firmware's sign.
6. **CT path.** CS_PSFB scale and comparator threshold.
7. **Relays.** The relay coil hold duty: they must not chatter.
