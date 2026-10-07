# Tier 12: statistical mechanics and thermodynamics

Boyle halved the air in his tube in 1662 and read twice the push. Tier 11a's box of charged discs has trajectories and nothing else: no call says what its temperature is, and no call turns the kicks its walls receive into a pressure. Tier 12 reads the motion of many bodies statistically. Temperature is the mean kinetic energy per quadratic term; pressure is the momentum the walls receive per unit time; entropy is the logarithm of a count of arrangements. The core of the tier, the gas of hard discs stepped from collision to collision, is derived in its own sections. This lesson begins where the gas's laws are put to work: in an engine.

## A gas stepped from collision to collision

Between meetings a disc flies straight: x(t) = x₀ + (t − t₀) v. Two discs of radii r₁ and r₂ meet when their centres are σ = r₁ + r₂ apart. Write Δx and Δv for the second disc's place and velocity less the first's at one moment. The gap squared is |Δx + t Δv|² = σ², a quadratic in t:

  |Δv|² t² + 2 b t + c = 0,  b = Δx · Δv,  c = |Δx|² − σ².

They meet only if they close (b < 0) and the discriminant D = b² − |Δv|² c is positive. The earlier root is t = (−b − √D)/|Δv|². For two discs a hair's breadth apart, −b and √D agree to many digits, and their difference loses them. Multiplying above and below by (−b + √D) gives the same root as

  t = c / (−b + √D),

a sum of two positive numbers, which keeps its digits (A12.3). The engine computes every such moment with Tier 0's ranges, and decides "meets" or "misses" only where the ranges decide it (A12.4). Two argon-like discs 10 nm apart, closing head on at 600 m/s, meet when 9.66 nm has closed: at 16.1 ps, inside the range the gas proves.

At each meeting the discs leave by Tier 4's elastic collision along their line of centres, the very function (A12.3). The gas keeps every disc's next event in a heap, earliest first, and finds neighbours in a grid of cells at least a diameter wide, each crossing of a cell's edge an event of its own (A12.14). The ranges grow at each meeting, by a factor near twice the free path over the diameter, about 28 at a packing of 0.02, so a disc's place stays proven for some ten meetings; from its first undecided event the disc runs on in binary64, counted as lost (A12.5, A12.27). The energy is kept by every event, so the temperature stays proven when every place is lost.

## Temperature is shared energy

A disc in a plane has two axes, and in equilibrium each axis holds the same mean energy, ½ k T (A12.1). For N discs of total kinetic energy E,

  T = 2E / (d N k),

with d = 2 in a plane and 3 in space, and k = 1.380649 × 10⁻²³ J/K exactly, the SI's definition since 2019 (A12.11). The kelvin is a fifth base dimension of Tier 0. For argon, m = 6.6335 × 10⁻²⁶ kg, a disc whose energy is k T at 273.15 K moves at √(2kT/m) = 337.198 m/s.

## Pressure is momentum delivered

A disc of mass m that meets a specular wall with speed v_n along its normal leaves with −v_n: the wall receives 2 m v_n. The pressure is the sum of these kicks per second per unit size of wall (A12.2). A disc's centre stays a radius from each wall, so the centres move in a box L − 2r a side; for a gas of discs that never meet, each disc strikes a wall at intervals 2(L − 2r)/|v_x|, and the force on the wall sums to N k T / (L − 2r). Read over that reach, P V = N k T holds exactly, with V the box the centres reach (A12.33).

Discs that meet push one another apart, and the walls receive the extra. The virial theorem counts it from the meetings themselves: each meeting adds σ |J| to a sum, and over a time τ

  P V = N k T + Σ σ |J| / (d τ).

The ratio Z = P V/(N k T) is the gas's compressibility factor. For hard discs Z = 1 + 2η + O(η²), η = N π r²/V the covered share; Henderson's (1 + η²/8)/(1 − η)² is the estimate beyond (A12.19). [The ideal gas law as a dilute limit](preset:IDEAL_GAS_LAW) reads Z = 1.1091 ± 0.0056 at η = 0.0524 beside Henderson's 1.1140, and 1.0120 ± 0.0184 at η = 0.0051, where the ideal 1 also agrees. The walls and the virial give the same Z, run by run.

[Boyle's air halved and quartered](preset:BOYLES_J_TUBE) runs five tubes of 200 discs at 288.15 K, of 48, 36, 24, 16 and 12 spaces. The pressure at 12 spaces is 4.058 ± 0.08 times that at 48, beside the calculator's 4.072. Boyle printed no uncertainty; his 25 readings scatter about his own hypothesis by 0.36% each, one or two sixteenths of an inch, and with that scatter as their sigma each of the five rows agrees with the hard discs, their one constant fitted (docs/DATA.md).

### Discs crowd the walls

At η = 0.05 the walls' Z and Henderson's agree. At η = 0.46 they do not: 100 discs covering 0.400 of a box 4.76 nm across read Z = 2.886 ± 0.024 on N/V, with V the box the centres reach, 28 standard errors below Henderson's 3.572 at that η. Four causes could make the gap, and the runs below settle each.

A fault in the code: a packing fraction on the wrong area, a wall's impulse counted wrong, a window too short, a lattice not relaxed. The walls' pressure and the virial theorem's agree run by run (2.886 and 2.890 here), and they are two separate counts, one from the kicks on the walls and one from the meetings; a fault in either would part them. Each run settles 20 to 50 meetings per disc before its window opens, from random sequential addition (A12.23), which starts the discs with no lattice to relax, and the readings' block averages reach their plateau (A12.6). The area is the right one for the ideal gas, where P V = N k T holds exactly on the reach (A12.33).

Henderson's model error (A12.19). The virial series of hard discs is known to its tenth coefficient and estimated to its eighteenth (N. Clisby and B. M. McCoy, 2006, as tabulated by J. Tian, Y. Gui and A. Mulero, 2016, arXiv:1606.07180). Summed, with the coefficients past B₁₈ continued along their line, it gives the size of Henderson's error, an estimate: 0.001% at η 0.05, 0.003% at 0.2, 0.14% at 0.4, 0.21% at 0.43 and 0.46% at 0.5. J. Kolafa and M. Rottner simulated 4000 to 50000 discs in periodic boxes (Mol. Phys. 104, 3435, 2006); an equation of state built on the eighteen coefficients meets their Z to 1.7 × 10⁻³ % on average at reduced densities 0.4 to 0.75, η 0.31 to 0.59 (Tian, Gui and Mulero). Henderson's error is too small by a factor of 40 or more.

Finite N in a box without walls. Kolafa and Rottner correct their periodic runs for the size of the system, an effect of order 1/N. The gap measured here scales otherwise: at η 0.4 of the box the share of discs missing from the middle is 0.0889 ± 0.0060 with 100 discs and 0.0424 ± 0.0031 with 400, a ratio of 2.1 ± 0.2, where 1/N gives 4 and the walls' length against the area, 1/√N, gives 2.

The walls themselves. A disc at height z above the plane its centres reach has, on the wall's side, a cap of its excluded disc (radius σ) where no other centre can stand, so its neighbours strike it more often from the side away from the wall, and the density near the wall rises. To first order in the density it is ρ (1 + ρ A_out(z)), A_out(z) the cap's area; at the wall, z = 0, the cap is half the excluded disc and the density is ρ (1 + 2η), which by the contact theorem P = k T ρ(contact) (D. Henderson, L. Blum and J. L. Lebowitz, 1979) gives back Z = 1 + 2η. The excess the wall holds per metre is

  Γ = ρ² ∫₀^σ A_out(z) dz = (2/3) ρ² σ³,

the first moment of a half-disc of radius σ, (π/4) ρ² σ⁴ per square metre in space for a half-ball (A. Bellemans, 1962, for the expansion near a wall). Counting the discs, N = ρ_b V + Γ × (the walls' length), so the middle, the gas Henderson's Z describes, is thinner than N/V by the share

  s = (2/3) ρ σ³ Σ 2/L'_k = (32 / 3π) η σ / L' in a square box,

with L' the side the centres reach (A12.35). The share is of order η σ/L', and σ/L' ∝ 1/√N: the walls' length against the area. A Z read on N/V then reads (1 − s) Z(η (1 − s)), below Henderson's Z at N/V by roughly s (1 + d ln Z/d ln η).

Runs at four packings and two counts settle it. Each counts the centres in the middle of the box, four diameters in from each wall, every 0.1 to 4 ps, and block-averages the count (A12.6). Columns: η on N/L'²; Z on N/V with its standard error, against Henderson's Z there; s to first order against the share the middle's count measures; the middle's packing; P/(ρ k T) at the middle's density, its error joining the pressure's and the density's through Z + η Z', against Henderson's there.

| η of the box | N | η on N/L'² | Z on N/V | Henderson | gap, σ | s, first order | s, counted | η, middle | P/(ρ k T), middle | Henderson | gap, σ |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 0.05 | 100 | 0.0526 | 1.111 ± 0.012 | 1.115 | −0.3 | 0.0046 | 0.0044 ± 0.0049 | 0.0524 ± 0.0003 | 1.115 ± 0.014 | 1.114 | +0.1 |
| 0.05 | 400 | 0.0513 | 1.110 ± 0.018 | 1.111 | −0.1 | 0.0022 | 0.0045 ± 0.0021 | 0.0511 ± 0.0001 | 1.115 ± 0.018 | 1.111 | +0.2 |
| 0.20 | 100 | 0.2218 | 1.589 ± 0.017 | 1.662 | −4.3 | 0.0400 | 0.0359 ± 0.0065 | 0.2139 ± 0.0014 | 1.648 ± 0.025 | 1.627 | +0.8 |
| 0.20 | 400 | 0.2105 | 1.570 ± 0.028 | 1.613 | −1.5 | 0.0185 | 0.0197 ± 0.0034 | 0.2063 ± 0.0007 | 1.602 ± 0.030 | 1.596 | +0.2 |
| 0.40 | 100 | 0.4638 | 2.886 ± 0.024 | 3.572 | −28.4 | 0.1210 | 0.0889 ± 0.0060 | 0.4226 ± 0.0028 | 3.168 ± 0.057 | 3.066 | +1.8 |
| 0.40 | 400 | 0.4301 | 2.869 ± 0.041 | 3.151 | −6.8 | 0.0540 | 0.0424 ± 0.0031 | 0.4119 ± 0.0013 | 2.996 ± 0.049 | 2.953 | +0.9 |
| 0.45 | 400 | 0.4861 | 3.469 ± 0.065 | 3.898 | −6.7 | 0.0649 | 0.0475 ± 0.0034 | 0.4630 ± 0.0016 | 3.642 ± 0.076 | 3.561 | +1.1 |
| 0.47 | 100 | 0.5521 | 3.750 ± 0.030 | 5.175 | −46.9 | 0.1572 | 0.0959 ± 0.0081 | 0.4992 ± 0.0045 | 4.148 ± 0.118 | 4.111 | +0.3 |
| 0.47 | 400 | 0.5086 | 3.707 ± 0.075 | 4.275 | −7.6 | 0.0695 | 0.0430 ± 0.0032 | 0.4867 ± 0.0016 | 3.874 ± 0.087 | 3.908 | −0.4 |

Read on N/V, Z falls short of Henderson's by up to 47 standard errors, more with fewer discs and a denser gas. Read at the middle's density, all nine agree with Henderson's Z within 1.8 standard errors; the nine gaps sum to 5.0, 1.7 standard errors for the sum, so no offset is found at the 1% level of these runs. The counted share matches the first order at η 0.05 and 0.2 and is 0.6 to 0.8 of it at η 0.43 to 0.55, where the terms beyond the first weigh. The gap is the walls': a real effect of hard discs in a box with walls, of size s, about 4 to 10 % of the discs at η 0.4 to 0.5 with 100 to 400 of them.

The readings now give both comparisons (A12.35). On N/V, Z stands beside (1 − s) Z(η (1 − s)), and since s is an estimate its whole effect on Z is joined to the standard error as the comparison's range: the 400-disc run at η 0.43 reads 2.866 ± 0.017 beside 2.744 with a range of ± 0.406. With snapshots, the middle's packing and P/(ρ k T) there stand beside Henderson's Z with a range from the run alone. [Discs crowd the walls of a dense gas](preset:CROWDED_WALLS) runs 100 and 400 discs covering 0.400 of their boxes: at 0.3 ns the middles hold 0.4303 ± 0.0036 and 0.4126 ± 0.0015, and P/(ρ k T) = 3.137 ± 0.070 and 2.986 ± 0.032 agree with Henderson's 3.152 and 2.960.

## Why Maxwell and Boltzmann

Start every disc at one speed. Each meeting keeps momentum and energy, and shares the energy anew between two discs. If every arrangement of the discs with the same total energy is equally likely (A12.9), the share one disc holds is a slice of a sphere in the space of all velocities, and its speed has the cumulative

  P(v < V) = 1 − (1 − m V²/2E)^(N−1)

in a plane. As N grows this tends to Maxwell and Boltzmann's 1 − e^(−m V²/2kT). [One speed becomes a spread of speeds](preset:MAXWELL_BOLTZMANN_FROM_ONE_SPEED) starts 400 discs at 337.198 m/s. By 0.3 ns, 20 meetings per disc, 2000 speeds from snapshots 48 ps apart give χ² = 22.98 at 20 degrees of freedom against the shell and 22.72 against Maxwell and Boltzmann: both agree, below the 42.08 that marks 3σ (A12.7, A12.8).

Miller and Kusch measured the speeds of thallium atoms leaving an oven through a narrow aperture, behind a selector of helical slots, and found "very good" agreement with a Maxwellian oven (R. C. Miller and P. Kusch, *Phys. Rev.* 99, 1314 (1955)). The atoms through the aperture carry the flux, weighted by v, and those through the selector a further factor v, so in space their density goes as v⁴ e^(−m v²/2kT), with its peak at √(4kT/m). [Atoms leaving an oven through a hole](preset:MILLER_KUSCH_BEAM) runs 400 thallium atoms between walls at 870 K with an opening 8 nm square, narrower than the 40 nm free path: by 2 ns the 283 atoms that left agree with the flux, v³ e^(−m v²/2kT) (χ² = 9.96 at 10 degrees), and disagree with the spread inside (χ² = 52.09). The next section sets the beam beside Miller and Kusch's measured points.

### Miller and Kusch's beam, 1955

The figure of 1955 shows the intensity of a thallium beam against speed behind the selector, two runs, 97 and 99, with the speed in units V of the speed of the intensity maximum and the intensity scaled to 20 at V = 1. The paper (R. C. Miller and P. Kusch, *Phys. Rev.* 99, 1314 (1955)) could not be read; the points are digitised from a scan of its figure in a secondary source (P. J. Llanos, J. K. Miller and G. R. Hintz, arXiv:1312.0166, Figure 6, top): 24 circles for run 99 and 27 triangles for run 97, read at the pixels of the scan with the axes calibrated on the printed grid. The reading error is a stated maximum, 0.010 in V and 0.10 in intensity (3 pixels), so σ = a/√3. The copy read has no error bars; the sigma of each point is the scatter of the 51 about a smooth curve (a polynomial of degree 6 in V − 1, s = 0.198 with 44 degrees of freedom) with the reading error added in quadrature, from 0.21 to 0.32. A sigma found from scatter tests no model fitted to the same points; the smooth curve is no theory of the beam, so the beam's curves can be tested against it (docs/DATA.md, rule 3). The oven temperatures, the slit and rotor dimensions and the paper's own error bars are unread and left out (docs/sources/TO_READ.md); the figures of 870 K and 944 K the plan carried are unverified.

The selector passes a window of speeds that widens as the speed it selects, a constant fractional resolution (A12.39). The atoms through a slit narrower than the free path carry the flux, v³ e^(−m v²/2kT); the selector adds a factor of v. In units of the maximum the oven's temperature drops out, and the curve behind the selector is

  I(V) = 20 V⁴ e^(2(1 − V²)),

against 20 V³ e^(3(1 − V²)/2) for the flux alone (A12.40). `distributions.effusion_density` is the density of speeds, the derivative of `effusion`'s cumulative, with the selector's factor as an option, and `distributions.knudsen` refuses a slit as wide as the free path. [Thallium atoms through a slit, beside Miller and Kusch](preset:MILLER_KUSCH_1955) runs 400 thallium atoms at 870 K (chosen) with a slit 4 nm wide in a free path of 38.1 nm: by 2 ns the 271 atoms that left agree with the flux (χ² = 21.29 at 10 degrees of freedom) and disagree with the spread inside (χ² = 76.09). Set beside seven points of run 99, the v⁴ curve lies within 2.03 standard uncertainties of each, at V = 0.484 to 1.781; the v³ curve is beyond 5σ at five of them, 8.38σ at V = 0.484. Over all 51 points none lies beyond 3σ of the v⁴ curve (rms difference 0.30, 1.5% of the maximum); 35 lie beyond 3σ of v³ (rms 1.52).

The agreement is close and not exact. Averaged over the 20 points below V = 0.9 the data lie 0.26 under the v⁴ curve, and over the 21 above V = 1.2, 0.27 over it. Miller and Kusch say as much of their own figure, in the words the secondary source quotes: "the largest discrepancies occur on the high velocity side of the maximum, where there is a small excess of atoms in the experimental distribution. It should be noted that the experimental points could be plotted with the high velocity side matched to the theoretical curve. The intensities at the maximum velocity would no longer coincide and the experimental distribution would then appear to be deficient of atoms on the low velocity side." The abstract adds that the agreement with a Maxwellian oven and an ideal aperture is "very good". No source read attributes a deviation to collisions near the slit, and the paper's own account of the cause of the departure is unread (docs/sources/TO_READ.md); the run here has an ideal slit and none of it. The selector's factor of v is the assumption the data test: with it the shape holds to 1.5% of the maximum, without it the shape fails at 5σ.

## Engines

### The question

A steam engine burns coal, and some of the coal's heat leaves as work on a piston. In 1824 Sadi Carnot asked how much. His answer did not mention steam, coal, pistons or any mechanism: an engine between a source at T_h and a sink at T_c turns at most a share 1 − T_c/T_h of the heat it takes in into work. A coal plant whose steam reaches 565 °C and whose cooling water stands at 25 °C can convert at most 64 percent of its heat. West Thurrock, such a plant, converted 36 percent (Curzon and Ahlborn, 1975). Where do the other 28 percent go, and why can no engine pass 64?

### The first law along a leg

A gas of N molecules, each with f quadratic terms in its energy (f = 1 for a molecule moving along one axis, 3 for an atom in space, 5 for a molecule of air), holds U = (f/2) N k T and obeys P V = N k T. Here k = 1.380649 × 10⁻²³ J/K is Boltzmann's constant, exact since 2019, and V is a length, an area or a volume as the gas has 1, 2 or 3 axes. A leg of a cycle is quasi-static when it passes through equilibrium states, so that P and T are defined at every moment. Along such a leg the first law reads

    dU = dQ − P dV,

with dQ the heat taken in and P dV the work the gas does. Four legs follow from it (A12.71):

| Leg | Kept | Work done by the gas | Heat taken in | dS |
|---|---|---|---|---|
| isothermal | T | N k T ln(V₂/V₁) | the same | N k ln(V₂/V₁) |
| adiabatic | T V^(2/f) | (f/2) N k (T₁ − T₂) | 0 | 0 |
| isochoric | V | 0 | (f/2) N k (T₂ − T₁) | (f/2) N k ln(T₂/T₁) |
| isobaric | P | N k (T₂ − T₁) | (f/2 + 1) N k (T₂ − T₁) | (f/2 + 1) N k ln(T₂/T₁) |

The adiabat's rule comes from setting dQ = 0: (f/2) N k dT = −(N k T/V) dV, so (f/2) dT/T = −dV/V, and T V^(2/f) is constant. With γ = 1 + 2/f, the ratio of the heat capacities at fixed pressure and fixed volume, P V^γ is constant. A gas in one axis has γ = 3, argon in space 5/3, air 7/5.

The engine's functions `cycles.isothermal`, `adiabatic`, `isochoric` and `isobaric` return each leg's work, heat, dU and dS with proven ranges, and `Cycle` sums them (A12.72). The test `test_the_area_inside_each_cycle_is_its_net_work` integrates P dV around each cycle's path by the trapezoid rule over 16 000 points and finds the net work within a part in a million.

### Why Carnot's bound must be so

Suppose an engine E between the same two baths had an efficiency η_E above a reversible engine R's η_R. Run R backwards as a refrigerator: it takes work W from outside and delivers heat W/η_R to the hot bath. Let E take exactly that heat from the hot bath. E delivers η_E W/η_R > W of work, which pays for R and leaves η_E W/η_R − W over. The hot bath is unchanged; the cold bath has lost that much heat, all of it turned into work. Kelvin's statement of the second law forbids this: no cycle turns heat from one bath wholly into work. So no engine beats a reversible one, every reversible engine between two baths has the same efficiency, and it depends on the two temperatures alone.

The ideal gas finds its value. In Carnot's cycle the gas takes Q_h = N k T_h ln(V₂/V₁) on the hot isotherm and gives out Q_c = N k T_c ln(V₃/V₄) on the cold one. The two adiabats keep T V^(2/f), so V₃/V₂ = V₄/V₁ = (T_h/T_c)^(f/2), hence V₃/V₄ = V₂/V₁, and

    η = 1 − Q_c/Q_h = 1 − T_c/T_h.

The legs' entropy changes, N k ln(V₂/V₁) and −N k ln(V₃/V₄), cancel: Clausius's integral of dQ/T around a reversible cycle is zero. `Cycle.entropy_change()` proves it within its range for every f (the test `test_every_cycle_closes_and_its_efficiency_equals_its_closed_form`).

### An engine made of molecules

A quasi-static cycle is an idealization: its piston moves infinitely slowly. The scene's heat engine is a cylinder of argon atoms with a piston that moves at a finite speed (A12.73, A12.75). The atoms move along the cylinder's axis. At the piston, moving at u, an atom rebounds as from a moving mirror, v' = 2u − v, and does work ½ m (v² − v'²) on it. At the end wall it rebounds, or, if the wall is a bath, leaves with a velocity drawn at the bath's temperature. Each rebound's energy is booked as work or heat, so the first law is kept rebound by rebound: in [An engine made of molecules](preset:CARNOT_ENGINE) dU and Q − W both read 1.116090336 × 10⁻¹⁹ J after four turns and some 10⁶ rebounds, within a rounding bound of 1.1 × 10⁻²⁹ J.

Two equal atoms that meet on a line exchange velocities. The set of velocities after the meeting is the set before it, so a gas of point atoms on a line is the same with collisions and without, labels aside: the ideal gas with f = 1 (A12.74). On a slow stroke each atom keeps v L, an adiabatic invariant of a ball between two walls, so T L² is kept: the adiabat of γ = 3, from the molecules' own motion. The test `test_a_slow_stroke_keeps_t_l_squared_in_one_axis` halves the length at a thousandth of the thermal speed and reads the temperature multiplied by 4.00.

Between 600 K and 300 K, with the piston at 1.75 m/s, 0.7 percent of the atoms' thermal speed √(kT_c/m) = 250 m/s, the four turns average an efficiency of 0.477 ± 0.009, which agrees with Carnot's 0.5 at 2.55 standard errors. The atoms lag the bath: on the hot isotherm each atom loses 2mu v at every rebound from the receding piston, and the gas expands a little below 600 K; on the cold isotherm it is compressed a little above 300 K.

### Slow and fast

The lag grows with the piston's speed. [Slow is efficient, fast is powerful](preset:CARNOT_SLOW_AND_FAST) runs three engines of 400 atoms:

| Piston | Share of √(kT_c/m) | Turns | Efficiency | Power |
|---|---|---|---|---|
| 35 m/s | 14 percent | 75 | 0.276 ± 0.012 | 3.3 × 10⁻¹² W |
| 7 m/s | 2.8 percent | 15 | 0.437 ± 0.011 | 1.6 × 10⁻¹² W |
| 1.4 m/s | 0.56 percent | 3 | 0.497 ± 0.043 | 4.1 × 10⁻¹³ W |

Carnot's efficiency is reached in the limit of zero power. An engine that is paid for its power runs fast and wastes heat. Curzon and Ahlborn (1975) modelled an engine whose heat crosses finite conductances and found its efficiency at greatest power, 1 − √(T_c/T_h), 0.293 here.

### Engines against measured plants

[Three power stations and Carnot's bound](preset:POWER_STATIONS) sets Curzon and Ahlborn's Table I beside both formulas. The table prints no uncertainties; each efficiency's σ is estimated from the scatter about 1 − √(T_c/T_h), about 10 percent of the value, and labelled so (DATA.md, rule 3).

| Plant | T_c, T_h | Carnot | Observed | Separation from Carnot | Curzon–Ahlborn |
|---|---|---|---|---|---|
| West Thurrock, coal | 25 °C, 565 °C | 0.644 | 0.36 ± 0.036 | 7.86 σ, disagrees | 0.404 |
| CANDU, heavy-water reactor | 25 °C, 300 °C | 0.480 | 0.30 ± 0.030 | 5.97 σ, disagrees | 0.279 |
| Larderello, geothermal | 80 °C, 250 °C | 0.325 | 0.16 ± 0.016 | 10.26 σ, disagrees | 0.178 |

Carnot's figure is a ceiling: every plant lies below it, as the second law requires, and far below. The efficiency at greatest power describes all three within their scatter, with no parameter fitted; its σ is the scatter about it, so it cannot be tested by this table, and its residuals of −11, +8 and −10 percent show no trend with temperature.

### Stirling's regenerator and Otto's ratio

Carnot's argument says more: an engine reaches 1 − T_c/T_h only if every heat it takes in crosses at T_h and every heat it gives out crosses at T_c. [Stirling's engine without a regenerator](preset:STIRLING_ENGINE) joins its isotherms by heating and cooling at fixed volume. Its heating takes heat from the 600 K bath into gas at 300 K, and

    η = (T_h − T_c) ln r / (T_h ln r + (f/2)(T_h − T_c)) = 0.367

for r = 2 and f = 1. The molecules give 0.3665 ± 0.0049. Stirling's regenerator, a mesh that stores the heat of the cooling and gives it back in the heating, restores Carnot's 0.5: `cycles.stirling(..., regenerator=True)` counts that heat neither in nor out (A12.72).

[Otto's engine and its compression ratio](preset:OTTO_ENGINE) has no isotherm. Both adiabats multiply the temperatures by r^(γ−1), so η = 1 − r^(1−γ), whatever the temperatures. At r = 2 and γ = 3 that is 0.75, and the molecules give 0.74998 ± 0.0001, every turn within 0.0003 of it, although the heat each turn takes in varies by 13 percent: on a slow stroke every atom's energy is multiplied by r² and divided by r² again, whatever energy it carries. With air's γ = 1.4 the same ratio gives 0.24.

### A universe where molecules never meet

Collisions do more than scatter: they share energy among the axes. [A universe where molecules never meet](preset:ENGINE_WITHOUT_COLLISIONS) runs Carnot's cycle cut for argon in space, γ = 5/3, with atoms that pass through one another. The piston changes only the motion along its axis, so the adiabatic expansion by 2.83 cools that motion by a factor 8, to 75 K, and leaves the motion across the axis at 600 K. The baths then meet a gas far from their own temperatures. After its first turn the engine takes in about 8 × 10⁻¹⁸ J of work a turn and warms both baths: it has become a heater. In our universe a gas compressed along one axis shares the energy with the other axes within a few collision times; equipartition, and with it γ = 5/3 for argon and the closing of Carnot's cycle, is the collisions' work.

## Entropy counted

### The question

Carnot's bound rests on the second law, and the second law was first a statement about engines: heat does not flow by itself from cold to hot. Boltzmann read it as a statement about counting. A macrostate, such as "60 of the 100 quanta in the first solid", is made of many microstates, the arrangements that look the same from outside. The entropy is

    S = k ln W,

W the number of microstates. Why a logarithm, and why should W grow?

### Why entropy is a logarithm

Two independent systems with W₁ and W₂ arrangements have W₁ W₂ together. Entropy is meant to add, like energy, for two systems side by side; the logarithm is the function that turns the product into a sum, ln(W₁W₂) = ln W₁ + ln W₂. The factor k turns the count into joules per kelvin.

### Two solids that share their energy

Einstein's solid is N oscillators, each holding a whole number of quanta ε. The q quanta can be shared among them in Ω(N, q) = C(q + N − 1, q) ways (A12.77): the ways to place q dots and N − 1 bars in a row. Two solids of 300 and 200 oscillators sharing 100 quanta have C(599, 100) = 9.26 × 10¹¹⁵ arrangements. Suppose each is equally likely, which a run of random hops ensures: a hop and its reverse are offered with the same chance. Then the share of the time the first solid holds q_A quanta is Ω_A(q_A) Ω_B(100 − q_A) over the total.

[Two solids share their energy](preset:TWO_EINSTEIN_SOLIDS) starts with all 100 quanta in the first solid, ln W = 221.57. By tick 50 the first solid holds 63 and ln W = 264.28, within 0.14 of the peak 264.42 at q_A = 60; over the second half of the run q_A averages 60.96 ± 1.0. The peak has 4 × 10¹⁸ times the arrangements of the start. No rule pushes the quanta toward the second solid. The macrostate wanders, and spends its time where the arrangements are.

Temperature comes from the same count. Two solids exchanging energy settle where W_A W_B is largest, d ln W_A/dU_A = d ln W_B/dU_B; the quantity that becomes equal is 1/kT:

    1/T = dS/dU.

For the Einstein solid one more quantum multiplies Ω by (q + N)/(q + 1), so kT/ε = 1/ln((q + N)/(q + 1)). At the start the full solid reads 0.727 and the empty one 0.189; at the peak both read 0.56 to 0.57. Heat flows from hot to cold because that direction raises W.

[Every arrangement counted](preset:SMALL_SOLIDS_COUNTED) shrinks the solids to three oscillators each and six quanta, 462 arrangements in all, small enough to list. A run of 20 000 ticks gives q_A = 2.987 ± 0.12 against the exact 3, and the start, 28 of the 462 arrangements, recurs one tick in 17. With six quanta the second law is a weak tendency.

### Ehrenfest's urns: the tendency and its spread

[Ehrenfest's urns empty one into the other](preset:EHRENFEST_URNS): 100 numbered balls in urn A, each tick one drawn at random changes urn. The mean count obeys ⟨n(t)⟩ = 50 + 50 (1 − 2/N)^t, since a ball is drawn from the fuller urn more often; the run reads 81 at tick 25 beside the curve's 80.2, and settles about 50 with a spread of 4.60, beside the binomial's √N/2 = 5. Its entropy ln C(100, n) rises from 0 toward 66.78.

[Fluctuations shrink as one over root N](preset:FLUCTUATIONS_SHRINK) sets urns of 10, 100 and 1000 balls side by side. The share in urn A wanders by 1/(2√N): measured 15.6, 4.9 and 1.7 percent, beside 15.8, 5.0 and 1.6. For a mole, 6 × 10⁻¹³: thermodynamics is the limit in which the fluctuations are too small to see.

## The arrow of time

### Zermelo's objection: every state returns

Poincaré proved (1890) that a bounded mechanical system returns arbitrarily close to its start. Zermelo (1896) concluded that entropy must fall again. Kac (1947) found the time for Ehrenfest's urns exactly: a state recurs on average after the inverse of its share of the long run. All N balls in one urn is one placement in 2^N, so it recurs every 2^N ticks. [Every state returns](preset:EHRENFEST_RECURRENCE) runs 10 balls: in 20 000 ticks all ten were back 25 times, beside the 19.5 expected. With 100 balls the wait is 1.27 × 10³⁰ ticks; at a tick a nanosecond, the age of the universe sees a return with a chance of 3 × 10⁻⁴. Both Zermelo and Boltzmann were right: the state returns, and the second law holds for almost all of the time.

### Loschmidt's objection: run it backwards

Loschmidt (1876) pointed out that the laws of motion run backwards: reverse every velocity of a gas that has spread, and it gathers again, its entropy falling. Kac's ring (1956) makes the objection exact. 2000 balls on a ring of 2000 sites, all white; 200 of the edges marked; each tick every ball moves one site, and a ball that crosses a mark changes colour (A12.78). Boltzmann's way of counting takes a ball's chance of crossing a mark as μ = 0.1 whatever its colour, and gives a difference (black − white)/N of −0.8^t, falling to zero for ever.

[Kac's ring: an arrow, and its return](preset:KAC_RING) reads −0.800 at t = 1, as the count gives, −0.550 at t = 3 beside −0.512, and wanders within a few hundredths of zero from t = 20. At t = 2000 every ball has crossed each of the 200 marks once, an even number of changes: every ball is white again. [Kac's ring run backwards](preset:KAC_RING_BACKWARDS) turns every ball round at t = 100, its entropy within 0.2 of its largest value 1382.27; at t = 200 every ball is white, exactly.

The count fails because it forgets. After a few ticks a ball's colour depends on the marks it has crossed, and the marks it will cross next are the same marks the balls ahead of it crossed: colour and mark are correlated. Boltzmann's count throws the correlations away and gives the arrow; the exact motion keeps them and returns. For times short beside the recurrence the two agree, and the arrow is what we see. Its source is the start: all white is one arrangement in 2²⁰⁰⁰.

A ring of whole numbers can be reversed exactly. A gas of discs cannot. Each collision multiplies the uncertainty of a disc's direction by a factor near 28 in the core's dilute gas, so after about ten collisions a disc's place is no longer proven, and a reversal applied then does not return. The arrow of a real gas is the arrow of a special start, guarded by the impossibility of reversing every molecule to every digit.

## Liquid and vapour

### The question

The ideal gas of discs has a pressure at every volume and is one phase at every volume. Water boils, steam condenses, and in 1869 Thomas Andrews found that carbon dioxide above 30.92 °C cannot be liquefied by any pressure. What must a model of molecules hold to boil, and to have a temperature above which it cannot?

### Size and attraction

Van der Waals (1873) gave the molecules two properties. Each has a size, so N of them leave a volume V − N b to move in. Each attracts its neighbours weakly; a molecule about to strike the wall is pulled back by the others, and the pressure falls short of the ideal one by a term proportional to the density of the molecules pulling and of those pulled, a N²/V². Then (P + a N²/V²)(V − N b) = N k T. The attraction is a mean field: each molecule feels the average pull of all the others (A12.80).

The critical point is where an isotherm's slope and curvature vanish together. Solving dP/dV = 0 and d²P/dV² = 0 gives V_c = 3Nb, kT_c = 8a/27b, P_c = a/27b², and in units of these every van der Waals fluid obeys

    p = 8t/(3v − 1) − 3/v².

A single equation for every substance is the law of corresponding states, and every fluid has P_c V_c/(N k T_c) = 3/8.

### Maxwell's equal areas

Below t = 1 the isotherm has a loop. Between the spinodal points, where 4tv³ = (3v − 1)², the slope dp/dv is positive: squeezed, the fluid would push back less, and it is unstable. Maxwell (1875) drew a level line across the loop at the pressure that makes the areas above and below equal. The area is the integral of (p − p_line) dv, the difference in free energy between the two ends; equal areas give liquid and vapour the same free energy, so they coexist (A12.81). `van_der_waals.coexistence` finds the line by bisection on brackets whose ends are shown of opposite signs; at t = 0.9 it gives p = 0.64699835, v_l = 0.6034019 and v_g = 2.3488424, and a numerical integral of the loop between them vanishes to 10⁻⁹.

[A gas condensed on an isotherm](preset:VAN_DER_WAALS_ISOTHERM) compresses the fluid at t = 0.9 from 4 to 0.5 critical volumes. At 2.349 the first droplet forms; the pressure stays at 0.647 while the liquid share grows by the lever rule, (v_g − v)/(v_g − v_l), 0.057 at v = 2.25, 0.558 at 1.375; at 0.603 all is liquid, and the pressure climbs to 2.40 by v = 0.5.

[Andrews's continuity: gas to liquid without boiling](preset:CONTINUITY_OF_STATES) takes a second fluid round the critical point, heating it to 1.1 T_c, compressing it and cooling it again: it arrives at the same liquid state, p = 1.15957, with no boiling on the way. Liquid and vapour are one fluid, divided by a line of transitions that ends at the critical point. [The critical isotherm](preset:CRITICAL_ISOTHERM) passes through that end with a level inflection, p − 1 ≈ −(3/2)(v − 1)³: there the compressibility is infinite.

### Against carbon dioxide

[Carbon dioxide and van der Waals's equation](preset:ANDREWS_CARBON_DIOXIDE) fits a and b to Span and Wagner's T_c = 304.1282 ± 0.015 K and P_c = 7.3773 ± 0.0030 MPa (1996), and predicts the rest.

| Quantity | Van der Waals | Dieterici | Measured | Verdict |
|---|---|---|---|---|
| ρ_c | 342.4 kg/m³ | 474.4 kg/m³ | 467.6 ± 0.6 kg/m³ | 208.7 σ and 11.3 σ: both disagree |
| Z_c = P_c V_c/(R T_c) | 3/8 = 0.375 | 2/e² = 0.2707 | 0.2746 | |
| vapour pressure at 0 °C | 4.731 MPa | | 3.4851 MPa | undecided: no uncertainty printed |
| at 10 °C | 5.508 MPa | | 4.5022 MPa | undecided |
| at 20 °C | 6.358 MPa | | 5.7291 MPa | undecided |

Van der Waals's equation has the right shape and the wrong numbers, and its errors are those of every mean field. Near the critical point the molecules' correlations reach across the fluid; the mean field ignores them, and gives the coexistence curve's exponent β = 1/2 where fluids show about 0.33, as it gives the Ising model β = 1/2 where magnets in a plane show 1/8. Andrews's own 30.92 °C lies 0.06 K below the modern value.

## Maxwell's demon and the price of a bit

### The question

In 1867 Maxwell imagined a being at a door between two boxes of gas who lets only fast molecules pass one way and slow ones the other. One box heats, the other cools, and the demon spends no work. The second law, Maxwell concluded, is a statistical truth about beings who cannot see molecules. Can a demon that can see them beat it?

### Szilard's engine

Szilard (1929) reduced the demon to one molecule and one bit. A molecule at T is in a cylinder of length L; the demon slides a partition into the middle and looks which half the molecule is in. The partition then serves as a piston on the empty side, and the molecule, kept at T by the bath at the end wall, pushes it out to L. For one molecule ⟨P⟩ L = k T, so a slow stroke yields W = k T ln 2, taken as heat from the bath. Turn after turn the engine turns the heat of one bath into work.

[Szilard's engine and the price of a bit](preset:SZILARD_ENGINE) runs it with an argon atom at 300 K, k T ln 2 = 2.871 × 10⁻²¹ J, the partition at 0.5 m/s, each stroke the piston gas's, booked rebound by rebound (A12.73, A12.83). Over 1000 turns the work averages 0.994 ± 0.005 k T ln 2.

### Landauer's cost of forgetting

The demon must record which side it saw before it acts, and its memory is finite; to look again it must reset the record. Landauer (1961) showed that erasing a bit, making a record that could be 0 or 1 into one that is 0, gives at least k T ln 2 of heat to the surroundings. The engine's memory is a second one-molecule cylinder: to erase it, its partition is lifted and the molecule squeezed into the left half against the bath, which costs k T ln 2 on a slow stroke. The scene's erasures average 1.013 ± 0.005 k T ln 2, and the net work of a turn, −0.019 ± 0.007 k T ln 2, agrees with zero. Bennett (1982) completed the argument: measurement can be done without cost, and the price of the demon is the erasure. Bérut and colleagues (2012) measured the heat of erasing one bit in a colloidal bead held in a double-well trap and found it approach k T ln 2 for slow erasures.

### A universe with free memory

[A demon who never forgets](preset:DEMON_WHO_NEVER_FORGETS) skips the erasure. Its 1000 turns draw 0.996 ± 0.005 k T ln 2 each from a single bath: the second law broken, on the books of heat and work. The entropy has not vanished. The bath lost 1000 k ln 2 of entropy, and the memory gained a record with 2¹⁰⁰⁰ possible contents, an entropy of 1000 k ln 2. A universe in which records cost nothing to erase has no second law; ours has one because a finite memory must forget.

[Szilard's engine in a hurry](preset:SZILARD_IN_A_HURRY) moves the partitions at 2.5 and 25 m/s. The work falls to 0.884 and 0.602 k T ln 2 and the erasure rises to 1.026 and 1.335: k T ln 2 is a bound reached slowly, as Carnot's efficiency is.

## Reference

### Assumptions

| Id | Statement |
|---|---|
| A12.1 | Temperature is the mean kinetic energy per axis |
| A12.2 | Pressure is momentum delivered to a wall |
| A12.3 | Smooth hard discs and spheres |
| A12.4 | Events in time order, each decided on its ranges |
| A12.5 | A place is proven until its first undecided event |
| A12.6 | An average over a run is a statistic |
| A12.7 | A statistical verdict at 3 and 5 sigma |
| A12.8 | The chi-squared test |
| A12.9 | Equal a-priori probability and molecular chaos |
| A12.11 | The kelvin and an exact Boltzmann constant |
| A12.14 | Neighbours by a grid of cells |
| A12.17 | A thermal wall re-emits at its temperature |
| A12.18 | The engine draws nothing at random |
| A12.19 | Equations of state and kinetic formulas are estimates |
| A12.23 | A gas starts from its seed |
| A12.26 | A gas keeps the scene's clock |
| A12.27 | Binary64 past the horizon of proof |
| A12.28 | Readings say proven or statistical |
| A12.30 | A gas fills a plane or space |
| A12.31 | A wall that keeps the speed (a universe bent) |
| A12.32 | Restitution in a gas (a universe bent) |
| A12.33 | The box the centres reach |
| A12.34 | A hole in the box lets a disc out |
| A12.35 | Discs crowd the walls of a dense gas |
| A12.39 | An opening narrower than the free path samples the flux |
| A12.40 | A figure of arbitrary scale is set beside a theory in its own units |
| A12.71 | Quasi-static processes of an ideal gas: P V = N k T, U = (f/2) N k T, the first law along each leg |
| A12.72 | A cycle closes; its efficiency is its net work over the heat taken in; a regenerator's heat is counted neither in nor out |
| A12.73 | Molecules, a moving piston and a bath: v' = 2u − v at the piston, a velocity drawn at the bath, the books kept rebound by rebound |
| A12.74 | A gas of one axis is ideal; across the axis, molecules that never meet |
| A12.75 | A heat engine on the scene's clock: its legs, its baths, its piston's speed |
| A12.76 | An engine's efficiency is a statistic of its turns |
| A12.77 | Counted systems visit every arrangement equally often: Einstein's solids and Ehrenfest's urns |
| A12.78 | Kac's ring is deterministic and reversible, and returns after N or 2N ticks |
| A12.79 | A counted system on the scene's clock: its ticks, its record, its averages |
| A12.80 | Van der Waals's fluid: a size and a mean-field attraction, v above 1/3 |
| A12.81 | Maxwell's equal areas, by bisection on proven brackets; the lever rule |
| A12.82 | A fluid on the scene's clock: a quasi-static path of legs in (t, v) |
| A12.83 | Szilard's engine and Landauer's erasure, both strokes the piston gas's |
| A12.84 | A demon on the scene's clock, read turn by turn |

### Concept to code

| Concept | Code |
|---|---|
| a gas of hard discs or spheres, stepped event by event | `engine/tier12_thermodynamics/gas.py`: `Disc`, `HardDiscGas`; `meeting.py`, `heap.py`, `cells.py`, `walls.py` |
| temperature and pressure | `engine/tier12_thermodynamics/diagnostics.py`: `temperature`, `pressure`, `virial_pressure`; `HardDiscGas.pressure`, `volume` |
| the spread of speeds and the chi-squared test | `distributions.py`: `maxwell_boltzmann`, `shell_marginal`, `effusion`, `effusion_density`, `knudsen`, `speed_test`; `statistics.py` |
| a gas in the scene, its readings | `simulation/gases.py`: `Scene.add_gas`, `set_gas_hole`; `simulation/gas_readings.py` |
| Boyle's table | `simulation/datasets/thermal.py`: `THERMAL` |
| a quasi-static leg | `engine/tier12_thermodynamics/cycles.py`: `isothermal`, `adiabatic`, `isochoric`, `isobaric` |
| a cycle, its efficiency | `cycles.Cycle`, `carnot`, `otto`, `stirling`, `diesel`, `carnot_efficiency`, `curzon_ahlborn` |
| molecules and a piston | `engine/tier12_thermodynamics/piston.py`: `PistonGas` |
| an engine in the scene | `simulation/engines.py`: `Scene.add_heat_engine` |
| its readings | `simulation/system_readings.py`: `heat_engine`, `velocity_histogram` |
| the plants | `simulation/datasets/engines.py`: `ENGINES` |
| Ω(N, q), S = k ln W, 1/T = dS/dU | `engine/tier12_thermodynamics/counting.py`: `einstein_multiplicity`, `pair_table`, `solid_temperature` |
| hops, urns, a ring | `counting.EinsteinPair`, `Urns`, `KacRing`, `mean_recurrence`, `kac_prediction` |
| counted systems in the scene | `simulation/counted.py`: `add_einstein_solids`, `add_urns`, `add_kac_ring`, `reverse_ring` |
| van der Waals, Maxwell's line | `engine/tier12_thermodynamics/van_der_waals.py`: `pressure`, `spinodal`, `coexistence`, `liquid_share`, `constants` |
| a fluid in the scene | `simulation/fluids.py`: `add_van_der_waals`; `system_readings.fluid` |
| carbon dioxide | `simulation/datasets/carbon_dioxide.py`: `CARBON_DIOXIDE` |
| Szilard's engine, Landauer's erasure | `simulation/demon.py`: `add_szilard_engine`; `system_readings.szilard` |

### Literature

- MIT 8.333 Statistical Mechanics I (Kardar), Lec. 1 to 2: the laws of thermodynamics, Carnot engines, Clausius's theorem.
- Stanford Statistical Mechanics (Susskind), Lec. 1 (entropy and the conservation of information), Lec. 4 (entropy and the second law), Lec. 7 (entropy against reversibility).
- MIT 8.333 Statistical Mechanics I (Kardar), Lec. 7 (the H-theorem, Loschmidt's and Zermelo's objections).
- P. and T. Ehrenfest, *Physikalische Zeitschrift* 8, 311 (1907); M. Kac, *Bulletin of the American Mathematical Society* 53, 1002 (1947), and *Probability and Related Topics in Physical Sciences* (1959), chapter III.
- D. V. Schroeder, *An Introduction to Thermal Physics* (2000), chapters 2 and 3: the Einstein solid counted.
- MIT 8.333 Statistical Mechanics I (Kardar), Lec. 4: the van der Waals equation and Maxwell's construction.
- L. Szilard, *Zeitschrift für Physik* 53, 840 (1929); R. Landauer, *IBM Journal of Research and Development* 5, 183 (1961); C. H. Bennett, *International Journal of Theoretical Physics* 21, 905 (1982); A. Bérut et al., *Nature* 483, 187 (2012).
- T. Andrews, *Philosophical Transactions of the Royal Society* 159, 575 (1869); J. D. van der Waals, thesis (Leiden, 1873); R. Span and W. Wagner, *Journal of Physical and Chemical Reference Data* 25, 1509 (1996).
- S. Carnot, *Réflexions sur la puissance motrice du feu* (1824); R. Clausius, *Annalen der Physik* 93, 481 (1854).
- F. L. Curzon and B. Ahlborn, *American Journal of Physics* 43, 22 (1975).
- B. J. Alder and T. E. Wainwright, *J. Chem. Phys.* 31, 459 (1959); D. Henderson, *Mol. Phys.* 30, 971 (1975); H. Flyvbjerg and H. G. Petersen, *J. Chem. Phys.* 91, 461 (1989).
- MIT 8.333 Statistical Mechanics I (Kardar), Lec. 7 to 9: kinetic theory, the Boltzmann equation, the virial expansion.
- A. Bellemans, Physica 28, 617 (1962): the density near a wall as a cluster expansion; D. Henderson, L. Blum and J. L. Lebowitz, J. Electroanal. Chem. 102, 315 (1979): the contact theorem; N. Clisby and B. M. McCoy, J. Stat. Phys. 122, 15 (2006); J. Kolafa and M. Rottner, Mol. Phys. 104, 3435 (2006); J. Tian, Y. Gui and A. Mulero, arXiv:1606.07180 (2016), their Tables 1 and 2.
- R. C. Miller and P. Kusch, *Phys. Rev.* 99, 1314 (1955), through its figure as reproduced in P. J. Llanos, J. K. Miller and G. R. Hintz, arXiv:1312.0166 (2013), Figure 6 (a secondary source, digitised); MIT 8.333 (Kardar), Lec. 7: the flux through an opening.
