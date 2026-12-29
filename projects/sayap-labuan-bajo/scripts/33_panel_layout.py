"""A stringer layout that can be built, its margins for three end fixities, and one bay checked by linear buckling in MYSTRAN.
Usage: PYTHONPATH=. python scripts/33_panel_layout.py [path to mystran]"""
import json, os, re, subprocess, sys, numpy as np
from vac import aircraft as ac, panel as pn; ac.use_phase4_sizing(); from vac.aircraft import *
sys.path.insert(0, 'fem'); from wingbox import card
BAYS, H0, H1, RIB = 21, .024, .012, .250                                             # stringer bays across the box at every station; height at the root and at the tip; rib pitch
P_ = json.load(open('results/panel_layout.json')) if os.path.exists('results/panel_layout.json') else {}; TW = tuple(map(np.array, P_['twist'])) if 'twist' in P_ else (np.array([.1, 1.]), np.ones(2))
CLAMP = P_.get('clamp', 1.)                                                             # shell result with clamped ends (fixity 4) over this rule; blended in with the half-wave length
def twist(fix, rib=RIB):
    """Elastic stress of the stringer that also twists, over Euler. It falls with length, so it is read at the half-wave length that the fixity leaves, rib/sqrt(fixity)."""
    return np.interp(rib/np.sqrt(fix), *TW)*(1-(1-CLAMP)*2*(1-1/np.sqrt(fix)))
L = json.load(open('results/loads.json')); y = np.array(L['y'])[:15]; S_ = size_wing(NOM); t = np.interp(y, S_['ym'], S_['teq']); M = np.array(L['bending']['max'])[:15]; c = chord(y); sig = 1.5*M/(.85*NOM['tc']*c*NOM['box_w']*c*t); b = NOM['box_w']*c/BAYS; h = np.minimum(np.interp(y, [0, 9.75], [H0, H1]), (1-pn.SHARE)*t*b/2/(pn.T_MIN*1.0001))      # never thinner than 0.8 mm
def allow(fix, rib=RIB, k=None, scatter=1.):
    old = pn.FIX; pn.FIX = fix; r = [pn.panel(ti, bi, hi, rib=rib, kcol=min(1., twist(fix, rib)*scatter) if k is None else k) for ti, bi, hi in zip(t, b, h)]; pn.FIX = old; return np.array([q[0] for q in r]), r
def with_shear(a):
    T = np.maximum(np.abs(L['torsion']['min']), np.abs(L['torsion']['max']))[:15]; tsk = pn.SHARE*t; tau = 1.5*T/(2*.85*NOM['tc']*c*NOM['box_w']*c)/tsk; tcr = 4.8*pn.E*(tsk/b)**2; Rs = tau/np.minimum(tcr, 270e6); Rc = sig/a; return 2/(Rc+np.sqrt(Rc**2+4*Rs**2))-1
def bay(solver, Lp, i=8, clamp=False):
    """Five stringer bays of station i, length Lp, ends pinned, uniform end load. Returns the lowest buckling stresses and Euler's value for the same section."""
    _, d = pn.panel(t[i], b[i], h[i]); n = 5; fl, ts, tz = .5*h[i], pn.SHARE*t[i], d['t']; NX, NB, NW = 40, 6, 4; B = [card('MAT1', 1, pn.E, '', .33, 0.), card('PSHELL', 1, 1, float(ts), 1, '', 1), card('PSHELL', 2, 1, float(tz), 1, '', 1), card('PSHELL', 3, 1, float(ts+tz*fl/(b[i]/NB)), 1, '', 1)]; g = {}; k = 0
    def node(x, yy, z):
        nonlocal k
        q = (round(x, 6), round(yy, 6), round(z, 6))
        if q not in g: k += 1; g[q] = k; B.append(card('GRID', k, '', float(x), float(yy), float(z)))
        return g[q]
    X = np.linspace(0, Lp, NX+1); W = n*b[i]; ed = 0; strips = []
    for j in range(n*NB): strips.append(((j*b[i]/NB, 0.), ((j+1)*b[i]/NB, 0.), 3 if j % NB == NB//2 else 1))
    for s in range(n):                                                            # a Z stringer in the middle of each bay
        y0 = (s*NB+NB//2)*b[i]/NB
        strips += [((y0, h[i]*q/NW), (y0, h[i]*(q+1)/NW), 2) for q in range(NW)]+[((y0-fl*(q+1)/2, h[i]), (y0-fl*q/2, h[i]), 2) for q in range(2)]
    F = {}                                                                        # the attached flange lies on the skin and is added to it as thickness
    for (ya, za), (yb, zb), pid in strips:
        le, th = np.hypot(yb-ya, zb-za), {1: ts, 2: tz, 3: ts+tz*fl/(b[i]/NB)}[pid]
        for q in range(NX): ed += 1; B.append(card('CQUAD4', ed, pid, node(X[q], ya, za), node(X[q+1], ya, za), node(X[q+1], yb, zb), node(X[q], yb, zb)))
        for x, sg in ((0., 1.), (Lp, -1.)):
            for yy, z in ((ya, za), (yb, zb)): p = node(x, yy, z); F[p] = F.get(p, 0)+sg*le*th/2*1e6
    B += [card('FORCE', 1, p, 0, 1., float(v), 0., 0.) for p, v in F.items()]
    ends = [p for (x, yy, z), p in g.items() if x in (0., round(Lp, 6))]; B += [card('SPC1', 1, 35 if clamp else 3, *ends[q:q+5]) for q in range(0, len(ends), 5)]; side = [p for (x, yy, z), p in g.items() if abs(z) < 1e-9 and (abs(yy) < 1e-6 or abs(yy-W) < 1e-6)]; B += [card('SPC1', 1, 46, *side[q:q+5]) for q in range(0, len(side), 5)]; B += [card('SPC1', 1, 2, node(x, (n//2*NB+NB//2)*b[i]/NB, 0.)) for x in (0., Lp)]; mid = [p for (x, yy, z), p in g.items() if abs(x-Lp/2) < 1e-6]; B += [card('SPC1', 1, 1, *mid[q:q+5]) for q in range(0, len(mid), 5)]
    os.makedirs('fem/run', exist_ok=True); open('fem/run/panel.bdf', 'w').write('SOL 105\nCEND\nTITLE = PANEL BAY\nSPC = 1\nSUBCASE 1\nLOAD = 1\nSUBCASE 2\nMETHOD = 1\nBEGIN BULK\n'+card('PARAM', 'AUTOSPC', 'YES')+card('EIGRL', 1, '', '', 4)+''.join(B)+'ENDDATA\n'); r = subprocess.run([os.path.abspath(solver), 'panel.bdf'], cwd='fem/run', capture_output=True, text=True); f06 = open('fem/run/panel.F06').read(); j = f06.find('R E A L   E I G E N V A L U E S'); ev = [float(l.split()[2]) for l in f06[j:].splitlines()[3:16] if len(l.split()) == 3 and l.split()[0].isdigit()]
    A, zb = ts*b[i], 0.; As = (t[i]-ts)*b[i]; zc = As*(h[i]/2+ts/2)/(A+As); I_ = As*(h[i]/2+ts/2-zc)**2+tz*h[i]**3/12+2*fl*tz*(h[i]/2)**2+A*zc**2; eul = np.pi**2*pn.E*I_/(A+As)/Lp**2
    return dict(length_mm=Lp*1e3, y=float(y[i]), pitch_mm=float(b[i]*1e3), height_mm=float(h[i]*1e3), skin_mm=float(ts*1e3), gauge_mm=float(tz*1e3), mystran_MPa=ev, euler_MPa=float(eul/1e6), skin_local_MPa=float(3.62*pn.E*(ts/b[i])**2/1e6), elements=ed, k=ev[0]/float(eul/1e6))
if __name__ == '__main__':
    out = dict(bays=BAYS, height_mm=(h*1e3).tolist(), y=y.tolist(), pitch_mm=(b*1e3).tolist(), stress=(sig/1e6).tolist())
    if len(sys.argv) > 1:                                                             # the shell runs come first, the margins use them
        B_ = [bay(sys.argv[1], q) for q in (.125, .165, .204, .25, .306)]; TW = (np.array([q['length_mm']/1e3 for q in B_]), np.array([min(1., q['k']) for q in B_])); CLAMP = 1.; q4 = bay(sys.argv[1], RIB, clamp=True); CLAMP = min(1., q4['mystran_MPa'][0]/(4*q4['euler_MPa']*float(np.interp(RIB/2, *TW)))); out['clamped_bay'] = dict(length_mm=RIB*1e3, mystran_MPa=q4['mystran_MPa'], rule_MPa=4*q4['euler_MPa']*float(np.interp(RIB/2, *TW))); out['twist'] = [TW[0].tolist(), TW[1].tolist()]; out['shell'] = B_; out['spanwise_k'] = [[float(y[j]), bay(sys.argv[1], RIB, j)['k']] for j in (0, 4, 8, 12)]
        keep = t, b, h; _, d = pn.best(2.4e-3, rib=RIB, kcol=float(twist(1.5))); t, b, h = [np.full(15, v) for v in (2.4e-3, d['pitch'], d['height'])]; q = bay(sys.argv[1], RIB/np.sqrt(1.5)); t, b, h = keep; out['tail_bay'] = dict({k: q[k] for k in ('length_mm', 'pitch_mm', 'height_mm', 'skin_mm', 'gauge_mm', 'mystran_MPa', 'euler_MPa', 'k')}, plate_mm=2.4)          # best 2.4 mm panel for the tail boxes
    else: old = json.load(open('results/panel_layout.json')); out.update({k: old[k] for k in ('twist', 'shell', 'spanwise_k', 'tail_bay', 'clamped_bay')})
    out['clamp'] = CLAMP
    for f in (1., 1.5, 2.): a, r = allow(f); m = a/sig-1; j = int(m.argmin()); out[f'margin_fix_{f}'] = m.tolist(); out[f'with_shear_fix_{f}'] = with_shear(a).tolist(); print('fixity', f, 'twist factor %.2f' % twist(f), 'lowest margin %.3f at y = %.2f' % (m[j], y[j]), 'with skin shear %.3f' % min(out[f'with_shear_fix_{f}']), 'gauge %.2f to %.2f mm' % (min(q[1]['t'] for q in r)*1e3, max(q[1]['t'] for q in r)*1e3))
    out['margin_with_shear'] = out['with_shear_fix_1.5']; out['pinned_with_shear'] = out['with_shear_fix_1.0']; out['margin_formula_only'] = (allow(1.5, k=1.)[0]/sig-1).tolist(); out['kcol'] = float(twist(1.5)); print('formula alone', min(out['margin_formula_only']))
    json.dump(out, open('results/panel_layout.json', 'w'), indent=1)
