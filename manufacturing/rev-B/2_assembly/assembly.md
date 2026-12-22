# Solar inverter 48V 2kW assembly guide

Board rev B · 2026-12-21 · what the fab places, what you solder, how the board goes into its box

## 1. Summary

| | |
|---|---|
| Board | 258 x 204 mm, 4 layers, 1.6 mm |
| Assembly sides | top |
| Placed by the fab | 52 lines |
| Hand-soldered | 18 lines |
| Not populated (DNP) | 16 lines |
| Mechanical (holes, fiducials) | 22 lines |
| DFA findings | 0 high, 25 medium, 27 low |

## 2. Placed by the assembler

| Refs | Qty | Value | MPN | LCSC | Footprint | Notes |
|---|---|---|---|---|---|---|
| C1, C11, C36, C40, C55, C58, C63, C66, C76, C81, C84, C87, C88, C89, C90, C92, C94, C95, C98, C99, C100 | 21 | 100nF | - | C14663 | C_0603_1608Metric | - |
| C2, C14, C21, C54, C60, C86 | 6 | 2.2nF | - | C1604 | C_0603_1608Metric | - |
| C12, C19, C26, C27, C28, C29, C30, C31, C32, C33, C34, C35, C102, C103 | 14 | 2.2uF/100V | - | C153036 | C_1210_3225Metric | - |
| C13, C20 | 2 | 100nF/100V | - | C28233 | C_0805_2012Metric | - |
| C15, C22 | 2 | 3.3nF | - | C1613 | C_0603_1608Metric | - |
| C16, C23, C45, C77, C80 | 5 | 100pF | - | C14858 | C_0603_1608Metric | - |
| C17, C18, C24, C25 | 4 | 22uF | - | C45783 | C_0805_2012Metric | - |
| C37, C38, C41, C42, C56, C57, C59, C64, C65, C67, C68, C82, C83, C85, C91, C93 | 16 | 1uF | - | C28323 | C_0805_2012Metric | - |
| C39, C43, C44, C69, C70, C71, C72, C73, C74, C75, C101 | 11 | 10uF | - | C15850 | C_0805_2012Metric | - |
| C46 | 1 | 47pF/1kV | - | C60331 | C_1206_3216Metric | Secondary RC snubber, bench-tune with the 220R 2W (start value; ~1.3 W at 48 V in). |
| C52, C53, C61, C62, C104, C105 | 6 | 100nF/630V | - | C23743 | C_1812_4532Metric | 1812 X7R 630 V at the H bridge: the high-frequency part of the HF-leg commutation loop. |
| C96, C97 | 2 | 30pF | - | C1658 | C_0603_1608Metric | - |
| D1, D2 | 2 | 5.0SMDJ60A | 5.0SMDJ60A | C2990376 | D_SMC | 5 kW, 60 V standoff, 96.8 V clamp at 52 A: keeps load-dump spikes under the 100 V FET rating together with the 3.8 mF bulk. Do not use a 600 W SMBJ. |
| D3 | 1 | BZT52C15 | - | C2932746 | D_SOD-123 | - |
| D4, D5 | 2 | SS510 | - | C65010 | D_SMA | - |
| D6, D7 | 2 | ES1D | - | C445494 | D_SMA | - |
| D8, D9 | 2 | BAT54S | - | C47546 | SOT-23 | - |
| D14, D17 | 2 | M7 | - | C95872 | D_SMA | - |
| D15 | 1 | green | - | C12624 | LED_0603_1608Metric | - |
| D16 | 1 | red | - | C2286 | LED_0603_1608Metric | - |
| L1 | 1 | 100uH | - | C83468 | L_Sunlord_SWPA8040S | - |
| L2 | 1 | 47uH | - | C36414 | L_Sunlord_SWPA6045S | - |
| Q5, Q19, Q20, Q21 | 4 | AO3400A | - | C20917 | SOT-23 | - |
| Q18, Q22 | 2 | AO3401A | - | C15127 | SOT-23 | - |
| R1, R84, R86, R87 | 4 | 1k | - | C21190 | R_0603_1608Metric | - |
| R2, R17 | 2 | 200k | - | C25811 | R_0603_1608Metric | - |
| R3, R25, R27, R29, R31, R33, R35, R37, R39, R44, R56, R58, R60, R62, R64, R67, R68, R74, R78, R80, R83, R85, R88, R89, R90 | 25 | 10k | - | C25804 | R_0603_1608Metric | - |
| R4, R5, R6, R7, R24, R26, R28, R30, R32, R34, R36, R38, R57, R59, R61, R63 | 16 | 4.7R | - | C23164 | R_0603_1608Metric | - |
| R9 | 1 | 1.5k | - | C26030 | R_1206_3216Metric | - |
| R10, R15, R21, R23, R69, R82, R92, R93 | 8 | 100k | - | C25803 | R_0603_1608Metric | - |
| R11 | 1 | 10M | - | C7250 | R_0603_1608Metric | - |
| R12, R18, R51, R52, R53, R71, R72, R73, R75, R76, R77 | 11 | 1M | - | C17927 | R_1206_3216Metric | - |
| R13, R19 | 2 | 51k | - | C23196 | R_0603_1608Metric | - |
| R14 | 1 | 120k | - | C25808 | R_0603_1608Metric | - |
| R16 | 1 | 8.2k | - | C25981 | R_0603_1608Metric | - |
| R20 | 1 | 27k | - | C22967 | R_0603_1608Metric | - |
| R22 | 1 | 56k | - | C23206 | R_0603_1608Metric | - |
| R40, R42, R65, R66 | 4 | 2.2k | - | C4190 | R_0603_1608Metric | - |
| R41, R43 | 2 | 10R | - | C22859 | R_0603_1608Metric | - |
| R45 | 1 | 10R 1206 | - | C17903 | R_1206_3216Metric | - |
| R46, R70, R81, R91 | 4 | 100R | - | C22775 | R_0603_1608Metric | - |
| R47 | 1 | 220R 2W | - | C965941 | R_2512_6332Metric | - |
| R48, R49, R50 | 3 | 75k | - | C17986 | R_1206_3216Metric | - |
| R54 | 1 | 9.1k | - | C23260 | R_0603_1608Metric | - |
| R55, R79, R94, R95 | 4 | 0R | - | C21189 | R_0603_1608Metric | - |
| TH1 | 1 | NTC 10k | NCP18XH103F03RB | C13564 | R_0603_1608Metric | Beta 3380 K NTC on the battery-side FET block (TH1). |
| U2, U3 | 2 | VOM1271T | VOM1271T | C146286 | SOP-4_3.8x4.1mm_P2.54mm | Photovoltaic MOSFET driver: two in series make the floating 13-14 V gate drive of the back-to-back battery switch. Output is ~13 uA at the 8.8 mA LED current: never add gate pull-downs below 10M on SW_G (docs/review.md 1.1). |
| U4, U5 | 2 | LM5164 | LM5164DDAR | C477928 | HSOP-8-1EP_3.9x4.9mm_P1.27mm_EP2.41x3.1mm | - |
| U6, U7, U9, U10 | 4 | UCC21520DW | UCC21520DWR | C601651 | SOIC-16W_7.5x10.3mm_P1.27mm | DO NOT SUBSTITUTE on the HV side (U9, U10): 5.7 kV rms reinforced isolated dual driver, 100 V/ns CMTI, 8 V UVLO. A non-isolated or 2.5 kV driver breaks the barrier. U6/U7 (PSFB) use the same part for its floating high side. |
| U8, U12 | 2 | AMC3330 | AMC3330DWER | C2999368 | SOIC-16W_7.5x10.3mm_P1.27mm | DO NOT SUBSTITUTE: reinforced isolated amplifier with its own isolated DC/DC (no HV-side supply needed), +-1 V input, 8 mm creepage package. |
| U13 | 1 | STM32G474RET6 | STM32G474RET6 | C521608 | LQFP-64_10x10mm_P0.5mm | - |
| Y1 | 1 | 8MHz | X50328MSB2GI | C115962 | Crystal_SMD_5032-2Pin_5.0x3.2mm | - |


The fab's BOM and pick-and-place files (`jlc_bom.csv`, `jlc_cpl.csv`, rotations corrected per footprint) are next to this file.

## 3. Hand-soldered after assembly

| Refs | Qty | Value | MPN | LCSC | Footprint | Notes |
|---|---|---|---|---|---|---|
| C3, C4, C5, C6, C7, C8, C9, C10 | 8 | 470uF/100V | 100ZLH470MEFC18X25 | C1582113 | CP_Radial_D18.0mm_P7.50mm | hand-solder: radial electrolytic; DO NOT SUBSTITUTE with a standard-ESR part: low-impedance ZLH series; eight share ~22 A rms of PSFB input ripple at 2 kW.; 27 mm tall |
| C47, C48, C49 | 3 | 470uF/400V | LGW2G471MELC40 | C3722071 | CP_Radial_D35.0mm_P10.00mm_SnapIn | hand-solder: snap-in electrolytic; DO NOT SUBSTITUTE with a general-purpose 85 C or lower-ripple part: 2.85 A at 120 Hz each, 105 C, 3000 h. Three carry 6.2 A at 120 Hz plus ~8 A at 40 kHz at 2 kW.; 45 mm tall |
| C50, C51 | 2 | 1uF/450V | B32672P4105K000 | C361367 | C_Rect_L18.0mm_W9.0mm_P15.00mm_FKS3_FKP3 | hand-solder: film capacitor; Polypropylene snubber/decoupling for the SiC leg; keep it within 10 mm of Q14/Q15.; 18 mm tall |
| C78, C79 | 2 | 3.3uF X2 | B32924C3335M000 | C125450 | C_Rect_L31.5mm_W15.0mm_P27.50mm_MKS4 | hand-solder: film capacitor; DO NOT SUBSTITUTE with a non-safety (non-X2) film capacitor: it is across the 120 V output. Polypropylene, 305 V AC.; 25 mm tall |
| D10, D11, D12, D13 | 4 | IDH10G65C6 | IDH10G65C6 | C535873 | TO-220-2_Vertical | hand-solder: TO-220 bolted to the HV heatsink before soldering (alumina insulator + grease); DO NOT SUBSTITUTE with silicon fast-recovery diodes: at 100 kHz ripple and 390 V the recovery loss and ringing overheat them. Any 650 V >= 10 A SiC Schottky with Vf <= 1.5 V at 10 A works (FFSP1065A, C3D10065A).; 19 mm tall |
| J6 | 1 | CT | - | C158012 | JST_XH_B2B-XH-A_1x02_P2.50mm_Vertical | hand-solder: JST XH, cable to the FC-ULCT1013-1:100-35A current transformer on T1's secondary lead; 7 mm tall |
| J16 | 1 | SWD | - | C492404 | PinHeader_1x05_P2.54mm_Vertical | hand-solder: pin header; 8.5 mm tall |
| J17 | 1 | UART | - | C2937625 | PinHeader_1x03_P2.54mm_Vertical | hand-solder: pin header; 8.5 mm tall |
| J18 | 1 | REMOTE | - | C492401 | PinHeader_1x02_P2.54mm_Vertical | hand-solder: pin header; 8.5 mm tall |
| J19 | 1 | NTC HV sink | - | C158012 | JST_XH_B2B-XH-A_1x02_P2.50mm_Vertical | hand-solder: JST XH, cable to a ring-lug 10k NTC on the (earthed) HV heatsink; 7 mm tall |
| J20 | 1 | NTC T1 | - | C158012 | JST_XH_B2B-XH-A_1x02_P2.50mm_Vertical | hand-solder: JST XH, cable to a 10k NTC taped into T1's winding; 7 mm tall |
| J21 | 1 | FAN 12V | - | C158012 | JST_XH_B2B-XH-A_1x02_P2.50mm_Vertical | hand-solder: JST XH, 60 mm 12 V fan (PWM-limited to 12 V average); 7 mm tall |
| K1, K2 | 2 | SLA-12VDC-SL-A | SLA-12VDC-SL-A | C55194 | Relay_SPST_RAYEX-L90AS | hand-solder: 30 A power relay; 30 A 250 V AC SPST-NO, 160 ohm 12 V coil, on the T90/L90 footprint (verify the pin pattern against the SLA drawing before ordering). Coil driven from 15.8 V with PWM economy (100 % for 100 ms, then ~38 %).; 27.6 mm tall |
| PS1, PS2, PS3 | 3 | MGJ2D151802SC | MGJ2D151802SC | C7598614 | Converter_DCDC_Murata_MGJ2DxxxxxxSC_THT | hand-solder: SIP-7 module; DO NOT SUBSTITUTE for production: Murata MGJ2D151802SC (5.2 kV DC, partial-discharge characterised, low coupling capacitance). The LCSC stock line is an EVISUN pin-compatible part, acceptable for the bench prototype only.; 12.5 mm tall |
| Q14, Q15 | 2 | IMW65R039M1H | IMW65R039M1HXKSA1 | C3278949 | TO-247-3_Vertical | hand-solder: TO-247 bolted to the HV heatsink before soldering (alumina insulator + grease); DO NOT SUBSTITUTE: SiC 650 V 39 mOhm, HF leg at 40 kHz hard switching. A superjunction MOSFET here dies from body-diode reverse recovery. Driven +18 / -2.5 V.; 21 mm tall |
| Q16, Q17 | 2 | IPW60R018CFD7 | IPW60R018CFD7 | C537443 | TO-247-3_Vertical | hand-solder: TO-247 bolted to the HV heatsink before soldering (alumina insulator + grease); DO NOT SUBSTITUTE with a non-fast-diode (C7/P7) part: the LF leg's body diode carries the freewheel current at the 60 Hz zero crossings; CFD7 has the fast, rugged body diode.; 21 mm tall |
| R8 | 1 | 47R 5W | AC05000004709JAC00 | C1364887 | R_Axial_Power_L20.0mm_W6.4mm_P25.40mm | hand-solder: axial power resistor; Precharge: 6.4 J per battery connection (3.8 mF to 58.4 V); a cement or wirewound part that takes a 10x 5 s overload. Do not use a metal-film 5 W part.; 8 mm tall |
| U1, U11 | 2 | ACS758LCB-100B | ACS758LCB-100B-PFF-T | C82405 | Allegro_CB_PFF | hand-solder: CB through-hole package; DO NOT SUBSTITUTE with the JSMSEMI copy (C6396158, 1.5 mOhm vs 0.1 mOhm conductor, unknown isolation). Run at 3.3 V: 13.2 mV/A ratiometric (verify sensitivity and offset at 3.3 V on the bench, the datasheet is at 5 V).; 8 mm tall |


Order: tallest last. Through-hole connectors go in from the top side, soldered from the bottom; check the footprint's pin 1 against the schematic.

## 4. Not populated

| Refs | Qty | Value | MPN | LCSC | Footprint | Notes |
|---|---|---|---|---|---|---|
| H1, H3 | 2 | M4 | - | - | MountingHole_4.3mm_M4_Pad_Via | DNP; through-hole; Battery-side corner mounting holes (H1, H3), plated, no net (the chassis bonds them; PE is not routed across the barrier). |
| H2, H4 | 2 | M4 PE | - | - | MountingHole_4.3mm_M4_Pad_Via | DNP; through-hole; HV-side corner mounting holes (H2, H4), plated, bonded to PE through the standoffs. |
| J1 | 1 | BAT+ | - | - | MountingHole_5.3mm_M5_Pad_Via | DNP; through-hole; M5 bolt pad (5.3 mm hole; M6 is over JLCPCB's 6.3 mm drill limit): battery + through an external 150 A class-T fuse within 30 cm of the battery (mandatory). |
| J2 | 1 | BAT- | - | - | MountingHole_5.3mm_M5_Pad_Via | DNP; through-hole; M5 bolt pad: battery -. Bond the battery negative to the chassis / PE (docs/safety.md). |
| J3 | 1 | Lr / T1 SW_A | - | - | MountingHole_5.3mm_M5_Pad_Via | DNP; through-hole; M5 pad: Lr (0.1-0.2 uH, or a strap) from SW_A. |
| J4 | 1 | Lr / T1 PRI_A | - | - | MountingHole_5.3mm_M5_Pad_Via | DNP; through-hole; M5 pad: Lr to T1 primary start, clamp diodes D4/D5. |
| J5 | 1 | T1 SW_B | - | - | MountingHole_5.3mm_M5_Pad_Via | DNP; through-hole; M5 pad: T1 primary end. |
| J7 | 1 | T1 SEC_A | - | - | MountingHole_4.3mm_M4_Pad_Via | DNP; through-hole; M4 pad: T1 secondary (27 t), through the CT. |
| J8 | 1 | T1 SEC_B | - | - | MountingHole_4.3mm_M4_Pad_Via | DNP; through-hole |
| J9 | 1 | Lo in | - | - | MountingHole_4.3mm_M4_Pad_Via | DNP; through-hole; M4 pad: PSFB output inductor Lo (407 uH at 0 A, 58 t AWG14 on a 57 mm 60u MPP / Kool Mu toroid). |
| J10 | 1 | Lo out | - | - | MountingHole_4.3mm_M4_Pad_Via | DNP; through-hole |
| J11 | 1 | Lout in | - | - | MountingHole_4.3mm_M4_Pad_Via | DNP; through-hole; M4 pad: output filter inductor Lout (367 uH at 0 A, 39 t 2x AWG15 on two stacked 57 mm 60u MPP toroids). |
| J12 | 1 | Lout out | - | - | MountingHole_4.3mm_M4_Pad_Via | DNP; through-hole |
| J13 | 1 | AC L | - | - | MountingHole_5.3mm_M5_Pad_Via | DNP; through-hole; M5 pad: AC output line (ring lug, 12 AWG). |
| J14 | 1 | AC N | - | - | MountingHole_5.3mm_M5_Pad_Via | DNP; through-hole |
| J15 | 1 | PE | - | - | MountingHole_5.3mm_M5_Pad_Via | DNP; through-hole |


## 5. Connector positions

| Ref | Value | Footprint | Side | X (mm) | Y (mm) | Rotation | Pins |
|---|---|---|---|---|---|---|---|
| J1 | BAT+ | MountingHole:MountingHole_5.3mm_M5_Pad_Via | top | 39 | 9 | 0 | 1 |
| J2 | BAT- | MountingHole:MountingHole_5.3mm_M5_Pad_Via | top | 8 | 163 | 0 | 1 |
| J3 | Lr / T1 SW_A | MountingHole:MountingHole_5.3mm_M5_Pad_Via | top | 10.5 | 117.5 | 0 | 1 |
| J4 | Lr / T1 PRI_A | MountingHole:MountingHole_5.3mm_M5_Pad_Via | top | 55.6 | 131 | 0 | 1 |
| J5 | T1 SW_B | MountingHole:MountingHole_5.3mm_M5_Pad_Via | top | 66 | 118 | 0 | 1 |
| J6 | CT | Connector_JST:JST_XH_B2B-XH-A_1x02_P2.50mm_Vertical | top | 62 | 197 | 0 | 2 |
| J7 | T1 SEC_A | MountingHole:MountingHole_4.3mm_M4_Pad_Via | top | 152 | 28 | 0 | 1 |
| J8 | T1 SEC_B | MountingHole:MountingHole_4.3mm_M4_Pad_Via | top | 166 | 28 | 0 | 1 |
| J9 | Lo in | MountingHole:MountingHole_4.3mm_M4_Pad_Via | top | 138.5 | 28 | 0 | 1 |
| J10 | Lo out | MountingHole:MountingHole_4.3mm_M4_Pad_Via | top | 180 | 28 | 0 | 1 |
| J11 | Lout in | MountingHole:MountingHole_4.3mm_M4_Pad_Via | top | 195 | 30 | 0 | 1 |
| J12 | Lout out | MountingHole:MountingHole_4.3mm_M4_Pad_Via | top | 145 | 121 | 0 | 1 |
| J13 | AC L | MountingHole:MountingHole_5.3mm_M5_Pad_Via | top | 148.5 | 165.5 | 0 | 1 |
| J14 | AC N | MountingHole:MountingHole_5.3mm_M5_Pad_Via | top | 148 | 196.5 | 0 | 1 |
| J15 | PE | MountingHole:MountingHole_5.3mm_M5_Pad_Via | top | 172 | 196.5 | 0 | 1 |
| J16 | SWD | Connector_PinHeader_2.54mm:PinHeader_1x05_P2.54mm_Vertical | top | 22 | 198 | 90 | 5 |
| J17 | UART | Connector_PinHeader_2.54mm:PinHeader_1x03_P2.54mm_Vertical | top | 38 | 198 | 90 | 3 |
| J18 | REMOTE | Connector_PinHeader_2.54mm:PinHeader_1x02_P2.54mm_Vertical | top | 50 | 198 | 90 | 2 |
| J19 | NTC HV sink | Connector_JST:JST_XH_B2B-XH-A_1x02_P2.50mm_Vertical | top | 75 | 197 | 0 | 2 |
| J20 | NTC T1 | Connector_JST:JST_XH_B2B-XH-A_1x02_P2.50mm_Vertical | top | 88 | 197 | 0 | 2 |
| J21 | FAN 12V | Connector_JST:JST_XH_B2B-XH-A_1x02_P2.50mm_Vertical | top | 101 | 197 | 0 | 2 |

## 6. Before power

Read `docs/safety.md` and follow `docs/test_plan.md`. Compare the board with the pictures in `images/`: every polarised
part (diodes, LEDs, ICs, electrolytics) the right way round. Then check for solder bridges on the fine-pitch parts.

- SAFE-3: HV side conformal-coated; two-pole output disconnect (line and neutral relays); chassis and PE bonded through the two HV-side M4 corner holes (H2, H4) and the PE stud.
- MECH-1: One 258 x 204 mm 4-layer board (2 oz outer copper) with the magnetics, two heatsinks and a 60 mm fan bolted to it; M4 corner holes.
