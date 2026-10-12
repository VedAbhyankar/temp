# Tier 17a: a free scalar field on a lattice, and the energy of its vacuum

Tier 9's chain of masses has a normal mode for each of its N degrees of freedom. A classical chain at rest has zero energy in its ground state. Quantized, each mode is an oscillator with levels (j + ½) ħω, so the vacuum keeps ½ħω in every mode, and the sum of those halves depends on the box the field lives in. This tier computes that sum exactly, takes away the parts that do not depend on the box, and finds what is left: the Casimir energy, −πħc / (24 L) in 1+1 dimensions, and its force.

[The calculator](preset:CASIMIR_LATTICE) gives the figures below from the engine's closed forms.

## Trigger

In Tier 9's vocabulary: a chain of N equal masses m, joined by springs k, fixed at both ends, has normal modes ω_n = 2 √(k/m) sin(nπ / (2(N + 1))), and a classical ground state of zero energy. Choose √(k/m) = c / a. Quantized, the ground state's energy is E0 = Σ ½ħω_n. It is not zero, and it depends on the box's length L = (N + 1) a. The trigger is met when E0 is computed exactly from the modes and its box-dependent part approaches −πħc / (24 L) as N grows.

Test: `tests/test_tier17a_fields.py`. It builds the modes with Tier 9's `chain.normal_modes`, compares them with the field's own frequencies, and checks the Casimir energy at N = 200, 400 and 800 against −πħc / (24 L) within 10⁻⁵ relative, the deviation falling as N grows.

## Scope

In. A free scalar field of one spatial dimension on a lattice of N sites with spacing a, Dirichlet ends (u = 0 at the sites 0 and N + 1), its normal modes, the vacuum energy, the Euler–Maclaurin split of that energy, the Casimir energy in 1+1 dimensions, its force, and the 3D parallel plates' energy and pressure as the same mode sum in three dimensions.

Out. Interactions; a massive field; periodic or mixed ends; the 3D sphere–plate geometry, stated here only through its proximity-force approximation and summed nowhere; a comparison of this tier's own with a measured Casimir force (Lamoreaux 1997 is quoted with its own summary only).

## Assumptions

A17a.1 (`engine/tier17a_fields/assumptions.py`): the field is free, massless and non-interacting, so each mode is an independent oscillator; its ends are Dirichlet; the lattice has spacing a, which cuts the wavenumbers off above π / a; the box's length is L = (N + 1) a. The check on its line refuses a lattice with no site or with a spacing that is not above zero, and `continuum_casimir_energy` refuses a box with no length. The tests refuse a lattice that breaks it: `test_a_lattice_with_no_sites_or_no_spacing_is_refused_by_assumption_a17a_1`.

## Quantizing a normal mode

Mode n has the Hamiltonian H_n = p² / (2m) + ½ m ω_n² x², with m and x the mode's effective mass and amplitude. Its levels are E_j = (j + ½) ħ ω_n for j = 0, 1, 2, …, from the ladder of raising and lowering operators: a ladder of steps ħω, with the lowest step half a step above zero. Its ground state has energy ½ħω_n, and in that state ⟨p² / (2m)⟩ = ⟨½ m ω² x²⟩ = ¼ ħω_n, so the half is shared equally between kinetic and potential energy. Classically the same mode at rest has zero energy; the half is the quantum part.

The field is the sum of these modes. Its vacuum, the state with every j = 0, holds

E0 = Σ_(n=1)^N ½ ħ ω_n,    ω_n = 2 (c / a) sin(nπ / (2M)),    M = N + 1.

## The zero-point sum and its cutoff

Each term is positive, so E0 is positive whatever the state. With N ≫ 1 the sum has N terms, and for n ≪ N the frequency is ω_n ≈ nπc / L, which grows with n. The sum over the modes of such a field diverges: as N grows with a fixed, E0 grows with it. The lattice is the cutoff. Its highest frequency 2c / a is finite, so E0 is finite for every N, and the divergence appears only as the spacing goes to zero with L fixed. Two terms of E0 are divergent in that limit: the bulk, ∝ L / a², and the surface, ∝ 1 / a. Only the third term, the Casimir energy, is finite as a → 0. The calculation below separates the three.

## The Euler–Maclaurin split

Write θ = π / (2M), so ω_n = (2c / a) sin(nθ) and E0 = (ħc / a) S with

S = Σ_(n=1)^N sin(nθ).

Let g(x) = sin(θx). Then g(0) = 0 and g(M) = 1, and S = Σ_(n=0)^M g(n) − 1. The Euler–Maclaurin formula for a smooth g on [0, M] (standard; Abramowitz and Stegun 1964, chapter 23, finite sums; not opened for this tier) reads

Σ_(n=0)^M g(n) = ∫_0^M g dx + (g(0) + g(M)) / 2 + Σ_(p≥1) B_(2p) / (2p)! (g^(2p−1)(M) − g^(2p−1)(0)) + R,

with the Bernoulli numbers B_2 = 1/6 and B_4 = −1/30. Each term is evaluated exactly:

- the integral: ∫_0^M sin(θx) dx = (1 − cos θM) / θ = 1 / θ, since θM = π/2;
- the ends: (0 + 1) / 2 = ½;
- the p = 1 term: (1/12)(g′(M) − g′(0)) = (1/12)(0 − θ) = −θ / 12, since g′(x) = θ cos(θx);
- the p = 2 term: (−1/720)(g‴(M) − g‴(0)) = (−1/720)(0 + θ³) = −θ³ / 720, since g‴(x) = −θ³ cos(θx);
- the remainder R is of order θ⁵.

So S = 1/θ − ½ − θ/12 − θ³/720 − …, and E0 = (ħc / a)(1/θ − ½ − θ/12 − θ³/720 − …).

Converting to the box's length, L = Ma and 1/θ = 2M/π:

- bulk: (ħc / a) / θ = 2ħcL / (π a²), linear in L, with the density 2ħc / (π a²) per unit length;
- surface: −ħc / (2a), the share of the two Dirichlet ends, independent of L;
- Casimir: −(ħc / a)(θ/12 + θ³/720 + …) = −(ħc / a) π / (24 M) − … = −πħc / (24 L) − ….

The sum also has a closed form, which checks the series exactly. With Σ_(n=1)^N sin(nθ) = sin(Nθ/2) sin(Mθ/2) / sin(θ/2), Mθ/2 = π/4 and Nθ/2 = π/4 − θ/2,

S = sin(π/4 − θ/2) sin(π/4) / sin(θ/2) = ½ (cot(θ/2) − 1).

The Laurent series cot x = 1/x − x/3 − x³/45 − 2x⁵/945 − …, at x = θ/2, gives ½ cot(θ/2) = 1/θ − θ/12 − θ³/720 − θ⁵/30240 − …, so S = 1/θ − ½ − θ/12 − θ³/720 − θ⁵/30240 − …, term for term the Euler–Maclaurin result. The bulk and surface are exact, and the Casimir part is −(ħc / a)(½ cot(θ/2) − 1/θ) with no remainder left out. Its relative deviation from −πħc / (24 L) is θ²/60 + θ⁴/2520 + …; the second term is 1.5 × 10⁻¹² at N = 200, so π² / (240 M²) is the deviation to far below the radii of the table.

The bulk and surface are subtracted in closed form, `casimir.bulk_and_surface`, and the Casimir energy is E0 less them. No fit enters. The leading term is −πħc / (24 L), exactly; the remainder is θ³/720 relative to θ/12, that is θ² / 60 = π² / (240 M²) of the leading term.

## The Casimir energy and its force

E_Cas(L) = −πħc / (24 L), in J. Its force, F = −dE/dL, is

F = −πħc / (24 L²), in N,

negative: the two ends of the box are drawn together. The continuum result can also be obtained by the zeta-regularized sum: the Dirichlet modes of a box of length L are ω_n = cnπ/L, and E = ½ħ Σ_(n≥1) ω_n = (ħcπ / (2L)) ζ(−1) = −πħc / (24 L), with ζ(−1) = −1/12. The lattice's Euler–Maclaurin split and the zeta value agree on the leading term, which is the reason the cutoff can be removed.

## Measured convergence

The calculator computes the energies at a = 1 nm (the deviation is independent of a, since the ratio is). Rows are `simulation/casimir_readings.lattice_rows`; the radii are the interval radii of the engine's binary64 outward rounding (A0.5).

| N | L | E_Cas from the modes (J) | −πħc / (24 L) (J) | deviation | predicted π² / (240 M²) | radius |
| --- | --- | --- | --- | --- | --- | --- |
| 200 | 201 nm | −2.058921931 × 10⁻²⁰ | −2.058919835 × 10⁻²⁰ | 1.01784 × 10⁻⁶ | 1.01788 × 10⁻⁶ | 1.1 × 10⁻⁹ |
| 400 | 401 nm | −1.032027413 × 10⁻²⁰ | −1.032027149 × 10⁻²⁰ | 2.55359 × 10⁻⁷ | 2.55741 × 10⁻⁷ | 7.1 × 10⁻⁹ |
| 800 | 801 nm | −5.166578203 × 10⁻²¹ | −5.166577864 × 10⁻²¹ | 6.56694 × 10⁻⁸ | 6.40949 × 10⁻⁸ | 4.5 × 10⁻⁸ |

The deviation falls by about four as N doubles, as π² / (240 M²) says. At N = 800 the interval radius equals the deviation in size, so the row agrees with the prediction, which lies within the radius, and does not resolve the term. At N = 200 and 400 the radius is well below the deviation, and the rows resolve the term; the energy's last two digits shown at N = 400 lie within its radius of 7.1 × 10⁻⁹. The radius grows as M³: the sum is of size M, the Casimir part of size 1/M, and the rounding of each of the N terms adds to the radius.

## Three dimensions: parallel plates

Two perfectly conducting plates at separation d, with the electromagnetic field between them. Modes have transverse wavevector k and longitudinal wavenumber m_n = nπ / d, n ≥ 1, with frequency ω = c √(k² + m_n²). Each mode has ½ħω, and the zero-point energy per unit area is

E/A = (ħc / 2) Σ_(n≥1) ∫ d²k / (2π)² · √(k² + m_n²),

with the factor 2 for two polarizations included below. For a massless Dirichlet scalar first:

- the transverse integral, regularized by analytic continuation in the exponent, ∫_0^∞ (k dk / 2π) √(k² + m²) = (1/4π) ∫_0^∞ du (u + m²)^(1/2), and ∫_0^∞ (u + m²)^(−s) du = (m²)^(1−s) / (s − 1) at s = −½ gives (1/4π)(−(2/3) m³) = −m³ / (6π);
- the sum over modes: (ħc / 2) Σ_n (−1/(6π))(nπ/d)³ = −(ħc π² / (12 d³)) ζ(−3), with ζ(−3) = 1/120.

So E/A = −π²ħc / (1440 d³) for the scalar. Between perfect conductors the electromagnetic field has two polarizations: the TE modes obey Dirichlet conditions with n ≥ 1, the scalar's sum; the TM modes obey Neumann conditions, with the same n ≥ 1 and an extra n = 0 mode whose energy per unit area does not depend on d and drops out of the force. The two together double the scalar:

E/A = −π²ħc / (720 d³),

and the force per unit area is F/A = −∂(E/A)/∂d = −3C/d⁴ with C = π²ħc / 720, that is F/A = −π²ħc / (240 d⁴). At d = 1 μm: E/A = −4.33375 × 10⁻¹⁰ J/m² and F/A = −1.30013 × 10⁻³ Pa, an attraction of 1.30 mPa, about 1.3 × 10⁻⁸ of an atmosphere.

The regularization removes the terms that do not depend on d (the bulk of free space), and the d-dependent term is the physical one. This is the standard interpretation of the zeta step; it is stated here as the convention used; a derivation from a cutoff lies outside this tier. The lattice of Tier 17a is the cutoff version of the 1+1 case, where the same convention and the cutoff give the same −πħc / (24 L).

The 3D result is not the 1+1 formula. The analogue is the same mode sum with one transverse dimension fewer and one scalar polarization, and the two numbers differ: 1 / 24 against 1 / 720 and 1 / 240.

## Sphere and plate

A sphere of radius R above a plate, at closest separation d, has the force of the proximity-force approximation (PFA): each annulus of the sphere, of area 2πr dr at height h = d + r²/(2R) above the plate (for r ≪ R), holds the plate-plate energy per area E(h). With dh = r dr / R the energy is U(d) = 2πR ∫_d^∞ E(h) dh, and the force is F = −dU/dd:

F_sphere(d) = 2πR · E(d),

the energy per area of the plate-plate geometry at the same separation, times 2πR. For the electromagnetic plates, F_sphere = −π³ħcR / (360 d³). This is the derivation used for the sphere; it is valid when d ≪ R.

## Literature and verification

Every source is listed with what was checked.

- Lamoreaux, S. K. (1997), "Demonstration of the Casimir Force in the 0.6 to 6 μm Range", Phys. Rev. Lett. 78, 5–8, DOI 10.1103/PhysRevLett.78.5. Checked: Crossref (title, author, volume, pages, 6 January 1997), and the paper's text in an open copy (https://www.mit.edu/~kardar/research/seminars/Casimir/PRL-Lamoreaux.pdf). The paper measures the force between a flat plate and a spherical lens of radius of curvature 11.3 ± 0.1 cm, both gold on copper, with a torsion pendulum; it takes the force from the proximity force theorem, F = 2πRE, the result derived above; it fits the measured force as (1 + δ) times the theory plus an offset, and over 216 sweeps finds δ = 0.01 ± 0.05, "agreement with theory at the level of 5%". The closest approach was about 0.6 μm. A later erratum (Lamoreaux 1998, Phys. Rev. Lett. 81, 5475) corrects the lens radius to 12.5 ± 0.3 cm, as reported by later reviews; the erratum was not opened, so the corrected radius is unverified here.
- Casimir, H. B. G. (1948), Proc. K. Ned. Akad. Wet. 51, 793: the parallel-plate energy and force of the electromagnetic field. Not opened; the formulas above are checked against the derivation; the paper itself is not consulted. Unverified as a citation.
- Euler–Maclaurin formula and Bernoulli numbers: Abramowitz and Stegun (1964), chapter 23 (standard; not opened for this tier).
- The Literature Map in the specification has no entry for the Casimir effect; the Tier 17a row of `docs/plans/tier15_onward.md` names Lamoreaux 1997 as the data.

The 3D measurement's data points, and the theory set beside them in standard uncertainties, belong to a later tier: δ = 0.01 ± 0.05 is the paper's summary, and its fit, its electrostatic subtraction and the erratum's radius have to be read and redone before a comparison of this tier's own.
