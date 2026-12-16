"""Предварительная оценка контакта ролика со стенкой шахты.

Связывает угол 5,51 град с отдельным боковым ускорением 1,0 м/с2.
Расчёт Герца для цилиндрического ролика UHMW-PE против стальной стенки
является оценкой контактного давления и требует подтверждения FEM/паспортом.
"""
import math

M = 250.0
G = 9.81
A_VERTICAL = 10.0 / 60.0 / 0.3
A_HORIZONTAL = 1.0
Z_CG = 559.0
Z1, Z2 = 56.0, 560.0
R_ROLL = 15.0e-3             # м для формулы Герца
ROLLER_WIDTH = 20.0e-3       # м для формулы Герца
PRELOAD = 80.0

# Параметры материалов для оценки. Стенка AISI 201, ролик UHMW-PE.
E_WALL = 197000.0e6
NU_WALL = 0.30
E_ROLLER = 700.0e6
NU_ROLLER = 0.46

# Геометрический угол при совместном вертикальном и горизонтальном ускорении.
ANGLE = math.atan2(A_HORIZONTAL, G + A_VERTICAL)

# Боковая сила распределяется по паре ярусов через момент относительно ЦМ.
F_HORIZONTAL = M * A_HORIZONTAL
S_GUIDES = Z2 - Z1
P_UP = F_HORIZONTAL * (Z_CG - Z1) / S_GUIDES
P_DOWN = F_HORIZONTAL - P_UP

# Расчёт Герца для линии контакта цилиндра с плоскостью.
E_REDUCED = 1.0 / ((1.0 - NU_WALL**2) / E_WALL +
                   (1.0 - NU_ROLLER**2) / E_ROLLER)

def hertz_line(force):
    """Вернуть полуось контакта и пиковое давление, force в Н."""
    force = max(0.0, force)
    if force == 0.0:
        return 0.0, 0.0
    half_width = math.sqrt(4.0 * force * R_ROLL /
                           (math.pi * ROLLER_WIDTH * E_REDUCED))
    p0 = 2.0 * force / (math.pi * half_width * ROLLER_WIDTH)
    return half_width, p0

print("=== КОНТАКТ РОЛИКА И СТЕНКИ: A_HORIZONTAL=1,0 м/с2 ===")
print("угол наклона: %.3f град; горизонтальная сила: %.1f Н" %
      (math.degrees(ANGLE), F_HORIZONTAL))
print("распределение по ярусам: верхний %.1f Н; нижний %.1f Н" %
      (P_UP, P_DOWN))
print("E' = %.1f МПа; ширина ролика %.1f мм; натяг %.1f Н" %
      (E_REDUCED / 1e6, ROLLER_WIDTH, PRELOAD))
for name, load in (("верхний ярус", P_UP), ("нижний ярус", P_DOWN)):
    half_width, p0 = hertz_line(load + PRELOAD)
    print("%s: расчётная сила %.1f Н; полуход контакта %.3f мм; p0=%.2f МПа" %
          (name, load + PRELOAD, half_width * 1000.0, p0 / 1e6))
print("Контактная оценка не включает удар, перекос, краевой контакт, износ и локальную потерю устойчивости стенки.")
