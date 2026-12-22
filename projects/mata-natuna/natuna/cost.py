"""Rough programme cost in million USD over five years. For comparing options, not a budget."""
import numpy as np

# Sourced: about 30 for a dedicated PSLV-class launch (TeLEOS-1, 2015); 7,000 USD/kg rideshare to polar orbit.
# Assumed: unit prices, masses, 15% of hardware for development, insurance and spares, and 25% for operations.
PRICE = dict(radar=30.0, radio=15.0, launch=30.0)
RIDESHARE_PER_KG, RADAR_KG, RADIO_KG, OPS, EXTRAS = 0.007, 100, 90, 0.25, 0.15
# Low / base / high for the range. Extras are shares of hardware: development, insurance, spares.
RANGE = dict(radar=(15, 30, 75), radio=(8, 15, 30), launch=(20, 30, 60), extras=(0.0, 0.15, 0.60), ops=(0.15, 0.25, 0.40))


def cost(design, price=PRICE, extras=EXTRAS, ops=OPS):
    hardware = design.radio * price["radio"] + design.radar * price["radar"]
    if design.planes:
        fly = min(design.planes, max(design.radio, design.radar)) * price["launch"]
    else:
        fly = (design.radio * RADIO_KG + design.radar * RADAR_KG) * RIDESHARE_PER_KG
    return (hardware * (1 + extras) + fly) * (1 + ops)


def cost_range(design, n=20000, seed=1):
    """5th, 50th and 95th percentile with every price drawn from a triangular distribution."""
    rng = np.random.default_rng(seed)
    d = {k: rng.triangular(*v, n) for k, v in RANGE.items()}
    c = cost(design, dict(radar=d["radar"], radio=d["radio"], launch=d["launch"]), d["extras"], d["ops"])
    return tuple(float(x) for x in np.percentile(c, [5, 50, 95]))


def plane_change(from_deg, to_deg, speed_kms=7.585):
    """Delta-v in m/s to change inclination in one burn at orbital speed."""
    return 2000 * speed_kms * np.sin(np.radians(abs(from_deg - to_deg)) / 2)


def drift_days(inc_deg, alt_km, offset_km, angle_deg=180.0):
    """Days for two planes launched together to drift apart when one flies offset_km higher."""
    from .orbit import RE, j2_rates
    i = np.radians(inc_deg)
    rate = j2_rates(RE + alt_km, i)[0] - j2_rates(RE + alt_km + offset_km, i)[0]
    return float(np.radians(angle_deg) / abs(rate) / 86400)
