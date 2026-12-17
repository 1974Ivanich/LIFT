"""Автоматическая проверка граничных условий LIFT.

Проверяет положительность и согласованность параметров цилиндра, люльки,
направляющих, подвеса и основных сечений силовой цепи. Скрипт не заменяет
расчёт сварки, FEM, устойчивости оболочки и сертификационную проверку.

Запуск:
    python freecad/check_boundary_conditions.py
    python freecad/check_boundary_conditions.py --shaft-diameter 1000 --shaft-height 1420
"""
import argparse
import math
import sys


def build_parser():
    p = argparse.ArgumentParser(description="Boundary checks for LIFT cylinder and cradle")
    p.add_argument("--shaft-diameter", type=float, default=1000.0)
    p.add_argument("--shaft-height", type=float, default=1420.0)
    p.add_argument("--shaft-thickness", type=float, default=2.0)
    p.add_argument("--cradle-diameter", type=float, default=980.0)
    p.add_argument("--cradle-height", type=float, default=2000.0)
    p.add_argument("--depth-top", type=float, default=80.0)
    p.add_argument("--travel", type=float, default=3000.0)
    p.add_argument("--guide-z1", type=float, default=56.0)
    p.add_argument("--guide-z2", type=float, default=560.0)
    p.add_argument("--roller-diameter", type=float, default=30.0)
    p.add_argument("--mass", type=float, default=250.0)
    p.add_argument("--speed-m-min", type=float, default=10.0)
    p.add_argument("--stop-time", type=float, default=0.3)
    p.add_argument("--safety-factor", type=float, default=1.3)
    p.add_argument("--lug-hole", type=float, default=26.0)
    p.add_argument("--lug-width", type=float, default=80.0)
    p.add_argument("--lug-thickness", type=float, default=12.0)
    p.add_argument("--weld-leg", type=float, default=4.0)
    return p


def main():
    a = build_parser().parse_args()
    errors = []
    warnings = []

    def positive(name, value):
        if value <= 0:
            errors.append(f"{name} должно быть > 0, получено {value:g}")

    def check(name, condition, message):
        if not condition:
            errors.append(f"{name}: {message}")

    for name, value in vars(a).items():
        positive(name, value)

    gap_d = (a.shaft_diameter - a.cradle_diameter) / 2.0
    roller_r = a.roller_diameter / 2.0
    guide_span = a.guide_z2 - a.guide_z1
    top_bottom = a.shaft_height - a.depth_top
    low_bottom = top_bottom - a.travel

    check("radial_gap", gap_d > 0,
          f"внутренний радиальный зазор должен быть положительным: {gap_d:g} мм")
    check("roller_bridge", roller_r >= gap_d,
          f"радиус ролика {roller_r:g} мм меньше радиального зазора {gap_d:g} мм")
    check("depth_top", 0 <= a.depth_top <= a.shaft_height,
          "верхнее дно должно находиться в диапазоне высоты шахты")
    check("guide_levels", 0 <= a.guide_z1 < a.guide_z2 <= a.cradle_height,
          "ярусы роликов должны находиться внутри высоты люльки и быть упорядочены")
    check("travel", a.travel > 0 and top_bottom + a.cradle_height > low_bottom,
          "ход должен давать физически допустимые верхнее и нижнее положения")
    check("lug_hole", a.lug_hole < a.lug_width and a.lug_hole < a.lug_thickness * 4.0,
          "диаметр отверстия должен оставлять материал вокруг отверстия")
    check("weld", a.weld_leg > 0 and a.weld_leg <= a.lug_thickness,
          "катет шва должен быть положительным и не превышать толщину ушка")

    # Полное нахождение центра обоих роликов в шахте: r <= h+z <= H-r.
    h_low = max(roller_r - a.guide_z1, roller_r - a.guide_z2)
    h_high = min(a.shaft_height - roller_r - a.guide_z1,
                 a.shaft_height - roller_r - a.guide_z2)
    check("guide_window", h_low <= h_high,
          f"нет пересечения окон направляющих: {h_low:g}...{h_high:g} мм")
    s_start = top_bottom - h_high
    s_end = top_bottom - h_low
    check("guide_window_in_travel", s_start >= 0 and s_end <= a.travel,
          f"окно {s_start:g}...{s_end:g} мм выходит за ход 0...{a.travel:g} мм")

    # Минимальные граничные проверки силовой цепи.
    speed = a.speed_m_min / 60.0
    vertical_accel = speed / a.stop_time
    rope_force = a.mass * (9.81 + vertical_accel)
    design_force = a.mass * 9.81 * a.safety_factor
    weld_area = 2.0 * a.lug_width * 0.7 * a.weld_leg
    if weld_area <= 0:
        errors.append("weld_area: эффективная площадь шва должна быть > 0")
    if design_force > 20000.0:
        warnings.append("расчётная сила превышает условную грузоподъёмность шакла 2,0 т")
    if a.shaft_thickness < 2.0:
        warnings.append("толщина стенки меньше 2 мм: требуется отдельная проверка устойчивости")
    if guide_span < 400.0:
        warnings.append("разнос ярусов роликов меньше 400 мм: растёт чувствительность к перекосу")
    if a.travel > a.shaft_height:
        warnings.append("ход больше высоты шахты: значительная часть пути проходит без шахтного ведения")

    print("=== ПРОВЕРКА ГРАНИЧНЫХ УСЛОВИЙ LIFT ===")
    print("геометрия: D шахты %.1f мм, H %.1f мм, D люльки %.1f мм, зазор %.1f мм" %
          (a.shaft_diameter, a.shaft_height, a.cradle_diameter, gap_d))
    print("положения дна: верх %.1f мм, низ %.1f мм" % (top_bottom, low_bottom))
    print("окно полного нахождения роликов: h=%.1f...%.1f мм; ход s=%.1f...%.1f мм; ширина %.1f мм" %
          (h_low, h_high, s_start, s_end, s_end - s_start))
    print("силовая цепь: P_d=%.0f Н; F_rope(stop=%.2f с)=%.0f Н; A_weld=%.0f мм2" %
          (design_force, a.stop_time, rope_force, weld_area))
    for item in warnings:
        print("WARN "+item)
    for item in errors:
        print("FAIL "+item)
    if errors:
        print("Boundary conditions: FAIL")
        return 1
    print("Boundary conditions: PASS")
    return 0


if __name__ == "__main__":
    sys.exit(main())
