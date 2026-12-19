"""Автоматические проверки расчётных скриптов LIFT.

Запуск:
    python -m unittest discover -s tests -v

Тесты проверяют воспроизводимость чисел и согласованность моделей, а не
безопасность конструкции: расчётные оценки остаются предварительными.
"""
import os
import pathlib
import re
import shutil
import subprocess
import sys
import tempfile
import unittest

ROOT = pathlib.Path(__file__).resolve().parents[1]
FREECAD = ROOT / "freecad"


def run_ok(name, *args, env=None):
    if env is None:
        env = os.environ.copy()
        env.pop("A_HORIZONTAL", None)
    proc = subprocess.run(
        [sys.executable, str(FREECAD / name), *args],
        cwd=str(ROOT), capture_output=True, text=True, encoding="utf-8", timeout=120,
        env=env,
    )
    if proc.returncode != 0:
        raise AssertionError(f"{name} failed rc={proc.returncode}\n{proc.stdout}\n{proc.stderr}")
    return proc.stdout


def find_freecadcmd():
    cand = os.environ.get("FREECADCMD")
    if cand and pathlib.Path(cand).exists():
        return cand
    for p in (r"C:\Program Files\FreeCAD 26.3\bin\freecadcmd.exe",):
        if pathlib.Path(p).exists():
            return p
    return shutil.which("freecadcmd") or shutil.which("FreeCADCmd")


def run_freecad(name, env_extra=None, out_dir=None):
    fc = find_freecadcmd()
    if not fc:
        raise unittest.SkipTest("FreeCADCmd недоступен")
    env = os.environ.copy()
    env.pop("A_HORIZONTAL", None)
    env["PYTHONIOENCODING"] = "utf-8"
    if env_extra:
        env.update(env_extra)
    if out_dir:
        env["LIFT_OUT_DIR"] = str(out_dir)
    proc = subprocess.run([fc, str(FREECAD / name)], cwd=str(ROOT),
                          capture_output=True, timeout=300, env=env)
    if proc.returncode != 0:
        raise AssertionError(f"{name} (FreeCAD) failed rc={proc.returncode}\n{proc.stderr[-2000:]}")
    for enc in ("utf-8", "cp1251"):
        try:
            return proc.stdout.decode(enc)
        except UnicodeDecodeError:
            continue
    return proc.stdout.decode("utf-8", "replace")


class EmergencyBrakingTests(unittest.TestCase):
    def test_stop_cases_and_separated_angle(self):
        out = run_ok("calc_emergency_braking.py")
        rows = {}
        for line in out.splitlines():
            parts = [p.strip() for p in line.split(",")]
            if len(parts) == 8 and re.fullmatch(r"\d+\.\d+", parts[0]):
                rows[float(parts[0])] = parts
        self.assertAlmostEqual(float(rows[0.3][3]), 2591, delta=1.0)
        self.assertAlmostEqual(float(rows[0.3][4]), 1.057, delta=0.002)
        self.assertAlmostEqual(float(rows[0.05][3]), 3286, delta=1.0)
        self.assertAlmostEqual(float(rows[0.05][4]), 1.340, delta=0.002)
        for parts in rows.values():
            self.assertEqual(float(parts[6]), 0.0)
        self.assertIn("равновесный", out)


class BoundaryAndGuideWindowTests(unittest.TestCase):
    def test_boundary_conditions_window(self):
        out = run_ok("check_boundary_conditions.py")
        self.assertIn("Boundary conditions: PASS", out)
        self.assertIn("H 1420.0", out)
        self.assertIn("495.0...1381.0", out)
        self.assertIn("ширина 886.0", out)
        self.assertIn("P_d=3188", out)
        self.assertNotIn("525.0...991.0", out)

    def test_guide_window_consistent_across_scripts(self):
        lulka = run_ok("calc_lulka.py")
        bnd = run_ok("check_boundary_conditions.py")
        for out in (lulka, bnd):
            self.assertIn("495", out)
            self.assertIn("1381", out)
            self.assertIn("886", out)
            self.assertNotIn("525", out)
            self.assertNotIn("466", out)
            self.assertNotIn("H=1000", out)
        self.assertNotIn("510…1010", lulka)


class DynamicsConsistencyTests(unittest.TestCase):
    def test_vertical_speed_is_not_lateral_acceleration(self):
        lulka = run_ok("calc_lulka.py")
        susp = run_ok("calc_suspension_free.py")
        for out in (lulka, susp):
            self.assertIn("A_HORIZONTAL", out)
            self.assertNotIn("139 Н", out)
        self.assertNotIn("3.24 град", lulka)
        self.assertIn("H=250 Н", lulka)
        self.assertIn("равновесный", lulka)
        self.assertIn("идеализ", susp)

    def test_guide_contact_reports_width_in_mm_and_caveat(self):
        out = run_ok("calc_guide_contact.py")
        self.assertIn("ширина ролика 20.0 мм", out)
        self.assertNotIn("ширина ролика 0.0 мм", out)
        self.assertIn("5.510", out)
        self.assertIn("НЕ ПОДТВЕРЖДЕНО", out)


class CylinderShaftTests(unittest.TestCase):
    def test_shaft_stability_anchors_and_mass(self):
        try:
            import numpy  # noqa: F401
        except ImportError:
            self.skipTest("numpy не установлен")
        out = run_ok("calc_cylinder_ring.py")
        self.assertIn("лент нет", out)
        self.assertIn("H=1420", out)
        self.assertIn("формы n=2..12", out)
        self.assertIn("без анкеров", out)
        self.assertIn("lambda_грунт=2.04", out)
        self.assertIn("непрерывная опора верха w=0", out)
        self.assertIn("верхнее кольцо жёсткости 50x6 мм", out)
        self.assertIn("lambda_грунт=10.01", out)
        self.assertIn("вода 1 м (треуг.) SF=6.62", out)
        self.assertIn("вода 9.81 кПа (равн.) SF=4.18", out)
        self.assertIn("alpha=0.65", out)
        self.assertNotIn("защемлён (оценка сверху)", out)
        self.assertIn("16 шт", out)
        self.assertIn("АНКЕРЫ М12 (8 верх + 8 низ = 16 шт.)", out)
        self.assertIn("отв. D14", out)
        self.assertIn("3 слоя по 2 мм", out)
        self.assertIn("75.0 кг", out)
        self.assertNotIn("одна лента 30x3", out)
        self.assertNotIn("N=138.2", out)
        self.assertNotIn("-1.535", out)

    def test_ritz_monotonicity_free_le_continuous(self):
        try:
            import numpy  # noqa: F401
        except ImportError:
            self.skipTest("numpy не установлен")
        out = run_ok("check_discrete_anchors.py")
        for line in out.splitlines():
            m = re.match(r"n=\s*(\d+): свободный lambda=([\d.]+); непрерывная опора lambda=([\d.]+)", line)
            if m:
                self.assertLessEqual(float(m.group(2)), float(m.group(3)) + 1e-3,
                                     f"n={m.group(1)}: free > continuous")

    def test_base_ring_weld_edge_effect(self):
        out = run_ok("calc_base_ring_weld.py")
        self.assertIn("КРАЕВОЙ ЭФФЕКТ ЗАЩЕМЛЕНИЯ", out)
        self.assertIn("M0=6.85", out)
        self.assertIn("sig_изг стенки=10.28 МПа", out)


class SpecMaterialsTests(unittest.TestCase):
    def test_mass_155_2_layers_4_sheets_and_anchors(self):
        out = run_ok("calc_spec_materials.py")
        self.assertIn("люлька 80.2 кг", out)
        self.assertIn("шахта 75.0 кг", out)
        self.assertIn("155.2 кг", out)
        self.assertIn("пол D980: 2 слоя по 2 мм (4 мм)", out)
        self.assertIn("4 слоя (8 мм)", out)
        self.assertIn("6 слоёв (12 мм)", out)
        self.assertIn("16 шт: 3 слоя (6 мм)", out)
        self.assertIn("Анкер М12", out)
        self.assertIn("16 шт (8 верх + 8 низ)", out)
        self.assertIn("лент в шахте нет", out)
        self.assertIn("лент нет", out)
        self.assertIn("4 листа 1000x2000x2 мм", out)
        self.assertIn("125.76 кг", out)
        self.assertIn("22637 руб", out)
        self.assertIn("3.54 м2", out)
        self.assertNotIn("148.5", out)
        self.assertNotIn("лента 30x3", out)


class ZeroLateralAccelerationTests(unittest.TestCase):
    def test_zero_lateral_all_scripts_no_crash(self):
        env = os.environ.copy()
        env["A_HORIZONTAL"] = "0"
        lulka = run_ok("calc_lulka.py", env=env)
        susp = run_ok("calc_suspension_free.py", env=env)
        contact = run_ok("calc_guide_contact.py", env=env)
        self.assertIn("H=0 Н", lulka)
        self.assertIn("нулевая", lulka)
        self.assertIn("A_HORIZONTAL=0.00", susp)
        self.assertIn("0.000 град", contact)


class SignedLateralAccelerationTests(unittest.TestCase):
    def test_minus_one_symmetric_to_plus_one(self):
        outs = {}
        for sign in (-1, 0, 1):
            env = os.environ.copy()
            env["A_HORIZONTAL"] = str(sign)
            outs[sign] = {
                "lulka": run_ok("calc_lulka.py", env=env),
                "susp": run_ok("calc_suspension_free.py", env=env),
                "contact": run_ok("calc_guide_contact.py", env=env),
            }
        for sign in (-1, 1):
            lulka = outs[sign]["lulka"]
            self.assertIn("|P_верх|=244 Н", lulka)
            self.assertIn("k_eff=39.70 Н/мм", lulka)
            self.assertIn("прогиб от |P_верх| 6.14 мм", lulka)
            self.assertIn("упор 6.5 мм", lulka)
            self.assertIn("sig=107.1 МПа", lulka)
            self.assertIn("SF=2.89", lulka)
            self.assertIn("остаток зазора 3.9 мм", lulka)
            self.assertNotIn("отрицательный остаток зазора", lulka)
            self.assertIn("SF(tau_y=179)=23", lulka)
            self.assertIn("SF(tau_allow=119)=17", lulka)
            self.assertIn("оценка изгиба ~P/t^2=61.0 МПа", lulka)
            self.assertNotIn("боковая нагрузка нулевая", lulka)
            contact = outs[sign]["contact"]
            self.assertIn("нагружена сторона, противоположная знаку A_HORIZONTAL", contact)
            self.assertIn("верхний ярус: оценка силы по модулю 304.3 Н", contact)
            self.assertIn("p0=16.64 МПа", contact)
            self.assertIn("p0=7.76 МПа", contact)
            self.assertNotIn("силы -", contact)
            self.assertIn("равновесный угол=5.82 град", outs[sign]["susp"])
            self.assertIn("пик за импульс=11.64 град", outs[sign]["susp"])
            self.assertIn("|H|=250 Н", outs[sign]["susp"])
        self.assertIn("боковая добавка нулевая", outs[0]["lulka"])
        self.assertIn("0.000 град", outs[0]["contact"])
        self.assertIn("прогиб от |P_верх| 0.00 мм", outs[0]["lulka"])
        self.assertIn("привед. преднатяг 60.2 Н остаётся", outs[0]["lulka"])


class GeometryConsistencyTests(unittest.TestCase):
    def test_geometry_consistency_script_passes(self):
        out = run_ok("check_geometry_consistency.py")
        self.assertIn("Geometry consistency: PASS", out)
        self.assertIn("T_FLOOR", out)
        self.assertIn("Z_CG", out)
        self.assertIn("Z_PIVOT", out)


class AsymmetricLoadTests(unittest.TestCase):
    def test_transform_consistency_zero_lateral(self):
        out = run_freecad("calc_asymmetric_load.py", {"A_HORIZONTAL": "0"})
        self.assertNotIn("ошибка преобразования", out)
        self.assertRegex(out, r"(?m)^\s*0\.0,\s*0\.0,\s*0\.000,\s*490\.0,\s*10\.0\s*$")

    def test_transform_consistency_with_lateral(self):
        out = run_freecad("calc_asymmetric_load.py")
        self.assertNotIn("ошибка преобразования", out)
        self.assertRegex(out, r"(?m)^\s*0\.0,\s*0\.0,\s*5\.820,")


class AssemblyTests(unittest.TestCase):
    def test_assembly_guide_window_and_exit(self):
        with tempfile.TemporaryDirectory() as td:
            out = run_freecad("assembly_l250.py", {"A_HORIZONTAL": "1"}, out_dir=td)
        self.assertIn("тел люльки: 39", out)
        self.assertIn("тел шахты: 5", out)
        self.assertIn("OBJECTS=44", out)
        self.assertIn("зазор 6.9 мм", out)
        self.assertNotIn("отрицательный остаток зазора", out)
        self.assertIn("шахта: z=0..1420 (H=1420)", out)
        self.assertIn("дно z=1340", out)
        self.assertIn("495…1381", out)
        self.assertIn("окно 886", out)
        self.assertIn("3340", out)
        self.assertIn("верхние 340 мм остаются в шахте", out)
        self.assertNotIn("люлька полностью ниже шахты: идёт вдоль двух стен", out)
        self.assertIn("полностью в шахте (кромка z=1420)", out)
        self.assertNotIn("525…991", out)
        self.assertNotIn("окно 466", out)
        self.assertNotIn("2950", out)
        self.assertIn("2 из 4", out)


if __name__ == "__main__":
    unittest.main()
