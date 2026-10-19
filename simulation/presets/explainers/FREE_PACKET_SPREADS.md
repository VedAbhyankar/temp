# A free electron packet spreads as the square root of 1 + (t/t_s)^2

### The question

An electron packet, a Gaussian of width sigma_0 = 1.000 nm at rest, is left to itself. How wide is it later, and does the wave equation's run agree with the closed form?

### The calculator's answer

A free Gaussian spreads as sigma(t) = sigma_0 sqrt(1 + (hbar t / 2 m sigma_0^2)^2) (A14a.2 for the evolution, A14a.1 for the norm). The spreading time t_s = 2 m sigma_0^2 / hbar is 1.7276 × 10⁻¹⁴ s, 17.3 fs, so at one spreading time the width is sigma_0 sqrt 2 = 1.41421 nm, and at two it is sigma_0 sqrt 5 = 2.23607 nm.

### In the scene

The Schrödinger equation is run on a grid of 30 nm by Crank–Nicolson steps, at two grid spacings and two step sizes. Richardson's extrapolation of the two runs gives the width and a declared error for each checkpoint (errors.py). The run stops at t = 2 t_s.

### Look

Every figure below is read from the run, with the declared error it carries.

At t = 0.5 t_s the run's width extrapolates to 1.118034 nm, against the closed form's 1.118034 nm; the declared error is 7.0 × 10⁻¹⁴ m.

At t = t_s the run's extrapolated width is 1.414213 nm, against 1.414214 nm, with a declared error of 2.2 × 10⁻¹³ m.

At t = 2 t_s it is 2.236067 nm, against 2.236068 nm, with a declared error of 5.6 × 10⁻¹³ m. Both differences are inside the declared errors, so the run agrees with the closed form at each checkpoint.

The norm drifts by 1.5 × 10⁻¹³ over the run, a labelled estimate.

### What it shows

A packet spreads at the rate hbar / (2 m sigma_0): the heavier the particle or the wider the packet, the slower it spreads. The width is flat for t much less than t_s and grows linearly for t much greater than t_s. An electron that starts 1 nm wide is 2 nm wide after sqrt 3 t_s, about 30 fs.

### Build it yourself

    scene.set_step_size(decimal("1", SECOND))
    scene.add_object("Electron packet, sigma 1 nm", decimal("0", METRE), decimal("0", METRE_PER_SECOND),
                     decimal("0", METRE_PER_SECOND / SECOND))
    scene.stop_at_time(decimal("1", SECOND))
