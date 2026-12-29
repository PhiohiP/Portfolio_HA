"""Flaps-down loads (23.345, with the flap cases of 23.421, 23.425 and 23.443) and air loads on the control surfaces (23.391, 23.455, hinge moments for 23.395). About 1 minute.
Assumed: plain slotted-flap stand-in at 25% chord from 11 to 62% span, 35 degrees with 0.5 effectiveness; hinge lines as in vac/controls.py; travels as in LOADS.md."""
import json, numpy as np
from vac import aircraft as ac; ac.use_phase4_sizing()
from vac.loads import *; from vac import controls as ct
A = json.load(open('results/loads.json')); TE = json.load(open('results/tail_engine.json')); sp = A['speeds']; VA, VC, VD = (sp[k]*KT for k in ('VA', 'VC', 'VD')); NP = A['nlim'][0]; C = cases(NOM); out = {}; LBF, FT2, FPS_ = 4.4482216, 10.7639, .3048
VSF = 59.; FLAP, EFF = np.radians(35.), .5; vs1 = lambda W: float(np.sqrt(2*W*G0/(1.225*PUB['S']*NOM['clmax']))/KT); rows = []
def with_flap(L, d):
    e, i = np.abs(L.g['eta']), np.zeros(L.g['n']); nw = NCL['win']; i[L.w] = (np.arange(L.w.sum()) % nw+.5)/nw; return np.where(L.w & (i > .75) & (e > .11) & (e < .62), d, 0.)
for cn in C:
    for cg in (.18, .32):
        L = Loads(dict(NOM, x_cg=cg), C[cn]); W = L.W; VF = max(1.4*vs1(W), 1.8*VSF)*KT; fl = with_flap(L, FLAP*EFF); aH = L.A*L.h*L.g['N'][:, 2]; ix = [3*k for k, q in enumerate(L.names) if q[0] == 'WR']
        for tag, V, n in (('2 g', VF, 2.), ('0 g', VF, 0.), ('level', VF, 1.), ('head-on gust 25 ft/s, 1 g', VF+25*FPS_, 1.)):
            Ma = V/atmos(0.)[1]; B = L.basis(Ma); keep = B['base']; B['base'] = keep+L.nodal(L.Q(round(Ma, 2))@fl); r = L.trim(V, 0., n); B['base'] = keep; q = L.loads(r['F']); wq = G0*(n-1)/r['Vt'] if n else 0.; xl = L.g['offset_j'][:, 0]-L.cg[0]
            cp = L.Q(round(Ma, 2))@(L.wa*r['alpha']+L.ele*r['ele']+L.inc*L.wa+fl+L.wa*xl*wq/r['Vt']+(L.D1@L.P)@r['x'][2:]); rows.append(dict(case=cn, cg=cg, cond=tag, V=V/KT, n=n, M=float(q[ix[0]+1]), T=float(q[ix[0]+2]), Sz=float(q[ix[0]]), tail=float(aH@cp)*r['q'], flap=float(((L.A*np.where(L.w, L.g['N'][:, 2], 0.)*cp)[(fl > 0) & (L.g['offset_l'][:, 1] > 0)]).sum()*r['q']), ele=float(np.degrees(r['ele']))))
        k = gust_formula(W, 0., VF, 25, 5.875); m = {x['cond']: x for x in rows[-4:]}; g = m['2 g']['M']-m['level']['M']; dt = m['2 g']['tail']-m['level']['tail']; s = TE['slopes']; ws = W*2.2046226/(PUB['S']*FT2); mu = 2*ws/(.0023769*PUB['S']/PUB['b']*3.28084*5.875*32.174); kg = .88*mu/(5.3+mu); d = kg*25*VF/KT*s['a_t']*PUB['St']*FT2/498*(1-s['downwash'])*LBF
        rows += [dict(case=cn, cg=cg, cond=f'gust {sg*25:+d} ft/s', V=VF/KT, n=1+sg*k, M=m['level']['M']+sg*k*g, T=m['level']['T'], Sz=0., tail=m['level']['tail']+sg*d, ele=0.) for sg in (1, -1)]
top = max(rows, key=lambda r: r['M']); lo = min(rows, key=lambda r: r['T']); out['flap'] = dict(rows=rows, VF=[min(r['V'] for r in rows if r['cond'] == '2 g'), max(r['V'] for r in rows if r['cond'] == '2 g')], top=top, torsion=lo, clean_M=A['bending']['max'][0], clean_T=A['torsion']['min'][0], tail=[max(r['tail'] for r in rows), min(r['tail'] for r in rows)])
# 23.345(d): flap load with the head-on gust and the slipstream of 75% continuous power acting together. Slipstream speed from momentum theory, on the part of the flap behind the propeller.
P_, D_ = .75*850*745.7*.8, 2.361; VF_ = out['flap']['VF'][1]*KT; T_ = P_/VF_; w_ = (-VF_+np.sqrt(VF_**2+2*T_/(1.225*np.pi*D_**2/4)))/2; share = D_/((.62-.11)*PUB['b']/2); q0 = VF_**2; fac = (share*(VF_+2*w_+25*FPS_)**2+(1-share)*(VF_+25*FPS_)**2)/q0; T2 = P_/.75/VF_; w2 = (-VF_+np.sqrt(VF_**2+2*T2/(1.225*np.pi*D_**2/4)))/2; to = (share*(VF_+2*w2)**2+(1-share)*VF_**2)/q0; one = max(r['flap'] for r in rows if r['cond'] == 'level'); two = max(r['flap'] for r in rows if r['cond'] == '2 g'); cf = .25*chord(.365*PUB['b']/2)
out['flap'].update(slipstream=float(2*w_), slip_share=float(share), flap_load=dict(level=one, two_g=two, gust_and_slipstream=one*fac, takeoff_power=one*to), flap_hinge=float(max(two, one*fac)*.25*cf)); print('flap load N, one side', out['flap']['flap_load'], 'slipstream m/s', 2*w_, 'share', share, 'moment about the flap leading edge Nm, load at quarter chord', out['flap']['flap_hinge'])
print('flap: VF', out['flap']['VF'], '\n top M', top, '\n nose-down T', lo, '\n tail', out['flap']['tail'], 'clean', out['flap']['clean_M'], out['flap']['clean_T'])
s = TE['slopes']; VF = out['flap']['VF'][1]*KT; W, Izz, l = 7030, 107438., s['l_v']; ct_ = PUB['Sv']/PUB['bv']*3.28084; mu = 2*W*2.2046226/(.0023769*ct_*32.174*s['a_v']*PUB['Sv']*FT2)*(Izz/W*10.7639)/(l*3.28084)**2; out['fin gust at VF'] = float(.88*mu/(5.3+mu)*25*VF/KT*s['a_v']*PUB['Sv']*FT2/498*LBF); print('fin gust at VF', out['fin gust at VF'])
# control surfaces: normal force and hinge moment, lattice with six (tail) or eight (wing) boxes
g = ct.lattice(); Q = ct.Qtab(.3)[0].real; L = Loads(NOM, C['A4 MTOW, full fuel']); one = np.where(np.char.startswith(g['surf'], 'vtp'), 0, g['N'][:, 2])
def surf(nm, wash, V):
    c1, _, cw, _ = ct.rows(g, nm); cp = Q@wash; q = .5*1.225*V*V; f = g['A']*cp*q; j = c1 > 0; return float(abs(f[j].sum())), float(abs((f*cw).sum()))
res = {}
for nm, dmax, flow in (('aileronR', AIL['dmax'], 'wing'), ('elevator', 25., 'htp'), ('rudder', 25., 'vtp')):
    for tag, V, k in (('VA', VA, 1.),)+((('VC', VC, VA/VC), ('VD', VD, VA/VD/3)) if nm == 'aileronR' else ()):
        c1 = ct.rows(g, nm)[0]; r = L.trim(V, 0., 2*NP/3 if nm == 'aileronR' else 1.); base = one*(r['alpha']+np.where(np.char.startswith(g['surf'], 'wing'), np.radians(INC-AL0), 0.)); z = [surf(nm, base*(nm != 'rudder')+sg*c1*np.radians(dmax*k), V) for sg in (1, -1)]; b = max(z); res[f'{nm} {tag}'] = dict(deflection=dmax*k, load=b[0], hinge=b[1], hinge125=1.25*b[1]); print(nm, tag, res[f'{nm} {tag}'])
out['surfaces'] = res
# 23.441(b), commuter: steady sideslip with the largest rudder angle, then rudder to neutral. Above VA the rudder angle is cut with dynamic pressure (constant pilot force).
cr = TE['fin']['rudder kick at VA']/(.5*1.225*VA*VA*np.radians(25)); Nb = s['a_v']*PUB['Sv']*l-L.kb; bss = cr*np.radians(25)*l/Nb; out['sideslip'] = [dict(V=V/KT, beta=float(np.degrees(bss*(VA/V)**2)), fin=float(.5*1.225*V*V*s['a_v']*PUB['Sv']*bss*(VA/V)**2)) for V in (VA, VC, VD)]; print('steady sideslip', out['sideslip'])
json.dump(out, open('results/flaps_controls.json', 'w'), indent=1, default=float)
