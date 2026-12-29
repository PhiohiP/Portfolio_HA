"""Phase 6c: wing box margins against the combined flight, water and ground envelope, and aileron reversal."""
import json, numpy as np
from vac import aircraft as ac; from vac.aircraft import *; from vac.loads import *
ac.use_phase4_sizing(); A = json.load(open('results/loads.json')); W = json.load(open('results/water_ground.json')); y = np.array(A['y']); S = size_wing(NOM); out = {}
env = {q: np.max([np.abs(A[q]['max']), np.abs(A[q]['min'])]+[np.abs(W[k+' all'][q][i]) for k in ('Water', 'Ground') for i in (0, 1)], axis=0) for q in ('shear', 'bending', 'torsion')}
down = np.max([np.abs(A['bending']['min'])]+[np.abs(W[k+' all']['bending'][1]) for k in ('Water', 'Ground')], axis=0)
c = chord(y); h, w = .85*NOM['tc']*c, NOM['box_w']*c; teq = np.interp(y, S['ym'], S['teq']); tsk = np.maximum(1e-3, NOM['skin_share']*teq); tw = 1.5e-3; F = 1.5
FCU, FTU, FTY, FSU = allowable(teq), 441e6, 324e6, 269e6                                                        # crippling level is the sizing assumption; 2024-T3 class sheet values
sb = F*env['bending']/(h*w*teq); qt = F*env['torsion']/(2*h*w); qv = F*env['shear']/(2*h); qw = qt+qv
ms = dict(compression=FCU/sb-1, tension=FTU/np.sqrt((sb)**2+3*(qt/tsk)**2)-1, yield_limit=FTY/np.sqrt((sb/F)**2+3*(qt/F/tsk)**2)-1, skin_shear=FSU/(qt/tsk)-1, web_shear=FSU/(qw/tw)-1)
E_ = 72e9; hw_ = h; kq = 5.35; out['web_buckling_ratio'] = (qw/F/tw/(kq*np.pi**2*E_/12/(1-.33**2)*(tw/hw_)**2)).tolist()       # limit shear over buckling shear, unstiffened web
out.update(y=y.tolist(), margins={k: v.tolist() for k, v in ms.items()}, t_eq=teq.tolist(), governing={q: ['flight' if max(abs(A[q]['max'][i]), abs(A[q]['min'][i])) >= env[q][i]-1 else 'water/ground' for i in range(len(y))] for q in env}, down=down.tolist())
PL = json.load(open('results/panel_layout.json')); ms['compression'][:15] = PL['margin_with_shear']; out['margins']['compression'] = ms['compression'].tolist()      # the stringer layout that can be built, with stringer twist and skin shear; run 33 first
s = slice(0, 15); print({k: (round(float(v[s].min()), 2), round(float(y[s][v[s].argmin()]), 2)) for k, v in ms.items()}); print('web buckling', np.round(out['web_buckling_ratio'], 1)); print(out['governing'])
# tip deflection at the highest up-bending case, and aileron reversal
yy = np.linspace(0, 9.75, 400); M = np.interp(yy, y, A['bending']['max']); EI = np.interp(yy, S['ym'], S['EIv']); th = np.cumsum(M/EI)*(yy[1]-yy[0]); out['tip_deflection'] = float(th.sum()*(yy[1]-yy[0])); print('tip deflection limit m', out['tip_deflection'])
VD = A['speeds']['VD']*KT; out['reversal'] = []
import vac.loads as ld
for gj in (1., .8, .6, .4):
    old = ld.build
    def bld(p, case, _o=old, _g=gj, **k):
        Fm, n, I = _o(p, case, **k); wi = {i for q in ('wingR', 'wingL') for i in n[q]}; Fm.el = [(i, j, EA, a, b, G*(_g if i in wi and j in wi else 1), u) for i, j, EA, a, b, G, u in Fm.el]; return Fm, n, I
    ld.build = bld; L = Loads(NOM, cases(NOM)['A3 MTOW, payload']); ld.build = old; rx = L.R[:, 3]; eff = []
    V = np.arange(60, 420, 5.)
    for v in V:
        B = L.basis(min(.55, v/340.)); q = .5*1.225*v*v; T = L.P.T; x = np.linalg.solve(np.diag(L.k)-q*(T@B['modes']), q*(T@B['ail'])); eff.append(float(rx@(B['ail']+B['modes']@x)/(rx@B['ail'])))
    eff = np.array(eff); i = np.where(eff <= 0)[0]; vr = float(V[i[0]]) if len(i) else None; out['reversal'].append(dict(gj=gj, V=vr, at_VD=float(np.interp(VD, V, eff)), at_12VD=float(np.interp(1.2*VD, V, eff)))); print(out['reversal'][-1])
# the worst gust length, which the rule does not ask for: bending along the span against the rule's length, same panel check
import sys; sys.path.insert(0, 'scripts'); P3 = __import__('33_panel_layout'); from vac.loads import DynGust, panels, NCL; q = A['bending']['imax'][0]; cg = float(q[1].split('CG ')[1][:-1])/100
L = Loads(dict(NOM, x_cg=cg), (float(cases(NOM)['A2 payload, no fuel'][0]), 1300., 0.), g=panels(NOM, NCL)); ix = [3*k+1 for k, n in enumerate(L.names) if n[0] == 'WR'][:15]; D = DynGust(L, q[3]*KT, q[4]); S1 = L.loads(L.trim(q[3]*KT, q[4], 1.)['F'])
r = np.array([(S1+D.run(H, 50)[1])[:, ix].max(0) for H in (15., 12.5*PUB['S']/PUB['b'])]); m = P3.with_shear(P3.allow(1.5)[0]/(r[0]/r[1])); out['short_gust'] = dict(H=15., root_kNm=float(r[0][0]/1e3), ratio=(r[0]/r[1]).tolist(), margin=float(m.min())); print(out['short_gust'])
json.dump(out, open('results/strength.json', 'w'), default=float)
