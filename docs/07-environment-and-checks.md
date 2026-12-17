# Окружение и автоматические проверки

## Требования

Для чистых Python-расчётов требуется Python 3.12 или новее и пакет NumPy:

```powershell
python -m pip install -r requirements.txt
```

Для генерации и проверки файлов FreeCAD требуется установленный FreeCAD с
`FreeCADCmd.exe`, доступным в `PATH`. FreeCAD не является зависимостью pip для
этих скриптов.

## Проверки

Проверка согласованности общих геометрических параметров выполняется без
FreeCAD и NumPy:

```powershell
python freecad/check_geometry_consistency.py
```

Чистые расчёты (без FreeCAD):

```powershell
python freecad/calc_lulka.py
python freecad/calc_suspension_free.py
python freecad/calc_guide_contact.py
python freecad/calc_emergency_braking.py
python freecad/calc_spec_materials.py
python freecad/calc_cylinder_ring.py
python freecad/calc_checks.py
python freecad/check_boundary_conditions.py
```

CAD-скрипты:

```powershell
FreeCADCmd.exe freecad/cilindr_1000.py
FreeCADCmd.exe freecad/lulka_250.py
FreeCADCmd.exe freecad/assembly_l250.py
FreeCADCmd.exe freecad/check_model.py
FreeCADCmd.exe freecad/export_step.py
```

## Автоматические тесты

Запуск всех тестов (12 проверок):

```powershell
python -m unittest discover -s tests -v
```

Тесты в `tests/test_calculations.py` проверяют:

- аварийное торможение (0,3 с и 0,05 с);
- граничные условия и окно направляющих 495…1381 мм (886 мм);
- разделение вертикальной скорости и бокового ускорения;
- ширину ролика 20 мм и пометку «НЕ ПОДТВЕРЖДЕНО»;
- устойчивость шахты-цилиндра без лент: SF 10,22/5,87 с 8 анкерами, 1,94/1,11 без них, 16 площадок и анкеров М12, масса шахты 74,2 кг;
- нулевое и отрицательное боковое ускорение;
- преобразование координат смещённого груза;
- сборку: 39 тел люльки + 3 тела шахты = 42 тела, H=1420, дно z=1340, окно 886 мм;
- спецификацию: люлька 74,3 + шахта 74,2 = 148,5 кг, 16 анкеров М12, лент нет.

FreeCAD-скрипты (`calc_asymmetric_load.py`, `assembly_l250.py`) тесты запускают через
`FreeCADCmd`, если он найден, иначе пропускают (`skip`).

## Что проверяет consistency-check

Проверяются высота шахты (1420 мм), высота люльки, ход, глубина верхнего положения
(80 мм), радиус люльки и высоты обоих ярусов роликов. При расхождении скрипт завершает
работу с кодом 1.

Примечание: `calc_guides_2000.py` и `calc_band_min.py` относятся к прежней шахте
H=1000 мм с лентой и для текущей версии не используются.
`check_boundary_conditions.py` обновлён под H=1420 и глубину 80 мм.

## Ограничения расчёта свободного подвеса

`calc_suspension_free.py` — предварительная динамическая оценка для постоянного
горизонтального ускорения. Она не подтверждает безопасность конструкции и не
заменяет расчёт каната, крюка, ушка, сварных швов, ветровой нагрузки, рывка,
аварийного торможения и фактического распределения массы.
