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
