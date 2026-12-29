"""Independent horseshoe vortex lattice (Prandtl-Glauert), written from Biot-Savart. x is aft."""
import numpy as np


def horseshoe_influence(P1, P2, coll, normal, beta):
    """Normal wash at coll per unit circulation; legs run to x = +inf. Lengths in y,z scaled by beta."""
    s = np.array([1.0, beta, beta])
    a, b, c = P1 * s, P2 * s, coll * s
    r1, r2 = c[:, None] - a[None], c[:, None] - b[None]
    n1, n2 = np.linalg.norm(r1, axis=2), np.linalg.norm(r2, axis=2)
    x = np.array([1.0, 0, 0])
    cr = np.cross(r1, r2); den = n1 * n2 * (n1 * n2 + np.einsum('ijk,ijk->ij', r1, r2))
    safe = np.linalg.norm(cr, axis=2) > 1e-10
    v = np.where(safe[..., None], cr * ((n1 + n2) / np.where(safe, den, 1.0))[..., None], 0.0)
    def leg(r, n):
        d = n * (n - r[..., 0]); ok = np.abs(d) > 1e-10
        return np.where(ok[..., None], np.cross(np.broadcast_to(x, r.shape), r) / np.where(ok, d, 1.0)[..., None], 0.0)
    v = v - leg(r1, n1) + leg(r2, n2)
    # potential flow in scaled space: v_y, v_z scale back with 1/beta overall on lift; see cp_matrix
    return np.einsum('ijk,ik->ij', v, normal) / (4 * np.pi)


def cp_matrix(P1, P2, coll, normal, l, beta):
    """delta-cp per unit downwash angle (positive angle = nose-up incidence)."""
    A = horseshoe_influence(P1, P2, coll, normal, beta)
    # scaled problem: incidence alpha*beta, cp = cp'/beta^2, normal wash measured in scaled coordinates
    return 2.0 * np.linalg.inv(A) / l[:, None] / -beta
