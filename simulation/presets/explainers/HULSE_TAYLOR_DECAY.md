### The question

PSR B1913+16 is a pulsar, a neutron star of 1.438 solar masses, that circles a second neutron star of 1.390 solar masses every 7.75 hours, on an orbit of eccentricity 0.617. The pulses arrive on a clock, and the clock has been timed since 1974. Does the orbit keep its period? Newton's two-body problem says it does. Einstein's quadrupole formula says the orbit loses energy to gravitational waves, shrinks, and the period shortens: a fraction of about 2.4 parts in 10¹² per second (Weisberg and Huang, ApJ 829, 55 (2016); arXiv:1606.02744).

### The calculator's answer

Newton's orbit has a fixed energy, so a fixed semi-major axis, so by Kepler's third law a fixed period: the period derivative is 0.

The quadrupole formula, averaged over one orbit (Peters and Mathews), gives

    dP_b/dt = −(192π/5) (G𝓜/c³ · 2π/P_b)^(5/3) f(e),
    f(e) = (1 + 73/24 e² + 37/96 e⁴)(1 − e²)^(−7/2),

with the chirp mass 𝓜 = (m_p m_c)^(3/5) / (m_p + m_c)^(1/5) in solar masses. The engine's value is −2.40210 × 10⁻¹² with a standard uncertainty of 0.00200 × 10⁻¹² from the masses, and a range of ± 0.00601 × 10⁻¹² (three standard uncertainties). The printed value in the paper is −2.40263 × 10⁻¹² with a smaller uncertainty, because the paper propagates the masses' correlations; the difference is a fraction of the mass rounding.

### In the scene

The pulsar and its companion are two bodies, under Newton's gravity, at periastron, with the relative orbit's speed from the vis-viva equation, in the centre-of-mass frame. The run is one orbit, two minutes a step. The orbit closes on itself, with the period unchanged, which is what Tier 5 predicts.

### Look

The measured intrinsic decay is −2.398 × 10⁻¹² ± 0.004 × 10⁻¹² (the Galactic term of −0.025 × 10⁻¹² removed). Newton's zero lies 600 σ from it: the orbit cannot be Tier 5's orbit.

The quadrupole prediction lies 1.03 σ from the measurement, measured against its standard uncertainty, and within the prediction's range. The ratio of the measured decay to the prediction is 0.9983, which the paper prints as 0.9983 ± 0.0016.

### What it shows

Gravitational radiation takes energy from the orbit, and the orbit's period shortens by the amount the quadrupole formula gives. Over the forty years from 1975 the periastron comes earlier and earlier, a parabola in time: the shift is −1.07 s by 1980, −9.64 s by 1990, −26.8 s by 2000, and −68.58 s by 2015 (±0.06 s, one standard uncertainty), counted from 1975 at 45 233 orbits.

### Try

Each mass is an uncertainty in the prediction: a change of 0.001 solar masses in either one changes the decay by about 0.06 %, the companion's a little more than the pulsar's. The run keeps its period whatever the masses, since Newton's orbit has no decay to show.

### Build it yourself

    scene.set_axes(2)
    scene.set_step_size(decimal("120", SECOND))
    scene.set_integrator("velocity verlet")
    scene.set_gravitation(True)
    scene.add_body("Pulsar", x=place_1, v=velocity_1, gm=SUN_GM * MASS_PULSAR)
    scene.add_body("Companion", x=place_2, v=velocity_2, gm=SUN_GM * MASS_COMPANION)
    scene.stop_at_time(Quantity(PERIOD.value, SECOND))
