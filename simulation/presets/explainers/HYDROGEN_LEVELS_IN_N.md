# The levels of hydrogen fall as 1 over n squared

### The question

The radial run gives the levels of hydrogen for n = 1 to 5. Are they the Bohr levels, E_n = -E_h / (2 n²), with E_h the hartree?

### The calculator's answer

With the hartree, E_h = 27.211386 eV, the levels are E_n = -13.605693 eV / n², so the ground state is -13.605693 eV and the level n = 2 lies at a quarter of it. The non-relativistic levels take the infinite nucleus and no fine structure.

### In the scene

The scene holds one body at rest, Hydrogen, n = 1 to 5, and stops after one second. The levels are the run's, and the body plays no part in them.

### Look

Every figure is read from the run, each with its declared error, about 10⁻¹¹ hartree (about 3 × 10⁻¹⁰ eV).

n = 1: -0.500000000 hartree, the run's ratio to the ground state 1.

n = 2: -0.125000000 hartree, a ratio of 0.250000000 to the ground state.

n = 3: -0.055555556 hartree, a ratio of 0.111111111.

n = 4: -0.031250000 hartree, a ratio of 0.062500000.

n = 5: -0.020000000 hartree, a ratio of 0.040000000.

Each run level equals -1/(2 n²) hartree within its declared error, and each ratio equals 1/n².

### What it shows

The levels fall as 1 / n², so the spacing between them shrinks as n grows. The Balmer series is the set of transitions from the levels n = 3, 4, 5 to n = 2, and its lines crowd towards the series limit at 364.6 nm, where the spacing has shrunk to zero. The fine structure of Tier 16b splits each of these levels slightly, by an amount that falls as 1 / n³.

### Build it yourself

    scene.set_step_size(decimal("1", SECOND))
    scene.add_object("Hydrogen, n = 1 to 5", decimal("0", METRE), decimal("0", METRE_PER_SECOND),
                     decimal("0", METRE_PER_SECOND / SECOND))
    scene.stop_at_time(decimal("1", SECOND))
