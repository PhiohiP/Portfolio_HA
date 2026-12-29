"""Read the N219 section contour from the STEP file (single planar face, B-spline edges) and reduce it to unit chord."""
import re, sys, json, numpy as np
import numpy as _n; _n.trapezoid = getattr(_n, "trapezoid", None) or _n.trapz
from scipy.interpolate import BSpline
t = open(sys.argv[1]).read(); E = {int(a): b.strip() for a, b in re.findall(r'#(\d+)=\s*(.*?);\s*\n', t, re.S)}
pt = lambda i: np.array([float(x) for x in re.search(r"\(([-\d.E+, ]+)\)", E[i][len('CARTESIAN_POINT'):]).group(1).split(',')])[:2]
loop = [int(x) for x in re.findall(r'#(\d+)', next(v for v in E.values() if v.startswith('EDGE_LOOP')))]; P = []
for o in loop:
    ec = int(re.findall(r'#(\d+)', E[o])[0]); v0, v1, c = map(int, re.findall(r'#(\d+)', E[ec])); s = E[c]
    if s.startswith('LINE'): q = np.array([pt(int(re.search(r'#(\d+)', E[v]).group(1))) for v in (v0, v1)])
    else:
        d = int(re.match(r"B_SPLINE_CURVE_WITH_KNOTS\('',(\d+)", s).group(1)); cp = np.array([pt(int(x)) for x in re.findall(r'#(\d+)', s)]); g = re.findall(r'\(([-\d.E+,]+)\)', s); m = [int(x) for x in g[-2].split(',')]; k = [float(x) for x in g[-1].split(',')]
        q = BSpline(np.repeat(k, m), cp, d)(np.linspace(k[0], k[-1], 200))
        a = pt(int(re.search(r'#(\d+)', E[v0]).group(1)))
        if np.linalg.norm(q[0]-a) > np.linalg.norm(q[-1]-a): q = q[::-1]
    P.append(q)
print('edge gaps', max(np.linalg.norm(P[i][-1]-P[(i+1) % len(P)][0]) for i in range(len(P)))); C = np.vstack(P)
te = C[C[:, 0] > C[:, 0].max()-.004].mean(0); le = C[np.argmax(((C-te)**2).sum(1))]; c = np.linalg.norm(te-le); a = np.arctan2(*(te-le)[::-1]); R = np.array([[np.cos(a), np.sin(a)], [-np.sin(a), np.cos(a)]]); U = (C-le)@R.T/c
i = np.argmin(U[:, 0]); U = np.roll(U, -i, 0); j = np.argmax(U[:, 0]); s1, s2 = U[:j+1], U[j:][::-1]; up, lo = (s1, s2) if s1[:, 1].mean() > s2[:, 1].mean() else (s2, s1)
x = .5*(1-np.cos(np.linspace(0, np.pi, 81))); f = lambda q: np.interp(x, np.maximum.accumulate(q[:, 0]), q[:, 1]); yu, yl = f(up), f(lo); th, cb = yu-yl, (yu+yl)/2
print('chord m', c, 'incidence deg', np.degrees(a), 'LE', le, 'TE', te); print('t/c %.4f at %.2f' % (th.max(), x[th.argmax()]), 'camber %.4f at %.2f' % (cb.max(), x[cb.argmax()]), 'TE thickness', th[-1])
# thin-aerofoil estimate
h = np.linspace(1e-3, np.pi-1e-3, 4000); X = .5*(1-np.cos(h)); dz = np.interp(X, x[1:-1], np.gradient(cb, x)[1:-1]); A0 = -np.trapezoid(dz, h)/np.pi; A1, A2 = (2/np.pi*np.trapezoid(dz*np.cos(k*h), h) for k in (1, 2)); print('thin aerofoil: alpha0 %.2f deg, cm c/4 %.4f' % (np.degrees(-(A0+A1/2)), np.pi/4*(A2-A1)))
np.savetxt('airfoil/n219_section.csv', np.c_[x, yu, yl], delimiter=',', header='x_c,upper,lower', comments='', fmt='%.5f')
for q in (0, .0125, .025, .05, .1, .2, .3, .4, .5, .6, .7, .8, .9, .95, 1.): print('%.4f %.5f %.5f' % (q, np.interp(q, x, yu), np.interp(q, x, yl)))
json.dump(dict(chord=c, incidence=float(np.degrees(a)), tc=th.max(), x_tc=x[th.argmax()], camber=cb.max(), cm_thin=np.pi/4*(A2-A1)), open('results/airfoil.json', 'w'), default=float)
