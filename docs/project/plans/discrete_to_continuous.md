# From discrete to continuous

Written 2026-10-14 by the coordinating session from the owner's note of that day (item 86). The physics and the
mathematics the project builds pass from the discrete to the continuous again and again: point bodies become a body
with a density, electrons become a charge density and a current, molecules become a pressure and a fluid, a chain of
masses becomes a string, steps of time become a flow, sums become integrals. Each passage is a theorem with a
hypothesis or a model with an error. The plan makes each one named, checked in the code by its criterion, carried with
its model error, shown in presets, and told in the book.

## 1. The rule

Every passage from a discrete description to a continuous one is an assumption with an id, stated with three things:

- the criterion the mathematics gives for it, as a dimensionless number of the run (a count, a ratio of lengths or
  times, a ratio of energies);
- the model error the passage leaves, as a function of that number (the first omitted term, or a proven bound), which
  the run carries beside its numerical range (`docs/guides/data.md`, "A model's own error"; item 72);
- the check on its line: the run computes the number, carries the error, and refuses (in creative mode, records, item
  81) when the error passes the run's tolerance.

No threshold is chosen by taste. Where the mathematics gives a bound, the bound sets the threshold from the run's own
tolerance. Where it gives only an order, the passage is a labelled estimate, its label naming the order.

## 2. The passages already in the code

Each row is to be checked by the sweep's audits (a question added to every audit brief: "each passage from discrete to
continuous: named, its criterion computed, its model error carried"). The tier is where the passage is first made.

| Passage | Tier | The criterion | The model error |
| --- | --- | --- | --- |
| The real numbers held as binary64 floats | 0 | none: the ranges hold the real value (outward rounding) | zero by construction: proven enclosure |
| A trajectory in continuous time stepped at dt | 0, 5 | dt against the shortest time scale of the motion | the integrator's truncation: local O(dt^(p+1)), global O(dt^p), Richardson's estimate (A5.6) |
| A derivative from samples (central differences) | 1 | h against the scale on which the third derivative changes | M₃h²/6 (A1.24), proven |
| A rigid body from lumps (the dumbbell, the asteroid's lumps) | 6 | the lump spacing against the body's size | the Riemann sum's error O(1/N²) for a smooth density, by the midpoint rule's bound |
| A chain of masses as a string (the wave equation) | 9 | ka, the spacing a against the wavelength 2π/k | the dispersion ω = 2√(K/m) sin(ka/2) against ω = ck: a relative error (ka)²/24 |
| A grid of field values as a field (Yee, diffusion, the cavity) | 9, 11c, 13a | points per wavelength or per length scale; the Courant number | consistency and stability give convergence (Lax's equivalence theorem); the scheme's truncation order |
| Discrete charges as a density ρ and a current I = dQ/dt | 11a, 11b | N, the carriers in the smallest volume or time the run resolves | relative fluctuation 1/√N for independent carriers (shot noise, Schottky 1918: ⟨δI²⟩ = 2qIΔf) |
| A point charge as a density: ρ = q δ³(r − r₀) | 11a | none: an identity of distributions | zero; the delta as the limit of narrowing Gaussians, stated as a distribution (Schwartz) |
| Molecules as a gas with a pressure and a temperature | 12 | N, the molecules in the averaging volume; the averaging time against the collision time | relative fluctuation of order 1/√N (the thermodynamic limit) |
| A gas as a continuous fluid | 13a | the Knudsen number Kn = λ/L | slip at walls of order Kn; the Navier–Stokes description fails above Kn ≈ 0.1 (a labelled order, sourced) |
| A sum over modes as an integral (black body, density of states) | 12, 14d | hν/kT, the mode spacing against kT | the Euler–Maclaurin remainder, proven |
| Quantum levels as a classical continuum (the correspondence principle) | 14b, 14d | the quantum number n; hν/kT | relative level spacing of order 1/n |
| Spacetime on a lattice, then the lattice spacing to zero | 17a, 17c | the spacing a against the correlation length | the lattice artefacts, O(a²) for the actions used |

## 3. The presets

A family for the passage, each a world (item 69) whose run shows the discrete description approaching the continuous
one, with the criterion and the model error printed beside the two:

1. A current from electrons: N carriers through a wire's cross-section, the current read over a window. Its relative
   spread against 1/√N, and the steady I = dQ/dt it tends to.
2. A chain becoming a string: N masses on springs with the total mass and length fixed. The normal-mode frequencies
   against the string's, with the (ka)²/24 error.
3. A charged shell from point charges: the field inside falls toward zero as the charges spread evenly, Gauss's
   continuous shell the limit.
4. A rod from lumps: the moment of inertia of N lumps against mL²/12, the O(1/N²) error.
5. A gas's pressure: N discs in a box, the wall force's relative spread against 1/√N.
6. Steps of time: one flight at dt, dt/2, dt/4; the global error against dt^p on a log scale.
7. On the branches: Planck's sum against the Rayleigh–Jeans integral as kT/hν grows (14d). Bohr's orbit frequency
   against the classical one as n grows (14b).

## 4. The book

The passage becomes one of the book's threads, beside the five in `docs/book/OUTLINE.md`, taken up where the argument
reaches it, with no set form per chapter (item 59): the real line and the float (Chapter 1). The derivative and the step
(Part I). The rigid body as a limit (Part IV). The string from the chain (Part V). Charge and current, with the delta
and distributions (Part VII).

The thermodynamic limit (Part VIII). And on to the quantum and the lattice. Each passage is told with its theorem and
proof (the limit, the convergence, the remainder), the physics of why the discrete picture is the true one where it is
(Millikan's drops, Perrin's count, shot noise), and its run. The book session owns `docs/book/`. The coordinator relays
this section.

## 5. The order

The checks (section 1) and the audit question (section 2) join the rigour sweep now: they are its rule 7 applied to
one kind of truncated model. The presets (section 3) and the book's thread (section 4) follow the sweep's gate, with
the other work that waits (`rigor_sweep.md`, section 6).
