"""Propeller whirl: quasi-steady blade-element derivatives of a tilted, translating rotor, averaged over azimuth (rigid blades, 3 or more)."""
import numpy as np
# four-blade propeller of 2.36 m; chord, inertia and hub position are assumed
PROP = dict(D=2.361, n=4, chord=.20, a=5.7, rpm=2000., Ip=30.5, hub=-.95)


def derivatives(V, rho=1.225, P=PROP, rpm=None, nr=40, na=48):
    """A maps [u_y, u_z, w_y, w_z] (in-plane airflow, tilt rates) to hub [F_y, F_z, M_y, M_z]. Blades near zero lift (windmilling). Rotation +x."""
    Om = (rpm or P['rpm'])*2*np.pi/60; R = P['D']/2; r = np.linspace(.2*R, R, nr+1); r = (r[1:]+r[:-1])/2; dr = r[1]-r[0]; A = np.zeros((4, 4))
    for ch in (np.arange(na)+.5)/na*2*np.pi:
        s, c = np.sin(ch), np.cos(ch); W2 = V*V+(Om*r)**2; W = np.sqrt(W2); cp, sp = Om*r/W, V/W; a = P['a']*np.sqrt(np.clip(1-W2/340.**2, .15, 1))**-1*.75                 # Prandtl-Glauert, 0.75 for finite blades
        for j in range(4):
            u = np.zeros(4); u[j] = 1; dVt = -(-s*u[0]+c*u[1]); dVa = -(u[2]*r*s-u[3]*r*c); da = (V*dVt-Om*r*dVa)/W2; dL = .5*rho*W2*P['chord']*a*da*dr; T, Q = dL*cp, dL*sp
            A[:, j] += np.array([(s*Q).sum(), (-c*Q).sum(), (-T*r*s).sum(), (T*r*c).sum()])*P['n']/na
    return A, P['Ip']*Om


def modal(V, phi, rho=1.225, P=PROP, rpm=None):
    """phi (6 x n): engine-node mode shapes. Returns generalised damping and stiffness added to the left-hand side, hub offset included."""
    h = P['hub']; H = np.eye(6); H[1, 5] = h; H[2, 4] = -h; q = H@phi; A, L = derivatives(V, rho, P, rpm); out = q[[1, 2, 4, 5]]
    Kin = np.zeros((4, 6)); Kin[0, 5] = -V; Kin[1, 4] = V; Din = np.zeros((4, 6)); Din[0, 1] = -1; Din[1, 2] = -1; Din[2, 4] = 1; Din[3, 5] = 1
    G = np.zeros((4, 6)); G[2, 5] = -L; G[3, 4] = L
    return -out.T@((A@Din+G)@q), -out.T@(A@Kin@q)
