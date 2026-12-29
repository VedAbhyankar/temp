"""A double pendulum's chaos, measured: how fast two releases from one start part.

Shinbrot, Grebogi, Wisdom and Yorke built two machined double pendulums, released them
from about 140 degrees and 170 degrees again and again, read the angles from strobe
photographs at 25 frames a second, and fitted the separation between trials to e^(lambda t).
"""

from mathematics.core.quantity import Dimension
from simulation.epistemic.data import Dataset, Source, measured, stated

PER_SECOND = Dimension(time=-1)

SHINBROT_1992 = Source(
    "T. Shinbrot, C. Grebogi, J. Wisdom and J. A. Yorke, 'Chaos in a double pendulum', "
    "American Journal of Physics 60, 491-499 (1992), doi 10.1119/1.16860",
    where="section V and Table I: the weighted average of ten pairs of trials, its "
    "uncertainty 'the standard error of weighted average' (note 25); the simulation of an "
    "idealized model, the same section",
    url="https://hal.science/hal-01403609",
)

# The idealized model's own spread as the paper prints it, 7.9 +- 0.4 1/s (section V): the size of
# the model's error, a sourced estimate, combined with the measured sigma when the model is set
# beside the measurement (item 72, docs/guides/data.md, "A model's own error").
SHINBROT_MODEL_SPREAD = "0.4"

CHAOS = Dataset(
    "CHAOS",
    "A double pendulum's Lyapunov exponent, measured and simulated",
    SHINBROT_1992,
    [
        measured(
            "Shinbrot's double pendulum, lambda",
            "7.5",
            "1.5",
            PER_SECOND,
            SHINBROT_1992,
            note="Released as nearly as possible from one start, about 141.7 deg and 169.8 "
            "deg (Appendix C, trial 1); each pair's exponent fitted over the points that "
            "minimize the reduced chi-squared.",
        ),
        stated(
            "Shinbrot's simulation, lambda",
            "7.9",
            PER_SECOND,
            SHINBROT_1992,
            note="A computation: the authors' idealized model at the apparatus's "
            "moments of inertia, printed as 7.9 +- 0.4 1/s; it sits beside the engine's run, "
            "apart from the measurements.",
        ),
    ],
    note="The measured exponent's uncertainty is a standard error; the moments of inertia "
    "of the apparatus are not printed (docs/project/sources/TO_READ.md).",
)
