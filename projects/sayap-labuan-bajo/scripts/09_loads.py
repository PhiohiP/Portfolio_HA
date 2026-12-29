"""Phase 4: flight, gust, roll and tail loads for the N219-class amphibian; then resize the wing and repeat."""
import csv, json, sys, numpy as np
import vac.aircraft as ac, vac.loads as ld
from vac.loads import *
from multiprocessing import Pool
from vac.part23 import N219_CLASS
P0 = parameters(**N219_CLASS); VA, VC, VD = (P0[k]*KT for k in ('VA_kt', 'VC_kt', 'VD_kt')); NP, NN = P0['n_pos'], P0['n_neg']; ALT = (0., 1829., 3658., 6096.); CGS = (.18, .25, .32); H = 12.5*PUB['S']/PUB['b']; A6 = 5.875
ac.use_phase4_sizing(); oew = PUB['oew_land']+NOM['float_net']+170.+ac.FAT_KG; FUEL = {'light': (0, 0), 'half fuel only': (0, 800), 'full fuel only': (0, 1600), 'payload only': (1300, 0), 'payload + fuel to MTOW': (1300, PUB['mtow']-oew-1300), 'full fuel + payload to MTOW': (PUB['mtow']-oew-1600, 1600)}
def states():
    for k, (pay, fu) in FUEL.items():
        for cg in CGS: yield f'{k}, CG {cg:.0%}', dict(NOM, x_cg=cg), (oew+pay+fu, float(pay), float(fu))
vs = lambda W, cl=NOM['clmax']: np.sqrt(2*W*G0/(1.225*PUB['S']*cl))
def vb(W, h):
    n = 1+gust_formula(W, h, VC, 50, A6); return min(VC, vs(W)*np.sqrt(n))
def sweep():
    """All loading states, shared over two processes. Returns merged rows."""
    with Pool(2) as P: Z = P.map(part, [(k, ac.M_ENV) for k in range(len(list(states())))], 1)
    return Z[0][0], [r for z in Z for r in z[1]], np.concatenate([z[2] for z in Z]), [r for z in Z for r in z[3]], [r for z in Z for r in z[4]]
def part(a, full=True):
    k, ac.M_ENV = a; rows, V, tail, info = [], [], [], []; g = panels(NOM, NCL)
    def add(kind, st, L, V_, h, n, F=None, S=None, extra=''):
        R = L.loads(F) if S is None else S; rows.append((kind, st, round(L.W), round(V_/KT, 1), round(h), round(float(n), 3), extra)); V.append(R)
    for st, p, c in [list(states())[k]]:
        L = Loads(p, c, g=g); aH = L.A*L.h*L.g['N'][:, 2]
        def T(kind, V_, h, n, extra=''):
            r = L.trim(V_, h, n); add(kind, st, L, V_, h, n, r['F'], extra=extra); rho, a = atmos(h); Q = L.Q(r['Ma']); xl = L.g['offset_j'][:, 0]-L.cg[0]; wq = G0*(n-1)/r['Vt']
            cp = Q@(L.wa*r['alpha']+L.ele*r['ele']+L.inc*L.wa+L.wa*xl*wq/r['Vt']+(L.D1@L.P)@r['x'][2:]); tail.append((kind, st, round(L.W), V_/KT, h, n, float(aH@cp)*r['q'], r['ele'], r['alpha'])); return r
        for h in ALT:
            v1 = vs(c[0])*np.sqrt(NP); vn = np.sqrt(2*c[0]*G0*-NN/(1.225*PUB['S']*1.0)); vb_ = vb(c[0], h)
            for V_ in sorted({v1, max(v1, VA), (max(v1, VA)+VC)/2, VC, (VC+VD)/2, VD}): T('Manoeuvre +', V_, h, NP)
            for V_, n in ((min(vn, VC), NN), (VC, NN), ((VC+VD)/2, NN/2), (VD, 0.)): T('Manoeuvre -', V_, h, n)
            for V_, U in ((vb_, 66), (VC, 50), (VD, 25)):
                dn = gust_formula(c[0], h, V_, U, A6); base = T('Level', V_, h, 1.); 
                for s in (1, -1): T('Gust formula', V_, h, 1+s*dn)
                if not full: continue
                D = DynGust(L, V_, h); t, y, nz = D.run(H, U); S1 = L.loads(base['F']); info.append((st, c[0], V_/KT, h, U, dn, float(nz.max()), float(nz.min())))
                for s in (1, -1):
                    Y = S1+s*y; n_ = 1+s*nz; Yr = np.round(Y, 1)          # rounding keeps mirror-image ties from picking different instants
                    for i in np.unique(np.r_[Yr.argmax(0), Yr.argmin(0)]): add('Gust dynamic', st, L, V_, h, n_[i], S=Y[i], extra=f'{U} ft/s '+('up' if s > 0 else 'down'))
            r = L.trim(max(v1, VA), h, NP); F = r['F']; half = r['Fa'].copy(); idx = [6*i+d for i in L.node['wingL'][1:] for d in range(6)]; cut = np.zeros_like(half); cut[idx] = -.25*half[idx]    # 23.349(a)(2): 100/75
            def free(F_): a = np.linalg.solve(L.R.T@L.M@L.R, L.R.T@F_); return F_-L.M@(L.R@a)
            add('Roll 100/75', st, L, max(v1, VA), h, NP, free(F+cut))
            for V_, dl in ((max(v1, VA), AIL['dmax']), (VC, AIL['dmax']*VA/VC), (VD, AIL['dmax']*VA/VD/3)):       # 23.349(b), 23.455
                r = L.trim(V_, h, 2*NP/3); B = L.basis(r['Ma']); Fa = B['ail']*r['q']*np.radians(dl); lr = B['roll']*r['q']/r['Vt']; ph = -(L.R[:, 3]@Fa)/(L.R[:, 3]@lr)
                for s in (1, -1): add('Aileron start', st, L, V_, h, 2*NP/3, r['F']+s*free(Fa), extra=f'{dl:.1f} deg'); add('Aileron steady', st, L, V_, h, 2*NP/3, r['F']+s*free(Fa+lr*ph), extra=f'{np.degrees(ph):.0f} deg/s')
    return L.names, rows, np.array(V), tail, info
def envelope(names, V, sd='R'):
    i = [k for k, q in enumerate(names) if q[0] == 'W'+sd]; return np.array([names[k][1] for k in i]), i
import os
if __name__ == '__main__':
    hist = []
    if '--restart' in sys.argv: ac.M_ENV = None
    if '--restart' not in sys.argv and os.path.exists('data/m_env.npz'): hist.append(float(ac.M_ENV[1][0]))     # continue from the last converged wing
    for it in range(4):
        names, rows, V, tail, info = sweep(); y, i = envelope(names, V); M = np.abs(V[:, [3*k+1 for k in i]]).max(0); hist.append(float(M[0])); S = ac.size_wing(NOM); print('iteration', it, 'cases', len(rows), 'root bending kNm %.1f' % (M[0]/1e3), 'box kg %.0f' % S['box_mass'], flush=True)
        if len(hist) > 1 and abs(hist[-1]/hist[-2]-1) < .01: break
        ac.M_ENV = (np.r_[y, PUB['b']/2], np.r_[M, 0.])
    np.savez('data/m_env.npz', y=ac.M_ENV[0], M=ac.M_ENV[1])
    cond = len({(r[0], r[1], r[3], r[4], r[6], None if r[0] == 'Gust dynamic' else r[5]) for r in rows}); print('conditions', cond, 'stored instants', len(rows)); out = dict(history=hist, y=y.tolist(), n_cases=len(rows), n_conditions=cond, altitudes=ALT, speeds=dict(VA=VA/KT, VC=VC/KT, VD=VD/KT), nlim=[NP, NN]); comp = ('shear', 'bending', 'torsion')
    for j, q in enumerate(comp):
        W = V[:, [3*k+j for k in i]]*(1 if j != 0 else 1); out[q] = dict(max=W.max(0).tolist(), min=W.min(0).tolist(), imax=[rows[a] for a in W.argmax(0)], imin=[rows[a] for a in W.argmin(0)])
        fam = {}; 
        for f in dict.fromkeys(r[0] for r in rows): s = np.array([r[0] == f for r in rows]); fam[f] = dict(max=W[s].max(0).tolist(), min=W[s].min(0).tolist())
        out[q]['family'] = fam; print(q, 'root max %.1f' % (W[:, 0].max()/1e3), rows[W[:, 0].argmax()], '| min %.1f' % (W[:, 0].min()/1e3), rows[W[:, 0].argmin()])
    for nm in ('Aft fuselage', 'Forward fuselage', 'HR', 'V'):
        k = [a for a, q in enumerate(names) if q[0] == nm][0]
        for j, q in enumerate(comp[:2]): z = V[:, 3*k+j]; out[f'{nm} {q}'] = dict(max=float(z.max()), cmax=rows[z.argmax()], min=float(z.min()), cmin=rows[z.argmin()]); print(nm, q, round(z.max()/1e3, 1), rows[z.argmax()][:6], round(z.min()/1e3, 1), rows[z.argmin()][:6])
    I = np.array([q[1:] for q in info], float); out['gust'] = dict(ratio=(I[:, 5]/I[:, 4]).tolist(), W=I[:, 0].tolist(), V=I[:, 1].tolist(), h=I[:, 2].tolist(), U=I[:, 3].tolist(), dn=I[:, 4].tolist(), dyn=I[:, 5].tolist()); print('dynamic/formula dn: min %.2f max %.2f' % ((I[:, 5]/I[:, 4]).min(), (I[:, 5]/I[:, 4]).max()), 'n max formula', 1+I[:, 4].max(), 'dyn', 1+I[:, 5].max(), 'n min', 1-I[:, 4].max())
    rt = 3*i[0]; out['cloud'] = dict(M=(V[:, rt+1]/1e3).round(1).tolist(), T=(V[:, rt+2]/1e3).round(1).tolist(), kind=[r[0] for r in rows]); out['vn'] = [(r[0], r[3], r[5], r[2], r[4]) for r in rows]
    out['tail'] = tail
    with open('results/load_cases.csv', 'w', newline='') as f: w = csv.writer(f); w.writerow(['family', 'state', 'weight_kg', 'V_KEAS', 'altitude_m', 'n', 'note', 'root_shear_N', 'root_bending_Nm', 'root_torsion_Nm']); [w.writerow([*r, *np.round(v[rt:rt+3])]) for r, v in zip(rows, V)]
    k = V[:, rt+1].argmax(); st = rows[k][1]; p, c = [(p, c) for s_, p, c in states() if s_ == st][0]; L = Loads(p, c, g=panels(NOM, NCL)); V_, h = rows[k][3]*KT, rows[k][4]; S1 = L.loads(L.trim(V_, h, 1.)['F'])[rt+1]; D = DynGust(L, V_, h); out['gust_length'] = []
    for Hg in (9., 12., 15., 20., H, 35., 50., 70., 107.): t, y_, nz = D.run(Hg, 50); out['gust_length'].append(dict(H=Hg, n=1+float(nz.max()), M=float(S1+y_[:, rt+1].max()))); print('gust half-length', out['gust_length'][-1])
    json.dump(out, open('results/loads.json', 'w'), default=float)
