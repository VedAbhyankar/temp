"""Kater's seconds pendulum, measured: the length of a pendulum that swings once a second at London.

Captain Henry Kater swung a reversible pendulum, a bar with a knife edge near each end, and
slid a weight along it until it kept the same time hung from either edge. The distance between
the edges is then the length of the simple pendulum with that period, g / pi^2 for a period of
two seconds. He made twelve sets of experiments in a room in Portland Place, London, reduced
each to a vacuum and to a temperature of 62 degrees Fahrenheit, and reduced their mean,
39.13829 inches, to the level of the sea, 83 feet below the pendulum. The sources of error he
examines come to "a difference of 0,30 of a vibration in 24 hours", "about 0,0003 of an inch";
that bounds how far each of the twelve runs lies from their mean (the largest distance in the
table is 0.00028 inch), and bounds no error of the mean. The mean's own uncertainty is the
scatter of the twelve printed runs (docs/guides/data.md, repeated readings): their standard
deviation s over the square root of 12, on the reading that the runs are independent draws
about one value. Systematic errors are not in it: the pendulum's three scales differ by
3.7 parts in 10^5, which the preset carries into the prediction's range. The length is in inches of Sir George
Shuckburgh's standard scale; the same pendulum measured by General Roy's scale and by Bird's
Parliamentary standard gives two other figures, which are statements. Figures are copied as
printed (Kater's comma is a decimal point) and converted in code.
"""

from mathematics.core.quantity import DIMENSIONLESS, METRE, decimal, sqrt
from simulation.epistemic.data import Dataset, Measurement, Source, stated

KATER_1818 = Source(
    "H. Kater, 'An Account of Experiments for Determining the Length of the Pendulum "
    "Vibrating Seconds in the Latitude of London', Philosophical Transactions of the Royal "
    "Society of London 108, 33-102 (1818), read 29 January 1818",
    where="the table of twelve experiments A to M, 'Length of the secs. pend. in vacuo', "
    "'Mean 39.13829'; the reduction to the level of the sea, 83 feet, 'we have 39,1386 inches'; "
    "the conclusion 'The length then of the pendulum vibrating seconds in vacuo at the level of "
    "the sea, measured at the temperature of 62 of Fahrenheit, appears to be' 39,13860 inches by "
    "Sir G. Shuckburgh's scale, 39,13717 by General Roy's, 39,13842 by Bird's Parliamentary "
    "standard, 'the latitude of the place of observation being 51 31' 8,4 north'; 'about 0,0003 "
    "of an inch' as the error the sources examined allow",
    url="https://jimclifford.ca/philosophical-transactions-ocr-1665-1869/articles/jstor-107460/",
)

READINGS = (  # the twelve experiments' lengths in vacuo, inches, as the table prints them
    ("A", "39.13857"), ("B", "39.13822"), ("C", "39.13804"), ("D", "39.13803"),
    ("E", "39.13837"), ("F", "39.13842"), ("G", "39.13831"), ("H", "39.13840"),
    ("I", "39.13834"), ("K", "39.13825"), ("L", "39.13819"), ("M", "39.13829"),
)  # fmt: skip

INCH = decimal("0.0254", METRE)  # exact, by definition (1959); Kater's inch is Shuckburgh's


def _mean_scatter():
    """The standard uncertainty of the mean of the twelve runs, in inches: s / sqrt(n) with
    s = sqrt(sum (x_i - mean)^2 / (n - 1)) (JCGM 100:2008, 4.2.2 and 4.2.3), the runs read as
    independent. The runs' ranges are the decimals' exact ones."""
    runs = [decimal(text, DIMENSIONLESS) for _, text in READINGS]
    count = decimal(str(len(runs)), DIMENSIONLESS)
    mean = sum(runs[1:], runs[0]) / count
    squares = [(run - mean) * (run - mean) for run in runs]
    variance = sum(squares[1:], squares[0]) / decimal(str(len(runs) - 1), DIMENSIONLESS)
    return sqrt(variance / count)


def _length(label, text, source, scatter=None, note=""):
    """A length printed in inches, as metres: with the `scatter` (inches) of the mean as its
    standard uncertainty, or a statement without one."""
    if scatter is None:
        statement = stated(label, text, DIMENSIONLESS, source, note)
        return Measurement(label, statement.value * INCH, None, source, note, "unknown")
    return Measurement(
        label,
        decimal(text, DIMENSIONLESS) * INCH,
        scatter * INCH,
        source,
        note,
        "scatter of the twelve runs, as a standard deviation of their mean",
    )


def _latitude():
    """Kater's latitude, 51 degrees 31 minutes 8.4 seconds north, in degrees."""
    degrees, minutes, seconds = (decimal(text, DIMENSIONLESS) for text in ("51", "31", "8.4"))
    return degrees + minutes / decimal("60", DIMENSIONLESS) + seconds / decimal("3600", DIMENSIONLESS)


KATER = Dataset(
    "KATER",
    "Kater's seconds pendulum: its length in vacuo at the level of the sea, London, 1817",
    KATER_1818,
    [
        _length(
            "Kater's seconds pendulum, London, Shuckburgh's scale",
            "39.13860",
            KATER_1818,
            _mean_scatter(),
            "Twelve sets of experiments, the mean 39.13829 at the pendulum raised 83 feet "
            "above the sea; the largest departure of a run from it is 0.00028 inch, inside "
            "Kater's 'about 0,0003'. The uncertainty is the standard deviation of the mean of "
            "the twelve runs, systematic errors not in it, and Kater's reduction of the mean to "
            "the level of the sea (39.13829 to 39.1386, 83 feet) carried as exact.",
        ),
        _length(
            "Kater's seconds pendulum, London, General Roy's scale",
            "39.13717",
            KATER_1818,
            note="The same pendulum measured against General Roy's scale, the basis of the "
            "Trigonometrical Survey.",
        ),
        _length(
            "Kater's seconds pendulum, London, Bird's Parliamentary standard",
            "39.13842",
            KATER_1818,
            note="The same pendulum measured against Bird's yard of 1758, its two large dots "
            "on gold pins.",
        ),
        Measurement(
            "Kater's latitude, degrees north",
            _latitude(),
            None,
            KATER_1818,
            "Printed 51 degrees 31 minutes 8.4 seconds, converted in code.",
            "unknown",
        ),
    ],
    note="Kater's inch is the inch of the scale he names; today's inch, 0.0254 m, is the "
    "conversion used, and the three scales' spread (3.7 parts in 10^5) bounds the "
    "difference. The 39.13929 inches the Tier 9 register names (D9.7) is not in the pages "
    "read; it stays in docs/project/sources/TO_READ.md.",
)
