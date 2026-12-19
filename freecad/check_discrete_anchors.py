"""Диагностика различия между 8 точечными анкерами и непрерывной опорой.

Скрипт использует те же Ritz-функции, что и calc_cylinder_ring.py, но не
утверждает, что точечные анкеры задают w=0 по всей окружности. Он показывает
свободную оболочку, идеализированный непрерывно опёртый верх и контрпример
гармоники sin(4*theta), равной нулю во всех восьми точках theta=i*45 deg.

Для окончательной модели нужны упругие точечные опоры с жёсткостью анкеров,
площадок, швов и основания, а также локальная оболочка между опорами.
"""
import math
import os
import sys

ROOT = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, ROOT)
from calc_cylinder_ring import critical_lambda, lam_best  # noqa: E402

HARMONICS = range(2, 13)
ANGLES = [math.radians(45.0 * i) for i in range(8)]

print("=== ДИАГНОСТИКА 8 ДИСКРЕТНЫХ АНКЕРОВ ===")
print("точки верхней окружности: theta=i*45 град, i=0..7")
for n in HARMONICS:
    free = critical_lambda(2.0, n, top_mode="free")
    continuous = critical_lambda(2.0, n, top_mode="simple")
    print("n=%2d: свободный lambda=%.3f; непрерывная опора lambda=%.3f" %
          (n, free, continuous))

n = 4
sin_values = [math.sin(n * theta) for theta in ANGLES]
cos_values = [math.cos(n * theta) for theta in ANGLES]
print("sin(4*theta) в 8 точках: " + ", ".join("%.0f" % v for v in sin_values))
print("cos(4*theta) в 8 точках: " + ", ".join("%.0f" % v for v in cos_values))
print("sum(sin(4*theta)^2)=%.1f; sum(cos(4*theta)^2)=%.1f" %
      (sum(v * v for v in sin_values), sum(v * v for v in cos_values)))
print("Контрпример: sin(4*theta) не получает радиальную реакцию от точечных анкеров.")
print("Вывод: lambda=10.01 (грунт) и SF=6.62/4.18 (вода) относятся к непрерывной опоре w=0, не к 8 точечным анкерам.")
