import json, math, pytest
from vac import kit
L = lambda n: json.load(open(f'kit/aircraft/{n}.json')); A, D = L('n219_class'), L('dhc6_300')
def test_kit_reproduces_the_study():
    r, _ = kit.first_checks(A); assert abs(r['VC_kt']-189.6) < .1 and abs(r['VD_kt']-263.7) < .1 and abs(r['n_pos']-3.04) < .01 and abs(r['water_n_step']-4.16) < .01 and abs(r['flutter_clear_ms']-162.8) < .2 and abs(r['float_reserve']-.93) < .01
def test_twin_otter_by_hand():
    r, _ = kit.first_checks(D); ws = 5670*2.2046226/(39.02*10.7639); assert math.isclose(r['WS_psf'], ws, rel_tol=1e-4); assert math.isclose(r['VC_kt'], (33-4.4*(ws-20)/80)*ws**.5, rel_tol=1e-4); assert math.isclose(r['n_pos'], 2.1+24000/(5670*2.2046226+10000), rel_tol=1e-4)
def test_matrix_follows_configuration():
    m = {r['paragraph']: r for r in kit.matrix(D)}; assert m['23.751(a)']['status'] == 'Closed: N/A' and m['23.369']['applies'] == 'To decide' and m['23.337']['status'] == 'Open'
    n = {r['paragraph']: r for r in kit.matrix(A)}; assert n['23.751(a)']['status'] == 'Open' and n['23.369']['status'] == 'Closed: N/A'; assert not any(r['status'] in ('Analysed', 'Method verified') for r in list(m.values())+list(n.values()))
def test_kit_and_study_agree_on_what_does_not_apply():
    import csv; S = {r['paragraph'] for r in csv.DictReader(open('compliance/matrix.csv')) if r['status'] == 'Closed: N/A'}; K = set(kit.not_applicable(A)); assert K <= S and S-K == {'23.301(d)', '23.343(c)', '23.629(g)', '23.629(i)'}
def test_too_big_is_refused():
    with pytest.raises(SystemExit): kit.first_checks({**D, 'mtow_kg': 9000})
