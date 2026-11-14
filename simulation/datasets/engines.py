"""The efficiencies of three power stations, as Curzon and Ahlborn set them beside Carnot's
bound and their own efficiency at greatest power.

Curzon and Ahlborn's Table I gives each plant's coldest and hottest temperatures in degrees
Celsius and its observed efficiency, all printed without an uncertainty. Each efficiency's
sigma is estimated from the table's scatter about their formula 1 - sqrt(T_c/T_h), which has
no fitted parameter (DATA.md, rule 3): about 9 percent of each value. Such a sigma cannot test
that formula, and the table is judged against it by the pattern of its residuals; Carnot's
bound is a different model, and is tested.
"""

from engine.tier0_kinematics_scalar.quantity import DIMENSIONLESS, decimal
from engine.tier12_thermodynamics import cycles
from engine.tier12_thermodynamics.units import KELVIN
from simulation.data import Dataset, Source, scatter_estimated, stated

CURZON_AHLBORN = Source(
    "F. L. Curzon and B. Ahlborn, 'Efficiency of a Carnot engine at maximum power output', "
    "American Journal of Physics 43, 22-24 (1975)",
    where="Table I: the plant, T_c and T_h in degrees Celsius, the efficiencies of Carnot and "
    "at greatest power, and the observed efficiency",
    url="https://doi.org/10.1119/1.10023",
)
ZERO_CELSIUS = decimal("273.15", KELVIN)  # the kelvin's offset, exact by definition

# (plant, T_c in degrees C, T_h in degrees C, observed efficiency), as Table I prints them
PLANTS = (
    ("West Thurrock (U.K.), a coal-fired steam plant", "25", "565", "0.36"),
    ("CANDU (Canada), a pressurized heavy-water reactor", "25", "300", "0.30"),
    ("Larderello (Italy), a geothermal steam plant", "80", "250", "0.16"),
)


def kelvin(celsius):
    """A temperature printed in degrees Celsius, in kelvin."""
    return decimal(celsius, KELVIN) + ZERO_CELSIUS


def temperatures(plant):
    """(T_h, T_c) of a plant of Table I, in kelvin."""
    for name, cold, hot, _ in PLANTS:
        if name == plant:
            return kelvin(hot), kelvin(cold)
    raise KeyError(plant)


def _efficiencies():
    labels = [f"efficiency of {name}" for name, *_ in PLANTS]
    values = [eta for *_, eta in PLANTS]
    model = cycles.curzon_ahlborn
    predictions = [model(kelvin(hot), kelvin(cold)) for _, cold, hot, _ in PLANTS]
    return scatter_estimated(labels, values, DIMENSIONLESS, "Curzon and Ahlborn's 1 - sqrt(T_c/T_h)",
                             predictions, 0, CURZON_AHLBORN)  # fmt: skip


def _temperatures():
    rows = []
    for name, cold, hot, _ in PLANTS:
        rows.append(stated(f"T_c of {name}", cold, DIMENSIONLESS, CURZON_AHLBORN, "degrees C"))
        rows.append(stated(f"T_h of {name}", hot, DIMENSIONLESS, CURZON_AHLBORN, "degrees C"))
    return rows


ENGINES = Dataset(
    "ENGINES",
    "Three power stations' efficiencies beside Carnot's bound and the efficiency at greatest power",
    CURZON_AHLBORN,
    _efficiencies() + _temperatures(),
    note="Figures as Table I prints them; sigma estimated from the scatter about "
    "1 - sqrt(T_c/T_h), labelled so.",
)
