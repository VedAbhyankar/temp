# The Balmer lines: the run's levels against NIST's air wavelengths

### The question

The radial Schrodinger run gives hydrogen's levels with no fine structure. Do its three Balmer lines, the transitions from n = 3, 4 and 5 to n = 2, agree with NIST's measured air wavelengths, and by how much does the fine-structure bound leave them open?

### The calculator's answer

The run's levels eps_n, in hartree, are for an infinite nucleus. The electron's reduced mass, mu / m_e = 0.99945568, takes the place of m_e (A14b.2), so a line from level n to level 2 has the vacuum wavenumber 1 / lambda = 2 R_M (eps_n - eps_2), with R_M = 1.09677583 × 10⁷ m⁻¹. For H-alpha that is 656.4696 nm in vacuum; Edlen's index of air, 1.0002762, takes it to 656.2883 nm in air.

### In the scene

The scene holds one body at rest, Hydrogen atom, at rest, so the sandbox has something to show. The lines are the run's and the record's; the body's motion plays no part in them, and the scene stops after one second.

### Look

Every figure is read from the run, with the declared error of the levels, about 10⁻¹¹ hartree.

H-alpha: the run gives 656.2883 nm in air, NIST gives 656.279 ± 0.003 nm, and the residual is -0.216 cm⁻¹.

H-beta: the run gives 486.1380 nm, NIST gives 486.135 ± 0.005 nm, and the residual is -0.126 cm⁻¹.

H-gamma: the run gives 434.0510 nm, NIST gives 434.0472 ± 0.0006 nm, and the residual is -0.201 cm⁻¹.

Each residual lies inside the bound of 0.5 cm⁻¹ that A14b.3 sets on what the Schrodinger levels leave out. That bound is the model error carried beside each line in the evidence: 0.0215 nm on H-alpha, 0.0118 nm on H-beta and 0.0094 nm on H-gamma. Against that error, each line agrees with NIST.

### What it shows

The run reproduces the lines to about 0.2 cm⁻¹ in 15 000 cm⁻¹, a relative error of 1.4 × 10⁻⁵. What it leaves out is the fine structure: the spin-orbit and relativistic shifts of Dirac's levels (Tier 16b), which are of the order of 0.1 to 0.5 cm⁻¹ for these levels. The residuals are the size of that omission, and the run cannot say more than its bound.

### Build it yourself

    scene.set_step_size(decimal("1", SECOND))
    scene.add_object("Hydrogen atom, at rest", decimal("0", METRE), decimal("0", METRE_PER_SECOND),
                     decimal("0", METRE_PER_SECOND / SECOND))
    scene.stop_at_time(decimal("1", SECOND))
