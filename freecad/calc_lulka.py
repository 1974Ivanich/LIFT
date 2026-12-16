# ОСНОВНОЙ РАСЧЁТ КРУГЛОЙ люльки Л-250: 250 кг — полная подвешенная масса.
# Люлька целиком из AISI 201 (12Х15Г9НД): E=197 000 МПа, Rp0,2=310 МПа, rho=7.86e-6 кг/мм3.
# Цены (ориентир рынка РФ, 2026): труба 201 — 235 руб/кг, лист 201 — 180 руб/кг.
# Круглый контур D980x2000 в шахте-цилиндре D1000x1000 (направляющая у пола): зазор 10 мм.
# Гнутые кольцевые рамы 40x40x2,5 (R=470), стойки 40x40x2 (H=1860), поручень — 2 дуги 90°
# 20x20x2 (z=1040), балки 40x40x2,5, пол 3 мм (диск D980), поддон 2 мм,
# цепи Ø6 в проёмах поручня, 8 роликов D30x20 UHMW-PE с рычагами и пружинами 20 Н/мм.
# Запуск: freecadcmd.exe freecad/calc_lulka.py
import math

E = 197000.0
Rp = 310.0
rho201 = 7.86e-6
rho_uhmw = 0.95e-6
P_TUBE = 235.0
P_SHEET = 180.0
g = 9.81
KD = 1.3
V = 10.0 / 60.0          # 10 м/мин — скорость ВЕРТИКАЛЬНОГО подъёма (тали PA-1000)
# Горизонтальное ускорение задаётся ОТДЕЛЬНО: вертикальный подъём/спуск с ускорением
# V/t его не создаёт. Значение ниже — параметрический нагрузочный случай, не вывод из V.
A_HORIZONTAL = 1.0       # м/с2, боковое ускорение (толчок, перемещение тали, ветер и т.п.)
M_TOTAL = 250.0          # полная подвешенная масса, кг
M_RIG = 2.0              # оснастка (шакл), кг

# --- Шахта ---
D_SHAFT = 1000.0         # внутренний диаметр цилиндра (направляющая у пола)

# --- Люлька ---
R = 490.0                # наружный радиус люльки (D980)
R_RING = 470.0           # средняя линия колец
FT = 40.0
S_FRAME = 2.5            # стенка рам и балок 40x40x2,5
S_POST = 2.0             # стенка стоек 40x40x2
T_FLOOR = 3.0            # пол 3 мм
H_CRADLE = 2000.0        # высота люльки
Z_TOP = 1900.0           # низ кольцевой рамы верха
H_POST = 1860.0          # стойки z = 40..1900
Z_RAIL = 1040.0          # поручень 1040..1060
Z_LUG = 1940.0           # ушко 1940..2000
GUIDE_Z = (56.0, 560.0)  # ярусы роликов (разнос 504): нижний край ролика над кольцом z=40
K_SPR = 20.0             # жёсткость пружины ролика, Н/мм
PRELOAD = 80.0           # натяг пружины, Н
ARM_X = math.sqrt(R**2 - (FT / 2.0)**2)

print("=== ЗАЗОР ЛЮЛЬКИ D980 В ШАХТЕ D1000 ===")
print("зазор по радиусу: (1000 - 980)/2 = %.1f мм" % ((D_SHAFT - 2.0 * R) / 2.0))
print("ролики D30 выступают за контур на 10 мм и касаются стенки D1000")
print("высота люльки %g мм; шахта H=1000 мм: оба яруса роликов полностью в шахте при опускании 525…991 мм (окно 466 мм)" % H_CRADLE)
print("верхнее положение: дно люльки в шахте на 50 мм; ход 3000 мм; ниже шахты 2050 мм вдоль двух стен")


def tube_props(b, s):
    inner = b - 2.0 * s
    A = b * b - inner * inner
    I = (b**4 - inner**4) / 12.0
    return A, I, I / (b / 2.0)


A_fr, I_fr, W_fr = tube_props(40.0, S_FRAME)
A_post, I_post, W_post = tube_props(40.0, S_POST)
A202 = 20.0**2 - 16.0**2
L_RING = 2.0 * math.pi * R_RING

# --- Масса конструкции (совпадает с моделью lulka_250.FCStd) ---
m_ring_bot = L_RING * A_fr * rho201
m_ring_top = m_ring_bot
m_beams_bot = (2.0 * ARM_X + 2.0 * (ARM_X - FT / 2.0)) * A_fr * rho201
m_beams_top = m_beams_bot
m_floor = math.pi * R**2 * T_FLOOR * rho201
m_toe = math.pi * (450.0**2 - 448.0**2) * 100.0 * rho201
m_posts = 4.0 * H_POST * A_post * rho201
m_rail = 0.5 * L_RING * A202 * rho201     # поручень: две дуги 90° (половина кольца)
m_lug = (80.0 * 60.0 - math.pi * 13.0**2) * 12.0 * rho201
m_rollers = 8.0 * math.pi * 15.0**2 * 20.0 * rho_uhmw
m_unit = 0.39            # один узел ролика (кронштейны, рычаг, щёки, оси, пружина) по модели
m_units = 8.0 * m_unit
m_eyes = 4.0 * (24.0 * 8.0 * 20.0 - math.pi * 4.0**2 * 8.0) * rho201
# длина цепи Ø6 в проёме (провис 90 мм), как в модели
_ch = math.hypot(470.0, 470.0)
_L = 0.0
_prev = (470.0, 0.0)
for i in range(1, 13):
    t = i / 12.0
    _cur = (470.0 - _ch * t * 0.7071, 470.0 * t)
    _L += math.hypot(_cur[0] - _prev[0], _cur[1] - _prev[1])
    _prev = _cur
m_chains = 2.0 * _L * math.pi * 3.0**2 * rho201
m_guard = m_eyes + m_chains

m_tubes = m_ring_bot + m_ring_top + m_beams_bot + m_beams_top + m_posts + m_rail + m_lug
m_sheets = m_floor + m_toe
m_guides = m_rollers + m_units
m_cradle = m_tubes + m_sheets + m_guides + m_guard
m_payload = M_TOTAL - m_cradle - M_RIG

# центр масс люльки по высоте (приближённо, по деталям)
items = [
    (m_ring_bot, 20.0), (m_ring_top, Z_TOP + 20.0),
    (m_beams_bot, 20.0), (m_beams_top, Z_TOP + 20.0),
    (m_floor, 41.5), (m_toe, 93.0),
    (m_posts, 40.0 + H_POST / 2.0),
    (m_rail, Z_RAIL + 10.0), (m_lug, Z_LUG + 30.0),
    (m_guard, 1030.0),
    (m_rollers / 2.0, GUIDE_Z[0]), (m_rollers / 2.0, GUIDE_Z[1]),
    (m_units / 2.0, GUIDE_Z[0]), (m_units / 2.0, GUIDE_Z[1]),
]
z_cr = sum(m * z for m, z in items) / sum(m for m, _ in items)

print("\n=== МАССА И СТОИМОСТЬ (ЛЮЛЬКА ЦЕЛИКОМ AISI 201) ===")
print("пол 3 мм (диск D980): %.1f кг; поддон 2 мм: %.1f кг" % (m_floor, m_toe))
print("кольца 40x40x2,5: %.1f кг; балки 40x40x2,5: %.1f кг; стойки 40x40x2: %.1f кг; "
      "поручень: %.1f кг; ушко: %.1f кг" %
      (m_ring_bot + m_ring_top, m_beams_bot + m_beams_top, m_posts, m_rail, m_lug))
print("ограждение проёмов: цепи %.2f кг + ушки %.2f кг = %.2f кг" % (m_chains, m_eyes, m_guard))
print("люлька без направляющих и цепей: %.1f кг (трубы %.1f + листы %.1f)" %
      (m_tubes + m_sheets, m_tubes, m_sheets))
print("направляющие: ролики %.2f кг + 8 узлов по %.2f кг = %.2f кг" %
      (m_rollers, m_unit, m_guides))
print("люлька с направляющими и цепями: %.1f кг; ЦМ люльки z=%.0f мм" % (m_cradle, z_cr))
print("полная масса: %.1f кг = люлька %.1f + оснастка %.1f + полезный груз %.1f кг" %
      (M_TOTAL, m_cradle, M_RIG, m_payload))
cost_tubes = m_tubes * P_TUBE
cost_sheets = m_sheets * P_SHEET
cost_guides = (m_guides + m_guard) * P_TUBE
print("COST: трубы 201 %.0f руб + лист 201 %.0f руб + направляющие/цепи %.0f руб = %.0f руб" %
      (cost_tubes, cost_sheets, cost_guides, cost_tubes + cost_sheets + cost_guides))

# --- Прочность ---
P_d = M_TOTAL * g * KD
P_pay_d = m_payload * g * KD
print("\n=== ПРОЧНОСТЬ (AISI 201: Rp0,2=310 МПа, E=197 ГПа, kд=%.1f) ===" % KD)
print("P расчётная = %.0f Н; P груза расчётная = %.0f Н" % (P_d, P_pay_d))

L_span = 2.0 * ARM_X
for nm, W, I in [("балка подъёма 40x40x2,5", W_fr, I_fr),
                 ("балка пола 40x40x2,5", W_fr, I_fr)]:
    M = (P_d / 2.0) * L_span / 4.0
    sig = M / W
    f = (P_d / 2.0) * L_span**3 / (48.0 * E * I)
    print("%-26s L=%.0f sig=%5.1f МПа SF=%.2f f=%.2f мм" % (nm, L_span, sig, Rp / sig, f))

H_lat = M_TOTAL * g * 100.0 / H_POST
sig_post = (P_d / 4.0) / A_post + H_lat * H_POST / W_post
P_cr_post = math.pi**2 * E * I_post / H_POST**2
print("стойка 40x40x2 (H=%.0f, e=100 мм): sig=%.1f МПа SF=%.2f (H=%.0f Н)" %
      (H_POST, sig_post, Rp / sig_post, H_lat))
print("стойка на устойчивость (Эйлер): P_кр=%.1f кН; SF=%.1f (сжатие %.2f кН на стойку)" %
      (P_cr_post / 1000.0, P_cr_post / (P_d / 4.0), P_d / 4.0 / 1000.0))

sig_ring = ((P_d / 4.0) * R_RING / 3.0) / W_fr
print("кольцевая рама 40x40x2,5 (оценка): sig=%.1f МПа SF=%.2f" % (sig_ring, Rp / sig_ring))

b_panel = 245.0
Wp = T_FLOOR**2 / 6.0
q_floor = P_pay_d / (math.pi * R**2)
Mp = q_floor * b_panel**2 / 8.0
sig_p = Mp / Wp
print("пол 3 мм (AISI 201): панель %.0f мм при q=%.4f МПа, sig=%.1f МПа SF=%.2f" %
      (b_panel, q_floor, sig_p, Rp / sig_p))
sig_beam = (P_d / 2.0) * L_span / 4.0 / W_fr
sf_min = min(Rp / sig_beam, Rp / sig_post, Rp / sig_p)
print("MIN SF = %.2f" % sf_min)

# --- Ушко подъёма: плита 12x80x60, отв. Ø26 ---
print("\n=== УШКО ПОДЪЁМА (плита 12x80x60, отв. D26) ===")
d_hole, t_lug, b_lug, h_lug = 26.0, 12.0, 80.0, 60.0
sig_brg = P_d / (d_hole * t_lug)
print("смятие в отверстии: F=%d Н, A=%.0f мм2; sig=%.1f МПа; SF=%.0f" %
      (P_d, d_hole * t_lug, sig_brg, Rp / sig_brg))
lig_top = h_lug - 30.0 - d_hole / 2.0        # от центра отв. до верхней кромки минус радиус
A_tear = 2.0 * lig_top * t_lug
sig_tear = P_d / A_tear
print("срез (отрыв) к верхней кромке: 2 плоскости %.0f мм2; sig=%.1f МПа; SF=%.0f" %
      (A_tear, sig_tear, Rp / sig_tear))
lig_side = b_lug / 2.0 - d_hole / 2.0
A_side = 2.0 * lig_side * t_lug
print("срез к боковым кромкам: 2 плоскости %.0f мм2; sig=%.1f МПа; SF=%.0f" %
      (A_side, P_d / A_side, Rp / (P_d / A_side)))
A_weld = 2.0 * b_lug * (0.7 * 4.0)           # 2 шва по 80 мм, катет 4 мм
print("шов ушка к балкам (2 шва по 80, катет 4): A=%.0f мм2; sig=%.1f МПа; SF=%.0f" %
      (A_weld, P_d / A_weld, Rp / (P_d / A_weld)))
print("шакл 2,0 т: SF=%.1f (P расч. %.1f кН)" % (20000.0 / P_d, P_d / 1000.0))

# --- Старт/останов: наклон только от отдельно заданного бокового ускорения ---
print("\n=== НАКЛОН ОТ ЗАДАННОГО ГОРИЗОНТАЛЬНОГО УСКОРЕНИЯ (ИДЕАЛИЗИРОВАННАЯ РАВНОВЕСНАЯ ОЦЕНКА) ===")
z_pay = 43.0 + 450.0     # ЦМ груза: 450 мм над полом (стоящий человек)
z_cg = (m_cradle * z_cr + m_payload * z_pay + M_RIG * H_CRADLE) / M_TOTAL
l = (H_CRADLE - z_cg) / 1000.0
w = math.sqrt(g / l)
T = 2.0 * math.pi / w
print("ЦМ груза z=%.0f мм; ЦМ системы z=%.0f мм; маятник l=%.2f м; период T=%.2f с" %
      (z_pay, z_cg, l, T))
print("A_HORIZONTAL=%.2f м/с2 задано отдельно; вертикальная скорость подъёма %.3f м/с бокового ускорения не задаёт" %
      (A_HORIZONTAL, V))
th_eq = math.atan2(A_HORIZONTAL, g)
print("равновесный угол от бокового ускорения: %.2f град; смещение низа люльки %.0f мм" %
      (math.degrees(th_eq), H_CRADLE * math.tan(th_eq)))
for tau in (0.3, 0.5, 1.0):
    th_max = 2.0 * (A_HORIZONTAL / g) * abs(math.sin(w * tau / 2.0))
    print("импульс бокового ускорения %.1f с: остаточное качание (идеализ. оценка) %.2f град / %.0f мм" %
          (tau, math.degrees(th_max), H_CRADLE * math.sin(th_max)))
print("это равновесные оценки; пики при ударе, люфте и торможении должны считаться отдельно")

# --- Направляющие ---
print("\n=== ПОЛОЖЕНИЯ, ХОД 3000 мм И НАПРАВЛЯЮЩИЕ СТЕНКИ D1000 ===")
H_SHAFT = 1000.0
DEPTH_TOP = 50.0       # верхнее положение: дно люльки в шахте на 50 мм
TRAVEL = 3000.0
Z_TOP_BOT = H_SHAFT - DEPTH_TOP          # дно люльки в верхнем положении
Z_LOW_BOT = Z_TOP_BOT - TRAVEL           # дно в нижнем положении (−2050)
print("верхнее положение: дно z=%.0f (в шахте 50 мм), верх z=%.0f; шахта z=0..%.0f" %
      (Z_TOP_BOT, Z_TOP_BOT + H_CRADLE, H_SHAFT))
print("ход тали %.0f мм: нижнее положение — дно z=%.0f, верх z=%.0f" %
      (TRAVEL, Z_LOW_BOT, Z_LOW_BOT + H_CRADLE))
print("ниже шахты в нижнем положении: %.0f мм люльки вдоль двух примыкающих стен" %
      (-Z_LOW_BOT))
z1, z2 = GUIDE_Z              # местные z ярусов от дна люльки
S_g = z2 - z1
R_ROLL = 15.0                 # радиус ролика D30, мм
print("ярусы роликов от дна: z=%g и %g (разнос %.0f мм)" % (z1, z2, S_g))
print("в верхнем положении ярусы на абс. z=%.0f и %.0f — выше шахты (на крюке)" %
      (Z_TOP_BOT + z1, Z_TOP_BOT + z2))
# Полное нахождение ролика в шахте: R_ROLL <= h_абс + z <= H_SHAFT - R_ROLL,
# где h_абс = Z_TOP_BOT - s — высота дна люльки при опускании на s.
s_lo1 = Z_TOP_BOT + z1 - (H_SHAFT - R_ROLL)             # вход нижнего яруса (полностью)
s_lo2 = Z_TOP_BOT + z1 - R_ROLL                         # выход нижнего яруса
s_hi1 = Z_TOP_BOT + z2 - (H_SHAFT - R_ROLL)             # вход верхнего яруса (полностью)
s_hi2 = Z_TOP_BOT + z2 - R_ROLL                         # выход верхнего яруса
print("нижний ярус полностью в шахте при опускании %.0f…%.0f мм; верхний — %.0f…%.0f мм" %
      (s_lo1, s_lo2, s_hi1, s_hi2))
print("оба яруса полностью в шахте: опускание %.0f…%.0f мм (окно %.0f мм)" %
      (s_hi1, s_lo2, s_lo2 - s_hi1))
print("после опускания %.0f мм люлька полностью ниже шахты (верх на z=%.0f)" %
      (Z_TOP_BOT + H_CRADLE - H_SHAFT, Z_LOW_BOT + H_CRADLE))
a_d = A_HORIZONTAL
H_in = M_TOTAL * a_d
# при обоих ярусах в шахте боковая инерционная сила от A_HORIZONTAL делится по ярусам
# статикой относительно ЦМ; реакция подвеса, односторонний контакт и жёсткость не учтены.
P_up = H_in * (z_cg - z1) / S_g
P_dn = H_in - P_up
print("боковая инерционная сила при A_HORIZONTAL=%.2f м/с2: H=%.0f Н (ЦМ z=%.0f мм в мест. координатах)" %
      (A_HORIZONTAL, H_in, z_cg))
print("оценка распределения при обоих ярусах в шахте (разнос %.0f мм): P_верх=%.0f Н, P_низ=%.0f Н — не подтверждено" %
      (S_g, P_up, P_dn))
print("ролики: 8 шт. (4 на ярус), D30x20 UHMW-PE, рычаг 150 мм (8x16), пружина %.0f Н/мм, натяг %.0f Н" %
      (K_SPR, PRELOAD))
print("центр ролика на R484,9, край на R500 (стенка D1000); контур люльки D980, зазор 10 мм")
print("пружина: прогиб от P_верх %.2f мм (плюс натяг %.0f Н); остаток зазора %.1f мм" %
      (P_up / K_SPR, PRELOAD, 10.0 - P_up / K_SPR))
print("вне окна 525…991 мм и при нижнем положении шахта не направляет: люлька на крюке")
print("или ниже шахты вдоль двух стен; скорость подъёма 10 м/мин")
# в верхнем положении дно в шахте на 50 мм; наклон ограничен кромкой шахты
th_rim = math.asin(10.0 / (H_CRADLE - DEPTH_TOP))  # радиальный зазор 10 мм на плече 1950 мм
print("верхнее положение (дно в шахте 50 мм, кромка z=1000): предельный наклон %.2f град" %
      math.degrees(th_rim))
print("допустимое боковое ускорение без касания кромки (равновесная оценка): a <= g*th = %.2f м/с2" %
      (g * th_rim))
# рычаг 20x8: изгиб от P_верх на плече 150 мм
L_arm = 150.0
sig_arm = P_up * L_arm / (8.0 * 16.0**2 / 6.0)
print("рычаг 8x16 (плечо %.0f мм): sig=%.1f МПа; SF=%.2f" % (L_arm, sig_arm, Rp / sig_arm))
# местная прочность стенки шахты 2 мм под роликом:
# нагрузка растекается по кольцу на дугу ~ 2*sqrt(R*t) = 63 мм
b_eff = 2.0 * math.sqrt(500.0 * 2.0)
sig_wall = P_up / (b_eff * 2.0)
print("местно в стенке 2 мм под роликом: дуга %.0f мм, sig=%.1f МПа; SF=%.0f (нужен FEM для точного)" %
      (b_eff, sig_wall, Rp / sig_wall))
print("трение качения: ~%.0f Н на 8 роликах" % (8.0 * 0.015 * PRELOAD))
