"""23.427(a) and (c): tailplane and fin loaded together, one flight condition at a time. The lattice holds wing, tailplane and fin, so the tailplane roll that sideslip and rudder cause comes from the same solution. A few seconds.
Rigid surfaces, slopes at Mach 0.3 as in script 10, gust loads scaled to the 23.443 formula. No propeller swirl on the fin."""
import json, runpy, numpy as np
from vac.loads import *
T2 = runpy.run_path('scripts/32_tail_strength.py', run_name='lib'); box = T2['box']
TE, FC, A = (json.load(open(f'results/{f}.json')) for f in ('tail_engine', 'flaps_controls', 'loads')); L = Loads(NOM, cases(NOM)['A4 MTOW, full fuel']); g = L.g; Q = L.Q(.3); X = g['offset_l']; VA, VC, VD = (A['speeds'][k]*KT for k in ('VA', 'VC', 'VD')); q = lambda V: .5*1.225*V*V
fin, ht = g['surf'] == 'vtp', np.char.startswith(g['surf'], 'htp'); z0 = X[fin][:, 2].min()-.5*np.diff(np.unique(np.round(X[fin][:, 2], 4)))[0]; aF, aH = L.A*L.v*fin, L.A*g['N'][:, 2]*ht
def unit(w): cp = Q@w; return dict(side=float(aF@cp), bend=float((aF*(X[:, 2]-z0))@cp), roll=float((aH*X[:, 1])@cp), lift=float(aH@cp))      # per unit q: fin force, its moment about the fin root, tailplane roll and lift
b, r = unit(L.v*1.), unit(L.rud*1.); s = np.sign(b['side']); b = {k: v*s for k, v in b.items()}; s = np.sign(r['side']); r = {k: v*s for k, v in r.items()}
zt = X[ht][:, 2].mean(); lev = lambda V: [t[6] for t in A['tail'] if t[0] == 'Level' and abs(t[3]*KT-V) < 6]; one = lambda V: max(lev(V), key=abs); out = {}
def case(name, u, qv, V, why): f = {k: v*qv for k, v in u.items()}; M = f['bend']+f['roll']; out[name] = dict(V=V/KT, fin_side=f['side'], fin_bending=f['bend'], tail_roll=f['roll'], fin_root=M, tail_vertical=one(V), rule=why, **{k: v for k, v in box(PUB['cvr'], 1.6e-3, abs(M)).items() if k in ('margin', 'plate_needed_mm')}, margin_design_plate=box(PUB['cvr'], 2.4e-3, abs(M))['margin'])
case('rudder kick', r, q(VA)*np.radians(25), VA, '23.441(a)(1)')
case('15 degrees of yaw', b, q(VA)*np.radians(15), VA, '23.441(a)(3)')
gu = TE['fin_gust_case']; case('lateral gust', b, gu[0]/b['side'], gu[3]*KT, '23.443'); ss = FC['sideslip'][-1]; case('commuter sideslip, estimate', b, q(VD)*np.radians(ss['beta']), VD, '23.441(b)')
un = T2['roll']; M = abs(un); out['full elevator, 100/80'] = dict(V=VA/KT, fin_side=0., fin_bending=0., tail_roll=M, fin_root=M, tail_vertical=TE['design_tail']['down']*(1+TE['design_tail']['other_side_percent']/100)/2, rule='23.427(b) split', **{k: v for k, v in box(PUB['cvr'], 1.6e-3, M).items() if k in ('margin', 'plate_needed_mm')}, margin_design_plate=box(PUB['cvr'], 2.4e-3, M)['margin'])
# 23.427(a) slipstream: the slipstream edge grazes the tailplane, so the bound below puts one side fully inside it at take-off power (momentum theory), the other side outside
ze, R, ye = L.X[L.node['engR'][0], 2], 2.361/2, NOM['y_eng']; T = 850*745.7*.8/VA; w = (-VA+np.sqrt(VA**2+2*T/(1.225*np.pi*R**2)))/2; k = (1+2*w/VA)**2-1; rc = R*np.sqrt((VA+w)/(VA+2*w)); hb = PUB['bt']/2; part = max(0., min(hb, ye+rc)-max(0., ye-rc))/hb; side = -TE['design_tail']['down']/2*(1+k*part); Mt = side*T2['ah'] ; side0 = -TE['design_tail']['down']/2; bx = box(PUB['ctr'], 2.4e-3, Mt)
out['slipstream bound'] = dict(V=VA/KT, slipstream_ms=2*w, q_rise=k, span_share=part, clearance_m=float(zt-ze-rc), tailplane_side=side, tailplane_root=Mt, extra_roll=(side+TE['design_tail']['down']/2)*T2['ah'], margin_design_plate=bx['margin'], plate_needed_mm=bx['plate_needed_mm'])
TE_P = {n: json.load(open('results/control_system.json'))['system'][n]['pilot_limit_Nm'] for n in ('elevator', 'rudder')}; rh = {n: 1.25*TE_P[n]/(json.load(open('results/control_system.json'))['system'][n]['hinge125_Nm']) for n in TE_P}
gt = -TE['gust_tail']['down'][0]/2*T2['ah']; out['without balance or tabs'] = dict(rudder_deg=25*rh['rudder'], rudder_kick=TE['fin']['rudder kick at VA']*rh['rudder'], sideslip_fin=ss['fin']*rh['rudder'], tailplane_gust_margin=box(PUB['ctr'], 1.4e-3, gt)['margin'])
out['tail_root'] = [dict(plate_mm=t, basic=box(PUB['ctr'], t/1e3, side0*T2['ah'])['margin'], with_slipstream=box(PUB['ctr'], t/1e3, Mt)['margin'], fin_estimate=box(PUB['cvr'], t/1e3, out['commuter sideslip, estimate']['fin_root'])['margin']) for t in (1.4, 1.8, 2.2, 2.4)]
Mg = gt+out['lateral gust']['tail_roll']/2; out['lateral and largest vertical gust'] = dict(tailplane_root=Mg, elevator_case=side0*T2['ah'], governs=bool(Mg > side0*T2['ah']))
[print(k_, v) for k_, v in out.items()]; json.dump(out, open('results/tail_combined.json', 'w'), indent=1)
