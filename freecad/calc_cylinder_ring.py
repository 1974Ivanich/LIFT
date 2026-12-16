# Шахта-цилиндр D=1000, H=1000: стенка лист 2 мм AISI 201, снизу снаружи
# силовая лента 30x3 AISI 201 (наружный D1010), приварена сплошным швом по двум кромкам.
# Вся конструкция AISI 201 (снаружи гидроизоляция).
# Устойчивость стенки: Ritz по Доннеллу (мембрана + изгиб), низ защемлён,
# верх свободен. Базис — полиномы Лежандра (устойчивая матрица).
# Лента на высоте 30 мм: растяжение совместно со стенкой (t=2+3) — УСЛОВНОЕ
# допущение, сварные швы и передача усилия не проверены; изгиб — сумма
# жёсткостей слоёв (без совместной работы), консервативно.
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
H = 1000.0
gamma = 19e-6
phi = 20.0
Ka = math.tan(math.radians(45.0 - phi / 2.0))**2
pmax = gamma * Ka * H            # Н/мм2 (9.32 кПа)
p_water = 9.81e-3                # дополнительный напор воды 1 м

L = [np.polynomial.legendre.Legendre.basis(k) for k in range(30)]
L1 = [p.deriv(1) for p in L]
L2 = [p.deriv(2) for p in L]


def pval(k, x):
    s = 2.0 * x - 1.0
    return L[k](s), 2.0 * L1[k](s), 4.0 * L2[k](s)


def w_basis(k, x):
    p, p1, p2 = pval(k, x)
    return x**2 * p, (2.0 * x * p + x**2 * p1) / H, (2.0 * p + 4.0 * x * p1 + x**2 * p2) / H**2


def u_basis(k, x):
    p, p1, _ = pval(k, x)
    return p, p1 / H


def v_basis(k, x):
    p, p1, _ = pval(k, x)
    return x * p, (p + x * p1) / H


def critical_lambda(t, n, band_t=0.0, band_xi=0.3, nf=12, nu_basis=12, nv_basis=12, ng=120):
    """lambda = p_кр / pmax для стенки толщиной t, n волн, треугольная нагрузка.
    band_t > 0: лента высотой band_xi*H на высоте от низа."""
    xi, wq = np.polynomial.legendre.leggauss(ng)
    xi = (xi + 1.0) / 2.0
    wq = wq / 2.0
    tloc = np.array([t + (band_t if x < band_xi else 0.0) for x in xi])
    tb = np.array([(band_t if x < band_xi else 0.0) for x in xi])
    Dloc = E * (t**3 + tb**3) / (12.0 * (1.0 - nu**2))
    Nf, Nu, Nv = nf, nu_basis, nv_basis
    N = Nf + Nu + Nv

    W = np.zeros((Nf, ng)); W2 = np.zeros((Nf, ng))
    for i in range(Nf):
        W[i], _, W2[i] = w_basis(i, xi)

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
        F = E * tloc[g] * math.pi * R / (2.0 * (1.0 - nu**2))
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


def lam_best(t, band_t=0.0, band_w=0.0):
    best = None
    for n in (2, 3, 4, 5):
        lam = critical_lambda(t, n, band_t=band_t, band_xi=band_w / H)
        if best is None or lam < best[1]:
            best = (n, lam)
    return best


print("=== УСТОЙЧИВОСТЬ СТЕНКИ (AISI 201, E=197 ГПа) ===")
print("модель: одна лента 30x3 (два кольца 50x3 не моделируются); формы n=2..5; сходимость и швы не проверены")
print("Грунт: Ka=%.3f, pmax=%.2f кПа; с водой 1 м: p=%.2f кПа" %
      (Ka, pmax * 1000.0, (pmax + p_water) * 1000.0))

T_WALL = 2.0
BAND_W = 30.0
BAND_T = 3.0
for title, t, bw in (("стенка 2 мм, низ защемлён (без ленты)", 2.0, 0.0),
                     ("стенка 2 мм + лента 30x3, низ защемлён (условная совместная работа, швы не проверены)", 2.0, BAND_W)):
    n, lam = lam_best(t, BAND_T if bw else 0.0, bw)
    sf_water = lam * pmax / (pmax + p_water)
    sig = pmax * 1000.0 / (2.0 * t)
    print("%s: lambda=%.2f (n=%d); SF грунт=%.2f; SF с водой=%.2f; sig стенки=%.2f МПа (SF=%.0f)" %
          (title, lam, n, lam, sf_water, sig, Rp / sig))

print("\n=== ПРОВЕРКА ТОЛЩИНЫ (для справки, без ленты) ===")
for t in (1.0, 1.5, 2.0, 3.0):
    n, lam = lam_best(t, 0.0)
    print("t=%.1f мм: lambda=%.2f (n=%d)" % (t, lam, n))

# --- Лента 30x3 ---
print("\n=== СИЛОВАЯ ЛЕНТА 30x3 (AISI 201) ===")
sig_band = pmax * (R + T_WALL) / BAND_T       # кольцевое сжатие на низу (p=pmax)
print("кольцевое сжатие на низу (p=pmax): |sig|=%.2f МПа; SF=%.0f" % (sig_band, Rp / sig_band))
# Лента приварена к стенке по двум кромкам. Для отдельной оценки усилия
# интегрируем фактическое треугольное давление по нижней зоне оболочки:
# глубина y отсчитывается от поверхности, лента занимает y=H-BAND_W...H.
# Равновесие полуокружности при равномерном внешнем давлении p:
#   результирующая давления = 2*p*B*R, её уравновешивают два сечения кольца,
#   поэтому усилие в каждом сечении N = p*B*R (окружное СЖАТИЕ, не растяжение).
# Модуль силы для идеализированного отдельного кольца: около 138 Н.
# Совместная работа стенки и ленты, передача усилия через два шва и
# распределение по окружности — НЕ рассчитаны (см. docs/10-mechanical-open-verification.md).
band_top_depth = H - BAND_W
p_band_top = gamma * Ka * band_top_depth
p_band_avg = gamma * Ka * (H - BAND_W / 2.0)
N_band = p_band_avg * BAND_W * (R + T_WALL)   # сжатие в сечении полукольца, Н
sig_band_ring = -N_band / (BAND_W * BAND_T)    # знак минус: сжатие
print("давление на верхней границе ленты (глубина %.0f мм): p=%.2f кПа; "
      "среднее по ленте p=%.2f кПа" %
      (band_top_depth, p_band_top * 1000.0, p_band_avg * 1000.0))
print("оценка отдельного кольца: сжатие N=%.1f Н; sig=%.3f МПа (сжатие); "
      "швы и совместная работа со стенкой не проверены" %
      (N_band, sig_band_ring))

# --- Масса и цена ---
print("\n=== МАССА И ЦЕНА (AISI 201, лист 180 руб/кг) ===")
m_wall = math.pi * (1000.0 + T_WALL) * T_WALL * H * rho201
m_band = math.pi * (1000.0 + 2.0 * T_WALL + BAND_T) * BAND_T * BAND_W * rho201
print("стенка 2 мм: %.1f кг (%.0f руб)" % (m_wall, m_wall * P201))
print("лента 30x3: %.1f кг (%.0f руб)" % (m_band, m_band * P201))
print("ИТОГО: %.1f кг, %.0f руб" % (m_wall + m_band, (m_wall + m_band) * P201))
