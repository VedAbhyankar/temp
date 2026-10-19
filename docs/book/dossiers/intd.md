# Research dossier: Interlude D, Geometry of numerical integration

Every quotation, date, figure of data and attribution in
`docs/book/src/interlude-d-geometry-of-numerical-integration.md`, with the source it rests on, the place within it,
and how it was read. Written 2026-10-19 with the interlude. Every computed number is read by `{{eval}}` from
`tools/book_figures/intd.py` as the book is built, on the catalogue's pendulum (`engine/tier10_analytical/catalog.py`,
g at the ground), `integrators.stormer_verlet`, `integrators.phase_step` and `bands.verlet_shadow` (added in the
re-opening of Tier 10 on this branch, 590d9d23).

## The opening and Newton's polygon (Section ID.1)

| Claim | Source | Locus | How read |
|---|---|---|---|
| Verlet's band of 0.56 % on the 60° pendulum at 0.05 s over 100 s | Computed | `intd.worst` | Chapter 16's run, repeated at build |
| Proposition I's text, "For suppose the time to be divided into equal parts …", and "the number of those triangles be augmented, and their breadth diminished *in infinitum*" | `newton1729` | Book I, Section II, Prop. I, pp. 57–58 | The Wikisource transcription of the 1729 Motte translation, pages 103–104 of the scan's index (proofread, level 3), fetched 2026-10-19; long s set as s; the transcription's "SEP" for SEF lies outside the quoted part |
| The polygon's equal triangles at a step of 1.65 s | Computed | `intd.polygon`, `area_spread` | Tier 5's `World`, symplectic Euler, about a fixed mass of 1.5 × 10¹² kg |
| x × v kept by a drift and by a central kick | Derived in the text | | |

## The equation a step solves (Section ID.2)

| Claim | Source | Locus | How read |
|---|---|---|---|
| The Verlet matrix of the linear oscillator and its determinant | Chapter 16 | Section 16.4 | The book's own earlier derivation |
| ω̃ = (2/h) arcsin(ωh/2); the phase gained in 100 s | Derived in the text | | `intd.linear_shadow`, `linear_phase` |
| Ruth, Lawrence Berkeley Laboratory, 1983: explicit symplectic maps of second and third order; "This is possible since the map is the solution of some physical Hamiltonian problem which, in some sense, is close to the original problem. For other integration methods this is not the case and iterations must be terminated at some point." | `ruth1983canonical` | 2669 | Read in full in the JACoW scan of PAC 1983 (accelconf.web.cern.ch/p83/PDF/PAC1983_2669.PDF), 2026-10-19 |
| Feng Kang, Beijing, 1984: a program of symplectic difference schemes | `feng1985difference` | | The proceedings unread (Untraced) |

## The series, its Hamiltonian, its life (Sections ID.3 to ID.5)

| Claim | Source | Locus | How read |
|---|---|---|---|
| H₂ = V″p²/(12m²) − V′²/(24m) for the half kick, drift, half kick | Derived in the text | | Checked by `tests/test_tier10_shadow.py`: halving the step divides H̃'s departure by 16.0 |
| Taylor's theorem with Lagrange's remainder | Interlude B | | The book's own |
| The symmetric method's even series; the divergence-free correction and the function built by integrating along rays | Proved in the text | | |
| The finite-order bound on the energy, L C t h^r | Proved in the text | | |
| The exponential estimate: a band of order h² for times as long as e^{c/h}, for an analytic force | `benettin1994hamiltonian`; `hairer1997lifespan`; `hairer2006geometric` | chap. IX | Crossref's records of the two papers read, 2026-10-19; the papers and the book's chapter unread at this writing. Stated, with its proof owed (Untraced) |
| The departures 5.6 × 10⁻³, 2.4 × 10⁻⁵, the ratios 4.0 and 16.0, RK4's −1.43 × 10⁻⁴ and −2.88 × 10⁻⁴, the area factors | Computed | `intd.worst`, `ratios`, `rk4_end`, `area_ratios` | At build |
| RK4's area factor for the linear oscillator, \|R(ix)\|² = 1 − x⁶/72 + x⁸/576 | Derived in the text | | |
| RK4's area lost per step and energy drift on the pendulum, the halving factors near 64 and 32 | Computed | `intd.rk4_area_loss`, `rk4_orders` | At build |
| The implicit midpoint rule's band on the double pendulum over 10⁵ steps | `tests/test_tier10_implicit.py` | | Tier 10's test, as the tier notes record |

## Composition and breakdown (Sections ID.6, ID.7)

| Claim | Source | Locus | How read |
|---|---|---|---|
| Yoshida 1990: the weights 1/(2 − ∛2) and −∛2/(2 − ∛2), and every even order by repetition | `yoshida1990construction` | | Crossref's record read; the paper unread. The weights are derived in the text |
| Ruth's third-order weights, −1/24 for a kick and −2/3 for a drift among them | `ruth1983canonical` | 2671, eq. 31 | The scan, as above |
| Ruth's closing case, H = (p − A)²/2: a second-order map probably possible, higher orders perhaps hard to write explicitly | `ruth1983canonical` | 2671 | The scan |
| A variable step kept symplectic by a change of the time variable | `hairer2006geometric` | chap. VIII | Cited by chapter; unread at this writing (Untraced) |
| Störmer, 1907: higher-order variants of the scheme for charged particles in the Earth's magnetic field | `hairer2003geometric` | §1.3 | The authors' preprint, as Appendix B quotes it |

## The conclusion and the problems (Section ID.8)

| Claim | Source | Locus | How read |
|---|---|---|---|
| The varying step's drift at 50 s and 100 s, and the halving factor | Computed | `intd.varying_mid`, `varying` | At build; its law in the step measured, left underived in the text |
| Symplectic Euler's first correction, H₁ = p V′/(2m) | Derived in the problem's answer | | Matched to the flow series of Section ID.3 |
| The sixth-order weights 1/(2 − 2^{1/5}) and −2^{1/5}/(2 − 2^{1/5}) | Derived in the problem's answer | | `intd.yoshida6_weights` |
| The time to one radian of phase, 24/(ω³h²) | Derived from equation ID.6 | | `intd.radian_time` |

## Untraced

- Feng Kang 1985: the proceedings volume to read; the chapter says only that he set out the program in 1984.
- The exponential estimate of Benettin and Giorgilli (1994) and of Hairer and Lubich (1997): the papers to read, and
  the proof, from Cauchy's estimates, to be written out in Appendix B so that the theorem is proved in the book.
- Hairer, Lubich and Wanner (2006), chapters VIII and IX: the loci to confirm on the page.
