# H2+: two protons share one electron, and the two 1s orbitals bind it

### The question

The radial run has one proton. Two protons at separation R can share one electron, and the energy then depends on R. Does the ion bind, and at what separation is its energy least, against the calculated and the measured values?

### The calculator's answer

Take the trial state psi = (phi_a + phi_b) / sqrt(2(1 + S)), with phi_a and phi_b the 1s orbitals of the two protons. In bohr units the integrals are S = e^(-R)(1 + R + R^2/3), the Coulomb integral J = 1/R - e^(-2R)(1 + 1/R), and the exchange integral K = (1 + R) e^(-R). The electronic energy is E_el = (-1/2 - J - S/2 - K)/(1 + S), and the total energy adds the repulsion 1/R. The derivation of the three integrals, in elliptic coordinates, is in the module physics/quantum/atom/h2plus.py.

### In the scene

The scene holds one body at rest, H2+, and stops after one second. The energy curve E(R) is the engine's, computed by golden-section search for the minimum, and the reference values are the record of simulation/datasets/h2plus.py, read from Wind (1965) as quoted by the course notes.

### Look

The minimum of the LCAO energy: R_e = 2.4928305 a0, E = -0.5648310 hartree, and the dissociation energy D_e = -1/2 - E = 0.0648310 hartree = 1.764141 eV.

The calculated values of Wind (1965), as quoted by a secondary source, a course page whose own two D_e figures differ (0.1021 and 0.10262 hartree), and not read in Wind's paper: R_e = 1.9975 a0 and D_e = 0.1021 hartree = 2.778 eV.

The model error, the LCAO minus the calculated values: the separation is 0.4953 a0 too large (24.8 per cent), and the dissociation energy is 0.0373 hartree too small, -1.014 eV (36.5 per cent). The gap is the single-exponent model's error: each 1s orbital has its exponent fixed at 1. The variable exponent is the first freedom the model omits; its size is not computed here, and the model error above is the whole gap against the calculated values.

The energy at four separations: E(1.0 a0) = -0.288366, E(2.0 a0) = -0.553771, E(2.5 a0) = -0.564829, E(4.0 a0) = -0.536866 hartree, and E(6.0 a0) = -0.509068. The energy is above -1/2 at 1.0 a0 and at 1.5 a0 (-0.495014), crosses it between 1.5 and 2.0 a0, and rises back towards it beyond the minimum: the ion binds in the window between those two crossings.

The source's experimental-derived dissociation energy is 0.10262 hartree = 2.7924 eV, which differs from its calculated 0.1021 hartree by 4.2e-4 hartree. Both are held in the record, and the comparison uses the calculated value.

### What it shows

The hydrogen atom's levels have one proton and cannot hold a second. With two protons, the electron shares its orbital, and the energy has a minimum: the chemical bond. The model has the bond's shape and the right order of magnitude, and its errors, 25 per cent in the length and 36 per cent in the energy, are the cost of a single 1s orbital per atom.

### Build it yourself

    scene.set_step_size(decimal("1", SECOND))
    scene.add_object("H2+, two protons, one electron", decimal("0", METRE), decimal("0", METRE_PER_SECOND),
                     decimal("0", METRE_PER_SECOND / SECOND))
    scene.stop_at_time(decimal("1", SECOND))
