"""Проверка влияния радиального смещения груза на наклон и зазоры.
Запуск: FreeCADCmd.exe freecad/calc_asymmetric_load.py
"""
import math
import os
import FreeCAD as App

ROOT = os.path.dirname(os.path.abspath(__file__))
M_TOTAL = 250.0
M_CRADLE = 74.4
M_RIG = 2.0
M_PAYLOAD = M_TOTAL - M_CRADLE - M_RIG
G = 9.81
# Горизонтальное (боковое) ускорение задаётся отдельно; вертикальная скорость
# подъёма 10 м/мин его не создаёт. Значение — параметрический нагрузочный случай.
A_HORIZONTAL = 1.0
Z_SUSP = 2000.0
Z_CG = 559.0
R_WALL = 500.0
Z_TOP_BOT = 950.0
H_SHAFT = 1000.0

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
    # Вектор от точки подвеса к ЦМ в системе люльки: (cg_x, 0, -(Z_SUSP-Z_CG)).
    phi = math.atan2(-(Z_SUSP - Z_CG), cg_x)
    psi = math.atan2(-G, A_HORIZONTAL)
    theta = psi - phi
    c, s = math.cos(theta), math.sin(theta)
    max_r = 0.0
    min_clear = float('inf')
    for x, y, z in points:
        dz = z - Z_SUSP
        x2 = x * c + dz * s
        z2 = (-x * s + dz * c) + Z_TOP_BOT
        r = math.hypot(x2, y)
        if 0.0 <= z2 <= H_SHAFT:
            max_r = max(max_r, r)
            min_clear = min(min_clear, R_WALL - r)
    result = (offset, cg_x, math.degrees(theta), max_r, min_clear)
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
