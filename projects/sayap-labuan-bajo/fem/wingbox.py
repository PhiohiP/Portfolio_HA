"""Shell model of the wing box, written as a Nastran bulk data deck and solved in MYSTRAN (open source, reads Nastran decks).
Checks the beam model: upper skin stress, tip deflection, tip twist, clean cantilever frequencies. Same plate sizes, same limit loads.
Usage: PYTHONPATH=. python fem/wingbox.py /path/to/mystran"""
import json, os, re, subprocess, sys, numpy as np
from vac import aircraft as ac
from vac.aircraft import *
NR, NS, NC_, NH = 26, 3, 12, 4                                              # rib bays, elements per bay, across the chord, up the web
T_WEB, T_RIB, NU = 1.5e-3, 1.0e-3, E_AL/2/G_AL-1


def field(x):
    if isinstance(x, (int, np.integer, str)): return str(x)
    if x == 0: return '0.'
    for p in range(7, 0, -1):
        s = f'{x:.{p}g}'; s = s if ('.' in s or 'e' in s) else s+'.'
        if 'e' in s: m, e = s.split('e'); s = (m if '.' in m else m+'.')+('-' if e[0] == '-' else '+')+str(abs(int(e)))
        if len(s) <= 8: return s
    raise ValueError(x)


def card(*f): return ''.join(q.ljust(8) for q in map(field, f)).rstrip()+'\n' if len(f) <= 9 else ''.join(q.ljust(8) for q in map(field, f[:9]))+'\n'+card('', *f[9:])


def deck(S, y_env, M, T, ne=1):
    """Returns deck text and bookkeeping. M, T: limit bending and torsion over y_env. ne refines the mesh."""
    ns, nc, nh = NS*ne, NC_*ne, NH*ne; Y = np.linspace(0, PUB['b']/2, NR*ns+1); B = []; nid = {}; k = 0
    def node(i, a, b):                                                     # a across 0..nc, b up 0..nh
        nonlocal k
        if (i, a, b) not in nid: k += 1; nid[i, a, b] = k; c = chord(Y[i]); B.append(card('GRID', k, '', (a/nc-.5)*NOM['box_w']*c, Y[i], (b/nh-.5)*.85*NOM['tc']*c))
        return nid[i, a, b]
    e = 0; skin = {}; top = []; B.append(card('MAT1', 1, E_AL, G_AL, NU, 0.)); pid = 10
    for i in range(NR*ns):
        ym = (Y[i]+Y[i+1])/2; t = float(np.interp(ym, S['ym'], S['teq'])); w = NOM['box_w']*chord(ym); pid += 2; tsk = max(1e-3, NOM['skin_share']*t)
        B += [card('PSHELL', pid, 1, tsk, 1, '', 1), card('PROD', pid+1, 1, (t-tsk)*w/nc)]
        for b in (0, nh):
            for a in range(nc): e += 1; B.append(card('CQUAD4', e, pid, node(i, a, b), node(i, a+1, b), node(i+1, a+1, b), node(i+1, a, b))); skin[e] = (i, a, b)
            for a in range(nc+1):
                e += 1; half = a in (0, nc); q = pid+1
                if half: q = 5000+pid; B.append(card('PROD', q, 1, (t-tsk)*w/nc/2)) if (a == 0 and b == 0) else None
                B.append(card('CROD', e, q, node(i, a, b), node(i+1, a, b)))
        for a in (0, nc):
            for b in range(nh): e += 1; B.append(card('CQUAD4', e, 1, node(i, a, b), node(i+1, a, b), node(i+1, a, b+1), node(i, a, b+1)))
    B += [card('PSHELL', 1, 1, T_WEB, 1, '', 1), card('PSHELL', 2, 1, T_RIB, 1, '', 1)]
    for r in range(1, NR+1):
        for a in range(nc):
            for b in range(nh): e += 1; i = r*ns; B.append(card('CQUAD4', e, 2, node(i, a, b), node(i, a+1, b), node(i, a+1, b+1), node(i, a, b+1)))
    B += [card('SPC1', 1, 123456, node(0, a, b)) for a in range(nc+1) for b in range(nh+1) if (0, a, b) in nid]
    yr = Y[::ns]; Mr = np.interp(yr, y_env, M); Mr[-1] = 0; Tr = np.interp(yr, y_env, T); Tr[-1] = 0; V = np.diff(Mr)/np.diff(yr); P = np.r_[0., -(np.r_[V[1:], 0.]-V)]; P = np.r_[0., [(-V[j-1])-(-V[j] if j < NR else 0.) for j in range(1, NR+1)]]     # rib forces giving M at every rib
    dT = np.r_[0., [((Tr[j-1]+Tr[j])/2)-((Tr[j]+Tr[j+1])/2 if j < NR else 0.) for j in range(1, NR+1)]]
    for r in range(1, NR+1):
        c = chord(yr[r]); w = NOM['box_w']*c
        for a, sg in ((0, 1), (nc, -1)):
            for b in range(nh+1): u = (.5 if b in (0, nh) else 1.)/nh; g = node(r*ns, a, b); B += [card('FORCE', 1, g, 0, 1., 0., 0., float(P[r]/2*u)), card('FORCE', 2, g, 0, 1., 0., 0., float(sg*dT[r]/w*u))]
    wm = np.interp(yr, S['ym'], S['wm']/S['dy'])*np.gradient(yr); wm[0] /= 2; wm[-1] /= 2                     # wing mass lumped at the ribs, same as the beam strips
    for r in range(1, NR+1):
        for a in (0, nc):
            for b in (0, nh): e += 1; B.append(card('CONM2', e, node(r*ns, a, b), 0, float(wm[r]/4)))
    return ''.join(B), dict(nid=nid, skin=skin, Y=Y, yr=yr, P=P, Tm=Tr, wm=wm, nc=nc, nh=nh, ns=ns, n=k, e=e)


def solve(exe, text, info, name, sol):
    d = 'fem/run'; os.makedirs(d, exist_ok=True); f = f'{d}/{name}.bdf'; head = f'SOL {sol}\nCEND\nTITLE = N219-CLASS WING BOX\nSPC = 1\nDISPLACEMENT = ALL\n'
    head += 'STRESS = ALL\nSUBCASE 1\nLOAD = 1\nSUBCASE 2\nLOAD = 2\n' if sol == 101 else 'METHOD = 1\n'
    eig = card('EIGRL', 1, '', '', 8) if sol == 103 else ''
    open(f, 'w').write(head+'BEGIN BULK\n'+card('PARAM', 'POST', -1)+card('PARAM', 'AUTOSPC', 'YES')+card('PARAM', 'GRDPNT', 0)+eig+text+'ENDDATA\n'); r = subprocess.run([exe, os.path.basename(f)], cwd=d, capture_output=True, text=True); return open(f'{d}/{name}.F06').read(), r


def table(f06, key, sub):
    """Rows of the printed table whose title holds key, for one subcase, as lists of strings."""
    out, on, cur = [], False, 1
    for l in f06.splitlines():
        if 'OUTPUT FOR SUBCASE' in l: cur = int(l.split()[-1]); on = False
        k = l.replace(' ', '')
        if key in k: on = cur == sub; continue
        if on and ('STRESS' in k or 'DISPLACEMENTS' in k or 'SPCFORCES' in k) and key not in k: on = False
        if on and l.strip() and (l.split()[0].lstrip('-').isdigit()): out.append(l.split())
    return out


def run(exe, S, y, M, T, ne=1, tag=''):
    t, I = deck(S, y, M, T, ne); f, r = solve(exe, t, I, 'static'+tag, 101); nid, nc, nh, ns = I['nid'], I['nc'], I['nh'], I['ns']; tip = NR*ns; o = {}
    d = {s_: {int(q[0]): np.array(q[2:8], float) for q in table(f, 'DISPLACEMENTS', s_)} for s_ in (1, 2)}
    w = NOM['box_w']*chord(I['Y'][-1]); mid = lambda s_: np.mean([d[s_][nid[tip, a, b]][2] for a in (0, nc) for b in (0, nh)]); o['tip'] = float(mid(1)); o['twist'] = float(np.degrees((np.mean([d[2][nid[tip, 0, b]][2] for b in (0, nh)])-np.mean([d[2][nid[tip, nc, b]][2] for b in (0, nh)]))/w))
    st = {}; cur = None
    for l in table(f, 'QUAD4', 1):
        if len(l) > 8 and l[1] == 'CENTER': st[int(l[0])] = float(l[4])                      # normal stress along the span, first face
    rows = []
    for r in range(NR):                                                                       # average over the chord at mid bay, upper and lower skin
        i = r*ns+ns//2; up = [st[e] for e, (a, b, c) in I['skin'].items() if a == i and c == nh]; lo = [st[e] for e, (a, b, c) in I['skin'].items() if a == i and c == 0]; rows.append((float((I['Y'][i]+I['Y'][i+1])/2), float(np.mean(up)), float(np.mean(lo)), float(min(up)), float(max(lo))))
    o['stress'] = rows; f, r = solve(exe, t, I, 'modes'+tag, 103); hz = []
    for l in f.splitlines():
        q = l.split()
        if len(q) >= 6 and q[0].isdigit() and q[1].isdigit():
            try: v = [float(x) for x in q[2:]]
            except ValueError: continue
            if len(hz) < 8 and v[0] > 0 and abs(v[1]**2/v[0]-1) < 1e-3: hz.append(v[2])
    o['hz'] = hz; o['nodes'], o['elements'] = I['n'], I['e']; return o


def beam(S, y, M, T):
    """The study's beam box under the same loads, clamped at the root."""
    Y = np.linspace(0, PUB['b']/2, 2001); dy = Y[1]-Y[0]; k = np.interp(Y, y, M)*(Y < y[-1]+1.)/np.interp(Y, S['ym'], S['EIv']); th = np.cumsum(k)*dy; tw = np.cumsum(np.interp(Y, y, T)/np.interp(Y, S['ym'], S['GJ']))*dy; c = chord(Y); s = np.interp(Y, y, M)/(.85*NOM['tc']*c*NOM['box_w']*c*np.interp(Y, S['ym'], S['teq']))
    from vac.beamfe import Frame
    F = Frame(); yr = np.linspace(0, PUB['b']/2, NR+1); n = [F.node((0, v, 0)) for v in yr]; wm = np.interp(yr, S['ym'], S['wm']/S['dy'])*np.gradient(yr); wm[0] /= 2; wm[-1] /= 2
    for a, b, v in zip(n, n[1:], (yr[1:]+yr[:-1])/2): F.beam(a, b, 5e8, *[float(np.interp(v, S['ym'], S[q])) for q in ('EIv', 'EIh', 'GJ')])
    for i, m in zip(n[1:], wm[1:]): F.lump(i, float(m), None, np.diag([0, m*(.5*NOM['box_w']*chord(yr[i]))**2, m*(.5*NOM['box_w']*chord(yr[i]))**2])) 
    K, M_ = F.assemble(); from scipy.linalg import eigh; j = np.arange(6, len(K)); w = eigh(K[np.ix_(j, j)], M_[np.ix_(j, j)]+1e-9*np.eye(len(j)), eigvals_only=True); hz = np.sqrt(np.abs(w))/2/np.pi
    return dict(tip=float(th.sum()*dy), twist=float(np.degrees(tw[-1])), y=Y, s=s, hz=[float(v) for v in hz[:6]])


if __name__ == '__main__':
    exe = os.path.abspath(sys.argv[1]); ac.use_phase4_sizing(); A = json.load(open('results/loads.json')); S = size_wing(NOM); y = np.r_[A['y'], PUB['b']/2]; M = np.r_[A['bending']['max'], 0.]; T = np.r_[A['torsion']['min'], 0.]
    F1, F2 = run(exe, S, y, M, T), run(exe, S, y, M, T, 2, '_fine'); B = beam(S, y, M, T); out = dict(solver='MYSTRAN', fe=F1, fine=F2, beam=dict(tip=B['tip'], twist=B['twist'], hz=B['hz'], stress=[[q[0], float(np.interp(q[0], B['y'], B['s']))] for q in F1['stress']]))
    out['stress_ratio'] = [[q[0], -q[1]/float(np.interp(q[0], B['y'], B['s']))] for q in F2['stress']]; json.dump(out, open('results/fem.json', 'w'), indent=1)
    print('elements', F1['elements'], F2['elements']); print('tip deflection m', F1['tip'], F2['tip'], B['tip']); print('tip twist deg', F1['twist'], F2['twist'], B['twist']); print('Hz', np.round(F1['hz'], 2), np.round(F2['hz'], 2), np.round(B['hz'], 2)); print('upper skin FE / beam', np.round(out['stress_ratio'], 2).tolist())
