# Tier 15a: clocks in gravity

## The question

Two clocks stand 22.5 m apart in the Earth's field, and each counts its own time. Tier 13b's clocks tick at a rate set
by speed alone, so these two tick alike. In 1960 Pound and Rebka sent gamma rays up the tower of Harvard's Jefferson
Laboratory, then down it. They measured the shift of their frequency each way. The weak field gives
$2.46 \times 10^{-15}$ of the frequency each way. They printed the difference of the two directions, twice the one-way
shift, $(5.13 \pm 0.51) \times 10^{-15}$.

Its ratio to the prediction, $+1.05 \pm 0.10$ (Phys. Rev. Lett. 4, 337 (1960); the trace goes through Mester's IHP 2006
lecture and arXiv:2604.23250, and nobody has yet read the page). Turning the path round cancels every shift that keeps
its sign. Nothing in Tiers 0 to 13b predicts the shift.

The trigger is the same test in Tier 13b's vocabulary. Two light clocks at rest, one 22.5 m above
the other, have the same tick, and the difference between them is 0. The test in
`tests/test_tier15a_trigger.py` asserts the measured difference, and Tier 13b's clocks fail it
$10.1\sigma$ from the measurement. Tier 13b's clocks give 0 at $\Phi = 0$, the flat limit that the test keeps.

## The equivalence principle

Einstein's starting point was a falling observer (Einstein, Jahrbuch der Radioaktivität und Elektronik 4, 411 (1907)).
An observer in a closed box cannot tell whether the box stands in a uniform gravitational field or accelerates through
empty space. No experiment inside shows the difference. The inertial mass that Tier 2 measures with a force and the
gravitational mass that Tier 5 measures with a pull are equal (A2.7). That equality makes the two situations one.

Einstein's 1911 paper (Annalen der Physik 35, 898 (1911)) takes the consequence for light. A clock at a place where the
potential is $\Phi$ runs at

    dτ/dt = 1 + Φ/c²   to the first order,

so a light signal sent from a deeper clock arrives shifted toward the red at the higher one. The
equivalence principle, in this form, gives the clock rate at each place from the potential alone.

## The weak-field metric

The clock needs a metric, the rule that gives an interval between two events. Tier 13b's metric is
flat: $\mathrm{ds}^2 = -c^2 \mathrm{dt}^2 + \mathrm{dx}^2$ (A13.2). In a potential $\Phi$, the weak-field metric is


$$
\mathrm{ds}^2 = -(1 + 2\Phi/c^2) c^2 \mathrm{dt}^2 + (1 - 2\Phi/c^2) \mathrm{dx}^2.
$$


Its time component follows the equivalence principle. Its space component does not. It comes from the field equations,
here in isotropic coordinates. Einstein's first-order solution (Annalen der Physik 49, 769 (1916), section 22) writes it
in other coordinates. A clock at rest has $\mathrm{dx} = 0$ and reads the time component alone.

The space component first matters for a moving clock and for light. At $\Phi = 0$ the metric is 13b's:
`metric_components` returns -1 and 1, and the test `test_the_flat_metric_is_tier_13b_at_zero_potential` checks the
interval.

The potential is Tier 5's, $\Phi = -G M / r$, with G M from the Earth's data in
`physics/gravitation/units.py`. A15a.2 fixes the source: a mass at rest at the origin, so the
metric does not depend on time.

## The redshift from the metric

The metric does not depend on t. A light crest leaves the clock at place 1 at the scene's time $t_e$ and reaches place 2
at $t_e$ + T. T is the light's travel time in the scene's time, and it depends on the path and on nothing else. It is
the same for the next crest, which leaves at $t_e + \Delta t$ and arrives at $t_e + T + \Delta t$. In the scene's time
the two crests leave and arrive $\Delta t$ apart. Each clock converts $\Delta t$ to its own time at its own rate:

$$
\Delta\tau_1 = \sqrt{1 + 2u_1} \Delta t
$$

and

$$
\Delta\tau_2 = \sqrt{1 + 2u_2} \Delta t,
$$

with $u = \Phi/c^2$. The
frequency each clock measures is one over its own interval, so


$$
\nu_2/\nu_1 = \Delta\tau_1/\Delta\tau_2 = \sqrt{1 + 2u_1}/\sqrt{1 + 2u_2} = 1 - (u_2 - u_1) + R,
$$


and light climbing to a higher potential arrives at a lower frequency. The remainder R is at most
$(m^2(1 + m)k + 2m^2)/\sqrt{1 - 2m}$, with m the larger of |$u_1$| and |$u_2$| and $k = (1 - 2m)^{(-3/2)}$. Each rate is
1 + u + $R_i$ with $|R_i| \le (m^2/2)k$ by Taylor's theorem. The ratio's first-order part leaves the two remainders, the
product $u_1(u_2 - u_1)$ and the remainder times ($u_2$ - $u_1$), over $\sqrt{1 + 2u_1}$ ≥ $\sqrt{1 - 2m}$.
`clock_rate_ratio_bound` returns it; for the tower it is $1.5 \times 10^{-18}$, second order in $\Phi/c^2$. The preset
carries it in the range of the shift.

## Clocks in the weak field

A clock at rest counts

$$
d\tau = \sqrt{-g_{\mathrm{tt}}} \mathrm{dt} = \sqrt{1 + 2\Phi/c^2} \mathrm{dt}.
$$

Its first-order rate is $1 + \Phi/c^2$, and
the remainder is bounded by Taylor's theorem:

$$
|\sqrt{1 + 2u} - (1 + u)| \le (u^2/2)(1 - 2|u|)^{(-3/2)},
$$

with $u = \Phi/c^2$ (A15a.3). For the Earth's surface, $u = -6.96 \times 10^{-10}$ and the bound is
$2.4 \times 10^{-19}$.

The fractional shift of two clocks at rest is $(\Phi_2 - \Phi_1)/c^2$, and the engine returns that shift
itself. The ratio 1 + shift keeps only binary64's digits: at the scale of $2.5 \times 10^{-15}$ the sum rounds
the answer to $2.44 \times 10^{-15}$.

A clock on a path counts $d\tau = \sqrt{-\mathrm{ds}^2}/c$ along it, which in the weak field is


$$
d\tau/\mathrm{dt} = \sqrt{(1 + 2u) - (1 - 2u) |v|^2/c^2}.
$$


The integral runs by Simpson's rule on an even count of panels, step h (A15a.4). A bound on the
integrand's second derivative proves a bound on the truncation. On the doubled step $H = 2h$, each
pair of panels gives h/

$$
3 (f_0 + 4f_1 + f_2) = (2/3)(H f_1) + (1/3)(H/2)(f_0 + f_2):
$$

Simpson's sum is
two thirds of the midpoint sum and one third of the trapezoid sum. Their errors are at most
($t_1$ - $t_0$)H²M/24 and ($t_1$ - $t_0$)H²M/12 for |f''$| \le M$, so


$$
|\tau - S| \le (2/3)(t_1 - t_0)H^2M/24 + (1/3)(t_1 - t_0)H^2M/12 = (2/9)(t_1 - t_0) h^2 M.
$$


`proper_time_along` takes M as `curvature` and returns the sum with that bound either side, plus
the rounding. On a circle at constant speed, or at rest, the integrand is constant and $M = 0$: the
GPS preset's ranges are proven. Without M, the range carries Richardson's estimate, the fine and
coarse sums' difference over 15, labelled an estimate and not a bound.

## The exact form beside the weak field

The Schwarzschild field of a mass M has the static clock rate $\sqrt{1 - r_s/r}$, with $r_s = 2$ G M / c²
(A15a.1). With $\Phi = -G M / r$, $1 + 2\Phi/c^2 = 1 - r_s/r$ exactly, so the two forms are the same function
of r. The test `test_the_exact_schwarzschild_rate_equals_the_weak_field_rate_to_the_bound` checks
them against each other at the Earth's surface and at 1.5 radii. They differ in the space
component only, at the order $\Phi/c^2$.

## The presets

[Pound and Rebka's tower](preset:POUND_REBKA_1960) holds two massless clocks 22.5 m apart, at rest
in a relativistic scene that stands on the Earth, and runs them 1 s. Its readings, both ways together
as the paper prints them:

- Special relativity alone (Tier 13b's clocks, no weak field): a shift of 0 within the scene's own clock bound,
  $\pm 4.5 \times 10^{-15}$, against $(5.13 \pm 0.51) \times 10^{-15}$. The row prints "agrees", $1.2\sigma$, because
  the bound is wider than the shift. It holds the weak field'$s 4.9169 \times 10^{-15}$ as well as zero. So the flat
  model's range cannot decide, and the row is no test. The weak field plays no part in that width. Open: Tier 13b's
  audit, Sprint 20, narrows the scene's clock width until the row discriminates.
- Tier 15a's weak field: 2(Φ_top $- \Phi$_bottom)/$c^2 = 4.9169 \times 10^{-15}$, its range carrying the
  first-order bound $2 \times 1.5 \times 10^{-18}$. The verdict is "agrees", $0.42\sigma$.
- Pound and Rebka's ratio, $1.05 \pm 0.10$, against 1: "agrees", $0.5\sigma$. Pound and Snider's ratio,
  $0.9990 \pm 0.0076$ (Phys. Rev. 140, B788 (1965), from the abstract; the ± statistical, a systematic
  limit of 0.010 given apart), against 1: "agrees", $0.13\sigma$.

The model leaves out the Earth's rotation: at Harvard's latitude the centrifugal potential lowers
g h by about 0.2 percent, far inside the measurements' 10 and 0.8 percent.

[A GPS clock](preset:GPS_CLOCKS) is a satellite of 1 kg on a circular orbit at 26 561.75 km from the Earth's centre. The
planet's pull comes from the record ( $G M = 3.986004418 \times 10^{14}$ $m^3/s^2$). A ground clock on the surface, over
one day. The satellite stays on the orbit to within 1.0 km (the step's error at 60 s) and turns 2.0055 times.

- Tier 13b's speed alone gives the following, with the ground clock turning on the equator as the reference. The first
  term is $8.345 \times 10^{-11}$ of the time. The ground's term is $1.2034 \times 10^{-12}$ less. The result is
  $7.109 \mu s a$ day, the satellite ahead. A clock held still in space, which does not turn, gives $7.21 \mu s$.
- Tier 15a's height and speeds give the following, from the path integrals, with the ground clock on the equator at
  Ashby'$s a_1 = 6$ 378 137 m, turning at $\omega_E a_1 = 465.1$ m/s. The net is $4.46096 \times 10^{-10}$,
  $38.543 \mu s a$ day ahead. The range is proven $(M = 0)$ and holds the rounding alone. The height's share is
  $5.28378 \times 10^{-10}$, $45.652 \mu s a$ day. The satellite's speed takes $7.213 \mu s$. The ground clock's speed
  gives back $0.104 \mu s$.
- Ashby's rate offset (Living Rev. Relativ. 6, 1 (2003), equation 35) is $4.4647 \times 10^{-10}$, $38.575 \mu s a$ day,
  set against a clock on the geoid. The 15a net is $0.032 \mu s a$ day short of it, $3.75 \times 10^{-13}$. This is the
  Earth's quadrupole term in Ashby's geoid potential, $3.764 \times 10^{-13}$ (equation 18). The point mass of A15a.2
  leaves it out.

  The difference is a missing term. Ashby prints his 4.4647 to $5 \times 10^{-15}$, and its rounding is 75 times
  smaller. The orbit's eccentricity adds a periodic term with no daily mean.

  The Sagnac correction applies to signals between clocks and leaves their rates alone. Ashby's figure carries no
  uncertainty, so the verdict is "undecided".

## Assumptions

| Id | Assumption | Enforced by |
|---|---|---|
| A15a.1 | The weak field: $\Phi/c^2$ inside (-1/2, 1/2) | `metric.weak_field_ratio`, `metric.metric_components`, `schwarzschild.schwarzschild_rate` |
| A15a.2 | The source is a fixed mass at the origin | `metric.newtonian_potential` |
| A15a.3 | The first-order expansion, with its truncation bound | `clocks.rate_truncation`, `clocks.clock_rate_shift`, `clocks.clock_rate_ratio_bound` |
| A15a.4 | The path integral's truncation is proven from a curvature bound, or else estimated | `clocks.proper_time_along` |

### Re-openings

1. A13.16 re-opened (2026-10-16, owner's item 112, decided by the coordinator under item 94). The weak field relaxes
   Tier 13b's refusal of a planet's pull in a relativistic scene. `Scene.planet_refusal` checks A15a.1 (|GM/(rc²)| below
   one half) and A15a.3 (the next order (GM/(rc²))² does not surely pass the model tolerance). `Scene.set_planet`
   carries that next order as the planet's model error. The logged re-opening, its tests and the strong-field refusal
   are in `docs/notes/tier_notes/tier13b.md`, "Re-openings", item 2.

## Literature

Einstein, "Über das Relativitätsprinzip und die aus demselben gezogenen Folgerungen", Jahrbuch der Radioaktivität und
Elektronik 4, 411 (1907), the equivalence principle. Einstein, "Über den Einfluß der Schwerkraft auf die Ausbreitung des
Lichtes", Annalen der Physik 35, 898 (1911), the clock rate and the shift. Einstein, "Die Grundlage der allgemeinen
Relativitätstheorie", Annalen der Physik 49, 769 (1916), section 22. Pound and Rebka, Phys. Rev.

Lett. 4, 337 (1960), through J. Mester, "Experimental tests of general relativity", IHP lecture (2006), and
arXiv:2604.23250. Pound and Snider, Phys. Rev. 140, B788 (1965), its abstract; Ashby, Living Rev. Relativ. 6, 1 (2003),
equations 18 and 35.
