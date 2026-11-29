# Research dossier: Appendix B, Numerical methods, a compendium

Every quotation, date, attribution and number in `docs/book/src/appendix-b-numerical-methods-a-compendium.md`,
with the source it rests on, the place within it, and how the source was read. Retrieved on 2026-10-07. Citation
keys are those of `docs/book/references.json`. "Read" means the text was downloaded and read at the locus given;
"Crossref" means the bibliographic data (authors, title, journal, volume, pages, year) were read in Crossref's
record of the DOI (https://api.crossref.org/works/DOI), the work itself unread; "secondary" means the claim is read
in a later work that reports it. Items unread are listed in `docs/project/sources/TO_READ.md`, section "The book, Appendix B".

## The methods, as the code states them

Every scheme, order, stability limit, declared error and name of a module or function in the appendix was read in
the engine on main at the branch point (origin/main 60cb5b2), in the module docstrings and the code:

| Section | Read in |
|---|---|
| Forward Euler | `physics/kinematics/line_particle.py` `Particle1D.step`; `physics/gravitation/laws.py` `World._advance`, `_proven_truncation`, `_declared`; `physics/oscillation/stepping.py`, `linear.py` `scheme`; `physics/analytical/integrators.py` `forward_euler` |
| Runge–Kutta | `physics/analytical/integrators.py` `rk4`, `ORDERS`; A10.10 in `physics/assumptions/tier10.py` |
| Symplectic Euler, Verlet | as forward Euler; `physics/rotation/turning.py` `Tumbling.step`, `_verlet`; `integrators.stormer_verlet`, `separable_mass` (A10.9); `physics/analytical/bands.py`; `physics/electromagnetism/optics/graded.py` `verlet_ray`; `physics/electromagnetism/induction/magnet_and_ring.py` |
| Implicit midpoint | `integrators.implicit_midpoint`, `NEWTON_LIMIT = 40`; `physics/analytical/krawczyk.py`; `physics/electromagnetism/induction/network.py` `CoupledCircuits.step` |
| Leapfrog | `physics/oscillation/string.py` (A9.8 to A9.10) |
| Exact steps | `physics/electromagnetism/induction/ring.py` `Ring.step` (A11.24); `physics/relativity/special/dynamics.py`, `closed_form.py`; `physics/thermodynamics/meeting.py` `discs_meet`, `gas.py`, `heap.py` |
| Boris | `physics/electromagnetism/charge/lorentz.py`, `charged_world.py` |
| Richardson | the modules above; `physics/analytical/cloud.py`; `simulation/lagrangian_systems.py`; `physics/electromagnetism/induction/flux.py`; `physics/electromagnetism/optics/diffraction.py` `integrated` |
| Proven truncation, sensitivity | `physics/oscillation/linear.py` `LineBound`, `checked_step`; `mathematics/sensitivity.py` `PROGRAMS`; `enclosure.py` |
| Dual numbers | `mathematics/calculus.py`; `mathematics/numbers.py` |
| Series | `mathematics/angles.py`; `mathematics/functions.py`; `mathematics/elementary.py`; `mathematics/trigonometric.py`, `diffraction.fresnel_integrals`; `mathematics/exponential.py`; `mathematics/hyperbolic.py` |
| AGM | `mathematics/elliptic.py`, `pendulum.py`; `mathematics/elliptic_period.py`; `mathematics/elliptic_integrals.py` |
| Quadrature | `flux.py` (64 points), `cloud.py`, `physics/electromagnetism/induction/motional.py`, `diffraction._panels` (8 Gauss–Legendre points) |
| Equations | `physics/electromagnetism/charge/closed_form.py` `pith_ball_angle`; `physics/thermodynamics/van_der_waals.py`, `statistics.critical_value`; `physics/analytical/modes.py`, `linear.py`; `network.check_positive_definite`, `solve`; `physics/collision/declared.py` `_solve`; `physics/constraints/declared.py` `_solve_many` |
| Contact | `physics/collision/solver.py` (`ITERATIONS = 10`), `impulse.py`, `declared.py`; `physics/constraints/constraint.py`, `correction.py` |
| Statistics | `physics/thermodynamics/ising.py`, `statistics.py`, `montecarlo.py`; `physics/analytical/chaos.py` |
| Yee grid, retarded time (added in review; Tier 11c reached main after the branch point) | `physics/electromagnetism/fields_that_move/yee.py`, `dispersion.py`, `refinement.py`, `grid_rounding.py`, `retarded.py`; A11.35 to A11.39, A11.42, A11.43 in its `assumptions.py` |

## The engine's numbers (Figures B.1 to B.3)

All computed by `tools/book_figures/appb.py` as the book is built.

| Claim | How obtained |
|---|---|
| Growth per step at ω h = 1: forward Euler 1.414, Runge–Kutta 0.99391, symplectic Euler, Verlet and implicit midpoint 1; at 2.1: Verlet 1.877, Runge–Kutta 0.682; at 2.9: Runge–Kutta 1.193, Verlet 6.25 | `appb.stability_numbers` |
| Equation (B.3), Runge–Kutta's growth, agrees with 0.99391 at y = 1 | √(1 − 1/72 + 1/576) = 0.993905, worked by hand |
| Boris's turn: growth 1.0 at Ω h = 0.5, 2 and 3.4 | `appb.boris_growth` |
| Misses after one period at 512 steps: forward Euler 0.0393, symplectic Euler and Verlet 3.94 × 10⁻⁵, implicit midpoint 7.89 × 10⁻⁵, Runge–Kutta 1.19 × 10⁻⁹; Runge–Kutta at 4096 steps 2.9 × 10⁻¹³ | `appb.miss` |
| Slopes between 256 and 1024 steps: 1.02, 2.00, 2.00, 4.00, 2.00 | `appb.slope` |
| Sine radii 1.2 × 10⁻¹⁶ at 0.5 rad, 4.2 × 10⁻¹⁶ at 2 rad, 2.1 × 10⁻¹⁵ at 3.14 rad, 4.5 × 10⁻¹³ at 8 rad; 1.4 × 10⁻¹³ at 7.5 rad against 7.8 × 10⁻¹⁶ reduced | `angles.sin`, run during writing; 4.5 × 10⁻¹³ agrees with Chapter 3 |
| Problems B.5 and B.6 (gaps of the AGM, phase errors) | worked by hand during writing |

## History

| Claim | Source | Locus | How read |
|---|---|---|---|
| Euler's method: hold V = dy/dx constant over a small interval, y = b + A(x − a), repeat | `euler1768institutiones` | vol. 1, sect. II, chap. 7, problem 85, §650 | Read: Ian Bruce's English translation, https://www.17centurymaths.com/contents/euler/intcalvol1/part2ch7.pdf, pp. 747–748 of his numbering |
| "yet meanwhile the errors in the individual points are joined together, and even if they are much smaller, on account of the multitude of these they add up" | `euler1768institutiones` | §652, corollary 2 | Read, Bruce's translation; the Latin unread |
| §653: the error arises because V is taken as constant in each interval | `euler1768institutiones` | §653, corollary 3 | Read, as above |
| Title, 1768, St. Petersburg, Imperial Academy of Sciences, E342 | Euler Archive | https://scholarlycommons.pacific.edu/euler-works/342/ | Read |
| The section and chapter numbering, "Volume I, Section II, Chapter 7" | Bruce's contents | https://www.17centurymaths.com/contents/integralcalculusvol1.htm | Read |
| Names Verlet (1967), Störmer (1907, "higher-order variants of it for his computations of the motion of ionised particles in the earth's magnetic field"), Encke, leap-frog; Verlet's finding the scheme in Delambre (1792) and in Newton's *Principia* (1687) | `hairer2003geometric` | §1.3, p. 4 of the preprint | Read: the authors' preprint, https://www.math.mcgill.ca/~gantumur/docs/down/gniverlet.pdf (pp. 1–51; Acta Numerica 12, 399–450) |
| Symplectic Euler as the composition from which Störmer–Verlet is built | `hairer2003geometric` | §1.4 | Read, the section's title and opening |
| Symplecticity "first considered by (De Vogelaere 1956), but was not followed up until (Ruth 1983) and (Feng 1985)" | `hairer2003geometric` | §2.2 | Read |
| SHAKE "originally proposed by (Ryckaert, Ciccotti and Berendsen 1977)" | `hairer2003geometric` | §6.2 | Read |
| Verlet 1967: Phys. Rev. 159, 98–103 | `verlet1967computer` | | Crossref |
| Runge 1895: Math. Ann. 46, 167–178 | `runge1895numerische` | | Crossref |
| Richardson 1911: Phil. Trans. A 210, 307–357; Richardson and Gaunt 1927, "The Deferred Approach to the Limit", Phil. Trans. A 226, 299–361 | `richardson1911approximate`, `richardson1927deferred` | | Crossref; the papers unread (royalsocietypublishing.org returned 403) |
| Gauss's diary, entry 98, 30 May 1799: the mean of 1 and √2 is π/ϖ "to the eleventh decimal place" | `cox1984arithmetic` | §1, p. 281 | Read: the e-periodica scan, https://webspace.science.uu.nl/~wepst101/elliptic/cox_agm.pdf (pages 275–330; the passage on its seventh page); Cox cites Gauss, Werke X.1, p. 542 |
| The proof published in 1818 in a paper on secular perturbations, "the only article on the agM Gauss published in his lifetime"; two proofs by 23 December 1799 | `cox1984arithmetic` | p. 281 | Read; Cox cites Werke III, pp. 331–355 |
| Clifford's biquaternions, quaternions with dual-number components, ω² = 0; dated 1873 | `delphenich2012representation`; `clifford1873preliminary` | §1 of Delphenich | Read: arXiv:1205.4440, its reference [11], "Proc. Lond. Math. Soc. 4 (1873)"; Crossref's record of 10.1112/plms/s1-4.1.381 gives 381–395 and the volume's first date, November 1871. Clifford's paper unread |
| Wengert 1964: Commun. ACM 7(8), 463–464 | `wengert1964simple` | | Crossref |
| Boris 1970: "Relativistic plasma simulation-optimization of a hybrid code", Proc. Fourth Conf. Num. Sim. Plasmas, 3–67 | `boris1970` | | Chapter 17's entry (`docs/book/dossiers/17.md`). Secondary here too: the citation as printed in later bibliographies found by web search (e.g. the fpakc user manual's bibliography, plasmalab.aero.upm.es); the proceedings unread |
| Courant, Friedrichs and Lewy 1928: Math. Ann. 100, 32–74 | `courant1928partiellen` | | Crossref |
| Alder and Wainwright 1959: J. Chem. Phys. 31, 459–466 | `alder1959studies` | | Crossref |
| Krawczyk 1969: Computing 4, 187–201 | `krawczyk1969newton` | | Crossref |
| Baumgarte 1972: Comput. Methods Appl. Mech. Eng. 1, 1–16 | `baumgarte1972stabilization` | | Crossref |
| Metropolis et al. 1953: J. Chem. Phys. 21, 1087–1092 | `metropolis1953equation` | | Crossref |
| Wolff 1989: Phys. Rev. Lett. 62, 361–364 | `wolff1989collective` | | Crossref |
| Flyvbjerg and Petersen 1989: J. Chem. Phys. 91, 461–466 | `flyvbjerg1989error` | | Crossref |
| Benettin et al. 1980: Meccanica 15, 9–20 | `benettin1980lyapunov` | | Crossref |
| Catto's "Sequential Impulses", GDC 2006 | `catto2006sequential` | | Read: the list at https://box2d.org/publications/ |
| Box2d-lite's ten passes | `catto-box2dlite` | src/World.cpp | As Chapter 11's dossier: Tier 7's notes, which read the source; the engine's `ITERATIONS = 10` comment |
| Lohner's QR method; interval methods for ODEs | `moore2009introduction` | sec. 6.4 | As Interlude B cites it; not reread |

## Left untraced, and marked as untraced in the text

- Kutta's paper of 1901 on Runge–Kutta methods.
- The histories of the implicit midpoint rule, the trapezoid, midpoint and Gauss–Legendre rules, Cholesky's factorization, Newton's method and ε-inflation (the docstring of `krawczyk.inflated_krawczyk` names S. M. Rump, 1983, unread here; the text names no author).
- The pages of Richardson's 1911 and 1927 papers where the extrapolation is set out.
- Boris's proceedings, and Clifford's paper itself.
- The history of the Yee scheme.

## Chronology

The entries euler1768-method, stormer1907, verlet1967, gauss1799-agm and gauss1818-agm rest on sources read at the
loci above. runge1895, richardson1911, courant1928-cfl, alder1959-dynamics, krawczyk1969-test,
baumgarte1972-stabilization, metropolis1953-montecarlo, wolff1989-cluster, flyvbjerg1989-blocking,
benettin1980-lyapunov and wengert1964 rest on Crossref's records (year and title). clifford1873-dual rests on
Delphenich's dating, with Crossref's volume date in its note. The Boris step's work, chronology entry and glossary term are Chapter 17's (`boris1970`), which this appendix cites.
