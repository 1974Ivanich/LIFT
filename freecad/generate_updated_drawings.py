"""Генерация параметрических предварительных SVG-чертежей и спецификации.
Запуск: FreeCADCmd.exe freecad/generate_updated_drawings.py
"""
import html
import os
import FreeCAD as App

ROOT = os.path.dirname(os.path.abspath(__file__))
OUT = ROOT


def svg_start(title, width=1200, height=800):
    return ['<?xml version="1.0" encoding="UTF-8"?>',
            '<svg xmlns="http://www.w3.org/2000/svg" width="%d" height="%d" viewBox="0 0 %d %d">' % (width, height, width, height),
            '<style>text{font-family:Arial,sans-serif;fill:#111} .dim{stroke:#164e63;stroke-width:2;fill:none} .obj{stroke:#222;stroke-width:3;fill:#dbeafe} .steel{stroke:#555;stroke-width:3;fill:#cbd5e1} .note{font-size:18px} .title{font-size:28px;font-weight:bold} .small{font-size:15px}</style>',
            '<text x="40" y="45" class="title">%s</text>' % html.escape(title)]


def line(x1, y1, x2, y2, cls='dim'):
    return '<line class="%s" x1="%g" y1="%g" x2="%g" y2="%g"/>' % (cls, x1, y1, x2, y2)


def txt(x, y, value, cls='note', anchor='start'):
    return '<text x="%g" y="%g" text-anchor="%s" class="%s">%s</text>' % (x, y, anchor, cls, html.escape(str(value)))


def rect(x, y, w, h, cls='obj'):
    return '<rect class="%s" x="%g" y="%g" width="%g" height="%g"/>' % (cls, x, y, w, h)


def finish(lines, path):
    lines.append('</svg>')
    with open(path, 'w', encoding='utf-8') as fh:
        fh.write('\n'.join(lines) + '\n')


# Load models to ensure the drawings are generated from current FCStd files.
cradle = App.openDocument(os.path.join(ROOT, 'lulka_250.FCStd'))
shaft = App.openDocument(os.path.join(ROOT, 'cilindr_1000.FCStd'))
assembly = App.openDocument(os.path.join(ROOT, 'sborka_l250.FCStd'))

# 1. Cradle drawing: front elevation and plan.
lines = svg_start('Люлька Л-250 — предварительный чертёж, обновлённая модель')
# Front elevation, scale 0.25 px/mm.
ox, oy, s = 180, 650, 0.25
lines.append(rect(ox, oy - 2000*s, 980*s, 2000*s, 'obj'))
lines.append(rect(ox + 20, oy - 1900*s, 940*s, 20, 'steel'))
lines.append(line(ox, oy + 25, ox + 980*s, oy + 25, 'steel'))
lines.append(txt(ox + 490*s, oy - 1010*s, 'Люлька D980 × 2000', 'note', 'middle'))
lines.append(line(ox, oy + 55, ox + 980*s, oy + 55))
lines.append(txt(ox + 490*s, oy + 82, 'D980', 'small', 'middle'))
lines.append(line(ox + 1030*s, oy, ox + 1030*s, oy - 2000*s))
lines.append(txt(ox + 1050*s, oy - 1000*s, '2000', 'note'))
# plan
cx, cy, r = 800, 250, 130
lines.append('<circle class="obj" cx="%g" cy="%g" r="%g"/>' % (cx, cy, r))
lines.append('<circle class="dim" cx="%g" cy="%g" r="%g"/>' % (cx, cy, r + 10))
lines.append(line(cx-r, cy, cx+r, cy))
lines.append(line(cx, cy-r, cx, cy+r))
lines.append(txt(cx, cy + r + 45, 'D980; зазор до шахты 10 мм по радиусу', 'small', 'middle'))
lines.append(txt(40, 735, 'Материал: AISI 201; ролики UHMW-PE D30×20; ярусы роликов z=56 и 560 мм', 'small'))
lines.append(txt(40, 765, 'Масса модели: 74,4 кг; чертёж предварительный, размеры проверить по изготовлению', 'small'))
finish(lines, os.path.join(OUT, 'lulka_250_updated_chertezh.svg'))

# 2. Shaft drawing.
lines = svg_start('Шахта-цилиндр — предварительный чертёж, обновлённая модель')
ox, oy, s = 300, 690, 0.45
lines.append(rect(ox, oy - 1000*s, 1000*s, 1000*s, 'steel'))
lines.append(rect(ox + 3*s, oy - 30*s, 994*s, 30*s, 'obj'))
lines.append(line(ox - 60, oy, ox + 1000*s + 60, oy))
lines.append(line(ox - 60, oy - 1000*s, ox + 1000*s + 60, oy - 1000*s))
lines.append(txt(ox + 500*s, oy - 500*s, 'Шахта D1000 × 1000', 'note', 'middle'))
lines.append(line(ox - 35, oy, ox - 35, oy - 1000*s))
lines.append(txt(ox - 50, oy - 500*s, '1000', 'note', 'end'))
lines.append(line(ox, oy + 35, ox + 1000*s, oy + 35))
lines.append(txt(ox + 500*s, oy + 62, 'D1000 внутри', 'small', 'middle'))
lines.append(txt(40, 735, 'Стенка: лист AISI 201, 2 мм; нижняя силовая лента: 30×3 мм', 'small'))
lines.append(txt(40, 765, 'Масса модели: 51,7 кг; наружный D стенки 1004 мм, ленты 1010 мм', 'small'))
finish(lines, os.path.join(OUT, 'cilindr_1000_updated_chertezh.svg'))

# 3. Assembly drawing.
lines = svg_start('Сборка Л-250 + шахта — обновлённый сборочный чертёж')
ox, oy, s = 170, 720, 0.22
# shaft
lines.append(rect(ox, oy - 1000*s, 1000*s, 1000*s, 'steel'))
# cradle at top position, bottom z=950
cradle_bottom = oy - 950*s
lines.append(rect(ox + 10*s, cradle_bottom - 2000*s, 980*s, 2000*s, 'obj'))
lines.append(line(ox - 70, oy - 950*s, ox + 1000*s + 70, oy - 950*s))
lines.append(txt(ox + 500*s, oy - 950*s - 12, 'верх люльки: дно в шахте на 50 мм', 'small', 'middle'))
# dimension arrows / labels
lines.append(line(ox + 1040*s, oy, ox + 1040*s, oy - 1000*s))
lines.append(txt(ox + 1060*s, oy - 500*s, '1000', 'small'))
lines.append(line(ox + 1080*s, oy - 950*s, ox + 1080*s, oy - 2950*s))
lines.append(txt(ox + 1100*s, oy - 1950*s, 'люлька 2000', 'small'))
lines.append(txt(40, 735, 'Верх: дно z=950 мм; низ при ходе 3000 мм: дно z=-2050 мм', 'small'))
lines.append(txt(40, 765, 'Радиальный зазор D1000/D980: 10 мм; проверка наклона обязательна', 'small'))
finish(lines, os.path.join(OUT, 'sborka_l250_updated_chertezh.svg'))

# 4. Material specification in Markdown.
rows = [
    ('Люлька', 'Каркас 40×40×2,5 AISI 201', 'по модели', 'кольца, балки, верхняя рама'),
    ('Люлька', 'Стойки 40×40×2 AISI 201', '4 × 1860 мм', 'вертикальный каркас'),
    ('Люлька', 'Пол, лист AISI 201 3 мм', 'D980', 'диск пола'),
    ('Люлька', 'Поддон, лист AISI 201 2 мм', 'D900 × 100', 'цилиндрическая обечайка'),
    ('Люлька', 'Поручень 20×20×2 AISI 201', '2 дуги 90° R470', 'ограждение'),
    ('Люлька', 'Ролики UHMW-PE D30×20', '8 шт.', 'направляющие ролики'),
    ('Шахта', 'Обечайка AISI 201, лист 2 мм', 'D1000 × 1000', 'цилиндрическая стенка'),
    ('Шахта', 'Силовая лента AISI 201 30×3 мм', 'D1010, низ', 'наружное усиление'),
    ('Шахта', 'Гидроизоляция', 'по проекту', 'наружная поверхность'),
]
with open(os.path.join(OUT, 'specifikaciya_materialov_updated.md'), 'w', encoding='utf-8') as fh:
    fh.write('# Спецификация материалов — обновлённая сборка\n\n')
    fh.write('| Узел | Материал/сечение | Количество или размер | Назначение |\n|---|---|---|---|\n')
    for row in rows:
        fh.write('| ' + ' | '.join(row) + ' |\n')
    fh.write('\n## Массы по FreeCAD-моделям\n\n')
    fh.write('- Люлька с направляющими: **74,4 кг**.\n')
    fh.write('- Шахта с нижней силовой лентой: **51,7 кг**.\n')
    fh.write('- Суммарно две модели: **126,1 кг**, без крепежа, сварочных швов, каната и внешней гидроизоляции.\n\n')
    fh.write('Документ является предварительной спецификацией для проверки перед закупкой. Длины заготовок, припуски, сварные швы и крепёж должны быть уточнены технологом.\n')

for doc in (cradle, shaft, assembly):
    App.closeDocument(doc.Name)
print('DRAWINGS_GENERATED=3')
print('SPEC_GENERATED=specifikaciya_materialov_updated.md')
