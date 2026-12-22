"""Generate the Solar inverter 48V 2kW board from the schematic: placement, routing with pcbroute, pours, DRC.

    python3 hardware/gen_pcb.py --no-route   # placement only: pours, save, DRC
    ... --work DIR                           # keep the DSN, SES and router log

The floorplan is configuration, in studio.toml ([board], [placement], [placement.pins]). This file keeps what
is not placement: layers, net classes, the isolation barrier and the pours.

Stackup: 4 copper layers, JLC04161H-7628. Two domains, split by a vertical barrier at x = 117.3..123.7 mm:
  battery side (x < 117.3): GND plane on In1.Cu, GND fills on F/In2/B; 48 V, up to 100 A (surge)
  HV side (x > 123.7):      HVN on In1.Cu and B.Cu instead of GND; 230 V bus, 120 V AC
  barrier (6.4 mm of bare laminate on every layer, no tracks, vias or fills): only the isolators straddle it
  (UCC21520 x2, AMC3330 x2, MGJ2 x3, the output ACS758), each package giving >= 7 mm creepage on its own.
Never let a GND fill or the In1 plane run under the HV side: the 0.21 mm prepreg is not reinforced insulation.

High current: every net above ~5 A has its own pour region on several layers (REGIONS below), joined by a grid of
stitching vias; the battery-side 48-99 A nets also get solder-mask openings for tinned copper bus bars (BUSBARS).
Copper weight: order 2 oz outer / 1 oz inner (docs/theory.md section 9 has the currents and the drop per net).
"""

import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import sch_lib  # noqa: E402,F401  (puts npi on the path)
from npi.pcb.build import Board  # noqa: E402
import pcbnew  # noqa: E402

OUT = os.environ.get("PRODUCT_STUDIO_BUILD") or os.path.join(HERE, "solar_inverter_48v_2kw")
LAYERS = 4
PLANE = ("In1.Cu", "GND")
BARRIER = (117.3, 123.7)            # x0, x1 (mm): the isolation barrier, full board height

b = Board(OUT, "solar_inverter_48v_2kw", layers=LAYERS, plane=PLANE, stackup="JLC04161H-7628",
          gap=1.2,                  # courtyard-to-courtyard: room for the HV clearances and for busbar soldering
          netclasses={
              # track, clearance, via diameter, via drill
              # battery side, 45 A continuous / 100 A surge (plus busbars). Clearance 0.2 mm: GND reaches the
              # MCU's 0.5 mm-pitch pins (0.2 mm apart); a wider class would give U13 a local clearance the router
              # does not see (DRC errors at U13). 0.2 mm is >= IPC-2221B B4 (0.13 mm) for <= 100 V.
              "Power": (1.5, 0.2, 1.0, 0.5),
              # 230-390 V nets that meet no low-voltage part. 1.0 mm clearance: the IPC-2221B B4 (coated) need
              # is 0.8 mm up to 500 V; 1.5 mm left HVP / SEC_B unroutable along the heatsink row.
              "HV": (1.5, 1.0, 1.2, 0.6),
              "HVlocal": (1.0, 0.5, 1.0, 0.5),      # HV nets that also carry their gate-drive / sense parts
              "Signal15": (0.4, 0.2, 0.6, 0.3),
          },
          net_patterns={
              # GND is not here: it is the In1 plane plus pours, and a 1.5 mm class track cannot fan out of the
              # MCU's 0.3 mm pins (U13's VSS pins were left unconnected).
              "Power": ["BAT+", "BAT_N", "VIN", "MID", "SW_A", "SW_B", "PRI_A"],
              "HV": ["HVP", "AC_L", "AC_N", "SEC_A", "SEC_B", "RECT_P", "SNB", "PE"],
              "HVlocal": ["HVN", "SW_HF", "SW_LF", "LINE_F", "LOUT_A"],
              # SW_HF_K / SW_LF_K: the Kelvin gate returns of the HV high sides (gate current only; a 0.4 mm
              # track keeps the HV classes' 1.0 mm clearance to everything else because KiCad takes the larger)
              "Signal15": ["+15V", "+15V_GD", "RLY_N", "FAN_N", "BOOT_*", "GH_*", "GL_*", "GD_*",
                           "SW_HF_K", "SW_LF_K"],
          },
          router_args=("-it", "60", "--patience", "14"))
b.load(os.path.join(OUT, "solar_inverter_48v_2kw.kicad_sch"))


def rule_area(pts, layers=None):
    """A no-track, no-via, no-fill rule area (footprints and pads allowed) on every copper layer."""
    z = b._zone(pts)
    z.SetIsRuleArea(True)
    z.SetLayerSet(pcbnew.LSET.AllCuMask(LAYERS))
    z.SetDoNotAllowTracks(True)
    z.SetDoNotAllowVias(True)
    z.SetDoNotAllowZoneFills(True)
    z.SetDoNotAllowPads(False)
    z.SetDoNotAllowFootprints(False)
    b.board.Add(z)
    return z


x0, x1 = BARRIER
# Parts that straddle the barrier (all pinned in studio.toml): the isolated drivers, amplifiers, current sensor,
# gate-drive supplies and the output relays (coil battery side, contacts HV side).
ISOLATORS = {"U8", "U9", "U10", "U11", "U12", "PS1", "PS2", "PS3", "K1", "K2"}


def hv_parts():
    """The parts of the HV domain: everything connected to HVN through parts that are not isolators."""
    part_nets = {}
    for (ref, _), net in b.pads.items():
        part_nets.setdefault(ref, set()).add(net)
    nets, hv, grown = {"HVN"}, set(), True
    while grown:
        grown = False
        for ref, ns in part_nets.items():
            if ref not in ISOLATORS and ref not in hv and ns & nets:
                hv.add(ref)
                nets |= ns
                grown = True
    if "GND" in nets:
        raise SystemExit(f"HV domain reaches GND: {sorted(hv)}")
    return hv


def place_domains():
    """The optimizer does not know the isolation domains: place the HV side first (battery side and barrier kept
    out), then the battery side (barrier and HV side kept out), each pass seeing only its own unplaced parts."""
    b.pin()
    hv = hv_parts()
    base = b.solver_keepouts(b.placement()["solver"]["keepouts"])
    every = dict(b.fps)
    lv_todo = [r for r in b.unplaced() if r not in hv]
    for r in lv_todo:
        del b.fps[r]
    try:
        b.optimize(keepouts=base + [[0, 0, x1, b.H]], report="placement_hv.json", sim=None)
    finally:
        b.fps.clear()
        b.fps.update(every)
    b.optimize(keepouts=base + [[x0, 0, b.W, b.H]])
    wrong = [r for r in hv if r not in ISOLATORS and b.courtyard(b.fps[r])[0] < x1] + \
            [r for r in lv_todo if b.courtyard(b.fps[r])[2] > x0]
    if wrong:
        raise SystemExit(f"parts on the wrong side of the isolation barrier: {sorted(wrong)}")


place_domains()
# 6.4 mm of bare laminate (reinforced creepage at 320 V rms, PD2, material group IIIb) everywhere but along the
# MGJ2 gate supplies (y 14..52), whose pins 2 and 5 are 7.62 mm apart: 5.5 mm there (basic insulation, see
# docs/safety.md: the battery negative must be bonded to the chassis / PE).
MGJ2_Y = (14.0, 52.0)
rule_area([(x0, 0), (x1, 0), (x1, MGJ2_Y[0]), (x0, MGJ2_Y[0])])
rule_area([(118.1, MGJ2_Y[0]), (123.6, MGJ2_Y[0]), (123.6, MGJ2_Y[1]), (118.1, MGJ2_Y[1])])
rule_area([(x0, MGJ2_Y[1]), (x1, MGJ2_Y[1]), (x1, b.H), (x0, b.H)])
b.hide_refs()
b.outline()
b.text("Solar inverter 48V 2kW rev B", 20, 1.6, 0.8)
b.text("DANGER 230 V DC / 120 V AC", x1 + 4, 1.6, 0.8)
b.text("<- 48 V SELV | HAZARDOUS ->", x0 - 14, b.H - 1.8, 0.8)


# ---------------------------------------------------------------- high-current pours ------------------------------
# Every high-current net has its own copper region (x0, y0, x1, y1 in mm), on the layers listed; the floorplan in
# studio.toml puts each net's pads inside its region (docs/theory.md section 9 has the map and the currents).
# Regions of different nets never overlap on one layer; the rectangles of one net may overlap (each is its own
# zone with its own priority, so they are not "intersecting zones"). Battery side: F, In2 and B (In1 is the GND
# plane); HV side: In1 is HVN, the other layers as listed.
FIB = ("F.Cu", "In2.Cu", "B.Cu")
F, FB, IB = ("F.Cu",), ("F.Cu", "B.Cu"), ("In2.Cu", "B.Cu")

# PSFB half-bridge cells (rev B; must match the Q6..Q13 / C26..C35, C102, C103 pins in studio.toml). Each cell is
# a high-side TOLL at rot 90 (drain tab up = VIN, source leads down = SW) beside its low-side TOLL at rot 270
# (source leads up = GND, drain tab down = SW): the high side's VIN tab and the low side's GND leads sit side by
# side at the top, bridged by the cell's three 2.2 uF caps right at both pads; the switch node joins the two at the
# bottom. Commutation loop: caps -> HS tab -> HS leads -> SW -> LS tab -> LS leads -> caps, about 119 mm2, over
# the In1 GND plane 0.21 mm below (docs/theory.md section 9, docs/review.md section 4 for the numbers).
ROW_Y = 100.0
# 11.95 mm high side to low side: the TOLL courtyards (10.65 mm wide at rot 90 with the line width) plus the
# board's 1.2 mm gap and 0.1 mm of margin (the placer's overlap test is strict)
CELLS = [("SW_A", 9.5, 21.45), ("SW_A", 34.65, 46.6), ("SW_B", 65.0, 76.95), ("SW_B", 90.15, 102.1)]  # net, HS, LS
HS_X = [hs for _, hs, _ in CELLS]
LS_X = [ls for _, _, ls in CELLS]


def vin_column(x):          # above and over a high-side drain tab: the cell caps' VIN pads, joined to the bulk VIN
    return (x - 5.3, 78.7, x + 5.3, ROW_Y + 1.5)


def gnd_island(x):          # above a low side's source leads: the cell caps' GND pads and the via field to In1
    return (x - 5.3, 79.6, x + 3.4, ROW_Y - 3.6)


def sw_upper(x):            # a low side's drain tab, above the switch-node band
    return (x - 5.3, ROW_Y - 2.6, x + 5.3, ROW_Y + 2.2)


REGIONS = [
    # battery side, 48 V, 48 A at 2 kW / 99 A for the 5 s surge
    ("BAT+", FIB, [(22, 1, 49, 17)]),                                            # J1 -> U1 IP+
    ("VIN", FIB, [(11, 1, 21.4, 12), (0.5, 11.5, 21.4, 18), (0.5, 17, 11.6, 39),  # U1 IP- down the left edge
                  (0.5, 38.5, 100, 79.2),                                       # bulk caps
                  (53.0, 78.7, 58.2, 95.9)]                                     # D4 (PRI_A clamp) cathode
     + [vin_column(x) for x in HS_X]),                                          # high-side drain tabs
    # switch nodes: each low side's tab, then a 10 mm band under the leg (F + In2 + B) to its bolt pad at one end
    ("SW_A", FIB, [sw_upper(LS_X[0]), sw_upper(LS_X[1]), (3.8, 102, 52.0, 112), (3.6, 102, 17.4, 124.4)]),
    ("SW_B", FIB, [sw_upper(LS_X[2]), sw_upper(LS_X[3]), (59.4, 102, 107.4, 112), (59.4, 102, 72.4, 124.4)]),
    ("PRI_A", FIB, [(53.0, 96.4, 58.2, 140.9)]),                                 # D4 A, J4, D5 K, between the legs
    ("BAT_N", FIB, [(0.5, 146, 25.6, 182)]),                                     # J2 -> Q1/Q2 drains
    ("MID", FIB, [(26.6, 146, 37.4, 182)]),                                      # Q1..Q4 sources, R8
    # (GND, the low-side sources: the GND fill covers each gnd_island() on F / In2 / B, its via field joins In1)
    # HV side, 230 V bus / 120 V AC: 7.6..16.7 A at 2 kW, twice that in the surge
    # (the MGJ2 gate supplies PS1..PS3 take x < 133, y 17..52: these regions stay right of them)
    ("RECT_P", IB, [(124.5, 3, 142.4, 15.5), (134, 15, 143.5, 34)]),             # D10/D11 cathodes -> J9
    ("SEC_A", F, [(132, 3, 156.2, 19.5), (145, 19, 158.5, 34)]),                 # D10 A, D12 K -> J7
    ("SEC_A", ("B.Cu",), [(143.9, 16.8, 158.5, 34)]),                            # second layer + via field (rev B)
    ("SEC_B", ("F.Cu", "B.Cu"), [(160.4, 3, 172, 34)]),                          # D13 K -> J8
    ("SEC_B", ("In2.Cu",), [(144.6, 3, 172, 16)]),                               # D11 A under SEC_A (rev A.1: to y 34)
    # HV bridge legs (rev B): HVP on In2 (+ B beside the switch nodes) and HVN on In1 run under each whole leg, so
    # each leg's 630 V caps close a loop that lies on top of itself; the caps sit at both ends of the leg, each
    # with its own copper island and vias (VIA_PTS)
    ("HVP", F, [(172, 36, 239.5, 115), (175, 21.5, 185.6, 37),                   # bus caps + J10
                (180.3, 4.0, 186.6, 11.0), (179.4, 10.5, 183.0, 22.0),           # Q14 D -> C62 -> J10 on F
                (204.6, 11.6, 207.4, 20.4),                                      # C61 HVP pad + vias
                (216.3, 4.0, 222.6, 11.0), (215.6, 10.5, 219.0, 16.8),           # Q16 D -> C104
                (240.0, 11.6, 243.0, 20.4)]),                                    # C105 HVP pad + vias
    ("HVP", ("In2.Cu",), [(175, 3, 244, 22)]),                                   # under both legs
    ("HVP", ("B.Cu",), [(175, 3, 186.4, 22), (204.2, 3, 222.4, 22)]),            # Q14 D, Q16 D
    ("HVP", IB, [(175, 21, 186, 37), (206, 21, 239.5, 37), (172, 36, 239.5, 115)]),
    ("HVN", F, [(183.6, 11.6, 187.2, 20.4),                                      # C62 HVN pad + vias
                (204.6, 4.0, 211.7, 11.0), (208.6, 10.5, 211.7, 17.2),           # Q15 S -> C61
                (219.6, 11.6, 223.3, 20.4),                                      # C104 HVN pad + vias
                (239.7, 4.0, 246.6, 11.0), (244.2, 10.5, 246.6, 17.2)]),         # Q17 S -> C105
    ("SW_HF", F, [(186.9, 4.0, 204.0, 11.0), (187.9, 10.5, 204.0, 34)]),         # Q14 S, Q15 D -> J11
    ("SW_HF", ("B.Cu",), [(186.6, 3, 204.0, 35.5)]),                             # under the leg and J11 (rev B)
    ("SW_LF", F, [(222.9, 4.0, 239.2, 11.0), (223.9, 10.5, 239.4, 23.0),         # Q16 S, Q17 D
                  (239.0, 21.4, 253, 23.0)]),
    ("SW_LF", ("B.Cu",), [(222.6, 3, 245, 20.8), (241.5, 12, 253, 186)]),        # under the leg (rev B), right edge
    ("SW_LF", FB, [(241, 21.4, 253, 186), (124.5, 172.2, 253, 186)]),           # right edge, then to K2 and C78/C79
    ("LOUT_A", FB, [(131, 112, 152, 133.6)]),                                    # J12 -> U11
    ("LINE_F", FB, [(124.5, 134.4, 192, 158.6)]),                                # U11 -> K1, C78/C79
    ("AC_L", FB, [(124.5, 159.4, 156, 171.4)]),                                  # K1 -> J13
    ("AC_N", FB, [(124.5, 187, 160, 203.5)]),                                    # K2 -> J14
    ("PE", FB, [(164.5, 188, 180, 203.5), (247.6, 0.5, 257.5, 11.5), (244, 189, 257.5, 203.5)]),  # J15, H2, H4
]
LV_NETS = {"BAT+", "VIN", "SW_A", "SW_B", "PRI_A", "BAT_N", "MID", "GND"}
# Dense via fields (net, rect, pitch): where one net must change layer at full current. Battery side: the
# low-side sources to the In1 plane (25 A per FET, 52 A at 4 kW: 24 vias each), the high-side drain columns, the
# switch-node bands. HV side: SEC_A between F and B (rev A.1 had one router via for all 9 A).
FIELDS = ([("GND", (x - 3.2, 79.9, x + 3.3, 92.9), 1.8) for x in LS_X]
          + [("VIN", (x - 4.6, 79.0, x + 2.6, 92.9), 1.8) for x in HS_X]
          + [("SW_A", (4.5, 107.3, 51.6, 111.7), 2.0), ("SW_B", (60.0, 107.3, 106.6, 111.7), 2.0)])
# Single vias (net, points): the HV legs' cap pads that have no through-hole pin of their net next to them
VIA_PTS = [
    ("SEC_A", [(x, y) for x in (146, 148, 150, 152, 154, 156) for y in (18.2, 20.2)]),
    ("HVN", [(184.5, 17.6), (186.3, 17.6), (184.5, 19.4), (186.3, 19.4)]),       # C62 -> In1
    ("HVP", [(204.9, 17.7), (207.2, 17.7)]),                                # C61 -> In2 / B (+ the stitch via at 206, 19)
    ("HVN", [(220.6, 17.6), (222.4, 17.6), (220.6, 19.4), (222.4, 19.4)]),       # C104 -> In1
    ("HVP", [(240.6, 17.6), (242.4, 17.6), (240.6, 19.4), (242.4, 19.4)]),       # C105 -> In2
]
# Solder-mask openings for the tinned copper bus bars (battery side only: on the HV side the pours carry the
# current and the board stays fully conformal-coated). Each also keeps tracks and vias of every net off F.Cu.
# Rev B: no SW_A / SW_B bars (the 10 mm F + In2 + B band carries 104 A at 40 K, and a bar's keepout would push the
# gate traces and the via fields out of the band).
BUSBARS = [
    ("BAT+", (23.5, 2.8, 34.5, 9.2)),
    ("VIN", (1.5, 11.8, 10.5, 37.5)),
    ("BAT_N", (12.5, 147, 16.6, 179)), ("MID", (31.1, 147, 33, 179)),
    # no GND bar: GND has the In1 plane plus three fills, and a GND strip blocked the MCU's signals (FAN_PWM)
]
BAR_KEEP = 0.6   # the F.Cu no-track area reaches this far beyond each opening (mask expansion + clearance)


def rect(r):
    xa, ya, xb, yb = r
    return [(xa, ya), (xb, ya), (xb, yb), (xa, yb)]


def busbar_openings():
    """F.Mask openings over the bus-bar strips, with an F.Cu no-track / no-via rule area under each (the bar
    would short anything else exposed or tented there; the net's own pour still fills it)."""
    for _, r in BUSBARS:
        sh = pcbnew.PCB_SHAPE(b.board)
        sh.SetShape(pcbnew.SHAPE_T_RECT)
        sh.SetStart(pcbnew.VECTOR2I(pcbnew.FromMM(r[0]), pcbnew.FromMM(r[1])))
        sh.SetEnd(pcbnew.VECTOR2I(pcbnew.FromMM(r[2]), pcbnew.FromMM(r[3])))
        sh.SetLayer(pcbnew.F_Mask)
        sh.SetFilled(True)
        sh.SetWidth(pcbnew.FromMM(0.1))
        b.board.Add(sh)
        z = b._zone(rect((r[0] - BAR_KEEP, r[1] - BAR_KEEP, r[2] + BAR_KEEP, r[3] + BAR_KEEP)))
        z.SetIsRuleArea(True)
        ls = pcbnew.LSET()
        ls.AddLayer(pcbnew.F_Cu)
        z.SetLayerSet(ls)
        z.SetDoNotAllowTracks(True)
        z.SetDoNotAllowVias(True)
        z.SetDoNotAllowZoneFills(False)
        z.SetDoNotAllowPads(False)
        z.SetDoNotAllowFootprints(False)
        b.board.Add(z)


# No-track areas (vias and fills allowed) over the switch-node pours on F.Cu and B.Cu (rev B, turn 2): on the
# routed rev-B board the gate traces crossed the SW_A / SW_B bands on F and B, each crossing cut the band on that
# layer, and the leg current was forced through a few vias (12 A in one 0.5 mm via). Other nets now cross the
# bands on In2 only, so F and B (2 oz) stay whole from J3 / J5 to every FET. Windows: each high-side gate pad sits
# in its own band, so a short F stub (to a via) is allowed around it. HV side: the same over the SW_HF pour below
# the leg (an HVN track along y 11.8 cut it off from Q14's source), with a window for the Kelvin tie R94.
GATE_WIN = 1.4          # half-width of the window around a high-side gate pad (pad 0.8 mm wide, at x = HS - 4.2)
GATE_WIN_Y = 108.6      # the window runs from the band's top edge to here (pad ends at y 106.65)
SW_KEEP = {
    "F.Cu": [],
    # the bolt-pad extensions only down to y 114 (the band-to-pad junction; the pads start at y 112.2): below
    # that the signals from the barrier to the MCU (VBUS_P...) pass around the pads (turn 3: one left unrouted)
    "B.Cu": [(3.8, 102, 52.0, 112), (3.6, 102, 17.4, 114), (59.4, 102, 107.4, 112), (59.4, 102, 72.4, 114)],
}
for band, hs in (((3.8, 102, 52.0, 112), HS_X[:2]), ((59.4, 102, 107.4, 112), HS_X[2:])):
    xs = [band[0]] + [v for x in hs for v in (x - 4.2 - GATE_WIN, x - 4.2 + GATE_WIN)] + [band[2]]
    SW_KEEP["F.Cu"] += [(max(band[0], xs[i]), band[1], xs[i + 1], GATE_WIN_Y) for i in range(0, len(xs), 2)
                        if xs[i + 1] - max(band[0], xs[i]) > 0.5]
    SW_KEEP["F.Cu"].append((band[0], GATE_WIN_Y, band[2], band[3]))
SW_KEEP["F.Cu"] += [(3.6, GATE_WIN_Y, 17.4, 114), (59.4, GATE_WIN_Y, 72.4, 114),
                    (HS_X[0] - 4.2 + GATE_WIN, 102, 17.4, GATE_WIN_Y)]     # J3's extension right of Q6's gate
SW_KEEP["F.Cu"] += [(187.9, 10.5, 204.0, 12.4), (190.4, 12.4, 204.0, 16.2), (187.9, 16.2, 204.0, 34.0)]


def track_keepouts():
    for lay, rects in SW_KEEP.items():
        for r in rects:
            z = b._zone(rect(r))
            z.SetIsRuleArea(True)
            ls = pcbnew.LSET()
            ls.AddLayer(b.board.GetLayerID(lay))
            z.SetLayerSet(ls)
            z.SetDoNotAllowTracks(True)
            z.SetDoNotAllowVias(False)
            z.SetDoNotAllowZoneFills(False)
            z.SetDoNotAllowPads(False)
            z.SetDoNotAllowFootprints(False)
            b.board.Add(z)


def _inside(x, y, r, m=0.0):
    return r[0] + m <= x <= r[2] - m and r[1] + m <= y <= r[3] - m


def _obstacles(net):
    """Every pad's box (any net: no via in a pad), the other nets' tracks and vias, and this net's own vias."""
    code = b.nets[net].GetNetCode()
    pads = []
    for fp in b.fps.values():
        for p in fp.Pads():
            bb = p.GetBoundingBox()
            pads.append((pcbnew.ToMM(bb.GetLeft()), pcbnew.ToMM(bb.GetTop()),
                         pcbnew.ToMM(bb.GetRight()), pcbnew.ToMM(bb.GetBottom())))
    segs, own = [], []
    for t in b.board.GetTracks():
        a, e = t.GetStart(), t.GetEnd()
        item = (pcbnew.ToMM(a.x), pcbnew.ToMM(a.y), pcbnew.ToMM(e.x), pcbnew.ToMM(e.y), pcbnew.ToMM(t.GetWidth()) / 2)
        (own if t.GetNetCode() == code and t.Type() == pcbnew.PCB_VIA_T else segs if t.GetNetCode() != code
         else []).append(item)
    return pads, segs, own


def _via_ok(x, y, d, clr, pads, segs, own):
    rad = d / 2 + clr
    if any(p[0] - rad < x < p[2] + rad and p[1] - rad < y < p[3] + rad for p in pads):
        return False
    if any(math.hypot(x - v[0], y - v[1]) < d + 0.5 for v in own):
        return False
    for ax, ay, bx, by, w in segs:
        L2 = (bx - ax) ** 2 + (by - ay) ** 2
        t = 0 if L2 == 0 else max(0, min(1, ((x - ax) * (bx - ax) + (y - ay) * (by - ay)) / L2))
        if math.hypot(x - (ax + t * (bx - ax)), y - (ay + t * (by - ay))) < rad + w:
            return False
    return True


def stitch(net, rects, nlayers, pitch, d, drill, clr):
    """Stitching vias on a grid inside the net's regions: only where the net has copper on two or more layers,
    outside every other net's region and the bus-bar openings, clear of every pad (any net: no via in a pad), of
    other nets' tracks and vias, and of this net's own vias. Returns the count."""
    others = [r for n, _, rs in REGIONS if n != net for r in rs]
    bars = [r for _, r in BUSBARS]
    pads, segs, own = _obstacles(net)
    rad = d / 2 + clr
    n = 0
    for r in rects:
        nx, ny = int((r[2] - r[0] - 2) // pitch) + 1, int((r[3] - r[1] - 2) // pitch) + 1
        for i in range(nx):
            for j in range(ny):
                x, y = r[0] + 1 + i * pitch, r[1] + 1 + j * pitch
                if nlayers(x, y) < 2 or any(_inside(x, y, o, -rad) for o in others) \
                        or any(_inside(x, y, o, -d - BAR_KEEP) for o in bars):
                    continue
                if not _via_ok(x, y, d, clr, pads, segs, own):
                    continue
                b.via(x, y, net, d=d, drill=drill, check=False)
                own.append((x, y, x, y, d / 2))
                n += 1
    return n


def via_points(net, pts, d, drill, clr):
    """Vias at the given points (FIELDS and VIA_PTS), each only where it clears every pad, other nets' tracks and
    vias and this net's own vias; the net's pour on the outer layer joins them to their pads. Returns the count."""
    pads, segs, own = _obstacles(net)
    n = 0
    for x, y in pts:
        if _via_ok(x, y, d, clr, pads, segs, own):
            b.via(x, y, net, d=d, drill=drill, check=False)
            own.append((x, y, x, y, d / 2))
            n += 1
    return n


def grid(rect, pitch, d):
    """Points on a pitch grid inside rect, a via's radius in from its edges."""
    xa, ya, xb, yb = rect
    pts, y = [], ya + d / 2
    while y <= yb - d / 2 + 1e-6:
        x = xa + d / 2
        while x <= xb - d / 2 + 1e-6:
            pts.append((round(x, 3), round(y, 3)))
            x += pitch
        y += pitch
    return pts


def via_size(net):
    """(diameter, drill, clearance) of a power via: 1.0 / 0.5 mm on the battery side, 1.2 / 0.6 mm on the HV side
    (HVN and the switch nodes are HVlocal, 0.5 mm; the other HV nets 1.0 mm)."""
    if net in LV_NETS:
        return 1.0, 0.5, 0.3
    return 1.2, 0.6, 0.5 if net in ("HVN", "SW_HF", "SW_LF") else 1.0


def pours(b):
    """The high-current regions (REGIONS), their stitching vias, then GND on the battery side and HVN on the HV
    side at lower priority; the In1 GND plane (route()) is cut back by the HVN zone there and by the barrier.
    Pads connect solid (no thermal spokes): these pours carry the load current."""
    prio = 10                                       # every zone its own priority, all above GND / HVN
    for net, layers, rects in REGIONS:
        lv = net in LV_NETS
        for lay in layers:
            for r in rects:
                prio += 1
                b.pour(rect(r), lay, net, priority=prio, clearance=0.3 if lv else 1.0, width=0.3 if lv else 0.5)
    total = 0
    for net in dict.fromkeys(n for n, _, _ in REGIONS):
        rs = [(r, lay) for n, layers, rects in REGIONS if n == net for lay in layers for r in rects]
        rects = list(dict.fromkeys(r for r, _ in rs))

        def nlayers(x, y, rs=rs):
            return len({lay for r, lay in rs if _inside(x, y, r, 0.8)})
        lv = net in LV_NETS
        total += stitch(net, rects, nlayers, 3.5 if lv else 5.0, 1.0 if lv else 1.2, 0.5 if lv else 0.6,
                        0.3 if lv else 1.0)
    print(f"pours: {len(REGIONS)} high-current regions, {total} stitching vias", flush=True)
    fields = []
    for net, r, pitch in FIELDS:
        d, drill, clr = via_size(net)
        fields.append(f"{net} {via_points(net, grid(r, pitch, d), d, drill, clr)}")
    for net, pts in VIA_PTS:
        d, drill, clr = via_size(net)
        fields.append(f"{net} {via_points(net, pts, d, drill, clr)}/{len(pts)}")
    print("via fields: " + ", ".join(fields), flush=True)
    lv = [(0, 0), (x0, 0), (x0, b.H), (0, b.H)]
    hv = [(x1, 0), (b.W, 0), (b.W, b.H), (x1, b.H)]
    for lay in ("F.Cu", "In2.Cu", "B.Cu"):
        b.pour(lv, lay, "GND", priority=0, clearance=0.25, width=0.25)
    for lay in ("In1.Cu", "B.Cu"):
        b.pour(hv, lay, "HVN", priority=5, clearance=1.5, width=0.5)
    # the filler's island removal reads the board's connectivity: without this it took whole pours (VIN, HVP...)
    # for islands and dropped them
    b.board.BuildConnectivity()


# Vias placed before routing (the router routes around them; after routing, the gate traces took their places):
# the HVP island at C62 / J10 (F) to In2 and B. A gate trace on In2 cuts HVP between J10 and the legs, so the
# current to Q16 changes layer here; on the turn-4 board one router via carried 5.9 A of it.
PRE_VIAS = [("HVP", [(x, y) for y in (18.0, 19.8, 21.6) for x in (180.2, 182.0)])]


def pre_vias():
    for net, pts in PRE_VIAS:
        d, drill, _ = via_size(net)
        for x, y in pts:
            b.via(x, y, net, d=d, drill=drill, check=False)


# KiCad names a 3D model for these three footprints but does not ship it: LCSC / EasyEDA bodies fitted onto the
# land patterns instead (hardware/lib/solar_inverter.3dshapes/README.md)
MODELS = {"Allegro_CB_PFF.step": "Current_Sensor_ACS758_C82405.step",
          "Relay_SPST_RAYEX-L90AS.step": "Relay_SLA-12VDC-SL-A_C55194.step",
          "Converter_DCDC_Murata_MGJ2DxxxxxxSC_THT.step": "DCDC_MGJ2_C7598614.step"}


def part_models():
    n = 0
    for fp in b.fps.values():
        ms = list(fp.Models())        # SWIG hands out copies: rebuild the list
        if not any(m.m_Filename.split("/")[-1] in MODELS for m in ms):
            continue
        fp.Models().clear()
        for m in ms:
            new = MODELS.get(m.m_Filename.split("/")[-1])
            if new:
                m.m_Filename = "${KIPRJMOD}/../lib/solar_inverter.3dshapes/" + new
                n += 1
            fp.Models().push_back(m)
    print(f"3D models: {n} parts with the bodies from hardware/lib", flush=True)


part_models()
busbar_openings()
track_keepouts()
pre_vias()
b.finish(pours=pours, gnd=False)   # route (not with --no-route), pours, save, tidy references, DRC
