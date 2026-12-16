# Шахта-цилиндр: внутренний D1000, H=1000, без дна и крышки.
# Стенка — лист 2 мм AISI 201 (наружный D1004).
# Снизу снаружи — силовая лента шириной 30 мм, толщиной 3 мм, AISI 201,
# приварена к наружной стенке сплошным швом по верхней и нижней кромке; наружный D1010.
# Вся конструкция AISI 201 (снаружи гидроизоляция).
# Запуск: freecadcmd.exe freecad/cilindr_1000.py
import os
import FreeCAD as App
import Part

OUT_DIR = os.path.dirname(os.path.abspath(__file__))

D_IN = 1000.0
R_IN = D_IN / 2.0           # 500
T_SHEET = 2.0
H = 1000.0
BAND_W = 30.0               # ширина ленты по высоте
BAND_T = 3.0                # толщина ленты
BAND_Z0 = 0.0

RHO_201 = 7.86e-6

doc = App.newDocument("Cilindr_1000")
grp = doc.addObject("App::DocumentObjectGroup", "Cilindr_1000")
grp.Label = "Шахта-цилиндр D1000x1000, лист 2 мм + лента 30x3, AISI 201"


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


# --- Стенка: обечайка, внутренний D1000, лист 2 мм, z = 0..1000 ---
wall = shell(R_IN, R_IN + T_SHEET, 0.0, H)
add_solid("Shell_Wall", wall, "AISI 201", (0.75, 0.78, 0.82))

# --- Лента снаружи внизу: R502..R505, z = 0..30 ---
band = shell(R_IN + T_SHEET, R_IN + T_SHEET + BAND_T, BAND_Z0, BAND_W)
add_solid("Band_Bottom", band, "AISI 201", (0.55, 0.60, 0.65))

doc.recompute()

rho = {"AISI 201": RHO_201}
mass = {"AISI 201": 0.0}
for o in grp.Group:
    mass[o.Material] += o.Shape.Volume * rho[o.Material]

print("MASS_201_kg=%.1f" % mass["AISI 201"])
print("MASS_TOTAL_kg=%.1f" % sum(mass.values()))
print("D_OUT_SHELL=%.0f" % (2.0 * (R_IN + T_SHEET)))
print("D_OUT_BAND=%.0f" % (2.0 * (R_IN + T_SHEET + BAND_T)))

fcstd = os.path.join(OUT_DIR, "cilindr_1000.FCStd")
doc.saveAs(fcstd)
step = os.path.join(OUT_DIR, "cilindr_1000.step")
Part.export([o for o in grp.Group], step)
print("SAVED=" + fcstd)
print("EXPORTED=" + step)
print("SOLIDS=%d" % len(grp.Group))
