# Экспорт STEP шахты и люльки (актуальные модели).
import os
import FreeCAD as App
import Part

D = os.path.dirname(os.path.abspath(__file__))
for name, out in (("cilindr_1000", "cilindr_1000.step"), ("lulka_250", "lulka_250.step")):
    doc = App.openDocument(os.path.join(D, name + ".FCStd"))
    objs = [o for o in doc.Objects if o.TypeId == "Part::Feature"]
    m = sum(o.Shape.Volume for o in objs) * 7.86e-6
    if name == "lulka_250":
        m_rol = sum(o.Shape.Volume for o in objs if "Roller" in o.Name or "Ролик" in o.Label) * 0.95e-6
        m = m - m_rol * 7.86 / 0.95 + m_rol
    print("%s: bodies=%d mass=%.1f kg" % (name, len(objs), m))
    Part.export(objs, os.path.join(D, out))
    App.closeDocument(doc.Name)
print("DONE")
