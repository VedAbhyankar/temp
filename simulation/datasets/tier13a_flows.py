"""Tier 13a's historical apparatus, the records for its families: the cavity's Re = 400 profile (Ghia, Ghia and Shin
1982), the drag of a cylinder at low Reynolds number (Wieselsberger 1921, Tritton 1959), the diffusion of a solute
(Graham 1850, Fick 1855), and the transition of a pipe's flow (Reynolds 1883).

No figure of any of these sources is held here. The papers were not opened for this record, so every table is marked
"to read": its printed figures, least count and uncertainty enter the record only once the page is read from the
printed source (docs/sources/TO_READ.md, section "Tier 13a"). A preset that compares its run with one of these records
states the comparison in its explainer, and its comparison stays undecided until the figures are entered.
"""

from simulation.data import Dataset, Source

GHIA_TABLE_I_RE_400 = Source(
    "U. Ghia, K. N. Ghia and C. T. Shin, High-Re solutions for incompressible flow using the Navier-Stokes equations "
    "and a multigrid method, Journal of Computational Physics 48, 387-411 (1982), doi:10.1016/0021-9991(82)90058-4",
    where="Table I, the column Re = 400 (NOT READ: the paper was not opened; the Re = 100 column is held UNVERIFIED in "
    "simulation/datasets/cavity_ghia.py)",
    url="https://doi.org/10.1016/0021-9991(82)90058-4",
)

GHIA_1982_RE_400 = Dataset(
    "GHIA_1982_RE_400",
    "The lid-driven cavity at Re = 400: Ghia, Ghia and Shin's centreline u, Table I, column Re = 400",
    GHIA_TABLE_I_RE_400,
    [],
    note="No figure held: the column is to read. Its least count is to be read from the printed table (the Re = 100 "
    "column prints five decimals in u and four in y). The grid of the explainer at N = 24 is too coarse to resolve "
    "the Re = 400 minimum to the table's digits, a statement the explainer makes from the run.",
)

WIESELSBERGER_1921 = Source(
    "C. Wieselsberger, Neuere Feststellungen über die Gesetze des Flüssigkeits- und Luftwiderstands, Physikalische "
    "Zeitschrift 22, 321-328 (1921) (citation as given in the secondary literature; not checked against the volume)",
    where="the drag coefficients of cylinders at low Reynolds number (NOT READ)",
    url="",
)

TRITTON_1959 = Source(
    "D. J. Tritton, Experiments on the flow past a circular cylinder at low Reynolds numbers, Journal of Fluid Mechanics "
    "6, 547-567 (1959), doi:10.1017/S0022112059000829 (citation to check against the printed volume)",
    where="the table of drag coefficients against Reynolds number, the figures read from the printed page (NOT READ)",
    url="https://doi.org/10.1017/S0022112059000829",
)

CYLINDER_DRAG_LOW_RE = Dataset(
    "CYLINDER_DRAG_LOW_RE",
    "A cylinder in a stream at low Reynolds number: its drag coefficient against Re (Wieselsberger 1921; Tritton 1959)",
    TRITTON_1959,
    [],
    note="No figure held: Tritton's table and Wieselsberger's curve are to read. Lamb's unbounded formula is a model, "
    "and its comparison with these figures is undecided until they are read. The walls of the channel preset raise the "
    "drag by several times (the explainer's blockage 1/4 run), so the comparison is with an unbounded flow only. "
    "Wieselsberger's source is held as a citation with no figure.",
)

GRAHAM_1850 = Source(
    "T. Graham, On the diffusion of liquids (1850), Philosophical Transactions of the Royal Society of London "
    "(citation to check: the volume and pages were not confirmed)",
    where="the measured rates of diffusion of salts in water, the tables of the paper (NOT READ)",
    url="",
)

FICK_1855 = Source(
    "A. Fick, Ueber Diffusion, Annalen der Physik und Chemie 170, 59-86 (1855), doi:10.1002/andp.18551700105",
    where="the flux law and the experiments on diffusion in the paper's second part (NOT READ)",
    url="https://doi.org/10.1002/andp.18551700105",
)

DIFFUSION_GRAHAM_FICK = Dataset(
    "DIFFUSION_GRAHAM_FICK",
    "Diffusion of a solute in water: Graham's measured rates (1850) and Fick's law (1855)",
    FICK_1855,
    [],
    note="No figure held. Fick's law, J = -D dc/dx, is the closed form of Tier 13a's diffusion preset (A13a.0.2); the "
    "value D = 4.25e-10 m^2/s used there is Culbertson, Jacobson and Ramsey (2002), not Fick's or Graham's. The "
    "diffusion coefficients of Graham's salts are to read in the printed tables, with their least count.",
)

REYNOLDS_1883 = Source(
    "O. Reynolds, An experimental investigation of the circumstances which determine whether the motion of water shall "
    "be direct or sinuous, and of the law of resistance in parallel channels, Philosophical Transactions of the Royal "
    "Society 174, 935-982 (1883)",
    where="the table of the critical velocity at which the dye band breaks up, against the diameter (NOT READ)",
    url="",
)

PIPE_TRANSITION_REYNOLDS = Dataset(
    "PIPE_TRANSITION_REYNOLDS",
    "Reynolds (1883): the velocity at which a dye band in a pipe breaks up, against the diameter and temperature",
    REYNOLDS_1883,
    [],
    note="No figure held: Reynolds's critical velocities and the dye band's breakup are to read in the printed tables. "
    "The number Re = U D / nu at the breakup is the model's breakdown for the channel of Tier 13a.3, which is "
    "laminar below the transition and is not run above it.",
)
