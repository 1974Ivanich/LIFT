# Проверка поручня в lulka_250.FCStd: дуги, углы, масса.
# Запуск: freecadcmd.exe freecad/check_rail_arcs.py
import math
import os
import FreeCAD as App

OUT_DIR = os.path.dirname(os.path.abspath(__file__))
doc = App.openDocument(os.path.join(OUT_DIR, "lulka_250.FCStd"))
rho = {"AISI 201": 7.86e-6, "UHMW-PE": 0.95e-6}
tot = {}
rail_m = 0.0
for o in doc.Objects:
    if o.TypeId != "Part::Feature":
        continue
    sh = o.Shape
    mat = getattr(o, "Material", "")
    m = sh.Volume * rho.get(mat, 0.0)
    tot[mat] = tot.get(mat, 0.0) + m
    if "Rail" in o.Label:
        bb = sh.BoundBox
        rail_m += m
        # углы вершин дуги (по точкам триангуляции)
        pts, _ = sh.tessellate(0.5)
        angs = sorted(set(round(math.degrees(math.atan2(p.y, p.x)) % 360.0) for p in pts))
        rr = [math.hypot(p.x, p.y) for p in pts]
        print("%s: solids=%d, объём=%.0f мм3, масса=%.2f кг" %
              (o.Label, len(sh.Solids), sh.Volume, m))
        print("  X %.1f..%.1f, Y %.1f..%.1f, Z %.1f..%.1f" %
              (bb.XMin, bb.XMax, bb.YMin, bb.YMax, bb.ZMin, bb.ZMax))
        print("  R %.1f..%.1f мм; углы: от %.0f до %.0f град" %
              (min(rr), max(rr), angs[0], angs[-1]))
print("поручень всего: %.2f кг" % rail_m)
print("модель: AISI 201 %.1f кг + UHMW-PE %.2f кг = %.1f кг" %
      (tot.get("AISI 201", 0.0), tot.get("UHMW-PE", 0.0),
       sum(tot.values())))
# полное кольцо 20x20x2 R=470 для сравнения
L = 2.0 * math.pi * 470.0
A = 20.0**2 - 16.0**2
print("полное кольцо 20x20x2 R=470: %.2f кг (дуги = половина)" % (L * A * 7.86e-6))
