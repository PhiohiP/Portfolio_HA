import csv, json, os, re, pytest
from vac.part23 import parameters, N219_CLASS
M = list(csv.DictReader(open('compliance/matrix.csv'))); IDX = json.load(open('compliance/reg_index.json')); sec = lambda p: re.match(r'23\.\d+', p)[0]
def test_every_paragraph_of_subpart_c_and_structure_is_listed(): assert {sec(r['paragraph']) for r in M} == set(IDX)
def test_ids_unique(): assert len({r['paragraph'] for r in M}) == len(M)
def test_na_has_reason(): assert all(r['note'] for r in M if r['applies'] == 'No')
def test_na_is_consistent(): assert all((r['applies'] == 'No') == (r['status'] == 'Closed: N/A') == (r['what_can_close_it'] == 'Not applicable') for r in M)
def test_test_only_items_are_never_claimed(): assert all(r['status'] in ('Open', 'Out of scope') for r in M if r['what_can_close_it'] in ('Test', 'Analysis + test', 'Design data'))
def test_claimed_evidence_exists():
    for r in M:
        if r['status'] in ('Loads only', 'Analysed'):
            f = re.findall(r'(?:scripts|tests)/\w+\.py', r['note']); assert f and all(os.path.exists(x) for x in f), r['paragraph']
def test_parameters_by_hand():
    p = parameters(**N219_CLASS)
    assert p['n_pos'] == pytest.approx(2.1 + 24000/25498.5, abs=1e-3) and p['W_lb'] < 19000
    assert p['VD_kt'] >= 1.25*p['VC_kt'] and p['nw_twin'] > 2.33
def test_statuses_are_defined(): assert {r['status'] for r in M} <= {'Analysed', 'Loads only', 'Open', 'Out of scope', 'Closed: N/A'}
def walk(d, k):
    """Follow a dotted key; names in the files may themselves hold dots, so the longest match is tried first."""
    if not k: return d
    m = re.match(r'(.*?)\[(\d+)\](.*)', k)
    if isinstance(d, dict):
        for q in sorted(d, key=len, reverse=True):
            if k == q: return d[q]
            if k.startswith(q) and k[len(q)] in '.[': return walk(d[q], k[len(q):].lstrip('.'))
    if isinstance(d, list) and k[0] == '[': m = re.match(r'\[(\d+)\]\.?(.*)', k); return walk(d[int(m[1])], m[2])
    raise KeyError(k)
def test_result_keys_exist():
    """The file and key named in the result column must be there, and every row that claims a result must name one."""
    for r in M:
        if r['status'] in ('Analysed', 'Loads only'): assert r['result'], r['paragraph']
        for q in filter(None, r['result'].split('; ')): f, _, k = q.partition(': '); f = f if f.startswith('results/') else 'results/'+f; walk(json.load(open(f)), k)
def test_evidence_codes_are_in_the_register():
    R = open('compliance/REGISTER.md').read()
    for r in M:
        c = re.match(r'[A-Z]{2}-\d\d', r['evidence'])
        if c: assert f'| {c[0]} |' in R, r['paragraph']
def test_commuter_sub_paragraphs_have_their_own_rows(): assert {'23.371(c)', '23.441(b)', '23.443(b)', '23.574(a)'} <= {r['paragraph'] for r in M}
def test_gusts_cover_the_rule_altitudes(): h = [float(r['altitude_m']) for r in csv.DictReader(open('results/load_cases.csv')) if 'Gust' in r['family']]; assert min(h) == 0 and max(h) == pytest.approx(6096)
def test_fin_uses_the_rough_air_speed_of_the_wing():
    T = json.load(open('results/tail_engine.json'))['fin_gust_case']; vb = [float(r['V_KEAS']) for r in csv.DictReader(open('results/load_cases.csv')) if r['family'] == 'Gust formula' and abs(float(r['weight_kg'])-T[1]) < 2 and float(r['altitude_m']) == T[2] and 130 < float(r['V_KEAS']) < 160]; assert vb and min(abs(v-T[3]) for v in vb) < .3
