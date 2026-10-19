# Tier 16a: relativistic waves

This is the first section of Tier 16a's notes. It covers the trigger, the Klein–Gordon equation and its leapfrog grid, and the Dirac equation with zitterbewegung. The Klein step is the second section, added with its test and its check on A16a.4.

Units in the Dirac tests are ħ = c = m = 1: lengths are in ħ/mc and times in ħ/mc². The Klein–Gordon grid keeps SI values.

## The trigger

Tier 14a's Schrödinger equation gives a free particle the energy E = p²/2m (A14a.5). At 1 MeV of kinetic energy the group velocity that this energy gives a packet is

    v_S = dω/dk = ħk/m = √(2E/m) = c √(2E/mc²) = 1.978 c,

using mc² = 0.511 MeV for the electron. The bound v < c (A13.4) is broken by almost a factor of two.

The relativistic momentum of 1 MeV of kinetic energy is pc = √(E² + 2Emc²) = 1.4220 MeV. The total energy is E + mc² = 1.5110 MeV, so the packet's group velocity is

    v_R = c² p / (E + mc²) = 0.9411 c,

below c. The test `tests/test_tier16a_trigger.py` holds the Schrödinger value as a strict expected failure. It passes as a failure until a relativistic dispersion replaces E = p²/2m, which is this tier's work.

## The Klein–Gordon equation

Klein (1926) and Gordon (1926) took the relativistic energy relation E² = p²c² + m²c⁴ and made it an equation for a wave. The operators are E → iħ∂_t and p → −iħ∂_x, which give E e^{i(px − Et)/ħ} = iħ∂_t e^{…} and p e^{…} = −iħ∂_x e^{…}. Applied to a field ψ(x, t), the relation becomes

    −ħ² ∂_t² ψ = −ħ²c² ∂_x² ψ + m²c⁴ ψ,

and dividing by −ħ²c²,

    (1/c²) ∂_t² ψ − ∂_x² ψ + (mc/ħ)² ψ = 0.

The equation is second order in time, so it needs ψ and ∂_t ψ at the start.

A plane wave exp(i(kx − ωt)) solves it when ω² = c²k² + ω_C², with the Compton frequency ω_C = mc²/ħ. The group velocity is

    v_g = dω/dk = c²k/ω.

Since ω² − c²k² = ω_C² > 0, the ratio v_g/c = ck/ω is below 1 for every k. The packet moves below c, which is the trigger's answer.

The equation has a density ρ = (iħ/2mc²)(ψ* ∂_tψ − ψ ∂_tψ*). For ψ = e^{−iEt/ħ} it gives ρ = (E/mc²)|ψ|², which is positive for E > 0 and negative for E < 0. The density is not positive for every solution, and this is the first sign that the equation describes a single particle only for one sign of the energy. The field is complex (A16a.2).

### The leapfrog scheme

With the grid spacing dx, the time step dt and s = c dt/dx, the scheme is

    ψ^{n+1}[j] = 2ψ^n[j] − ψ^{n−1}[j] + dt² (c² (ψ[j+1] − 2ψ[j] + ψ[j−1])/dx² − ω_C² ψ^n[j]).

For the plane wave ψ^n_j = g^n e^{ikj dx}, the second difference of e^{ikx} is −4 sin²(k dx/2) times the wave itself. Put α = dt² (4c² sin²(k dx/2)/dx² + ω_C²). The step becomes

    g^{n+1} − (2 − α) g^n + g^{n−1} = 0.

Write 2 − α = 2 cos θ. The roots are e^{±iθ} with θ = ω_h dt for the grid's frequency ω_h, and the condition 1 − cos θ = α/2 gives

    sin²(ω_h dt/2) = s² sin²(k dx/2) + (ω_C dt/2)².

The roots lie on the unit circle when cos θ is real, which holds when |1 − α/2| ≤ 1, that is, when 0 ≤ α ≤ 4. The left inequality holds for every k. The right one holds for every k when its largest value is at most 4, and the largest value of sin² is 1 (at k dx = π). The step is therefore stable exactly when

    s² + (ω_C dt/2)² ≤ 1.

This is the bound A16a.1, and `check_stability` in `engine/tier16a_relativistic/klein_gordon.py` refuses a step past it on the line of its check. The bound implies c dt ≤ dx.

### The lattice group velocity

Differentiating the dispersion relation in k, the left side gives sin(ω_h dt)(dt/2) dω_h/dk and the right side gives s² sin(k dx)(dx/2). Hence

    v_h = dω_h/dk = c² (dt/dx) sin(k dx) / sin(ω_h dt),

which tends to c²k/ω as dt and dx go to zero. For a massless field with s < 1, expanding the dispersion gives ω_h = ck (1 − (1 − s²)(k dx)²/24) and

    v_h ≈ c (1 − (1 − s²)(k dx)²/8).

At s = 1 the massless field has no error, and the error grows as s falls. The test `test_the_lattice_group_velocity_is_the_derivative_of_the_lattice_frequency` checks the closed form against a central difference. The test for the packet's measured velocity uses the leading term as its own check.

### The start of the run

The leapfrog needs ψ at two times. The start is the second-order Taylor step back, ψ(−dt) = ψ − dt ψ_t + (dt²/2) ψ_tt, with ψ_tt = c² ∇²ψ − ω_C² ψ. The packet's initial rate ψ_t is the carrier's rate at ω(k0) with the envelope moved at the group velocity c²k0/ω(k0). The envelope moves correctly to first order in its width, and the second-order error is labelled as an estimate, (1/(2σk0))², with no bound claimed (A16a.2).

For the 1 MeV packet, σ = 3 pm and k0 = 7.2 × 10¹² m⁻¹, so the estimate is 5.4 × 10⁻⁴. The test measures the packet's group velocity from the run between steps 100 and 600 and checks it against the lattice's closed form within four times that estimate. The test passes.

## The Dirac equation in one dimension

Dirac (1928) asked for a first-order equation whose square gives E² = p²c² + m²c⁴. Write

    E = c α p + β mc²,

with operators α and β. Squaring gives E² = c²p² α² + m²c⁴ β² + c p mc² (αβ + βα). The square matches the relation when α² = β² = 1 and αβ + βα = 0. In one space dimension two 2 × 2 matrices do this: α = σ_x and β = σ_z. Their anticommutation is σ_xσ_z + σ_zσ_x = 0, and each squares to the identity.

With p = −iħ∂_x the equation is

    iħ ∂_t ψ = (−iħc σ_x ∂_x + mc² σ_z) ψ.

The operator H = cσ_x p + mc²σ_z commutes with translations, so each wavenumber k = p/ħ gives a 2 × 2 matrix H(k) = ħck σ_x + mc²σ_z. Because H(k)² = E² I, the eigenvalues are ±E, with E = √((ħck)² + (mc²)²). The eigenvector of +E is (ħck, E − mc²), and that of −E is (ħck, −E − mc²).

The projectors onto the two branches are P_± = (1 ± H/E)/2. They satisfy H P_± = ±E P_±, and P_+ + P_− = 1. The positive branch carries the particle. The negative branch belongs to the same solutions, and a packet containing both branches shows the interference that gives zitterbewegung.

The Dirac equation in 1+1 dimensions is solved here on a periodic grid by its exact Fourier modes, in `engine/tier16a_relativistic/dirac.py`. Each mode evolves by exp(−iH(k)t) = cos(Et) − i sin(Et) H/E, which is exact in time. The grid error is spatial only, and A16a.3 refuses a packet whose spectrum at the Nyquist wavenumber π/dx is above 10⁻⁸ of its peak.

## Zitterbewegung

A packet containing both branches has a position that oscillates about its mean path. Schrödinger (1930, source unverified here) named the oscillation zitterbewegung. The derivation below uses the Heisenberg equations of the operators, with p conserved.

Write H = cpσ_x + mc²σ_z and E² = c²p² + m²c⁴. The velocity is

    ẋ = (i/ħ)[H, x] = cσ_x.

The commutators with H are [H, σ_x] = 2i mc² σ_y, [H, σ_y] = 2i (cpσ_z − mc²σ_x) and [H, σ_z] = −2i cp σ_y. Put Q = cpσ_z − mc²σ_x. Then

    σ̇_x = −(2mc²/ħ) σ_y,   σ̇_y = −(2/ħ) Q,   Q̇ = (2E²/ħ) σ_y.

Hence Q̈ = −Ω² Q with Ω = 2E/ħ. Solving with the initial values Q(0) and σ_y(0), and using Q(0)² = E², gives Q(t) = Q(0) cos Ωt + E σ_y(0) sin Ωt. Since σ_x = (cp/E²) H − (mc²/E²) Q, the velocity is

    ẋ = (c²p/E²) H − (mc³/E²) Q(t).

The first term is constant in time. On a positive-energy state, H = E, and it is the group velocity c²p/E. The second term oscillates at Ω = 2E/ħ. Integrating it gives

    x(t) = x(0) + (c²p/E²) H t − (ħmc³/2E³) [Q(0) sin Ωt + E σ_y(0)(1 − cos Ωt)].

At p = 0 the position oscillates at 2mc²/ħ with the amplitude ħ/2mc, which is 0.5 in the tests' units. The Compton length ħ/mc sets the scale of the jitter, and the frequency is that of the energy gap between the branches, 2E.

### The packet's numbers

Every figure of this section and of the Klein step's is computed in binary64 floats and Python's `complex` and is
an estimate; no range is proven for it (`docs/rigor/tier16a_audit.md`, "For the gate").

The packet is a Gaussian of width σ = 6, centred at L/2 on a periodic grid of 192 points over L = 96, with spinor (1,1)/√2 and no projection. The sampling is 61 times from 0 to 30. The measured values are:

- the dominant frequency 2.00645, against 2 (a difference of 0.32%, inside the test's 1%);
- the amplitude 0.47886, against 0.5 (a difference of 4.2%).

A positive-energy packet, projected onto P_+ mode by mode, shows no oscillation: its second differences of ⟨x⟩ fall below the test's bound of 10⁻⁹. The mixed packet's second differences are above 10⁻³.

The frequency shift comes from the packet's momentum spread. The packet's momentum variance is ⟨p²⟩ = 1/(4σ²) = 1/144, and the packet's energy is spread about 1 + p²/2, so the mean frequency is 2⟨E⟩ = 2 + ⟨p²⟩ = 2.00694. The computed weighted mean of 2E is 2.00691.

The amplitude falls short of 0.5 because each momentum mode carries less than the rest-frame amplitude. Let s = (1,1)/√2 and z_p = ⟨s| P_+(p) σ_x P_−(p) |s⟩. The mode's σ_x oscillates as 2 Re(z_p e^{2iE_p t}), so its position amplitude is |z_p|/E_p, and at p = 0 this is 1/2. For p ≠ 0 the spinor s is not an eigenvector of H, and |z_p|/E_p falls below 1/2. The weighted mean of |z_p|/E_p over the packet is 0.4949.

The mode sum

    ⟨x⟩_osc(t) = Σ_p |f_p|² Re( z_p e^{2iE_p t} / (iE_p) ) / Σ_p |f_p|²

with f_p the Fourier coefficients of the packet's envelope reproduces the measured frequency 2.00645 and amplitude 0.47886 to the printed digits. The frequency peak lies below the weighted mean of 2E, since each mode's amplitude falls as p grows, and the mode sum shows the same peak. That mode sum was computed in a scratch script outside the repository; its function and test are not yet in the code.

## The Klein step

For a Schrödinger equation with E < V0, a step of height V0 sends the wave back with R = 1. The transmitted wave decays as exp(−κx), and its probability current is zero in the steady state.

For the Dirac equation the step is V(x) = V0 for x > x_s and 0 for x < x_s, added to H as a multiple of the identity. Take an incident positive-energy wave, E > mc². On the right, the local energy is E − V0. When V0 > E + mc², the local energy is below −mc², and the transmitted wave has local momentum −q with q = √((E − V0)² − 1). Its group velocity p/(E − V0) is positive, so the wave moves to the right and carries current. This is Klein's result (Klein 1929).

### The matching

With p = √(E² − 1) on the left, the spinor is continuous at x_s, since the equation is first order. The incident spinor is (p, E − 1), the reflected one (−p, E − 1) and the transmitted one (−q, E − V0 − 1). With the amplitudes 1, r and t, the two continuity conditions are

    −p r + q t = −p,     (E − 1) r − (E − V0 − 1) t = −(E − 1).

Cramer's rule gives r = (p(E − V0 − 1) + q(E − 1))/Δ and t = 2p(E − 1)/Δ, with Δ = p(E − V0 − 1) − q(E − 1). Writing κ = √((E + 1)(V0 − E + 1)/((E − 1)(V0 − E − 1))), the reflected flux share is

    R = r² = ((1 − κ)/(1 + κ))²,

and the transmitted share is T = t² q(1 − (E − V0))/(p(E − 1)) = 1 − R. The flux balance is a check on the algebra: `test_the_transmitted_current_is_non_zero_and_the_flux_balances` tests it to rounding.

Two limits fix the shape of R. At the threshold V0 = E + 1, κ → ∞ and R = 1. For V0 → ∞, κ → √((E + 1)/(E − 1)), and R stays below 1:

    R_∞ = ((√(E + 1) − √(E − 1))/(√(E + 1) + √(E − 1)))².

At E = 2 mc² this is R_∞ = 7 − 4√3 = 0.072. Above the threshold the transmitted current is never zero, which is the Klein paradox.

### The numbers

The test uses E = 2 mc² and V0 = 6 mc². Then κ² = (3·5)/(1·3) = 5, and R = (7 − 3√5)/2 = 0.1459, T = 0.8541. The step is a sharp one at a grid point, and A16a.4 refuses any step with V0 ≤ E + mc² or an incident energy at or below mc².

### The time evolution

The packet is a Gaussian of width σ = 3 on the carrier e^{i√3 x}, placed 20 units to the left of the step at x = 48 on a periodic grid of length 96. Each Fourier mode is projected onto P_+, so the packet has positive energy. The step is split from the free equation. Each step applies half the potential's phase, evolves each mode exactly with `dirac._evolve_mode`, and applies the other half of the phase. The run lasts to t = 40, when both halves of the packet are clear of the step, and R is the share of the norm left of x_s.

The packet averages the formula over its energy spread. The prediction is R̄ = Σ w_k R(E_k) / Σ w_k, with weights from the modes of positive momentum, and it equals 0.1474.

### The convergence study

The free step is exact in each mode, so two errors remain: the splitting of the potential from the free step, which falls with dt, and the grid's representation of the sharp step, which falls with dx. The table gives the measured R at t = 40 for each pair, with the packet's width σ = 3, its carrier √3 and the step's height and place fixed. The step is sharp at every dx: V = 0 at the grid point x = 48 and V = V0 at each point to its right.

| dx | dt = 0.2 | dt = 0.1 | dt = 0.05 | dt = 0.025 | R̄ − R (dt = 0.025) |
|---|---|---|---|---|---|
| 0.5 | 0.08116 | 0.08218 | 0.08245 | 0.08252 | 0.06492 |
| 0.25 | 0.12786 | 0.12806 | 0.12817 | 0.12820 | 0.01924 |
| 0.125 | 0.14290 | 0.14239 | 0.14240 | 0.14241 | 0.00503 |
| 0.0625 | 0.13917 | 0.14620 | 0.14617 | 0.14617 | 0.00127 |
| 0.03125 | 0.13866 | 0.14534 | 0.14712 | 0.14712 | 0.00032 |

The prediction is R̄ = 0.147441. The splitting error is of second order in dt: at dx = 0.25 it falls by 3.6 and then 3.9 as dt halves from 0.1 to 0.0125, and in the dt = 0.025 column it is below 3 × 10⁻⁶ in every row from dx = 0.25 down. Its constant grows as dx falls, since the commutator of the sharp step with the free step reaches the grid's highest wavenumbers; at dt = 0.2 the grids with dx ≤ 0.0625 are outside the regime. In the dt = 0.025 column the gap R̄ − R falls by 3.37, 3.84, 3.94 and 3.97 as dx halves: the grid error is of second order in dx, and the coarsest grid is not yet in that regime. Richardson's rule with the order 2,

    R_ext = R(dx/2) + (R(dx/2) − R(dx))/3,

gives 0.14294 from dx = 0.5 and 0.25, 0.14715 from 0.25 and 0.125, 0.14742 from 0.125 and 0.0625, and 0.147440 from 0.0625 and 0.03125. The last differs from R̄ by 1 × 10⁻⁶. The gap closes, and its cause is the grid's sharp step alone.

A second representation of the step, with V0/2 at the grid point x = 48, converges to the same value from above: R = 0.19018, 0.15777, 0.15000 and 0.14808 at dx = 0.25 to 0.03125, gaps falling by 4.1, 4.0 and 4.0, and the extrapolation 0.147440. The limit does not depend on how the grid samples the step.

The packet's energy spread is resolved by the study. The single-energy value is R(2) = (7 − 3√5)/2 = 0.145898, and the packet's average R̄ lies 0.0015 above it, since R(E) falls as E rises and the spread samples the curve on both sides. The extrapolation agrees with R̄ to 10⁻⁶ and differs from R(2) by 1500 times that. The packet holds no negative energy at the start, since each mode is projected onto P_+; the negative-energy states it reaches on the right of the step are the transmitted wave itself, whose share is T.

The study ran a copy of `klein.scatter` written with fast transforms, outside the repository, so its table cannot be
reproduced from the repository and stands as an estimate until the copy is added (open); at dx = 0.25 and 0.5 it gives the module's values to the printed digits. The order 2 is observed in the table. It is not derived here, and no bound on the grid error is claimed: the grid samples a step, and the spinor's derivative jumps there, so the spectral sums converge only algebraically.

The test `test_the_extrapolated_reflection_of_a_dirac_packet_matches_the_formula` runs the module at dx = 0.25 and 0.125 with dt = 0.1, extrapolates with the order 2 and checks the result against R̄. With dt = 0.1 the splitting adds 1.4 × 10⁻⁴ at dx = 0.25 and 2 × 10⁻⁵ at dx = 0.125. The study puts the extrapolation from this pair 2.8 × 10⁻⁴ below R̄ (an estimate, the next term of the grid error), and the test allows three times that. It is marked slow: with the naive transforms the two runs take about two minutes.

## Literature

The sources below are the ones the tier cites. Each is marked with its status. Crossref records were fetched for the bibliographic details; no original page was read.

- Klein, O. (1926), "Quantentheorie und fünfdimensionale Relativitätstheorie", Zeitschrift für Physik 37, 895–906, doi:10.1007/BF01397481. Crossref confirms the title, the volume, the pages and the year. The original was not read.
- Gordon, W. (1926), "Der Comptoneffekt nach der Schrödingerschen Theorie", Zeitschrift für Physik 40, 117–133, doi:10.1007/BF01390840. Crossref confirms the record. The original was not read.
- Dirac, P. A. M. (1928), "The quantum theory of the electron", Proceedings of the Royal Society A 117, 610–624, doi:10.1098/rspa.1928.0023. Crossref confirms the record. The original was not read.
- Schrödinger, E. (1930), "Über die kräftefreie Bewegung in der relativistischen Quantenmechanik", Sitzungsberichte der Preussischen Akademie der Wissenschaften, Physikalisch-mathematische Klasse 24, 418–428. Unverified: no Crossref record was found, and the original was not read.
- Klein, O. (1929), "Die Reflexion von Elektronen an einem Potentialsprung nach der relativistischen Dynamik von Dirac", Zeitschrift für Physik 53, 157–165, doi:10.1007/BF01339716. Crossref confirms the record. It is the source of the Klein step section above.

The spec's Literature Map entry for Tier 16a was not found in the repository copy of the Tiered Build Specification, so the course, instructor and lecture references that CLAUDE.md rule 7 asks for are not yet given. The sources above follow the sprint brief.

The presets of this tier that the sections above do not link, each a world to run: [A Dirac packet trembles at two mc squared over hbar](preset:ZITTERBEWEGUNG); [Klein's step: an electron leaks through a barrier higher than its energy](preset:KLEIN_STEP_1929); [Klein's step against its height: the reflection never goes to zero](preset:KLEIN_STEP_SWEEP); [A Klein-Gordon field on a grid: the group velocity fails at k dx near 1](preset:KLEIN_GORDON_LATTICE); [A Dirac particle of the muon's mass trembles 207 times faster and 207 times less](preset:MUON_ZITTERBEWEGUNG).
