"""Fixed values that never change. No user inputs belong here.

Everything a user can change lives in the YAML files in parameters/.
"""

# Gravity
G0 = 9.80665  # standard gravity [m/s^2]

# Propellant densities [kg/m^3]
RHO_ETHANOL = 841.0
RHO_LOX = 1141.0

# Air (ISA, International Standard Atmosphere)
R_AIR = 287.05287  # specific gas constant of dry air [J/(kg K)]
GAMMA_AIR = 1.4  # ratio of specific heats [-]
EARTH_RADIUS = 6356766.0  # radius used by ISA to convert to geopotential height [m]

T_SEA_LEVEL = 288.15  # [K]
P_SEA_LEVEL = 101325.0  # [Pa]

# ISA layers: (base geopotential height [m], base temperature [K], lapse rate [K/m])
ISA_LAYERS = (
    (0.0, 288.15, -0.0065),
    (11000.0, 216.65, 0.0),
    (20000.0, 216.65, 0.001),
    (32000.0, 228.65, 0.0028),
    (47000.0, 270.65, 0.0),
    (51000.0, 270.65, -0.0028),
    (71000.0, 214.65, -0.002),
)
