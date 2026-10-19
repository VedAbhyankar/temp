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

Every figure the runs give is computed in binary64 floats and Python's `complex`, and is an estimate: its size is the declared error beside it, and no range is proven for it (`simulation/wave_runs.py`, `ESTIMATE`; the complex type of `mathematics_advanced.md` 2.1 replaces it). Davisson and Germer's figures are read from the record `DAVISSON_GERMER_1927`, and Tonomura's voltage from `TONOMURA_1989` (`docs/DATA.md`).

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

## What this slice leaves out

The Scene's wave function and the sandbox views (|ψ|² as a curve, the phase as colour, a "measure position" control); the black body and photoelectric presets; the double slit's Scene preset and sandbox controls (its run is above, at an illustrative geometry); the atom (14b, which makes the trigger test pass); spin and measurement (14c); the Ehrenfest limit and the harmonic well's breathing, which need the mean-value readings beyond this slice's; two and three dimensions. The assumptions registered are A14a.1 to A14a.5; A14a.6 onward belong to the later slices and to 14b.

## Literature

Adams, A., MIT 8.04 Spring 2013, lectures 1 to 6 (the double slit, de Broglie, the wave function, the Schrödinger equation); Feynman, Leighton and Sands, *The Feynman Lectures on Physics*, vol. III, ch. 1 to 3; Susskind and Friedman, *Quantum Mechanics: The Theoretical Minimum*, lectures 1 to 4; Griffiths, *Introduction to Quantum Mechanics*, 2nd ed., ch. 1 and 2 (the infinite square well, the free particle); Crank and Nicolson, Proc. Camb. Phil. Soc. 43 (1947) 50; Thomas, L. H. (1949), Columbia University tech. rep.; Press et al., *Numerical Recipes*, §2.4; Higham, *Accuracy and Stability of Numerical Algorithms*, 2nd ed., §3 and §9; Richardson, L. F. (1911), Phil. Trans. R. Soc. A 210, 307.
