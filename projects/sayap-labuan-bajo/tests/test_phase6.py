import json, numpy as np, pytest
from vac.aircraft import *; from vac.aero import *; from vac import halfwing as hw
from vac.propeller import derivatives, modal, PROP
g = panels(NOM); C = cases(NOM); F, node, I = build(NOM, C['A3 MTOW, payload']); D1, D2, Fz = spline(g, F, node); Q = aics(g, .3, b=MAC/2)
def test_panel_normals_match_the_lattice():
    n = np.cross([1., 0, 0], g['offset_P3']-g['offset_P1']); assert ((n*g['N']).sum(1) > 0).all()
def test_every_surface_lifts_the_right_way():
    for s in ('wing', 'htp', 'vtp'): k = np.where(np.char.startswith(g['surf'], s))[0]; assert g['A'][k]@(Q[0].real[np.ix_(k, k)]@np.ones(len(k))) > 0
def test_rigid_body_stiffness_and_damping_signs():
    R = F.rigid(np.array([6.24, 0, 0])); G = gafs(g, Q, D1, D2, Fz, R, MAC/2); s, d = G[0].real, G[1].imag; assert s[4, 4] < 0 and s[5, 5] < 0      # pitch and yaw stable
    assert all(d[i, i] < 0 for i in (1, 2, 3, 4, 5))                                                                                      # all rigid motions damped
def test_nyquist_agrees_with_exact_neutral_point():                     # Newton on det Z(V, w) = 0; the mode tracker misses this branch
    m, f, k = hw.model(NOM, Ma=.3, fuel=0., engine=True, n=8); a = hw.first_instability(m, lo=200., what='flutter')[0]; assert a == pytest.approx(m.neutral_point(320., 2*np.pi*25)[0], rel=.003)
def test_nyquist_finds_divergence_of_a_sprung_wing():
    k = 1e6; m, f, _ = hw.model(NOM, Ma=.1, k_root=k, n=8); v, kind = hw.first_instability(m); q = np.linalg.eigvals(np.linalg.solve(m.Q(0.).real, m.K)); q = min(x.real for x in q if abs(x.imag) < 1e-6*abs(x) and x.real > 0); assert kind == 'divergence' and v == pytest.approx(np.sqrt(2*q/1.225), rel=.01)
def test_propeller_reciprocity_and_gyroscopic_split():
    A, L = derivatives(140.); assert A[0, 2] == pytest.approx(-A[2, 0], rel=1e-6) and A[0, 0] > 0 and A[2, 2] < 0 and A[0, 1] == pytest.approx(0, abs=1e-6)
    assert L == pytest.approx(PROP['Ip']*2000*2*np.pi/60)
def test_published_n219_flutter_point():                               # Sari et al. 2021: 165 m/s at -58,000 ft
    r = json.load(open('results/n219_flutter_data.json'))['full']; z = [q['-58000 ft M0.41'][0] for q in r if q['case'] != 'torsion lowered to 14.9 Hz']; assert min(z) < 165 < max(z)
