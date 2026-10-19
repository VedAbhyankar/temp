# An electron in a box: the levels scale as 1 over the box's width squared

### The question

An electron is confined to a box of width L with walls it cannot pass. Which energies can it have, and how do they change when the box is made wider?

### The calculator's answer

The stationary states of a particle in an infinite well have energies E_n = n² pi² hbar² / (2 m L²) (A14a.3). Each level scales as 1 / L²: halving the box quadruples every level, and doubling it divides them by four.

### In the scene

Three boxes, of 0.5, 1 and 2 nm, are solved on a grid. The run takes each level's energy from the phase its state turns through in a known time, E = -hbar Phi / t, at a coarse and a fine grid, and extrapolates the two (errors.py). The energies below are the extrapolated values, in electronvolts.

### Look

Every figure below is read from the run; the declared error is its size.

For L = 0.5 nm the run gives E_1 = 1.504121 eV, E_2 = 6.016482 eV and E_3 = 13.537070 eV, against the closed forms 1.504121, 6.016483 and 13.537086 eV.

For L = 1 nm it gives 0.376030, 1.504121 and 3.384268 eV, against 0.376030, 1.504121 and 3.384271 eV.

For L = 2 nm it gives 0.0940075, 0.376030 and 0.846067 eV, against 0.0940075, 0.376030 and 0.846068 eV.

The run agrees with the closed form at every level; the largest relative difference is 1.2 × 10⁻⁶, for n = 3 on the 0.5 nm box.

### What it shows

The levels of a box are not a set of fixed numbers: they are the box's own, and a box of 0.5 nm holds an electron at 1.5 eV where a box of 2 nm holds one at 0.094 eV. The ratio of two levels is the same in every box, 4 for E_2 over E_1, which is why the run's three boxes line up at the same n.

### Build it yourself

    scene.set_step_size(decimal("1", SECOND))
    scene.add_object("Electron in a 1 nm box", decimal("0", METRE), decimal("0", METRE_PER_SECOND),
                     decimal("0", METRE_PER_SECOND / SECOND))
    scene.stop_at_time(decimal("1", SECOND))
