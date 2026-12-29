"""Recomputes one number or more from every solver, on a frozen wing, so that a changed equation shows up without rerunning the study.
`PYTHONPATH=. python tests/recompute.py` rewrites tests/pins.json. Do that only after a change you can explain, and say why in the commit."""
import json, numpy as np
from vac import aircraft as ac, water as wt, fatigue as ft, halfwing as hw, controls as ct, propeller as pr, panel as pn, ground as gr
from vac.aircraft import *; from vac.loads import *; from vac.hydro import Floats, verdict
F = lambda x: float(np.round(np.real(x), 12))


def freeze(): y = np.linspace(0, PUB['b']/2, 40); ac.M_ENV = (y, 450e3*(1-y/y[-1])**1.7); ac.PANEL = True; ac.FAT_KG = 0.


def values():
    keep = ac.M_ENV, ac.PANEL, ac.FAT_KG; freeze(); o = {}
    try:
        S = size_wing(NOM); o['box mass'] = F(S['box_mass']); o['plate at 0, 3, 6 m'] = [F(np.interp(v, S['ym'], S['teq'])*1e3) for v in (0., 3., 6.)]; o['GJ at 3 m'] = F(np.interp(3., S['ym'], S['GJ'])/1e6); o['EI at 3 m'] = F(np.interp(3., S['ym'], S['EIv'])/1e6)
        C = cases(NOM); L = Loads(NOM, C['A2 payload, no fuel']); w = [k for k, q in enumerate(L.names) if q[0] == 'WR']; root, eng = 3*w[0], 3*w[2]
        for n, V, h in ((1., 190, 0.), (3.04, 140, 3658.), (-1.22, 190, 0.), (0., 264, 6096.)): r = L.trim(V*KT, h, n); q = L.loads(r['F']); o[f'trim n={n} V={V} h={h:.0f}'] = [F(np.degrees(r['alpha'])), F(np.degrees(r['ele'])), *[F(v/1e3) for v in q[root:root+3]], *[F(v/1e3) for v in q[eng:eng+3]]]
        D = DynGust(L, 190*KT, 6096.); t, y, nz = D.run(12.5*PUB['S']/PUB['b'], 50); o['gust 20,000 ft'] = [F(nz.max()), F(nz.min()), *[F(v/1e3) for v in y.max(0)[root:root+3]], *[F(v/1e3) for v in y.min(0)[root:root+3]]]
        o['gust formula'] = [F(gust_formula(6397, h, 190*KT, 50, 5.875)) for h in (0., 3658., 6096.)]; o['air'] = [F(v) for h in (3658., 6096.) for v in atmos(h)]
        B = L.basis(.3); o['aileron roll moment and lift per q'] = [F(L.R[:, 3]@B['ail']), F(L.R[:, 2]@B['ail']), F(L.R[:, 3]@B['roll'])]
        o['water factors'] = [F(wt.nw(6940, 59)), F(wt.nw(6940, 59, 11)), F(wt.n_takeoff(7030, 68)), F(wt.k1(-3., -.35)), F(wt.k2(-4.))]; o['bottom pressure kPa'] = [F(v/1e3) for v in wt.pressures(-.01, 6940, 59, 68)]
        t, a, d, k = wt.impact(3470., 2., 36., 6.); o['impact'] = [F(a.max()), F(d[a.argmax()]), F(k), F(t[a.argmax()])]; o['sink for 4.16'] = F(wt.sink_for(4.16, 3470., 36., 6.))
        fu = Floats(nx=40, ny=8, nz=12); cu = fu.curve(7030, (-.35, 2.75), (2, 3), 4, heel=np.radians(np.arange(0., 21., 4.))); vu = verdict(cu); o['four compartments, two flooded'] = [F(vu['floats']), F(vu['max_arm'] if vu['max_arm'] is not None else -9.)]; vs = verdict([(np.radians(h_), g_, 0., 0.) for h_, g_ in ((0, -.9), (2, -.1), (4, .1), (6, .2), (8, .15))]); o['verdict on a made-up curve'] = [F(vs['heel']), F(vs['max_arm'])]
        o['drag factor at 2,000 kg'] = F(gr.k_drag(2000)); o['ground'] = [F(gr.k_drag(6940)), F(gr.sink(6940)), F(gr.stroke(3., 6940))]
        cyc = ft.flight_cycles(129., 48e6, 58e6, 58e6, 84e6, 70e6); o['fatigue damage per flight'] = {k: F(v*1e6) for k, v in ft.damage(cyc).items()}; o['once per flight MPa'] = F(ft.once_per_flight(129., 48e6, 58e6, 84e6)/1e6)
        o['cycles at 30 +- 30 MPa'] = F(ft.cycles_to_failure(30e6, 30e6)); a, N = ft.grow(cyc, 1.27e-3, .1, .0024); o['crack life, flights'] = F(N[-1]); o['critical crack mm'] = F(ft.critical(186.7e6, 90., .0024)*1e3)
        fl = Floats(nx=40, ny=8, nz=12); c = fl.curve(7030, (-.35+.154, 2.75), (6, 7), 10, heel=np.radians([0., 5., 10.]), foam=np.r_[np.zeros(8), .3, .7]); o['righting arm, 7 and 8 flooded'] = [F(q[1]) for q in c]; o['trim, 7 and 8 flooded'] = [F(v) if np.isscalar(v) else F(np.ravel(v)[0]) for v in c[1][:1]]
        c = fl.curve(7030, (-.35+.154, 2.75), (8, 9), 10, heel=np.radians([0., 5., 10.]), foam=np.r_[np.zeros(8), .3, .7]); o['righting arm, foam bays 9 and 10 flooded'] = [F(q[1]) for q in c]
        p0 = dict(NOM, k_mount=.6); A4 = C['A4 MTOW, full fuel']; A = {x: (3.25, .75) for x in ('aileronR', 'aileronL')}; m = ct.Free(p0, A4, 3658., ctl=A, n=40); o['flutter, aileron 75% balanced'] = F(m.first(lo=40., hi=200., tol=.05)[0]); M = m.m.M; o['aileron inertia coupling'] = F(np.linalg.eigvalsh(M)[0]); o['aileron row'] = F(np.abs(M[-1, :-2]).sum())
        i = 40; A = {x: (3.25, 0.) for x in ('aileronR', 'aileronL')}; m = ct.Free(p0, A4, 3658., ctl=A, n=40); w = np.sqrt(np.linalg.eigvals(np.linalg.solve(m.m.M, m.K0))); o['frequencies, unbalanced aileron'] = [F(v/2/np.pi) for v in sorted(w.real)[6:16]]
        k = pr.modal(120., np.c_[np.eye(6)], 1.225, rpm=2000.); o['propeller matrices'] = [F(np.abs(q).sum()) for q in k]+[F((q*np.arange(1, 37).reshape(6, 6)).sum()) for q in k]
        h, f, _ = hw.model(NOM, Ma=.3, fuel=0., engine=True, n=8); o['half wing'] = [F(f[0]), F(hw.first_instability(h, lo=200., what='flutter')[0])]
        o['panel allowable MPa'] = [F(v/1e6) for v in pn.allowable(np.array([1.8e-3, 2.5e-3, 4e-3]))]; o['panel detail'] = F(pn.panel(3e-3, .05, .024)[0]/1e6); o['panel with stringer twist'] = F(pn.panel(3e-3, .05, .024, kcol=.65)[0]/1e6)
    finally: ac.M_ENV, ac.PANEL, ac.FAT_KG = keep
    return o


if __name__ == '__main__': json.dump(values(), open('tests/pins.json', 'w'), indent=1); print(open('tests/pins.json').read())
