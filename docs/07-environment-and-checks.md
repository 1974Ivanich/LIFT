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

Расчёт свободно подвешенной люльки вне шахты:

```powershell
python freecad/calc_suspension_free.py
```

Чистые расчёты:

```powershell
python freecad/calc_lulka.py
python freecad/calc_guides_2000.py
python freecad/calc_materials.py
python freecad/calc_spec_materials.py
python freecad/calc_cylinder_ring.py
python freecad/calc_band_min.py
```

CAD-скрипты:

```powershell
FreeCADCmd.exe freecad/cilindr_1000.py
FreeCADCmd.exe freecad/lulka_250.py
FreeCADCmd.exe freecad/assembly_l250.py
FreeCADCmd.exe freecad/check_rail_arcs.py
```

## Что проверяет consistency-check

Проверяются высота шахты, высота люльки, ход, глубина верхнего положения,
радиус люльки и высоты обоих ярусов роликов. При расхождении скрипт завершает
работу с кодом 1.

## Ограничения расчёта свободного подвеса

`calc_suspension_free.py` — предварительная динамическая оценка для постоянного
горизонтального ускорения. Она не подтверждает безопасность конструкции и не
заменяет расчёт каната, крюка, ушка, сварных швов, ветровой нагрузки, рывка,
аварийного торможения и фактического распределения массы.
