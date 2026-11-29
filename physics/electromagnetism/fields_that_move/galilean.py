"""Maxwell's equations seen from a moving frame by Galileo's rules: the test they fail.

A plane wave E_y = E0 f(x - c t), c B_z = E0 f(x - c t), carried to a frame moving at v along
x by Galileo's rules (x' = x - v t, t' = t, E' = E + v x B, B' = B), reads

    E'_y = E0 (1 - v/c) f(x' - (c - v) t'),    c B'_z = E0 f(x' - (c - v) t').

Faraday's law holds there; Ampere-Maxwell's, c^2 curl B' = dE'/dt', fails by
(c^2 - (c - v)^2) dB'_z/dx'. Tier 13b's trigger. Derivation: docs/notes/tier_notes/tier11c.md,
"The triggers to leave".
"""

TIER = (11, "c")  # the tier that introduced this module


def residuals(amplitude, slope, c, v):
    """(Faraday's residual, Ampere-Maxwell's residual) of the Galilean-moved wave where
    E0 f' = amplitude * slope (V/m per metre): curl E' + dB'/dt' and c^2 curl B' - dE'/dt',
    each for the components the wave holds."""
    df = amplitude * slope  # E0 f' at the place read
    faraday = df * (1.0 - v / c) - df * (c - v) / c  # dE'_y/dx' + dB'_z/dt' times c
    curl_b = -df / c  # (curl B')_y = -dB'_z/dx'
    dE_dt = -(1.0 - v / c) * (c - v) * df  # dE'_y/dt'
    ampere = c * c * curl_b - dE_dt
    return faraday, ampere
