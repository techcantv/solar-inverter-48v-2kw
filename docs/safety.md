**This board makes voltages that kill.** The 230 V DC bus stores 37 J, and the 120 V AC output can drive
33 A. The battery can deliver thousands of amps into a short. Only people trained to work on live mains-voltage
power electronics should build, test or service it.

**No board of this design has been built or powered (rev A, A.1 or B).** Its switching-loop overshoot, gate drive
and copper currents are calculations (docs/review.md section 4), not measurements. A person experienced with
mains-voltage power electronics must review the schematic, the routed board and docs/review.md before it is
ordered or powered, and the double-pulse tests (test plan step 3a) must pass before the PSFB runs above 2 A.

## Hazards and the rules that go with them

1. **The HV side (everything right of the white barrier line marked DANGER 230 V DC / 120 V AC) is lethal
   whenever the battery has been connected in the last 10 minutes.**
   - The bleeder brings the bus below 60 V only after about 7 minutes (SAFE-2).
   - Before touching the HV side, measure HVP to HVN at the TP pads with a CAT III meter. Wait until it reads
     below 30 V.
   - Do not short the bus to "discharge" it: 37 J welds a screwdriver tip. Use a 2 kohm 25 W resistor on
     insulated leads.
2. **Never connect a grounded oscilloscope to the HV side.** HVN is isolated from the battery and from earth.
   A scope ground clip on SW_HF, SW_LF, HVP or LINE_F shorts that node to earth through the scope: the bridge
   explodes and the probe lead vaporises. Use differential probes (rated at least 1000 V CAT II) for every HV
   measurement. On the battery side, clip an earthed scope's ground only to GND, and only after the battery
   switch has closed. Until then GND floats up to 58 V above BAT- (which is earthed), and the clip would short
   the precharge resistor through the scope's earth lead.
3. **Bond the battery negative to the chassis and the AC protective earth.**
   - The isolation at the gate-drive supply modules (PS1 to PS3) is basic, not reinforced (theory section 9).
     Safety relies on the battery side being earthed.
   - Make the bond at the battery negative bus bar, **not** to the board's GND. The board's GND sits behind
     the battery switch, and bonding it would bypass the reverse-polarity protection.
   - The two HV-side M4 corner holes (H2, H4, net PE) bond the board's PE terminal to the chassis. The two
     battery-side holes (H1, H3) have no net. Use metal standoffs on all four, and run a green/yellow wire
     from the PE stud (J15) to the chassis earth point as well.
4. **The AC output is isolated (floating).** For a fixed installation, bond neutral to ground at the AC
   distribution panel, as the local code requires (NEC 551 / 690 or CEC), and fit a GFCI there. The inverter
   has no ground-fault protection of its own.
5. **Never connect the AC output to the grid, a generator or another inverter.** There is no transfer switch
   and no anti-backfeed sensing on the terminal side of the relays. Back-feed destroys the H bridge.
6. **Fuse the battery.** Use a 150 A class-T fuse and a disconnect within 300 mm of the battery's positive
   terminal, on cable rated for 150 A (2 AWG / 35 mm^2 or larger).
   - Connecting without the fuse: a failed FET or capacitor puts the full LiFePO4 short-circuit current
     (several kA) through the board, and it burns.
   - Use M5 ring lugs (35 mm^2) with a brass bolt, spring washer and nut, torqued to 3 Nm. A loose lug at 50 A heats the board to charring.
7. **Conformal-coat the whole board, both sides.** It is mandatory: every on-board spacing is checked against
   IPC-2221B B4 (coated), and 31 spacings (battery-side nets at 0.2 to 0.43 mm, AC_L / AC_N to PE at 1.0 mm)
   fail the uncoated B2 table. Use an acrylic or urethane coat to IPC-CC-830, about 50 um, and inspect it under
   UV. Mask only the bolt pads (J1 to J15, H1 to H4), the battery-side bus-bar openings, the headers and the
   heatsink contact areas. Solder the bus bars before coating.
8. **Bus bars carry 50 A (100 A for 5 s).** Tinned copper, 1.5 mm thick, soldered flat over the full length of
   each mask opening (theory section 9: BAT+, VIN, BAT_N, MID; rev B has none on SW_A / SW_B). A bar that is only tacked at its ends puts the current back into the
   pour and heats it. Never let a bar, a lug or a washer touch copper of another net: the openings have no
   other net under them, keep it that way when reworking.
9. **The battery switch is not a fault breaker.** Its photovoltaic gate drive needs about 85 ms to close and
   up to about 1 s to open if the driver's own turn-off fails (theory 3.9). The firmware opens it only with the
   PSFB stopped. Overcurrent protection is the PSFB's cycle-by-cycle limit and the external class-T fuse
   (rule 6). Before the first load, check SW_G (test plan step 2): if the gates are not at 13 V or more, the
   load current flows through the 47 ohm precharge resistor and burns it.
10. **Hipot every board** at 3000 V AC for 60 s between the battery side (BAT+, BAT- and GND shorted) and the
   AC side (AC L, AC N, HVP and HVN shorted), with the relays closed or bypassed. Do this after the heatsink
   and the magnetics are mounted, because the HV heatsink is earthed and its insulators are part of the barrier.
11. **Treat the HV heatsink as part of the insulation system.** The TO-247 and TO-220 parts are insulated from
   the earthed heatsink by alumina wafers. A burr or a crushed insulator puts 230 V on the chassis.
   - Deburr the holes.
   - Use shoulder washers.
   - Check every tab to the heatsink at 500 V DC with an insulation tester before the first power-up.

## Where builders kill the FETs (check these first)

| Mistake | What happens | Prevention in this design |
|---|---|---|
| PWM pins driven before the HRTIM is set up, or wrong dead time | shoot-through: 8 primary FETs gone in microseconds | DRV_DIS pulled up (drivers off until firmware enables them); 22 ns hardware dead-time floor; first power-up at 12 V with a 2 A current limit |
| PSFB run in voltage mode, or a pulse ended by a timeout | T1 flux walks into saturation; primary current spikes to hundreds of amps | peak current mode from the first pulse; COMP4 hardware limit |
| T1 or Lr wired with the wrong phase, or a secondary left open | 400 V+ ringing on the rectifier; diode avalanche | clamp diodes at PRI_A; secondary RC snubber; bring-up with the bus at 100 V |
| No bus-voltage feedforward | 4 % 3rd harmonic; the outer loop saturates at full load | feedforward every PWM cycle (theory 5.1) |
| Gate supply wired with the wrong pinout (an MGJ2 clone with a different pin 5/6/7 order) | +18 V and -2.5 V swapped: gates at -18 V, the SiC gate oxide fails | use the genuine Murata part, or check every clone's pinout with a meter before soldering |
| SiC gates driven at 0 V off | Miller turn-on at 50 V/ns: shoot-through on the HV leg | -2.5 V off supply |
| LF leg commutated at high current | CFD7 body-diode hard recovery | commutate at the zero crossing with HF duty 0/1 |
| A PSFB cell's 2.2 uF caps missing, cracked or moved away from the FETs (rework, a "cleanup" of the floorplan) | the cell's commutation loop closes through the next cell or the bulk caps: 30 to 60 V of turn-off spike on 100 V FETs at 58 V battery, avalanche | three 2.2 uF / 100 V per cell right at the drain tab and source leads (docs/review.md 4.1); double-pulse each cell (test plan 3a); never run with a cap missing |
| Probing a PSFB drain with a long ground lead | the scope shows 20 to 40 V of ringing that is not there, or hides a real spike | measure Vds at the FET pins with a ground spring under 10 mm, differential probe of at least 200 MHz |
| HV-leg 100 nF bypass caps (C61, C62, C104, C105) left off | loop through the bus caps 50 to 80 mm away: the rev A.1 LF leg, about 560 mm2 | fit all four; they sit under the pins, at both ends of each leg |
| The 0 ohm ties R94 / R95 left off | the HV high-side gate supply has no return: gate floats, the leg shoots through at power-up | fit them; check continuity Q14 source to PS1 0V and Q16 source to PS2 0V before power |
| Battery wiring inductance with no TVS | load-dump spike above 100 V on disconnect at full current | 2 x 5 kW TVS and 3.76 mF at the input; disconnect only at idle |
| Bolted output short | inductor current runaway | 62 A cycle-by-cycle limit, shutdown after 200 ms |
| Fan blocked or failed | HV heatsink at 119 C at 2 kW | NTC derating from 75 C; trip at 95 C |
| Precharge resistor bypassed (Q3/Q4 shorted) | 3.76 mF charged from a battery: a welded lug and an arc | precharge plus slow photovoltaic gate drive; check Q3/Q4 off-state before connecting |
| Reverse battery | nothing: Q1/Q2 block | do not "fix" Q1/Q2 with a diode or remove them |
| Pull-down resistors added to the battery-switch gates (as in rev A) | the photovoltaic drivers' 13 uA cannot lift the gates: 2 kW through the 47 ohm precharge resistor, which burns | only the single 10M (R11) from SW_G to MID; check SW_G before loading |
| LM5164 RON values changed without the formula | 40 kHz instead of 300 kHz: the aux inductors hit current limit, +15V sags, the gate drivers drop out under load | RON(k) = VOUT x 2500 / FSW(kHz): 120k and 27k (theory 3.10) |
