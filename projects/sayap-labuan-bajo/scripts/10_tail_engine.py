"""Phase 4: tailplane, fin and engine-mount loads by the Part 23 formulas, with lattice slopes. Output in newtons."""
import json, numpy as np
from vac.loads import *
R = json.load(open('results/loads.json')); L = Loads(NOM, cases(NOM)['A4 MTOW, full fuel']); g = L.g; Q = L.Q(.3); LB_N = 4.4482216
vb = lambda W, h: min(VC, np.sqrt(2*W*G0/(1.225*PUB['S']*NOM['clmax'])*(1+gust_formula(W, h, VC, 50, 5.875))))      # 23.335(d), same as the wing loads
sp = R['speeds']; VA, VC, VD = (sp[k]*KT for k in ('VA', 'VC', 'VD')); qd = lambda V: .5*1.225*V*V; NP = R['nlim'][0]; out = {}
aH = L.A*L.h*g['N'][:, 2]; aF = L.A*L.v; slope_t = float(aH@(Q@(L.wa*L.h)))/PUB['St']; slope_down = float(aH@(Q@L.wa))/PUB['St']; de = 1-slope_down/slope_t; ce = float(aH@(Q@L.ele)); av = abs(float(aF@(Q@(L.v*1.))))/PUB['Sv']; cr = abs(float(aF@(Q@L.rud)))
xt = float((aH*g['offset_l'][:, 0]*(Q@(L.wa*L.h))).sum()/(aH@(Q@(L.wa*L.h)))); xv = float((aF*g['offset_l'][:, 0]*(Q@(L.v*1.))).sum()/(aF@(Q@(L.v*1.)))); out['slopes'] = dict(a_t=slope_t, downwash=de, a_v=av, l_t=xt-L.cg[0], l_v=xv-L.cg[0]); print(out['slopes'])
B = R['tail']; bal = [(b[6], b) for b in B if b[0].startswith('Manoeuvre') or b[0] == 'Level']; hi, lo = max(bal), min(bal); out['balancing'] = dict(up=hi[0], up_case=hi[1], down=lo[0], down_case=lo[1])
# 23.423(a): full elevator at VA from level flight; stops assumed 25 deg up, 15 deg down
l1 = [b for b in B if b[0] == 'Level']; near = lambda V: min(abs(b[3]*KT-V) for b in l1)
lev = lambda V: [b for b in l1 if abs(b[3]*KT-V) < near(V)+.5]
bA = [b for b in B if b[0] == 'Level']; f = qd(VA)*ce; lv = [b[6]-0*b[3] for b in lev(VA)]; out['elevator_VA'] = dict(up=max(lv)+f*np.radians(15), down=min(lv)-f*np.radians(25))
# 23.423(b): checked manoeuvre, V above VA
z = []
for b in B:
    if b[3] < sp['VA']-.5 or b[0] not in ('Level', 'Manoeuvre +'): continue
    case = Loads if 0 else None; W = b[2]; Iyy = 65e3+(W-5079)*5.5; th = 39*NP/b[3]*(NP-1.5); inc = Iyy*th/out['slopes']['l_t']; z.append((b[6]-inc, 'nose-up', b[:6]) if b[0] == 'Level' else (b[6]+inc, 'nose-down', b[:6]))
out['checked'] = dict(up=max(z, key=lambda q: q[0]), down=min(z, key=lambda q: q[0]))
# 23.425(d)
S = PUB['St']*10.7639; z = []
for b in l1:
    W, V, h = b[2], b[3], b[4]; U = 66 if abs(V-sp['VC']) > 1 and V < sp['VC'] else 50 if abs(V-sp['VC']) < 1 else 25; rho = atmos(h)[0]*.00194032; ws = W*2.2046226/(PUB['S']*10.7639); mu = 2*ws/(rho*PUB['S']/PUB['b']*3.28084*5.875*32.174); kg = .88*mu/(5.3+mu); d = kg*U*V*slope_t*S/498*(1-de)*LB_N; z += [(b[6]+d, b[:6]), (b[6]-d, b[:6])]
out['gust_tail'] = dict(up=max(z, key=lambda q: q[0]), down=min(z, key=lambda q: q[0]))
al = [out['balancing'], out['elevator_VA'], out['checked'], out['gust_tail']]; val = lambda q: q[0] if isinstance(q, tuple) else q; up, dn = max(val(a['up']) for a in al), min(val(a['down']) for a in al); pct = min(80., 100-10*(NP-1)); out['design_tail'] = dict(up=up, down=dn, other_side_percent=pct)
for k in ('balancing', 'elevator_VA', 'checked', 'gust_tail'): print(k, 'up %.1f kN' % (val(out[k]['up'])/1e3), 'down %.1f kN' % (val(out[k]['down'])/1e3))
print('design', out['design_tail'])
# fin, 23.441 and 23.443
lv_, Sv = out['slopes']['l_v'], PUB['Sv']; dr = np.radians(25); qA = qd(VA); fin = {'rudder kick at VA': qA*cr*dr, 'overswing 22.5 deg at VA': abs(-qA*av*Sv*np.radians(22.5)+qA*cr*dr), '15 deg sideslip, rudder neutral': qA*av*Sv*np.radians(15)}
z = []
for W, Izz in ((5079, 79770.), (6379, 96861.), (7030, 106214.), (7030, 107438.)):
    for h in (0., 1829., 3658., 6096.):
        for V, U in ((VC, 50), (VD, 25), (vb(W, h), 66)):
            K2 = Izz/W*10.7639; ct = PUB['Sv']/PUB['bv']*3.28084; rho = atmos(h)[0]*.00194032; mu = 2*W*2.2046226/(rho*ct*32.174*av*Sv*10.7639)*K2/(lv_*3.28084)**2; kg = .88*mu/(5.3+mu); z.append((kg*U*V/KT*av*Sv*10.7639/498*LB_N, W, h, V/KT, U))
fin['lateral gust'] = max(z)[0]; out['fin'] = fin; out['fin_gust_case'] = max(z); print({k: round(v/1e3, 1) for k, v in fin.items()}, max(z)); # the commuter sideslip case 23.441(b) is in 31_flaps_controls.py
# engine mount: PT6A-42, 850 shp at 2000 rpm
om = 2000*2*np.pi/60; T = 850*745.7/om; m, D = NOM['m_eng'], 2.361; Ip = 75*(.27*D)**2; n = NP; ng = 1+max(R['gust']['dyn']); thr = .85*850*745.7/(140*KT)
e = {'takeoff torque + 75% of A': dict(torque=1.25*T, vertical=.75*n*m*G0), 'continuous torque + A': dict(torque=1.25*T, vertical=n*m*G0), 'propeller malfunction, 1 g': dict(torque=1.25*1.6*T, vertical=m*G0), 'side load': dict(side=max(1.33, n/3)*m*G0), 'gyroscopic, n = 2.5': dict(pitch_moment=Ip*om*2.5, yaw_moment=Ip*om*1.0, vertical=2.5*m*G0, thrust=thr), 'gust (dynamic)': dict(vertical=ng*m*G0)}
out['engine'] = e; out['engine_basis'] = dict(torque=T, polar_inertia=Ip); [print(k, {a: round(b) for a, b in v.items()}) for k, v in e.items()]
json.dump(out, open('results/tail_engine.json', 'w'), indent=1, default=float)
