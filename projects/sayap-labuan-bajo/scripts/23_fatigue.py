"""Phase 6d: wing lower-skin safe life (AC 23-13A) and crack growth (23.573(b), 23.574). About 1 minute."""
import json, numpy as np
from vac import aircraft as ac; ac.use_phase4_sizing()
from vac.loads import *; from vac.fatigue import *; from vac.ground import Impact, STEP, Z_KEEL, GEAR; from vac import water as wt
A = json.load(open('results/loads.json')); sp = A['speeds']; VC = sp['VC']*KT; NLIM = A['nlim']; C = cases(NOM); S = size_wing(NOM); out = {}
print('limit factors', NLIM); HRS = .65; Vk = .9*sp['VC']; Vt = Vk/np.sqrt(atmos(3048.)[0]/1.225); nm = HRS*Vt; out['profile'] = dict(hours=HRS, keas=Vk, ktas=float(Vt), nm=float(nm))
ygust = np.array(A['y']); Mg = np.array(A['bending']['max'])
def run(cn, scale=1., hrs=HRS, water=1., sn=1., detail=False, sel=None):
    L = Loads(NOM, C[cn]); W = C[cn][0]; ix = [i for i, q in enumerate(L.names) if q[0] == 'WR']; y = np.array([L.names[i][1] for i in ix]); col = [3*i+1 for i in ix]; V = Vk*KT; d = hrs*Vt
    M = lambda n: L.loads(L.trim(V, 3048., n)['F'])[col]; m1, m2 = M(1.), M(2.); dM = m2-m1
    ws = W*2.2046226/(PUB['S']*10.7639); aL = 5.15; cbar = PUB['S']/PUB['b']*3.28084; mu = 2*ws/(.0023769*cbar*aL*32.174); K = .88*mu/(5.3+mu); ag = K*30*sp['VC']*aL/(498*ws)
    dyn = float(np.max((Mg-m1)/(3.615-1)/np.maximum(dM, 1))) if cn.startswith('A3') else None
    I = Impact(L, L.cg[0]); z0 = np.zeros(len(L.K)); ys = PUB['float_spacing']/2; sym = lambda x, z, f: [((x, s*ys, z), (0, 0, f/2)) for s in (1, -1)]; mgr = I.static(sym(0., Z_KEEL, W*G0), z0)[0][col]                   # afloat, 1 g, no lift
    base = L.trim(1.2*59*KT, 0., 1.)['F']; Wl = min(W, PUB['mlw']); land = []
    for i in range(len(SINK)-1):
        v = (SINK[i]+SINK[i+1])/2*.3048; t, a, *_ = wt.impact(W/2, max(v, .1), 1.2*59*KT, 6., 20.); T, H = I.dynamic(sym(0., Z_KEEL, water*a.max()*W*G0), base, t, a/a.max()); land.append((H[:, col].max(0), H[:, col].min(0), SINK_E[i]-SINK_E[i+1], a.max()))
    h, w = .85*NOM['tc']*chord(y), NOM['box_w']*chord(y); f = scale/(h*w*np.interp(y, S['ym'], S['teq'])); res = []
    for j in range(len(y)) if sel is None else [sel]:
        if y[j] > 8.: continue
        s1, dg, dmp, dmn = m1[j]*f[j], ag*DYN*dM[j]*f[j], (NLIM[0]-1)*dM[j]*f[j], (1-NLIM[1])*dM[j]*f[j]; cyc = flight_cycles(d, s1, dg, dg, dmp, dmn); top = once_per_flight(d, s1, dg, dmp)
        tx = np.exp(np.interp(0, -np.log(TAXI_E), np.log(np.maximum(TAXI, 1e-3)))); low = mgr[j]*f[j]*(1+np.interp(-np.log(1.), -np.log(TAXI_E), TAXI)); lm = sum(q[2]*q[1][j] for q in land)*f[j]; cyc.append((top, min(low, lm), 1., 'ground-air-ground'))
        for k in range(len(TAXI)-1): e = TAXI_E[k]-TAXI_E[k+1]; q = (TAXI[k]+TAXI[k+1])/2; cyc.append((mgr[j]*f[j]*(1-q), mgr[j]*f[j]*(1+q), e, 'taxi'))
        for mx, mn, n, a in land: cyc.append((mx[j]*f[j], mn[j]*f[j], n, 'water landing'))
        cs = [(a*sn, b*sn, n, q) for a, b, n, q in cyc]; D = damage(cs); t = sum(D.values()); res.append(dict(y=float(y[j]), one_g=s1/1e6, gust_llf=dg/1e6, man_llf=dmp/1e6, top=top/1e6, low=min(low, lm)/1e6, damage=D, mean_life_h=hrs/t, safe_life_h=hrs/t/8, cyc=cyc if detail else None))
    return res, ag
DYN = 1.
L = Loads(NOM, C['A3 MTOW, payload']); ix = [3*i+1 for i, q in enumerate(L.names) if q[0] == 'WR'][0]; q = [L.loads(L.trim(VC, 3658., n)['F'])[ix] for n in (1., 2.)]; DYN = float((Mg[0]-q[0])/(3.615-1)/(q[1]-q[0])); print('gust bending per g over manoeuvre bending per g', DYN); DYN = max(DYN, 1.); out['gust_dyn'] = DYN
allr = {}
for cn in C:
    r, ag = run(cn); w = min(r, key=lambda z: z['safe_life_h']); allr[cn] = r; print(cn, 'gust LLF %.2f' % ag, 'worst y %.2f 1g %.0f top %.0f low %.0f MPa mean life %.0f h safe %.0f h' % (w['y'], w['one_g'], w['top'], w['low'], w['mean_life_h'], w['safe_life_h']), {k: round(v/sum(w['damage'].values()), 3) for k, v in w['damage'].items()}, 'root safe %.0f' % r[0]['safe_life_h'])
out['life'] = allr; wc, wr = min(((c, min(r, key=lambda z: z['safe_life_h'])) for c, r in allr.items()), key=lambda t: t[1]['safe_life_h']); out['worst'] = dict(case=wc, **wr)
j = [i for i, r in enumerate(allr[wc]) if r['y'] == wr['y']][0]; out['sens'] = {}
for nmn, kw in (('stress x 0.6', dict(scale=.6)), ('stress x 0.7', dict(scale=.7)), ('stress x 0.8', dict(scale=.8)), ('stress x 0.9', dict(scale=.9)), ('stress x 1.1', dict(scale=1.1)), ('20 min flights', dict(hrs=1/3)), ('1.5 h flights', dict(hrs=1.5)), ('water impact x 2', dict(water=2.))): r = run(wc, sel=j, **kw)[0][0]; out['sens'][nmn] = r['safe_life_h']; print(nmn, 'safe life %.0f h' % r['safe_life_h'])
# crack growth
r = run(wc, sel=j, detail=True)[0][0]; cyc = r['cyc']; rh = .0024; lim = NOM['sig_ult']/1.5; out['crack'] = {}
for tag, sc in (('as sized', 1.), ('stress x 0.7', .7)):
    for Kc in (90.,): ac_ = critical(lim*sc, Kc, rh); a, N = grow([(m*sc, n*sc, k, q) for m, n, k, q in cyc], 1.27e-3, ac_, rh); H = N*HRS; det = np.interp(.0127, a, H); out['crack'][tag] = dict(critical_mm=ac_*1e3, life_h=float(H[-1]), detectable_h=float(det), inspect_h=float((H[-1]-det)/2), threshold_h=float(H[-1]/2), a=(a*1e3).tolist(), h=H.tolist()); print(tag, {k: round(v) for k, v in out['crack'][tag].items() if not isinstance(v, list)})
json.dump(out, open('results/fatigue.json', 'w'), indent=1, default=float)
