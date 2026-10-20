# Tier 11b: induction

This file holds only the section "Re-openings" so far; the tier's derivations, which the modules of
`engine/tier11b_induction/` cite by section name, are in `docs/plans/tier11b.md` and `docs/rigor/tier11b_audit.md`
until they are written here.

## Re-openings

### 2026-10-15: a carried magnet's field is −v × B (audit D1, owner's item 95)

Tier 11b's commit 7 gave a magnet carried at v the field $E = (v \cdot  \nabla)A$, which is $-\partial{}A/\partial{}t$ of $A(x$ − vt). The lab field
of a moving magnet is $E = -v \times  B$ to first order in v/c (Einstein 1905, section 6; Jackson, *Classical
Electrodynamics*, 3rd ed., section 11.10), and for a constant v

$$
-v \times  B = (v \cdot  \nabla)A - \nabla (v \cdot  A),
$$

so the code lacked $-\nabla (v \cdot  A)$, the field of the scalar potential $\phi  = v \cdot  A$, which is that of an electric dipole
$p = v \times  m/c^2$. The omitted order is $(v/c)^2$, from B taken as the rest field carried along (no $\gamma$, no contraction),
inside the quasi-static model error $(3/2)\epsilon^2$ that A11.26 carries (the audit's section 4.5 and sprint 5). Both fields
have the curl $-\partial{}B/\partial{}t$, and ∮$\nabla \phi$ · dl $= 0$, so every circulation, EMF and curl is unchanged;
the field at a place and the push q E on a charge were wrong. At (0, 3, 2) cm for $m = 1 A m^2$ along z and $v = 1 \mathrm{m}/\mathrm{s}$
along x the engine gave (0, 2.13e-3, 0) V/m; the field is (0, −1.64e-4, −2.95e-3) V/m.

`CarriedMagnet.electric_at` now returns $(v \cdot  \nabla)A - \nabla (v \cdot  A)$, the second term by `calculus.gradient`. A11.25's text
adds the statement. Test: `tests/test_tier11b_induced_field.py::test_a_carried_magnets_field_is_minus_v_cross_b_not_only_v_grad_a`.
Proof: `docs/rigor/tier11b_audit.md`, section 4.4.

The presets of this tier that the sections above do not link, each a world to run: [A magnet through a ring: the EMF is -dΦ/dt](preset:MAGNET_THROUGH_A_RING); [Faraday's ring, 1831: a pulse at make and at break](preset:FARADAYS_RING_1831); [A magnet in a copper pipe falls slowly](preset:COPPER_PIPE_BRAKE); [One, two and three magnets in the pipe: where the point dipole fails](preset:COPPER_PIPE_STACKS); [A bar on rails slows as its current heats the circuit](preset:BAR_ON_RAILS); [A world with Lenz's law reversed: the current runs away](preset:LENZ_REVERSED).

### 2026-10-20: the copper pipe's moment from Levin's measured field (review of book/ch18)

COPPER_PIPE_BRAKE and COPPER_PIPE_STACKS took the magnets' moment from an assumed remanence of 1.3 T (a sintered
NdFeB magnet of grade N42), B_r V/μ₀ = 0.8322 A m² for one magnet and n times that for a stack of n, on the reading
that the paper gave no moment. The paper (Levin, da Silveira and Rizzato, arXiv physics/0603270v2, section III and
Table I, read in its LaTeX source) measures the field at the centre of a flat face with a Phywe teslameter: 393, 501
and 516 mT for one, two and three magnets. For a uniformly magnetized cylinder of radius r and height h, the face
field is B = (μ₀M/2) h/√(h² + r²) (its eq. (11)) and the moment M πr²h is

p = 2π B r² √(h² + r²)/μ₀  (its eq. (12) times h).

`simulation/presets/tier11b.py` drops the REMANENCE literal and reads each stack's field from the record INDUCTION
(`stack_moment(n)`): 0.7115, 1.4342 and 2.0890 A m², so pole strengths p/h of 112.1, 112.9 and 109.7 A m, the
uniform magnetization's own check. The record LEVIN_2006 now cites section III and Table I, gives each figure's least
count (its last printed digit; the paper gives no σ), and adds the three fields, the measured speeds 7.4, 6.4 and
7.2 × 10⁻² m/s and the paper's model speeds 7.3, 5.8 and 6.9 × 10⁻² m/s, labelled as a model's output.

The runs: one magnet passes the pipe in 19.04 s (26.04 s before; the time scales as p², 26.04 × (0.7115/0.8322)² =
19.03 s), against the measured 22.9 s; the stacks at 3 s give 19.03, 38.67 and 54.69 s (26.04, 52.07 and 78.11 s
before), against 22.9, 26.7 and 23.7 s. The point dipole's failure for the stacks stands; the paper's two-monopole
model, its eq. (13), evaluated in `tools/book_figures/ch18.py` (`levin_model`), gives 23.35, 29.18 and 24.49 s with
the wall thin at the inner radius, and 15.92, 21.16 and 18.59 s with the wall cut into shells. The engine's brake
stays the point dipole of `eddy.drag_coefficient_of_wall`; the two-pole model lives in the book's figure script, a
labelled estimate (Simpson's rule, its step error unbounded). The comparisons are undecided (A0.40).
Ref: Y. Levin, F. L. da Silveira and F. B. Rizzato, Am. J. Phys. 74, 815 (2006), arXiv physics/0603270v2.
