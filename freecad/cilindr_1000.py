# Шахта-цилиндр: внутренний D1000, H=1420, без дна и крышки.
# Стенка — лист 2 мм AISI 201 (наружный D1004).
# Ленты снаружи не ставятся: устойчивость стенки обеспечивают верхние и нижние анкеры.
# Крепление к ж/б: 16 анкерных площадок 80x80 (3 слоя по 2 мм = 6 мм; 8 сверху + 8 снизу, через 45 град)
# с отв. D14 под анкер М12; площадка приварена к стенке и срезана изнутри по D1004.
# Вся конструкция AISI 201 (снаружи гидроизоляция).
# Запуск: freecadcmd.exe freecad/cilindr_1000.py
import os
import FreeCAD as App
import Part

OUT_DIR = os.path.dirname(os.path.abspath(__file__))

D_IN = 1000.0
R_IN = D_IN / 2.0           # 500
T_SHEET = 2.0
R_OUT = R_IN + T_SHEET      # 502
H = 1420.0

# --- верхнее замкнутое кольцо жёсткости и нижние анкерные площадки ---
P_SIZE = 80.0               # размер нижней площадки (по радиусу и по хорде)
P_T = 6.0                   # толщина: 3 слоя листа 2 мм
P_HOLE = 14.0               # отв. под анкер М12
P_ANGLES = (0.0, 45.0, 90.0, 135.0, 180.0, 225.0, 270.0, 315.0)
P_HOLE_R = R_OUT + P_SIZE / 2.0   # 542 — ось отверстия
TOP_RING_W = 50.0           # ширина замкнутого верхнего кольца жёсткости (R502..552, толщина 6 мм)
TOP_RING_HOLE_R = R_OUT + TOP_RING_W / 2.0  # 527 — ось 8 анкерных отверстий М12 в кольце

# --- заходная воронка снизу (z=-60..0) и 2 вертикальные направляющие ниже шахты (z=-1700..-60) ---
FUNNEL_H = 60.0             # высота заходного конуса, мм
FUNNEL_R_BOT = R_IN + 20.0  # R520 снизу -> R500 на z=0 (угол 18.4 град)
GUIDE_RAIL_Z0 = -1700.0     # низ вертикальных направляющих (ниже дна люльки z=-1660)
GUIDE_RAIL_Z1 = -FUNNEL_H   # стык под заходной воронкой
GUIDE_RAIL_B = 40.0         # профильная труба 40x40x3 по двум стенам (±X)
GUIDE_RAIL_S = 3.0

RHO_201 = 7.86e-6

doc = App.newDocument("Cilindr_1000")
grp = doc.addObject("App::DocumentObjectGroup", "Cilindr_1000")
grp.Label = "Шахта-цилиндр D1000x1420, лист 2 мм + анкерные площадки, AISI 201"


def add_solid(name, shape, material, color):
    obj = doc.addObject("Part::Feature", name)
    obj.Label = name
    obj.Shape = shape
    obj.addProperty("App::PropertyString", "Material", "Data").Material = material
    try:
        obj.ViewObject.ShapeColor = color
    except Exception:
        pass
    grp.addObject(obj)
    return obj


def shell(r_in, r_out, z0, h):
    return Part.makeCylinder(r_out, h, App.Vector(0, 0, z0)).cut(
        Part.makeCylinder(r_in, h, App.Vector(0, 0, z0)))


def rot(shape, ang_deg):
    shape.rotate(App.Vector(0, 0, 0), App.Vector(0, 0, 1), ang_deg)
    return shape


def anchor_plates(z0):
    """8 площадок 80x80x6 (3x2 мм) по окружности через 45 град; внутренняя грань по стенке R502."""
    parts = []
    for ang in P_ANGLES:
        pl = Part.makeBox(P_SIZE, P_SIZE, P_T, App.Vector(R_OUT, -P_SIZE / 2.0, z0))
        # срез изнутри по наружной поверхности стенки
        pl = pl.cut(Part.makeCylinder(R_OUT, P_T + 2.0, App.Vector(0, 0, z0 - 1.0)))
        # отв. D14 под анкер М12 (вертикальное, в перекрытие/пол)
        hole = Part.makeCylinder(P_HOLE / 2.0, P_T + 2.0,
                                 App.Vector(P_HOLE_R, 0.0, z0 - 1.0),
                                 App.Vector(0, 0, 1))
        pl = pl.cut(hole)
        parts.append(rot(pl, ang))
    return Part.makeCompound(parts)


def top_stiff_ring(z0):
    """Замкнутое верхнее кольцо жёсткости 50x6 мм (R502..552) с 8 отв. D14 под анкеры М12.
    Физически замыкает верхнюю кромку обечайки (исключает свободную моду n=4 между анкерами)."""
    ring = shell(R_OUT, R_OUT + TOP_RING_W, z0, P_T)
    for ang in P_ANGLES:
        hole = Part.makeCylinder(P_HOLE / 2.0, P_T + 2.0,
                                 App.Vector(TOP_RING_HOLE_R, 0.0, z0 - 1.0),
                                 App.Vector(0, 0, 1))
        ring = ring.cut(rot(hole, ang))
    return ring


def entry_funnel():
    """Заходная конусная воронка снизу шахты (z=-60..0, R520->R500, угол 18.4°, лист 2 мм)."""
    c_out = Part.makeCone(FUNNEL_R_BOT + T_SHEET, R_OUT, FUNNEL_H,
                          App.Vector(0, 0, -FUNNEL_H), App.Vector(0, 0, 1))
    c_in = Part.makeCone(FUNNEL_R_BOT, R_IN, FUNNEL_H,
                         App.Vector(0, 0, -FUNNEL_H), App.Vector(0, 0, 1))
    return c_out.cut(c_in)


def lower_guides():
    """2 вертикальные направляющие трубы 40x40x3 по двум стенам (±X, рабочая грань R500, z=-1700..-60)."""
    h_rail = GUIDE_RAIL_Z1 - GUIDE_RAIL_Z0
    parts = []
    for sx in (1.0, -1.0):
        x0 = R_IN if sx > 0 else -(R_IN + GUIDE_RAIL_B)
        outer = Part.makeBox(GUIDE_RAIL_B, GUIDE_RAIL_B, h_rail,
                             App.Vector(x0, -GUIDE_RAIL_B / 2.0, GUIDE_RAIL_Z0))
        inner = Part.makeBox(GUIDE_RAIL_B - 2.0 * GUIDE_RAIL_S,
                             GUIDE_RAIL_B - 2.0 * GUIDE_RAIL_S,
                             h_rail + 2.0,
                             App.Vector(x0 + GUIDE_RAIL_S,
                                        -(GUIDE_RAIL_B / 2.0 - GUIDE_RAIL_S),
                                        GUIDE_RAIL_Z0 - 1.0))
        parts.append(outer.cut(inner))
    return Part.makeCompound(parts)


# --- Стенка: обечайка, внутренний D1000, лист 2 мм, z = 0..1420 ---
wall = shell(R_IN, R_OUT, 0.0, H)
add_solid("Shell_Wall", wall, "AISI 201", (0.75, 0.78, 0.82))

# --- Верхнее замкнутое кольцо жёсткости (z=1414..1420) и 8 нижних анкерных площадок (z=0..6) ---
add_solid("Top_Stiff_Ring", top_stiff_ring(H - P_T), "AISI 201", (0.50, 0.58, 0.65))
add_solid("Anchor_Bottom", anchor_plates(0.0), "AISI 201", (0.55, 0.60, 0.65))

# --- Заходная воронка снизу (z=-60..0) и 2 вертикальные направляющие ниже шахты (z=-1700..-60) ---
add_solid("Entry_Funnel", entry_funnel(), "AISI 201", (0.70, 0.74, 0.80))
add_solid("Lower_Guides", lower_guides(), "AISI 201", (0.50, 0.55, 0.62))

doc.recompute()

rho = {"AISI 201": RHO_201}
mass = {"AISI 201": 0.0}
for o in grp.Group:
    mass[o.Material] += o.Shape.Volume * rho[o.Material]

print("MASS_201_kg=%.2f" % mass["AISI 201"])
print("MASS_TOTAL_kg=%.2f" % sum(mass.values()))
for o in grp.Group:
    print("  %s: %.2f kg, solids=%d" % (o.Name, o.Shape.Volume * RHO_201, len(o.Shape.Solids)))
print("D_OUT_SHELL=%.0f" % (2.0 * R_OUT))
print("HEIGHT=%.0f" % H)

fcstd = os.path.join(OUT_DIR, "cilindr_1000.FCStd")
doc.saveAs(fcstd)
step = os.path.join(OUT_DIR, "cilindr_1000.step")
Part.export([o for o in grp.Group], step)
print("SAVED=" + fcstd)
print("EXPORTED=" + step)
print("SOLIDS=%d" % len(grp.Group))
