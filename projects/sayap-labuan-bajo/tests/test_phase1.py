import numpy as np, pytest
from vac.flutter import ModalModel, crossing, theodorsen
from vac.goland import goland
from vac.vlm import cp_matrix
d = np.load('data/dc3_modal.npz'); V = np.arange(20, 300.1, 1.)

def solve(m, f0, V=V):
    p = m.pk_branch(f0, V); vc = crossing(V, p.real)
    return m.neutral_point(vc, np.interp(vc, V, p.imag))

def test_theodorsen_limits():
    assert abs(theodorsen(1e-6)-1) < 1e-4 and abs(theodorsen(100.)-.5) < 1e-2
    assert theodorsen(.2) == pytest.approx(.7276-.1886j, abs=2e-4)       # tabulated value

def test_goland_wing_published():
    v, f = solve(goland(1.225), 15.23, np.arange(40, 220, 1.))
    assert v == pytest.approx(137.16, rel=.01) and 2*np.pi*f == pytest.approx(70.7, rel=.015)

@pytest.mark.parametrize('zeta,v', [(0., 174.1), (.02, 204.25)])
def test_dc3_ke_and_pk_are_both_explained(zeta, v):
    assert solve(ModalModel(d['M'], d['K'], zeta, d['c_ref']/2, d['k_lk'], d['Q_lk']), 9.885)[0] == pytest.approx(v, abs=.5)

def test_dc3_inplane_mode_has_no_aero_damping():
    m = ModalModel(d['M'], d['K'], 0., d['c_ref']/2, d['k_lk'], d['Q_lk']); p = m.pk_branch(7.208, V)
    assert np.max(np.abs(2*p.real/np.abs(p))) < 1e-3

def test_symmetric_eigenproblem_without_air():
    m = ModalModel(d['M'], d['K'], .02, d['c_ref']/2, d['k_lk'], 0*d['Q_lk']); p = m.pk_branch(9.885, V[:3])
    assert abs(p[0])/2/np.pi == pytest.approx(9.885, abs=.01) and -p[0].real/abs(p[0]) == pytest.approx(.02, abs=1e-4)

def test_vlm_two_dimensional_limit():
    n = 6; P1 = np.array([[(j+.25)/n, -500., 0] for j in range(n)]); P2 = P1*[1,-1,1]; C = P1*[1,0,1]+[.5/n,0,0]
    Q = cp_matrix(P1, P2, C, np.tile([0,0,1.],(n,1)), np.full(n, 1/n), 1.)
    assert abs((Q.sum(1)/n).sum()) == pytest.approx(2*np.pi, rel=.01)
