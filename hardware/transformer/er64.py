"""Himag Planar's catalogue 4 kW ER64 transformer (https://himag.co.uk/products/4kw-transformer/), our own model from its outline
drawing: 97.5 mm across the lugs, 94 mm along the clamp plate. The other plan sizes are scaled off that drawing; the height (35 mm) is NOT on it, it is
estimated from the ER64 core. Also what goes round rev B of the inverter board: the leads, both heatsinks and the fan at theory.md 8's sizes
(200 x 100 x 40, 150 x 80 x 25, 60 mm), and the AC output on a panel with a 20 A North American receptacle (NEMA 5-20R: 2 kW is 16.7 A).
    blender -b --factory-startup -P er64.py -- OUTDIR           -> himag_er64.wrl, leads.wrl, build.wrl
    python3 er64.py --board IN.kicad_pcb OUT.kicad_pcb WRLDIR   -> the board with both beside it
VRML in KiCad's unit (0.1 inch). Transformer: origin at its centre on the base; -x lugs are the 3-turn (88 A) side."""
import math, os, sys
CX, CY, Z0 = 44., -82., -36.6                 # board mm (y down): centre of the part, off the board's top edge


def board(src, dst, d):
    s = open(src).read().rstrip(); assert s.endswith(")"); d = os.path.abspath(d)
    s = s[:-1] + f'''\t(footprint "assembly:T1" (layer "F.Cu") (uuid "00000000-0000-4000-8000-0000000e6400") (at 0 0)
\t\t(attr exclude_from_pos_files exclude_from_bom)
\t\t(model "{d}/himag_er64.wrl" (offset (xyz {CX} {-CY} {Z0})) (scale (xyz 1 1 1)) (rotate (xyz 0 0 -90)))
\t\t(model "{d}/leads.wrl" (offset (xyz 0 0 0)) (scale (xyz 1 1 1)) (rotate (xyz 0 0 0)))
\t\t(model "{d}/build.wrl" (offset (xyz 0 0 0)) (scale (xyz 1 1 1)) (rotate (xyz 0 0 0)))\n\t)\n)\n'''
    open(dst, "w").write(s)


if "--board" in sys.argv: board(*sys.argv[2:5]); sys.exit()
import bpy, bmesh
from mathutils import Vector
OUT = sys.argv[sys.argv.index("--") + 1]
bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene
COL = dict(black=(.055, .055, .062), ferrite=(.30, .31, .33), pcb=(.42, .05, .035), pcbedge=(.62, .30, .12), tin=(.80, .81, .83), steel=(.62, .62, .64), dark=(.02, .02, .02),
           red=(.62, .03, .02), blk=(.03, .03, .035), litz=(.80, .42, .10), alu=(.70, .71, .74), tray=(.16, .16, .18), panel=(.22, .22, .25), white=(.88, .88, .86), grn=(.05, .42, .12), ivory=(.93, .92, .88), brass=(.78, .60, .22))
M = {}
for k, c in COL.items():
    m = M[k] = bpy.data.materials.new(k); m.use_nodes = True; p = m.node_tree.nodes["Principled BSDF"]; p.inputs["Base Color"].default_value = (*c, 1)
    p.inputs["Metallic"].default_value = 1. if k in ("tin", "steel", "alu", "brass") else 0.; p.inputs["Roughness"].default_value = dict(tin=.25, steel=.3, black=.45, ferrite=.55).get(k, .4)


def ob(name, bm, m, bev=0., col="part"):
    me = bpy.data.meshes.new(name); bmesh.ops.recalc_face_normals(bm, faces=bm.faces); bm.to_mesh(me); bm.free(); me.materials.append(M[m])
    o = bpy.data.objects.new(name, me); sc.collection.objects.link(o); o["col"] = col
    if bev: b = o.modifiers.new("b", "BEVEL"); b.width, b.segments, b.limit_method, b.angle_limit = bev, 3, "ANGLE", math.radians(50)
    return o


def prism(name, pts, z0, z1, m, bev=0., col="part"):
    bm = bmesh.new(); a = [bm.verts.new((x, y, z0)) for x, y in pts]; b = [bm.verts.new((x, y, z1)) for x, y in pts]; n = len(pts)
    bm.faces.new(a); bm.faces.new(b)
    for i in range(n): bm.faces.new((a[i], a[(i + 1) % n], b[(i + 1) % n], b[i]))
    return ob(name, bm, m, bev, col)


def box(name, x0, x1, y0, y1, z0, z1, m, bev=0., col="part"): return prism(name, [(x0, y0), (x1, y0), (x1, y1), (x0, y1)], z0, z1, m, bev, col)
def circ(x, y, r, n=40, a0=0.): return [(x + r * math.cos(a0 + 2 * math.pi * i / n), y + r * math.sin(a0 + 2 * math.pi * i / n)) for i in range(n)]
def cyl(name, x, y, r, z0, z1, m, n=40, bev=0., col="part"): return prism(name, circ(x, y, r, n), z0, z1, m, bev, col)


def cut(o, tools):
    for t in tools:
        b = o.modifiers.new("c", "BOOLEAN"); b.operation, b.object, b.solver = "DIFFERENCE", t, "EXACT"; t["cutter"] = 1; t.hide_render = True
        o.modifiers.move(len(o.modifiers) - 1, 0)
    return o


# --- the transformer (mm). Plan sizes off the drawing: plate 94 x 52, cover 69 long, winding 62 x 52, lugs 13.5 wide, 27 apart, holes 83.5 apart
PL, PW, TP, H = 94., 52.4, 6., 35.             # plate length, width; its thickness and the height are estimates
hol = [(sx * 20.3, sy * 42.6) for sx in (-1, 1) for sy in (-1, 1)]; scr = [(sx * 10., sy * 41.6) for sx in (-1, 1) for sy in (-1, 1)]
plate = box("plate", -PW / 2, PW / 2, -PL / 2, PL / 2, 0, TP, "black", .5)
cut(plate, [cyl("h", x, y, 2.5, -1, 9, "dark") for x, y in hol])
cover = box("cover", -PW / 2, PW / 2, -34.5, 34.5, TP - .01, H, "black", 1.)
cut(cover, [box("w", -40, 40, -32.2, 32.2, TP - 1, H - 2.3, "dark")])
core = box("core", -25.5, 25.5, -32., 32., TP + .1, H - 2.5, "ferrite", .4)          # ER64: 64 wide, 51 deep
zc = (TP + H - 2.4) / 2; cut(core, [box("w", -40, 40, -26.6, 26.6, zc - 8.2, zc + 8.2, "dark")])
for i in range(12):                             # planar winding stack: boards sticking out 5 mm each side
    z = zc - 7.2 + i * 1.2; box("lam", -31, 31, -26, 26, z, z + .95, "pcb")
    box("lamcu", -30.7, 30.7, -25.7, 25.7, z + .95, z + 1.2, "pcbedge")
def lug(s, y, z, t):
    x = s * 42.; r = 6.75; n = 24; arc = [(x + s * r * math.cos(a), y + r * math.sin(a)) for a in [-math.pi / 2 + math.pi * i / n for i in range(n + 1)]]
    cut(prism("lug", arc + [(s * 28, y + r), (s * 28, y - r)], z, z + t, "tin", .15), [cyl("h", x, y, 3., z - 2, z + 4, "dark")])
for y in (-13.5, 13.5):
    for i in range(4): lug(-1, y, zc - 6 + i * 3.4, 1.2)
    for i in range(4): lug(1, y, zc - 6 + i * 3.4, .8)
for s in (-1, 1):                                # spacers under the bolts, so that a stack is one terminal
    for y in (-13.5, 13.5):
        for i in range(3): cut(cyl("sp", s * 42., y, 5.4, zc - 6 + i * 3.4 + (1.2 if s < 0 else .8), zc - 6 + (i + 1) * 3.4, "tin"), [cyl("h", s * 42., y, 3., 0, 40, "dark")])
for x, y in scr: cyl("nut", x, y, 3.2, TP, TP + 2.4, "steel", 6, .2); cyl("scr", x, y, 1.5, TP, TP + 3.6, "steel", 24)
LUGTOP = zc - 6 + 3 * 3.4 + 1.2


# --- leads, in board coordinates (x right, y down -> -y here), z = 0 on the board's top
def spline(P, k=14):
    P = [Vector(p) for p in P]; P = [2 * P[0] - P[1]] + P + [2 * P[-1] - P[-2]]; o = []
    for i in range(1, len(P) - 2):
        a, b, c, d = P[i - 1:i + 3]
        for j in range(k): t = j / k; o.append(.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t ** 3))
    return o + [P[-2]]
def tube(name, pts, r, m, n=20):
    bm = bmesh.new(); up = Vector((0, 0, 1)); R = []
    for i, p in enumerate(pts):
        t = (pts[min(i + 1, len(pts) - 1)] - pts[max(i - 1, 0)]).normalized(); a = t.cross(up)
        a = a.normalized() if a.length > .05 else (R and pa or Vector((1, 0, 0))); pa = a; b = a.cross(t); R.append([bm.verts.new(p + r * (math.cos(2 * math.pi * j / n) * a + math.sin(2 * math.pi * j / n) * b)) for j in range(n)])
    for u, v in zip(R, R[1:]):
        for j in range(n): bm.faces.new((u[j], u[(j + 1) % n], v[(j + 1) % n], v[j]))
    bm.faces.new(R[0]); bm.faces.new(R[-1]); return ob(name, bm, m, 0, "leads")
def ring(x, y, z, ang, ro, rh, r, bolt):
    """A crimp ring terminal on a bolt at (x, y), z its underside; its barrel points along ang. Returns the cable's start."""
    n = 28; c, s = math.cos(ang), math.sin(ang); w = r * 1.05; a0 = math.asin(min(.95, w / ro)); loc = [(ro * math.cos(a), ro * math.sin(a)) for a in [a0 + (2 * math.pi - 2 * a0) * i / n for i in range(n + 1)]] + [(ro + 4, -w), (ro + 4, w)]
    T = lambda p, q: (x + p * c - q * s, y + p * s + q * c)
    cut(prism("ring", [T(p, q) for p, q in loc], z, z + 1.4, "tin", .1, "leads"), [cyl("h", x, y, rh, z - 3, z + 5, "dark", 32, 0, "leads")])
    zz = z + r * .95; tube("barrel", [Vector((*T(ro + 2.5, 0), zz)), Vector((*T(ro + 13, 0), zz))], r * 1.08, "tin")
    cyl("wash", x, y, bolt * 1.95, z + 1.4, z + 2.4, "steel", 40, .1, "leads"); cyl("head", x, y, bolt * 1.7, z + 2.4, z + 2.4 + bolt * 1.5, "steel", 6, .3, "leads")
    cyl("shaft", x, y, bolt, -4 if z < 9 else z - 15, z + 2, "steel", 24, 0, "leads")
    if 3 < z < 9: cut(cyl("spacer", x, y, bolt * 1.75, 0.05, z, "steel", 40, .1, "leads"), [cyl("h", x, y, bolt, -3, z + 5, "dark", 32, 0, "leads")])   # lifts the barrel over the parts
    return Vector((*T(ro + 11, 0), zz)), Vector((c, s, 0))
L = lambda x, y: (x, -y)
zl = Z0 + LUGTOP; yP, yS = CY + 42., CY - 42.; A = math.radians
def lead(p0, a0, b0, p1, a1, b1, mid, r, m, zb=(0, 0)):
    s, ds = ring(*L(*p0), zb[0], a0, *b0[:2], r, b0[2]); e, de = ring(*L(*p1), zb[1], a1, *b1[:2], r, b1[2])
    tube("cable", spline([s, s + ds * 9] + [Vector((*L(x, y), z)) for x, y, z in mid] + [e + de * 9, e], 16), r, m)
LG, M5, M4 = (6.6, 3., 3.), (6.6, 2.6, 2.5), (5., 2.1, 2.)
lead((CX - 13.5, yP), A(-90), LG, (66, 118), A(48), M5, [(31, -9, 4), (44, 9, 24), (72, 19, 25), (84.6, 40, 17), (84.6, 82, 14)], 4.3, "red", (zl, 7.))     # SW_B, 16 mm2
lead((CX + 13.5, yP), A(-90), LG, (55.6, 131), A(8), M5, [(58.5, -11, 4), (67, 1, 24), (84, 9, 25), (94.6, 28, 18), (94.6, 92, 14), (90, 119, 14)], 4.3, "blk", (zl, 7.))   # PRI_A
# 23-turn side: round the end of the heatsink, high over the 48 V side, down in front of the diodes
lead((CX + 13.5, yS), A(90), LG, (152, 28), A(-90), M4, [(64, -152, -6), (86, -142, 2), (94, -105, 14), (94, -35, 32), (95, 6, 40), (110, 17, 40), (142, 18, 37), (151.5, 34, 29), (152, 54, 16)], 2.1, "litz", (zl, 5.))
lead((CX - 13.5, yS), A(90), LG, (166, 28), A(-90), M4, [(36, -160, -6), (78, -158, 2), (86, -112, 24), (85, -35, 45), (87.5, 10, 52), (108, 24, 51), (152, 23, 47), (165, 36, 32), (165.5, 55, 16)], 2.1, "litz", (zl, 5.))


# --- the rest of the build ("build"), board coordinates
def bbox(n, x0, x1, y0, y1, z0, z1, m, bev=0.): return box(n, x0, x1, -y1, -y0, z0, z1, m, bev, "build")
def ycyl(n, x, z, r, y0, y1, m, k=32):          # a cylinder along y
    o = cyl(n, 0, 0, r, 0, y1 - y0, m, k, 0, "build"); o.rotation_euler = (math.pi / 2, 0, 0); o.location = (x, -y0, z); return o
def xcyl(n, y, z, r, x0, x1, m, k=48):
    o = cyl(n, 0, 0, r, 0, x1 - x0, m, k, 0, "build"); o.rotation_euler = (0, math.pi / 2, 0); o.location = (x0, -y, z); return o
FACE = 3.8                                        # the tabs are at y 4.8 (TO-220) and 5.3 (TO-247); 1 mm alumina between
bbox("sink", 100, 300, FACE - 8, FACE, 3, 103, "alu", .4)
for i in range(13): bbox("fin", 100, 300, FACE - 40, FACE - 7.9, 3.5 + i * 8.1, 5.3 + i * 8.1, "alu")
for x in (130.5, 143, 155.5, 168): bbox("al2o3", x - 6, x + 6, FACE, 4.75, 4, 23, "white"); cylb = ycyl("bolt", x, 17.7, 3., 6.4, 8.8, "steel", 6)
for x in (183.45, 201.45, 219.45, 237.45): bbox("al2o3", x - 9, x + 9, FACE, 5.25, 4, 29, "white"); ycyl("bolt", x, 20.6, 3.3, 10.4, 13., "steel", 6)
FY, FZ = FACE - 20, 50.                            # the 60 mm fan on the end, blowing along the fins at the transformer
fr = bbox("fan", 301, 326, FY - 30, FY + 30, FZ - 30, FZ + 30, "panel", 1.); cut(fr, [xcyl("h", FY, FZ, 28.5, 290, 340, "dark")])
xcyl("hub", FY, FZ, 11, 303, 324, "black"); bpy.context.view_layer.update()
for k in range(7):
    a = 2 * math.pi * k / 7; bm = bmesh.new(); q = []
    for r_ in (10, 28):
        for da, x in ((-.30, 306.), (.30, 320.)):
            for dx in (0, 1.2): q.append(bm.verts.new((x + dx, -(FY + r_ * math.cos(a + da)), FZ + r_ * math.sin(a + da))))
    for f in ((0, 2, 6, 4), (1, 3, 7, 5), (0, 1, 3, 2), (4, 5, 7, 6), (0, 1, 5, 4), (2, 3, 7, 6)): bm.faces.new([q[i] for i in f])
    ob("blade", bm, "black", 0, "build")
for k in range(3): bbox("strut", 324, 325.5, FY - 1.5, FY + 1.5, FZ - 28.6, FZ, "dark").rotation_euler = (0, 0, 0)
# battery-side heatsink under the 12 MOSFETs, on a gap pad; pockets where the bolts of J2 to J5 come through
z1 = -1.85; pk = [(8, 163), (10.5, 117.5), (66, 118), (55.6, 131)]
cut(bbox("sink2", -44, 106, 92.5, 172.5, z1 - 7, z1, "alu", .3), [cyl("h", x, -y, 8, -40, 5, "dark", 32, 0, "build") for x, y in pk])
for i in range(14): bbox("fin2", -44, 106, 93 + i * 6., 94.4 + i * 6., z1 - 25, z1 - 6.9, "alu")
# chassis tray, standoffs, front panel
T = Z0
bbox("tray", -52, 334, -164, 268, T - 2, T, "tray", .3)
for x, y in ((6, 6), (252, 6), (6, 198), (252, 198)): cyl("so", x, -y, 4., T, -1.6, "steel", 6, 0, "build"); cyl("sc", x, -y, 3.6, 0.05, 2.6, "steel", 6, .2, "build")
PX, PZ, PY = 160., 4., 266.; HH = 30.
cut(bbox("panel", 100, 220, PY, PY + 2, T - 2, 46, "panel", .3), [bbox("w", PX - 17, PX + 17, PY - 5, PY + 9, PZ - 15, PZ + 15, "dark")])
# NEMA 5-20R seen from the front (looking to -y): neutral slot (a T on its side) left, hot right, ground hole below
def yprism(n, pts, y0, y1, m, bev=0.):            # pts in (x, z)
    o = prism(n, pts, 0, y1 - y0, m, bev, "build"); o.rotation_euler = (math.pi / 2, 0, 0); o.location = (0, -y0, 0); return o
rr = lambda cx, cz, w, h, r: [(cx + sx * (w / 2 - r) + r * math.cos(t), cz + sz * (h / 2 - r) + r * math.sin(t)) for sx, sz, t0 in ((1, 1, 0), (-1, 1, 90), (-1, -1, 180), (1, -1, 270)) for t in [math.radians(t0 + 15 * k) for k in range(7)]]
face = yprism("flange", rr(PX, PZ, 46, 74, 5), PY + 2, PY + 5, "ivory", .5); core = yprism("face", rr(PX, PZ, 33.5, 29, 8), PY + 4.9, PY + 7.5, "ivory", .5)
slots = [bbox("s", PX - 7.6, PX - 5.4, PY + 4, PY + 12, PZ + .2, PZ + 8.6, "dark"), bbox("s", PX - 11.6, PX - 7.5, PY + 4, PY + 12, PZ + 3.3, PZ + 5.5, "dark"),
         bbox("s", PX + 5.4, PX + 7.4, PY + 4, PY + 12, PZ + 1., PZ + 7.8, "dark"), ycyl("s", PX, PZ - 7.3, 2.6, PY + 4, PY + 12, "dark")]
bpy.context.view_layer.update(); cut(core, slots)
bbox("deep", PX - 13, PX + 13, PY + 4.6, PY + 5.2, PZ - 11, PZ + 10, "dark")
for z in (PZ + 30, PZ - 30): ycyl("scr", PX, z, 3.4, PY + 5, PY + 6.6, "steel", 32); bbox("sl", PX - 2.8, PX + 2.8, PY + 6.5, PY + 6.75, z - .5, z + .5, "dark")
bbox("body", PX - 16.5, PX + 16.5, PY - 24, PY + 2, PZ - 14.5, PZ + 14.5, "dark", 1.)
for x, z, m in ((PX + 17.4, PZ + 4, "brass"), (PX - 17, PZ + 4, "tin"), (PX + 17, PZ - 9, "grn")): bbox("term", x - 2.5, x + 2.5, PY - 21, PY - 9, z - 3.5, z + 3.5, m, .3)
# hot black, neutral white, earth green: 12 AWG
def ac(p, a0, big, mid, end, m):
    s_, ds = ring(*L(*p), 5., a0, *big[:2], 2.0, big[2]); e = Vector((*L(*end[:2]), end[2]))
    tube("cable", spline([s_, s_ + ds * 7] + [Vector((*L(x, y), z)) for x, y, z in mid] + [e + Vector((0, 7, 0)), e], 16), 2.0, m)
ac((148.5, 165.5), A(-72), M5, [(157.5, 196, 15), (160.5, 214, 15)], (179.2, 250, 8), "blk")
ac((148, 196.5), A(-90), M5, [(147, 224, 9)], (140.8, 250, 8), "white")
ac((172, 196.5), A(-90), M5, [(174, 224, 5)], (179.2, 250, -5), "grn")


def wrl(col, path):
    dg = bpy.context.evaluated_depsgraph_get(); U = 2.54; lo, hi = Vector((1e9,) * 3), Vector((-1e9,) * 3)
    with open(path, "w") as f:
        f.write("#VRML V2.0 utf8\n")
        for o in sc.objects:
            if o.get("col") != col or o.get("cutter"): continue
            me = o.evaluated_get(dg).to_mesh(); me.calc_loop_triangles()
            if not len(me.vertices): print("EMPTY", o.name); continue
            mw = o.matrix_world
            for v in me.vertices: v.co = mw @ v.co
            for v in me.vertices:
                for k in range(3): lo[k] = min(lo[k], v.co[k]); hi[k] = max(hi[k], v.co[k])
            k = o.data.materials[0].name; c = COL[k]; met = k in ("tin", "steel", "alu", "brass"); smooth = 1. if o.name.startswith(("cable", "barrel", "lug", "cyl")) else .6
            f.write("Shape { appearance Appearance { material Material { diffuseColor %.3f %.3f %.3f specularColor %s shininess %s ambientIntensity 0.3 } }\n geometry IndexedFaceSet { solid FALSE creaseAngle %s coord Coordinate { point [ %s ] }\n coordIndex [ %s ] } }\n" % (
                *c, ".6 .6 .6" if met else ".12 .12 .12", ".5" if met else ".2", smooth, ", ".join("%.4f %.4f %.4f" % tuple(v.co / U) for v in me.vertices), ", ".join("%d,%d,%d,-1" % tuple(t.vertices) for t in me.loop_triangles)))
    print(col, "size mm", [round(a, 1) for a in hi - lo], "low", [round(a, 1) for a in lo])
bpy.context.view_layer.update(); wrl("part", OUT + "/himag_er64.wrl"); wrl("leads", OUT + "/leads.wrl"); wrl("build", OUT + "/build.wrl")
bpy.ops.wm.save_as_mainfile(filepath=OUT + "/er64.blend")
