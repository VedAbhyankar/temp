# An electron of the proton's mass: its beam diffracts at 1 degree

### The question

Keep the 54 V beam and the nickel crystal of 1927, and change one thing: the beam's particle has the proton's mass, 1836 times the electron's. How does the diffraction change?

### The calculator's answer

With the same kinetic energy, the wavelength goes as 1 / sqrt(m). The proton's wavelength is h / sqrt(2 m_p E) = 3.8948 × 10⁻¹² m, a factor sqrt(m_e / m_p) = 0.023337 of the electron's 1.66895 × 10⁻¹⁰ m (A14a.5). The first order is at sin(theta) = lambda / d, so theta = 1.038 degrees, against 50.92 degrees for the electron.

### In the scene

The scene holds one body at rest, Electron of the proton's mass. The wavelength is the closed form, with the mass replaced by the proton's, from the CODATA 2022 value in the engine's constants. Nothing else is changed, so the grating and the energy are the record's.

### Look

For the electron there is one order each side of the beam, at ±50.9 degrees; a second would need a sine above one. For the proton-mass particle there are 55 orders each side, the first at 1.038 degrees and the last at 85.1 degrees. The orders are dense where the electron's are sparse.

### What it shows

The grating's spacing is fixed by the crystal, and its diffraction pattern is set by the wavelength against that spacing, so the heavy particle's beam is a near-straight line with a fine comb of orders at its edges. The electron's small mass is what puts its diffraction at angles a detector can read. With a proton beam on the same crystal, the first order would lie one degree from the straight-through beam, and the 55 orders would fill the angles between there and 85 degrees.

### Build it yourself

    scene.set_step_size(decimal("1", SECOND))
    scene.add_object("Electron of the proton's mass", decimal("0", METRE), decimal("0", METRE_PER_SECOND),
                     decimal("0", METRE_PER_SECOND / SECOND))
    scene.stop_at_time(decimal("1", SECOND))
