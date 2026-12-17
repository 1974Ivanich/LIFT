# Шахта-цилиндр D=1000, H=1420: стенка лист 2 мм AISI 201, без лент.
# Устойчивость обеспечивают 8 верхних анкеров (к перекрытию/балке) и 8 нижних
# (к полу) — площадки 80x80x5 через 45 град, анкеры М12; низ стенки приварен
# к полу швом 3 мм по периметру.
# Вся конструкция AISI 201 (снаружи гидроизоляция).
# Устойчивость стенки: Ritz по Доннеллу (мембрана + изгиб), низ защемлён,
# верх: свободен (без анкеров), опёрт (w=0, 8 анкеров) или защемлён (оценка).
# Почему 8 анкеров дают w=0 на верхней кромке: для любой окружной гармоники
# n=2..12 сумма cos^2(n*45*i) по 8 анкерам не меньше 4 из 8, то есть анкеры
# стоят в пучностях не менее чем половины волн; форма с нулями во всех 8 точках
# невозможна. Локальные формы между анкерами (n>=8) имеют больший запас.
# Глина: gamma=19 кН/м3, phi=20°, Ka=0.49, c=0; давление растёт от 0 (верх) до pmax (низ).
# Запуск: freecadcmd.exe freecad/calc_cylinder_ring.py
import math
import numpy as np

E = 197000.0
nu = 0.3
Rp = 310.0
rho201 = 7.86e-6
P201 = 180.0
R = 500.0
H = 1420.0
gamma = 19e-6
phi = 20.0
Ka = math.tan(math.radians(45.0 - phi / 2.0))**2
pmax = gamma * Ka * H            # Н/мм2 (13.23 кПа)
p_water = 9.81e-3                # дополнительный напор воды 1 м

L = [np.polynomial.legendre.Legendre.basis(k) for k in range(30)]
L1 = [p.deriv(1) for p in L]
L2 = [p.deriv(2) for p in L]


def pval(k, x):
    s = 2.0 * x - 1.0
    return L[k](s), 2.0 * L1[k](s), 4.0 * L2[k](s)


def w_basis(k, x, top_mode="free"):
    p, p1, p2 = pval(k, x)
    if top_mode == "clamped":
        f = x**2 * (1.0 - x)**2
        f1 = 2.0 * x * (1.0 - x) * (1.0 - 2.0 * x)
        f2 = 2.0 * (1.0 - 6.0 * x + 6.0 * x**2)
    elif top_mode == "simple":
        f = x**2 * (1.0 - x)
        f1 = 2.0 * x - 3.0 * x**2
        f2 = 2.0 - 6.0 * x
    else:
        f, f1, f2 = x**2, 2.0 * x, 2.0
    return f * p, (f1 * p + f * p1) / H, (f2 * p + 2.0 * f1 * p1 + f * p2) / H**2


def u_basis(k, x):
    p, p1, _ = pval(k, x)
    return p, p1 / H


def v_basis(k, x):
    p, p1, _ = pval(k, x)
    return x * p, (p + x * p1) / H


def critical_lambda(t, n, nf=12, nu_basis=12, nv_basis=12, ng=120, top_mode="free"):
    """lambda = p_кр / pmax для стенки толщиной t, n волн, треугольная нагрузка."""
    xi, wq = np.polynomial.legendre.leggauss(ng)
    xi = (xi + 1.0) / 2.0
    wq = wq / 2.0
    Dloc = E * t**3 / (12.0 * (1.0 - nu**2))
    Nf, Nu, Nv = nf, nu_basis, nv_basis
    N = Nf + Nu + Nv

    W = np.zeros((Nf, ng)); W2 = np.zeros((Nf, ng))
    for i in range(Nf):
        W[i], _, W2[i] = w_basis(i, xi, top_mode)

    K_b = np.zeros((Nf, Nf))
    G = np.zeros((Nf, Nf))
    for i in range(Nf):
        for j in range(i, Nf):
            curv = (W2[i] - n**2 * W[i] / R**2) * (W2[j] - n**2 * W[j] / R**2)
            kb = (math.pi * R / 2.0) * H * np.sum(wq * Dloc * curv)
            gg = (math.pi / 2.0) * n**2 * H * pmax * np.sum(wq * (1.0 - xi) * W[i] * W[j])
            K_b[i, j] = K_b[j, i] = kb
            G[i, j] = G[j, i] = gg

    K_m = np.zeros((N, N))
    for g in range(ng):
        F = E * t * math.pi * R / (2.0 * (1.0 - nu**2))
        wqg = wq[g] * F * H
        Bx = np.zeros(N); E0 = np.zeros(N); G0 = np.zeros(N)
        for i in range(Nf):
            E0[i] = W[i, g] / R
        for j in range(Nu):
            p, p1 = u_basis(j, xi[g])
            Bx[Nf + j] = p1; G0[Nf + j] = -n * p / R
        for k in range(Nv):
            p, p1 = v_basis(k, xi[g])
            E0[Nf + Nu + k] = n * p / R; G0[Nf + Nu + k] = p1
        M = np.outer(Bx, Bx) + np.outer(E0, E0) + nu * (np.outer(Bx, E0) + np.outer(E0, Bx)) \
            + ((1.0 - nu) / 2.0) * np.outer(G0, G0)
        K_m += wqg * M

    Kab = K_m[:Nf, :Nf]; Kac = K_m[:Nf, Nf:]; Kcc = K_m[Nf:, Nf:]
    K_cond = K_b + Kab - Kac @ np.linalg.solve(Kcc, Kac.T)
    ev = np.linalg.eigvals(np.linalg.solve(G, K_cond))
    ev = np.real(ev); ev = ev[ev > 0]
    return float(ev.min())


def lam_best(t, top_mode):
    best = None
    for n in (2, 3, 4, 5, 6, 8, 10, 12):
        lam = critical_lambda(t, n, top_mode=top_mode)
        if best is None or lam < best[1]:
            best = (n, lam)
    return best


print("=== УСТОЙЧИВОСТЬ СТЕНКИ ЦИЛИНДРА D1000, H=1420 (AISI 201, E=197 ГПа) ===")
print("модель: низ защемлён (приварен к полу); лент нет; верх: свободен / опёрт на 8 анкеров / защемлён;")
print("формы n=2..12; сходимость Ritz и швы не проверены (оценка).")
print("Грунт: Ka=%.3f, pmax=%.2f кПа; с водой 1 м: p=%.2f кПа" %
      (Ka, pmax * 1000.0, (pmax + p_water) * 1000.0))

T_WALL = 2.0
for title, tmode in (("без анкеров, верх свободен (не проходит)", "free"),
                     ("8 верхних анкеров, верх опёрт (принято)", "simple"),
                     ("8 верхних анкеров, верх защемлён (оценка сверху)", "clamped")):
    n, lam = lam_best(T_WALL, tmode)
    sf_water = lam * pmax / (pmax + p_water)
    sig = pmax * 1000.0 / (2.0 * T_WALL)
    print("стенка 2 мм, %s: lambda=%.2f (n=%d); SF грунт=%.2f; SF с водой=%.2f; sig стенки=%.2f МПа (SF=%.0f)" %
          (title, lam, n, lam, sf_water, sig, Rp / sig))

print("\n=== АНКЕРНЫЕ ПЛОЩАДКИ 80x80x5 И АНКЕРЫ М12 (8 верх + 8 низ = 16 шт.) ===")
N_PLATE = 16
P_SIZE, P_T, P_HOLE = 80.0, 5.0, 14.0
A_hole = math.pi * (P_HOLE / 2.0)**2
V_plate = (P_SIZE * P_SIZE - A_hole) * P_T
m_plates = N_PLATE * V_plate * rho201
m_wall = math.pi * (1000.0 + T_WALL) * T_WALL * H * rho201
m_tot = m_wall + m_plates
print("площадок: %d шт; масса (оценка) %.2f кг; отв. D%.0f под анкер М12" %
      (N_PLATE, m_plates, P_HOLE))
print("расположение: 8 шт по окружности через 45 град сверху (z=%.0f..%.0f) и 8 снизу (z=0..%.0f)" %
      (H - P_T, H, P_T))
F_soil = 0.5 * pmax * 2.0 * R * H                 # равнодействующая бокового давления, Н
print("боковое давление грунта (F=%.1f кН) уравновешено кольцевым сжатием стенки;" % (F_soil / 1000.0))
print("на анкеры — собственная масса шахты ~%.0f кг: %.0f Н на анкер; SF по N_Rd=5 кН > 100" %
      (m_tot, m_tot * 9.81 / 16.0))
# сварной шов площадки к стенке: две дуги по 80 мм + два торца по 5 мм
Lw = 2.0 * 80.0 + 2.0 * P_T
Aw = 0.7 * 3.0 * Lw
Fw = Aw * 0.6 * 200.0
print("шов площадки к стенке (катет 3 мм, периметр %.0f мм): допускаемая нагрузка ~%.0f кН" %
      (Lw, Fw / 1000.0))
print("низ стенки приварить к полу швом 3 мм по периметру — тогда низ защемлён")

print("\n=== МАССА И ЦЕНА (AISI 201, лист 180 руб/кг) ===")
print("стенка 2 мм D1000x%.0f: %.2f кг (%.0f руб)" % (H, m_wall, m_wall * P201))
print("площадки 16 шт 80x80x5: %.2f кг (%.0f руб)" % (m_plates, m_plates * P201))
print("ИТОГО шахта (без лент): %.1f кг, %.0f руб" % (m_tot, m_tot * P201))
