### The question

PSR B1913+16 is a pulsar, a neutron star of 1.438 solar masses, that circles a second neutron star of 1.390 solar masses every 7.75 hours, on an orbit of eccentricity 0.617. The pulses arrive on a clock, and the clock has been timed since 1974. Does the orbit keep its period? Newton's two-body problem says it does. Einstein's quadrupole formula says the orbit loses energy to gravitational waves, shrinks, and the period shortens: a fraction of about 2.4 parts in 10¹² per second (Weisberg and Huang, ApJ 829, 55 (2016); arXiv:1606.02744).

### The calculator's answer

Newton's orbit has a fixed energy, so a fixed semi-major axis, so by Kepler's third law a fixed period: the period derivative is 0.

The quadrupole formula, averaged over one orbit (Peters and Mathews), gives

    dP_b/dt = −(192π/5) (G𝓜/c³ · 2π/P_b)^(5/3) f(e),
    f(e) = (1 + 73/24 e² + 37/96 e⁴)(1 − e²)^(−7/2),

with the chirp mass 𝓜 = (m_p m_c)^(3/5) / (m_p + m_c)^(1/5) in solar masses. The masses come from two more timing measurements, the periastron advance ω̇ = 4.226585 ± 0.000004 deg/yr, which fixes their sum to 2.82836 M_⊙, and the Einstein delay γ = 4.307 ± 0.004 ms, which then fixes the companion's mass. Their errors are anticorrelated, so the engine propagates from ω̇, γ, P_b and e, as the paper does. The engine's value is −2.40263 × 10⁻¹² with a standard uncertainty of 0.00006 × 10⁻¹², and a range of ± 0.00017 × 10⁻¹² (three standard uncertainties): the paper's printed −2.40263 ± 0.00005 × 10⁻¹². The two masses taken as independent, each ± 0.001 M_⊙, would give a standard uncertainty 36 times wider.

### In the scene

The pulsar and its companion are two bodies, under Newton's gravity, at periastron, with the relative orbit's speed from the vis-viva equation, in the centre-of-mass frame. The run is one orbit, two minutes a step. The orbit closes on itself, with the period unchanged, which is what Tier 5 predicts.

### Look

The measured intrinsic decay is −2.398 × 10⁻¹² ± 0.004 × 10⁻¹² (the Galactic term of −0.025 × 10⁻¹² removed). Newton's zero lies 600 σ from it: the orbit cannot be Tier 5's orbit.

The quadrupole prediction lies 1.16 σ from the measurement, measured against the combined standard uncertainty, and within 3σ, so the verdict is "agrees". From the rounded figures printed, the ratio of the measured decay to the prediction is 0.9981 ± 0.0017; the paper prints 0.9983 ± 0.0016, presumably from its unrounded intrinsic decay, 0.1σ away.

### What it shows

Gravitational radiation takes energy from the orbit, and the orbit's period shortens by the amount the quadrupole formula gives. Over the forty years from 1975 the periastron comes earlier and earlier, a parabola in time: the shift is −1.07 s by 1980, −9.65 s by 1990, −26.8 s by 2000, and −68.59 s by 2015 (± 0.0016 s, one standard uncertainty of the prediction), counted from 1975 at 45 233 orbits.

### Try

The decay goes as m_p m_c M^(−1/3). A change of 0.001 solar masses in one mass alone changes it by about 0.06 %; moved together at a fixed sum, as ω̇ holds them, by 0.002 %, since m_p and m_c differ by only 0.048 M_⊙. The run keeps its period whatever the masses, since Newton's orbit has no decay to show.

### Build it yourself

    scene.set_axes(2)
    scene.set_step_size(decimal("120", SECOND))
    scene.set_integrator("velocity verlet")
    scene.set_gravitation(True)
    scene.add_body("Pulsar", x=place_1, v=velocity_1, gm=SUN_GM * MASS_PULSAR)
    scene.add_body("Companion", x=place_2, v=velocity_2, gm=SUN_GM * MASS_COMPANION)
    scene.stop_at_time(Quantity(PERIOD.value, SECOND))
