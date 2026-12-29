"""Compression allowable of the upper wing panel: skin with Z stringers between ribs, skin allowed to buckle.
Crippling by Needham's angle method, column strength by Johnson-Euler, effective skin width, as in Bruhn, Analysis and Design of Flight Vehicle Structures, C7 and C9.
The result is an average stress over the full skin and stringer area, which is what the box sizing uses. 7075-T6 upper panel. SI units."""
import numpy as np
E, FCY = 71e9, 434e6                           # 7075-T6 sheet, 63 ksi minimum yield, producer data (model/SOURCES.md)
RIB, FIX = .375, 1.5                           # rib pitch (m) and end fixity of the panel at the ribs
T_MIN = .8e-3; SHARE = .6                      # thinnest stringer; skin share of the smeared thickness


def panel(teq, b, h, share=SHARE, rib=RIB, fcy=FCY, kcol=1.):
    """Average ultimate stress (Pa) for smeared thickness teq, stringer pitch b and stringer height h. Flanges are half the height.
    kcol: elastic column buckling over the Euler value; below 1 for Z stringers that also twist (scripts/33_panel_layout.py)."""
    ts, A = max(1e-3, share*teq), (teq-max(1e-3, share*teq))*b; t = A/(2*h)
    if t < T_MIN or .5*h/t < 4: return 0., {}
    fcc = min(fcy, .342*np.sqrt(fcy*E)/(.5*h/t)**.75); s = fcc
    for _ in range(60):
        we = min(b, 1.7*ts*np.sqrt(E/s)); As = we*ts; zb = A*(h/2+ts/2)/(A+As)                # skin at 0, stringer centroid at mid height
        I = A*(h/2+ts/2-zb)**2+t*h**3/12+2*(.5*h*t)*(h/2)**2+As*zb**2; lam = rib/np.sqrt(kcol*FIX*I/(A+As))
        sj = fcc*(1-fcc*lam**2/(4*np.pi**2*E)) if lam < np.pi*np.sqrt(2*E/fcc) else np.pi**2*E/lam**2
        if abs(sj-s) < 1e2: break
        s = .5*(s+sj)
    return s*(A+As)/(A+ts*b), dict(pitch=b, height=h, t=t, skin=ts, stringer_stress=s, effective_skin=we/b, skin_buckling=3.62*E*(ts/b)**2)


def best(teq, **k): return max((panel(teq, b, h, **k) for b in np.arange(.03, .1201, .005) for h in np.arange(.014, .0461, .002)), key=lambda q: q[0])


_T = None
def allowable(teq):
    """Best average stress over the pitch and height grid, interpolated over thickness."""
    global _T
    if _T is None: x = np.linspace(1.5e-3, 8e-3, 27); _T = (x, np.array([best(v)[0] for v in x]))
    return np.interp(teq, *_T)
