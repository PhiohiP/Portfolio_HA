"""Rule constants checked against the stored results by a second formula, and the tables of the notes read back and compared with the files they quote."""
import json, re, numpy as np, pytest
from vac.part23 import parameters, N219_CLASS
from vac.aircraft import PUB, NOM, G0
J = lambda f: json.load(open(f'results/{f}.json')); LB, FT = 2.2046226, 3.28084
K, T, C, P, S, A, W, B = (J(f) for f in ('control_system', 'tail_engine', 'tail_combined', 'panel_layout', 'strength', 'loads', 'water_ground', 'tail_strength'))
def rows(p, head):
    t = open(p).read(); i = t.index(head); out = []
    for l in t[i:].split('\n')[2:]:
        if not l.startswith('|'): break
        out.append([c.strip().replace('**', '') for c in l.strip('|').split('|')])
    return out
num = lambda c: float(re.search(r'[-+]?\d[\d,]*\.?\d*', c)[0].replace(',', ''))
def agree(cell, v): x = re.search(r'[-+]?\d[\d,]*(\.\d+)?', cell); d = len(x[1])-1 if x[1] else 0; assert abs(num(cell)-v) <= .5*10**-d*1.02+1e-9, (cell, v)
# rule constants
def test_hinge_line_factors():                                                                     # 23.393(b): 24 vertical, 12 horizontal
    for n, k in (('aileron', 12), ('elevator', 12), ('rudder', 24)): q = K['hinge_line'][n]; assert q['load_N']/(q['mass_kg']*G0) == pytest.approx(k)
def test_engine_torque_factors():                                                                  # 23.361(c)(1): 1.25 turboprop; (a)(3): 1.6 malfunction
    e, m = T['engine'], 850*745.7/(2000*2*np.pi/60); assert e['takeoff torque + 75% of A']['torque'] == pytest.approx(1.25*m) and e['propeller malfunction, 1 g']['torque'] == pytest.approx(1.25*1.6*m)
    assert e['side load']['side']/(NOM['m_eng']*G0) == pytest.approx(max(1.33, A['nlim'][0]/3)) and e['gyroscopic, n = 2.5']['vertical']/(NOM['m_eng']*G0) == pytest.approx(2.5) and e['gyroscopic, n = 2.5']['pitch_moment']/e['gyroscopic, n = 2.5']['yaw_moment'] == pytest.approx(2.5)
def test_speeds_factors_and_sink():
    p = parameters(**N219_CLASS); ws = PUB['mtow']*LB/(PUB['S']*10.7639); assert p['sink_fps'] == pytest.approx(min(10., max(7., 4.4*(6940*LB/(41.5*10.7639))**.25)), abs=.02) and p['VC_kt'] == pytest.approx(A['speeds']['VC'], rel=.002)
    assert A['nlim'][0] == pytest.approx(2.1+24000/(PUB['mtow']*LB+10000), abs=.005) and A['nlim'][1] == pytest.approx(-.4*A['nlim'][0]) and A['speeds']['VD']/A['speeds']['VC'] == pytest.approx(p['VD_kt']/p['VC_kt'], rel=.002) and p['gust_H_m'] == pytest.approx(12.5*41.5/19.5, rel=1e-3)
def test_pilot_forces_and_ground_gust():                                                           # 23.397(b), 23.415(b)
    k = K['weight_factor']; assert K['pilot']['elevator_lbf'] == pytest.approx([200*k, 100]) and K['pilot']['rudder_lbf'] == pytest.approx([200*k, 150]) and K['pilot']['aileron_wheel_inlbf'] == pytest.approx([50*k*.36/.0254, 40*.36/.0254]) and K['wheel_tangential_lbf'] == pytest.approx(1.25*50*k)
    for n in ('aileron', 'elevator', 'rudder'): g = K['ground_gust'][n]; assert g['hinge_Nm']/1.3558179 == pytest.approx(.75*g['chord_ft']*g['area_ft2']*K['ground_gust']['q_psf'])
# tables in the notes
def test_control_table():
    for r in rows('loads/LOADS.md', '| Control | 125%'):
        n = {'Ailerons': 'aileron', 'Elevator': 'elevator', 'Rudder': 'rudder'}[r[0]]; q = K['system'][n]; [agree(c, v) for c, v in zip(r[1:], (q['hinge125_Nm'], q['pilot_limit_Nm'], q['both_pilots_Nm'], K['ground_gust'][n]['hinge_Nm']))]
def test_combined_tail_table():
    R = rows('loads/LOADS.md', '| Condition | Fin force'); assert len(R) == 5
    for r, k in zip(R, ('rudder kick', '15 degrees of yaw', 'lateral gust', 'commuter sideslip, estimate', 'full elevator, 100/80')): [agree(c, C[k][v]/1e3) for c, v in zip(r[1:], ('fin_side', 'tail_roll', 'fin_root', 'tail_vertical'))]
def test_bay_table():
    R = rows('aeroelastic/STRENGTH.md', '| Bay length'); assert len(R) == len(P['shell'])
    for r, q in zip(R, P['shell']): [agree(c, v) for c, v in zip(r, (q['length_mm'], q['mystran_MPa'][0], q['euler_MPa'], q['k']))]
def test_layout_and_margin_tables():
    for r in rows('aeroelastic/STRENGTH.md', '| 0.0 m |')+[rows('aeroelastic/STRENGTH.md', '| Station')[0] if '| Station' in open('aeroelastic/STRENGTH.md').read() else None]:
        if r is None: continue
        i = int(np.argmin(abs(np.array(P['y'])-num(r[0])))); [agree(c, v) for c, v in zip(r[1:], (S['t_eq'][i]*1e3, P['pitch_mm'][i], P['height_mm'][i], P['stress'][i], P['margin_with_shear'][i]))]
    for r, v in zip(rows('aeroelastic/STRENGTH.md', '| Lowest margin | Value'), (min(P['margin_formula_only']), min(P['margin_fix_1.5']), min(P['margin_with_shear']), min(P['pinned_with_shear']), min(P['with_shear_fix_2.0']))): agree(r[1], v)
def test_headline_margin_everywhere():
    m = f"{min(P['margin_with_shear']):.2f}"; assert all(m in open(f).read() for f in ('README.md', 'compliance/REPORT.md', 'compliance/ABOUT.md', 'compliance/facts.html', 'aeroelastic/STRENGTH.md', 'compliance/matrix.csv'))
    q = open('compliance/REPORT.md').read(); assert all(x in q for x in (f"{B['tailplane']['margin']:.2f}", f"{B['tailplane, design plate']['margin']:+.2f}", f"{C['slipstream bound']['margin_design_plate']:+.2f}", f"{C['without balance or tabs']['tailplane_gust_margin']:.2f}"))
def test_simulator_water_limit(): v = float(re.search(r'const NW = ([\d.]+);', open('sim/web/fly.js').read())[1]); assert v == json.load(open('sim/web/study.json'))['load']['water']['n'] and open('sim/web/fly.js').read().count('1.5 * NW') == 2; from vac import water as wt; assert v == pytest.approx(wt.nw(6940, 59), abs=.01)

def test_missing_mass_table():
    q, t = J('tail_plate_check'), open('compliance/REPORT.md').read(); r = rows('compliance/REPORT.md', '| Item | Added mass |'); parts = [num(re.sub('about', '', c[1])) for c in r[:-1]]; assert sum(parts) == pytest.approx(q['with the missing mass']['added_kg'], abs=1) and num(r[-1][1].replace('about', '')) == pytest.approx(sum(parts), abs=3)
    assert f"{q['with the missing mass']['root_gust_kNm']:.0f} kNm" in t and f"{q['with the missing mass']['flutter_3p25Hz']:.0f} m/s" in t
def test_fatigue_sensitivities():
    s, t = J('fatigue')['sens'], open('fatigue/FATIGUE.md').read(); v = {k: x if isinstance(x, (int, float)) else x['safe_life_h'] for k, x in s.items()}
    for k, p in (('stress x 0.9', r'10% less stress would give ([\d,]+)'), ('stress x 1.1', r'10% more would give ([\d,]+)'), ('20 min flights', r'20-minute flights give ([\d,]+)'), ('1.5 h flights', r'90-minute flights ([\d,]+)')): assert num(re.search(p, t)[1]) == pytest.approx(v[k], abs=60)
def test_simulator_crack_exponent():                                                               # life against stress, from the two crack runs of the study
    c = J('fatigue')['crack']; e = np.log(c['stress x 0.7']['life_h']/c['as sized']['life_h'])/np.log(1/.7); assert float(re.search(r'lifeK = \(\) => .*?\*\* ([\d.]+)', open('sim/web/fly.js').read())[1]) == pytest.approx(e, abs=.06)
