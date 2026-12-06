# Tier 15d: gravitational waves

## The trigger

PSR B1913+16 (Hulse and Taylor 1975) is a pair of neutron stars of 1.438 and 1.390 solar masses. Their orbit has the
period $P_b = 27$ 906.98 s (0.322997448918 d) and eccentricity 0.6171340 (Weisberg and Huang, ApJ 829, 55 (2016),
doi:10.3847/0004-637X/829/1/55; arXiv:1606.02744, read 2026-10-12). Its orbit shrinks: the period decreases. The
intrinsic period derivative, after the Galactic correction, is $(-2.398 \pm 0.004) \times 10^{-12}$ (Section 4.1, eq.
15).

In Tier 5's vocabulary the trigger is this. A two-body orbit under Newton's gravity conserves its energy −G M m / (2a).
So its semi-major axis a is constant, and by Kepler's third law $P = 2\pi \sqrt{a^3 / G M}$ its period is constant. A
Tier 5 run predicts dP/$\mathrm{dt} = 0$ exactly. The measurement is $600 \sigma$ from zero.

The test is `tests/test_tier15d_inspiral.py`. Its first case states this premise.

Tier 15d passes the trigger: its prediction, with the pulsar's masses, period and eccentricity, agrees
with the measurement within $3\sigma$ (A0.40). Its test is the second case of that file.

## The quadrupole formula

Peters and Mathews (1963) give the power that a pair of point masses radiates as gravitational waves, averaged over one
orbit. Peters (1964) gives the averages of the orbit's elements. The period derivative is


$$
\mathrm{dP}_b/\mathrm{dt} = -(192\pi/5) (G𝓜/c^3 \cdot 2\pi/P_b)^{(5/3)} f(e),
$$

$$
f(e) = (1 + 73/24 e^2 + 37/96 e^4)(1 - e^2)^{(-7/2)},
$$

$$
𝓜 = (m_p m_c)^{(3/5)} / (m_p + m_c)^{(1/5)}.
$$


The factor G/c³ enters through the Sun's gravitational parameter: G𝓜/c³ = (G M_$\odot/c^3$) · 𝓜/M_⊙, with G M_⊙ = Tier
5's SUN_GM and c = Tier 13b's C. G is never needed alone.

## Where the formula comes from

The steps, in linearised gravity (weak field, slow motion; A15d.1):

1. Write the metric as $g = \eta + h$ with $|h| \ll 1$ (the weak field of Tier 15a). In the Lorenz gauge the
   trace-reversed h̄ obeys □

$$
\bar{h}_{\mu}\nu = -16\pi G T_{\mu}\nu / c^4.
$$
2. Solve with the retarded Green's function. Far from the source, at distance r, the wave is

$$
\bar{h}_{\mathrm{ij}} = (4G / (c^4 r)) \int T_{\mathrm{ij}}(t - r/c, x') d^3x'.
$$

3. Conservation of the energy-momentum tensor, $\partial_{\mu} T^{\mu}\nu = 0$, turns the integral of T_ij into the
   second time derivative of the mass quadrupole. The result is $\int T$^ij
   $d^3x = (1/2c^2) d^2/\mathrm{dt}^2 \int T^{00}$ $x^i x^j d^3x$. In the slow limit $T^{00} = \rho c^2$. So that is ½
   $d^2I$_ij/dt² with I_ij = $\Sigma m x_i x_j$ (Newtonian), and h̄_ij = $(2G / (c^4 r))$ Ï_ij.
4. Take the transverse-traceless part of the wave. Its amplitude is h^TT_ij = $(2G / (c^4 r))$ Ï_ij^TT.
5. The power that the waves carry away is $P = (G / 5c^5)$ ⟨ dddot{Q}_ij dddot{Q}_ij ⟩ with the traceless quadrupole
   Q_ij = I_ij $- \delta$_ij I_kk / 3 (the Einstein quadrupole formula; Landau and Lifshitz, The Classical Theory of
   Fields, §110).
6. For two point masses on a Kepler orbit of semi-major axis a, the orbit average gives Peters and Mathews'

$$
\langle P\rangle = (32/5)(G^4 /c^5)(m_p m_c)^2 M / a^5 \cdot f(e), M = m_p + m_c.
$$

7. Energy balance: $E = -G m_p m_c$ / (2a), so ȧ = $-(2a^2 / (G m_p m_c)) \langle P$⟩. With
   $P = 2\pi \sqrt{a^3/\mathrm{GM}}$, Ṗ/$P = (3/2)$ ȧ/a.
8. Substituting, Ṗ/$P = -(96/5)(G^3 \mu M^2 / c^5 a^4) f(e)$, $\mu = m_p m_c / M$. Using
   $a^4 = (\mathrm{GM})^{(4/3)} (P/2\pi)^{(8/3)}$ gives Ṗ =
   $-(96/5)(2\pi)^{(8/3)}(G^{(5/3)} /c^5) m_p m_c M^{(-1/3)} f(e) P^{(-5/3)}$, which equals the boxed formula, since

$$
96 (2\pi)^{(8/3)} = 192\pi (2\pi)^{(5/3)}.
$$

This brings the assumption A15d.1. It has five parts: weak field (G M / (a c²) ≈ 2 × 10⁻⁶ for this pair, below the
engine's 0.1 limit), slow motion $(v/c \approx 10^{-3})$, point masses, bound orbit (0 ≤ e < 1), and the average over
one orbit. The waveform, the spin's contribution and the tidal terms are outside it. The engine refuses e outside [0, 1)
and compactness above 0.1 (`physics/relativity/general/inspiral.py`).

## The agreement

The two masses are not independent measurements. Both come from the periastron advance $\dot{\omega} = 4.226585(4)$
deg/yr and the Einstein delay $\gamma = 4.307(4)$ ms through general relativity's post-Keplerian terms (A15d.2):


$$
\dot{\omega} = 3 (2\pi/P_b)^{(5/3)} (T_\odot M)^{(2/3)} / (1 - e^2), \gamma = e (P_b/2\pi)^{(1/3)} T_\odot^{(2/3)} m_c (m_p + 2m_c) M^{(-4/3)}.
$$


$\dot{\omega}$ fixes $M = 2.82836$ M_⊙ to a relative $1.5 \times 10^{-6}$; $\gamma$ then fixes $m_c = 1.39050$ M_⊙ to
0.001, and $m_p = M - m_c$. So the errors of $m_p$ and $m_c$ are equal and opposite. Since
Ṗ_$b \propto m_p m_c M^{(-1/3)}$, a shift $\delta$ of $m_c$ at fixed M moves $\ln$|Ṗ_b| by

$$
(1/m_c - 1/m_p) \delta = 0.024 \delta;
$$

for independent masses each would move it by about $0.6 \delta$. T_⊙ cancels: $\dot{\omega}$ gives T_$\odot M$, and
$\gamma$ the ratio $m_c/M$.

The engine propagates its prediction from $\dot{\omega}$, $\gamma$, $P_b$ and e (`timing_period_derivative`). It is
Ṗ_$b = -2.40263 \times 10^{-12}$ with a standard uncertainty of $0.000056 \times 10^{-12}$, a range of three standard
uncertainties, $\pm 0.00017 \times 10^{-12}$. The paper prints $-2.40263 \pm 0.00005$ (Section 5, eq. 22). The text
takes the four measurables as independent. This is an estimate, because the paper does not print their covariances.

The paper's Monte Carlo over them gives 0.00005. Propagating the printed masses as independent instead gives
$-2.40210 \pm 0.00200$: the masses' rounding to 0.001 drops 0.00038 M_⊙ from the sum. The independent errors overstate
the uncertainty 36 times.

The measurement is $-2.398 \pm 0.004 \times 10^{-12}$: the separation is $1.16 \sigma$ at the combined $\sigma$, within
$3\sigma$, so the verdict is "agrees" (A0.40). The ratio of measured to predicted from the printed figures is
$0.9981 \pm 0.0017$; the paper prints $0.9983 \pm 0.0016$, $0.1\sigma$ from it, presumably from its unrounded intrinsic
decay.

The preset HULSE_TAYLOR_DECAY runs the orbit and sets the prediction beside the measurement:
[The Hulse-Taylor pulsar's orbit shrinks](preset:HULSE_TAYLOR_DECAY).

## Sources and what was not read

- arXiv:1606.02744 (Weisberg and Huang): read as a PDF on 2026-10-12. The masses, $P_b$, e, $\dot{\omega}$, $\gamma$
  (Table 2 heads its column ms but prints 0.004307, the value in seconds), the observed and intrinsic period
  derivatives, the ratio. The printed prediction are as printed there. Crossref confirms its journal volume, ApJ 829,
  55, and its DOI.
- Peters and Mathews, Phys. Rev. 131, 435–440 (1963), doi:10.1103/PhysRev.131.435, confirmed by Crossref. Nobody has
  read its text. The text cites the formula for the averaged power as Peters and Mathews' result.
- Peters, Phys. Rev. 136, B1224–B1232 (1964), doi:10.1103/PhysRev.136.B1224, confirmed by Crossref. Nobody has read its
  text. The text cites the orbit average f(e) and the period derivative to it as the orbit-averaged results.
- Landau and Lifshitz, §110, and the linearised derivation in steps 1 to 5: from the standard text, unread
  in this sprint.
- Figure 3 of Weisberg and Huang (the orbital decay against time, the points and the curve) has no numerical reading
  yet. The preset's cumulative shift is stated as the prediction only.

## The chirp: the leading-order sweep of a circular inspiral

The sweep is the quadrupole formula applied to a circular orbit, integrated in time. Engine:
`physics/relativity/general/chirp.py`.

### Derivation

1. A circular orbit has radius r, angular frequency $\omega$ and reduced mass $\mu$. Its quadrupole power is
   $P = (32/5)(G/c^5) \mu^2 r^4 \omega^6$ (Peters and Mathews, 1963).
2. Kepler's law for a circular orbit gives r³ = GM/$\omega^2$, with M the total mass. The orbital energy is

$$
E = -\mathrm{GM}\mu/(2r) = -(1/2) \mu (\mathrm{GM}\omega)^{(2/3)}.
$$

3. Energy balance, $\mathrm{d}E/\mathrm{d}t = -P$, with $r$ eliminated:
   $P = (32/5)(G/c^5) \mu^2 (\mathrm{GM})^{4/3} \omega^{10/3}$.
4. $\mathrm{d}E/\mathrm{d}\omega = -(\mu/3)(\mathrm{GM})^{2/3} \omega^{-1/3}$, so
   $\dot{\omega} = P / (-\mathrm{d}E/\mathrm{d}\omega) = (96/5)(G/c^5) \mu (\mathrm{GM})^{2/3} \omega^{11/3}$.
5. $\mu M^{2/3} = \eta M^{5/3} = \mathcal{M}^{5/3}$ with $\eta = \mu/M$, so
   $\dot{\omega} = (96/5)(G\mathcal{M}/c^3)^{5/3} \omega^{11/3}$. With the gravitational-wave frequency
   $f = \omega/\pi$, $\dot f = \dot{\omega}/\pi = (96/5) \pi^{8/3} (G\mathcal{M}/c^3)^{5/3} f^{11/3}$.
6. The time from $f$ to coalescence is $\tau(f) = \int_f^\infty \mathrm{d}f'/\dot f(f')$. The integral of $f'^{-11/3}$
   is $(3/8) f^{-8/3}$, so

$$
\tau(f) = (3/8)(5/96) (G\mathcal{M}/c^3)^{-5/3} \pi^{-8/3} f^{-8/3} = (5/256)(G\mathcal{M}/c^3)^{-5/3} (\pi f)^{-8/3}.
$$

   The code checks this closed form against a numerical integral of $1/\dot f$ in $\ln f$, to 1e-9 relative
   (`test_the_time_to_coalescence_is_the_integral_of_the_inverse_sweep`).
7. Inversion: $\mathcal{M} = (1/T_\odot) [(5/96) \pi^{-8/3} f^{-11/3} \dot f]^{3/5}$, with $T_\odot = G M_\odot/c^3$.
   The round trip recovers $\mathcal{M}$ to 1e-12 (`test_the_chirp_mass_round_trips_through_the_frequency_sweep`).

### GW150914

Abbott et al., Physical Review Letters 116, 061102 (2016), doi:10.1103/PhysRevLett.116.061102, read as arXiv:1602.03837
on 2026-10-12 and confirmed by Crossref:

- Source-frame masses 36 (+5, −4) and 29 (+4, −4) solar masses; $z = 0.09$ (+0.03, −0.04) (Table I). The text takes each
  90% half-width as 1.6449 standard uncertainties, with the inputs independent (the paper prints no covariance).
- The detector frame is (1 + z) times the source frame: 𝓜_$\det = 30.62 \pm 1.84$ solar masses. The paper prints
  "$M \simeq 30 M$⊙" in the detector frame, with no interval.
- The text computes the source-frame chirp mass, 28.1 solar masses, from Table I's masses. The paper does not print it.
- "Over 0.2 s" for the rise from 35 to 150 Hz, with no interval.

Leading order from 35 Hz: $\tau = 0.165$ s, one standard uncertainty 0.016 s, range $\pm 0.049$ s, from the inputs
alone. No $\sigma$ verdict against the printed 0.2 s: the figure has no interval, spans 35 to 150 Hz where $\tau$ spans
35 Hz to coalescence. The leading order's truncation at 35 Hz is as large as the figure (below). The row is undecided.

### Where the leading order stops (A15d.3)

The expansion parameter is $v = (\pi G M f/c^3)^{(1/3)}$. For a sweep that takes only 𝓜, v uses the equal-mass total
mass $M = 4^{(3/5)}$ 𝓜. For unequal masses it is larger. So the bound comes too late. Blanchet's review of
post-Newtonian theory (arXiv:1310.1528v5, 2024, a revision of Living Reviews in Relativity 17, 2, 2014; read 2026-10-12)
gives the frequency in its section on the phase and frequency evolution. The frequency is a series in the dimensionless
time to coalescence, $x(\tau)$:


$$
x = (1/4) \tau^{(-1/4)} [1 + (743/4032 + 11\eta/48) \tau^{(-1/4)} - (\pi/5) \tau^{(-3/8)} + ...].
$$


With $y = \tau^{(-1/4)}$, the leading order is $y = 4x$. Inverted to first order in each correction,
$y = 4x \left[1 - 4\left(\frac{743}{4032} + \frac{11\eta}{48}\right) x + \frac{8\pi}{5} x^{3/2}\right]$, and
$\tau = y^{-4}$ multiplies each correction by −4: with $x = v^2$ and $\eta$ the symmetric mass ratio,


$$
\tau = (5M/(256\eta)) v^{(-8)} [1 + (743/252 + 11\eta/3) v^2 - (32\pi/5) v^3 + ...].
$$


At equal masses the 1PN coefficient is 3.865. The engine admits the leading order while the 1PN term is at most
MAX_FIRST_CORRECTION = 10 % of it:

$$
v \le \sqrt{0.1/3.865} = 0.161,
$$

where the 1.5PN term is −0.084. The 10 % is a stated choice, open for the owner to confirm. A caller may widen the
bound, by name, up to BREAKDOWN_V_OVER_C = $1/\sqrt{3.865} = 0.509$, where the 1PN term equals the leading term. The
code accepts no bound above it.

For GW150914 the controlled bound falls at 3.8 Hz and the widest at 120.9 Hz. At 35 Hz, $v = 0.337$: the 1PN term is
+0.44 of the leading term and the 1.5PN term −0.77. The partial sums of $\tau(35 \mathrm{Hz})$ are 0.165 s, 0.237 s and
0.111 s. The series has not settled. So GW150914's whole observed band lies outside the leading order's controlled
range.

It also lies outside the reach of its first two corrections. The paper's masses come from full waveform models fitted to
the data. The leading order's 0.165 s near the printed 0.2 s sets the scale and shows no agreement.

The preset GW150914_CHIRP runs the binary's orbit at 35 Hz. It sets the sweep's figures beside the printed rise:
[GW150914's chirp: the signal from 35 Hz to coalescence](preset:GW150914_CHIRP).

## Slice 23: the 1PN frequency track and the leading-order waveform

Source: Blanchet, Living Rev. Relativ. 17, 2 (2014), arXiv:1310.1528. The energy flux, from the paragraph "At long last,
adding all pieces together", is F = (32/5) nu^2 x^5 [1 + (-1247/336 - 35 nu/12) x + 4 pi x^(3/2)]. The circular-orbit
energy after eq. (373), Sect. 3.2.5, is E = -(mu c^2 gamma/2)[1 + (-7/4 + nu/4) gamma], and Kepler's law gives x =
gamma[1 + (-1 + nu/3) gamma]. Together E = -(mu c^2 x/2)[1 - (3/4 + nu/12) x]. Then dx/dt = -F/(dE/dx) gives df/dt =
leading x [1 - (743/336 + 11 nu/4) x + 4 pi x^(3/2)]. The exact-fraction check is in tests/test_tier15d_waveform.py. The
sign of the 1PN term is minus, the tail plus.

The code is physics/relativity/general/waveform.py. The limits follow A15d.3's criterion on the time to coalescence:
each omitted term at most 10 % of the kept terms. The leading order holds to x = 0.0259 (3.8 Hz for GW150914's total
mass). The 1PN order holds to its tail's 10 % limit, 5.09 Hz for GW150914. The 1.5PN order's 10 % limit needs its
omitted 2PN term, which the code does not hold.

The code refuses it from 6.43 Hz, where the tail's size in τ reaches the 1PN term's and the series stops decreasing
(docs/guides/data.md). The explainer [GW150914_TRACK](preset:GW150914_TRACK) gives the numbers: at 35 Hz the 1PN term is
-0.329 and the tail +0.482; at 150 Hz -0.868 and +2.067. The post-Newtonian series cannot describe GW150914's detected
band: the code refuses every order above 6.43 Hz. The band needs the full theory (numerical relativity, Phase B).

GW170817 (source frame, total 2.74 solar masses and component range 1.17 to 1.60 from the abstract of arXiv:1710.05832,
read through its abstract only) holds to 98 Hz at leading order. It holds to 131 Hz at 1PN. The code refuses the 1.5PN
order from 165 to 168 Hz. The total's printed uncertainty, +0.04 and −0.01 solar masses, moves the limits by −1.4 % to
+0.4 %. Its redshift correction is to read.
