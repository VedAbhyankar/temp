# Tier 17a: a free scalar field on a lattice, and the energy of its vacuum

Tier 9's chain of masses has a normal mode for each of its $N$ degrees of freedom. A classical chain at rest has zero energy in its ground state. Quantized, each mode is an oscillator with levels $(j + \tfrac12)\hbar\omega$, so the vacuum keeps $\tfrac12\hbar\omega$ in every mode, and the sum of those halves depends on the box the field lives in. This tier computes that sum exactly, takes away the parts that do not depend on the box, and finds what is left: the Casimir energy, $-\pi\hbar c/(24L)$ in 1+1 dimensions, and its force.

[The calculator](preset:CASIMIR_LATTICE) gives the figures below from the engine's closed forms.

## Trigger

In Tier 9's vocabulary: a chain of $N$ equal masses $m$, joined by springs $k$, fixed at both ends, has normal modes

$$
\omega_n = 2\sqrt{k/m}\,\sin\frac{n\pi}{2(N + 1)},
$$

and a classical ground state of zero energy. Choose $\sqrt{k/m} = c/a$. Quantized, the ground state's energy is $E_0 = \sum \tfrac12\hbar\omega_n$. It is not zero, and it depends on the box's length $L = (N + 1)\,a$. The trigger is met when $E_0$ is computed exactly from the modes and its box-dependent part approaches $-\pi\hbar c/(24L)$ as $N$ grows.

Test: `tests/test_tier17a_fields.py`. It builds the modes with Tier 9's `chain.normal_modes`, compares them with the field's own frequencies, and checks the Casimir energy at $N = 200$, 400 and 800 against $-\pi\hbar c/(24L)$ within $10^{-5}$ relative, the deviation falling as $N$ grows.

## Scope

In. A free scalar field of one spatial dimension on a lattice of $N$ sites with spacing $a$, Dirichlet ends ($u = 0$ at the sites 0 and $N + 1$), its normal modes, the vacuum energy, the Euler–Maclaurin split of that energy, the Casimir energy in 1+1 dimensions, its force, and the 3D parallel plates' energy and pressure as the same mode sum in three dimensions.

Out. Interactions; mixed ends; the 3D sphere–plate geometry beyond its proximity-force approximation (slice 24 below); a comparison of this tier's own with a measured Casimir force (Lamoreaux 1997 is quoted with its own summary only).

## Assumptions

A17a.1 (`engine/tier17a_fields/assumptions.py`): the field is free, massless and non-interacting, so each mode is an independent oscillator; its ends are Dirichlet; the lattice has spacing $a$, which cuts the wavenumbers off above $\pi/a$; the box's length is $L = (N + 1)\,a$. The check on its line refuses a lattice with no site or with a spacing that is not above zero, and `continuum_casimir_energy` refuses a box with no length. The tests refuse a lattice that breaks it: `test_a_lattice_with_no_sites_or_no_spacing_is_refused_by_assumption_a17a_1`.

## Quantizing a normal mode

Mode $n$ has the Hamiltonian $H_n = p^2/(2m) + \tfrac12 m\omega_n^2 x^2$, with $m$ and $x$ the mode's effective mass and amplitude. Its levels are $E_j = (j + \tfrac12)\hbar\omega_n$ for $j = 0, 1, 2, \dots$, from the ladder of raising and lowering operators: a ladder of steps $\hbar\omega$, with the lowest step half a step above zero. Its ground state has energy $\tfrac12\hbar\omega_n$, and in that state $\langle p^2/(2m)\rangle = \langle\tfrac12 m\omega^2 x^2\rangle = \tfrac14\hbar\omega_n$, so the half is shared equally between kinetic and potential energy. Classically the same mode at rest has zero energy; the half is the quantum part.

The field is the sum of these modes. Its vacuum, the state with every $j = 0$, holds

$$
E_0 = \sum_{n=1}^{N} \tfrac12\hbar\omega_n, \qquad \omega_n = 2\,\frac{c}{a}\sin\frac{n\pi}{2M}, \qquad M = N + 1.
$$

## The zero-point sum and its cutoff

Each term is positive, so $E_0$ is positive whatever the state. With $N \gg 1$ the sum has $N$ terms, and for $n \ll N$ the frequency is $\omega_n \approx n\pi c/L$, which grows with $n$. The sum over the modes of such a field diverges: as $N$ grows with $a$ fixed, $E_0$ grows with it. The lattice is the cutoff. Its highest frequency $2c/a$ is finite, so $E_0$ is finite for every $N$, and the divergence appears only as the spacing goes to zero with $L$ fixed.

Two terms of $E_0$ are divergent in that limit: the bulk, $\propto L/a^2$, and the surface, $\propto 1/a$. Only the third term, the Casimir energy, is finite as $a \to 0$. The calculation below separates the three.

## The Euler–Maclaurin split

Write $\theta = \pi/(2M)$, so $\omega_n = (2c/a)\sin(n\theta)$ and $E_0 = (\hbar c/a)\,S$ with

$$
S = \sum_{n=1}^{N} \sin(n\theta).
$$

Let $g(x) = \sin(\theta x)$. Then $g(0) = 0$ and $g(M) = 1$, and $S = \sum_{n=0}^{M} g(n) - 1$. The Euler–Maclaurin formula for a smooth $g$ on $[0, M]$ (standard; Abramowitz and Stegun 1964, chapter 23, finite sums; not opened for this tier) reads

$$
\sum_{n=0}^{M} g(n) = \int_0^M g\,dx + \frac{g(0) + g(M)}{2} + \sum_{p \ge 1}\frac{B_{2p}}{(2p)!}\bigl(g^{(2p-1)}(M) - g^{(2p-1)}(0)\bigr) + R,
$$

with the Bernoulli numbers $B_2 = 1/6$ and $B_4 = -1/30$. Each term is evaluated exactly:

- the integral: $\int_0^M \sin(\theta x)\,dx = (1 - \cos\theta M)/\theta = 1/\theta$, since $\theta M = \pi/2$;
- the ends: $(0 + 1)/2 = \tfrac12$;
- the $p = 1$ term: $\tfrac{1}{12}(g'(M) - g'(0)) = \tfrac{1}{12}(0 - \theta) = -\theta/12$, since $g'(x) = \theta\cos(\theta x)$;
- the $p = 2$ term: $-\tfrac{1}{720}(g'''(M) - g'''(0)) = -\tfrac{1}{720}(0 + \theta^3) = -\theta^3/720$, since $g'''(x) = -\theta^3\cos(\theta x)$;
- the remainder $R$ is of order $\theta^5$.

So

$$
S = \frac{1}{\theta} - \frac12 - \frac{\theta}{12} - \frac{\theta^3}{720} - \cdots, \qquad E_0 = \frac{\hbar c}{a}\left(\frac{1}{\theta} - \frac12 - \frac{\theta}{12} - \frac{\theta^3}{720} - \cdots\right).
$$

Converting to the box's length, $L = Ma$ and $1/\theta = 2M/\pi$:

- bulk: $(\hbar c/a)/\theta = 2\hbar cL/(\pi a^2)$, linear in $L$, with the density $2\hbar c/(\pi a^2)$ per unit length;
- surface: $-\hbar c/(2a)$, the share of the two Dirichlet ends, independent of $L$;
- Casimir: $-(\hbar c/a)(\theta/12 + \theta^3/720 + \cdots) = -(\hbar c/a)\,\pi/(24M) - \cdots = -\pi\hbar c/(24L) - \cdots$.

The sum also has a closed form, which checks the series exactly. With

$$
\sum_{n=1}^{N} \sin(n\theta) = \frac{\sin(N\theta/2)\,\sin(M\theta/2)}{\sin(\theta/2)},
$$

$M\theta/2 = \pi/4$ and $N\theta/2 = \pi/4 - \theta/2$,

$$
S = \frac{\sin(\pi/4 - \theta/2)\,\sin(\pi/4)}{\sin(\theta/2)} = \frac12\left(\cot\frac{\theta}{2} - 1\right).
$$

The Laurent series

$$
\cot x = \frac{1}{x} - \frac{x}{3} - \frac{x^3}{45} - \frac{2x^5}{945} - \cdots
$$

at $x = \theta/2$ gives $\tfrac12\cot(\theta/2) = 1/\theta - \theta/12 - \theta^3/720 - \theta^5/30240 - \cdots$, so $S = 1/\theta - \tfrac12 - \theta/12 - \theta^3/720 - \theta^5/30240 - \cdots$, term for term the Euler–Maclaurin result. The bulk and surface are exact, and the Casimir part is $-(\hbar c/a)(\tfrac12\cot(\theta/2) - 1/\theta)$ with no remainder left out. Its relative deviation from $-\pi\hbar c/(24L)$ is $\theta^2/60 + \theta^4/2520 + \cdots$; the second term is $1.5 \times 10^{-12}$ at $N = 200$, so $\pi^2/(240M^2)$ is the deviation to far below the radii of the table.

The bulk and surface are subtracted in closed form, `casimir.bulk_and_surface`, and the Casimir energy is $E_0$ less them. No fit enters. The leading term is $-\pi\hbar c/(24L)$, exactly; the remainder is $\theta^3/720$ relative to $\theta/12$, that is $\theta^2/60 = \pi^2/(240M^2)$ of the leading term.

## The Casimir energy and its force

$$
E_{\mathrm{Cas}}(L) = -\frac{\pi\hbar c}{24L}, \quad\text{in J.}
$$

Its force, $F = -dE/dL$, is

$$
F = -\frac{\pi\hbar c}{24L^2}, \quad\text{in N,}
$$

negative: the two ends of the box are drawn together. The continuum result can also be obtained by the zeta-regularized sum: the Dirichlet modes of a box of length $L$ are $\omega_n = c n\pi/L$, and

$$
E = \frac{\hbar}{2}\sum_{n\ge1}\omega_n = \frac{\hbar c\pi}{2L}\,\zeta(-1) = -\frac{\pi\hbar c}{24L},
$$

with $\zeta(-1) = -1/12$. The lattice's Euler–Maclaurin split and the zeta value agree on the leading term, which is the reason the cutoff can be removed.

## Measured convergence

The calculator computes the energies at $a = 1$ nm (the deviation is independent of $a$, since the ratio is). Rows are `simulation/casimir_readings.lattice_rows`; the radii are the interval radii of the engine's binary64 outward rounding (A0.5).

| $N$ | $L$ | $E_{\mathrm{Cas}}$ from the modes (J) | $-\pi\hbar c/(24L)$ (J) | deviation | predicted $\pi^2/(240M^2)$ | radius |
| --- | --- | --- | --- | --- | --- | --- |
| 200 | 201 nm | $-2.058921931 \times 10^{-20}$ | $-2.058919835 \times 10^{-20}$ | $1.01784 \times 10^{-6}$ | $1.01788 \times 10^{-6}$ | $1.1 \times 10^{-9}$ |
| 400 | 401 nm | $-1.032027413 \times 10^{-20}$ | $-1.032027149 \times 10^{-20}$ | $2.55359 \times 10^{-7}$ | $2.55741 \times 10^{-7}$ | $7.1 \times 10^{-9}$ |
| 800 | 801 nm | $-5.166578203 \times 10^{-21}$ | $-5.166577864 \times 10^{-21}$ | $6.56694 \times 10^{-8}$ | $6.40949 \times 10^{-8}$ | $4.5 \times 10^{-8}$ |

The deviation falls by about four as $N$ doubles, as $\pi^2/(240M^2)$ says. At $N = 800$ the interval radius equals the deviation in size, so the row agrees with the prediction, which lies within the radius, and does not resolve the term. At $N = 200$ and 400 the radius is well below the deviation, and the rows resolve the term; the energy's last two digits shown at $N = 400$ lie within its radius of $7.1 \times 10^{-9}$.

The radius grows as $M^3$: the sum is of size $M$, the Casimir part of size $1/M$, and the rounding of each of the $N$ terms adds to the radius.

## Three dimensions: parallel plates

Two perfectly conducting plates at separation $d$, with the electromagnetic field between them. Modes have transverse wavevector $k$ and longitudinal wavenumber $m_n = n\pi/d$, $n \ge 1$, with frequency $\omega = c\sqrt{k^2 + m_n^2}$. Each mode has $\tfrac12\hbar\omega$, and the zero-point energy per unit area is

$$
\frac{E}{A} = \frac{\hbar c}{2}\sum_{n\ge1}\int \frac{d^2k}{(2\pi)^2}\,\sqrt{k^2 + m_n^2},
$$

with the factor 2 for two polarizations included below. For a massless Dirichlet scalar first, the transverse integral, regularized by analytic continuation in the exponent, is

$$
\int_0^\infty \frac{k\,dk}{2\pi}\sqrt{k^2 + m^2} = \frac{1}{4\pi}\int_0^\infty du\,(u + m^2)^{1/2}.
$$

The integral $\int_0^\infty (u + m^2)^{-s}\,du = (m^2)^{1-s}/(s - 1)$ at $s = -\tfrac12$ gives $\tfrac{1}{4\pi}(-\tfrac23 m^3) = -m^3/(6\pi)$. The sum over modes is then

$$
\frac{\hbar c}{2}\sum_n\left(-\frac{1}{6\pi}\right)\left(\frac{n\pi}{d}\right)^3 = -\frac{\hbar c\,\pi^2}{12\,d^3}\,\zeta(-3), \qquad \zeta(-3) = \frac{1}{120}.
$$

So $E/A = -\pi^2\hbar c/(1440\,d^3)$ for the scalar. Between perfect conductors the electromagnetic field has two polarizations: the TE modes obey Dirichlet conditions with $n \ge 1$, the scalar's sum; the TM modes obey Neumann conditions, with the same $n \ge 1$ and an extra $n = 0$ mode whose energy per unit area does not depend on $d$ and drops out of the force. The two together double the scalar:

$$
\frac{E}{A} = -\frac{\pi^2\hbar c}{720\,d^3},
$$

and the force per unit area is

$$
\frac{F}{A} = -\frac{\partial(E/A)}{\partial d} = -\frac{3C}{d^4}, \qquad C = \frac{\pi^2\hbar c}{720},
$$

that is $F/A = -\pi^2\hbar c/(240\,d^4)$. At $d = 1\ \mu$m: $E/A = -4.33375 \times 10^{-10}\ \mathrm{J/m^2}$ and $F/A = -1.30013 \times 10^{-3}\ \mathrm{Pa}$, an attraction of 1.30 mPa, about $1.3 \times 10^{-8}$ of an atmosphere.

The regularization removes the terms that do not depend on $d$ (the bulk of free space), and the $d$-dependent term is the physical one. This is the standard interpretation of the zeta step; it is stated here as the convention used; a derivation from a cutoff lies outside this tier. The lattice of Tier 17a is the cutoff version of the 1+1 case, where the same convention and the cutoff give the same $-\pi\hbar c/(24L)$.

The 3D result is not the 1+1 formula. The analogue is the same mode sum with one transverse dimension fewer and one scalar polarization, and the two numbers differ: $1/24$ against $1/720$ and $1/240$.

## Sphere and plate

A sphere of radius $R$ above a plate, at closest separation $d$, has the force of the proximity-force approximation (PFA): each annulus of the sphere, of area $2\pi r\,dr$ at height $h = d + r^2/(2R)$ above the plate (for $r \ll R$), holds the plate-plate energy per area $E(h)$. With $dh = r\,dr/R$ the energy is $U(d) = 2\pi R\int_d^\infty E(h)\,dh$, and the force is $F = -dU/dd$:

$$
F_{\mathrm{sphere}}(d) = 2\pi R\,E(d),
$$

the energy per area of the plate-plate geometry at the same separation, times $2\pi R$. For the electromagnetic plates, $F_{\mathrm{sphere}} = -\pi^3\hbar c R/(360\,d^3)$. This is the derivation used for the sphere; it is valid when $d \ll R$.

## Literature and verification

Every source is listed with what was checked.

- Lamoreaux, S. K. (1997), "Demonstration of the Casimir Force in the 0.6 to 6 μm Range", Phys. Rev. Lett. 78, 5–8, DOI 10.1103/PhysRevLett.78.5. Checked: Crossref (title, author, volume, pages, 6 January 1997), and the paper's text in an open copy (https://www.mit.edu/~kardar/research/seminars/Casimir/PRL-Lamoreaux.pdf). The paper measures the force between a flat plate and a spherical lens of radius of curvature 11.3 ± 0.1 cm, both gold on copper, with a torsion pendulum; it takes the force from the proximity force theorem, $F = 2\pi RE$, the result derived above; it fits the measured force as $(1 + \delta)$ times the theory plus an offset, and over 216 sweeps finds $\delta = 0.01 \pm 0.05$, "agreement with theory at the level of 5%". The closest approach was about 0.6 μm. A later erratum (Lamoreaux 1998, Phys. Rev. Lett. 81, 5475) corrects the lens radius to 12.5 ± 0.3 cm, as reported by later reviews; the erratum was not opened, so the corrected radius is unverified here.
- Casimir, H. B. G. (1948), Proc. K. Ned. Akad. Wet. 51, 793: the parallel-plate energy and force of the electromagnetic field. Not opened; the formulas above are checked against the derivation; the paper itself is not consulted. Unverified as a citation.
- Euler–Maclaurin formula and Bernoulli numbers: Abramowitz and Stegun (1964), chapter 23 (standard; not opened for this tier).
- The Literature Map in the specification has no entry for the Casimir effect; the Tier 17a row of `docs/plans/tier15_onward.md` names Lamoreaux 1997 as the data.

The 3D measurement's data points, and the theory set beside them in standard uncertainties, belong to a later tier: $\delta = 0.01 \pm 0.05$ is the paper's summary, and its fit, its electrostatic subtraction and the erratum's radius have to be read and redone before a comparison of this tier's own.

## Slice 24: a massive field, periodic ends, and the sphere–plate sum

Trigger, in this tier's vocabulary: the field is massless with Dirichlet ends, so its Casimir energy is $-\pi\hbar c/(24L)$ and no other. Three things have no code: the same field with a mass $m$, whose energy depends on $mL$; the chain with periodic ends, whose energy is $-\pi\hbar c/(6L)$; and Lamoreaux's sphere beside a plate. The tests are in `tests/test_tier17a_massive_and_plates.py` (failing, then passing) and `tests/test_tier17a_massive.py`. Code: `engine/tier17a_fields/massive.py`, `bessel.py`, `sphere_plate.py`. Assumptions A17a.2 to A17a.5 are registered. A17a.1 names its two relaxations (a mass by A17a.2, periodic ends by A17a.3), and its closed forms stand at $m = 0$.

Notation: $\Omega = mc^2/\hbar$ (rad/s), $\mu = mc/\hbar = \Omega/c$ (the inverse Compton wavelength, 1/m), $\kappa = 2c/a$.

### The lattice

A Klein–Gordon field on $N$ sites has $\omega^2 = \Omega^2 + \kappa^2\sin^2(ka/2)$. With Dirichlet ends ($L = (N+1)a$), $ka/2 = n\pi/(2M)$, $M = N + 1$, $n = 1, \dots, N$. With periodic ends ($L = Na$), $ka/2 = n\pi/N$, $n = 0, \dots, N - 1$, and the zero mode is $\omega_0 = \Omega$. At $\Omega = 0$ these are 17a's modes.

The regulated sum is 17a's: $E = \tfrac12\hbar\sum\omega_n$, with bulk $\tfrac12\hbar I$, $I = \int G$ over the chain, where $G(x) = \sqrt{\Omega^2 + \kappa^2\sin^2(\theta x)}$ and $\theta = \pi/(2M)$ or $\pi/N$. The surface is $-\tfrac14\hbar(G(0) + G(M))$ for Dirichlet ends and $0$ for periodic ends. The Casimir energy is $E - \text{bulk} - \text{surface}$. At $\Omega = 0$ the Dirichlet bulk is $2\hbar cL/(\pi a^2)$ and the surface is $-\hbar c/(2a)$: 17a's two terms.

Why the sum is regulated this way. $G$ is analytic on the real axis, and its odd derivatives vanish at the Dirichlet ends (it is even about $x = 0$ and about $x = M$). So the Euler–Maclaurin corrections are exponentially small, and the remainder is the Poisson sum of the continuum below. The strip of analyticity of $G$ has half-width $\mu L/\pi$ (Dirichlet) or $\mu L/(2\pi)$ (periodic), set by the nearest singularity at $\sin^2(\theta x) = -\Omega^2/\kappa^2$. The bulk integral $I$ is taken on a grid of $q$ points per site, with error of order $e^{-2\mu L q}$ (periodic: $e^{-\mu L q}$) times the bulk. At a fixed $q$ that is $O(1)$ of the bulk for small $\mu L$, so `refinement` takes $q \ge \max(32, 40/(\mu L))$. This was a defect found while testing this slice, and it is fixed in its own commit.

### The continuum: Poisson sums with K_1

Poisson summation of the lattice sum, with $\int_{-\infty}^{\infty}\cos(bk)\sqrt{k^2 + \mu^2}\,dk = -2\mu K_1(\mu|b|)/|b|$ (Gradshteyn and Ryzhik 3.771.2, unread for this tier), gives the $L$-dependent parts in closed form:

$$E_D(L, m) = -\frac{\hbar c\,\mu}{2\pi}\sum_{p \ge 1}\frac{K_1(2p\mu L)}{p}, \qquad E_P(L, m) = -\frac{\hbar c\,\mu}{\pi}\sum_{p \ge 1}\frac{K_1(p\mu L)}{p}.$$

$K_1$ is evaluated as $K_1(x) = \int_0^\infty e^{-x\cosh t}\cosh t\,dt$ by the trapezoidal rule with step $0.1$ (`bessel.k1`). Its discretisation error is below $10^{-30}$ relative for $10^{-6} \le x \le 28$, an estimate from the strip $|\mathrm{Im}\,t| < \pi/2$ (Trefethen and Weideman 2014, unread). At larger $x$ the integrand is close to a Gaussian of width $1/\sqrt{x}$, and a fixed step loses accuracy: $2\times10^{-9}$ relative at $x = 100$, $10^{-2}$ at $x = 400$. Above $x = 28$ the step is $0.1\sqrt{28/x}$, which holds the Gaussian estimate $2e^{-2\pi^2/(xh^2)}$ below $10^{-30}$. The binary64 rounding of a sum of $n$ terms is of order $n u$, with $u = 2^{-53}$.

### The massless limit, and the mass's linear term

With the Mellin transform $M(s) = \int_0^\infty x^{s-1}K_1(x)\,dx = 2^{s-2}\Gamma(\tfrac{s-1}{2})\Gamma(\tfrac{s+1}{2})$ (Abramowitz and Stegun 1964, section 9.6, unread), the series is $\sum_p K_1(pz)/p = \frac{1}{2\pi i}\int z^{-s}\zeta(1+s)M(s)\,ds$. Its poles on the right of the contour give, with $\zeta(1 + s) \sim 1/s$ at $s = 0$ and $\Gamma(\tfrac{s-1}{2}) \sim 2/(s-1)$ at $s = 1$:

$$\sum_{p\ge1}\frac{K_1(pz)}{p} = \frac{\zeta(2)}{z} + M(0) + O(z\ln z) = \frac{\pi^2}{6z} - \frac{\pi}{2} + O(z\ln z).$$

So $E_D = -\pi\hbar c/(24L) + mc^2/4 + O(\mu^2L\ln\mu L)$ and $E_P = -\pi\hbar c/(6L) + mc^2/2 + O(\mu^2L\ln\mu L)$. The massless values are 17a's Dirichlet result and the periodic $-\pi\hbar c/(6L)$, both derived here. The linear terms are $L$-independent and do not enter the force. For periodic ends, $mc^2/2$ is the zero mode's $\tfrac12\hbar\Omega$. For Dirichlet ends, $mc^2/4$ is the mass part of the lattice surface. So the periodic Casimir energy keeps its zero mode at small $\mu L$, and the Dirichlet one has none.

At large $\mu L$ the Dirichlet energy falls as $e^{-2\mu L}$, the image path of length $2L$ between the two ends. The periodic energy falls as $e^{-\mu L}$, the winding path of length $L$ around the circle. The two-term series $K_1(z) \sim \sqrt{\pi/2z}\,e^{-z}(1 + 3/(8z) - 15/(128z^2))$ gives `dirichlet_tail_asymptote`.

### The continuum passage (A17a.5)

Criterion: $a/L \ll 1$ and $a\mu < 1$, so the spacing is below the Compton wavelength $1/\mu$. Error: of order $(a/L)^2 + (a\mu)^2$, the order of the dispersion's relative error. Exactly, with $x = ka/2$, $0 \le 1 - (\sin x/x)^2 \le x^2/3$ on $0 < x \le \pi/2$, so $0 \le (\omega_c^2 - \omega_{\text{lat}}^2)/\omega_c^2 \le (ka)^2/12$ (`dispersion_error_bound`). At $m = 0$ with Dirichlet ends, the coefficient of $(a/L)^2$ is $\pi^2/240$ (17a's $\theta^2/60$).

### The sphere beside a plate (A17a.4)

Proximity-force approximation (Derjaguin 1934, unread): $U(d) = 2\pi R\int_d^\infty E(h)\,dh$ and $F = -dU/dd = 2\pi R\,E(d)$. The electromagnetic plates have $E(h) = -\pi^2\hbar c/(720 h^3)$ per area, checked above against the two polarisations of the scalar's $-\pi^2\hbar c/(1440h^3)$. So

$$U(d) = -\frac{\pi^3\hbar c R}{720\,d^2}, \qquad F(d) = -\frac{\pi^3\hbar c R}{360\,d^3},$$

attractive. The expansion is in $d/R$. Its first correction is of relative order $d/R$, and only that order is stated, since its coefficient is unread for this tier. Refused where $d \ge R$.

### Numbers read from the runs

Each figure comes from `engine/tier17a_fields` as it stands at this commit. Masses are set by $\mu L$ at $L = 1$ m, or at $L = 201$ m where noted.

| Check | Value |
|---|---|
| Dirichlet continuum, $(E - mc^2/4)/(-\pi\hbar c/24L) - 1$, $\mu L = 10^{-3}$ | $+5.3\times10^{-6}$ |
| Periodic continuum, $(E - mc^2/2)/(-\pi\hbar c/6L) - 1$, $\mu L = 10^{-3}$ | $+1.4\times10^{-6}$ |
| Dirichlet lattice ($N = 200$, $a = 1$ m, $L = 201$ m), linear term removed, against 17a's closed form at $\mu L = 10^{-3}$ | $+5.2\times10^{-6}$ |
| Dirichlet lattice against continuum at $\mu L = 1$, $N = 50, 100, 200, 400$ | $1.02, 0.26, 0.066, 0.017 \times 10^{-4}$; ratios $3.92, 3.96, 3.96$ |
| Periodic lattice against continuum at $\mu L = 1$, $N = 50, 100, 200, 400$ | $1.71, 0.43, 0.11, 0.027 \times 10^{-4}$; ratios $4.00, 4.00, 4.01$ |
| Dirichlet tail at $\mu L = 5$, against the two-term series | $+1.0\times10^{-4}$, the size of the next term |
| $K_1(1)$, trapezoid at steps $0.1$ and $0.05$ | agree to $1.3\times10^{-15}$ |
| PFA force, $R = 0.113$ m, $d = 0.6\ \mu$m | $F = -1.4245$ nN; $U = -4.27\times10^{-16}$ J |
| PFA model order, $d/R$ | $5.3\times10^{-6}$ |
| Plates' $E/A$ at $d = 1\ \mu$m | $-4.3338\times10^{-10}$ J/m$^2$, agreeing with the figure above |

### Lamoreaux 1997 against the PFA: not compared

The record `CASIMIR` (`simulation/datasets/casimir.py`) holds Lamoreaux's fit $\delta = 0.01 \pm 0.05$ over 216 sweeps, the lens's radius $11.3 \pm 0.1$ cm, and the closest approach $0.6\ \mu$m. It holds no force against separation: the paper's points are in its figure, and the record does not hold them. Its note says the $\pm$ convention is unread. The comparison is therefore left "to read", with two things to read: the force points with their $\sigma$, and the convention. The PFA gives $F = -1.4245$ nN at the closest approach, with model order $5.3\times10^{-6}$. That is far below the 5% that Lamoreaux states, so the PFA's own error does not limit the comparison. The comparison itself is undecided (A0.40).

### Literature

- Lamoreaux, S. K. (1997), Phys. Rev. Lett. 78, 5–8 (read in an open copy; see the record `CASIMIR`).
- Casimir, H. B. G. (1948), Proc. K. Ned. Akad. Wet. 51, 793 (unread; the plate energy is checked against this tier's derivation).
- Derjaguin, B. V. (1934), Kolloid-Zeitschrift 69, 155 (unread; the proximity approximation).
- Gradshteyn, I. S., and Ryzhik, I. M., 3.771.2 (unread). Abramowitz, M., and Stegun, I. A. (1964), sections 9.6 and 9.7 (unread). Trefethen, L. N., and Weideman, J. A. C. (2014), SIAM Review 56, 385 (unread).
