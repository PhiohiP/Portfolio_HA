import numpy as np, pytest
from vac.beamfe import Frame
from vac.aircraft import NOM, PUB, build, cases, panels, spline, size_wing
C = cases(NOM)
def test_beam_against_theory():
    F = Frame(); n, L, EI, m = 30, 5., 2e5, 10.; [F.node((0, L*i/n, 0)) for i in range(n+1)]
    for i in range(n): F.beam(i, i+1, 1e9, EI, 9e5, 1e5)
    for i in range(n+1): F.lump(i, m*L/n*(.5 if i in (0, n) else 1), I=np.diag([0, .1, 0]))
    assert F.modes(2, fixed=(0,))[0][0] == pytest.approx(1.8751**2*np.sqrt(EI/m/L**4)/2/np.pi, rel=.005)
@pytest.mark.parametrize('nm', list(C))
def test_mass_cg_and_rigid_modes(nm):
    F, node, I = build(NOM, C[nm]); K, M = F.assemble(); R = F.rigid(np.zeros(3)); m = R.T@M@R; f, P = F.modes(10)
    assert m[0, 0] == pytest.approx(C[nm][0], rel=1e-9) and m[1, 5]/m[0, 0] == pytest.approx(I['xcg'], abs=1e-6)
    assert np.abs(K@R).max() < 1e-6*np.abs(K).max() and f[5] < .05 and f[6] > 2
    assert min(q[1] for q in F.mass) > 0
def test_panel_areas():
    g = panels(NOM); A = lambda s: g['A'][np.char.startswith(g['surf'], s)].sum()
    assert A('wing') == pytest.approx(PUB['S'], rel=.005) and A('htp') == pytest.approx(PUB['St'], rel=.005) and A('vtp') == pytest.approx(PUB['Sv'], rel=.005)
def test_spline_rigid_motion():
    g = panels(NOM); F, node, I = build(NOM, C['A3 MTOW, payload']); D1, D2, Fz = spline(g, F, node); R = F.rigid(np.zeros(3)); w = g['surf'] != 'vtp'
    assert np.allclose((D1@R[:, 4])[w], g['N'][w, 2]) and np.allclose((Fz@R[:, 2])[w], g['N'][w, 2])   # unit nose-up pitch, unit heave
def test_box_lighter_than_wing():
    S = size_wing(NOM); assert .3 < S['box_mass']/S['wing_mass'] < .8
