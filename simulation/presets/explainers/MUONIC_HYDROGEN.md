# Muonic hydrogen: a muon for the electron shrinks the atom 186 times

### The question

Put a muon in place of the electron of hydrogen. The muon's mass is 206.77 electron masses. How does the atom's spectrum change, and where does its H-alpha line fall?

### The calculator's answer

The reduced mass of a particle of mass m_x in units of m_e, orbiting a proton of 1836.15267 m_e, is mu = m_x m_p / (m_x + m_p) (A14b.2). For the electron it is 0.99945568 m_e. For the muon, with m_mu / m_e = 206.76828, it is 185.84083 m_e: a factor of 185.94 larger.

Every level scales with the reduced mass, so every line shrinks by the same factor. H-alpha, which is 656.4696 nm for the electron in vacuum, falls to 3.53051 nm for the muon: 351.2 eV, in the soft X-rays.

### In the scene

The scene holds one body at rest, Muonic hydrogen, and stops after one second. The masses are the CODATA 2018 records of simulation/datasets/particles.py: the muon's 1.883531627 × 10⁻²⁸ kg and the electron's 9.1093837015 × 10⁻³¹ kg.

### Look

The muon's Bohr radius is the electron's divided by 185.94: 284.7 fm, against the electron's 52 917.7 fm.

The muonic H-alpha is 3.5305 nm in vacuum, against the electron's 656.4696 nm.

### What it shows

The spectrum has the electron's form, n² pattern and all, on a wavelength scale set by the mass. The wave function at the proton is larger by (185.94)³, about 6 × 10⁶, for the muon, so the proton's finite size, about 0.84 fm, enters the muon's levels far more than the electron's; a correction this preset does not include. The reduced mass is the only mass the atom's scale knows, and it is the reason the electron's orbit is large.

### Build it yourself

    scene.set_step_size(decimal("1", SECOND))
    scene.add_object("Muonic hydrogen", decimal("0", METRE), decimal("0", METRE_PER_SECOND),
                     decimal("0", METRE_PER_SECOND / SECOND))
    scene.stop_at_time(decimal("1", SECOND))
