# Tier 14a: waves of matter

This is the first section of Tier 14a's notes. It covers the slice that opens the quantum line: the trigger, the equation, the grid and its operators, the Crank-Nicolson step with its error, and the two runs with their closed forms. The Scene, the sandbox views and the remaining presets are later slices.

## The trigger

The trigger that opens 14a is Davisson and Germer's. A beam of classical particles (Tiers 2 and 7) carries no wavelength, and a smooth reflecting wall gives it no maximum tied to a lattice's spacing. Davisson and Germer (Phys. Rev. 30, 705 (1927)) measured an intensity maximum at 50 degrees from the normal for 54 eV electrons on a nickel crystal, with the row spacing d = 2.15 Å. Tier 11d's grating condition, d sin θ = m λ, describes this peak for light; the wavelength a classical particle lacks is de Broglie's. The test is `tests/test_tier14a_davisson_germer.py::test_a_beam_of_54_ev_electrons_peaks_at_fifty_degrees_on_nickel`. It failed on the classical model before 14a and passes with de Broglie's wavelength, the grating's first order at 50.9°, and the tolerance of 1°.

The classical atom's collapse is 14b's trigger, by the coordinator's ruling of 2026-10-12 (CLAUDE.md rule 8): hydrogen's stationary states are a 14b result, so the atom waits for 14b. The rest of this section is that trigger, as the Tier 11c test states it.

### The classical atom, 14b's trigger

Tier 11c gives a charge an orbit and a radiated power. Larmor's formula (Larmor, 1897) gives the power of a charge q with acceleration a:

    P = q² a² / (6 π ε₀ c³).

An electron on the Bohr radius, a₀ = 5.29177 × 10⁻¹¹ m, is pulled by the Coulomb force, so its acceleration is a = k e² / (m a₀²), with k = 1/(4π ε₀). Its energy is E = −k e² / (2r). Energy lost at rate P shrinks the orbit, and the two relations combine into

    dr/dt = −(4/3) (k e² / m)² / (c³ r²),   so   r³ = r₀³ − 4 r_e² c t,

with r_e = k e² / (m c²) = 2.818 × 10⁻¹⁵ m the classical electron radius. The radius reaches zero at

    t = r₀³ / (4 r_e² c) = 1.56 × 10⁻¹¹ s.

Hydrogen is observed to last indefinitely, with an ionization energy of 13.598 eV (NIST, the plan's figure, last digit not re-checked against the NIST table here). The classical model fails at this point, and the trigger test is `tests/test_tier11c_classical_atom.py::test_an_electron_orbiting_a_proton_keeps_its_orbit`, kept as written and registered as 14b's. The test asserts that the radius cubed stays above (10⁻¹³ m)³ at 2 × 10⁻¹¹ s. It is a strict expected failure: the classical model gives r³ = −4.2 × 10⁻³² m³ at that time, so the orbit fails. A model keeps the orbit only through the stationary states, which are 14b's result; 14a does not supply them.

## The equation

The equation is Schrödinger's (Schrödinger, 1926). Its time-dependent form for a particle of mass m in a potential V is

    i ħ ∂ψ/∂t = −(ħ²/2m) ∂²ψ/∂x² + V ψ.

De Broglie (1924) proposed that a particle of momentum p has a wave of wavelength λ = h / p and frequency E / h. A wave of that frequency and wavelength, for a free particle with E = p² / 2m, obeys the equation above with V = 0: the plane wave e^{i(px − Et)/ħ} satisfies it exactly. The factor i in front of the time derivative is what makes the equation first order in time, so the phase rotates at the energy and the norm is conserved.

Planck's constant is exact by the SI of 2019, h = 6.62607015 × 10⁻³⁴ J s, so ħ = h / 2π = 1.0545718 × 10⁻³⁴ J s is exact too (A14a.4). The electron's mass, CODATA 2018 (Tiesinga et al., Rev. Mod. Phys. 93, 025010, 2021), is m = 9.1093837015(28) × 10⁻³¹ kg; the engine carries three standard uncertainties, so its range is ±8.4 × 10⁻⁴⁰ kg. Why ħ is small: a 1 g ball at 1 m/s has a wavelength of 6.6 × 10⁻³¹ m, far below anything a balance or a plate can register. The electron's wavelength at 1 eV is about 1.2 nm.

Sources: de Broglie, L. (1925), "Recherches sur la théorie des quanta", Annales de Physique, 10e série, tome 3, pp. 22–128 (his 1924 thesis). The volume and pages agree across bibliographic records; the original was not read. Schrödinger, E. (1926), "Quantisierung als Eigenwertproblem", Annalen der Physik 79, pp. 361–376 (stationary states), with the same status: the first page and range agree across bibliographic records, the original was not read. The time-dependent equation, part IV, Annalen der Physik 81, p. 109, is unverified.

## Diffraction of matter

De Broglie's wavelength for a kinetic energy E is λ = h / √(2 m E), below c (A14a.5). For E = 54 eV, with CODATA 2018's electron mass, λ = 1.66895 Å. The relativistic momentum shortens λ by at most E / (4 m c²) of itself, which is 2.6 × 10⁻⁵ at 54 eV; the engine's bound contains the exact relativistic value.

A row of spacing d, scattering a beam of wavelength λ, has its orders at sin θₘ = m λ / d (Tier 11d's `orders`, A11.69). With d = 2.15 Å the first order lies at θ₁ = 50.92° from the normal, and the second is closed (2λ / d > 1).

The figures, against the printed measurements (`davisson_germer_1927` in `simulation/wave_runs.py`). Each measured figure is printed to two places, so its σ is the printed half-unit over √3, a maximum's σ (A0.40). Decision 2 labels such a σ optimistic.

| Figure | Run | Measured | σ (printed) | Separation | Verdict |
|---|---|---|---|---|---|
| Wavelength, Å | 1.66895 ± 1.6 × 10⁻⁹ | 1.65 | 0.0029 | 6.6σ | disagrees |
| First-order angle, degrees | 50.92 ± 0.58 | 50 | 0.29 | 3.2σ nominal, 1.2σ least | agrees |

The angle's range is wide because the printed 2.15 Å enters the prediction with its own printed σ. The wavelength disagrees at the printed precision. Davisson and Germer compared their wavelength with de Broglie's and found agreement, so an honest σ for their 1.65 Å is wider than the printed half-unit, and this verdict depends on that σ. The paper's own uncertainty was not reached.

The figures themselves were checked against secondary texts only. A bibliographic search gave 54 V, the peak at 50°, and 1.65 Å. A McMaster text gives the row spacing 2.15 Å with the beam at 50°. The Phys. Rev. 30, 705 (1927) citation was not reached in a record; one secondary source calls the 1927 report a Nature paper. The APS record could not be fetched from the sandbox. The primary source is open.

## The grid and the Laplacian

The wave function is held at the points x_j = x₀ + j dx, j = 0, …, n − 1, a uniform grid of spacing dx. The wave function is zero at the two walls, one spacing beyond the first and the last point (A14a.3). The second derivative on the grid is the second difference

    ∂²ψ/∂x² at x_j  ≈  (ψ_{j+1} − 2 ψ_j + ψ_{j−1}) / dx²,

with ψ = 0 at the walls. Its error is (dx²/12) ∂⁴ψ/∂x⁴ at each point, second order in dx.

The Hamiltonian H = −(ħ²/2m) ∂²/∂x² + V acts on a grid wave function as a tridiagonal matrix. Its diagonal is ħ²/(m dx²) + V_j and its neighbour off-diagonal is −ħ²/(2m dx²). The two forms, a function applied to ψ and the bands, are tested to agree (`tests/test_tier14a_grid.py`).

A worked check on the grid: a sine sin(k π x / L) between walls at 0 and L is an eigenvector of the discrete Laplacian. Its eigenvalue is −(2/dx²)(1 − cos(k π dx / L)), which equals −(k π / L)² times (1 − (k π dx / L)² / 12 + …). With L = 1 nm and 99 interior points, dx = 0.01 nm, and for k = 1 the relative error is 8.2 × 10⁻⁵.

## Crank-Nicolson, and why it keeps the norm

The Crank-Nicolson scheme (Crank and Nicolson, 1947) averages the explicit and implicit steps. With τ = dt / 2ħ,

    (1 + i τ H) ψⁿ⁺¹ = (1 − i τ H) ψⁿ.

The left side is tridiagonal, with diagonal 1 + i τ (ħ²/m dx² + V_j) and off-diagonal i τ (−ħ²/2m dx²). The system is solved by the Thomas algorithm (Thomas, 1949; Press et al., Numerical Recipes, §2.4): a forward sweep divides each row by its pivot and eliminates the lower band, then a back substitution runs from the last point to the first. The solver is `thomas_solve` in `engine/tier14a_waves_of_matter/schrodinger.py`, and it is tested against dense elimination with partial pivoting on a random complex system of 12 rows (agreement to 10⁻¹³).

Why the norm is kept. For a Hermitian H, the matrix U = (1 + i τ H)⁻¹ (1 − i τ H) is unitary: U† U = 1 holds whenever H = H†. So in exact arithmetic the norm ∫|ψ|² dx is unchanged by each step, for any dt and any V. The explicit step ψ − i (dt/ħ) H ψ does not keep the norm. Its norm changes by (dt/ħ)² ⟨Hψ|Hψ⟩ per step, since the cross terms cancel when ⟨ψ|Hψ⟩ is real. For the packet at dt = t_s / 500 the explicit step changes the norm by 7.5 × 10⁻⁷ in one step, against a budget of 7.8 × 10⁻¹⁴, while the Crank-Nicolson step changes it by 4 × 10⁻¹⁶. The test `test_explicit_euler_breaks_the_budget_in_its_first_step` asserts the first gap, and the second is inside the budget.

Rounding. In binary64 the norm drifts by rounding only. The budget for one step is a count of operations: (2n + 96) u, with u = 2⁻⁵³, from n terms in the norm's sum and about 48 rounded operations at each point of the step (A14a.2). It is the worst case of the counted operations, so it bounds the drift and is not a measurement. `evolve` checks each step against it and refuses the step that breaks it (`StepBudgetError`). The measured drift in the presets is far below the budget: after 1000 steps on 301 points the norm is off by 2.9 × 10⁻¹⁴, and after 2000 steps on 601 points by 3.7 × 10⁻¹³. The budget per step on those grids is 7.8 × 10⁻¹⁴ and 1.4 × 10⁻¹³.

## Readings of a wave

The probability density is |ψ|², and every reading is a Riemann sum with the spacing dx: the norm ∫|ψ|² dx, the mean place ⟨x⟩ = ∫x|ψ|² dx / norm, the spread σ_x = √⟨(x − ⟨x⟩)²⟩ with the second moment summed about the mean in two passes, and the overlap ⟨a|b⟩ = ∫a* b dx. The packet's spread is σ_x. A wave of norm two is refused at the start (A14a.1), since its probability would not integrate to one (`require_unit_norm`).

## The method and its error

Declared errors come from two runs. The coarse run has spacing dx and step dt; the fine run has both halved. Crank-Nicolson's truncation error is O(dt² + dx²), second order in each, so for a reading R with error C h²,

    R_fine − R_coarse = C h² (1 − 1/4),   and the fine run's error ≈ (R_coarse − R_fine) / 3.

Richardson (1911) extrapolates to R_fine + (R_fine − R_coarse)/3, and the estimate of the fine run's error is |R_fine − R_coarse| / 3. The estimate is an estimate from the two runs: its order is the leading one, and the tests check the ratio of the two runs' errors against 4. Decision 8 of `docs/plans/decisions.md` lets Richardson's estimates stand as declared errors when the closed form checks them.

The check on the box (`tests/test_tier14a_presets.py::test_the_grid_error_falls_as_the_square_of_the_spacing`) is the second-order test: the ratio of the coarse to the fine error of the first level is 4 within 5 per cent. The packet's spread gives the same ratio: its relative error at 2 spreading times is −1.00 × 10⁻³ on the coarse run and −2.50 × 10⁻⁴ on the fine one.

Energy from the phase. For a grid stationary state with energy E, the overlap with the initial state rotates as e^{−iEt/ħ}. Crank-Nicolson rotates an eigenstate by (1 − iα)/(1 + iα) per step, with α = E dt / 2ħ, so the phase per step is −2 arctan α = −2α + (2/3)α³ and the energy read from the total phase is low by the relative amount α²/3. On the coarse box run α = π / 500 and that amount is 1.3 × 10⁻⁵, which Richardson removes with the fine run at half the step.

## The two presets

Both runs are in `simulation/wave_runs.py`, built from the engine's grid, Crank-Nicolson step and readings only. They are not yet in the sandbox's preset catalogue; that needs the Scene's wave function (a later slice).

### A free packet spreads

A Gaussian packet at rest, ψ(x, 0) = (2π σ₀²)^(−1/4) exp(−x² / 4σ₀²), with σ₀ = 1 nm, spreads by the closed form

    σ(t) = σ₀ √(1 + (ħ t / (2 m σ₀²))²).

The spreading time is t_s = 2 m σ₀² / ħ = 1.7276 × 10⁻¹⁴ s. The coarse run has dx = 0.1 nm and dt = t_s / 500; the fine run, dx = 0.05 nm and dt = t_s / 1000. Both run to 2 t_s on a grid from −15 nm to 15 nm. The readings, in nm:

| t / t_s | coarse | fine | extrapolated | declared error | closed form | agrees |
|---|---|---|---|---|---|---|
| 0.5 | 1.117755 | 1.117964 | 1.118034 | 6.98 × 10⁻⁵ | 1.118034 | yes |
| 1.0 | 1.413330 | 1.413993 | 1.414213 | 2.21 × 10⁻⁴ | 1.414214 | yes |
| 1.5 | 1.801216 | 1.802385 | 1.802775 | 3.90 × 10⁻⁴ | 1.802776 | yes |
| 2.0 | 2.233833 | 2.235509 | 2.236067 | 5.59 × 10⁻⁴ | 2.236068 | yes |

At 2 t_s the extrapolated width is within 1 × 10⁻⁶ nm of the closed form, and its declared error is 5.6 × 10⁻⁴ nm. The run takes about 4 seconds for both grids. The width agrees at every checkpoint, and the tests assert that (`tests/test_tier14a_presets.py::test_the_free_packet_spreads_as_sigma_zero_root_one_plus_t_squared_within_the_declared_error`).

### An electron in a box

A box of width L = 1 nm, with walls at 0 and L, has the stationary states ψ_n = √(2/L) sin(n π x / L) and the energies

    E_n = n² π² ħ² / (2 m L²).

The run starts from the grid's own stationary state, the discrete sine sin(n π (j+1) / (M+1)), normalized. That state is an exact eigenvector of the discrete Hamiltonian, so the run's phase after half a period of the first level is set by the discrete energy alone, and the energy read from the phase is compared with E_n. Coarse: M = 99 interior points, dt = T₁ / 500. Fine: M = 199 points, dt = T₁ / 1000, with T₁ = 2π ħ / E₁ = 1.1 × 10⁻¹⁴ s.

| n | closed form, eV | coarse, eV | fine, eV | extrapolated, eV | declared error, eV | relative error of extrapolation |
|---|---|---|---|---|---|---|
| 1 | 0.37603 | 0.375994 | 0.376021 | 0.376030 | 9.0 × 10⁻⁶ | −1.6 × 10⁻⁹ |
| 2 | 1.50412 | 1.503310 | 1.503918 | 1.504121 | 2.0 × 10⁻⁴ | −8.3 × 10⁻⁸ |
| 3 | 3.38427 | 3.378175 | 3.382744 | 3.384268 | 1.5 × 10⁻³ | −1.2 × 10⁻⁶ |

All three levels agree with the closed form inside the declared error, and the first level's coarse error is 4 times its fine error to within 5 per cent. The grid's own discrete energy for n = 1 differs from E₁ by the factor 1 − (π dx / L)²/12 = 1 − 8.2 × 10⁻⁵ on the coarse grid, which is the error the extrapolation removes. The test is `tests/test_tier14a_presets.py::test_the_box_levels_agree_with_n_squared_pi_squared_hbar_squared_over_2_m_L_squared`.

## What this slice leaves out

The Scene's wave function and the sandbox views (|ψ|² as a curve, the phase as colour, a "measure position" control); the black body, photoelectric and tunnelling presets; the double slit; the atom (14b, which makes the trigger test pass); spin and measurement (14c); the Ehrenfest limit and the harmonic well's breathing, which need the mean-value readings beyond this slice's; two and three dimensions. The assumptions registered are A14a.1 to A14a.4; A14a.5 onward belong to 14b and later.

## Literature

Adams, A., MIT 8.04 Spring 2013, lectures 1 to 6 (the double slit, de Broglie, the wave function, the Schrödinger equation); Feynman, Leighton and Sands, *The Feynman Lectures on Physics*, vol. III, ch. 1 to 3; Susskind and Friedman, *Quantum Mechanics: The Theoretical Minimum*, lectures 1 to 4; Griffiths, *Introduction to Quantum Mechanics*, 2nd ed., ch. 1 and 2 (the infinite square well, the free particle); Crank and Nicolson, Proc. Camb. Phil. Soc. 43 (1947) 50; Thomas, L. H. (1949), Columbia University tech. rep.; Press et al., *Numerical Recipes*, §2.4; Higham, *Accuracy and Stability of Numerical Algorithms*, 2nd ed., §3 and §9; Richardson, L. F. (1911), Phil. Trans. R. Soc. A 210, 307.
