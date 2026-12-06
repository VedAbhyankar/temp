# Tier 11b: induction

This file holds the presets' lesson, "The presets", and the section "Re-openings". The modules of
`physics/electromagnetism/induction/` cite the tier's derivations by section name. They are in
`docs/project/plans/archive/tier11b.md` and `docs/notes/rigor/archive/tier11b_audit.md` until someone writes them here.

## The presets

Six worlds of this tier are presets. Each runs to its stop. Its run prints every figure below
(`python tools/run_preset.py KEY`). The run prints each quantity in base units:

- the joule is kg m² s⁻².
- the volt is kg m² s⁻³ A⁻¹.
- the weber is kg m² s⁻² A⁻¹.

In [A magnet through a ring: the EMF is -dΦ/dt](preset:MAGNET_THROUGH_A_RING) the magnet moves through the ring at 1 m/s
from x = 0.15 m. At 0.3 s it is at x = −0.15 m. The ring carries I = 0.00416471 ± 2.1e-06 A, with EMF = 7.1529e-06 ±
3.6e-12 kg m²/(s³ A) and flux 3.97384e-07 ± 4.7e-13 kg m²/(s² A). The ledger prints the work by the pushes as
−2.02163e-06 ± 4e-12, the field gain as 2.31118e-12 ± 3.9e-15 and the heat as |x| ≤ 4e-05. The text keeps its gap, |x| ≤
3.8e-05.

In [Faraday's ring, 1831: a pulse at make and at break](preset:FARADAYS_RING_1831) the battery's coil and the
galvanometer's coil are coupled. At 0.004 s the battery's coil carries I = 6.64862e-06 A and the galvanometer's I =
6.24587e-06 A. The sources supply 6.96485e-07 ± 4e-13 kg m²/s² and the heat is 6.96105e-07 ± 1.7e-13 kg m²/s²; the text
keeps the gap, 3.79434e-10 ± 8.5e-17.

In [A magnet in a copper pipe falls slowly](preset:COPPER_PIPE_BRAKE) the magnet has the moment 0.7115 A m² from Levin's
measured face field of 393 mT (`stack_moment(1)`). It falls from y = 1.7 m. It reaches y = 0 at t = 19.044 ± 7.2e-15 s,
at v = −0.0893097 ± 3.5e-6 m/s. The pipe's heat is 0.100156 ± 0.00076 kg m²/s².

The run marks the energy and momentum
laws as changing, as the environment allows. The eddy brake is a named force that acts besides the fields. The run does
not validate the landing event. Its window, 19.044 ± 0.0021 s, does not hold the calculator's moment. The historical
passage time of 22.9 s has no stated uncertainty, so the evidence row reads undecided.

In [One, two and three magnets in the pipe: where the point dipole fails](preset:COPPER_PIPE_STACKS) the run releases
one, two and three magnets. They start side by side at x = −0.05, 0 and 0.05 m. Each is a point dipole of the moment its
own measured face field gives. At 3 s the single magnet is at y = 1.43288 ± 9.1e-05 m with v = −0.0893096 ± 5.5e-07 m/s,
the pair at y = 1.5683 ± 4.5e-05 m with v = −0.0439641 ± 5.4e-07 m/s. The trio at y = 1.60685 ± 3.2e-05 m with v =
−0.0310839 ± 5.4e-07 m/s. The point-dipole rows read 19.0349, 38.6679 and 54.6907 s against the historical 22.9, 26.7
and 23.7 s. Each is undecided, as no uncertainty is stated for the historical times. The stack's heat is 0.0477223 ±
0.00036 kg m²/s². The run marks its energy and momentum laws as changing, as above.

In [A bar on rails slows as its current heats the circuit](preset:BAR_ON_RAILS) the bar starts at 2 m/s. At 0.2 s it is
at x = 0.173133 ± 8.7e-05 m with v = 0.270671 ± 1.4e-13 m/s, against the calculator's x = 0.173046 m, which lies at the
window's lower edge. The circuit's heat is 0.196442 ± 4.2e-07 kg m²/s². The text keeps the ledger's gap, |x| ≤ 1.8e-13.
The run marks the energy and momentum laws as changing, as the environment allows, from t = 0.0002 s.

In [A world with Lenz's law reversed: the current runs away](preset:LENZ_REVERSED), which bends Lenz's law (A11.21), the
magnet moves at 1 m/s. It reaches x = 0.147 ± 4.2e-15 m at 0.003 s. The ring's current has grown to I = −1.11814e+06 ±
1.5e+04 A. Its field energy to 166592 ± 4.7e+03 kg m²/s². The ledger reads BROKEN, with a gap of −333184 ± 4e+04 kg
m²/s².

## Re-openings

### 2026-10-15: a carried magnet's field is −v × B (audit D1, owner's item 95)

Tier 11b's commit 7 gave a magnet carried at v the field $E = (v \cdot  \nabla)A$, which is $-\partial{}A/\partial{}t$
of $A(x$ − vt). The lab field of a moving magnet is $E = -v \times  B$ to first order in v/c (Einstein 1905, section 6;
Jackson, *Classical Electrodynamics*, 3rd ed., section 11.10). For a constant v

$$
-v \times  B = (v \cdot  \nabla)A - \nabla (v \cdot  A),
$$

so the code lacked $-\nabla (v \cdot  A)$, the field of the scalar potential $\phi  = v \cdot  A$, which is that of an
electric dipole $p = v \times  m/c^2$. The omitted order is $(v/c)^2$, from B taken as the rest field carried along (no
$\gamma$, no contraction). It lies inside the quasi-static model error $(3/2)\epsilon^2$ that A11.26 carries (the
audit's section 4.5 and sprint 5). Both fields have the curl $-\partial{}B/\partial{}t$, and ∮$\nabla \phi$ · dl $= 0$.
So every circulation, EMF and curl is unchanged.

The field at a place and the push q E on a charge were wrong. At (0, 3,
2) cm for $m = 1 A m^2$ along z and $v = 1 \mathrm{m}/\mathrm{s}$ along x the engine gave (0, 2.13e-3, 0) V/m. The field
is (0, −1.64e-4, −2.95e-3) V/m.

`CarriedMagnet.electric_at` now returns $(v \cdot  \nabla)A - \nabla (v \cdot  A)$, the second term by
`calculus.gradient`. A11.25's text adds the statement. Test:
`tests/test_tier11b_induced_field.py::test_a_carried_magnets_field_is_minus_v_cross_b_not_only_v_grad_a`. Proof:
`docs/notes/rigor/archive/tier11b_audit.md`, section 4.4.

### 2026-10-20: the copper pipe's moment from Levin's measured field (review of book/ch18)

COPPER_PIPE_BRAKE and COPPER_PIPE_STACKS took the magnets' moment from an assumed remanence of 1.3 T (a sintered NdFeB
magnet of grade N42). This gave B_r V/μ₀ = 0.8322 A m² for one magnet and n times that for a stack of n. The reading was
that the paper gave no moment. Levin, da Silveira and Rizzato measure the field at the centre of a flat face. The
project read section III and Table I of the paper (arXiv physics/0603270v2) in its LaTeX source. Their instrument is a
Phywe teslameter.

The values are 393, 501 and 516 mT for one, two and three magnets.

For a uniformly magnetized cylinder of radius r and height h, the face field is B = (μ₀M/2) h/√(h² + r²) (its eq. (11)).
Below, the moment M πr²h is p:

p = 2π B r² √(h² + r²)/μ₀  (its eq. (12) times h).

`simulation/presets/tier11b.py` drops the REMANENCE literal and reads each stack's field from the record INDUCTION
(`stack_moment(n)`). The moments are 0.7115, 1.4342 and 2.0890 A m², so the pole strengths p/h are 112.1, 112.9 and
109.7 A m, the uniform magnetization's own check. The record LEVIN_2006 now cites section III and Table I. It gives each
figure's least count (its last printed digit; the paper gives no σ). It also adds the three fields, the measured speeds
7.4, 6.4 and 7.2 × 10⁻² m/s and the paper's model speeds 7.3, 5.8 and 6.9 × 10⁻² m/s, labelled as a model's output.

The runs: one magnet passes the pipe in 19.04 s (26.04 s before; the time scales as p², 26.04 × (0.7115/0.8322)² = 19.03
s), against the measured 22.9 s. The stacks at 3 s give 19.03, 38.67 and 54.69 s (26.04, 52.07 and 78.11 s before),
against 22.9, 26.7 and 23.7 s. The point dipole's failure for the stacks stands. The paper's two-monopole model, its eq.
(13), evaluated in `tools/book_figures/ch18.py` (`levin_model`), gives 23.35, 29.18 and 24.49 s with the wall thin at
the inner radius. With the wall cut into shells, it gives 15.92, 21.16 and 18.59 s.

The engine's brake stays the point dipole of `eddy.drag_coefficient_of_wall`. The two-pole model lives in the book's
figure script, a labelled estimate (Simpson's rule, its step error unbounded). The comparisons are undecided (A0.40).
Ref: Y. Levin, F.

L. da Silveira and F. B. Rizzato, Am. J. Phys. 74, 815 (2006), arXiv physics/0603270v2.
