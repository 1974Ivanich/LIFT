# Люлька Л-250 (КРУГЛАЯ): 250 кг — полная подвешенная масса.
# Круглый контур D980x2000 мм для шахты-цилиндра D1000 (зазор 10 мм по радиусу).
# Всё из AISI 201 (12Х15Г9НД): гнутые кольцевые рамы 40x40x2,5 (R=470), 4 стойки 40x40x2,
# поручень — две дуги 90° 20x20x2, балки пола и подъёма 40x40x2,5, пол 2x2 мм (4 мм, диск D980), поддон 2 мм.
# Проёмы поручня (90…180° и 270…360°) закрыты цепями Ø6 на ушках.
# 8 направляющих роликов D30x20 UHMW-PE (бочкообразный профиль R_crown=250) по гладкой стенке D1000 (2 яруса z=56 и 560 по 4 шт.);
# каждый ролик — на рычаге с осью, кронштейном на стойке и пружиной 20 Н/мм.
# Запуск: freecadcmd.exe freecad/lulka_250.py
import math
import os
import FreeCAD as App
import Part

OUT_DIR = os.path.dirname(os.path.abspath(__file__))

R_CRADLE = 490.0         # наружный радиус люльки (D980)
R_RING = 470.0           # средняя линия кольцевых рам
FT = 40.0
W_FRAME = 2.5            # стенка рам и балок 40x40x2,5
W_POST = 2.0
Z_FLOOR = 40.0
T_FLOOR = 4.0            # пол 4 мм = 2 слоя листа 2 мм
H_POST = 1860.0
Z_TOP = 1900.0
Z_LUG = 1940.0
H_CRADLE = 2000.0
R_POST = 469.6           # стойки: угол 40x40 вписан в R490
R_RING_IN = R_RING - FT / 2.0                    # 450.0 — внутренний радиус кольцевой рамы
ARM_X = math.sqrt(R_RING_IN**2 - (FT / 2.0)**2)  # 449.56 — полухорда до внутренней грани кольца (без пересечения)

RHO_201 = 7.86e-6
RHO_UHMW = 0.95e-6

doc = App.newDocument("Lulka_250")
grp = doc.addObject("App::DocumentObjectGroup", "Lulka_250")
grp.Label = "Люлька Л-250 круглая (D980x2000)"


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


def tube_box(name, x, y, z, lx, ly, lz, wall=W_FRAME,
             material="AISI 201", color=(0.55, 0.60, 0.65)):
    """Квадратная труба: полый параллелепипед со стенкой wall по всем граням."""
    outer = Part.makeBox(lx, ly, lz, App.Vector(x, y, z))
    dims = [lx, ly, lz]
    axis = dims.index(max(dims))
    inner_dims = [d - (0 if i == axis else 2 * wall) for i, d in enumerate(dims)]
    shift = [(0 if i == axis else wall) for i in range(3)]
    inner = Part.makeBox(inner_dims[0], inner_dims[1], inner_dims[2],
                         App.Vector(x + shift[0], y + shift[1], z + shift[2]))
    return add_solid(name, outer.cut(inner), material, color)


def shell(r_in, r_out, z0, h):
    return Part.makeCylinder(r_out, h, App.Vector(0, 0, z0)).cut(
        Part.makeCylinder(r_in, h, App.Vector(0, 0, z0)))


def ring_shape(rc, b, wall, z0):
    """Гнутое кольцо из квадратной трубы b x b x wall вокруг оси Z."""
    outer = shell(rc - b / 2.0, rc + b / 2.0, z0, b)
    hole = shell(rc - b / 2.0 + wall, rc + b / 2.0 - wall, z0 + wall, b - 2.0 * wall)
    return outer.cut(hole)


def bent_ring(name, rc, b, wall, z0, material="AISI 201", color=(0.55, 0.60, 0.65)):
    return add_solid(name, ring_shape(rc, b, wall, z0), material, color)


def rot(shape, ang_deg):
    shape.rotate(App.Vector(0, 0, 0), App.Vector(0, 0, 1), ang_deg)
    return shape


# --- Кольцевые рамы низа и верха: 40x40x2,5, гнутые, R=470 ---
bent_ring("Frame_Ring_Bot", R_RING, FT, W_FRAME, 0.0)
bent_ring("Frame_Ring_Top", R_RING, FT, W_FRAME, Z_TOP)

# --- Балки пола: крест 40x40x2,5, z = 0..40 ---
tube_box("Floor_Beam_X", -ARM_X, -FT / 2.0, 0.0, 2.0 * ARM_X, FT, FT)
tube_box("Floor_Beam_Y1", -FT / 2.0, FT / 2.0, 0.0, FT, ARM_X - FT / 2.0, FT)
tube_box("Floor_Beam_Y2", -FT / 2.0, -ARM_X, 0.0, FT, ARM_X - FT / 2.0, FT)

# --- Пол: диск D980, 2 слоя по 2 мм (4 мм) AISI 201, z = 40..44, с вырезами под 4 стойки ---
POST_ANGLES = (45.0, 135.0, 225.0, 315.0)
floor_shape = Part.makeCylinder(R_CRADLE, T_FLOOR, App.Vector(0, 0, Z_FLOOR))
for ang in POST_ANGLES:
    notch = Part.makeBox(FT, FT, T_FLOOR + 2.0,
                         App.Vector(R_POST - FT / 2.0, -FT / 2.0, Z_FLOOR - 1.0))
    rot(notch, ang)
    floor_shape = floor_shape.cut(notch)
add_solid("Floor_Plate", floor_shape,
          "AISI 201", (0.75, 0.78, 0.82))

# --- Поддон: обечайка D900, лист 2 мм AISI 201, z = 44..144 ---
Z_TOE = Z_FLOOR + T_FLOOR
H_TOE = 100.0
T_TOE = 2.0
add_solid("Toe_Shell", shell(450.0 - T_TOE, 450.0, Z_TOE, H_TOE),
          "AISI 201", (0.75, 0.78, 0.82))

# --- Стойки: 4 шт. 40x40x2 на 45, 135, 225, 315 град., z = 40..1900 ---
n = 0
for ang in POST_ANGLES:
    n += 1
    post = Part.makeBox(FT, FT, H_POST, App.Vector(R_POST - FT / 2.0, -FT / 2.0, Z_FLOOR))
    inner = Part.makeBox(FT - 2 * W_POST, FT - 2 * W_POST, H_POST,
                         App.Vector(R_POST - FT / 2.0 + W_POST, -FT / 2.0 + W_POST, Z_FLOOR))
    post = post.cut(inner)
    rot(post, ang)
    add_solid("Post_%02d" % n, post, "AISI 201", (0.55, 0.60, 0.65))

# --- Поручень: две дуги 90° (0…90° и 180…270°), труба 20x20x2, R=470, z = 1040..1060 ---
# Секторы 90…180° и 270…360° убраны; проёмы закрыты цепями на ушках.
Z_RAIL = 1040.0
rail_ring = ring_shape(R_RING, 20.0, 2.0, Z_RAIL)
q1 = Part.makeBox(600.0, 600.0, 80.0, App.Vector(0.0, 0.0, Z_RAIL - 10.0))
q3 = Part.makeBox(600.0, 600.0, 80.0, App.Vector(-600.0, -600.0, Z_RAIL - 10.0))
add_solid("Rail_Arc_1", rail_ring.common(q1), "AISI 201", (0.55, 0.60, 0.65))
add_solid("Rail_Arc_2", rail_ring.common(q3), "AISI 201", (0.55, 0.60, 0.65))

# --- Ушки цепей на концах поручня (0, 90, 180, 270 град.), плита 24x8x20, отв. Ø8 ---
Z_EYE = 1070.0
n = 0
for ang in (0.0, 90.0, 180.0, 270.0):
    n += 1
    eye = Part.makeBox(24.0, 8.0, 20.0, App.Vector(R_RING - 12.0, -4.0, 1060.0))
    hole = Part.makeCylinder(4.0, 12.0, App.Vector(R_RING, -6.0, Z_EYE), App.Vector(0, 1, 0))
    eye = eye.cut(hole)
    rot(eye, ang)
    add_solid("Chain_Eye_%02d" % n, eye, "AISI 201", (0.45, 0.50, 0.55))

# --- Цепи Ø6 в проёмах Q2 (90…180°) и Q4 (270…360°), провис 90 мм ---
def chain_shape(A, B, sag=90.0, nseg=12, r=3.0):
    pts = []
    for i in range(nseg + 1):
        t = i / float(nseg)
        pts.append(App.Vector(A.x + (B.x - A.x) * t, A.y + (B.y - A.y) * t,
                              1070.0 - 4.0 * sag * t * (1.0 - t)))
    segs = []
    for a, b in zip(pts, pts[1:]):
        d = b - a
        segs.append(Part.makeCylinder(r, d.Length, a, d))
    return Part.makeCompound(segs)


chain_shape_1 = chain_shape(App.Vector(0, 470, 0), App.Vector(-470, 0, 0))
add_solid("Chain_1", chain_shape_1, "AISI 201", (0.45, 0.50, 0.55))
chain_shape_2 = chain_shape(App.Vector(470, 0, 0), App.Vector(0, -470, 0))
add_solid("Chain_2", chain_shape_2, "AISI 201", (0.45, 0.50, 0.55))

# --- Балки подъёма: крест 40x40x2,5, z = 1900..1940 ---
tube_box("Lift_Beam_X", -ARM_X, -FT / 2.0, Z_TOP, 2.0 * ARM_X, FT, FT)
tube_box("Lift_Beam_Y1", -FT / 2.0, FT / 2.0, Z_TOP, FT, ARM_X - FT / 2.0, FT)
tube_box("Lift_Beam_Y2", -FT / 2.0, -ARM_X, Z_TOP, FT, ARM_X - FT / 2.0, FT)

# --- Ушко подъёма: плита 12x80x60, отверстие D26, AISI 201 ---
LUG_H = H_CRADLE - Z_LUG          # 60
lug = Part.makeBox(80.0, 12.0, LUG_H, App.Vector(-40.0, -6.0, Z_LUG))
hole = Part.makeCylinder(13.0, 12.0, App.Vector(0.0, -6.0, Z_LUG + LUG_H / 2.0), App.Vector(0, 1, 0))
add_solid("Lift_Lug", lug.cut(hole), "AISI 201", (0.45, 0.50, 0.55))

# --- Направляющие ролики D30x20 UHMW-PE и узлы крепления ---
# Шахта 1000 мм — направляющая у пола. Ярусы z = 60 и 560 мм (разнос 500 мм):
# оба в стенке при подъёме до 425 мм; пружины 20 Н/мм (натяг 80 Н). Углы 0, 90, 180, 270 град.
GUIDE_LEVELS = (56.0, 560.0)   # нижний ярус 56 (край ролика на z=41, над кольцом низа 0..40)
ROLL_R = 15.0
ROLL_W = 20.0
ROLL_CROWN_R = 250.0           # радиус бочкообразности (< R_wall=500): исключает кромочный контакт
R_ROLLER_C = 500.0 - ROLL_R    # 485.0: контакт в центре ширины ролика на R500
PHI = 25.0                     # ролик смещён от стойки по окружности на 25°
PIVOT = (470.0, 58.0)          # ось рычага (местные координаты: x — радиус, y — касательная)
SPRING_ARM = 110.0             # плечо крепления пружины от оси рычага, мм (перпендикулярно рычагу)
SPRING_LEN = 60.0              # длина пружины сжатия внутрь контура, мм
STOP_MAX_STROKE = 6.5          # макс. ход ролика до жёсткого упора (зазор рама–стенка >= 3.5 мм)


def helix_spring(S1, S2, coil_r=6.0, wire_r=1.25, turns=10, npts=100):
    axis = S2 - S1
    L = axis.Length
    e1 = axis * (1.0 / L)
    tmp = App.Vector(0, 0, 1) if abs(e1.z) < 0.9 else App.Vector(1, 0, 0)
    e2 = e1.cross(tmp).normalize()
    e3 = e1.cross(e2).normalize()
    pts = []
    for i in range(npts + 1):
        t = i / float(npts)
        a = 2.0 * math.pi * turns * t
        pts.append(S1 + e1 * (L * t) + e2 * (coil_r * math.cos(a)) + e3 * (coil_r * math.sin(a)))
    wire = Part.makePolygon(pts)
    prof = Part.Wire([Part.makeCircle(wire_r, pts[0], e1)])
    return wire.makePipe(prof)


def guide_unit(ang, z):
    """Узел ролика: 2 кронштейна, рычаг, 2 щеки, ось рычага, ось ролика, пружина."""
    parts = []
    # кронштейны (верхний и нижний) на боковой грани стойки
    parts.append(Part.makeBox(28.0, 44.0, 8.0, App.Vector(456.0, 20.0, z)))
    parts.append(Part.makeBox(28.0, 44.0, 8.0, App.Vector(456.0, 20.0, z + 24.0)))
    # ось рычага (вертикальная, Ø10, z..z+24)
    parts.append(Part.makeCylinder(5.0, 24.0, App.Vector(PIVOT[0], PIVOT[1], z), App.Vector(0, 0, 1)))
    # рычаг: полоса 16x8 (16 мм в плоскости X-Y радиальной силы, 8 мм по Z — работа по сильной оси)
    tx = R_ROLLER_C * math.cos(math.radians(PHI))
    ty = R_ROLLER_C * math.sin(math.radians(PHI))
    dx, dy = tx - PIVOT[0], ty - PIVOT[1]
    L = math.hypot(dx, dy)
    ux, uy = dx / L, dy / L
    delta = math.degrees(math.atan2(dy, dx))
    lever = Part.makeBox(L + 8.0, 16.0, 8.0, App.Vector(0.0, -4.0, 0.0))
    lever.rotate(App.Vector(0, 0, 0), App.Vector(0, 0, 1), delta)
    sx, sy = PIVOT[0] - 8.0 * ux, PIVOT[1] - 8.0 * uy
    lever.translate(App.Vector(sx, sy, z + 12.0))
    parts.append(lever)
    # щёки под ось ролика (местный поворот на PHI от стойки)
    ear1 = Part.makeBox(22.0, 4.0, 30.0, App.Vector(R_ROLLER_C - 18.0, 10.0, z - 12.0))
    ear2 = Part.makeBox(22.0, 4.0, 30.0, App.Vector(R_ROLLER_C - 18.0, -14.0, z - 12.0))
    rot(ear1, PHI)
    rot(ear2, PHI)
    parts.extend([ear1, ear2])
    # ось ролика Ø8 по касательной
    th = math.radians(ang + PHI)
    cx, cy = R_ROLLER_C * math.cos(th), R_ROLLER_C * math.sin(th)
    tang = App.Vector(-math.sin(th), math.cos(th), 0.0)
    parts.append(Part.makeCylinder(4.0, 36.0, App.Vector(cx, cy, z) - tang * 18.0, tang))
    # пружина сжатия: перпендикулярно рычагу на плече SPRING_ARM (без коллизии с осью и рычагом)
    nx_in, ny_in = -uy, ux     # нормаль к рычагу внутрь люльки
    S1l = App.Vector(PIVOT[0] + SPRING_ARM * ux + 12.0 * nx_in,
                     PIVOT[1] + SPRING_ARM * uy + 12.0 * ny_in, z + 16.0)
    S2l = App.Vector(S1l.x + SPRING_LEN * nx_in, S1l.y + SPRING_LEN * ny_in, z + 16.0)
    sp = helix_spring(S1l, S2l)
    # жёсткий упор ограничителя хода рычага (ход на ролике <= STOP_MAX_STROKE = 6.5 мм)
    stop_gap_arm = STOP_MAX_STROKE * (SPRING_ARM / 146.06)
    stop_c = App.Vector(PIVOT[0] + (SPRING_ARM - 22.0) * ux + (12.0 + stop_gap_arm + 6.0) * nx_in,
                        PIVOT[1] + (SPRING_ARM - 22.0) * uy + (12.0 + stop_gap_arm + 6.0) * ny_in,
                        z + 8.0)
    stop_blk = Part.makeBox(12.0, 12.0, 16.0, App.Vector(-6.0, -6.0, 0.0))
    stop_blk.rotate(App.Vector(0, 0, 0), App.Vector(0, 0, 1), delta)
    stop_blk.translate(stop_c)
    parts.append(stop_blk)
    for p in parts:
        rot(p, ang)
    parts.append(rot(sp, ang))
    return Part.makeCompound(parts)


def guide_roller(ang, z):
    """Бочкообразный ролик D30x20 (R_crown=250): контакт по центру ширины, кромки с зазором 0,10 мм."""
    th = math.radians(ang + PHI)
    cx, cy = R_ROLLER_C * math.cos(th), R_ROLLER_C * math.sin(th)
    ax, ay = -math.sin(th), math.cos(th)
    r_edge = ROLL_R - (ROLL_W / 2.0)**2 / (2.0 * ROLL_CROWN_R)  # 14.8 мм на краях
    c_vec = App.Vector(cx, cy, z)
    a_vec = App.Vector(ax, ay, 0.0)
    w1 = Part.Wire([Part.makeCircle(r_edge, c_vec - a_vec * (ROLL_W / 2.0), a_vec)])
    w2 = Part.Wire([Part.makeCircle(ROLL_R, c_vec, a_vec)])
    w3 = Part.Wire([Part.makeCircle(r_edge, c_vec + a_vec * (ROLL_W / 2.0), a_vec)])
    return Part.makeLoft([w1, w2, w3], True, True)


n = 0
for z in GUIDE_LEVELS:
    for ang in POST_ANGLES:
        n += 1
        add_solid("Guide_Unit_%02d" % n, guide_unit(ang, z), "AISI 201", (0.55, 0.60, 0.65))
        add_solid("Guide_Roller_%02d" % n, guide_roller(ang, z), "UHMW-PE", (0.25, 0.45, 0.65))

doc.recompute()

rho = {"AISI 201": RHO_201, "UHMW-PE": RHO_UHMW}
mass = {"AISI 201": 0.0, "UHMW-PE": 0.0}
for o in grp.Group:
    mass[o.Material] += o.Shape.Volume * rho[o.Material]

print("MASS_201_kg=%.1f" % mass["AISI 201"])
print("MASS_ROLLERS_kg=%.2f" % mass["UHMW-PE"])
print("MASS_TOTAL_kg=%.1f" % sum(mass.values()))
print("GUIDE_UNIT_kg=%.2f" % (guide_unit(45.0, 560.0).Volume * RHO_201))

fcstd = os.path.join(OUT_DIR, "lulka_250.FCStd")
doc.saveAs(fcstd)
step = os.path.join(OUT_DIR, "lulka_250.step")
Part.export([o for o in grp.Group], step)
print("SAVED=" + fcstd)
print("EXPORTED=" + step)
print("SOLIDS=%d" % len(grp.Group))
