# Davisson and Germer's beams: electrons diffract from a nickel crystal

### The question

In 1927 Davisson and Germer fired 54 V and 65 V electron beams at a nickel crystal and read the angles of the beams that came back. Did the electrons diffract, as waves do, at the angles de Broglie's wavelength predicts?

### The calculator's answer

A beam of kinetic energy E has the de Broglie wavelength h / sqrt(2 m_e E) (A14a.5). At 54 eV it is 1.66895 × 10⁻¹⁰ m. The grating constant of the surface row is d = 2.15 Å (the record's value, printed to the 0.01 Å, read as a maximum of half that unit). The first order is at sin(theta) = lambda / d, so theta = 50.92 degrees, with its standard uncertainty of 0.29 degrees from the grating's.

The 65 V beam's first order is at 45.04 degrees, with an uncertainty of 0.24 degrees.

### In the scene

The scene holds one body at rest, Nickel crystal, 54 V beam, so the sandbox has something to show. The angles and the wavelength are the closed forms, which the run of simulation/wave_runs.py reads from the record in simulation/datasets/electron_waves.py.

### Look

The measured colatitudes are 50 and 44 degrees, each with a standard uncertainty of 2.3 degrees (the paper's bound on its offset is 4 degrees, read as a maximum, so 4 / sqrt 3). The 54 V first order is 0.40 sigma from the measured 50 degrees, and the 65 V first order is 0.45 sigma from 44. Both agree.

The wavelength from the measured angle is d sin(theta) = 1.647 × 10⁻¹⁰ m, its uncertainty carried from the angle's. It agrees with the de Broglie wavelength to 0.39 sigma. It is the same measurement as the angle, so it is no second test.

### What it shows

Electrons come back from the crystal in beams, at angles set by their wavelength, which is what a wave does. The wavelength is 1.67 Å at 54 V, of the order of the spacing of atoms in the crystal, so the diffraction is strong. The apparatus is the historical one: a crystal of nickel, a beam accelerated through a known voltage, and a detector that moves round the crystal.

### Build it yourself

    scene.set_step_size(decimal("1", SECOND))
    scene.add_object("Nickel crystal, 54 V beam", decimal("0", METRE), decimal("0", METRE_PER_SECOND),
                     decimal("0", METRE_PER_SECOND / SECOND))
    scene.stop_at_time(decimal("1", SECOND))
