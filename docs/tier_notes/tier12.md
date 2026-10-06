# Tier 12: statistical mechanics and thermodynamics

Boyle halved the air in his tube in 1662 and read twice the push. Tier 11a's box of charged discs has trajectories and nothing else: no call says what its temperature is, and no call turns the kicks its walls receive into a pressure. Tier 12 reads the motion of many bodies statistically. Temperature is the mean kinetic energy per quadratic term; pressure is the momentum the walls receive per unit time; entropy is the logarithm of a count of arrangements. This part of the lesson is the core: a gas of hard discs stepped from collision to collision, and the three readings it first gives, temperature, pressure and the spread of speeds.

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

## Why Maxwell and Boltzmann

Start every disc at one speed. Each meeting keeps momentum and energy, and shares the energy anew between two discs. If every arrangement of the discs with the same total energy is equally likely (A12.9), the share one disc holds is a slice of a sphere in the space of all velocities, and its speed has the cumulative

  P(v < V) = 1 − (1 − m V²/2E)^(N−1)

in a plane. As N grows this tends to Maxwell and Boltzmann's 1 − e^(−m V²/2kT). [One speed becomes a spread of speeds](preset:MAXWELL_BOLTZMANN_FROM_ONE_SPEED) starts 400 discs at 337.198 m/s. By 0.3 ns, 20 meetings per disc, 2000 speeds from snapshots 48 ps apart give χ² = 22.98 at 20 degrees of freedom against the shell and 22.72 against Maxwell and Boltzmann: both agree, below the 42.08 that marks 3σ (A12.7, A12.8).

Miller and Kusch measured the speeds of thallium atoms leaving an oven through a narrow aperture, behind a selector of helical slots, and found "very good" agreement with a Maxwellian oven (R. C. Miller and P. Kusch, *Phys. Rev.* 99, 1314 (1955)). The atoms through the aperture carry the flux, weighted by v, and those through the selector a further factor v, so in space their density goes as v⁴ e^(−m v²/2kT), with its peak at √(4kT/m). [Atoms leaving an oven through a hole](preset:MILLER_KUSCH_BEAM) runs 400 thallium atoms between walls at 870 K with an opening 8 nm square, narrower than the 40 nm free path: by 2 ns the 283 atoms that left agree with the flux, v³ e^(−m v²/2kT) (χ² = 9.96 at 10 degrees), and disagree with the spread inside (χ² = 52.09). Miller and Kusch's data points are still to be read from the paper, so no comparison with them is drawn here.

## Assumptions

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

## Literature

M. Kardar, MIT 8.333, *Statistical Mechanics I*, lectures 7 to 9 (kinetic theory, the Boltzmann equation, the virial expansion); B. J. Alder and T. E. Wainwright, "Studies in molecular dynamics. I. General method", *J. Chem. Phys.* 31, 459 (1959); D. Henderson, *Mol. Phys.* 30, 971 (1975); H. Flyvbjerg and H. G. Petersen, "Error estimates on averages of correlated data", *J. Chem. Phys.* 91, 461 (1989).
