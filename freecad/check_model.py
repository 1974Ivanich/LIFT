# Проверка модели и экспорт STEP (пункт 9).
# Запуск: freecadcmd.exe freecad/check_model.py
import os
import FreeCAD as App
import Part

D = os.path.dirname(os.path.abspath(__file__))
doc = App.openDocument(os.path.join(D, "sborka_l250.FCStd"))
objs = [o for o in doc.Objects if o.TypeId == "Part::Feature"]
print("OBJECTS=%d" % len(objs))
bad = 0
for o in objs:
    try:
        ok = o.Shape.isValid()
    except Exception:
        ok = False
    if not ok:
        bad += 1
        print("BAD=%s" % o.Name)
print("INVALID=%d" % bad)
bb = None
for o in objs:
    b = o.Shape.BoundBox
    if bb is None:
        bb = App.BoundBox(b)
    else:
        bb.add(b)
print("BBOX=(%.0f,%.0f,%.0f)-(%.0f,%.0f,%.0f)" % (bb.XMin, bb.YMin, bb.ZMin, bb.XMax, bb.YMax, bb.ZMax))
# шахта цилиндр z=0..1420; люлька верхнее положение 1340..3340; нижнее -1660..340
names = {o.Name: o for o in objs}
for nm in ("Shell_Wall", "Anchor_Top", "Anchor_Bottom"):
    if nm in names:
        b = names[nm].Shape.BoundBox
        print("%s bbox X %.0f..%.0f Y %.0f..%.0f Z %.0f..%.0f solids=%d" %
              (nm, b.XMin, b.XMax, b.YMin, b.YMax, b.ZMin, b.ZMax, len(names[nm].Shape.Solids)))
    else:
        print("MISSING=%s" % nm)
# экспорт STEP сборки
out = os.path.join(D, "sborka_l250.step")
Part.export(objs, out)
print("STEP=%s" % out)
App.closeDocument(doc.Name)
