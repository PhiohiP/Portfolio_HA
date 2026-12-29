"""Do the stored files still belong together? Each check recomputes or cross-reads, so a stale or altered file fails without rerunning the long steps."""
import csv, json, re, numpy as np, pytest
from vac import aircraft as ac; from vac.aircraft import *; from vac.loads import *; from vac.aero import K_FL; from vac import controls as ct
J = lambda f: json.load(open(f'results/{f}.json')); A, S = J('loads'), J('strength')
@pytest.fixture(autouse=True)
def restore():
    k = ac.M_ENV, ac.PANEL, ac.FAT_KG; yield; ac.M_ENV, ac.PANEL, ac.FAT_KG = k
def test_sizing_envelope_is_the_loads_envelope(): z = np.load('data/m_env.npz'); assert np.allclose(z['M'][:-1], np.abs(np.array([A['bending']['max'], A['bending']['min']])).max(0), rtol=.01)
def test_loads_case_list_and_summary_agree():
    r = list(csv.DictReader(open('results/load_cases.csv'))); assert len(r) == A['n_cases'] and max(float(q['root_bending_Nm']) for q in r) == pytest.approx(A['bending']['max'][0], abs=1) and {round(float(q['altitude_m'])) for q in r} == {round(h) for h in A['altitudes']} == {0, 1829, 3658, 6096}
def test_script_altitudes_and_gust_speeds(): s = open('scripts/09_loads.py').read(); assert 'ALT = (0., 1829., 3658., 6096.)' in s and '((vb_, 66), (VC, 50), (VD, 25))' in s
def test_critical_case_recomputed():
    """The one gust that sizes the wing, run again from the present wing."""
    ac.use_phase4_sizing(); q = A['bending']['imax'][0]; cg = float(re.search(r'CG (\d+)%', q[1])[1])/100; L = Loads(dict(NOM, x_cg=cg), (float(ac.cases(NOM)['A2 payload, no fuel'][0]), 1300., 0.)); i = 3*[k for k, n in enumerate(L.names) if n[0] == 'WR'][0]+1; V, h = q[3]*KT, q[4]; y = DynGust(L, V, h).run(12.5*PUB['S']/PUB['b'], 50)[1]; assert L.loads(L.trim(V, h, 1.)['F'])[i]+y[:, i].max() == pytest.approx(A['bending']['max'][0], rel=.005)
def test_strength_uses_the_present_plates(): ac.use_phase4_sizing(); W = size_wing(NOM); assert np.allclose(S['t_eq'], np.interp(S['y'], W['ym'], W['teq']), rtol=1e-3)
def test_margins_by_formula():
    y, t = np.array(S['y'])[:15], np.array(S['t_eq'])[:15]; c = chord(y); s = 1.5*np.array(A['bending']['max'])[:15]/(.85*NOM['tc']*c*NOM['box_w']*c*t); P = J('panel_layout'); assert np.allclose(P['stress'], s/1e6, rtol=2e-3) and np.allclose(S['margins']['compression'][:15], P['margin_with_shear']) and min(P['margin_with_shear']) < min(P['margin_fix_1.5']) < min(P['margin_formula_only']) and P['kcol'] < 1
    ten = 441e6/np.sqrt(s**2+0)-1; assert (np.array(S['margins']['tension'])[:15] <= ten+1e-9).all()
def test_flap_speed_is_the_larger_limb():
    F = J('flaps_controls')['flap']; vs1 = lambda W: np.sqrt(2*W*G0/(1.225*PUB['S']*NOM['clmax']))/KT; assert F['VF'][0] == pytest.approx(max(1.8*59, 1.4*vs1(5118.9)), abs=.3) and F['VF'][1] == pytest.approx(1.4*vs1(7030), abs=.3) and F['clean_M'] == pytest.approx(A['bending']['max'][0]) and '1.8*VSF' in open('scripts/31_flaps_controls.py').read()
def test_reduced_frequencies_cover_the_highest_mode_kept():
    ac.use_phase4_sizing(); q = ct.Free(dict(NOM, k_mount=.6), cases(NOM)['A4 MTOW, full fuel'], 6096.); assert K_FL[-1] > 2*np.pi*q.f[-1]*ct.b/(140*q.sig)
def test_fatigue_life_uses_scatter_factor_eight(): w = J('fatigue')['worst']; assert w['mean_life_h']/w['safe_life_h'] == pytest.approx(8)
def test_controls_travel(): T = J('tail_engine'); a = J('flaps_controls'); assert a['surfaces']['rudder VA']['deflection'] == a['surfaces']['elevator VA']['deflection'] == 25 and a['sideslip'][-1]['fin'] > T['fin']['rudder kick at VA']
def test_simulator_reads_the_study():
    D = json.load(open('sim/web/study.json')); L = D['load']; W = J('water_ground'); c = J('fatigue')['crack']['as sized']; assert L['gust']['n'] == A['bending']['imax'][0][5] and L['down']['n'] == A['bending']['imin'][0][5] and L['man']['n'] == pytest.approx(A['nlim'][0]) and L['man']['M'] == round(A['bending']['family']['Manoeuvre +']['max'][0]/1e3) and L['down']['M'] == round(A['bending']['min'][0]/1e3) and L['water']['M'] == round(W['Water all']['bending'][1][0]/1e3)
    assert D['fatigue']['life'] == round(c['life_h']) and D['fatigue']['repeat'] == round(c['inspect_h']) and D['flutter']['locked'] == round(min(q['V'] for q in J('full_flutter')['full'])) and np.allclose(D['strength']['margins']['compression'], S['margins']['compression'], atol=1e-3)
    r = {tuple(q['tag'][1:]): q['V'] for q in J('controls')['runs'] if q['tag'][0] == 'aileron'}; assert all(abs((v or 999.)-r[(f, b)]) < .01 for f, b, v in D['flutter']['aileron'])
def test_quoted_aileron_convergence(): B = J('flutter_boxes'); v = {(q['boxes'], q['modes']): q['hinge'] for q in B}; assert abs(v[8, 45]-v[8, 80]) < .5 and v[8, 60] < v[12, 60] < v[16, 60]

def test_tail_and_control_loads():
    T, K, F, Q = J('tail_strength'), J('control_system'), J('flaps_controls'), J('tail_plate_check'); assert T['tailplane']['margin'] < 0 < T['tailplane, design plate']['margin'] and Q['2.4 mm plates']['flutter_3p25Hz'] > 162.8 and abs(Q['2.4 mm plates']['root_gust_kNm']*1e3/A['bending']['max'][0]-1) < .01
    assert K['weight_factor'] == pytest.approx(1+.35*(PUB['mtow']*2.2046226-5000)/14000) and K['system']['elevator']['pilot_limit_Nm'] == pytest.approx(200*K['weight_factor']*4.4482216*.2/np.radians(25)) and K['system']['elevator']['hinge125_Nm'] == pytest.approx(F['surfaces']['elevator VA']['hinge125'])
    assert K['ground_gust']['q_psf'] == pytest.approx(.5*.0023769*88**2) and F['flap']['flap_load']['takeoff_power'] < F['flap']['flap_load']['gust_and_slipstream']

def test_controls_and_tail_describe_one_aircraft():
    K, B, T = J('control_system')['system'], J('tail_combined'), J('tail_engine'); r = 1.25*K['rudder']['pilot_limit_Nm']/K['rudder']['hinge125_Nm']; assert B['without balance or tabs']['rudder_deg'] == pytest.approx(25*r)
    assert all(K[n]['both_pilots_Nm'] == pytest.approx(2*K[n]['dual_75pct_Nm']) for n in K) and B['rudder kick']['fin_side'] == pytest.approx(T['fin']['rudder kick at VA'], rel=1e-6) and B['rudder kick']['tail_roll'] > 0
    assert all(B[k]['fin_root'] == pytest.approx(B[k]['fin_bending']+B[k]['tail_roll']) for k in ('rudder kick', '15 degrees of yaw', 'lateral gust')); assert 'aerodynamic balance' in open('compliance/REPORT.md').read()
def test_site_tail_check(): s = json.load(open('sim/web/study.json'))['tail']; q = {x['plate_mm']: x['basic'] for x in J('tail_combined')['tail_root']}; assert all(abs(q[a]-m) < .006 for a, m in s['root']) and q[1.4] < 0 < q[2.4]
