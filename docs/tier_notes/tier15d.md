# Tier 15d: gravitational waves

## The trigger

PSR B1913+16 (Hulse and Taylor 1975) is a pair of neutron stars, of 1.438 and 1.390 solar masses, in an
orbit of period P_b = 27 906.98 s (0.322997448918 d) and eccentricity 0.6171340 (Weisberg and Huang,
ApJ 829, 55 (2016), doi:10.3847/0004-637X/829/1/55; arXiv:1606.02744, read 2026-10-12). Its orbit shrinks:
the period decreases. The intrinsic period derivative, after the Galactic correction, is
(−2.398 ± 0.004) × 10⁻¹² (Section 4.1, eq. 15).

In Tier 5's vocabulary the trigger is this. A two-body orbit under Newton's gravity conserves its energy
−G M m / (2a), so its semi-major axis a is constant, and by Kepler's third law P = 2π sqrt(a³ / G M) its
period is constant. A Tier 5 run predicts dP/dt = 0 exactly. The measurement is 600 σ from zero. The test
is `tests/test_tier15d_inspiral.py`, and its first case states this premise.

Tier 15d passes the trigger: its prediction, with the pulsar's masses, period and eccentricity, agrees
with the measurement within 3σ (A0.40). Its test is the second case of that file.

## The quadrupole formula

Peters and Mathews (1963) give the power that a pair of point masses radiates as gravitational waves,
averaged over one orbit, and Peters (1964) gives the averages of the orbit's elements. The period derivative
is

    dP_b/dt = −(192π/5) (G𝓜/c³ · 2π/P_b)^(5/3) f(e),
    f(e) = (1 + 73/24 e² + 37/96 e⁴)(1 − e²)^(−7/2),
    𝓜 = (m_p m_c)^(3/5) / (m_p + m_c)^(1/5).

The factor G/c³ enters through the Sun's gravitational parameter: G𝓜/c³ = (G M_⊙/c³) · 𝓜/M_⊙, with G M_⊙ = Tier 5's
SUN_GM and c = Tier 13b's C. G is never needed alone.

## Where the formula comes from

The steps, in linearised gravity (weak field, slow motion; A15d.1):

1. Write the metric as g = η + h with |h| ≪ 1 (the weak field of Tier 15a). In the Lorenz gauge the
   trace-reversed h̄ obeys □h̄_μν = −16πG T_μν / c⁴.
2. Solve with the retarded Green's function. Far from the source, at distance r, the wave is
   h̄_ij = (4G / (c⁴ r)) ∫ T_ij(t − r/c, x′) d³x′.
3. Conservation of the energy-momentum tensor, ∂_μ T^μν = 0, turns the integral of T_ij into the second
   time derivative of the mass quadrupole: ∫ T^ij d³x = (1/2c²) d²/dt² ∫ T^00 x^i x^j d³x. In the slow limit
   T^00 = ρc², so that is ½ d²I_ij/dt² with I_ij = Σ m x_i x_j (Newtonian), and h̄_ij = (2G / (c⁴ r)) Ï_ij.
4. Take the transverse-traceless part of the wave. Its amplitude is h^TT_ij = (2G / (c⁴ r)) Ï_ij^TT.
5. The power carried away is P = (G / 5c⁵) ⟨ dddot{Q}_ij dddot{Q}_ij ⟩ with the traceless quadrupole
   Q_ij = I_ij − δ_ij I_kk / 3 (the Einstein quadrupole formula; Landau and Lifshitz, The Classical Theory of
   Fields, §110).
6. For two point masses on a Kepler orbit of semi-major axis a, the orbit average gives Peters and Mathews'
   ⟨P⟩ = (32/5)(G⁴ /c⁵)(m_p m_c)² M / a⁵ · f(e), M = m_p + m_c.
7. Energy balance: E = −G m_p m_c / (2a), so ȧ = −(2a² / (G m_p m_c)) ⟨P⟩. With P = 2π sqrt(a³/GM), Ṗ/P = (3/2) ȧ/a.
8. Substituting, Ṗ/P = −(96/5)(G³ μ M² / c⁵ a⁴) f(e), μ = m_p m_c / M. Using a⁴ = (GM)^(4/3) (P/2π)^(8/3)
   gives Ṗ = −(96/5)(2π)^(8/3)(G^(5/3) /c⁵) m_p m_c M^(−1/3) f(e) P^(−5/3), which equals the boxed formula,
   since 96 (2π)^(8/3) = 192π (2π)^(5/3).

The assumptions this brings, A15d.1: weak field (G M / (a c²) ≈ 2 × 10⁻⁶ for this pair, below the engine's
0.1 limit), slow motion (v/c ≈ 10⁻³), point masses, bound orbit (0 ≤ e < 1), and the average over one orbit.
The waveform, the spin's contribution and the tidal terms are outside it. The engine refuses e outside
[0, 1) and compactness above 0.1 (`engine/tier15d_waves/inspiral.py`).

## The agreement

The two masses are not independent measurements. Both come from the periastron advance
ω̇ = 4.226585(4) deg/yr and the Einstein delay γ = 4.307(4) ms through general relativity's post-Keplerian
terms (A15d.2):

    ω̇ = 3 (2π/P_b)^(5/3) (T_⊙ M)^(2/3) / (1 − e²),    γ = e (P_b/2π)^(1/3) T_⊙^(2/3) m_c (m_p + 2m_c) M^(−4/3).

ω̇ fixes M = 2.82836 M_⊙ to a relative 1.5 × 10⁻⁶; γ then fixes m_c = 1.39050 M_⊙ to 0.001, and
m_p = M − m_c, so the errors of m_p and m_c are equal and opposite. Since Ṗ_b ∝ m_p m_c M^(−1/3), a shift δ of
m_c at fixed M moves ln|Ṗ_b| by (1/m_c − 1/m_p) δ = 0.024 δ; for independent masses each would move it by about 0.6 δ. T_⊙ cancels: ω̇ gives T_⊙M, and γ the ratio m_c/M.

The engine's prediction, propagated from ω̇, γ, P_b and e (`timing_period_derivative`), is
Ṗ_b = −2.40263 × 10⁻¹² with a standard uncertainty of 0.000056 × 10⁻¹², a range of three standard
uncertainties, ± 0.00017 × 10⁻¹²: the paper's printed −2.40263 ± 0.00005 (Section 5, eq. 22). The four
measurables are taken as independent (an estimate: their covariances are not printed; the paper's Monte Carlo
over them gives 0.00005). Propagating the printed masses as independent instead gives −2.40210 ± 0.00200: the
masses' rounding to 0.001 drops 0.00038 M_⊙ from the sum, and the independent errors overstate the
uncertainty 36 times.

The measurement is −2.398 ± 0.004 × 10⁻¹²: the separation is 1.16 σ at the combined σ, within 3σ, so the
verdict is "agrees" (A0.40). The ratio of measured to predicted from the printed figures is 0.9981 ± 0.0017;
the paper prints 0.9983 ± 0.0016, 0.1σ from it, presumably from its unrounded intrinsic decay.

The preset HULSE_TAYLOR_DECAY runs the orbit and sets the prediction beside the measurement:
[The Hulse-Taylor pulsar's orbit shrinks](preset:HULSE_TAYLOR_DECAY).

## Sources and what was not read

- arXiv:1606.02744 (Weisberg and Huang): read as a PDF on 2026-10-12. The masses, P_b, e, ω̇, γ (Table 2 heads
  its column ms but prints 0.004307, the value in seconds), the observed and intrinsic period derivatives, the ratio, and the printed prediction are as printed there. Its journal
  volume, ApJ 829, 55, and DOI are confirmed by Crossref.
- Peters and Mathews, Phys. Rev. 131, 435–440 (1963), doi:10.1103/PhysRev.131.435, confirmed by Crossref. Its text
  was not read: the formula for the averaged power is cited as Peters and Mathews' result.
- Peters, Phys. Rev. 136, B1224–B1232 (1964), doi:10.1103/PhysRev.136.B1224, confirmed by Crossref. Its text was
  not read: the orbit average f(e) and the period derivative are cited to it as the orbit-averaged results.
- Landau and Lifshitz, §110, and the linearised derivation in steps 1 to 5: from the standard text, unread
  in this sprint.
- Figure 3 of Weisberg and Huang (the orbital decay against time, the points and the curve) is not read
  numerically; the preset's cumulative shift is stated as the prediction only.

## The chirp: the leading-order sweep of a circular inspiral

The sweep is the quadrupole formula applied to a circular orbit, integrated in time. Engine: `engine/tier15d_waves/chirp.py`.

### Derivation

1. The quadrupole power of a circular orbit of radius r and angular frequency ω, with reduced mass μ, is
   P = (32/5)(G/c⁵) μ² r⁴ ω⁶ (Peters and Mathews, 1963).
2. Kepler's law for a circular orbit gives r³ = GM/ω², with M the total mass. The orbital energy is
   E = −GMμ/(2r) = −(1/2) μ (GMω)^(2/3).
3. Energy balance, dE/dt = −P, with r eliminated: P = (32/5)(G/c⁵) μ² (GM)^(4/3) ω^(10/3).
4. dE/dω = −(μ/3)(GM)^(2/3) ω^(−1/3), so ω̇ = P / (−dE/dω) = (96/5)(G/c⁵) μ (GM)^(2/3) ω^(11/3).
5. μ M^(2/3) = η M^(5/3) = 𝓜^(5/3) with η = μ/M, so ω̇ = (96/5)(G𝓜/c³)^(5/3) ω^(11/3). With the gravitational-wave
   frequency f = ω/π, ḟ = ω̇/π = (96/5) π^(8/3) (G𝓜/c³)^(5/3) f^(11/3).
6. The time from f to coalescence is τ(f) = ∫_f^∞ df′/ḟ(f′). The integral of f′^(−11/3) is (3/8) f^(−8/3), so
   τ(f) = (3/8)(5/96) (G𝓜/c³)^(−5/3) π^(−8/3) f^(−8/3) = (5/256)(G𝓜/c³)^(−5/3)(π f)^(−8/3).
   The code checks this closed form against a numerical integral of 1/ḟ in ln f, to 1e-9 relative
   (`test_the_time_to_coalescence_is_the_integral_of_the_inverse_sweep`).
7. Inversion: 𝓜 = (1/T_⊙) [(5/96) π^(−8/3) f^(−11/3) ḟ]^(3/5), with T_⊙ = G M_⊙/c³. The round trip recovers 𝓜 to
   1e-12 (`test_the_chirp_mass_round_trips_through_the_frequency_sweep`).

### GW150914

Abbott et al., Physical Review Letters 116, 061102 (2016), doi:10.1103/PhysRevLett.116.061102, read as arXiv:1602.03837
on 2026-10-12 and confirmed by Crossref:

- Source-frame masses 36 (+5, −4) and 29 (+4, −4) solar masses; z = 0.09 (+0.03, −0.04) (Table I). Each 90% half-width
  is taken as 1.6449 standard uncertainties, the inputs independent (the paper prints no covariance).
- The detector frame is (1 + z) times the source frame: 𝓜_det = 30.62 ± 1.84 solar masses. The paper prints
  "M ≃ 30 M⊙" in the detector frame, with no interval.
- The source-frame chirp mass 28.1 solar masses is computed here from Table I's masses; the paper does not print it.
- "Over 0.2 s" for the rise from 35 to 150 Hz, with no interval.

Leading order from 35 Hz: τ = 0.165 s, one standard uncertainty 0.016 s, range ± 0.049 s, from the inputs alone.
No σ verdict against the printed 0.2 s: the figure has no interval, spans 35 to 150 Hz where τ spans 35 Hz to coalescence, and the leading order's truncation at 35 Hz is as large as the figure (below). The row is undecided.

### Where the leading order stops (A15d.3)

The expansion parameter is v = (π G M f/c³)^(1/3). For a sweep that takes only 𝓜, v uses the equal-mass total mass
M = 4^(3/5) 𝓜; for unequal masses it is larger, so the bound is applied too late. Blanchet's review of
post-Newtonian theory (arXiv:1310.1528v5, 2024, a revision of Living Reviews in Relativity 17, 2, 2014; read
2026-10-12) gives the frequency as a series in the dimensionless time to coalescence, x(τ), in its section on the
phase and frequency evolution:

    x = (1/4) τ^(−1/4) [1 + (743/4032 + 11η/48) τ^(−1/4) − (π/5) τ^(−3/8) + ...].

With y = τ^(−1/4), the leading order is y = 4x. Inverted to first order in each correction, y = 4x [1 − 4(743/4032
+ 11η/48) x + (8π/5) x^(3/2)], and τ = y^(−4) multiplies each correction by −4: with x = v² and η the symmetric
mass ratio,

    τ = (5M/(256η)) v^(−8) [1 + (743/252 + 11η/3) v² − (32π/5) v³ + ...].

At equal masses the 1PN coefficient is 3.865. The engine admits the leading order while the 1PN term is at most
MAX_FIRST_CORRECTION = 10 % of it: v ≤ √(0.1/3.865) = 0.161, where the 1.5PN term is −0.084. The 10 % is a stated
choice, open for the owner to confirm. A caller may widen the bound, by name, up to BREAKDOWN_V_OVER_C =
1/√3.865 = 0.509, where the 1PN term equals the leading term; no bound above it is accepted.

For GW150914 the controlled bound falls at 3.8 Hz and the widest at 120.9 Hz. At 35 Hz, v = 0.337: the 1PN term is
+0.44 of the leading term and the 1.5PN term −0.77. The partial sums of τ(35 Hz) are 0.165 s, 0.237 s and 0.111 s.
The series has not settled, so GW150914's whole observed band lies outside the leading order's controlled range and
outside the reach of its first two corrections. The paper's masses come from full waveform models fitted to the
data. The leading order's 0.165 s near the printed 0.2 s sets the scale and shows no agreement.

The preset GW150914_CHIRP runs the binary's orbit at 35 Hz and sets the sweep's figures beside the printed rise:
[GW150914's chirp: the signal from 35 Hz to coalescence](preset:GW150914_CHIRP).
