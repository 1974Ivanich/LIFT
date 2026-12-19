"""Проверка общих геометрических параметров проекта без FreeCAD и NumPy.

Запуск из корня проекта:
    python freecad/check_geometry_consistency.py
Код возврата 0 означает, что проверенные параметры совпадают.
"""
import ast
import os
import sys

ROOT = os.path.dirname(os.path.abspath(__file__))


def assignments(path):
    with open(path, "r", encoding="utf-8") as fh:
        tree = ast.parse(fh.read(), filename=path)
    result = {}
    for node in ast.walk(tree):
        targets = []
        if isinstance(node, ast.Assign):
            targets = node.targets
        elif isinstance(node, ast.AnnAssign):
            targets = [node.target]
        for target in targets:
            if isinstance(target, ast.Name):
                try:
                    result[target.id] = ast.literal_eval(node.value)
                except (ValueError, TypeError, SyntaxError):
                    pass
            elif isinstance(target, (ast.Tuple, ast.List)) and isinstance(node.value, (ast.Tuple, ast.List)):
                try:
                    values = ast.literal_eval(node.value)
                    for item, value in zip(target.elts, values):
                        if isinstance(item, ast.Name):
                            result[item.id] = value
                except (ValueError, TypeError, SyntaxError):
                    pass
    return result


def check_equal(name, expected, values):
    bad = [(file_name, value) for file_name, value in values.items() if value != expected]
    if bad:
        print("FAIL %-12s expected=%r got=%s" % (name, expected, bad))
        return False
    print("OK   %-12s = %r" % (name, expected))
    return True


files = {
    "assembly": assignments(os.path.join(ROOT, "assembly_l250.py")),
    "calc_lulka": assignments(os.path.join(ROOT, "calc_lulka.py")),
    "model": assignments(os.path.join(ROOT, "lulka_250.py")),
    "shaft_model": assignments(os.path.join(ROOT, "cilindr_1000.py")),
    "braking": assignments(os.path.join(ROOT, "calc_emergency_braking.py")),
    "contact": assignments(os.path.join(ROOT, "calc_guide_contact.py")),
    "suspension": assignments(os.path.join(ROOT, "calc_suspension_free.py")),
    "asymmetric": assignments(os.path.join(ROOT, "calc_asymmetric_load.py")),
}
checks = [
    ("H_SHAFT", 1420.0, {name: data.get("H_SHAFT") for name, data in files.items()
                         if "H_SHAFT" in data}),
    ("H_CRADLE", 2000.0, {name: data.get("H_CRADLE") for name, data in files.items() if "H_CRADLE" in data}),
    ("TRAVEL", 3000.0, {name: data.get("TRAVEL") for name, data in files.items() if "TRAVEL" in data}),
    ("DEPTH_TOP", 80.0, {name: data.get("DEPTH_TOP") for name, data in files.items()
                        if "DEPTH_TOP" in data}),
    ("GUIDE_Z", (56.0, 560.0), {"calc_lulka": files["calc_lulka"]["GUIDE_Z"]}),
    ("GUIDE_LEVELS", (56.0, 560.0), {"model": files["model"]["GUIDE_LEVELS"]}),
    ("R_CRADLE", 490.0, {"calc_lulka": files["calc_lulka"]["R"]}),
    ("R_CRADLE_MODEL", 490.0, {"model": files["model"]["R_CRADLE"]}),
    ("T_FLOOR", 4.0, {"calc_lulka": files["calc_lulka"]["T_FLOOR"],
                      "model": files["model"]["T_FLOOR"]}),
    ("P_T", 6.0, {"shaft_model": files["shaft_model"]["P_T"]}),
    ("Z_CG", 548.0, {
        "assembly": files["assembly"]["z_cg_loc"],
        "braking": files["braking"]["Z_CG"],
        "contact": files["contact"]["Z_CG"],
        "suspension": files["suspension"]["Z_CG"],
        "asymmetric": files["asymmetric"]["Z_CG"],
    }),
    ("Z_PIVOT", 1970.0, {
        "assembly": files["assembly"]["z_pivot"],
        "braking": files["braking"]["Z_SUSP"],
        "suspension": files["suspension"]["Z_SUSP"],
        "asymmetric": files["asymmetric"]["Z_SUSP"],
    }),
]

ok = all(check_equal(name, expected, values) for name, expected, values in checks)
if not ok:
    sys.exit(1)
print("Geometry consistency: PASS")
