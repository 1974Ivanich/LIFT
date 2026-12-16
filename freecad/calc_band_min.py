# Подбор минимальных размеров наружной силовой ленты (ширина x толщина) для шахты D1000.
# Стенка: лист 2 мм AISI 201. Лента AISI 201 снаружи у низа, приварена по двум кромкам
# (низ защемлён). Устойчивость стенки: Ritz по Доннеллу (мембрана + изгиб).
# Базис — полиномы Лежандра (устойчивая матрица), 12 членов на w, u, v.
# Критерий: SF >= 3 по устойчивости (грунт: pmax=9.32 кПа; грунт + вода 1 м: 19.13 кПа).
# Запуск: freecadcmd.exe freecad/calc_band_min.py
import math
import numpy as np

E = 197000.0
nu = 0.3
Rp = 310.0
rho = 7.86e-6
P = 180.0
R = 500.0
H = 1000.0
gamma = 19e-6
Ka = math.tan(math.radians(45.0 - 20.0 / 2.0))**2
pmax = gamma * Ka * H
p_water = 9.81e-3
T_WALL = 2.0

L = [np.polynomial.legendre.Legendre.basis(k) for k in range(30)]
L1 = [p.deriv(1) for p in L]
L2 = [p.deriv(2) for p in L]


def pval(k, x):
    """P_k(2x-1) и производные по x."""
    s = 2.0 * x - 1.0
    return L[k](s), 2.0 * L1[k](s), 4.0 * L2[k](s)


def w_basis(k, x):
    """w = x^2 * P_k: w(0)=w'(0)=0 (защемление); производные по z (x = z/H)."""
    p, p1, p2 = pval(k, x)
    return x**2 * p, (2.0 * x * p + x**2 * p1) / H, (2.0 * p + 4.0 * x * p1 + x**2 * p2) / H**2


def u_basis(k, x):
    p, p1, _ = pval(k, x)
    return p, p1 / H


def v_basis(k, x):
    p, p1, _ = pval(k, x)
    return x * p, (p + x * p1) / H


def critical_lambda(t, n, band_t=0.0, band_xi=0.3, nf=12, nu_basis=12, nv_basis=12, ng=120):
    # Слои (стенка + лента) работают на растяжение совместно (t_mem = t + t_band),
    # на изгиб — без совместной работы (D = D_стенки + D_ленты), консервативно.
    xi, wq = np.polynomial.legendre.leggauss(ng)
    xi = (xi + 1.0) / 2.0
    wq = wq / 2.0
    tloc = np.array([t + (band_t if x < band_xi else 0.0) for x in xi])
    tb = np.array([(band_t if x < band_xi else 0.0) for x in xi])
    Dloc = E * (t**3 + tb**3) / (12.0 * (1.0 - nu**2))
    Nf, Nu, Nv = nf, nu_basis, nv_basis
    N = Nf + Nu + Nv

    # таблицы значений базиса в точках интегрирования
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


def lam_best(width_mm, band_t, **kw):
    best = None
    for n in (2, 3, 4, 5):
        lam = critical_lambda(T_WALL, n, band_t=band_t, band_xi=width_mm / H, **kw)
        if best is None or lam < best[1]:
            best = (n, lam)
    return best


# --- проверка сходимости базиса ---
print("=== ПРОВЕРКА СХОДИМОСТИ (стенка 2 мм, без ленты) ===")
for nf in (8, 10, 12, 16, 20, 24):
    n, lam = lam_best(0.0, 0.0, nf=nf, nu_basis=nf, nv_basis=nf)
    print("членов %2d: lambda=%.3f (n=%d)" % (nf, lam, n))

lam_bare = lam_best(0.0, 0.0)[1]
lam_req = 3.0 * (pmax + p_water) / pmax
print("\n=== СТЕНКА 2 мм AISI 201 ===")
print("без ленты: lambda=%.2f; SF грунт=%.2f; SF с водой=%.2f" %
      (lam_bare, lam_bare, lam_bare * pmax / (pmax + p_water)))
print("нужно для SF=3: грунт lambda>=3.00; с водой lambda>=%.2f" % lam_req)

print("\n=== СКАН: ширина ленты x толщина -> lambda ===")
widths = [20.0, 30.0, 40.0, 50.0, 75.0, 100.0, 150.0, 200.0, 300.0]
thicks = [0.5, 0.8, 1.0, 1.5, 2.0, 3.0]
res = {}
print("      " + "".join("%7d" % w for w in widths))
for tb in thicks:
    row = []
    for w in widths:
        n, lam = lam_best(w, tb)
        res[(w, tb)] = (n, lam)
        row.append("%7.2f" % lam)
    print("t=%.1f " % tb + "".join(row))

print("\n=== МИНИМУМ ДЛЯ SF=3 (вода 1 м, lambda>=%.2f) ===" % lam_req)
for tb in thicks:
    w_ok = None
    for w in widths:
        if res[(w, tb)][1] >= lam_req:
            w_ok = w
            break
    if w_ok is None:
        # проверить, набирает ли при 300 мм
        print("t=%.1f мм: при 300 мм lambda=%.2f -> не хватает" % (tb, res[(300.0, tb)][1]))
        continue
    i = widths.index(w_ok)
    if i == 0:
        w_fine = w_ok
    else:
        lo, hi = widths[i - 1], w_ok
        for _ in range(20):
            mid = (lo + hi) / 2.0
            if lam_best(mid, tb)[1] >= lam_req:
                hi = mid
            else:
                lo = mid
        w_fine = hi
    n, lam = lam_best(w_fine, tb)
    m_band = math.pi * (1000.0 + 2.0 * T_WALL + tb) * tb * w_fine * rho
    sig_band = pmax * (R + T_WALL) / tb
    print("t=%.1f мм: ширина %.0f мм (lambda=%.2f, SF с водой=%.2f, SF грунт=%.2f); "
          "масса ленты %.1f кг (%.0f руб); sig ленты %.1f МПа (SF=%.0f)" %
          (tb, w_fine, lam, lam * pmax / (pmax + p_water), lam,
           m_band, m_band * P, sig_band, Rp / sig_band))

print("\n=== УТОЧНЕНИЕ ШИРИНЫ ЛЕНТЫ 3 мм (и 4 мм) ===")
for tb in (3.0, 4.0):
    lo, hi = 0.0, 40.0
    for _ in range(20):
        mid = (lo + hi) / 2.0
        if lam_best(mid, tb)[1] >= lam_req:
            hi = mid
        else:
            lo = mid
    n, lam = lam_best(hi, tb)
    mb = math.pi * (1000.0 + 2.0 * T_WALL + tb) * tb * hi * rho
    print("t=%.0f мм: мин. ширина %.0f мм (lambda=%.2f; SF с водой=3.00); масса %.1f кг (%.0f руб)" %
          (tb, hi, lam, mb, mb * P))

print("\n=== ВАРИАНТЫ ИЗ ЛИСТА 3 мм И 2 мм ===")
for tb, w in ((3.0, 300.0), (3.0, 60.0), (3.0, 40.0), (3.0, 30.0),
              (2.0, 150.0), (2.0, 100.0), (2.0, 60.0), (2.0, 40.0)):
    n, lam = lam_best(w, tb)
    mb = math.pi * (1000.0 + 2.0 * T_WALL + tb) * tb * w * rho
    print("лента %3.0fx%.1f: lambda=%.2f (n=%d); SF грунт=%.2f; SF вода=%.2f; масса %.1f кг; %.0f руб" %
          (w, tb, lam, n, lam, lam * pmax / (pmax + p_water), mb, mb * P))
