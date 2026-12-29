"""Apollo 11's figures that Tier 5's centred and oblate planets meet: the pad's place and speed
at liftoff, and Eagle's descent orbit insertion (docs/project/plans/mission.md, DM.2, DM.3, DM.28), and
the year a sun-synchronous orbit's node keeps pace with.

None of the records prints a standard uncertainty for these figures. Each is read as the plan
reads it (docs/project/plans/decisions.md, decisions 1 and 2): where the record prints a figure alone,
its last digit is taken as a stated maximum, a = half a unit, sigma = a / sqrt(3), labelled
"printed digits, a lower bound on the true sigma"; the pericynthion's three readings give the
spread of three estimates. 1 ft = 0.3048 m and 1 nmi = 1852 m, exact.
"""

from mathematics.core.quantity import DIMENSIONLESS, METRE, METRE_PER_SECOND
from mathematics.core.quantity import SECOND, decimal
from simulation.epistemic.data import Dataset, Source, measured, stated

ORLOFF = Source(
    "R. W. Orloff, Apollo by the Numbers: A Statistical Reference, NASA SP-2000-4029 (2000)",
    where="Apollo 11, Ascent Phase table, 'Liftoff' row: geocentric latitude 28.4470 N, "
    "longitude -80.6041 E, space-fixed velocity 1,340.7 ft/sec; Lunar Orbit table: DOI at GET "
    "101:36:14.0, 56.4 n mi, 5,364.9 ft/sec, 30.0 s, 76.4 ft/sec, orbit 58.5 x 7.8 n mi; PDI at "
    "GET 102:33:05.01",
    url="https://history.nasa.gov/SP-4029/Apollo_11i_Ascent_Phase.htm",
)
MISSION_REPORT = Source(
    "Mission Evaluation Team, Apollo 11 Mission Report, MSC-00171, Manned Spacecraft Center "
    "(1969)",
    where="section 5.1 and Table 5-II: DOI residuals within the predicted 3 sigma of +-0.6 "
    "ft/sec; pericynthion 'approximately 50 000 feet' by the rendezvous radar, 52 000 ft by the "
    "landing point designator, 47 400 ft in the trajectory reconstruction (docs/project/plans/mission.md, "
    "DM.28)",
    url="https://history.nasa.gov/alsj/a11/A11_MissionReport.pdf",
)
EXPLANATORY_SUPPLEMENT = Source(
    "S. E. Urban and P. K. Seidelmann (eds.), Explanatory Supplement to the Astronomical "
    "Almanac, 3rd ed. (2013)",
    where="the mean tropical year, 365.24219 days of 86 400 s (J2000)",
)

FT, NMI = "0.3048", "1852"


def _feet_per_second(text):
    return decimal(text, DIMENSIONLESS) * decimal(FT, METRE_PER_SECOND)


def _nautical(text):
    return decimal(text, DIMENSIONLESS) * decimal(NMI, METRE)


def _printed(label, value, half_unit, source, note=""):
    """A figure printed alone: its last digit's half unit a stated maximum (decision 2)."""
    found = measured(label, "1", "0.5", DIMENSIONLESS, source, kind="maximum", note=note)
    found.value, found.sigma = value, found.sigma * half_unit * 2.0
    found.basis = "printed digits, a lower bound on the true sigma"
    return found


PERICYNTHION_READINGS = ("47400", "50000", "52000")  # ft: reconstruction, radar, LPD

MISSION_ORBITS = Dataset(
    "MISSION_ORBITS",
    "Apollo 11: the pad's speed at liftoff and Eagle's descent orbit (S3, S2)",
    ORLOFF,
    [
        stated("DM.2 liftoff geocentric latitude, degrees", "28.4470", DIMENSIONLESS, ORLOFF),
        stated("DM.2 liftoff longitude, degrees east", "-80.6041", DIMENSIONLESS, ORLOFF),
        _printed("DM.3 liftoff space-fixed speed", _feet_per_second("1340.7"), _feet_per_second("0.05"), ORLOFF,
                 note="1340.7 ft/s = 408.65 m/s; the vehicle already rising at 1.5 ft/s"),
        _printed("DM.28 DOI altitude", _nautical("56.4"), _nautical("0.05"), ORLOFF),
        _printed("DM.28 DOI speed", _feet_per_second("5364.9"), _feet_per_second("0.05"), ORLOFF),
        measured("DM.28 DOI delta-v", "23.28672", "0.06096", METRE_PER_SECOND, MISSION_REPORT,
                 note="76.4 ft/s; the residuals within the predicted 3 sigma of 0.6 ft/s, so "
                 "sigma 0.2 ft/s"),
        stated("DM.28 DOI burn, s", "30.0", SECOND, ORLOFF),
        _printed("DM.28 pericynthion altitude, S3", _nautical("7.8"), _nautical("0.05"), ORLOFF),
        measured("DM.28 pericynthion altitude, three readings", "15240", "405", METRE,
                 MISSION_REPORT, kind="standard",
                 note="47 400, 50 000 and 52 000 ft; the radar's 50 000 ft taken, the spread "
                 "a = 2 300 ft as a rectangular half-width, sigma = a / sqrt(3) = 1 330 ft"),
        _printed("DM.28 DOI ignition to PDI", decimal("3411.01", SECOND),
                 decimal("0.005", SECOND), ORLOFF,
                 note="GET 101:36:14.0 to 102:33:05.01"),
        _printed("the mean tropical year, days", decimal("365.24219", DIMENSIONLESS),
                 decimal("0.000005", DIMENSIONLESS), EXPLANATORY_SUPPLEMENT),
    ],  # fmt: skip
    note="The records print no standard uncertainty; each sigma's basis is named with it.",
)
