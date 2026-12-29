import json, numpy as np, pytest
from vac import water as wt
from vac.hydro import Floats, verdict
from vac.loads import *
from vac.ground import *
C = cases(NOM); L = Loads(NOM, C['A2 payload, no fuel']); I = Impact(L, L.cg[0])
@pytest.mark.parametrize('k', [0, .5, 1, 2, 4, 7, 10])
def test_impact_matches_naca_1103_fit(k): assert wt.impact_general(k)[3].max() == pytest.approx(.61+.92*k-.016*k*k, rel=.03)
def test_impact_draft_at_peak(): t, u, v, a = wt.impact_general(0); assert u[a.argmax()] == pytest.approx(.6586, abs=.001)
def test_step_factor_by_hand():                                        # 0.012*59^2/(tan20^(2/3)*(6940*2.2046/2)^(1/3))
    assert wt.nw(6940, 59) == pytest.approx(41.772/(.36397**(2/3)*7650.0**(1/3)), rel=1e-4); assert wt.nw(6940, 40, 30) == pytest.approx(2.33)
def test_appendix_i_corner_values():
    e = 1e-9; assert [float(wt.k1(x, -.35)) for x in (-wt.LF, -.35, 0, wt.LA)] == pytest.approx([1.5, 1, 1, 1]); assert [float(wt.k2(x)) for x in (-wt.LF, -wt.LF/2, 0, wt.LA)] == pytest.approx([2, .75, 1, 1]); assert float(wt.k1(e, -.35)) == pytest.approx(.375) and float(wt.k2(e)) == pytest.approx(.5)
def test_wrench_transfer_keeps_force_and_moment():
    p, f = np.array([-4., 2.1, -2.65]), np.array([1e3, 2e3, 5e4]); q = L.R.T@I.nodal([(p, f)]); assert q == pytest.approx(np.r_[f, np.cross(p+[I.x0, 0, 0]-L.cg, f)], abs=1e-4)
def test_inertia_relief_closes():
    F = I.nodal([((-.35, 0, -2.65), (0, 0, 1e5))]); q = np.linalg.solve(I.Mr, L.R.T@F); assert np.abs(L.R.T@(F-L.M@(L.R@q))).max() < 1e-4
def test_slow_pulse_gives_static_loads():
    ld = [((-.35, 0, -2.65), (0, 0, 1e5))]; z = np.zeros(len(L.K)); t = np.linspace(0, 8, 400); H = I.dynamic(ld, z, t, np.sin(np.pi*t/8)**2)[1]; s = I.static(ld, z)[0]; i = 3*next(k for k, q in enumerate(L.names) if q[0] == 'WR')+1; assert H[abs(H[:, i]).argmax(), i] == pytest.approx(s[i], rel=.01)
def test_float_volume_and_archimedes():
    f = Floats(nx=40, ny=8, nz=12); assert f.v.sum() == pytest.approx(6.8); r = f.curve(7030, (-.35, 2.75), heel=[0.]); assert abs(r[0][1]) < .01; assert not verdict(f.curve(7030, (-.35, 2.75), (0, 3), 4))['floats']
def test_float_curve_against_box_metacentre():                          # two boxes: initial arm = (I/V - BG) sin(heel)
    f = Floats(nx=40, ny=10, nz=40); x, y, z = np.meshgrid((np.arange(40)+.5)/40*9.4-4.7, (np.arange(20)+.5)/20*1.15-.575, (np.arange(120)+.5)/120*1.2, indexing='ij'); f.p = np.c_[x.ravel(), y.ravel(), z.ravel()]; f.v = np.full(len(f.p), 9.4*1.15*1.2/len(f.p)); d = 7.03/(2*9.4*1.15)
    IT = 2*(9.4*1.15**3/12+9.4*1.15*2.105**2); h = np.radians(4); arm = f.curve(7030, (0., 2.7), heel=[h])[0][1]; assert arm == pytest.approx((IT/7.03-(2.7-d/2))*np.sin(h), rel=.03)
def test_ground_factors(): assert sink(6940)*3.28084 == pytest.approx(10.) and stroke(3., 6940) == pytest.approx(3.048**2/2/9.80665/(.75*7/3-1/3), rel=1e-6)
