"""First design parameters from 14 CFR 23 (2014 text), commuter category. US units inside, as in the rule."""
import math
LB, FT, KT = 2.2046226, 3.2808399, 1.9438445


def _taper(ws, k20, k100):
    return k20 if ws <= 20 else max(k100, k20 + (k100 - k20) * (ws - 20) / 80)


def parameters(mtow_kg, mlw_kg, S_m2, b_m, vso_kt, clmax, deadrise_deg):
    W, S, b = mtow_kg * LB, S_m2 * FT**2, b_m * FT
    ws, c, AR = W / S, S / b, b * b / S
    n = min(3.8, 2.1 + 24000 / (W + 10000))                              # 23.337(a)
    vc = _taper(ws, 33, 28.6) * math.sqrt(ws)                            # 23.335(a)
    vd = max(1.25 * vc, _taper(ws, 1.40, 1.35) * vc)                     # 23.335(b)
    a = 2 * math.pi * AR / (2 + math.sqrt(4 + AR**2))                    # Helmbold, an estimate
    rho, g = 0.0023769, 32.174
    mu = 2 * ws / (rho * c * a * g); kg = 0.88 * mu / (5.3 + mu)          # 23.341(c)
    vs = math.sqrt(2 * ws / (rho * clmax)) * 0.592484                    # knots
    gust = lambda U, V: 1 + kg * U * V * a / (498 * ws)
    ng = gust(50, vc); vb = min(vc, vs * math.sqrt(ng))                   # 23.335(d), upper simple route
    t23 = math.tan(math.radians(deadrise_deg)) ** (2 / 3)
    step = lambda w: max(2.33, 0.012 * vso_kt**2 / (t23 * w ** (1 / 3)))  # 23.527(a)(1)
    Wl = mlw_kg * LB
    return dict(W_lb=W, WS_psf=ws, chord_ft=c, AR=AR, n_pos=n, n_neg=-0.4 * n, VC_kt=vc, VD_kt=vd, VD12_kt=1.2 * vd, VA_kt=min(vc, vs * math.sqrt(n)),
                VS_kt=vs, VB_kt=vb, a=a, mu=mu, Kg=kg, n_gust_VC=ng, n_gust_VD=gust(25, vd), n_gust_VB=gust(66, vb), gust_H_m=12.5 * c / FT,
                sink_fps=min(10, max(7, 4.4 * ws**0.25)), nw_twin=step(Wl / 2), nw_single=step(Wl))


N219_CLASS = dict(mtow_kg=7030, mlw_kg=6940, S_m2=41.5, b_m=19.5, vso_kt=59, clmax=1.6, deadrise_deg=20)
