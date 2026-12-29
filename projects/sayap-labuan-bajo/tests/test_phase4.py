import json, numpy as np, pytest
from vac.loads import *
C = cases(NOM); L = Loads(NOM, C['A1 light, no fuel'])
@pytest.mark.parametrize('n,V', [(1., 190), (3.04, 140), (-1.22, 190)])
def test_trim_balances_and_is_symmetric(n, V):
    r = L.trim(V*KT, 0., n); assert np.abs(L.R.T@r['F']).max() < 1e-4
    v = L.loads(r['F']); i, j = [next(k for k, q in enumerate(L.names) if q[0] == s) for s in ('WR', 'WL')]
    assert v[3*i+1] == pytest.approx(-v[3*j+1], rel=1e-6) and v[3*i] == pytest.approx(v[3*j], rel=1e-6)
def test_heave_only_gust_matches_rule_formula():
    kb, L.kb = L.kb, 0.; G = DynGust(L, 190*KT, 0.); L.kb = kb
    G.Mh, G.Kh, G.P = G.Mh[:1, :1], G.Kh[:1, :1], G.P[:, :1]; G.G1, G.G2, G.b1, G.b2 = G.G1[:, :, :1], G.G2[:, :, :1], G.b1[:, :1], G.b2[:, :1]
    L.kb = 0.; nz = G.run(12.5*PUB['S']/PUB['b'], 50)[2]; L.kb = kb
    assert nz.max() == pytest.approx(gust_formula(L.W, 0., 190*KT, 50, 5.875), rel=.02)
def test_limits_match_published_n219():
    R = json.load(open('results/loads.json')); assert R['nlim'][0] == pytest.approx(3.0, abs=.05) and R['nlim'][1] == pytest.approx(-1.2, abs=.05)
def test_sizing_loop_converged():
    h = json.load(open('results/loads.json'))['history']; assert abs(h[-1]/h[-2]-1) < .01
