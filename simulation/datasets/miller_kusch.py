"""Miller and Kusch's velocity distribution of a thallium atomic beam (1955), digitised.

R. C. Miller and P. Kusch let atoms out of an oven through a slit and counted them behind a
selector of helical slots on a rotating cylinder. The one figure of theirs this repository
has seen is a scan, reproduced in an arXiv paper (the secondary source below): the thallium
beam's intensity against the reduced velocity V, two runs, 97 (triangles) and 99 (circles),
each intensity scaled so that the curve's maximum reads 20. The points here are read off
that scan: a digitisation, with a reading error that is a stated maximum (DATA.md).

What the paper prints and this repository has not read stays out: the oven temperature of
each run and its uncertainty, the slit's and the rotor's dimensions, the paper's own table
or error bars. They are listed in docs/sources/TO_READ.md.

The scan has no error bars, so each sigma comes from the scatter of the 51 points about a
smooth curve, a polynomial of degree 6 in V - 1 fitted to both runs (DATA.md, rule 3),
with the reading errors added in quadrature. The curve is no theory of the beam: the
points can be tested against Maxwell and Boltzmann's distribution without circularity.
"""

import math

from engine.tier0_kinematics_scalar.portable import compensated_sum
from engine.tier0_kinematics_scalar.quantity import DIMENSIONLESS, decimal
from simulation.data import Dataset, Measurement, Source

ROOT_THREE = math.sqrt(3.0)
DEGREE = 6  # the smooth curve's degree in V - 1, chosen: s is 0.217, 0.198, 0.176 at 5, 6, 7
READ_V = 0.010  # the reading error's stated maximum a in V: 3 pixels of the scan (3 x 0.00323)
READ_INTENSITY = 0.10  # the same in intensity: 3 pixels (3 x 0.0328)

MILLER_KUSCH_1955 = Source(
    "R. C. Miller and P. Kusch, 'Velocity Distributions in Potassium and Thallium Atomic "
    "Beams', Physical Review 99, 1314-1321 (1955); the figure as reproduced, a scan of it, "
    "in the secondary source P. J. Llanos, J. K. Miller and G. R. Hintz, 'Trajectory "
    "Dynamics of Gas Molecules and Galaxy Formation', arXiv:1312.0166 (2013), Figure 6, top",
    where="the thallium beam's intensity against the reduced velocity V, runs 97 and 99; "
    "the figure number in the 1955 paper is not given by the secondary, and the paper itself "
    "was not read (the APS page refuses this tool). Digitised: the pixel centres of 24 "
    "circles (run 99) and 27 triangles (run 97) in the secondary's scan, the axes calibrated "
    "on the printed grid (0.2 a line in V, 5 a line in intensity), each reading error at most "
    "3 pixels, a = 0.010 in V and 0.10 in intensity, so sigma = a / sqrt(3) (A0.40); the "
    "intensity is in the figure's units, scaled to 20 at the maximum; the reduced velocity "
    "is the figure's axis, its maximum at 1.0",
    url="https://arxiv.org/abs/1312.0166",
)

# (run, reduced velocity V, intensity), the digitised centres, runs 99 (circles) and 97
# (triangles), each in order of V: three decimals in V, two in intensity.
POINTS = (
    (99, "0.383", "2.33"), (99, "0.484", "4.86"), (99, "0.550", "7.12"), (99, "0.575", "8.05"),
    (99, "0.619", "10.20"), (99, "0.664", "11.70"), (99, "0.720", "13.71"),
    (99, "0.823", "17.51"), (99, "0.870", "18.65"), (99, "0.966", "19.81"),
    (99, "1.007", "19.98"), (99, "1.060", "19.71"), (99, "1.114", "18.81"),
    (99, "1.157", "18.33"), (99, "1.226", "17.04"), (99, "1.288", "14.82"),
    (99, "1.330", "13.53"), (99, "1.411", "11.20"), (99, "1.472", "9.25"),
    (99, "1.539", "7.43"), (99, "1.613", "5.64"), (99, "1.680", "4.33"),
    (99, "1.723", "3.64"), (99, "1.781", "2.79"),
    (97, "0.449", "3.86"), (97, "0.528", "6.31"), (97, "0.556", "7.08"), (97, "0.596", "8.29"),
    (97, "0.635", "10.16"), (97, "0.664", "11.41"), (97, "0.691", "12.89"),
    (97, "0.742", "14.57"), (97, "0.784", "15.97"), (97, "0.824", "17.42"),
    (97, "0.875", "18.51"), (97, "0.923", "19.54"), (97, "0.972", "19.97"),
    (97, "1.019", "19.96"), (97, "1.084", "19.45"), (97, "1.139", "18.76"),
    (97, "1.208", "17.32"), (97, "1.260", "15.73"), (97, "1.341", "13.33"),
    (97, "1.391", "12.01"), (97, "1.459", "9.90"), (97, "1.499", "8.94"),
    (97, "1.559", "7.27"), (97, "1.624", "5.49"), (97, "1.652", "4.97"),
    (97, "1.708", "3.94"), (97, "1.799", "2.67"),
)  # fmt: skip


def label(run, speed):
    """The measurement's label: its run and reduced velocity as printed here."""
    return f"Miller and Kusch's thallium beam, run {run}, reduced velocity {speed}: intensity"


def _solve(matrix, vector):
    """x with matrix x = vector, by Gaussian elimination with partial pivoting."""
    n = len(vector)
    rows = [list(row) + [value] for row, value in zip(matrix, vector)]
    for column in range(n):
        pivot = max(range(column, n), key=lambda r: abs(rows[r][column]))
        rows[column], rows[pivot] = rows[pivot], rows[column]
        for r in range(column + 1, n):
            factor = rows[r][column] / rows[column][column]
            for c in range(column, n + 1):
                rows[r][c] -= factor * rows[column][c]
    solution = [0.0] * n
    for r in range(n - 1, -1, -1):
        known = compensated_sum(rows[r][c] * solution[c] for c in range(r + 1, n))
        solution[r] = (rows[r][n] - known) / rows[r][r]
    return solution


def smooth_curve(degree=DEGREE):
    """The least-squares polynomial in V - 1 through all the points, and the residuals'
    standard deviation with n - degree - 1 degrees of freedom: (coefficients, s)."""
    xs = [float(v) - 1.0 for _, v, _ in POINTS]
    ys = [float(i) for _, _, i in POINTS]
    size = degree + 1
    normal = [[math.fsum(x ** (a + b) for x in xs) for b in range(size)] for a in range(size)]
    rhs = [math.fsum(y * x**a for x, y in zip(xs, ys)) for a in range(size)]
    coefficients = _solve(normal, rhs)
    residuals = [
        y - compensated_sum(c * x**k for k, c in enumerate(coefficients)) for x, y in zip(xs, ys)
    ]
    s = math.sqrt(math.fsum(r * r for r in residuals) / (len(xs) - size))
    return coefficients, s


def _measurements():
    coefficients, s = smooth_curve()
    found = []
    for run, speed, intensity in POINTS:
        x = float(speed) - 1.0
        slope = compensated_sum(k * c * x ** (k - 1) for k, c in enumerate(coefficients) if k)
        # sigma^2 = s^2 + (a_I / sqrt 3)^2 + (slope a_V / sqrt 3)^2: the scatter, and the
        # reading errors in intensity and, through the curve's slope, in V (A0.40)
        sigma = math.sqrt(s * s + (READ_INTENSITY / ROOT_THREE) ** 2
                          + (slope * READ_V / ROOT_THREE) ** 2)  # fmt: skip
        found.append(
            Measurement(
                label(run, speed),
                decimal(intensity, DIMENSIONLESS),
                decimal(f"{sigma:.4f}", DIMENSIONLESS),
                MILLER_KUSCH_1955,
                f"digitised; V = {speed}; the intensity in the figure's units, 20 at the maximum",
                f"scatter about a degree {DEGREE} polynomial in V - 1, reading errors added",
            )
        )
    return found


MILLER_KUSCH = Dataset(
    "MILLER_KUSCH",
    "Miller and Kusch's thallium beam (1955)",
    MILLER_KUSCH_1955,
    _measurements(),
    note="51 points digitised from a scan of the figure in a secondary source; the oven "
    "temperatures, the slit and rotor parameters and the paper's own error bars are unread "
    "(docs/sources/TO_READ.md). Sigma is the scatter about a smooth curve, with the reading "
    "errors added: it tests Maxwell and Boltzmann's distribution, and cannot test the curve.",
)


def point(run, speed):
    """The measurement of run `run` at the reduced velocity `speed`, a text as in POINTS."""
    return MILLER_KUSCH[label(run, speed)]
