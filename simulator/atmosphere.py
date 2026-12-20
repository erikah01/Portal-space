"""Creates the RocketPy Environment (launch site, atmosphere and wind).

The plain functions at the bottom are our own ISA formulas (D-formulas). The
simulation does not use them: the tests use them to check RocketPy.
"""

import math

from rocketpy import Environment

from simulator import constants as c


def build_environment(p):
    """Create the RocketPy Environment from parameters/launch.yaml."""
    site = p["launch"]["site"]
    env = Environment(
        latitude=site["latitude_deg"],
        longitude=site["longitude_deg"],
        elevation=site["elevation_m"],
    )

    wind = p["launch"].get("wind") or {}
    speed = wind.get("speed_m_s", 0.0)
    if speed:
        # Constant wind at all heights for now. Direction is where the wind
        # comes FROM, like a weather report (0 = from north, 90 = from east).
        u, v = wind_components(speed, wind["from_direction_deg"])
        env.set_atmospheric_model(
            type="custom_atmosphere", pressure=None, temperature=None, wind_u=u, wind_v=v
        )
    else:
        env.set_atmospheric_model(type="standard_atmosphere")
    return env


def wind_components(speed_m_s, from_direction_deg):
    """Split wind into east (u) and north (v) parts, the way RocketPy wants it."""
    rad = math.radians(from_direction_deg)
    return -speed_m_s * math.sin(rad), -speed_m_s * math.cos(rad)


# --- Our own ISA formulas, used only for verification -----------------------


def geopotential_height(h_m):
    """Geometric height above sea level -> geopotential height [m]."""
    return c.EARTH_RADIUS * h_m / (c.EARTH_RADIUS + h_m)


def _layer(h_geo):
    """Base height, base temperature, lapse rate and base pressure of the layer."""
    p_base = c.P_SEA_LEVEL
    for i, (h0, t0, lapse) in enumerate(c.ISA_LAYERS):
        top = c.ISA_LAYERS[i + 1][0] if i + 1 < len(c.ISA_LAYERS) else math.inf
        if h_geo < top:
            return h0, t0, lapse, p_base
        p_base = _pressure_in_layer(top, h0, t0, lapse, p_base)
    raise ValueError("height outside ISA table")


def _pressure_in_layer(h, h0, t0, lapse, p0):
    if lapse == 0.0:
        return p0 * math.exp(-c.G0 * (h - h0) / (c.R_AIR * t0))
    t = t0 + lapse * (h - h0)
    return p0 * (t / t0) ** (-c.G0 / (lapse * c.R_AIR))


def temperature(h_m):
    """ISA temperature [K] at geometric height h above sea level [m]."""
    h = geopotential_height(h_m)
    h0, t0, lapse, _ = _layer(h)
    return t0 + lapse * (h - h0)


def pressure(h_m):
    """ISA pressure [Pa] at geometric height h above sea level [m]."""
    h = geopotential_height(h_m)
    h0, t0, lapse, p0 = _layer(h)
    return _pressure_in_layer(h, h0, t0, lapse, p0)


def density(h_m):
    """Air density [kg/m^3] from the ideal gas law."""
    return pressure(h_m) / (c.R_AIR * temperature(h_m))


def speed_of_sound(h_m):
    """Speed of sound [m/s]."""
    return math.sqrt(c.GAMMA_AIR * c.R_AIR * temperature(h_m))
