"""Jupiter's Trojan asteroids: where they sit beside Jupiter, read from the JPL catalogue.

Lagrange (1772) found that a small body at the third corner of an equilateral triangle with
the Sun and Jupiter keeps its place, 60 degrees ahead of Jupiter (L4) or behind it (L5). Max
Wolf found the first such asteroid, (588) Achilles, in 1906. Every numbered Trojan of the JPL
Small-Body Database is read here (simulation/datasets/files/jupiter_trojans_2026-10-07.txt),
its mean longitude lambda = node + argument of perihelion + mean anomaly set beside Jupiter's
at the same epoch.

Two figures follow for each cloud. The mean lead: a Trojan swings about its point on a
tadpole-shaped path, and the catalogue catches each at one moment of its swing, so the
cloud's mean is a reading of the swings as much as of the point; its uncertainty is the
standard error of the mean, s / sqrt(N), from the scatter of the N leads (DATA.md, rule 2).
The count: how many numbered Trojans lie in each cloud, its uncertainty sqrt(N), the
standard deviation of a count drawn at random (Poisson), with the discovery's own bias named
in the note.
"""

import csv
import math
from pathlib import Path

from engine.tier0_kinematics_scalar.portable import compensated_sum
from engine.tier0_kinematics_scalar.quantity import DIMENSIONLESS, decimal
from simulation.data import Dataset, Measurement, Source

FILE = Path(__file__).resolve().parent / "files" / "jupiter_trojans_2026-10-07.csv"
JUPITER_LAMBDA = (100.5154861704070 + 273.6746433399965 + 102.4675747387010) % 360.0

SBDB_2026 = Source(
    "JPL Solar System Dynamics, Small-Body Database Query API, every numbered Jupiter Trojan "
    "(class TJN), osculating elements at JD 2461200.5 TDB, retrieved 2026-10-07; Jupiter's "
    "elements at the same epoch from JPL Horizons (jup365_merged)",
    where="simulation/datasets/files/jupiter_trojans_2026-10-07.csv and its .txt note: node, "
    "argument of perihelion and mean anomaly of each of 10633 Trojans",
    url="https://ssd-api.jpl.nasa.gov/sbdb_query.api?fields=pdes,a,e,i,om,w,ma,epoch&sb-class=TJN"
    "&sb-ns=n",
)


def leads():
    """Each Trojan's lead over Jupiter in mean longitude, degrees in (-180, 180]."""
    found = []
    with FILE.open(newline="", encoding="utf-8") as handle:
        for row in csv.DictReader(handle):
            lam = float(row["node_deg"]) + float(row["peri_deg"]) + float(row["mean_anomaly_deg"])
            found.append((lam - JUPITER_LAMBDA + 180.0) % 360.0 - 180.0)
    return found


def _mean(label, values, sign, note):
    """The mean lead of one cloud, in degrees, its sigma the standard error of the mean."""
    n = len(values)
    mean = compensated_sum(values) / n
    spread = math.sqrt(compensated_sum((v - mean) ** 2 for v in values) / (n - 1))
    return Measurement(
        label,
        decimal(f"{sign * mean:.4f}", DIMENSIONLESS),
        decimal(f"{spread / math.sqrt(n):.4f}", DIMENSIONLESS),
        SBDB_2026,
        note + f" {n} Trojans; the leads scatter by {spread:.2f} degrees about the mean.",
        "scatter of the cloud's leads",
    )


def _figures():
    every = leads()
    ahead = [x for x in every if x > 0.0]
    behind = [x for x in every if x <= 0.0]
    note = "The mean of the cloud caught at one moment, each Trojan somewhere on its swing."
    count_note = (
        "Each count's sigma is sqrt(N), a Poisson count's; the catalogue holds the Trojans "
        "found so far, so the counts carry the surveys' bias as well."
    )
    return [
        _mean("The L4 cloud's mean lead over Jupiter, degrees", ahead, 1.0, note),
        _mean("The L5 cloud's mean lag behind Jupiter, degrees", behind, -1.0, note),
        Measurement(
            "Numbered Trojans in the L4 cloud, over those in the L5 cloud",
            decimal(f"{len(ahead) / len(behind):.4f}", DIMENSIONLESS),
            decimal(
                f"{len(ahead) / len(behind) * math.sqrt(1 / len(ahead) + 1 / len(behind)):.4f}",
                DIMENSIONLESS,
            ),
            SBDB_2026,
            count_note + f" {len(ahead)} ahead, {len(behind)} behind.",
            "Poisson counts",
        ),
    ]


TROJANS = Dataset(
    "TROJANS",
    "Jupiter's Trojan asteroids at its Lagrange points L4 and L5",
    SBDB_2026,
    _figures(),
    note="Each angle is a mean longitude, node + argument of perihelion + mean anomaly, from "
    "osculating elements printed to 0.01 degree; that rounding, 0.003 degree as a standard "
    "uncertainty, is far below the clouds' standard errors.",
)
