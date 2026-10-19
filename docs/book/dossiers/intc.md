# Research dossier: Interlude C, Solving many contacts at once

Every quotation, date, figure of data and attribution in
`docs/book/src/interlude-c-solving-many-contacts-at-once.md`, with the source it rests on, the place within it, and
how it was read. Written 2026-10-19 with the interlude. Every computed number is read by `{{eval}}` from
`tools/book_figures/intc.py`, on the constraint log of the presets STACK_WITHOUT_MEMORY, STACK_RESTS and STACK_OF_TEN
(`simulation/presets/tier8.py`, ground pull, 1 ms steps) and on the minimal model of upright boxes the module writes
out from the geometry.

## The problem (Section IC.1)

| Claim | Source | Locus | How read |
|---|---|---|---|
| The floor's first-step impulses 0.01151 and 0.01297 N s, a share 0.831 of 3 m g dt | Computed | `intc.normals`, `share_of_weight` | STACK_WITHOUT_MEMORY's log, at build |
| A = J M⁻¹ Jᵀ symmetric and semidefinite; the LCP; T_after − T_before = ½λᵀAλ + bᵀλ; the LCP as the minimization; uniqueness of λ (definite) and of w (semidefinite) | Proved in the text | | |
| The box's 2 by 2 matrix, 3.4 and −1.4 kg⁻¹ | Computed | `intc.one_box` | I = m(w² + h²)/12 |

## The passes and their convergence (Sections IC.2 and IC.3)

| Claim | Source | Locus | How read |
|---|---|---|---|
| "We obtain the solution of equation (34) using the Projected Gauss-Seidel (PGS) algorithm. This is an iterative algorithm based on matrix splitting." | `catto2005iterative` | §7 (p. 15 or 16; the extracted text does not fix the break) | The author's PDF, box2d.org/files/ErinCatto_IterativeDynamics_GDC2005.pdf, its FlateDecode streams decompressed and the text strings read, 2026-10-19 |
| Catto at Crystal Dynamics, Menlo Park, dated June 5, 2005 | `catto2005iterative` | title page | As above |
| "According to Cottle [4], convergence is guaranteed if JB is positive definite. In many typical simulations JB is only positive semi-definite. Nevertheless, we have seen good visual and numerical results in practice." | `catto2005iterative` | §7.2, 16 | As above; Cottle, Pang and Stone, *The Linear Complementarity Problem* (Academic Press, 1992), is his reference [4], unread here (Untraced) |
| The update as a coordinate minimization; the convergence theorem | Proved in the text | | The classical argument; its literature (Cryer 1971; Cottle, Pang and Stone 1992) unread, so the proof is the book's own and no attribution is made |
| PGS with friction rows not covered by the proof | Stated in the text | | Reasoned from the moving bound |

## The rate (Section IC.4)

| Claim | Source | Locus | How read |
|---|---|---|---|
| Jacobi's eigenvectors cos((j − 1)θ) of the column, θ = (2k − 1)π/(2n); Young's relation ρ(GS) = ρ(J)² for tridiagonal matrices; ρ = cos²(π/(2n)) | Proved in the text | | Checked by `intc.gs_rate(intc.column(n, 1))` against `column_rate(n)` for n = 3, 10 (agree to 10⁻¹⁵) |
| Two corners: 0.821 (three boxes), 0.9826 (ten) | Computed | `intc.gs_rate(intc.column(n))` | Power method, 3000 sweeps |
| The ten-box run's late factor 0.9824 a pass; the three-box run's 0.859 | Computed | `intc.late_rate` | The logs, at build |
| ρ = m₂/(m₁ + m₂) for two boxes | Derived in the text | | `intc.gs_rate(intc.column(2, 1, masses))` |
| "With contact caching, the top box slides off the bottom box. Without contact caching, the top box sinks into the bottom box!"; "heavy objects can support light objects, but not vice-versa"; the density ratio of 1% | `catto2005iterative` | §9.2, 22–23 | As above |

## The creep and the memory (Sections IC.5 and IC.6)

| Claim | Source | Locus | How read |
|---|---|---|---|
| The minimal model's first-step impulses equal the run's to six digits; its steady top speed 2.465 mm/s against the run's 2.4647 mm/s at 10 ms | Computed | `intc.model_steps`, `top_speed` | At build |
| "The PGS algorithm is iterative by design. The convergence rate can be slow, depending on the eigenvalues of JB. However, by caching the constraint force multiplier λ, we can improve the solution over several time steps, especially if there is temporal coherence in our simulation." | `catto2005iterative` | §8 (pp. 16–17; break not fixed) | As above |
| "Without contact caching, a stack of three boxes is unstable"; "a stack of ten boxes is stable"; "teetered a bit when first formed, but stabilizes and becomes motionless within a few seconds"; ten PGS iterations, 60 steps a second | `catto2005iterative` | §9, Figures 5 and 6, Table 1, 21–22 | As above |
| STACK_RESTS at 1 s: residuals 1.26 × 10⁻⁸ and 9.5 × 10⁻¹¹ m/s; STACK_OF_TEN at 30 ms: share 1.0001, residual 4.2 × 10⁻⁶ m/s | Computed | `intc.residuals`, `share_of_weight` | At build |
| Catto's slides of 2006: sequential impulses, the accumulated impulse, warm starting (Further reading) | `catto2006sequential` | | As Chapters 11 and 12 cite them; not reread for this interlude |

## Untraced: the history still to read

The brief names Moreau, Jean, and Stewart and Trinkle; none was read for this interlude, and none is named in its text.

- J. J. Moreau, "Unilateral contact and dry friction in finite freedom dynamics", in *Nonsmooth Mechanics and
  Applications*, CISM Courses and Lectures 302 (Springer, 1988): the velocity-level contact problem and the sweeping
  process, the origin of the time-stepping view.
- M. Jean, "The non-smooth contact dynamics method", *Computer Methods in Applied Mechanics and Engineering* 177
  (1999): the NSCD method, Gauss–Seidel over contacts in granular media.
- D. E. Stewart and J. C. Trinkle, "An implicit time-stepping scheme for rigid body dynamics with inelastic
  collisions and Coulomb friction", *International Journal for Numerical Methods in Engineering* 39 (1996): the LCP
  per step.
- M. Anitescu and F. A. Potra, *Nonlinear Dynamics* 14 (1997), 231–247; D. Baraff, SIGGRAPH 1994, 23–34: Catto's
  references [1] and [2], as he prints them.
- R. W. Cottle, J.-S. Pang and R. E. Stone, *The Linear Complementarity Problem* (Academic Press, 1992): the
  convergence of projected iterations; C. W. Cryer, *SIAM Journal on Control* 9 (1971): projected SOR.
- D. M. Young's thesis (Harvard, 1950) for ρ(GS) = ρ(J)² on consistently ordered matrices, proved in the text for
  the tridiagonal case without attribution.

When these are read, Section IC.2 gains the history of the velocity-level formulation, from Moreau through Jean to
Stewart and Trinkle and the games of the 2000s, each told from its own pages.
