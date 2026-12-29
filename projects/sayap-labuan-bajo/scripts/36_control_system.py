"""Control system and hinge loads: 23.393, 23.395, 23.397, 23.399, 23.415. A few seconds after the lattice is built.
Assumed gearing: column 0.20 m for 25 degrees of elevator, pedal 0.08 m for 25 degrees of rudder, wheel 90 degrees for 20 degrees of aileron, wheel diameter 0.36 m."""
import json, numpy as np
from vac import aircraft as ac; ac.use_phase4_sizing()
from vac.aircraft import *; from vac import controls as ct
FC = json.load(open('results/flaps_controls.json'))['surfaces']; LBF, LB = 4.4482216, 2.2046226; W = PUB['mtow']*LB; D = .36; out = {}
k = 1+.35*(W-5000)/(19000-5000); out['weight_factor'] = k                                                   # commuter, linear from 5,000 to 19,000 lb
P = dict(elevator=(200*k, 100), rudder=(200*k, 150), aileron=(50*k*D/.0254, 40*D/.0254)); out['pilot'] = dict(elevator_lbf=P['elevator'], rudder_lbf=P['rudder'], aileron_wheel_inlbf=P['aileron'])
Mmax = dict(elevator=P['elevator'][0]*LBF*.20/np.radians(25), rudder=P['rudder'][0]*LBF*.08/np.radians(25), aileron=P['aileron'][0]*LBF*.0254*np.radians(90)/np.radians(20))      # hinge moment that the largest pilot force can hold, linear gearing without boost
need = {n: max(v['hinge125'] for q, v in FC.items() if q.startswith(n)) for n in P}; two = dict(elevator=1, rudder=1, aileron=2)
out['system'] = {n: dict(hinge125_Nm=need[n]*two[n], pilot_limit_Nm=float(Mmax[n]), design_Nm=float(min(need[n]*two[n], Mmax[n])), share=float(Mmax[n]/(need[n]*two[n])), dual_75pct_Nm=float(.75*min(need[n]*two[n], Mmax[n])), both_pilots_Nm=float(1.5*min(need[n]*two[n], Mmax[n]))) for n in P}
m = ct.Free(dict(NOM, k_mount=.6), cases(NOM)['A4 MTOW, full fuel'], 0., n=20, ctl=dict(aileronR=(3.25, 1.), elevator=(3.25, 1.), rudder=(3.25, 1.))).info; bal = ct.MASS['cg']/ct.MASS['balance_arm']
out['hinge_line'] = {n: dict(mass_kg=float(m[q]['mass']*(1+bal)), K=K, load_N=float(K*G0*m[q]['mass']*(1+bal))) for n, q, K in (('aileron', 'aileronR', 12), ('elevator', 'elevator', 12), ('rudder', 'rudder', 24))}
ws = W/(PUB['S']*10.7639); V = min(88., 14.6*np.sqrt(ws)+14.6); q = .5*.0023769*V*V; g = ct.lattice(); out['ground_gust'] = dict(V_fps=float(V), q_psf=float(q))
for n, s, K in (('aileron', 'aileronR', .75), ('elevator', 'elevator', .75), ('rudder', 'rudder', .75)):
    st = ct.rows(g, s)[3]; S = sum(c*dy for _, c, dy, _ in st)*10.7639; c = sum(c*c*dy for _, c, dy, _ in st)/sum(c*dy for _, c, dy, _ in st)*3.28084; out['ground_gust'][n] = dict(area_ft2=float(S), chord_ft=float(c), hinge_Nm=float(K*c*S*q*1.3558179))
out['wheel_tangential_lbf'] = 1.25*P['aileron'][0]/(D/.0254); json.dump(out, open('results/control_system.json', 'w'), indent=1); print(json.dumps(out, indent=1))
