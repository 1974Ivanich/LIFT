"""Автоматические проверки расчётных скриптов LIFT.

Запуск:
    python -m unittest discover -s tests -v

Тесты проверяют воспроизводимость чисел и согласованность моделей, а не
безопасность конструкции: расчётные оценки остаются предварительными.
"""
import pathlib
import re
import subprocess
import sys
import unittest

ROOT = pathlib.Path(__file__).resolve().parents[1]
FREECAD = ROOT / "freecad"


def run_script(name, *args):
    proc = subprocess.run(
        [sys.executable, str(FREECAD / name), *args],
        cwd=str(ROOT), capture_output=True, text=True, encoding="utf-8", timeout=120,
    )
    return proc


def run_ok(name, *args):
    proc = run_script(name, *args)
    if proc.returncode != 0:
        raise AssertionError(f"{name} failed rc={proc.returncode}\n{proc.stdout}\n{proc.stderr}")
    return proc.stdout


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
        self.assertIn("525.0...991.0", out)
        self.assertIn("ширина 466.0", out)
        self.assertIn("P_d=3188", out)

    def test_guide_window_consistent_across_scripts(self):
        lulka = run_ok("calc_lulka.py")
        guides = run_ok("calc_guides_2000.py")
        for out in (lulka, guides):
            self.assertIn("525…991", out)
            self.assertIn("466", out)
        self.assertNotIn("510…1010", lulka)


class DynamicsConsistencyTests(unittest.TestCase):
    def test_vertical_speed_is_not_lateral_acceleration(self):
        lulka = run_ok("calc_lulka.py")
        guides = run_ok("calc_guides_2000.py")
        susp = run_ok("calc_suspension_free.py")
        for out in (lulka, guides, susp):
            self.assertIn("A_HORIZONTAL", out)
            self.assertNotIn("139 Н", out)
        self.assertNotIn("3.24 град", lulka)
        self.assertIn("H=250 Н", lulka)
        self.assertIn("H=250 Н", guides)
        self.assertIn("равновесный", lulka)
        self.assertIn("идеализ", susp)

    def test_guide_contact_reports_width_in_mm_and_caveat(self):
        out = run_ok("calc_guide_contact.py")
        self.assertIn("ширина ролика 20.0 мм", out)
        self.assertNotIn("ширина ролика 0.0 мм", out)
        self.assertIn("5.510", out)
        self.assertIn("НЕ ПОДТВЕРЖДЕНО", out)


class CylinderBandTests(unittest.TestCase):
    def test_band_force_and_compression_sign(self):
        try:
            import numpy  # noqa: F401
        except ImportError:
            self.skipTest("numpy не установлен")
        out = run_ok("calc_cylinder_ring.py")
        self.assertIn("N=138.2 Н", out)
        self.assertIn("сжатие", out)
        self.assertIn("-1.535", out)
        self.assertNotIn("N=69.1", out)
        self.assertNotIn("растяжение ленты", out)


if __name__ == "__main__":
    unittest.main()
