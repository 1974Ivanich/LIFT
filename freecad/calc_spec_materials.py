# Сводная спецификация материалов (люлька Л-250 круглая + шахта-цилиндр D1000x1420, без лент).
# Решение 17.12.2026: пол и детали 4/5/8/12 мм — из листа 2 мм слоями из обрезков.
# Закупка листа: 4 листа 1000x2000x2 мм (8,0 м2). Стенка 4,46 м2, обрезки 3,54 м2.
# Цены — ориентир рынка РФ, 2026: труба/профиль AISI 201 235 руб/кг, лист AISI 201 180 руб/кг.
# Запуск: python freecad/calc_spec_materials.py
import math

rho = 7.86e-6          # кг/мм3 (AISI 201)
P_TUBE = 235.0
P_SHEET = 180.0
rho_uhmw = 0.95e-6

H_SHAFT = 1420.0
R = 490.0
R_RING = 470.0
ARM_X = math.sqrt(R**2 - 20.0**2)

# --- профиль и трубы AISI 201 ---
L_ring = 2.0 * math.pi * R_RING                       # одно кольцо, развёртка
L_beam_x = 2.0 * ARM_X                                # балка X
L_beam_y = ARM_X - 20.0                               # балка Y (2 шт)
A_40_25 = 40.0**2 - 35.0**2
A_40_20 = 40.0**2 - 36.0**2
A_20_20 = 20.0**2 - 16.0**2
A_rod8 = math.pi * 4.0**2
A_rod10 = math.pi * 5.0**2

tubes = []
L1 = 2.0 * L_ring + 2.0 * (L_beam_x + 2.0 * L_beam_y)
tubes.append(("Труба кв. 40x40x2,5", "кольца 2 шт (развёртка %.2f м) + балки 4 шт (%.2f и %.2f м)" %
              (L_ring / 1000.0, L_beam_x / 1000.0, L_beam_y / 1000.0), L1, A_40_25))
L2 = 4.0 * 1860.0
tubes.append(("Труба кв. 40x40x2", "стойки 4 шт x 1,86 м", L2, A_40_20))
L3 = 0.5 * 2.0 * math.pi * R_RING
tubes.append(("Труба кв. 20x20x2", "поручень: 2 дуги 90° R470 по %.2f м" % (L3 / 2000.0), L3, A_20_20))
L4 = 8.0 * 36.0
tubes.append(("Круг D8 AISI 201", "оси роликов 8 шт x 0,036 м", L4, A_rod8))
L5 = 8.0 * 24.0
tubes.append(("Круг D10 AISI 201", "оси рычагов 8 шт x 0,024 м", L5, A_rod10))

# --- лист 2 мм: все детали. Однослойные и слоистые (площадь слоя x число слоёв) ---
A_toe = math.pi * 900.0 * 100.0
A_shaft = math.pi * 1000.0 * H_SHAFT
S2 = A_toe + A_shaft
S3 = math.pi * R**2
S8 = 16.0 * 28.0 * 44.0 + 8.0 * (150.07 + 8.0) * 16.0 + 4.0 * 24.0 * 20.0
S4 = 16.0 * 22.0 * 30.0
S12 = 80.0 * 60.0
S5 = 16.0 * (80.0 * 80.0 - math.pi * 7.0**2)
S_wall_only = A_shaft

# (название, примечание, площадь всех слоёв 2 мм, толщина 2 мм)
sheets = [
    ("Лист 2 мм", "поддон D900x100 + стенка шахты D1000x1420", S2, 2.0),
    ("2 мм, 2 слоя", "пол D980: 2 слоя по 2 мм (4 мм)", 2.0 * S3, 2.0),
    ("2 мм, 4 слоя", "кронштейны 16, рычаги 8, ушки цепей 4: 4 слоя (8 мм)", 4.0 * S8, 2.0),
    ("2 мм, 2 слоя", "щёки роликов 16 шт: 2 слоя (4 мм)", 2.0 * S4, 2.0),
    ("2 мм, 6 слоёв", "ушко подъёма 80x60, 1 шт: 6 слоёв (12 мм)", 6.0 * S12, 2.0),
    ("2 мм, 3 слоя", "анкерные площадки 80x80, 16 шт: 3 слоя (6 мм)", 3.0 * S5, 2.0),
]

# --- цепи, ролики, пружины ---
L_chain = 700.0
A_chain = math.pi * 3.0**2
m_rollers = 8.0 * math.pi * 15.0**2 * 20.0 * rho_uhmw
m_spring = 8.0 * math.pi * 1.25**2 * (math.pi * 12.5) * 10.0 * rho

print("=== СВОДНАЯ СПЕЦИФИКАЦИЯ МАТЕРИАЛОВ (цилиндр D1000x1420) ===")
print("\nПРОФИЛЬ И ТРУБЫ AISI 201:")
m_tube = 0.0
for nm, note, L, A in tubes:
    m = L * A * rho
    m_tube += m
    print("%-20s %5.2f м  %6.2f кг  %7.0f руб | %s" % (nm, L / 1000.0, m, m * P_TUBE, note))
print("итого профиль: %.2f кг, %.0f руб" % (m_tube, m_tube * P_TUBE))

print("\nЛИСТ AISI 201 (только 2 мм):")
m_sheet = 0.0
for nm, note, S, t in sheets:
    m = S * t * rho
    m_sheet += m
    print("%-14s %5.3f м2  %5.2f кг  %6.0f руб | %s" % (nm, S / 1e6, m, m * P_SHEET, note))
print("итого лист 2 мм: %.2f кг, %.0f руб" % (m_sheet, m_sheet * P_SHEET))

m_chain2 = 2.0 * L_chain * A_chain * rho
print("\nЦЕПИ AISI 201 (лент в шахте нет):")
print("Цепь D6 (2 шт x %.0f мм): %.2f м, %.2f кг, %.0f руб" %
      (L_chain, 2 * L_chain / 1000.0, m_chain2, m_chain2 * P_TUBE))

print("\nПОКУПНЫЕ ИЗДЕЛИЯ:")
print("Ролики UHMW-PE D30x20: 8 шт, %.2f кг" % m_rollers)
print("Пружины 20 Н/мм (проволока 1,25, 10 витков): 8 шт, ~%.2f кг" % m_spring)
print("Анкер М12 (распорный/химический, C20/25, глубина ~110 мм): 16 шт (8 верх + 8 низ)")
print("Шакл 2,0 т: 1 шт (оснастка)")

m_shaft_sheet = math.pi * 1002.0 * 2.0 * H_SHAFT * rho   # по модели: средний D1002
m_plates = S5 * 6.0 * rho                                # 3 слоя по 2 мм (6 мм)
m_floor_add = (2.0 * S3 * 2.0 - S3 * 3.0) * rho          # пол 2x2 мм вместо 3 мм
m_cradle_201 = 74.3 + m_floor_add                        # модель 74,3 + утолщение пола
m_shaft = m_shaft_sheet + m_plates
m_201 = m_cradle_201 + m_shaft
cost_cradle = (m_tube + m_chain2) * P_TUBE + (m_cradle_201 - m_tube - m_chain2) * P_SHEET
cost_shaft = m_shaft * P_SHEET

# --- закупка листа ---
SHEET_AREA = 1.0 * 2.0                                   # 1000x2000, м2
N_SHEETS = 4
m_sheet_one = SHEET_AREA * 1e6 * 2.0 * rho               # 31,44 кг
purchase_area = N_SHEETS * SHEET_AREA
purchase_mass = N_SHEETS * m_sheet_one
purchase_cost = purchase_mass * P_SHEET
offcut_area = purchase_area - S_wall_only / 1e6

print("\nИТОГО AISI 201: люлька %.1f кг + шахта %.1f кг = %.1f кг" %
      (m_cradle_201, m_shaft, m_201))
print("шахта: стенка %.2f + площадки 3x2 (%.2f) кг (лент нет)" %
      (m_shaft_sheet, m_plates))
print("стоимость металла: люлька %.0f руб + шахта %.0f руб = %.0f руб" %
      (cost_cradle, cost_shaft, cost_cradle + cost_shaft))
print("закупка листа: %d листа 1000x2000x2 мм = %.1f м2, %.2f кг, %.0f руб" %
      (N_SHEETS, purchase_area, purchase_mass, purchase_cost))
print("обрезки после стенки: %.2f м2 — пол и детали 4/5/8/12 мм слоями из 2 мм" % offcut_area)
print("работы по резке и сварке слоёв (~17 700 руб) в стоимость металла не входят")
