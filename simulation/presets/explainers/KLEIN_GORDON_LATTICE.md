# A Klein-Gordon field on a grid: the group velocity fails at k dx near 1

### The question

The Klein-Gordon equation for a spinless relativistic field, put on a grid by a leapfrog scheme, has a group velocity that differs from the continuum's. At what wavenumber does the grid's velocity stop being the physical one?

### The calculator's answer

The continuum's group velocity is c² k / omega, with omega² = c² k² + omega_C², omega_C = m c² / hbar (Klein 1926; Gordon 1926). The leapfrog's plane waves obey sin²(omega_h dt / 2) = s² sin²(k dx / 2) + (omega_C dt / 2)² with s = c dt / dx (A16a.1), which gives the lattice group velocity in closed form.

### In the scene

The scene holds one body at rest, Klein-Gordon field on a grid, so the sandbox has something to show. The grid is set for the carrier of a 1 MeV electron: k0 = pc / hbar c = 7.2062 × 10¹² m⁻¹, so that k0 dx = 0.2 with dx = 2.7754 × 10⁻¹⁴ m, and dt = 4.6289 × 10⁻²³ s, s = 0.5. The continuum's group velocity at k0 is 0.94108 c.

### Look

The lattice's group velocity over the continuum's, at the wavenumber k with k dx given:

k dx = 0.2: 0.99622, so 0.38 per cent low.

k dx = 1: 0.90389, so 9.6 per cent low.

k dx = 2: 0.59554, so 40 per cent low.

k dx = 3: 0.08160, so 92 per cent low.

At the Nyquist limit, k dx = pi, the lattice group velocity is zero: no wave of that wavenumber travels on the grid.

### What it shows

The grid is the Klein-Gordon field for wavenumbers well below one radian per point. Near k dx = 1 its velocities fall away from the physical ones, and past it the packet's high wavenumbers stop moving. A grid for a carrier of a given momentum must be fine enough that k dx stays well below 1, here by a factor of five. The breakdown is the grid's, and the step dx = 0.2 / k0 is the condition that keeps it out of reach.

### Build it yourself

    scene.set_step_size(decimal("1", SECOND))
    scene.add_object("Klein-Gordon field on a grid", decimal("0", METRE), decimal("0", METRE_PER_SECOND),
                     decimal("0", METRE_PER_SECOND / SECOND))
    scene.stop_at_time(decimal("1", SECOND))
