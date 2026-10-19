# Klein's step: an electron leaks through a barrier higher than its energy

### The question

A Dirac packet of total energy 2 mc² meets a step of height V0 = 6 mc², three times its energy. Schrodinger's theory reflects it entirely. What does Dirac's equation give (Klein 1929)?

### The calculator's answer

With p = sqrt(E² - 1), q = sqrt((E - V0)² - 1) and the matching of the spinor at the step (A16a.4), the reflection is R = ((1 - kappa) / (1 + kappa))², with kappa = sqrt((E + 1)(V0 - E + 1) / ((E - 1)(V0 - E - 1))). For E = 2 mc² and V0 = 6 mc² that is kappa = sqrt 5 = 2.23607, so R = 0.14590 and the transmitted share T = 0.85410.

### In the scene

The scene holds one body at rest, Dirac packet on a step, V0 = 6 mc², so the sandbox has something to show. The run splits the step from the free Dirac equation on periodic grids of 384 and 768 points (dx = 0.25 and 0.125), evolves the packet 40 units, and extrapolates R by Richardson's rule with the observed second order. The packet is a Gaussian of width 3, centred 20 units left of the step.

### Look

The run gives R = 0.12806 at dx = 0.25 and 0.14239 at dx = 0.125. The Richardson extrapolation is R = 0.14716, and the transmitted share at the fine grid is T = 0.85761, with R + T = 1 to 10⁻⁶.

The formula averaged over the packet's energy spread gives 0.14744. The extrapolation sits 0.0003 from it, inside the study's estimate of the run's error (tests/test_tier16a_klein.py). The packet's reflection is the formula's, to the run's accuracy.

### What it shows

The transmitted current is non-zero: the electron passes into the region where its local energy is E - V0 = -4 mc², below -mc², where a classical particle cannot be. The step does not stop the electron: it reflects about a seventh of it and passes the rest. This is Klein's paradox. It is resolved by the pair creation the step's field makes in the Dirac sea (Sauter 1931); no measurement of the step itself is in the repository, so the preset holds the calculation alone, with no apparatus.

### Build it yourself

    scene.set_step_size(decimal("1", SECOND))
    scene.add_object("Dirac packet on a step, V0 = 6 mc^2", decimal("0", METRE), decimal("0", METRE_PER_SECOND),
                     decimal("0", METRE_PER_SECOND / SECOND))
    scene.stop_at_time(decimal("1", SECOND))
