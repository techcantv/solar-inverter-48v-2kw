"""Generate the KiCad schematic of Solar inverter 48V 2kW (rev A power + control board).

    python3 -m npi.sch.check hardware/gen_sch.py      # regenerate + netlist parity + ERC + BOM

Architecture (docs/theory.md has every calculation):

  BAT+ ── ACS758 ── VIN ─┬─ 8x470uF/100V + 12x2.2uF ── PSFB full bridge (8x IPT015N10N5, 50 kHz, ZVS)
  BAT- ── back-to-back   │                                 │ Lr + T1 (E65/32/27 N97, 4:27) + CT, OFF-BOARD
          switch (4x IPT015N10N5, photovoltaic gate drive) │
                                                          SiC bridge rectifier (4x IDH10G65C6)
                                                           │ Lo 330 uH (off-board)
                                                     HV bus 230 V, 3x470uF/400V
                                                           │
                       mixed-frequency H bridge: HF leg 40 kHz SiC (IMW65R039M1H), LF leg 60 Hz (IPW60R018CFD7)
                                                           │ Lout 367 uH (off-board) + 6.6 uF X2
                                                     ACS758 ── 2x 30 A relay ── 120 V AC out (L, N, PE)

Grounds: GND is the battery-side (SELV) ground after the battery switch; HVN is the HV bus negative, isolated
from GND by T1, the AMC3330 isolated amplifiers, the UCC21520 isolated gate drivers, the MGJ2 isolated gate
supplies, the ACS758 Hall sensor and the CT. Every part crossing that barrier is named in parts.toml as
"do not substitute". The magnetics (Lr, T1, CT, Lo, Lout) are wound parts bolted to M4/M5 pads on this board.
"""

import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from sch_lib import Design, R, C, LED  # noqa: E402

OUT = os.environ.get("PRODUCT_STUDIO_BUILD") or os.path.join(HERE, "solar_inverter_48v_2kw")

# footprints
FP_R1206 = "Resistor_SMD:R_1206_3216Metric"
FP_R0805 = "Resistor_SMD:R_0805_2012Metric"
FP_R2512 = "Resistor_SMD:R_2512_6332Metric"
FP_TOLL = "Package_TO_SOT_SMD:Infineon_PG-HSOF-8-1_ThermalVias"
FP_TO247 = "Package_TO_SOT_THT:TO-247-3_Vertical"
FP_TO220_2 = "Package_TO_SOT_THT:TO-220-2_Vertical"
FP_M5 = "MountingHole:MountingHole_5.3mm_M5_Pad_Via"
FP_M4 = "MountingHole:MountingHole_4.3mm_M4_Pad_Via"
FP_XH2 = "Connector_JST:JST_XH_B2B-XH-A_1x02_P2.50mm_Vertical"
FP_HSOP = "Package_SO:HSOP-8-1EP_3.9x4.9mm_P1.27mm_EP2.41x3.1mm"   # no 0.2 mm thermal vias (JLC min 0.3)
FP_RELAY ="Relay_THT:Relay_SPST_RAYEX-L90AS"   # T90 / L90 / Songle SLA 30 A outline (pads 13, 14, A1, A2)

d = Design(OUT, "Solar inverter 48V 2kW")
d.mpn = {
    "8MHz": "X50328MSB2GI",
    "IPT015N10N5": "IPT015N10N5", "IMW65R039M1H": "IMW65R039M1HXKSA1", "IPW60R018CFD7": "IPW60R018CFD7",
    "IDH10G65C6": "IDH10G65C6", "UCC21520DW": "UCC21520DWR", "AMC3330": "AMC3330DWER",
    "ACS758LCB-100B": "ACS758LCB-100B-PFF-T", "STM32G474RET6": "STM32G474RET6", "LM5164": "LM5164DDAR",
    "VOM1271T": "VOM1271T", "MGJ2D151802SC": "MGJ2D151802SC", "SLA-12VDC-SL-A": "SLA-12VDC-SL-A",
    "5.0SMDJ60A": "5.0SMDJ60A", "470uF/100V": "100ZLH470MEFC18X25", "470uF/400V": "LGW2G471MELC40",
    "3.3uF X2": "B32924C3335M000", "1uF/450V": "B32672P4105K000", "47R 5W": "AC05000004709JAC00",
    "NTC 10k": "NCP18XH103F03RB",
}
d.lcsc = {
    # power semiconductors (do not substitute: parts.toml)
    "IPT015N10N5": "C108964", "IMW65R039M1H": "C3278949", "IPW60R018CFD7": "C537443", "IDH10G65C6": "C535873",
    "5.0SMDJ60A": "C2990376", "SS510": "C65010", "ES1D": "C445494", "M7": "C95872", "BAT54S": "C47546",
    "BZT52C15": "C2932746", "AO3400A": "C20917", "AO3401A": "C15127",
    # ICs and modules
    "UCC21520DW": "C601651", "AMC3330": "C2999368", "ACS758LCB-100B": "C82405", "STM32G474RET6": "C521608",
    "LM5164": "C477928", "VOM1271T": "C146286", "MGJ2D151802SC": "C7598614", "SLA-12VDC-SL-A": "C55194",
    "0R": "C21189",
    # capacitors
    "470uF/100V": "C1582113", "470uF/400V": "C3722071", "2.2uF/100V": "C153036", "100nF/100V": "C28233",
    "3.3uF X2": "C125450", "1uF/450V": "C361367", "100nF/630V": "C23743", "47pF/1kV": "C60331",
    "100nF": "C14663", "1uF": "C28323", "10uF": "C15850", "22uF": "C45783", "2.2nF": "C1604", "3.3nF": "C1613",
    "100pF": "C14858", "30pF": "C1658", "8MHz": "C115962",
    # resistors
    "10k": "C25804", "100k": "C25803", "1k": "C21190", "1M": "C17927", "75k": "C17986", "4.7R": "C23164",
    "2.2k": "C4190", "100R": "C22775", "51k": "C23196", "56k": "C23206", "8.2k": "C25981", "200k": "C25811",
    "10R": "C22859", "220k": "C22961", "1.5k": "C26030", "10M": "C7250", "120k": "C25808", "27k": "C22967",
    "10R 1206": "C17903", "9.1k": "C23260", "220R 2W": "C965941", "47R 5W": "C1364887", "NTC 10k": "C13564",
    # inductors, LEDs, connectors
    "100uH": "C83468", "47uH": "C36414", "green": "C12624", "red": "C2286",
    "CT": "C158012", "NTC HV sink": "C158012", "NTC T1": "C158012", "FAN 12V": "C158012", "SWD": "C492404", "UART": "C2937625", "REMOTE": "C492401",
}

s = d.sheet("inverter.kicad_sch", "48 V to 120 V AC 2 kW pure sine inverter")
s.text("Solar inverter 48V 2kW rev A: two-stage HF design (PSFB 48 V -> 230 V bus, SiC H bridge -> 120 V AC). "
       "HVN/HVP/AC nets are HAZARDOUS (up to 260 V DC): keep the 6.4 mm barrier to GND-side copper.", 20, 18)


_gate_n = [0]


def fet_with_gate(value, lib, fp, drain, source, drive_net, pulldown=True, pulldown_at_driver=False):
    """A power FET whose gate is driven from drive_net through 4.7 ohm, with 10k to its source (pulldown=False
    for a gate driven by a microamp source such as a photovoltaic driver: 10k would short it).
    pulldown_at_driver: the 10k goes from the driver side of the 4.7 ohm to the source (10.0047k gate to source,
    the same hold-off). Used for the PSFB: the 10k sits at the driver, away from the half-bridge cells (rev B),
    and the gate pin is not a path to GND for the power check's loop (docs/review.md 4.6)."""
    _gate_n[0] += 1
    g = f"G{_gate_n[0]}"
    s.place(lib, "Q", value, {"1": g, "2": drain, "3": source} if lib == "Transistor_FET:Q_NMOS_GDS"
            else {"G": g, "D": drain, "S": source}, footprint=fp)
    R(s, "4.7R", drive_net, g)
    if pulldown:
        R(s, "10k", drive_net if pulldown_at_driver else g, source)


def pad(value, net, fp=FP_M5):
    """A bolt pad (ring lug) for battery, AC and off-board magnetics connections."""
    s.place("Connector_Generic:Conn_01x01", "J", value, {"1": net}, footprint=fp)


def ucc21520(ina, inb, vdda, outa, vssa, vddb, outb, vssb):
    s.place("Driver_FET:UCC21520DW", "U", "UCC21520DW",
            {"1": ina, "2": inb, "3": "+3V3", "4": "GND", "5": "DRV_DIS", "6": f"DT_{ina}", "7": None,
             "8": "+3V3", "9": vssb, "10": outb, "11": vddb, "12": None, "13": None, "14": vssa, "15": outa,
             "16": vdda})
    R(s, "2.2k", f"DT_{ina}", "GND")       # 22 ns minimum dead time floor (HRTIM sets the real one)
    C(s, "100nF", "+3V3", "GND")
    C(s, "1uF", vdda, vssa)
    C(s, "1uF", vddb, vssb)


# ---------------------------------------------------------------- battery input --------------------------------
d.group = "Battery input"
# M5 bolt pads: JLCPCB drills at most 6.3 mm, so an M6 clearance hole (6.4 mm) cannot be made; an M5 lug on
# 35 mm^2 cable carries the 50 A (100 A for 5 s) with margin.
pad("BAT+", "BAT+", FP_M5)
pad("BAT-", "BAT_N", FP_M5)
s.place("Sensor_Current:ACS758xCB-100B-PFF", "U", "ACS758LCB-100B",
        {"VCC": "+3V3_SNS", "GND": "GND", "VIOUT": "IIN_RAW", "IP+": "BAT+", "IP-": "VIN"})
C(s, "100nF", "+3V3_SNS", "GND")
R(s, "1k", "IIN_RAW", "IIN")
C(s, "2.2nF", "IIN", "GND")
for _ in range(2):
    s.place("Device:D_Zener", "D", "5.0SMDJ60A", {"K": "VIN", "A": "GND"}, footprint="Diode_SMD:D_SMC")
for _ in range(8):
    C(s, "470uF/100V", "VIN", "GND", footprint="Capacitor_THT:CP_Radial_D18.0mm_P7.50mm")
# battery voltage: 200k / 10k -> 63 V full scale
R(s, "200k", "VIN", "VBAT_S")
R(s, "10k", "VBAT_S", "GND")
C(s, "100nF", "VBAT_S", "GND")

# ---------------------------------------------------------------- battery switch -------------------------------
# Back-to-back low-side switch, common source MID: Q_A pair blocks reverse polarity, Q_B pair is the on/off and
# precharge switch. The 47R 5W precharge resistor across Q_B charges the input caps and powers the aux supplies
# while the switch is open. Gate drive: two VOM1271 photovoltaic drivers in series (~13-14 V floating, ~13 uA):
# about 85 ms to turn on, so the firmware closes it only after precharge and opens it only at zero current.
d.group = "Battery switch"
# The VOM1271 pair sources only ~13 uA (15 uA typ at 10 mA LED), so the four gates get NO 10k pull-downs (four
# of them, 2.5k, held SW_G at ~0.02 V in rev A): one 10M to MID (1.5 uA at 15 V) holds them off if a driver
# is missing; the VOM1271's own turn-off circuit discharges them in normal use. docs/review.md item 1.
for _ in range(2):
    fet_with_gate("IPT015N10N5", "Transistor_FET:IPT015N10N5", FP_TOLL, "BAT_N", "MID", "SW_G", pulldown=False)
for _ in range(2):
    fet_with_gate("IPT015N10N5", "Transistor_FET:IPT015N10N5", FP_TOLL, "GND", "MID", "SW_G", pulldown=False)
s.place("Device:D_Zener", "D", "BZT52C15", {"K": "SW_G", "A": "MID"}, footprint="Diode_SMD:D_SOD-123")
s.place("Device:R", "R", "47R 5W", {"1": "MID", "2": "GND"},
        footprint="Resistor_THT:R_Axial_Power_L20.0mm_W6.4mm_P25.40mm")
s.place("Isolator:EL817", "U", "VOM1271T", {"1": "PV_A", "2": "PV_K1", "4": "SW_G", "3": "PV_MID"},
        footprint="Package_SO:SOP-4_3.8x4.1mm_P2.54mm")
s.place("Isolator:EL817", "U", "VOM1271T", {"1": "PV_K1", "2": "PV_K2", "4": "PV_MID", "3": "MID"},
        footprint="Package_SO:SOP-4_3.8x4.1mm_P2.54mm")
# LED current (15.8 V - 2 x 1.3 V) / 1.5k = 8.8 mA (rev A: 2.2k, 6 mA, ~8 uA out); 0.14 W, 1206 (0.25 W)
R(s, "1.5k", "+15V", "PV_A", footprint=FP_R1206)
s.place("Transistor_FET:AO3400A", "Q", "AO3400A", {"G": "SW_EN", "S": "GND", "D": "PV_K2"})
R(s, "100k", "SW_EN", "GND")
R(s, "10M", "SW_G", "MID")

# ---------------------------------------------------------------- aux supplies ---------------------------------
d.group = "Aux 15 V"
s.place("Regulator_Switching:LM5164DDA", "U", "LM5164",
        {"GND": "GND", "VIN": "VIN", "EN/UVLO": "EN15", "RON": "RON15", "FB": "FB15", "PGOOD": None,
         "BST": "BST15", "SW": "SW15", "EP": "GND"}, footprint=FP_HSOP)
R(s, "1M", "VIN", "EN15", footprint=FP_R1206)       # UVLO: 1M / 51k -> starts at ~31 V
R(s, "51k", "EN15", "GND")
# RON(k) = VOUT x 2500 / FSW(kHz): 15.8 x 2500 / 120 = 329 kHz (rev A had 1M: 39.5 kHz)
R(s, "120k", "RON15", "GND")
C(s, "2.2uF/100V", "VIN", "GND", footprint="Capacitor_SMD:C_1210_3225Metric")
C(s, "100nF/100V", "VIN", "GND", footprint="Capacitor_SMD:C_0805_2012Metric")
C(s, "2.2nF", "BST15", "SW15")
s.place("Device:L", "L", "100uH", {"1": "SW15", "2": "+15V"}, footprint="Inductor_SMD:L_Sunlord_SWPA8040S")
R(s, "100k", "+15V", "FB15")
R(s, "8.2k", "FB15", "GND")                          # 1.2 V x (1 + 100/8.2) = 15.8 V
R(s, "200k", "SW15", "RIP15")                        # type-3 ripple injection (COT), ~50 mV on RIP15
C(s, "3.3nF", "RIP15", "+15V")
C(s, "100pF", "RIP15", "FB15")
C(s, "22uF", "+15V", "GND")
C(s, "22uF", "+15V", "GND")

d.group = "Aux 3.3 V"
s.place("Regulator_Switching:LM5164DDA", "U", "LM5164",
        {"GND": "GND", "VIN": "VIN", "EN/UVLO": "EN3", "RON": "RON3", "FB": "FB3", "PGOOD": None,
         "BST": "BST3", "SW": "SW3", "EP": "GND"}, footprint=FP_HSOP)
R(s, "1M", "VIN", "EN3", footprint=FP_R1206)
R(s, "51k", "EN3", "GND")
R(s, "27k", "RON3", "GND")                           # 3.34 x 2500 / 27 = 309 kHz (rev A 220k: 38 kHz)
C(s, "2.2uF/100V", "VIN", "GND", footprint="Capacitor_SMD:C_1210_3225Metric")
C(s, "100nF/100V", "VIN", "GND", footprint="Capacitor_SMD:C_0805_2012Metric")
C(s, "2.2nF", "BST3", "SW3")
s.place("Device:L", "L", "47uH", {"1": "SW3", "2": "+3V3"}, footprint="Inductor_SMD:L_Sunlord_SWPA6045S")
R(s, "100k", "+3V3", "FB3")
R(s, "56k", "FB3", "GND")                            # 1.2 V x (1 + 100/56) = 3.34 V
R(s, "100k", "SW3", "RIP3")
C(s, "3.3nF", "RIP3", "+3V3")
C(s, "100pF", "RIP3", "FB3")
C(s, "22uF", "+3V3", "GND")
C(s, "22uF", "+3V3", "GND")
s.place("Connector:TestPoint", "TP", "+15V", {"1": "+15V"}, footprint="TestPoint:TestPoint_Pad_D1.5mm")
s.place("Connector:TestPoint", "TP", "+3V3", {"1": "+3V3"}, footprint="TestPoint:TestPoint_Pad_D1.5mm")
s.place("Connector:TestPoint", "TP", "VIN", {"1": "VIN"}, footprint="TestPoint:TestPoint_Pad_D1.5mm")
s.place("Connector:TestPoint", "TP", "GND", {"1": "GND"}, footprint="TestPoint:TestPoint_Pad_D1.5mm")

# ---------------------------------------------------------------- PSFB primary ---------------------------------
# Phase-shifted full bridge, 50 kHz per leg, ZVS. Leg A = leading (SW_A), leg B = lagging (SW_B). Each switch
# is two IPT015N10N5 in parallel. Lr sits between SW_A and PRI_A (off-board); clamp diodes at PRI_A.
d.group = "PSFB bridge"
for sw in ("A", "B"):
    for _ in range(2):
        fet_with_gate("IPT015N10N5", "Transistor_FET:IPT015N10N5", FP_TOLL, "VIN", f"SW_{sw}", f"GH_{sw}",
                      pulldown_at_driver=True)
    for _ in range(2):
        fet_with_gate("IPT015N10N5", "Transistor_FET:IPT015N10N5", FP_TOLL, f"SW_{sw}", "GND", f"GL_{sw}",
                      pulldown_at_driver=True)
for _ in range(10):
    C(s, "2.2uF/100V", "VIN", "GND", footprint="Capacitor_SMD:C_1210_3225Metric")
s.place("Device:D_Schottky", "D", "SS510", {"K": "VIN", "A": "PRI_A"}, footprint="Diode_SMD:D_SMA")
s.place("Device:D_Schottky", "D", "SS510", {"K": "PRI_A", "A": "GND"}, footprint="Diode_SMD:D_SMA")
pad("Lr / T1 SW_A", "SW_A")
pad("Lr / T1 PRI_A", "PRI_A")
pad("T1 SW_B", "SW_B")

d.group = "PSFB drivers"
for sw in ("A", "B"):
    ucc21520(f"PWM_{sw}H", f"PWM_{sw}L", f"BOOT_{sw}", f"GH_{sw}", f"SW_{sw}", "+15V", f"GL_{sw}", "GND")
    s.place("Device:D", "D", "ES1D", {"K": f"BOOT_{sw}", "A": f"BOOTR_{sw}"}, footprint="Diode_SMD:D_SMA")
    R(s, "10R", "+15V", f"BOOTR_{sw}")
    C(s, "10uF", f"BOOT_{sw}", f"SW_{sw}")
C(s, "10uF", "+15V", "GND")
R(s, "10k", "DRV_DIS", "+3V3")                       # drivers disabled until the MCU pulls DRV_DIS low
# Current transformer (FC-ULCT1013-1:100-35A, 3.75 kV) on T1's secondary lead, wired to J: full-wave rectified,
# 10 ohm burden -> CS_PSFB (MCU COMP4, peak-current-mode control and cycle-by-cycle limit)
s.place("Connector_Generic:Conn_01x02", "J", "CT", {"1": "CT_A", "2": "CT_B"}, footprint=FP_XH2)
s.place("Diode:BAT54S", "D", "BAT54S", {"A": "GND", "K": "CS_RAW", "COM": "CT_A"})
s.place("Diode:BAT54S", "D", "BAT54S", {"A": "GND", "K": "CS_RAW", "COM": "CT_B"})
R(s, "10R 1206", "CS_RAW", "GND", footprint=FP_R1206)   # T1 secondary 15.4 A rms / 100 -> 0.24 W at the 4 kW surge
R(s, "100R", "CS_RAW", "CS_PSFB")
C(s, "100pF", "CS_PSFB", "GND")

# ---------------------------------------------------------------- rectifier, HV bus ------------------------------
d.group = "Rectifier and HV bus"
pad("T1 SEC_A", "SEC_A", FP_M4)
pad("T1 SEC_B", "SEC_B", FP_M4)
for a, k in (("SEC_A", "RECT_P"), ("SEC_B", "RECT_P"), ("HVN", "SEC_A"), ("HVN", "SEC_B")):
    s.place("Device:D", "D", "IDH10G65C6", {"K": k, "A": a}, footprint=FP_TO220_2)
# RC snubber across the secondary: 47 pF dissipates C x dV^2 x edges = ~1.3 W at 48 V in (bench-tune)
C(s, "47pF/1kV", "SEC_A", "SNB", footprint="Capacitor_SMD:C_1206_3216Metric")
R(s, "220R 2W", "SNB", "SEC_B", footprint=FP_R2512)
pad("Lo in", "RECT_P", FP_M4)
pad("Lo out", "HVP", FP_M4)
for _ in range(3):
    C(s, "470uF/400V", "HVP", "HVN", footprint="Capacitor_THT:CP_Radial_D35.0mm_P10.00mm_SnapIn")
for _ in range(2):
    C(s, "1uF/450V", "HVP", "HVN", footprint="Capacitor_THT:C_Rect_L18.0mm_W9.0mm_P15.00mm_FKS3_FKP3")
for _ in range(2):
    C(s, "100nF/630V", "HVP", "HVN", footprint="Capacitor_SMD:C_1812_4532Metric")
# bleeder: 3 x 75k = 225k, 0.26 W at 240 V, bus < 60 V within 7 min of a fault shutdown
R(s, "75k", "HVP", "BLD1", footprint=FP_R1206)
R(s, "75k", "BLD1", "BLD2", footprint=FP_R1206)
R(s, "75k", "BLD2", "HVN", footprint=FP_R1206)
# bus voltage: 3 x 1M + 9.1k -> 1/331: 0.70 V at 230 V, 0.91 V at the 300 V OV trip (AMC3330 +-1 V linear
# range; rev A's 10k put the trip at 0.997 V, on the edge of it)
R(s, "1M", "HVP", "VBD1", footprint=FP_R1206)
R(s, "1M", "VBD1", "VBD2", footprint=FP_R1206)
R(s, "1M", "VBD2", "VB_S", footprint=FP_R1206)
R(s, "9.1k", "VB_S", "HVN")
C(s, "2.2nF", "VB_S", "HVN")  # 22 us anti-alias; the 120 Hz bus ripple must reach the feed-forward


def amc3330(inp, inn, outp, outn, tag):
    s.place("Isolator_Analog:AMC3330", "U", "AMC3330",
            {"1": f"DCO_{tag}", "2": f"DCG_{tag}", "3": f"DCO_{tag}", "4": None, "5": f"HLDO_{tag}", "6": inp,
             "7": inn, "8": "HVN", "9": "GND", "10": outn, "11": outp, "12": "+3V3_SNS", "13": f"LDO_{tag}",
             "14": f"DIAG_{tag}", "15": "GND", "16": f"LDO_{tag}"})
    R(s, "0R", f"DCG_{tag}", "HVN")       # net tie: each AMC3330's DC/DC ground joins HVN right at its pins
    R(s, "10k", f"DIAG_{tag}", "+3V3_SNS")
    C(s, "100nF", "+3V3_SNS", "GND")
    C(s, "1uF", f"LDO_{tag}", "GND")
    C(s, "1uF", f"DCO_{tag}", f"DCG_{tag}")
    C(s, "100nF", f"DCO_{tag}", f"DCG_{tag}")
    C(s, "1uF", f"HLDO_{tag}", "HVN")
    C(s, "2.2nF", outp, outn)


amc3330("VB_S", "HVN", "VBUS_P", "VBUS_N", "VB")

# ---------------------------------------------------------------- inverter H bridge ------------------------------
# HF leg (SW_HF, 40 kHz unipolar SPWM): SiC. LF leg (SW_LF = output neutral side, 60 Hz square): CFD7 superjunction.
d.group = "Inverter bridge"
fet_with_gate("IMW65R039M1H", "Transistor_FET:Q_NMOS_GDS", FP_TO247, "HVP", "SW_HF", "GD_HFH")
fet_with_gate("IMW65R039M1H", "Transistor_FET:Q_NMOS_GDS", FP_TO247, "SW_HF", "HVN", "GD_HFL")
fet_with_gate("IPW60R018CFD7", "Transistor_FET:Q_NMOS_GDS", FP_TO247, "HVP", "SW_LF", "GD_LFH")
fet_with_gate("IPW60R018CFD7", "Transistor_FET:Q_NMOS_GDS", FP_TO247, "SW_LF", "HVN", "GD_LFL")
for _ in range(2):
    C(s, "100nF/630V", "HVP", "HVN", footprint="Capacitor_SMD:C_1812_4532Metric")
pad("Lout in", "SW_HF", FP_M4)
s.place("Connector:TestPoint", "TP", "HVN", {"1": "HVN"}, footprint="TestPoint:TestPoint_Pad_D1.5mm")

d.group = "HV gate drive"
ucc21520("PWM_HFH", "PWM_HFL", "HFH_VP", "GD_HFH", "HFH_VN", "LS_VP", "GD_HFL", "LS_VN")
ucc21520("PWM_LFH", "PWM_LFL", "LFH_VP", "GD_LFH", "LFH_VN", "LS_VP", "GD_LFL", "LS_VN")


def gate_supply(com, vp, vn):
    """MGJ2D151802SC isolated gate-drive supply: 15 V in, +18 V / -2.5 V out, 5.2 kV DC, SIP-7 with pins 3 and 4
    removed (the gap is the isolation creepage)."""
    s.place("Converter_DCDC_Isolated:MGJ2D151802SC", "PS", "MGJ2D151802SC",
            {"+VIN": "+15V_GD", "-VIN": "GND", "+VOUT": vp, "0V": com, "-VOUT": vn})
    C(s, "10uF", vp, com)
    C(s, "10uF", com, vn)


# The high-side supplies' 0V is a Kelvin return (SW_HF_K / SW_LF_K), joined to the switch node by a 0R net tie
# right at the FET's source pin (end of this file): the gate current returns along its own trace, not through
# the 16.7 A switch-node pour (rev B; docs/review.md section 4).
gate_supply("SW_HF_K", "HFH_VP", "HFH_VN")
gate_supply("SW_LF_K", "LFH_VP", "LFH_VN")
gate_supply("HVN", "LS_VP", "LS_VN")
# load switch: the gate supplies are off in search mode (saves ~0.8 W)
s.place("Transistor_FET:AO3401A", "Q", "AO3401A", {"G": "GDSW_G", "S": "+15V", "D": "+15V_GD"})
R(s, "10k", "+15V", "GDSW_G")
R(s, "10k", "GDSW_G", "GDSW_N")
s.place("Transistor_FET:AO3400A", "Q", "AO3400A", {"G": "GD_EN", "S": "GND", "D": "GDSW_N"})
R(s, "100k", "GD_EN", "GND")
C(s, "10uF", "+15V_GD", "GND")

# ---------------------------------------------------------------- output filter and relays -----------------------
d.group = "AC output"
pad("Lout out", "LOUT_A", FP_M4)
s.place("Sensor_Current:ACS758xCB-100B-PFF", "U", "ACS758LCB-100B",
        {"VCC": "+3V3_SNS", "GND": "GND", "VIOUT": "IOUT_RAW", "IP+": "LINE_F", "IP-": "LOUT_A"})
# IP+ / IP- swapped against rev A so the LINE_F tab faces K1 (pour layout): current into the load reads
# negative, the firmware inverts the sign (fw/pinmap.h note, docs/theory.md 5.3)
C(s, "100nF", "+3V3_SNS", "GND")
R(s, "100R", "IOUT_RAW", "IOUT")
C(s, "100pF", "IOUT", "GND")
for _ in range(2):
    C(s, "3.3uF X2", "LINE_F", "SW_LF", footprint="Capacitor_THT:C_Rect_L31.5mm_W15.0mm_P27.50mm_MKS4")
# output voltage, differential: (LINE_F - SW_LF) / 301, +-0.56 V at 120 V rms
for src, node in (("LINE_F", "VO_P"), ("SW_LF", "VO_N")):
    R(s, "1M", src, f"{node}1", footprint=FP_R1206)
    R(s, "1M", f"{node}1", f"{node}2", footprint=FP_R1206)
    R(s, "1M", f"{node}2", node, footprint=FP_R1206)
    R(s, "10k", node, "HVN")
C(s, "100pF", "VO_P", "VO_N")
amc3330("VO_P", "VO_N", "VOUT_P", "VOUT_N", "VO")
# two-pole disconnect: line and neutral each through a 30 A relay; coils economised by PWM (hold ~40 %)
s.place("Relay:AZSR131-1AE-12D", "K", "SLA-12VDC-SL-A", {"13": "LINE_F", "14": "AC_L", "A1": "+15V", "A2": "RLY_N"},
        footprint=FP_RELAY)
s.place("Relay:AZSR131-1AE-12D", "K", "SLA-12VDC-SL-A", {"13": "SW_LF", "14": "AC_N", "A1": "+15V", "A2": "RLY_N"},
        footprint=FP_RELAY)
s.place("Device:D", "D", "M7", {"K": "+15V", "A": "RLY_N"}, footprint="Diode_SMD:D_SMA")
s.place("Transistor_FET:AO3400A", "Q", "AO3400A", {"G": "RLY_G", "S": "GND", "D": "RLY_N"})
R(s, "100R", "RLY_PWM", "RLY_G")
R(s, "100k", "RLY_G", "GND")
pad("AC L", "AC_L")
pad("AC N", "AC_N")
pad("PE", "PE")

# ---------------------------------------------------------------- MCU --------------------------------------------
d.group = "MCU"
unused = ["PC13", "PC14", "PC15", "PA2", "PA5", "PB10", "PB11", "PC6", "PC7", "PC8",
          "PC9", "PA12", "PA15"]
mcu = {"VBAT": "+3V3", "VDD": "+3V3", "VSS": "GND", "VSSA": "GND", "VDDA": "+3V3", "VREF+": "+3V3",
       "PG10": "NRST", "PB8": "BOOT0", "PF0": "OSC_IN", "PF1": "OSC_OUT",
       "PA0": "VBUS_P", "PA1": "VBUS_N", "PA6": "VOUT_P", "PA7": "VOUT_N",
       "PB1": "IOUT", "PB0": "CS_PSFB", "PC0": "IIN", "PC1": "VBAT_S",
       "PC2": "NTC_PRI", "PC3": "NTC_HV", "PA3": "NTC_XF", "PC4": "DIAG_VB", "PC5": "DIAG_VO",
       "PA8": "PWM_AH", "PA9": "PWM_AL", "PA10": "PWM_BH", "PA11": "PWM_BL",
       "PB12": "PWM_HFH", "PB13": "PWM_HFL", "PB14": "PWM_LFH", "PB15": "PWM_LFL",
       "PB2": "DRV_DIS", "PB9": "SNS_EN_N", "PB4": "SW_EN", "PB5": "GD_EN", "PB6": "RLY_PWM", "PB7": "FAN_PWM",
       "PC12": "LED_RUN", "PD2": "LED_FLT", "PA4": "REMOTE", "PC10": "UART_TX", "PC11": "UART_RX",
       "PA13": "SWDIO", "PA14": "SWCLK", "PB3": None}
mcu.update({p: None for p in unused})
s.place("MCU_ST_STM32G4:STM32G474RETx", "U", "STM32G474RET6", mcu)
for _ in range(4):
    C(s, "100nF", "+3V3", "GND")
C(s, "1uF", "+3V3", "GND")
C(s, "100nF", "+3V3", "GND")     # VDDA
C(s, "1uF", "+3V3", "GND")       # VDDA / VREF+
C(s, "100nF", "NRST", "GND")
R(s, "10k", "BOOT0", "GND")
s.place("Connector_Generic:Conn_01x05", "J", "SWD", {"1": "+3V3", "2": "SWDIO", "3": "SWCLK", "4": "NRST", "5": "GND"},
        footprint="Connector_PinHeader_2.54mm:PinHeader_1x05_P2.54mm_Vertical")
s.place("Connector_Generic:Conn_01x03", "J", "UART", {"1": "GND", "2": "UART_TX", "3": "UART_RX"},
        footprint="Connector_PinHeader_2.54mm:PinHeader_1x03_P2.54mm_Vertical")
s.place("Connector_Generic:Conn_01x02", "J", "REMOTE", {"1": "REMOTE_IN", "2": "GND"},
        footprint="Connector_PinHeader_2.54mm:PinHeader_1x02_P2.54mm_Vertical")
R(s, "1k", "REMOTE_IN", "REMOTE")
R(s, "10k", "REMOTE", "+3V3")
C(s, "100nF", "REMOTE", "GND")
R(s, "1k", "LED_RUN", "LED_RUN_A")
LED(s, "green", "LED_RUN_A", "GND")
R(s, "1k", "LED_FLT", "LED_FLT_A")
LED(s, "red", "LED_FLT_A", "GND")
# 8 MHz HSE crystal: HSI16 is only +-1 % over temperature, PWR-4 asks 60 Hz within 0.1 %. CL 20 pF ->
# 2 x (20 - ~5 pF stray) = 30 pF load caps. Placed last in the group so no other reference moves.
s.place("Device:Crystal", "Y", "8MHz", {"1": "OSC_IN", "2": "OSC_OUT"},
        footprint="Crystal:Crystal_SMD_5032-2Pin_5.0x3.2mm")
C(s, "30pF", "OSC_IN", "GND")
C(s, "30pF", "OSC_OUT", "GND")

# ---------------------------------------------------------------- thermal and fan --------------------------------
d.group = "Thermal and fan"
s.place("Device:Thermistor_NTC", "TH", "NTC 10k", {"1": "NTC_PRI", "2": "GND"},
        footprint="Resistor_SMD:R_0603_1608Metric")
R(s, "10k", "+3V3", "NTC_PRI")
C(s, "100nF", "NTC_PRI", "GND")
for net, name in (("NTC_HV", "NTC HV sink"), ("NTC_XF", "NTC T1")):
    s.place("Connector_Generic:Conn_01x02", "J", name, {"1": net, "2": "GND"}, footprint=FP_XH2)
    R(s, "10k", "+3V3", net)
    C(s, "100nF", net, "GND")
s.place("Connector_Generic:Conn_01x02", "J", "FAN 12V", {"1": "+15V", "2": "FAN_N"}, footprint=FP_XH2)
s.place("Device:D", "D", "M7", {"K": "+15V", "A": "FAN_N"}, footprint="Diode_SMD:D_SMA")
s.place("Transistor_FET:AO3400A", "Q", "AO3400A", {"G": "FAN_G", "S": "GND", "D": "FAN_N"})
R(s, "100R", "FAN_PWM", "FAN_G")
R(s, "100k", "FAN_G", "GND")

# sensor rail (2x AMC3330, 2x ACS758, ~0.25 W): off in search mode, on only around the load-detect pulses
d.group = "Sensor supply"
s.place("Transistor_FET:AO3401A", "Q", "AO3401A", {"G": "SNS_EN_N", "S": "+3V3", "D": "+3V3_SNS"})
R(s, "100k", "SNS_EN_N", "+3V3")
C(s, "10uF", "+3V3_SNS", "GND")
s.place("Connector:TestPoint", "TP", "+3V3_SNS", {"1": "+3V3_SNS"}, footprint="TestPoint:TestPoint_Pad_D1.5mm")

d.group = "Mechanical"
# Corner holes in recipe order H1 top-left, H2 top-right, H3 bottom-left, H4 bottom-right. The right (HV side)
# pair is bonded to PE. The left pair sits on the battery side: PE cannot be routed across the isolation barrier
# (the chassis joins them through the standoffs), so those two have no net.
for i in range(4):
    if i in (0, 2):
        s.place("Mechanical:MountingHole_Pad", "H", "M4", {"1": None}, footprint=FP_M4)
    else:
        s.place("Mechanical:MountingHole_Pad", "H", "M4 PE", {"1": "PE"}, footprint=FP_M4)

# ---------------------------------------------------------------- rev B additions ----------------------------------
# Added last so no existing reference moves (studio.toml pins, power_surge.json and the docs name parts by ref).
# PSFB: 12 x 2.2 uF / 100 V, three per half-bridge cell (C26..C35 + these two), each cell's three right across its
# high-side drain tab and low-side source leads (docs/theory.md section 9).
d.group = "PSFB bridge"
for _ in range(2):
    C(s, "2.2uF/100V", "VIN", "GND", footprint="Capacitor_SMD:C_1210_3225Metric")
# LF leg: its own 630 V ceramic bypass (rev A had none: its loop closed through the bus electrolytics 50 mm away)
d.group = "Inverter bridge"
for _ in range(2):
    C(s, "100nF/630V", "HVP", "HVN", footprint="Capacitor_SMD:C_1812_4532Metric")
# Kelvin net ties for the high-side gate supplies, each pinned at its FET's source pin
d.group = "HV gate drive"
R(s, "0R", "SW_HF", "SW_HF_K")
R(s, "0R", "SW_LF", "SW_LF_K")

d.write()

single = {n: c for n, c in d.nets().items() if len([x for x in c if not x[0].startswith("#")]) < 2}
if single:
    raise SystemExit(f"nets with a single connection: {single}")
print(f"{OUT}: {len(d.nets())} nets, {len(d.hints)} parts")
