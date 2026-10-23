# Tier 14a: waves of matter

This is the first section of Tier 14a's notes. It covers the slice that opens the quantum line: the trigger, the equation, the grid and its operators, the Crank-Nicolson step with its error, and the two runs with their closed forms. The Scene, the sandbox views and the remaining presets are later slices.

## The trigger

The trigger that opens 14a is Davisson and Germer's. A beam of classical particles (Tiers 1, 2 and 7) carries no wavelength. A particle that meets a rigid facet leaves it along the mirror image of its velocity, $v' = v - 2 (v \cdot n) n$ (Tier 1's `reflect`), and scaling v by a speed scales v′ by the same factor, so the direction is the same at every energy. A surface of facets can send classical particles into maxima, but none of them moves with the voltage. Davisson and Germer's beams move. In the {100}-azimuth a beam near grazing rose from colatitude 85° at 32.0 V to 60° at 42.5 V (Phys. Rev. 30, 705 (1927), Table II, p. 725). The strongest beam lies at 50° for 54 V in the {111}-azimuth, and its companion in the {100}-azimuth at 44° for 65 V (Table I, p. 722). The row spacing is d = $\sqrt{3} s / 2 = 2.15$ Å, from the atomic spacing $s = 2.48$ Å (p. 724). Tier 11d's grating condition, $d \sin \theta = m \lambda$, describes such beams for light; the wavelength a classical particle lacks is de Broglie's.

The tests are in `tests/test_tier14a_davisson_germer.py`. The classical one computes the reflected direction off facets tilted 0° to 45° at 32.0 V and at 42.5 V and finds it unmoved, against the measured 25°. The 14a ones put the first order at 50.9° for 54 V and at 45.0° for 65 V, each inside the paper's 4° bound on a beam's angle (below).

The classical atom's collapse is 14b's trigger, by the coordinator's ruling of 2026-10-12 (CLAUDE.md rule 8): hydrogen's stationary states are a 14b result, so the atom waits for 14b. The rest of this section is that trigger, as the Tier 11c test states it.

### The classical atom, 14b's trigger

Tier 11c gives a charge an orbit and a radiated power. Larmor's formula (Larmor, 1897) gives the power of a charge q with acceleration a:


$$
P = q^2 a^2 / (6 \pi \epsilon_0 c^3).
$$


An electron on the Bohr radius, $a_0 = 5.29177 \times 10^{-11}$ m, is pulled by the Coulomb force, so its acceleration is $a = k e^2$ / (m $a_0^2$), with $k = 1/(4\pi \epsilon_0)$. Its energy is $E = -k e^2$ / (2r). Energy lost at rate P shrinks the orbit, and the two relations combine into


$$
\mathrm{dr}/\mathrm{dt} = -(4/3) (k e^2 / m)^2 / (c^3 r^2), \text{so} r^3 = r_0^3 - 4 r_e^2 c t,
$$


with $r_e = k e^2 / (m c^2) = 2.818 \times 10^{-15}$ m the classical electron radius. The radius reaches zero at


$$
t = r_0^3 / (4 r_e^2 c) = 1.56 \times 10^{-11} s.
$$


Hydrogen is observed to last indefinitely, with an ionization energy of 13.598 eV (NIST, the plan's figure, last digit not re-checked against the NIST table here). The classical model fails at this point, and the trigger test is `tests/test_tier11c_classical_atom.py::test_an_electron_orbiting_a_proton_keeps_its_orbit`, kept as written and registered as 14b's. The test asserts that the radius cubed stays above ($10^{-13}$ m)³ at $2 \times 10^{-11}$ s. It is a strict expected failure: the classical model gives $r^3 = -4.2 \times 10^{-32}$ m³ at that time, so the orbit fails. A model keeps the orbit only through the stationary states, which are 14b's result; 14a does not supply them.

## The equation

The equation is Schrödinger's (Schrödinger, 1926). Its time-dependent form for a particle of mass m in a potential V is


$$
i \hbar \partial\psi/\partial t = -(\hbar^2/2m) \partial^2\psi/\partial x^2 + V \psi.
$$


De Broglie (1924) proposed that a particle of momentum p has a wave of wavelength $\lambda = h / p$ and frequency E / h. A wave of that frequency and wavelength, for a free particle with $E = p^2 / 2m$, obeys the equation above with $V = 0$: the plane wave e^{i(px − Et)/$\hbar$} satisfies it exactly. The factor i in front of the time derivative is what makes the equation first order in time, so the phase rotates at the energy and the norm is conserved.

Planck's constant is exact by the SI of 2019, $h = 6.62607015 \times 10^{-34}$ J s, so $\hbar = h / 2\pi = 1.0545718 \times 10^{-34}$ J s is exact too (A14a.4). The electron's mass, CODATA 2018 (Tiesinga et al., Rev. Mod. Phys. 93, 025010, 2021), is $m = 9.1093837015(28) \times 10^{-31}$ kg; the engine carries three standard uncertainties, so its range is $\pm8.4 \times 10^{-40}$ kg. Why $\hbar$ is small: a 1 g ball at 1 m/s has a wavelength of $6.6 \times 10^{-31}$ m, far below anything a balance or a plate can register. The electron's wavelength at 1 eV is about 1.2 nm.

Sources: de Broglie, L. (1925), "Recherches sur la théorie des quanta", Annales de Physique, 10e série, tome 3, pp. 22–128 (his 1924 thesis). The volume and pages agree with the Crossref record of the article (doi:10.1051/anphys/192510030022); the original was not read. Schrödinger, E. (1926), "Quantisierung als Eigenwertproblem", Annalen der Physik 79, pp. 361–376 (stationary states), with the same status: Crossref gives pp. 361–376 under the publisher's running volume 384 (doi:10.1002/andp.19263840404), the original was not read. The time-dependent equation, part IV, Annalen der Physik 81, pp. 109–139 (running volume 386, doi:10.1002/andp.19263861802), checked the same way, the original not read.

## Diffraction of matter

De Broglie's wavelength for a kinetic energy E is $\lambda = h / \sqrt{2 m E}$, below c (A14a.5). For $E = 54$ eV, with CODATA 2018's electron mass, $\lambda = 1.66895$ Å. The relativistic momentum shortens $\lambda$ by at most E / (4 m c²) of itself, which is $2.6 \times 10^{-5}$ at 54 eV; the engine's bound contains the exact relativistic value.

A row of spacing d, scattering a beam of wavelength $\lambda$, has its orders at $\sin \theta_m = m \lambda / d$ (Tier 11d's `orders`, A11.69). With $d = 2.15$ Å the first order lies at $\theta_1 = 50.92^\circ$ from the normal, and the second is closed (2λ / d > 1).

### What Davisson and Germer measured

The record is the paper itself, Phys. Rev. 30, 705–740 (1927), read from a scan of the journal pages. The electrons left a gun with apertures 1 mm across and met the {111} face of the crystal at normal incidence, 7 mm from the gun. A double Faraday box collected them, its openings 1.0 mm and 2.0 mm across and 11 mm from the target, with a retarding potential that admitted only electrons of nearly full speed. The colatitude $\theta$ is the angle of the collector from the reversed beam, which is also the angle from the surface's normal. The paper measured these figures for the beam called the "54 volt" beam:

- the voltage and the colatitude at which the beam is strongest, 54 V and 50° in the {111}-azimuth (Table I, p. 722), from collector current against voltage at colatitudes 5° apart (Fig. 9) and from colatitude curves (Fig. 10);
- the position of the maximum, read from the difference between the measured curve and an estimated background (Fig. 12), with every angle corrected by $2 \cos(\phi - 1^\circ)$ degrees for the tilt of the crystal's normal from the axis of rotation (p. 718);
- the width: about 25° in colatitude and 30° in azimuth, against least possible widths of 8.5° and 13.5° set by the apertures (p. 718);
- the spread in voltage: the beam appears near 40 V and is still prominent at 64 V, a range in equivalent wavelength about a quarter of the wavelength at the maximum (p. 733).

The paper prints no uncertainty for the voltage and none for a single angle. It gives one bound. The beams lie systematically off the plane grating lines, and the angle corrections that would put them on run "from zero to about four degrees" (p. 730). The authors take the offsets as mechanical imperfection, and say a new tube is being built to settle it.

The paper also discusses refraction. The space lattice beams occur as if the crystal's layer spacing were shrunk by a factor $\beta$, from 0.7 at the lowest speeds to 0.9 near 370 V. Eckart read $\beta$ as an index of refraction $\mu$ of the crystal for the electron waves, and the paper gives $\mu = [(V + \phi)/V]^½$ with $\phi$ the voltage equivalent of the work function (pp. 730–732). The inner potential changes the wavelength inside the crystal, and with it the voltage at which the layers scatter in phase. It does not move the surface grating's angle outside. The component of the wave vector along the surface is the same inside and outside, so $d \sin \theta = n \lambda$ holds with the wavelength outside, at any inner potential.

The paper's wavelength is $\lambda = (150/V)^½$ Å, 1.67 Å at 54 V (Table I), de Broglie's h / mv. It prints no wavelength from the grating. The figure 1.65 Å often quoted is $d \sin \theta = 2.15$ Å $\times \sin 50^\circ = 1.647$ Å. That figure is derived from the measured angle, so it is the same measurement as the angle and not a second test. Its quotation in the authors' Nature letter (Nature 119, 558–560 (1927), the bibliographic record confirmed through Crossref) was not read, since the letter could not be fetched from the sandbox.

### The comparison

Each angle carries the paper's 4° bound as a maximum, $\sigma = 4^\circ$/$\sqrt{3} = 2.31^\circ$ (A0.40). The 2.15 Å enters the prediction with its printed half-unit as a maximum. The derived $d \sin \theta$ carries the angle'$s \sigma$, 0.056 Å. The figures are from `davisson_germer_1927` in `simulation/wave_runs.py`.

| Figure | Run | Measured | $\sigma$ | Separation | Verdict |
|---|---|---|---|---|---|
| 54 V beam, colatitude, degrees | $50.92 \pm 0.58$ | 50 | 2.31 | $0.40\sigma$ | agrees |
| 65 V beam, colatitude, degrees | $45.03 \pm 0.47$ | 44 | 2.31 | $0.45\sigma$ | agrees |
| $d \sin \theta$ at 54 V, Å (from the angle) | 1.66895 | 1.647 | 0.056 | $0.39\sigma$ | agrees |

The first slice of this tier compared 1.65 Å with $\sigma = 0.0029$ Å, the printed half-unit, and found $6.6\sigma$. That $\sigma$ is not the record's: the paper's own bound on an angle is 4°, and the printed digits of a derived figure say nothing about it. The comparison the record allows is the one above, and de Broglie's wavelength agrees with both beams.

## The grid and the Laplacian

The wave function is held at the points $x_j = x_0 + j \mathrm{dx}$, $j = 0$, $\ldots$, n − 1, a uniform grid of spacing dx. The wave function is zero at the two walls, one spacing beyond the first and the last point (A14a.3). The second derivative on the grid is the second difference


$$
\partial^2\psi/\partial x^2 \text{at} x_j \approx (\psi_{j+1} - 2 \psi_j + \psi_{j-1}) / \mathrm{dx}^2,
$$


with $\psi = 0$ at the walls. Its error is $(\mathrm{dx}^2/12) \partial^4\psi/\partial x^4$ at each point, second order in dx.

The Hamiltonian $H = -(\hbar^2/2m) \partial^2/\partial x^2 + V$ acts on a grid wave function as a tridiagonal matrix. Its diagonal is $\hbar^2/(m \mathrm{dx}^2) + V_j$ and its neighbour off-diagonal is $-\hbar^2/(2m \mathrm{dx}^2)$. The two forms, a function applied to $\psi$ and the bands, are tested to agree (`tests/test_tier14a_grid.py`).

A worked check on the grid: a sine $\sin(k \pi x / L)$ between walls at 0 and L is an eigenvector of the discrete Laplacian. Its eigenvalue is $-(2/\mathrm{dx}^2)(1 - \cos(k \pi \mathrm{dx} / L))$, which equals $-(k \pi / L)^2$ times $(1 - (k \pi \mathrm{dx} / L)^2 / 12 + \ldots)$. With $L = 1$ nm and 99 interior points, $\mathrm{dx} = 0.01$ nm, and for $k = 1$ the relative error is $8.2 \times 10^{-5}$.

## Crank-Nicolson, and why it keeps the norm

The Crank-Nicolson scheme (Crank and Nicolson, 1947) averages the explicit and implicit steps. With $\tau = \mathrm{dt} / 2\hbar$,


$$
(1 + i \tau H) \psi^{n+1} = (1 - i \tau H) \psi^n.
$$


The left side is tridiagonal, with diagonal $1 + i \tau (\hbar^2/m \mathrm{dx}^2 + V_j)$ and off-diagonal $i \tau (-\hbar^2/2m \mathrm{dx}^2)$. The system is solved by the Thomas algorithm (Thomas, 1949; Press et al., Numerical Recipes, §2.4): a forward sweep divides each row by its pivot and eliminates the lower band, then a back substitution runs from the last point to the first. The solver is `thomas_solve` in `engine/tier14a_waves_of_matter/schrodinger.py`, and it is tested against dense elimination with partial pivoting on a random complex system of 12 rows (agreement to $10^{-13}$).

Why the norm is kept. For a Hermitian H, the matrix $U = (1 + i \tau H)^{-1} (1 - i \tau H)$ is unitary: $U\dagger U = 1$ holds whenever $H = H\dagger$. So in exact arithmetic the norm $\int|\psi|^2 \mathrm{dx}$ is unchanged by each step, for any dt and any V. The explicit step $\psi - i (\mathrm{dt}/\hbar) H \psi$ does not keep the norm. Its norm changes by $(\mathrm{dt}/\hbar)^2 \langle H\psi|H\psi$⟩ per step, since the cross terms cancel when $\langle\psi|H\psi$⟩ is real. For the packet at $\mathrm{dt} = t_s / 500$ the explicit step changes the norm by $7.5 \times 10^{-7}$ in one step, against a budget of $7.8 \times 10^{-14}$, while the Crank-Nicolson step changes it by $4 \times 10^{-16}$. The test `test_explicit_euler_breaks_the_budget_in_its_first_step` asserts the first gap, and the second is inside the budget.

Every figure the runs give is computed in binary64 floats and Python's `complex`, and is an estimate: its size is the declared error beside it, and no range is proven for it (`simulation/wave_runs.py`, `ESTIMATE`; the complex type of `mathematics_advanced.md` 2.1 replaces it). Davisson and Germer's figures are read from the record `DAVISSON_GERMER_1927`, and Tonomura's voltage from `TONOMURA_1989` (`docs/guides/data.md`).

Rounding. In binary64 the norm drifts by rounding only. The budget for one step is a count of operations: (2n + 96) u, with $u = 2^{-53}$, from n terms in the norm's sum and about 48 rounded operations at each point of the step (A14a.2). It is an estimate from the count. Each counted operation is taken at its worst, but a proven bound on the solve's forward error also carries the condition number of $1 + i \tau H$, $\sqrt{1 + (\tau E_{\max})^2}$ with $E_{\max} = 2\hbar^2/(m \mathrm{dx}^2)$ the grid's largest energy, and the count leaves it out. $\tau E_{\max}$ is 0.4 and 0.8 on the packet's two grids and 25 and 51 on the box's. The measured drifts lie below the estimate on all of them, since the rounding errors of a step do not all add in one direction. `evolve` checks each step against it and refuses the step that breaks it (`StepBudgetError`). The measured drift in the presets is far below the budget: after 1000 steps on 301 points the norm is off by $2.9 \times 10^{-14}$, and after 2000 steps on 601 points by $3.7 \times 10^{-13}$. The budget per step on those grids is $7.8 \times 10^{-14}$ and $1.4 \times 10^{-13}$.

## Readings of a wave

The probability density is $|\psi|^2$, and every reading is a Riemann sum with the spacing dx: the norm $\int|\psi|^2 \mathrm{dx}$, the mean place $\langle x\rangle = \int x|\psi|^2 \mathrm{dx}$ / norm, the spread $\sigma_x$ = $\sqrt{\langle (x - \langle x\rangle)^2\rangle}$ with the second moment summed about the mean in two passes, and the overlap $\langle a|b\rangle = \int a$* b dx. The packet's spread is $\sigma_x$. A wave of norm two is refused at the start (A14a.1), since its probability would not integrate to one (`require_unit_norm`).

## The method and its error

Declared errors come from two runs. The coarse run has spacing dx and step dt; the fine run has both halved. Crank-Nicolson's truncation error is O(dt² + dx²), second order in each, so for a reading R with error C h²,

    R_fine − R_coarse = C h² (1 − 1/4),   and the fine run's error ≈ (R_coarse − R_fine) / 3.

Richardson (1911) extrapolates to R_fine + (R_fine − R_coarse)/3, and the estimate of the fine run's error is |R_fine − R_coarse| / 3. The estimate is an estimate from the two runs: its order is the leading one, and the tests check the ratio of the two runs' errors against 4. Decision 8 of `docs/plans/decisions.md` lets Richardson's estimates stand as declared errors when the closed form checks them.

The check on the box (`tests/test_tier14a_presets.py::test_the_grid_error_falls_as_the_square_of_the_spacing`) is the second-order test: the ratio of the coarse to the fine error of the first level is 4 within 5 per cent. The packet's spread gives the same ratio: its relative error at 2 spreading times is $-1.00 \times 10^{-3}$ on the coarse run and $-2.50 \times 10^{-4}$ on the fine one.

Energy from the phase. For a grid stationary state with energy E, the overlap with the initial state rotates as e^{−iEt/$\hbar$}. Crank-Nicolson rotates an eigenstate by $(1 - i\alpha)/(1 + i\alpha)$ per step, with

$$
\alpha = E \mathrm{dt} / 2\hbar,
$$

so the phase per step is

$$
-2 \arctan \alpha = -2\alpha + (2/3)\alpha^3
$$

and the energy read from the total phase is low by the relative amount $\alpha^2/3$. On the coarse box run $\alpha = \pi / 500$ and that amount is $1.3 \times 10^{-5}$, which Richardson removes with the fine run at half the step.

## The two presets

Both runs are in `simulation/wave_runs.py`, built from the engine's grid, Crank-Nicolson step and readings only. They are not yet in the sandbox's preset catalogue; that needs the Scene's wave function (a later slice).

### A free packet spreads

A Gaussian packet at rest,

$$
\psi(x, 0) = (2\pi \sigma_0^2)^{(-1/4)} \exp(-x^2 / 4\sigma_0^2),
$$

with $\sigma_0 = 1$ nm, spreads by the closed form


$$
\sigma(t) = \sigma_0 \sqrt{1 + (\hbar t / (2 m \sigma_0^2))^2}.
$$


The spreading time is $t_s = 2 m \sigma_0^2 / \hbar = 1.7276 \times 10^{-14}$ s. The coarse run has $\mathrm{dx} = 0.1$ nm and $\mathrm{dt} = t_s / 500$; the fine run, $\mathrm{dx} = 0.05$ nm and $\mathrm{dt} = t_s / 1000$. Both run to 2 $t_s$ on a grid from −15 nm to 15 nm. The readings, in nm:

| t / $t_s$ | coarse | fine | extrapolated | declared error | closed form | agrees |
|---|---|---|---|---|---|---|
| 0.5 | 1.117755 | 1.117964 | 1.118034 | $6.98 \times 10^{-5}$ | 1.118034 | yes |
| 1.0 | 1.413330 | 1.413993 | 1.414213 | $2.21 \times 10^{-4}$ | 1.414214 | yes |
| 1.5 | 1.801216 | 1.802385 | 1.802775 | $3.90 \times 10^{-4}$ | 1.802776 | yes |
| 2.0 | 2.233833 | 2.235509 | 2.236067 | $5.59 \times 10^{-4}$ | 2.236068 | yes |

At 2 $t_s$ the extrapolated width is within $1 \times 10^{-6}$ nm of the closed form, and its declared error is $5.6 \times 10^{-4}$ nm. The run takes about 4 seconds for both grids. The width agrees at every checkpoint, and the tests assert that (`tests/test_tier14a_presets.py::test_the_free_packet_spreads_as_sigma_zero_root_one_plus_t_squared_within_the_declared_error`).

### An electron in a box

A box of width $L = 1$ nm, with walls at 0 and L, has the stationary states

$$
\psi_n = \sqrt{2/L} \sin(n \pi x / L)
$$

and the energies


$$
E_n = n^2 \pi^2 \hbar^2 / (2 m L^2).
$$


The run starts from the grid's own stationary state, the discrete sine $\sin(n \pi (j+1) / (M+1))$, normalized. That state is an exact eigenvector of the discrete Hamiltonian, so the run's phase after half a period of the first level is set by the discrete energy alone, and the energy read from the phase is compared with $E_n$. Coarse: $M = 99$ interior points, $\mathrm{dt} = T_1 / 500$. Fine: $M = 199$ points, $\mathrm{dt} = T_1 / 1000$, with $T_1 = 2\pi \hbar / E_1 = 1.1 \times 10^{-14}$ s.

| n | closed form, eV | coarse, eV | fine, eV | extrapolated, eV | declared error, eV | relative error of extrapolation |
|---|---|---|---|---|---|---|
| 1 | 0.37603 | 0.375994 | 0.376021 | 0.376030 | $9.0 \times 10^{-6}$ | $-1.6 \times 10^{-9}$ |
| 2 | 1.50412 | 1.503310 | 1.503918 | 1.504121 | $2.0 \times 10^{-4}$ | $-8.3 \times 10^{-8}$ |
| 3 | 3.38427 | 3.378175 | 3.382744 | 3.384268 | $1.5 \times 10^{-3}$ | $-1.2 \times 10^{-6}$ |

All three levels agree with the closed form inside the declared error, and the first level's coarse error is 4 times its fine error to within 5 per cent. The grid's own discrete energy for $n = 1$ differs from $E_1$ by the factor $1 - (\pi \mathrm{dx} / L)^2/12 = 1 - 8.2 \times 10^{-5}$ on the coarse grid, which is the error the extrapolation removes. The test is `tests/test_tier14a_presets.py::test_the_box_levels_agree_with_n_squared_pi_squared_hbar_squared_over_2_m_L_squared`.

### Tunnelling through a barrier

A packet of mean energy $E = 1$ eV meets a rectangular barrier of height $V_0 = 3$ eV and width $a = 0.2$ nm, centred on the origin. The packet starts at $x = -12$ nm with $\sigma_0 = 1$ nm, moves right with mean momentum $\hbar k_0$, $k_0 = \sqrt{2\mathrm{mE}}/\hbar = 5.12$ nm⁻¹, and the run ends at $2.64 t_s = 45.6$ fs, after the packet has passed the barrier and the reflected part has left it. The closed form for a plane wave of energy E < $V_0$ (Griffiths, ch. 2, the finite square barrier) is


$$
T = [1 + V_0^2 \sinh^2(\kappa a) / (4E(V_0 - E))]^{-1}, \kappa = \sqrt{2m(V_0 - E)} / \hbar.
$$


At $E = 1$ eV, $\kappa a = 1.45$ and $T = 0.18002$. A packet is a superposition of plane waves, each with its own T. At late times the transmitted part is the superposition of the incident components, each multiplied by its own transmission amplitude, so its norm is the average of T over the packet's momentum distribution, weighted by $|\phi(k)|^2 \propto \exp(-2\sigma_0^2(k - k_0)^2)$ (a Gaussian of width $\sigma_k = 1 / 2\sigma_0 = 0.5$ nm⁻¹). The packet's T is therefore not T(E) at its mean energy: the energy spread of the packet, 0.195 eV at $\sigma_0 = 1$ nm, shifts the average. The average is a sum over $k_0 \pm 6 \sigma_k$, 600 trapezoid intervals against 1200, and the sum's error is an estimate (A0.40): the difference of the two sums, $1.2 \times 10^{-13}$ (the trapezoid rule's error on a Gaussian falls faster than any power of the step), plus the weight cut off beyond $\pm6 \sigma_k$, erfc(6/$\sqrt{2}$) = 2.0 × 10⁻⁹, a bound since $0 \le T \le 1$. The packet-averaged value is $\bar{T} = 0.18217$.

The grid has the barrier's edges midway between nodes, at $x = \pm a/2$, so the nodes sit at odd multiples of dx/2 from each edge (the first node is at $x_0 = -L - \mathrm{dx}/2$, with $L = 30$ nm). The run is at $\mathrm{dx} = 0.1$ nm, $\mathrm{dt} = t_s/500$ (602 points, 1320 steps) and at $\mathrm{dx} = 0.05$ nm, $\mathrm{dt} = t_s/1000$ (1202 points, 2640 steps). The transmitted norm is the norm to the right of the barrier, x > a/2, after the packet has passed. Its values are 0.195837 (coarse) and 0.185761 (fine); Richardson's extrapolation gives 0.182403, with the declared run error |fine − coarse$|/3 = 3.4 \times 10^{-3}$, an estimate of the fine run's error (A0.40); no range is proven for it. The closed form's sum error is added: the declared error is $3.4 \times 10^{-3}$, and the extrapolated run agrees with $\bar{T} = 0.182170$ within $2.3 \times 10^{-4}$. The test is `tests/test_tier14a_tunnelling.py`.

The convergence check, at a third resolution $\mathrm{dx} = 0.025$ nm and $\mathrm{dt} = t_s/2000$ (not in the test, run once for this note), gives 0.183079. The ratio of the coarse-to-middle difference to the middle-to-fine difference is 3.76, against 4 for a second-order error, so the leading error is second order to within 6 per cent at these spacings. The Richardson extrapolation of the middle and fine runs, 0.182184, lies $1.4 \times 10^{-5}$ from T̄: the declared error of the pair (fine run at 0.05 nm) is conservative, as the closed form shows.

The norm to the left of the barrier is 0.814 and the norm inside the barrier is $3 \times 10^{-9}$, so the three parts sum to the norm to $10^{-12}$.

### The electron double slit

Tonomura et al. (Am. J. Phys. 57, 117 (1989), "Demonstration of single-electron buildup of an interference pattern", doi:10.1119/1.16104) sent electrons one at a time through a biprism and built up the fringes. Crossref confirms the record (title, journal, volume, first page); the full text was not read, so the paper's geometry is not known here. The energy, 50 kV, is the brief's figure and is not read from the paper.

The de Broglie wavelength of an electron at $E = 50$ keV (kinetic energy) is computed both ways, with CODATA 2018's electron mass and the exact speed of light:

- non-relativistic, $h / \sqrt{2\mathrm{mE}}$: $\lambda = 5.4847$ pm;
- relativistic, $h / \sqrt{2\mathrm{mE}(1 + E / 2\mathrm{mc}^2)}$: $\lambda = 5.3553$ pm.

The relativistic momentum shortens the wavelength by 2.36 per cent, a difference of 0.129 pm. That is below the bound E / (4mc²) = 2.45 per cent (A14a.5), and at 50 kV it is large enough to matter at a fringe spacing of a micrometre, so the run uses the relativistic value.

The pattern is Tier 11d's two-slit intensity at that wavelength (A11.69),

$$
I(x) = \cos^2(\pi d \sin \theta / \lambda),
$$

$$
\sin \theta = x / \sqrt{x^2 + L^2}.
$$

Its fringe spacing is $\lambda L / d$ (small angles). The geometry is illustrative and unverified: $d = 5$ µm and $L = 1$ m, which give a fringe spacing of 1.071 µm. These are not the paper's figures, and no comparison with them is made.

The build-up follows the plan's A8: each arrival is drawn by rejection from the pattern, a uniform proposal on a window of $\pm3$ fringe spacings kept with probability I(x), from `random.Random(1989)`, the seed recorded. The arrivals are binned into 40 bins; the expected count of a bin is the pattern's probability over the bin times the number of electrons. For 20000 electrons the chi-squared is 43.8 on 39 degrees of freedom, (χ² − dof)/√(2 dof) = 0.54 standard deviations. The snapshots after 1, 10, 100, 1000 and 10000 electrons show the build-up. The test is `tests/test_tier14a_double_slit.py`.

## Complex discs (M1)

A complex amplitude is a disc: the set {x : |x − c| ≤ r} of the complex plane, with the centre c = re + i im as two binary64 numbers, the radius r a binary64 number rounded up, and the dimension of the amplitude as a `Quantity` has it. The disc holds the exact value. The type is `ComplexDisc` in `engine/tier14a_waves_of_matter/complex_disc.py`, and the reason for it is the one in the first section of `mathematics_advanced.md`: Python's `complex` is a pair of binary64 numbers with no range and no unit, so the norm of a packet after a thousand Crank-Nicolson steps had no proven range (audit 14a, D1).

The arithmetic is circular arithmetic (Gargantini and Henrici, 1972): an operation takes two discs and returns the disc whose centre is the rounded value of the operation on the centres, and whose radius is the formula's bound on the distance from that centre to every exact result. Every end of every range is rounded outward by the Quantity arithmetic of Tier 0, which is proved in `engine/tier0_kinematics_scalar/quantity.py` (A0.8), so the proofs below give the enclosures and rest on the range rules.

Sum and difference. For x in z = (c₁, r₁) and y in w = (c₂, r₂), |x ± y − (c₁ ± c₂)| ≤ r₁ + r₂. The centre s = fl(c₁ ± c₂) has a rounding error of at most e = e_re + e_im, where e_re and e_im are the half-widths of the real and imaginary sums' ranges. So |x ± y − s| ≤ r₁ + r₂ + e, and `add` and `subtract` return that radius, rounded up.

Product. Write x = c₁ + d₁ and y = c₂ + d₂ with |d₁| ≤ r₁ and |d₂| ≤ r₂. Then

    x y − c₁ c₂ = c₁ d₂ + c₂ d₁ + d₁ d₂,   |x y − c₁ c₂| ≤ |c₁| r₂ + |c₂| r₁ + r₁ r₂.

The exact product c₁ c₂ has real part ac − bd and imaginary part ad + bc, which are sums of two products each; the Quantity ranges of those parts hold them exactly, and the rounded centre s = (re, im) lies within re_radius + im_radius of c₁ c₂. The radius of `multiply` is therefore |c₁| r₂ + |c₂| r₁ + r₁ r₂ + re_radius + im_radius, where |c| is the upper end of the range of the modulus. Dimensions multiply, and the check of Quantity refuses a sum of unlike dimensions (the test `test_discs_of_different_dimensions_are_not_added_and_products_take_the_product_dimension`).

Conjugate and negation are exact: they change the sign of a binary64 part, and the radius is kept.

Squared modulus. For |x − c| ≤ r, the triangle inequality gives |c| − r ≤ |x| ≤ |c| + r, and the lower end is raised to zero, since a modulus is not negative. `squared_modulus` returns the square of that range, a `Quantity` of the disc's dimension squared. The norm dx Σ |ψⱼ|² (`norm_squared`) is the sum of these ranges times dx, so it holds the exact value of the stored binary64 amplitudes.

Checks, each with its known answer (printed by the tests and by the script in the scratchpad of the session):

- (1 + 2i)(3 − i) = 5 + 5i exactly; the product of the exact discs has centre 5 + 5i and radius 0.
- The discs |x − 1| ≤ 1 and |y − i| ≤ 1 have products within the formula's radius 1·1 + 1·1 + 1·1 = 3 of their centre i: the printed radius is 3.0.
- The discs with centres 1 + i and 1 − i, both of radius ½: the centre of the product is 2, and the formula's radius is |1 + i|·½ + |1 − i|·½ + ¼ = √2 + ¼ = 1.6642135623730951. The printed radius is 1.6642135623730954, which is that value rounded up by 3 × 10⁻¹⁶, as the outward rounding of the range arithmetic allows.
- The norm of the 301-point packet ψⱼ = exp(−x²/2)(cos kx + i sin kx), dx = 0.1, k = 0.7, is √π = 1.7724538509055160 up to the sum's truncation, which is exponentially small for a Gaussian. Its range is [1.77245385090551, 1.77245385090556], width 5.4 × 10⁻¹⁴ (relative 3.1 × 10⁻¹⁴), and it holds the exact sum of the stored squares, 1.7724538509055161, and the 60-digit decimal value. The width comes from about ten rounded operations on each of 301 terms.
- 200 random pairs of discs, each with three exact points inside, have their exact products and sums inside the enclosures, checked by rational arithmetic (`Fraction`), so no tolerance enters.

What the enclosure does not cover. The disc holds the value of the operation on the binary64 amplitudes it is given. The Crank-Nicolson solve's own error, the discrete evolution's error against the exact Schrödinger evolution, and the truncation error of the grid stay as the declared estimates of the section above, until the solve is switched to discs (the sprint of the audit's section 6, Sprint 5, which is later in Phase A).

Quotient. For w = (c, r) with R = |c|² − r² > 0, the reciprocal disc has centre c̄/R and radius r/R. The proof: let y = c + d with |d| ≤ r. The inequality |1/y − c̄/R| ≤ r/R is, after multiplying by R²|y|², the inequality |R − c̄y|² ≤ r²|y|². Since R − c̄y = −(r² + c̄d), the difference of the two sides is

    r²|y|² − |R − c̄y|² = R (r² − |d|²) ≥ 0,

which is the identity r²|c|² − r⁴ + |d|²(r² − |c|²) with the two sides expanded. So every 1/y lies in the disc. The quotient x / y = x · (1 / y) is then `multiply(z, reciprocal(w))`, whose enclosure is multiply's.

The divisor is refused where it holds 0 or touches it: the check reads the range of R with `decide`, and `enforce("A14a.7", …, ZeroDivisionError, lift=HELD)` raises when R is not surely positive. A range of R that straddles 0 is undecided and raises `IndeterminateError` (A0.11), since the ranges cannot say whether the divisor excludes 0. A14a.7 is registered in `assumptions.py`, and its two tests are in `tests/test_tier14a_complex_disc.py`.

Modulus. `modulus(z)` is the range of §"Squared modulus" above: [max(0, |c| − r), |c| + r].

Exponential. For z = (c, r) with c = re + i im, exp(c) = e^re (cos im + i sin im). The real part uses Tier 12's exponential of a range (A12.61), and cos and sin use Tier 1's series (A1.8), after the whole-turn reduction of the imaginary part (A1.9). The radius is |exp(c)| (e^r − 1): for |d| ≤ r, exp(c + d) − exp(c) = exp(c)(exp(d) − 1), and |exp(d) − 1| = |Σ_{k≥1} dᵏ/k!| ≤ Σ_{k≥1} |d|ᵏ/k! = e^|d| − 1 ≤ e^r − 1. Here |exp(c)| = e^re, and the centre's parts add their half-widths. The exponential refuses a dimensioned exponent (`DimensionError`).

Phase factor. `expi(θ)` for a range θ: |e^(ix) − e^(iy)| ≤ |x − y| (a chord is no longer than its arc), so the disc has centre e^(iθ₀) at the nominal θ₀, its radius θ's radius plus the centre's half-widths.

Choice of the elementary functions. The complex exponential takes Tier 12's exp and Tier 1's sin and cos, both proven ranges and both earlier than 14a, so that no sixth copy is made. The audit of the elementary functions (`docs/rigor/elementary_functions_audit.md`) lists five exponentials on `main`; this slice uses one of them, and a later sweep may unify the copies.

Checks with known answers (the script run in the session and the tests):

- 1/(1 + 2i) = 0.2 − 0.4i: the disc's centre is that value and its radius 8.3 × 10⁻¹⁷.
- e (the 40-term series in Fraction is within 10⁻⁴⁸ of e) lies in exp(1)'s disc, centre 2.7182818284590446, radius 4.9 × 10⁻¹⁵.
- exp(i p) for p the binary64 π, which is π − 1.2 × 10⁻¹⁶: the disc of radius 9.1 × 10⁻¹⁵ holds −1 + i·1.2 × 10⁻¹⁶, the value from π's error, checked against Machin's π in Fraction.
- exp(1 + 0.5i) with radius 0.25: the radius is e(e^0.25 − 1) = 0.7720611290028115 by the formula (the test compares to the float reading at a relative 10⁻¹⁴).
- expi(0.5 ± 10⁻⁹) holds (cos x, sin x) for each end of the range, checked in Fraction; its radius is 10⁻⁹ plus 10⁻¹⁶-order rounding.
- The packet's norm after 1000 Crank–Nicolson steps on 201 points, read as discs, holds the exact sum of the stored squares, times dx, in Fraction. The solve's drift from the exact unitary evolution is not proven here: it is the declared estimate of `errors.norm_budget`, 1000 steps times (2n + 96) u, and the test checks the nominal norm against that estimate only.

What this slice does not do. The solve, the grid and the readings of `observables.py` still take Python's `complex`; `norm_range` is the disc reading beside `norm_squared`, and the switch of the readings and of the solve's residual to discs is the audit's Sprint 5 and 6, which needs the disc vector of M2. The amplitudes of a 1D state have dimension m^(−1/2), a half power that `Dimension` cannot hold, so `norm_range` is dimensionless and the norm of a state in metres is the product with dx taken by the caller (the audit's Sprint 3 raises this).

### Re-openings

1. Complex discs (M1, 2026-10-19, `docs/plans/phase_a_rest.md`, row M1). Adds `ComplexDisc`, `add`, `subtract`, `negate`, `multiply`, `conjugate`, `squared_modulus`, `norm_squared`, `norm_range`, `modulus`, `reciprocal`, `divide`, `exponential` and `expi`, and registers A14a.7. No existing function changed: the solver, the grid and the readings of `observables.py` still take Python's `complex`. Their switch to discs is the audit's Sprints 5 and 6, which need the disc vector of M2.
2. Complex vectors (M2, sprint three, 2026-10-19). Adds `ComplexVector`, `add_vectors`, `scale_vector`, `inner` and `norm_range`, and registers A14a.8 (states of one space are added). No existing function changed.
3. Operators (M2, sprint four, 2026-10-19). Adds `Operator`, `apply`, `product`, `add_operators`, `subtract_operators`, `commutator`, `adjoint`, `tensor`, `is_hermitian`, `expectation` and `negated`, and registers A14a.9 (an operator acts on states of its own size). No existing function changed.
4. The solve with a proven error (audit 14a Sprint 5, 2026-10-19). Adds `solve_shifted` and `crank_nicolson_step_with_bound` in `schrodinger.py`, and adds `solve_shifted` and two of its tests to the enforcers and tests of A14a.2. No existing function changed.
5. The carried radius and the norm's range (audit 14a Sprint 6, 2026-10-19). Adds `evolve_bounded` in `schrodinger.py` and `norm_range` in `observables.py`. The float readings of `observables.py` are unchanged, as `simulation/wave_runs.py` reads them; the switch of the simulation to the ranges is the next lane's work.
6. The spectrum and the evolution of a Hermitian operator (M2, sprint five, build/phase-a-m2b, 2026-10-19). Adds `eigenvalue_enclosures` and `evolution` in `spectrum.py`, the inertia count `_negative_pivots` in exact rationals, and registers A14a.10 (a spectrum is taken for a Hermitian operator) and A14a.11 (the exponent is dimensionless). No existing function changed.
7. The Fourier transform (M3, build/phase-a-m3, 2026-10-19). Adds `twiddle`, `fft`, `dft_direct`, `fft_float` and `fft_error_bound` in `fft.py`, and registers A14a.12 (a transform's length is a power of two). No existing function changed in this item; item 8 re-opens the readings.
8. The readings as ranges (M3, sprint six, build/phase-a-m3, 2026-10-19). Re-opens `observables.py`: `norm_range`, `norm_squared`, `mean_position`, `spread` and `overlap` each take the carried l2 radius r of `evolve_bounded` and return a range (a disc for the overlap) over the set of states within r of the stored one; `weight_over` (the probability over a set of points) and `phase_range` (the argument of a disc that excludes 0, the centre's angle a labelled estimate of two units in the last place) are added. The mean and the spread take each component within r of the stored one, a box that holds the l2 ball. `nonnegative_root` in `complex_disc.py` raises a rounding dip below zero of a sum of squares to zero before the root, and the modulus, the solve's residual, the norm and the spread use it. `evolve`'s budget guard runs on its own float sum (`_float_norm_squared`), since the readings are ranges. `simulation/wave_runs.py` reads the ranges and adds their half-widths to each row's declared error.

## Complex vectors (M2)

A state of the grid is a tuple of complex discs, `ComplexVector`, in `engine/tier14a_waves_of_matter/complex_vector.py`: the set of states x with x_j in u_j for every component j. A component's disc holds its own enclosure, so the set of states is a box in the discs, and every operation returns the disc or vector that holds its exact value on every state of the box. The vector is never compared with ==, as a disc is not.

Sum and scaling. The sum of two states has as components the disc sums of their components (`add_vectors`), and a scaled state the disc products of the factor and each component (`scale_vector`); the proofs are those of `add` and `multiply`, component by component.

Inner product. ⟨u, v⟩ = dx Σ conj(u_j) v_j is the disc sum of `multiply(conjugate(u_j), v_j)` times dx. Each term holds conj(x_j) y_j for x in u and y in v; their sum holds the sum; the product with dx (a disc of radius 0) holds dx times it. The radius is the sum of the rounding of 64 products in the test, below 10⁻¹³ there (a few u of the terms' size, times the count).

Norm. ‖u‖ = sqrt(dx Σ |u_j|²) is `sqrt` of the Quantity range that `norm_squared` gives for the discs. Each |x_j|² range starts at zero or above (the modulus range is clamped at zero, as in `squared_modulus`), so the square root is taken of nonnegative ends, and Quantity's sqrt holds the root of every value in the range (A0.8). The norm of every state in the box lies in the returned range.

Dimension. The 1D state has dimension m^(−1/2), which `Dimension` cannot hold (it takes integer powers), so the grid's states are dimensionless in this code, and the caller carries the factor. The audit's Sprint 3 raised this; it stays open until `Dimension` has a half power or the state is written with its dx factor separated.

Checks: the inner product of two 64-component states, with components of order 1 and dx = 1/4, holds the exact Fraction sum, radius 10⁻¹⁴-order; the norm range of 40 components with radius 10⁻⁷ holds every state's norm sampled in the box; multiplying (1, 2i) by i gives (i, −2) exactly, and the component of radius ½ keeps its radius; a vector of length 1 added to one of length 2 is refused under A14a.8, and a vector of metres added to one of seconds is refused as a dimension error.

## Operators (M2)

An operator is a square matrix of discs, `Operator`, in `engine/tier14a_waves_of_matter/operators.py`: the set of matrices whose entry (i, j) lies in the disc a_ij. Every operation returns a matrix or disc holding its exact value on every matrix of the set, by the proofs of `complex_disc.py` applied entry by entry.

Action. (A u)_i = Σ_j a_ij u_j: each product is `multiply(a_ij, u_j)`, each sum `add`, and the proofs of those two give the enclosure (`apply`, A14a.9 refusing a state of another size).

Products, sums and commutator. (A B)_ij = Σ_k a_ik b_kj by the same two functions (`product`); [A, B] = AB − BA as the entrywise difference of the two enclosures (`commutator`, proof: the difference of enclosures of the two products encloses the difference of the products).

Adjoint and tensor product. (A†)_ij = conj(a_ji) (`adjoint`, exact). (A ⊗ B)_((i,k),(j,l)) = a_ij b_kl (`tensor`, each entry one `multiply`).

The Hermitian test. `is_hermitian` answers True only where every entry is exact (radius 0) and a_ij = conj(a_ji) for the stored numbers. It is a predicate and raises nothing.

Expectation. ⟨u, A u⟩ is `inner(u, apply(A, u))`. For a Hermitian A and exact stored states, the exact value is real, so the imaginary part of the disc contains 0: the test checks |Im centre| ≤ radius.

Checks, with known answers: σ_x σ_y − σ_y σ_x = 2i σ_z holds entry by entry with radius 0 (the Pauli matrices as discs of exact numbers, as tests test_the_pauli_matrices… states); σ² = 1 exactly; the tensor product σ_x ⊗ σ_z has the Kronecker entries; ⟨↑, σ_z ↑⟩ = 1 exactly. Random 3 × 3 and 4 × 4 products and actions of discs of radius up to 0.2 hold the exact products of sampled points, in Fraction.

What this slice leaves out. The spectrum of a Hermitian matrix with the Weyl and Bauer–Fike bounds, and exp(−iHt/ħ) with its proven bound (the rest of M2, item 2 of `mathematics_advanced.md`); the Pauli matrices of 14c, which remain tuples of tuples until 14c's own re-opening; and the groups and gauge links (M2.4, M2.6), which 16c and 17c build.

## The solve with a proven error (audit 14a, Sprint 5)

`solve_shifted(lower, diag, upper, rhs)` in `engine/tier14a_waves_of_matter/schrodinger.py` solves (I + iH) x = b for a real symmetric H, with the Thomas sweep in binary64, and returns the floats with a bound on their l2 error. The residual b − A x̂ is formed in discs, so the bound holds for every b the right side's discs enclose.

Proof. Take A with its stored band numbers as exact. For H real and symmetric and any y, ⟨y, Hy⟩ is real, so Re⟨y, Ay⟩ = |y|², and by Cauchy–Schwarz |Ay| |y| ≥ |y|², so ‖A⁻¹‖₂ ≤ 1. Then x − x̂ = A⁻¹(b − Ax̂), so ‖x − x̂‖₂ ≤ ‖b − Ax̂‖₂. The residual's discs enclose b − Ax̂ for every b in the right side, and their moduli (`modulus`, the triangle inequality) give |r_i| ≤ the upper end of the modulus range, whose squares' sum (Quantity's sum and sqrt, A0.8) bounds ‖r‖₂. The Thomas sweep's own rounding is not added: it is part of x̂, and the residual sees it. The precondition, checked on the bands, is A = I + iH: a unit real diagonal, imaginary off-diagonals equal across each pair (A14a.2, enforced with `lift=PRECONDITION`). A matrix outside that form is refused, since the sign of Re⟨y, Ay⟩ is what the bound uses.

Crank–Nicolson with its bound. `crank_nicolson_step_with_bound` forms (I − iτH)ψ in discs, solves by `solve_shifted`, and returns the floats with the step's bound.

Propagation over steps. The error of the computed state is not carried per component: a per-component disc would multiply each step's row sums and grow without bound. Write x̂_{k+1} = A⁻¹B x̂_k + A⁻¹ρ_k, with B = I − iτH and ρ_k the residual. The Cayley factor A⁻¹B is unitary for H real and symmetric (section 4.1 of the audit), so ‖A⁻¹B e‖₂ = ‖e‖₂. Hence the error after k steps is at most the sum of the k step bounds, an ℓ² radius carried on the float state. The next slice carries it through `evolve`.

Checks, with the exact rational step solved in Fraction on the same stored band numbers (`test_tier14a_solve.py`):

- 99 points, τE_max = 25: the bound is 3.3 × 10⁻¹⁴ and the measured ℓ² error 9.2 × 10⁻¹⁶ (the bound is 36 times the error).
- 509 points, τE_max = 25: the bound is 3.2 × 10⁻¹⁴ and the error 1.3 × 10⁻¹⁵ (24 times).
- 99 points, τE_max = 0.4: the bound is 2.9 × 10⁻¹⁵ and the error 4.7 × 10⁻¹⁶ (6 times).

The bound is the residual's, a sound figure and a loose one: it is the l2 norm of a residual of a few u per entry. It is a sound figure and is not the solve's true error.

What this slice does not prove. The bands themselves are rounded floats, so the true H differs from the H̃ in the bound by the rounding of the bands; the audit's ‖E‖₂ of section 4.2 is that difference, and it stays a labelled estimate (the packet's drift in the presets, below the budget).

`crank_nicolson_step` (the float step) and `thomas_solve` stay as they were, since the existing tests use them; `crank_nicolson_step_with_bound` is the step with the bound.

## The carried radius and the norm's range (audit 14a, Sprint 6)

`evolve_bounded` in `schrodinger.py` yields (k, ψ_k, r_k): the float state and an ℓ² radius that bounds its distance from the exact discrete evolution. r_0 = 0 and r_{k+1} = r_k + bound_k, the bound of the step (`crank_nicolson_step_with_bound`), rounded up by Quantity.

Proof, by induction. The exact discrete evolution is x_{k+1} = A⁻¹B x_k, with A = I + iτH̃ and B = I − iτH̃ for the stored real symmetric H̃. The computed state satisfies A x̂_{k+1} = B x̂_k + ρ_k, where ρ_k is the residual of the step, so x̂_{k+1} = A⁻¹B x̂_k + A⁻¹ρ_k, and e_{k+1} = A⁻¹B e_k + A⁻¹ρ_k with e_k = x̂_k − x_k. The Cayley factor A⁻¹B is unitary (its eigenvalues are (1 − iy)/(1 + iy) with real y), so ‖A⁻¹B e_k‖₂ = ‖e_k‖₂; and ‖A⁻¹ρ_k‖₂ ≤ ‖ρ_k‖₂ ≤ bound_k by section "The solve with a proven error". So ‖e_{k+1}‖₂ ≤ ‖e_k‖₂ + bound_k, and the radius is an upper bound for every k.

The radius is an ℓ² bound on the float state. The per-component discs would not do: a disc per component multiplies by the row sums of B at each step, and they grow without a bound that the unitary step does not have. The state's radius is therefore carried beside it, as the audit's ComplexVector design has it (floats and one ℓ² radius).

Norm. `observables.norm_range(grid, ψ, r)` is the range of the norm: the square root of dx Σ |ψ_j|² of the stored numbers (`complex_vector.norm_range`, each term a disc), widened by √dx · r, since the dx-weighted norm is √dx times the ℓ² norm and the reverse triangle inequality bounds the norm's change by the distance. The exact discrete evolution keeps the norm exactly, so the exact norm of every exact state is the initial norm; the range holds it.

Checks.

- Nine points, four steps, τE_max = 0.5: after each step the squared ℓ² error against the exact rational evolution, in Fraction, is below r_k² (`test_the_carried_radius_encloses_each_steps_error_against_the_exact_discrete_evolution`).
- The packet of 201 points after 1000 steps (the presets' grid and dt): the carried radius is 1.07 × 10⁻⁷ (ℓ²), at 1 step 6.0 × 10⁻¹¹, at 10 steps 9.8 × 10⁻¹⁰, at 100 steps 1.0 × 10⁻⁸. The norm's range is [0.999999999998683, 1.000000000001310], width 2.6 × 10⁻¹², and it holds the exact initial norm squared, 1, in Fraction. The nominal float norm, 0.999999999999992, lies inside it.

The test of 1000 steps takes about 100 seconds, since each step forms its residual in discs.

What this slice left to the next. The observables switch was partial here: `norm_range` was the disc reading with its radius, and `norm_squared`, `mean_position`, `spread` and `overlap` kept their float forms. The switch is made in item 8 of the change list (M3, sprint six). The band rounding (the audit's ‖E‖₂ of section 4.2) also stays the labelled estimate.

## Spectrum and evolution (M2, sprint five)

`eigenvalue_enclosures(a)` in `engine/tier14a_waves_of_matter/spectrum.py` returns the eigenvalues of a Hermitian operator in ascending order, each as a `Quantity` range; `evolution(a, time, scale)` returns exp(−i time a / scale) as an operator of discs, with its error in the 2-norm as a range.

Weyl's theorem for the entries' radii. For Hermitian A with centre C, A − C has entries of modulus at most their radii, so ‖A − C‖₂ ≤ ‖A − C‖_F ≤ (Σ r_ij²)^½. Weyl's inequality (Weyl 1912; by Courant–Fischer, |λ_k(A) − λ_k(C)| ≤ ‖A − C‖₂) gives each eigenvalue of the set within that bound of the centre's. The enclosure is widened by it, rounded up by Quantity (A0.8). This is the Bauer–Fike bound for a Hermitian matrix, where the condition number of the eigenvector matrix is 1.

Eigenvalues of the centre: inertia by exact rational arithmetic. Sylvester's law of inertia (Sylvester 1852): for Hermitian C and a real shift x with C − xI nonsingular, the LDL^† factorisation C − xI = L D L^† has as many negative pivots (the diagonal of D) as C has eigenvalues below x. The count N(x) is therefore an integer. Every entry of C and every shift is a binary64 number, which is an exact rational (`fractions.Fraction`), and the elimination is exact, so each pivot's sign is exact and no rounding enters the count. The Schur complement of a Hermitian matrix is Hermitian, so each pivot is real, and the imaginary parts are zero exactly.

Bisection. For the k-th eigenvalue (ascending) the bisection keeps lo and hi with N(lo) ≤ k − 1 and N(hi) ≥ k. N(hi) ≥ k says at least k eigenvalues lie below hi, and N(lo) ≤ k − 1 says fewer than k lie below lo, so λ_k(C) ∈ [lo, hi). The starting ends are the Gershgorin bounds (the row sums of the moduli of the off-diagonal entries, as Quantity ranges, padded by 2⁻⁴⁰ of the scale), so N(low) = 0 and N(high) = n. The loop stops when hi − lo is at most 2⁻⁵⁰ of the scale. A shift whose pivot is exactly zero is replaced by another point of the bracket (ZeroPivot): the zero pivots are finitely many shifts, so the first alternative decides the count. The Pauli matrix σ_x has a zero leading pivot at the shift 0, which is not an eigenvalue, and it is decided at 0.381966 of the bracket instead.

Why not discs in the count. The first version ran the elimination in disc arithmetic. Each small pivot, near an eigenvalue, multiplies the radii of the next by its reciprocal, so the disc of the pivot of the 7th row of an 8 × 8 Toeplitz matrix straddled 0 at the shift 0.1206 (distance 10⁻⁴ from the eigenvalue), and the count was refused as undecided. Exact rationals decide the same sign with no growth in the radii, and cost O(n) on a tridiagonal matrix (the zero entries are skipped), so the count is exact where the disc arithmetic was not.

Checks, with known answers (`tests/test_tier14a_spectrum.py`, and the session's script):

- σ_x and σ_z: the enclosures of −1 and +1 are [−1.0000000000000002, −0.9999999999999996] and [0.9999999999999998, 1.0000000000000004], 8 × 10⁻¹⁶ wide each.
- The identity of order 3: its three eigenvalues, all 1, are each enclosed in [0.9999999999999998, 1.0000000000000004]. A repeated eigenvalue has one enclosure per index k, each holding the value.
- [[½, 0.3 − 0.4i], [0.3 + 0.4i, −½]]: the eigenvalues ±1/√2 are enclosed in [−0.7071067811865479, −0.7071067811865475] and [0.7071067811865475, 0.7071067811865479].
- The tridiagonal Toeplitz matrix with 2 on the diagonal and −1 beside it, of order 8: the k-th eigenvalue 2 − 2 cos(kπ/9) is enclosed in an interval of width below 10⁻¹⁵ for every k. Its 50-digit value is 0.12061475842818323189 for k = 1, inside [0.1206147584281832, 0.12061475842818328].
- The same Toeplitz matrix of order 99 takes 92 seconds; of order 40, 6 seconds; of order 16, 0.4 seconds. The cost comes from the growth in size of the rationals.
- An entry with radius 10⁻³ (a_11 = ½ ± 10⁻³) moves each enclosure end by 10⁻³ (the Weyl bound, the Frobenius norm of the radii).

Exponential. For c = −i time a / scale, `evolution` takes c as a disc matrix. Let b ≥ ‖c‖₂, the Frobenius bound of the moduli (triangle inequality and ‖M‖₂ ≤ ‖M‖_F). Choose s with b / 2^s ≤ ½ and set d = c / 2^s, the scaling by a power of two being exact. The Taylor sum of d to order K, T_K(d), has remainder

    ‖exp(d) − T_K(d)‖₂ ≤ Σ_{j>K} (b/2^s)^j / j! ≤ ((b/2^s)^{K+1} / (K+1)!) / (1 − (b/2^s)/(K+2)),

since (K+1+j)! ≥ (K+1)! (K+2)^j. K is the least order with this bound at most 2⁻⁶⁰ (Higham 2008, §10.3). Each entry of the remainder is at most its 2-norm, so the entries of T_K(d) with radius raised by that bound enclose exp(d) entrywise. The matrix products are the disc products of `operators.product`, and each entry of a product of matrices from the sets is a sum of products of their entries, which the disc sums hold; so squaring s times gives entries enclosing exp(2^s d) = exp(c). The entrywise enclosure gives ‖U − exp(c)‖₂ ≤ ‖U − exp(c)‖_F ≤ (Σ r_ij²)^½, which `evolution` returns, rounded up (A0.8). No unitarity is used, so the bound holds for every Hermitian matrix that a encloses.

The dimension. The exponent is refused unless a's dimension times time's over scale's is dimensionless (A14a.11, `DimensionError`): a in joules with time in seconds over ħ is dimensionless, a time alone is not.

Checks. exp(−i(π/2)σ_z/2) = diag(e^{−iπ/4}, e^{iπ/4}): the entries are enclosed with radius 3.9 × 10⁻¹⁵ (centre 0.7071067811865479 − 0.7071067811865477i, the closed form to 4 × 10⁻¹⁶), and the declared error is 5.5 × 10⁻¹⁵, a factor 10 over the measured error.

What this slice leaves out. The spectrum of a non-Hermitian operator (the Bauer–Fike bound with a condition number of the eigenvector matrix), which waits for a tier that needs it; eigenvectors with their enclosures (the residual of an approximate eigenvector, Rump's method, is the next step if a tier needs them); the spectrum of a dense matrix of order above about 40 at the present cost; and the disc arithmetic of the count, which exact rationals replace.

## The Fourier transform (M3)

`fft` in `engine/tier14a_waves_of_matter/fft.py` is one radix-2 transform (decimation in time) of n = 2^t discs, y_k = Σ_j w^(jk) x_j with w = exp(−2πi/n); `dft_direct` is the sum of n² products for comparison; `fft_float` is the same butterflies in binary64 numbers, whose error `fft_error_bound` bounds. The length is refused unless it is a power of two (A14a.12).

Proof of the enclosure. The twiddle w_k = exp(−2πik/m) is `expi` of the range PI·(−2k/m), so its disc holds the exact twiddle (A1.8, the proof of expi in complex_disc). Induction over the stages: after the bit-reversal, which moves discs and their enclosures together, each block of size m holds, in every disc, the exact transform of its exact inputs. A butterfly takes the exact pair (u, v) and forms t = w_k v (multiply holds w_k v for every exact v), then u + t and u − t (add and subtract hold the exact sums). After log₂ n stages every disc holds the exact transform. `dft_direct` is the same argument with one product and one sum per term.

The radii are circular arithmetic's (Gargantini and Henrici 1972): exact inputs carry only the radii the twiddles' enclosures give, about 10⁻¹⁴ to 10⁻¹⁶, which is the cost of an enclosure; a float transform has its rounding instead.

Checks, with known answers (printed by the session's script; tests in `tests/test_tier14a_fft.py`):

- The impulse (1, 0, …, 0) of length 8 transforms to 1 at every k, each disc of radius 0.
- The constant 1 of length 8 transforms to 8 at k = 0 (radius 0) and to 0 at k = 1..7, with radii of 3.2 × 10⁻¹⁴ to 3.8 × 10⁻¹⁴ and centres of 10⁻¹⁶ order, inside those radii.
- The cosine cos(2π·2j/8), j = 0..7, as float inputs: the disc at k = 2 has centre 4 − 9.8 × 10⁻¹⁶ i and radius 8.9 × 10⁻¹⁶. The input floats differ from the exact cosines by their own rounding, so the exact transform of these inputs is not 4 exactly, and the direct sum agrees with the radix-2 transform inside the two radii at every k.

The float FFT against its bound. For random inputs in the square [−1, 1]² of length 64 and 1024, the 2-norm distance of `fft_float` from the disc transform's centre, relative to ‖y‖₂, is 2.6 × 10⁻¹⁶ (n = 64) and 4.3 × 10⁻¹⁶ (n = 1024). The estimate `fft_error_bound` is (GAMMA_TWIDDLE + GAMMA_SUM) u log₂ n ‖y‖₂ with 6.3 u log₂ n, which is 4.2 × 10⁻¹⁵ and 7.0 × 10⁻¹⁵ relative for those lengths: the measured errors lie 16 and 16 times below it.

What the bound is. A labelled estimate: the constants 4.3 and 2 are the first-order modulus errors of a complex product and a complex sum in binary64 (Higham 2002, §3.6, the √5 γ₂ bound of a complex product, rounded), and the O(u²) terms and the stage-to-stage propagation are dropped. The test compares against the disc transform's centre, which is itself a float, so the comparison is float against float. A proof of the float transform's error would carry the standard model through each butterfly; it is not made here.

What this slice leaves out. Replacing 16a's private `dft` in `dirac.py` and the momentum view's transform of 14a (audit 14a, decision 4): those are re-openings of 16a and 14a's runs, made in the sprint that switches the readings (the next sprint). The inverse transform and transforms of length other than a power of two (Bluestein's algorithm) are not built.

## The wave in the Scene (slice 14a.3)

The Scene holds one particle's wave function on a uniform grid (`simulation/wave_function.py`). It is added by its grid,
its mass and a named potential (free, box, step, barrier or harmonic: A14a.15), and started as a Gaussian packet. Its
Crank–Nicolson steps are taken on the scene's clock, whole steps only (A14a.13), each with its l2 radius carried
(`schrodinger.crank_nicolson_step_with_bound`). The readings are the norm with its range and the probability (A14a.1), the
mean place and its spread, and the momentum view through the radix-2 transform (`fft.fft_float`, A14a.14). The momentum view
is a labelled estimate: the float transform's error bound is not yet carried on the reading.

Two presets run in the Scene, each with its explainer read from its run:

- WAVE_PACKET_SPREADS: the packet of 1 nm at rest on a grid of 512 points with spacing 0.1 nm, stepped by t_s / 100 to 2 t_s.
- TUNNELLING_THROUGH_A_BARRIER: a 1 eV packet on a 3 eV barrier of 0.2 nm, stepped by t_s / 500 to 2.64 t_s. Its run is
  saved in `simulation/presets/saved/`, as the project keeps every run over two minutes (decision 6).

### The grid's own equation (A14a.16)

The grid's Laplacian gives a plane wave the energy E(k) = (ħ²/m h²)(1 − cos kh), not ħ²k²/2m. The relative gap is
(kh)²/12 + O((kh)⁴), with the criterion kh: the passage from the discrete to the continuous description is named by this
criterion and its error. At the packet's central wave number, k₀ = √(2mE)/ħ with E = 1 eV, kh = 0.512 at h = 0.1 nm, the
gap from the exact dispersion is 0.021682 and the series (kh)²/12 gives 0.021872: the difference is the next term.

The barrier's transmission for this equation is found exactly by the recursion of its sites (`lattice.lattice_transmission`),
which gives the plane wave T = 0.194896 at k₀, against the continuum's 0.180025. Averaged over the packet's momentum
distribution (the same Gaussian as the continuum's, ±6σ_k, with the tail bound of `wave_runs.packet_transmission`):

| closed form | value |
| --- | --- |
| continuum, packet average | 0.1821697521 |
| lattice, packet average (h = 0.1 nm) | 0.1958371269 |
| lattice, window ±6σ_k, ±9σ_k, ±12σ_k | 0.1958371269 at each (agree to 10 digits) |

The lattice average does not change with the window: its tail bound, erfc(6/√2) = 2.0 × 10⁻⁹, is a conservative bound on
the error.

### The figures from the runs

Tunnelling. The run at t_s / 500 gives T = 0.1958371214, with 1320 steps; at t_s / 200 it gives 0.1958371213. The two runs
differ by 1 × 10⁻¹⁰, so the time error of the run is below 10⁻¹⁰ (Crank–Nicolson's second order in dt). The run's
probabilities to the right and to the left are 0.1958371214 and 0.8041628746, and the probability inside the barrier is
3.98 × 10⁻⁹, so the three sum to one. The run against the lattice closed form differs by −5.5 × 10⁻⁹. That is 0.0136673748
below the continuum's average: the whole gap of the earlier run (0.0137 against 0.1821698) is the grid's own dispersion, and the
time step contributes nothing at this level. The difference of −5.5 × 10⁻⁹ is of the order of the probability left inside the barrier (3.98 × 10⁻⁹). Whether
that leftover is the cause is not yet verified: a longer run, at 3 t_s, would show whether the inside weight falls to zero
and the transmitted share rises with it. The run's norm lies in [0.999999999996138, 1.000000000003542].

Spreading. The width against the lattice's own E(k) at t = 2 t_s:

| dt | run width | lattice width | run − lattice, relative |
| --- | --- | --- | --- |
| t_s / 100 | 2.233793385 × 10⁻⁹ m | 2.233834437 × 10⁻⁹ m | −1.84 × 10⁻⁵ |
| t_s / 200 | 2.233824168 × 10⁻⁹ m | 2.233834437 × 10⁻⁹ m | −4.60 × 10⁻⁶ |

The ratio of the two gaps is 4.0: the run's error is second order in dt. Its Richardson estimate (the t_s / 200 run plus a
third of the difference between the two runs) is 2.233834429 × 10⁻⁹ m, which lies 3.6 × 10⁻⁹ relative from the lattice
width. The run's time error at t_s / 200, estimated as the third of the difference (1.03 × 10⁻¹⁴ m), equals the gap of
the t_s / 200 run to the lattice (−1.03 × 10⁻¹⁴ m): the two agree to one estimated standard uncertainty. The continuum's
closed form lies 1.0 × 10⁻³ relative from the lattice width at 2 t_s, which is the spread's share of the grid's dispersion.

Sizes at the other checkpoints, lattice against the continuum: −2.5 × 10⁻⁴ at 0.5 t_s, −6.2 × 10⁻⁴ at t_s, −8.6 × 10⁻⁴
at 1.5 t_s.

### What 14a.3 leaves out

The sandbox's drawing of the wave (viz/ untouched, the next sprint); the momentum view's error bound from `fft_error_bound`;
a longer tunnelling run to settle the −5.5 × 10⁻⁹ residue; the Scene's saved run for WAVE_PACKET_SPREADS (its run is under the
two-minute limit at t_s / 100, so it is not saved).

## What this slice leaves out

The Scene's wave function and the sandbox views (|ψ|² as a curve, the phase as colour, a "measure position" control); the black body and photoelectric presets; the double slit's Scene preset and sandbox controls (its run is above, at an illustrative geometry); the atom (14b, which makes the trigger test pass); spin and measurement (14c); the Ehrenfest limit and the harmonic well's breathing, which need the mean-value readings beyond this slice's; two and three dimensions. The assumptions registered are A14a.1 to A14a.5 and A14a.7 (the divisor of a quotient); A14a.6 is held for the switch of the solve to discs, and A14a.8 onward for the later slices and for 14b.

## Literature

Adams, A., MIT 8.04 Spring 2013, lectures 1 to 6 (the double slit, de Broglie, the wave function, the Schrödinger equation); Feynman, Leighton and Sands, *The Feynman Lectures on Physics*, vol. III, ch. 1 to 3; Susskind and Friedman, *Quantum Mechanics: The Theoretical Minimum*, lectures 1 to 4; Griffiths, *Introduction to Quantum Mechanics*, 2nd ed., ch. 1 and 2 (the infinite square well, the free particle); Crank and Nicolson, Proc. Camb. Phil. Soc. 43 (1947) 50; Thomas, L. H. (1949), Columbia University tech. rep.; Press et al., *Numerical Recipes*, §2.4; Higham, *Accuracy and Stability of Numerical Algorithms*, 2nd ed., §3 and §9; Richardson, L. F. (1911), Phil. Trans. R. Soc. A 210, 307; Gargantini, I. and Henrici, P. (1972), "Circular arithmetic and the determination of polynomial zeros", Numerische Mathematik 18, 305–320 (the disc arithmetic of the complex-discs section); Higham, *Accuracy and Stability of Numerical Algorithms*, 2nd ed., §2.2 and Theorem 3.1 (the bound on the rounding of a sum of two products, the form the centre's parts take).

Spectrum and evolution (M2, sprint five): Sylvester, J. J. (1852), Phil. Mag. 4, 138 (the law of inertia); Weyl, H. (1912), Math. Ann. 71, 441 (the perturbation of eigenvalues of Hermitian matrices); Bauer, F. L. and Fike, C. T. (1960), Numer. Math. 2, 137; Gershgorin, S. (1931), Izv. Akad. Nauk SSSR 6, 749; Higham, N. J., *Functions of Matrices* (SIAM, 2008), §10.3 (the Taylor series with scaling and squaring); Moler, C. and Van Loan, C. (2003), SIAM Review 45, 3 (nineteen dubious ways to compute the exponential of a matrix).

Fourier transform (M3): Higham, N. J., *Accuracy and Stability of Numerical Algorithms*, 2nd ed. (SIAM, 2002), §3.6 (complex arithmetic) and ch. 24 (the fast Fourier transform); Cooley, J. W. and Tukey, J. W. (1965), Math. Comp. 19, 297.

Correction (2026-10-19). The commit message of 8c376003 cites Griffiths, *Introduction to Quantum Mechanics*, sections 2.1 and 2.2. Those section numbers were never checked against the book's table of contents, so they are withdrawn. The citation is Griffiths, chapter 2 (the time-independent Schrödinger equation), the chapter the code cites (`simulation/wave_runs.py`).

The presets of this tier that the sections above do not link, each a world to run: [A free electron packet spreads as the square root of 1 + (t/t_s)^2](preset:FREE_PACKET_SPREADS); [Davisson and Germer's beams: electrons diffract from a nickel crystal](preset:DAVISSON_GERMER_1927); [An electron in a box: the levels scale as 1 over the box's width squared](preset:ELECTRON_IN_A_BOX); [A baseball's de Broglie wavelength is far below anything a ball can show](preset:BASEBALL_WAVELENGTH); [An electron of the proton's mass: its beam diffracts at 1 degree](preset:PROTON_MASS_ELECTRON).
