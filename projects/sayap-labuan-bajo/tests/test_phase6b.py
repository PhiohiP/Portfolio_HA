import json, numpy as np, pytest
from vac import fatigue as ft
from vac import aircraft as ac
from vac.aircraft import *
from vac.controls import *
def test_flap_effectiveness_near_thin_aerofoil():                       # 1/3-chord flap: 0.692 in two dimensions
    g = lattice(); Q = Qtab(.3)[0].real; s = np.char.startswith(g['surf'], 'htp'); L = lambda a: g['A'][s]@(Q[np.ix_(s, s)]@a[s]); assert L(rows(g, 'elevator')[0])/L(np.ones(len(s))) == pytest.approx(.692, rel=.05)
def test_control_mass_matrix():
    m = Free(NOM, cases(NOM)['A1 light, no fuel'], 0., ctl=dict(elevator=(3., 0.))); b1 = Free(NOM, cases(NOM)['A1 light, no fuel'], 0., ctl=dict(elevator=(3., 1.))); assert np.linalg.eigvalsh(m.m.M).min() > 0; z = m.P.reshape(-1, 6, m.P.shape[1])[m.node['htpR'][0], 2]
    assert m.info['elevator']['S0'] == pytest.approx(b1.info['elevator']['S0']) and b1.info['elevator']['I'] > m.info['elevator']['I']
def test_sn_curve_reads_back_the_table():
    for i, N in enumerate(ft.SN_N):
        for j, M in enumerate(ft.SN_M): assert ft.cycles_to_failure(ft.SN_A[i, j]*ft.KSI, M*ft.KSI) == pytest.approx(N, rel=1e-6)
def test_sn_agrees_with_the_other_faa_chart():                          # Figure A2-1, zero mean: 26 ksi at 2,000 cycles, 4.4 ksi at 10 million
    assert ft.cycles_to_failure(4.4*ft.KSI, 0) == pytest.approx(1e7, rel=.35) and ft.cycles_to_failure(26*ft.KSI, 0) == pytest.approx(2e3, rel=.35)
def test_miner_and_spectrum_counts():
    N = ft.cycles_to_failure(5*ft.KSI, 10*ft.KSI); assert sum(ft.damage([(15*ft.KSI, 5*ft.KSI, N, 'x')]).values()) == pytest.approx(1); c = ft.flight_cycles(100., 50e6, 40e6, 40e6, 90e6, 90e6); assert sum(q[2] for q in c if q[3] == 'gust') == pytest.approx(100*ft.GUST_P[0])
def test_crack_growth_fit_and_integration():
    r = np.array([ft.rate(k/.9, k/9)/v for k, v in ft.NASA_FCG]); assert r.max() < 1.75 and r.min() > .75
    a, n = ft.grow([(100e6, 0., 1.)], 1e-3, 2e-2, .0024); x = np.linspace(1e-3, 2e-2, 200001); g = 1/ft.rate(100*np.sqrt(np.pi*x)*ft.beta(x, .0024), 0*x); assert n[-1] == pytest.approx(((g[1:]+g[:-1])/2*np.diff(x)).sum(), rel=1e-3)
def test_free_balanced_controls_clear_and_unbalanced_do_not():
    r = {tuple(q['tag']): q['V'] for q in json.load(open('results/controls.json'))['runs'] if isinstance(q['tag'], list)}; assert r[('all', .15, 1.)] > 163 and r[('all', 3.25, 1.)] > 163 and r[('aileron', .15, 0.)] < 60
def test_design_plates_are_thicker_and_weigh_what_the_mass_model_adds():
    keep = ac.M_ENV, ac.PANEL, ac.FAT_KG
    try:
        ac.use_phase4_sizing(fatigue=False); a = ac.size_wing(NOM); oew = ac.cases(NOM)['A1 light, no fuel'][0]; ac.use_phase4_sizing(); b = ac.size_wing(NOM); r = b['teq']/a['teq']
        assert r.min() >= 1.119 and ac.cases(NOM)['A1 light, no fuel'][0]-oew == pytest.approx(b['box_mass']-a['box_mass'], rel=.02)
    finally: ac.M_ENV, ac.PANEL, ac.FAT_KG = keep
