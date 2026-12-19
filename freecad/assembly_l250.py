# Сборка: люлька Л-250 (D980x2000) + шахта-цилиндр D1000x1420.
# Положения: шахта z=0..1420; верхнее положение люльки:
# дно на z=1340 (в шахте 80 мм, нижний ярус роликов внутри шахты), верх на z=3340.
# Ход тали 3000 мм: нижнее положение — дно z=-1660, верх z=340. Ниже шахты
# находятся 1660 мм люльки; верхние 340 мм остаются в пределах шахты.
# Запуск: freecadcmd.exe freecad/assembly_l250.py
import math
import os
import FreeCAD as App
import Part

OUT_DIR = os.environ.get("LIFT_OUT_DIR", os.path.dirname(os.path.abspath(__file__)))
SRC_DIR = os.path.dirname(os.path.abspath(__file__))
TOL = 0.005

H_SHAFT = 1420.0     # высота шахты
H_CRADLE = 2000.0    # высота люльки
DEPTH_TOP = 80.0     # верхнее положение: дно люльки в шахте на 80 мм
TRAVEL = 3000.0      # ход тали
Z_TOP_BOT = H_SHAFT - DEPTH_TOP   # 1340 — дно люльки в верхнем положении
Z_TOP_TOP = Z_TOP_BOT + H_CRADLE  # 3340
Z_LOW_BOT = Z_TOP_BOT - TRAVEL    # -1660
Z_LOW_TOP = Z_LOW_BOT + H_CRADLE  # 340
SHIFT = Z_TOP_BOT

doc_l = App.openDocument(os.path.join(SRC_DIR, "lulka_250.FCStd"))
doc_s = App.openDocument(os.path.join(SRC_DIR, "cilindr_1000.FCStd"))
shapes_l = [(o.Label, getattr(o, "Material", ""), o.Shape.copy()) for o in doc_l.Objects
            if o.TypeId == "Part::Feature" and len(o.Shape.Solids) > 0]
shapes_s = [(o.Label, getattr(o, "Material", ""), o.Shape.copy()) for o in doc_s.Objects
            if o.TypeId == "Part::Feature" and len(o.Shape.Solids) > 0]
App.closeDocument(doc_l.Name)
App.closeDocument(doc_s.Name)

doc = App.newDocument("Sborka_L250")
grp_l = doc.addObject("App::DocumentObjectGroup", "Lulka")
grp_l.Label = "Люлька Л-250 (D980x2000), верхнее положение"
grp_s = doc.addObject("App::DocumentObjectGroup", "Shakhta")
grp_s.Label = "Шахта-цилиндр (D1000x1420)"


def add_solid(grp, name, shape, material):
    obj = doc.addObject("Part::Feature", name)
    obj.Label = name
    obj.Shape = shape
    if material:
        obj.addProperty("App::PropertyString", "Material", "Data").Material = material
    grp.addObject(obj)
    return obj


cradle = []      # местные координаты люльки: z = 0..2000 (без сдвига)
rollers = []
for label, mat, shp in shapes_l:
    shp_asm = shp.copy()
    shp_asm.translate(App.Vector(0, 0, SHIFT))
    add_solid(grp_l, label, shp_asm, mat)
    if "Roller" in label:
        rollers.append(shp)
    else:
        cradle.append(shp)

shaft = []
for label, mat, shp in shapes_s:
    add_solid(grp_s, label, shp, mat)
    shaft.append(shp)

doc.recompute()

wall = [s for (lb, m, s) in shapes_s if lb == "Shell_Wall"][0]


def r_xy(p):
    return math.hypot(p.x, p.y)


def radii(shape):
    pts, _ = shape.tessellate(TOL)
    return [r_xy(p) for p in pts]


print("=== ГЕОМЕТРИЯ СБОРКИ ===", flush=True)
print("тел люльки: %d (в т.ч. роликов %d); тел шахты: %d" %
      (len(cradle) + len(rollers), len(rollers), len(shaft)))
print("шахта: z=0..%.0f (H=%.0f); верхнее положение люльки: дно z=%.0f, верх z=%.0f" %
      (H_SHAFT, H_SHAFT, Z_TOP_BOT, Z_TOP_TOP))
print("дно люльки в шахте на %.0f мм (дно z=%.0f..%.0f при стенке 0..%.0f)" %
      (DEPTH_TOP, Z_TOP_BOT, Z_TOP_BOT + 40.0, H_SHAFT))
print("ход тали %.0f мм: нижнее положение — дно z=%.0f, верх z=%.0f" %
      (TRAVEL, Z_LOW_BOT, Z_LOW_TOP))
print("ниже шахты (z<0) в нижнем положении: %.0f мм люльки вдоль двух стен" %
      (-Z_LOW_BOT))

# --- 1. Зазор по радиусу ---
print("\n=== 1. ЗАЗОР ПО РАДИУСУ ===", flush=True)
r_wall_in = min(radii(wall))
pts_contour = []
for c in cradle:
    pts_c, _ = c.tessellate(0.2)
    pts_contour.extend((p.x, p.y, p.z) for p in pts_c)
r_cradle = max(math.hypot(x, y) for x, y, z in pts_contour)
# после сдвига SHIFT местные z попадают в шахту (абс. z=0..H_SHAFT) при z_local=-SHIFT..H_SHAFT-SHIFT
pen = [(math.hypot(x, y), z) for x, y, z in pts_contour
       if -SHIFT <= z <= H_SHAFT - SHIFT and math.hypot(x, y) > r_wall_in]
print("внутренний радиус стенки шахты: %.2f мм (D%.1f)" % (r_wall_in, 2 * r_wall_in))
print("наружный радиус люльки (без роликов): %.2f мм (D%.1f)" % (r_cradle, 2 * r_cradle))
print("зазор по радиусу (R стены - R люльки): %.2f мм" % (r_wall_in - r_cradle))
print("точек люльки внутри стенки (абс. z=0..%.0f): %d; макс. внедрение %.2f мм" %
      (H_SHAFT, len(pen), max([r - r_wall_in for r, z in pen] or [0.0])))
print("дно люльки (мест. z=0..40) в шахте при верхнем положении: %.0f мм" % DEPTH_TOP)

# --- 2. Ролики ---
print("\n=== 2. РОЛИКИ И ШАХТА ПО ХОДУ ===", flush=True)
r_roll_max = 0.0
for r in rollers:
    pts_r, _ = r.tessellate(0.2)
    r_roll_max = max(r_roll_max, max(math.hypot(p.x, p.y) for p in pts_r))
print("макс. радиус роликов: %.2f мм (стенка R%.1f): зазор %.2f мм" %
      (r_roll_max, r_wall_in, r_wall_in - r_roll_max))
print("выход роликов за контур люльки: 10 мм (R500 - R490)")
R_ROLL = 15.0
print("полное нахождение ролика в шахте: 15 <= h_абс + z <= %.0f - 15 (радиус ролика 15 мм)" % H_SHAFT)
for zt in (56.0, 560.0):
    s_in = SHIFT + zt - (H_SHAFT - R_ROLL)
    s_out = SHIFT + zt - R_ROLL
    print("ярус (мест. z=%.0f): в верхнем положении абс. z=%.0f (край %.0f..%.0f); полностью в шахте при опускании %.0f…%.0f мм" %
          (zt, SHIFT + zt, SHIFT + zt - R_ROLL, SHIFT + zt + R_ROLL, s_in, s_out))
if SHIFT + 56.0 + R_ROLL <= H_SHAFT:
    print("в верхнем положении нижний ярус на абс. z=%.0f (край %.0f..%.0f): полностью в шахте (кромка z=%.0f)" %
          (SHIFT + 56.0, SHIFT + 56.0 - R_ROLL, SHIFT + 56.0 + R_ROLL, H_SHAFT))
else:
    print("в верхнем положении нижний ярус на абс. z=%.0f (край %.0f..%.0f): НЕ полностью в шахте (кромка z=%.0f)" %
          (SHIFT + 56.0, SHIFT + 56.0 - R_ROLL, SHIFT + 56.0 + R_ROLL, H_SHAFT))
print("оба яруса полностью в шахте одновременно: опускание %.0f…%.0f мм (окно %.0f мм)" %
      (SHIFT + 560.0 - (H_SHAFT - R_ROLL), SHIFT + 56.0 - R_ROLL,
       (SHIFT + 56.0 - R_ROLL) - (SHIFT + 560.0 - (H_SHAFT - R_ROLL))))
print("верх люльки проходит верхнюю кромку шахты z=%.0f при опускании %.0f мм; полностью выйдет из шахты (верх ниже z=0) только при опускании %.0f мм" %
      (H_SHAFT, Z_TOP_TOP - H_SHAFT, Z_TOP_TOP))
print("после выхода люлька идёт вниз вдоль двух стен: %.0f мм (~2 м)" % (-Z_LOW_BOT))

# --- 3. Раскачивание ---
print("\n=== 3. РАСКАЧИВАНИЕ (верхнее положение, дно в шахте на %.0f мм) ===" % DEPTH_TOP, flush=True)
g = 9.81
# Боковое ускорение задаётся ОТДЕЛЬНО: вертикальный подъём 10 м/мин его не создаёт.
A_HORIZONTAL = float(os.environ.get("A_HORIZONTAL", "1.0"))
th_eq = math.atan2(A_HORIZONTAL, g)
th_deg = math.degrees(th_eq)
z_pivot = 1970.0          # местный z центра отверстия ушка
pivot = App.Vector(0, 0, z_pivot)
axis_y = App.Vector(0, 1, 0)
print("боковое ускорение A_HORIZONTAL=%.2f м/с2 задано отдельно: равновесный угол наклона %.2f град (идеализированная оценка)" %
      (A_HORIZONTAL, th_deg))

pts_cradle = []
print("облако точек люльки для наклона...", flush=True)
for c in cradle:
    pts_c, _ = c.tessellate(0.2)
    pts_cradle.extend((p.x, p.y, p.z) for p in pts_c)
print("точек: %d" % len(pts_cradle), flush=True)


def tilt_rmax(theta_deg):
    """(макс. радиус всей люльки, макс. радиус в зоне шахты абс. z=0..1000)."""
    th = math.radians(theta_deg)
    cth, sth = math.cos(th), math.sin(th)
    rmax, r_in_wall = 0.0, 0.0
    for x, y, z in pts_cradle:
        dz = z - z_pivot
        x2 = x * cth + dz * sth
        z2 = (-x * sth + dz * cth + z_pivot) + SHIFT
        rr = math.hypot(x2, y)
        if rr > rmax:
            rmax = rr
        if 0.0 <= z2 <= H_SHAFT and rr > r_in_wall:
            r_in_wall = rr
    return rmax, r_in_wall


p_bot = pivot + App.Rotation(axis_y, th_deg).multVec(App.Vector(490.0, 0.0, 0.0) - pivot)
r_bottom = r_xy(p_bot)
dx_bottom = p_bot.x - 490.0
print("низ люльки (точка R490, мест. z=0) после наклона: R=%.1f мм, смещение X=%.1f мм" %
      (r_bottom, dx_bottom))

r_tilt, r_wall_zone = tilt_rmax(th_deg)
print("макс. радиус люльки при наклоне %.2f град: %.1f мм" % (th_deg, r_tilt))
print("зазор до стенки R500 в зоне шахты (абс. z=0..%.0f): %.1f мм (минус = задевание)" %
      (H_SHAFT, r_wall_in - r_wall_zone))

lo, hi = 0.0, 5.0
for _ in range(30):
    mid = (lo + hi) / 2.0
    if tilt_rmax(mid)[1] <= r_wall_in:
        lo = mid
    else:
        hi = mid
th_fit = lo
p2 = pivot + App.Rotation(axis_y, th_fit).multVec(App.Vector(490.0, 0.0, 0.0) - pivot)
print("предельный угол по контуру в шахте (без задевания): %.2f град; смещение низа %.1f мм" %
      (th_fit, abs(p2.x) - 490.0))

# направляющие: ярусы 56 и 560 (разнос 504), пружина k=20 Н/мм, натяг 80 Н, рычаг i=75/146.06
H_in = 250.0 * A_HORIZONTAL
LEVER_RATIO = 75.0 / 146.06
k_spring = 20.0 * LEVER_RATIO**2       # приведённая жёсткость на ролике (~5.27 Н/мм)
z_cg_loc = 548.0
z1_loc, z2_loc = 56.0, 560.0
P_up = H_in * (z_cg_loc - z1_loc) / (z2_loc - z1_loc)
P_dn = H_in - P_up
P_roll = abs(P_up) / 2.0     # нагружены 2 ролика из 4 на ярусе (оценка по модулю, не подтверждено)
deflect = P_roll / k_spring
print("ярусы 56 и 560 (разнос %.0f мм), k=%.0f Н/мм, натяг 80 Н: |H|=%.0f Н; |P_верх|=%.0f Н, |P_низ|=%.0f Н (оценка по модулю, нагружена сторона противоположна знаку A_HORIZONTAL)" %
      (z2_loc - z1_loc, k_spring, abs(H_in), abs(P_up), abs(P_dn)))
print("при обоих ярусах в шахте: оценка на ролик %.1f Н (2 из 4), прогиб %.2f мм; Rmax=%.1f мм; зазор %.1f мм (не подтверждено; вариант 2 ролика из 4, в calc_lulka.py вся |P_верх| на один рычаг — число нагруженных роликов не подтверждено)" %
      (P_roll, deflect, r_cradle + deflect, r_wall_in - r_cradle - deflect))
if r_wall_in - r_cradle - deflect < 0.0:
    print("ВНИМАНИЕ: упрощённая схема даёт отрицательный остаток зазора — схема несостоятельна, контакт не подтверждён")
P_top_roll = abs(H_in) / 2.0
print("в верхнем положении (один нижний ярус в шахте): оценка на ролик %.1f Н, прогиб %.2f мм, зазор %.1f мм (не подтверждено)" %
      (P_top_roll, P_top_roll / k_spring, r_wall_in - r_cradle - P_top_roll / k_spring))
print("в нижнем положении: %.0f мм люльки ниже шахты, верхние %.0f мм остаются в шахте; полноценное двухъярусное ведение отсутствует" %
      (-Z_LOW_BOT, Z_LOW_TOP))

fcstd = os.path.join(OUT_DIR, "sborka_l250.FCStd")
doc.saveAs(fcstd)
print("\nSAVED=" + fcstd)
print("OBJECTS=%d" % (len(cradle) + len(rollers) + len(shaft)))
