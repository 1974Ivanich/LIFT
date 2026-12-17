"""Проверка влияния радиального смещения груза на наклон и зазоры.
Запуск: FreeCADCmd.exe freecad/calc_asymmetric_load.py
"""
import math
import os
import FreeCAD as App

ROOT = os.path.dirname(os.path.abspath(__file__))
M_TOTAL = 250.0
M_CRADLE = 80.3
M_RIG = 2.0
M_PAYLOAD = M_TOTAL - M_CRADLE - M_RIG
G = 9.81
# Горизонтальное (боковое) ускорение задаётся отдельно; вертикальная скорость
# подъёма 10 м/мин его не создаёт. Значение — параметрический нагрузочный случай.
A_HORIZONTAL = float(os.environ.get("A_HORIZONTAL", "1.0"))
Z_SUSP = 2000.0
Z_CG = 559.0
R_WALL = 500.0
Z_TOP_BOT = 1340.0
H_SHAFT = 1420.0

model = App.openDocument(os.path.join(ROOT, 'lulka_250.FCStd'))
points = []
for obj in model.Objects:
    if obj.TypeId == 'Part::Feature' and 'Roller' not in obj.Label:
        pts, _ = obj.Shape.tessellate(0.8)
        points.extend((p.x, p.y, p.z) for p in pts)

print('=== СМЕЩЕНИЕ НЕСИММЕТРИЧНОГО ГРУЗА ===')
print('M_payload=%.1f кг; боковое ускорение A_HORIZONTAL=%.3f м/с2 (задано отдельно); зазор без наклона=10 мм' %
      (M_PAYLOAD, A_HORIZONTAL))
print('смещение задано радиально по оси X; оба знака показывают худшее направление')
print('offset_mm, cg_x_mm, angle_deg, max_R_in_shaft_mm, min_clearance_mm')

results = []
for offset in (-150.0, -100.0, -75.0, -50.0, -25.0, 0.0,
               25.0, 50.0, 75.0, 100.0, 150.0):
    cg_x = M_PAYLOAD * offset / M_TOTAL
    # Система люльки: начало в центре дна, z вверх, подвес на (0, Z_SUSP).
    # Вектор подвес -> ЦМ в местных координатах: (cg_x, -(Z_SUSP-Z_CG)).
    # Равновесие: этот вектор должен совпасть с направлением эффективной тяжести
    # (-A_HORIZONTAL, -G) в мировой системе. Поворот тела в плоскости x-z (CCW > 0):
    beta = math.atan2(cg_x, Z_SUSP - Z_CG)          # наклон линии подвес->ЦМ (вправо > 0)
    delta = math.atan2(A_HORIZONTAL, G)             # наклон от бокового ускорения
    alpha = -(beta + delta)                         # поворот тела: по часовой на (beta+delta)
    theta_deg = beta + delta
    c, s = math.cos(alpha), math.sin(alpha)
    # Контроль: ЦМ после поворота должен лежать на линии эффективной тяжести
    # (наклон от вертикали на delta в сторону, противоположную ускорению).
    l_cg = math.hypot(cg_x, Z_SUSP - Z_CG)
    dz_cg = Z_CG - Z_SUSP
    cg_x_after = cg_x * c - dz_cg * s
    expected_cg_x = -l_cg * math.sin(delta)
    if abs(cg_x_after - expected_cg_x) > 1e-6:
        raise SystemExit("ошибка преобразования: x_CG после поворота=%.6f, ожидалось %.6f" %
                         (cg_x_after, expected_cg_x))
    max_r = 0.0
    min_clear = float('inf')
    for x, y, z in points:
        dz = z - Z_SUSP
        x2 = x * c - dz * s
        z2 = Z_TOP_BOT + Z_SUSP + (x * s + dz * c)
        r = math.hypot(x2, y)
        if 0.0 <= z2 <= H_SHAFT:
            max_r = max(max_r, r)
            min_clear = min(min_clear, R_WALL - r)
    result = (offset, cg_x, math.degrees(theta_deg), max_r, min_clear)
    results.append(result)
    print('%9.1f, %9.1f, %9.3f, %20.1f, %18.1f' % result)

print('\nВывод:')
print('- радиальное смещение груза изменяет направление линии подвеса и увеличивает угол наклона;')
print('- отрицательный зазор означает пересечение люльки с оболочкой шахты;')
worst = min(results, key=lambda item: item[4])
print('- худший случай: смещение %.0f мм, угол %.3f град, минимальный зазор %.1f мм;' %
      (worst[0], worst[2], worst[4]))
print('- расчёт использует облако точек текущей CAD-модели и не учитывает упругость подвеса;')
print('- при любом отрицательном зазоре требуются ограничители/направляющие или снижение ускорения.')
App.closeDocument(model.Name)
