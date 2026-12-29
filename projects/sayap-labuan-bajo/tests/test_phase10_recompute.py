"""Every solver recomputed on a frozen wing and compared with tests/pins.json, plus checks that need no stored number."""
import json, numpy as np, pytest, sys
sys.path.insert(0, 'tests'); import recompute
from vac import aircraft as ac, panel as pn
from vac.aircraft import *; from vac.loads import *
PIN = json.load(open('tests/pins.json')); NOW = recompute.values()
def same(a, b):
    if isinstance(a, dict): assert a.keys() == b.keys(); [same(a[k], b[k]) for k in a]
    elif isinstance(a, list): assert len(a) == len(b); s = max(max(map(abs, a)), 1e-9); assert np.allclose(a, b, rtol=2e-4, atol=1e-6*s)
    else: assert b == pytest.approx(a, rel=2e-4)
@pytest.mark.parametrize('k', list(PIN))
def test_pinned(k): same(PIN[k], NOW[k])
def test_no_pin_is_missing(): assert PIN.keys() == NOW.keys()
@pytest.fixture(scope='module')
def light():
    keep = ac.M_ENV, ac.PANEL, ac.FAT_KG; recompute.freeze(); L = Loads(NOM, cases(NOM)['A2 payload, no fuel']); yield L; ac.M_ENV, ac.PANEL, ac.FAT_KG = keep
def test_air_against_standard_atmosphere(): assert atmos(3657.6) == pytest.approx((.8491, 325.95), rel=2e-3) and atmos(6096.) == pytest.approx((.6527, 316.0), rel=2e-3)      # ICAO tables, 12,000 and 20,000 ft
def test_wing_lifts_at_zero_incidence_and_pitches_down(light):         # cambered section: positive lift and nose-down moment at zero angle of attack
    B = light.basis(.3); f = B['base']; assert light.R[:, 2]@f > 0; q = light.S@(light.Rot.T@light.cm); assert q[3*[k for k, n in enumerate(light.names) if n[0] == 'WR'][0]+2] < 0
def test_pull_up_needs_up_elevator(light): r = light.trim(80., 0., 3.); s = light.trim(80., 0., 1.); assert r['ele'] < s['ele'] and r['alpha'] > s['alpha']
def test_aileron_down_right_rolls_and_adds_no_net_lift(light): B = light.basis(.3); assert abs(light.R[:, 2]@B['ail']) < 1e-6*abs(light.R[:, 3]@B['ail'])
def test_root_bending_from_statics(light):                             # rigid check: spanwise lift integral minus wing and engine weight, all per hand
    r = light.trim(97.5, 0., 1.); i = 3*[k for k, n in enumerate(light.names) if n[0] == 'WR'][0]; Q = light.Q(round(r['Ma'], 2)); g = light.g; q = light.loads(r['F']); W = light.W*G0
    S = size_wing(NOM); lift = 1.03*W/2; ybar = 4*PUB['b']/2/(3*np.pi)*1.03; relief = G0*((S['wm']*S['ym']).sum()+NOM['m_eng']*NOM['y_eng']); assert q[i+1] == pytest.approx(lift*ybar-relief, rel=.10)
def test_modes_are_converged(light):
    a, b = [Loads(NOM, light.case, nm=n) for n in (40, 70)]; g = [DynGust(L, 97.5, 6096.).run(26.6, 50)[1].max(0) for L in (a, b)]; i = 3*[k for k, n in enumerate(a.names) if n[0] == 'WR'][0]+1; assert g[0][i] == pytest.approx(g[1][i], rel=.005)
def test_panel_limits():                                               # never above yield, thin panels below the Euler load of the bare section, thicker is never weaker
    x = np.linspace(1.6e-3, 7e-3, 20); f = pn.allowable(x); assert f.max() < pn.FCY and (np.diff(f) >= -1e5).all(); s, d = pn.panel(3e-3, .05, .024, rib=1.5); r2 = d['height']**2/12*2; assert s < np.pi**2*pn.E*pn.FIX*r2/1.5**2*1.6
def test_box_holds_ultimate_with_the_design_reserve():
    keep = ac.M_ENV, ac.PANEL, ac.FAT_KG
    try:
        ac.use_phase4_sizing(); S = size_wing(NOM); c = chord(S['ym']); s = 1.5*np.interp(S['ym'], *ac.M_ENV)/(.85*NOM['tc']*c*NOM['box_w']*c*S['teq']); assert (allowable(S['teq'])/s).min() > 1.11
    finally: ac.M_ENV, ac.PANEL, ac.FAT_KG = keep
