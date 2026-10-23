# Tier 12: statistical mechanics and thermodynamics

Boyle halved the air in his tube in 1662 and read twice the push. Tier 11a's box of charged discs has trajectories and nothing else: no call says what its temperature is, and no call turns the kicks its walls receive into a pressure. Tier 12 reads the motion of many bodies statistically. Temperature is the mean kinetic energy per quadratic term; pressure is the momentum the walls receive per unit time; entropy is the logarithm of a count of arrangements. The core of the tier, the gas of hard discs stepped from collision to collision, is derived in its own sections. This lesson begins where the gas's laws are put to work: in an engine.

## A gas stepped from collision to collision

Between meetings a disc flies straight: $x(t) = x_0 + (t - t_0) v$. Two discs of radii $r_1$ and $r_2$ meet when their centres are $\sigma = r_1 + r_2$ apart. Write $\Delta x$ and $\Delta v$ for the second disc's place and velocity less the first's at one moment. The gap squared is

$$
|\Delta x + t \Delta v|^2 = \sigma^2,
$$

a quadratic in t:


$$
|\Delta v|^2 t^2 + 2 b t + c = 0, b = \Delta x \cdot \Delta v, c = |\Delta x|^2 - \sigma^2.
$$


They meet only if they close (b < 0) and the discriminant $D = b^2 - |\Delta v|^2 c$ is positive. The earlier root is t = (−b − $\sqrt{D}$)/|Δv|². For two discs a hair's breadth apart, −b and $\sqrt{D}$ agree to many digits, and their difference loses them. Multiplying above and below by (−b + $\sqrt{D}$) gives the same root as


$$
t = c / (-b + √D),
$$


a sum of two positive numbers, which keeps its digits (A12.3). The engine computes every such moment with Tier 0's ranges, and decides "meets" or "misses" only where the ranges decide it (A12.4). Two argon-like discs 10 nm apart, closing head on at 600 m/s, meet when 9.66 nm has closed: at 16.1 ps, inside the range the gas proves.

At each meeting the discs leave by Tier 4's elastic collision along their line of centres, the very function (A12.3). The gas keeps every disc's next event in a heap, earliest first, and finds neighbours in a grid of cells at least a diameter wide, each crossing of a cell's edge an event of its own (A12.14). Every number the gas carries has a range, and a meeting magnifies it. An error $\delta$ in a disc's place shifts the point where it strikes its partner, and turns the line of centres by about $\delta/\sigma$, $\sigma$ the sum of the two radii. The relative velocity is reflected in the line of centres, so it turns by twice that, $2\delta/\sigma$, and over the next free flight $\ell$ the pair's relative place moves by about $2\ell \delta/\sigma$. With $\ell$ at the mean free path $\lambda = 1$/(2$\sqrt{2} n \sigma$), a meeting multiplies the error by about $2\lambda/\sigma$, the free path over the radius, 27.8 at a packing of

$$
0.02 (\lambda = 4.72 \mathrm{nm}, \sigma = 0.34 \mathrm{nm}).
$$

This is the defocusing of Sinai's billiards, where a beam reflected from a disc of radius R spreads by $1 + 2\ell/(R \cos \phi)$, and Krylov's estimate of 1950 for a gas. In a gas the error, once in two discs, goes on with whichever of them meets first, at twice one disc's rate, so the leading error grows by about $(2\lambda/\sigma)^2 = 770$ for each collision per disc. The reversals of [Loschmidt's gas run backwards](preset:REVERSED_GAS) measure $e^{(6.99 \pm 0.32)} = 1081$ for each collision per disc, the estimate 1.05 standard errors below. The fitted line starts at e^$-32.4 = 9 \times 10^{-15}$ of a diameter, a few roundings, and reaches a diameter after $32.4/6.99 = 4.6$ collisions per disc, the horizon of the gas. The ranges grow faster than the error they bound: half the places are lost by 2.4 collisions per disc, and 5 in 100 remain at 4.8. A range is also given up when it grows past the cells' margin, half a cell less a diameter: 0.895 nm, 2.6 diameters, in the core's gas of cells 2.13 nm wide. Within it, two discs whose cells are not neighbours stay at least a diameter apart for every place their ranges hold, so the neighbours searched are every disc the range could meet (A12.14). From its first undecided event a disc runs on in binary64, counted as lost with its reason, and every event chosen on its range is chosen again (A12.5, A12.27). The energy is kept by every event, so the temperature stays proven when every place is lost.

## Temperature is shared energy

A disc in a plane has two axes, and in equilibrium each axis holds the same mean energy, ½ k T (A12.1). For N discs of total kinetic energy E,


$$
T = 2E / (d N k),
$$


with $d = 2$ in a plane and 3 in space, and $k = 1.380649 \times 10^{-23}$ J/K exactly, the SI's definition since 2019 (A12.11). The kelvin is a fifth base dimension of Tier 0. For argon, $m = 6.6335 \times 10^{-26}$ kg, a disc whose energy is k T at 273.15 K moves at $\sqrt{2\mathrm{kT}/m} = 337.198$ m/s.

## Pressure is momentum delivered

A disc of mass m that meets a specular wall with speed $v_n$ along its normal leaves with −$v_n$: the wall receives 2 m $v_n$. The pressure is the sum of these kicks per second per unit size of wall (A12.2). A disc's centre stays a radius from each wall, so the centres move in a box L − 2r a side; for a gas of discs that never meet, each disc strikes a wall at intervals 2(L − 2r)/|$v_x$|, and the force on the wall sums to N k T / (L − 2r). Read over that reach, $P V = N k T$ holds exactly, with V the box the centres reach (A12.33).

Discs that meet push one another apart, and the walls receive the extra. The virial theorem counts it from the meetings themselves: each meeting adds $\sigma$ |J| to a sum, and over a time $\tau$


$$
P V = N k T + \Sigma \sigma |J| / (d \tau).
$$


The ratio $Z = P V/(N k T)$ is the gas's compressibility factor. For hard discs $Z = 1 + 2\eta + O(\eta^2)$, $\eta = N \pi r^2/V$ the covered share; Henderson'$s (1 + \eta^2/8)/(1 - \eta)^2$ is the estimate beyond (A12.19). [The ideal gas law as a dilute limit](preset:IDEAL_GAS_LAW) reads $Z = 1.1091 \pm 0.0056$ at $\eta = 0.0524$ beside Henderson's 1.1140, and $1.0120 \pm 0.0184$ at $\eta = 0.0051$, where the ideal 1 also agrees. The walls and the virial give the same Z, run by run.

[Boyle's air halved and quartered](preset:BOYLES_J_TUBE) runs five tubes of 200 discs at 288.15 K, of 48, 36, 24, 16 and 12 spaces. The pressure at 12 spaces is $4.058 \pm 0.08$ times that at 48, beside the calculator's 4.072. Boyle printed no uncertainty; his 25 readings scatter about his own hypothesis by 0.36% each, one or two sixteenths of an inch, and with that scatter as their sigma each of the five rows agrees with the hard discs, their one constant fitted (docs/guides/data.md).

### Discs crowd the walls

At $\eta = 0.05$ the walls' Z and Henderson's agree. At $\eta = 0.46$ they do not: 100 discs covering 0.400 of a box 4.76 nm across read $Z = 2.886 \pm 0.024$ on N/V, with V the box the centres reach, 28 standard errors below Henderson's 3.572 at that $\eta$. Four causes could make the gap, and the runs below settle each.

A fault in the code: a packing fraction on the wrong area, a wall's impulse counted wrong, a window too short, a lattice not relaxed. The walls' pressure and the virial theorem's agree run by run (2.886 and 2.890 here), and they are two separate counts, one from the kicks on the walls and one from the meetings; a fault in either would part them. Each run settles 20 to 50 meetings per disc before its window opens, from random sequential addition (A12.23), which starts the discs with no lattice to relax, and the readings' block averages reach their plateau (A12.6). The area is the right one for the ideal gas, where $P V = N k T$ holds exactly on the reach (A12.33).

Henderson's model error (A12.19). The virial series of hard discs is known to its tenth coefficient and estimated to its eighteenth (N. Clisby and B. M. McCoy, 2006, as tabulated by J. Tian, Y. Gui and A. Mulero, 2016, arXiv:1606.07180). Summed, with the coefficients past $B_{18}$ continued along their line, it gives the size of Henderson's error, an estimate: 0.001% at $\eta$ 0.05, 0.003% at 0.2, 0.14% at 0.4, 0.21% at 0.43 and 0.46% at 0.5. J. Kolafa and M. Rottner simulated 4000 to 50000 discs in periodic boxes (Mol. Phys. 104, 3435, 2006); an equation of state built on the eighteen coefficients meets their Z to $1.7 \times 10^{-3}$ % on average at reduced densities 0.4 to 0.75, $\eta$ 0.31 to 0.59 (Tian, Gui and Mulero). Henderson's error is too small by a factor of 40 or more.

Finite N in a box without walls. Kolafa and Rottner correct their periodic runs for the size of the system, an effect of order 1/N. The gap measured here scales otherwise: at $\eta$ 0.4 of the box the share of discs missing from the middle is $0.0889 \pm 0.0060$ with 100 discs and $0.0424 \pm 0.0031$ with 400, a ratio of $2.1 \pm 0.2$, where 1/N gives 4 and the walls' length against the area, 1/$\sqrt{N}$, gives 2.

The walls themselves. A disc at height z above the plane its centres reach has, on the wall's side, a cap of its excluded disc (radius $\sigma$) where no other centre can stand, so its neighbours strike it more often from the side away from the wall, and the density near the wall rises. To first order in the density it is $\rho$ (1 + ρ A_out(z)), A_out(z) the cap's area; at the wall, $z = 0$, the cap is half the excluded disc and the density is $\rho (1 + 2\eta)$, which by the contact theorem $P = k T \rho$(contact) (D. Henderson, L. Blum and J. L. Lebowitz, 1979) gives back $Z = 1 + 2\eta$. The excess the wall holds per metre is


$$
\Gamma = \rho^2 \int_0^{\sigma} A_{\text{out}}(z) \mathrm{dz} = (2/3) \rho^2 \sigma^3,
$$


the first moment of a half-disc of radius $\sigma$, $(\pi/4) \rho^2 \sigma^4$ per square metre in space for a half-ball (A. Bellemans, 1962, for the expansion near a wall). Counting the discs, $N = \rho_b V + \Gamma$ × (the walls' length), so the middle, the gas Henderson's Z describes, is thinner than N/V by the share


$$
s = (2/3) \rho \sigma^3 \Sigma 2/L'_k = (32 / 3\pi) \eta \sigma / L' \text{in} a \text{square} \text{box},
$$


with L' the side the centres reach (A12.35). The share is of order $\eta \sigma/L'$, and $\sigma/L' \propto 1$/$\sqrt{N}$: the walls' length against the area. A Z read on N/V then reads $(1 - s) Z(\eta (1 - s))$, below Henderson's Z at N/V by roughly $s (1 + d \ln Z/d \ln \eta)$.

Runs at four packings and two counts settle it. Each counts the centres in the middle of the box, four diameters in from each wall, every 0.1 to 4 ps, and block-averages the count (A12.6). Columns: $\eta$ on N/L'²; Z on N/V with its standard error, against Henderson's Z there; s to first order against the share the middle's count measures; the middle's packing; $P/(\rho k T)$ at the middle's density, its error joining the pressure's and the density's through $Z + \eta Z'$, against Henderson's there.

| $\eta$ of the box | N | $\eta$ on N/L'² | Z on N/V | Henderson | gap, $\sigma$ | s, first order | s, counted | $\eta$, middle | $P/(\rho k T)$, middle | Henderson | gap, $\sigma$ |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 0.05 | 100 | 0.0526 | $1.111 \pm 0.012$ | 1.115 | −0.3 | 0.0046 | $0.0044 \pm 0.0049$ | $0.0524 \pm 0.0003$ | $1.115 \pm 0.014$ | 1.114 | +0.1 |
| 0.05 | 400 | 0.0513 | $1.110 \pm 0.018$ | 1.111 | −0.1 | 0.0022 | $0.0045 \pm 0.0021$ | $0.0511 \pm 0.0001$ | $1.115 \pm 0.018$ | 1.111 | +0.2 |
| 0.20 | 100 | 0.2218 | $1.589 \pm 0.017$ | 1.662 | −4.3 | 0.0400 | $0.0359 \pm 0.0065$ | $0.2139 \pm 0.0014$ | $1.648 \pm 0.025$ | 1.627 | +0.8 |
| 0.20 | 400 | 0.2105 | $1.570 \pm 0.028$ | 1.613 | −1.5 | 0.0185 | $0.0197 \pm 0.0034$ | $0.2063 \pm 0.0007$ | $1.602 \pm 0.030$ | 1.596 | +0.2 |
| 0.40 | 100 | 0.4638 | $2.886 \pm 0.024$ | 3.572 | −28.4 | 0.1210 | $0.0889 \pm 0.0060$ | $0.4226 \pm 0.0028$ | $3.168 \pm 0.057$ | 3.066 | +1.8 |
| 0.40 | 400 | 0.4301 | $2.869 \pm 0.041$ | 3.151 | −6.8 | 0.0540 | $0.0424 \pm 0.0031$ | $0.4119 \pm 0.0013$ | $2.996 \pm 0.049$ | 2.953 | +0.9 |
| 0.45 | 400 | 0.4861 | $3.469 \pm 0.065$ | 3.898 | −6.7 | 0.0649 | $0.0475 \pm 0.0034$ | $0.4630 \pm 0.0016$ | $3.642 \pm 0.076$ | 3.561 | +1.1 |
| 0.47 | 100 | 0.5521 | $3.750 \pm 0.030$ | 5.175 | −46.9 | 0.1572 | $0.0959 \pm 0.0081$ | $0.4992 \pm 0.0045$ | $4.148 \pm 0.118$ | 4.111 | +0.3 |
| 0.47 | 400 | 0.5086 | $3.707 \pm 0.075$ | 4.275 | −7.6 | 0.0695 | $0.0430 \pm 0.0032$ | $0.4867 \pm 0.0016$ | $3.874 \pm 0.087$ | 3.908 | −0.4 |

Read on N/V, Z falls short of Henderson's by up to 47 standard errors, more with fewer discs and a denser gas. Read at the middle's density, all nine agree with Henderson's Z within 1.8 standard errors; the nine gaps sum to 5.0, 1.7 standard errors for the sum, so no offset is found at the 1% level of these runs. The counted share matches the first order at $\eta$ 0.05 and 0.2 and is 0.6 to 0.8 of it at $\eta$ 0.43 to 0.55, where the terms beyond the first weigh. The gap is the walls': a real effect of hard discs in a box with walls, of size s, about 4 to 10 % of the discs at $\eta$ 0.4 to 0.5 with 100 to 400 of them.

The readings now give both comparisons (A12.35). On N/V, Z stands beside $(1 - s) Z(\eta (1 - s))$, and since s is an estimate its whole effect on Z is joined to the standard error as the comparison's range: the 400-disc run at $\eta$ 0.43 reads $2.866 \pm 0.017$ beside 2.744 with a range of $\pm 0.406$. With snapshots, the middle's packing and $P/(\rho k T)$ there stand beside Henderson's Z with a range from the run alone. [Discs crowd the walls of a dense gas](preset:CROWDED_WALLS) runs 100 and 400 discs covering 0.400 of their boxes: at 0.3 ns the middles hold $0.4303 \pm 0.0036$ and $0.4126 \pm 0.0015$, and

$$
P/(\rho k T) = 3.137 \pm 0.070
$$

and $2.986 \pm 0.032$ agree with Henderson's 3.152 and 2.960.

## Why Maxwell and Boltzmann

Start every disc at one speed. Each meeting keeps momentum and energy, and shares the energy anew between two discs. If every arrangement of the discs with the same total energy is equally likely (A12.9), the share one disc holds is a slice of a sphere in the space of all velocities, and its speed has the cumulative


$$
P(v < V) = 1 - (1 - m V^2/2E)^{(N-1)}
$$


in a plane. As N grows this tends to Maxwell and Boltzmann's 1 − $e^{(-m V^2/2\mathrm{kT})}$. [One speed becomes a spread of speeds](preset:MAXWELL_BOLTZMANN_FROM_ONE_SPEED) starts 400 discs at 337.198 m/s. By 0.3 ns, 20 meetings per disc, 2000 speeds from snapshots 48 ps apart give $\chi^2 = 22.98$ at 20 degrees of freedom against the shell and 22.72 against Maxwell and Boltzmann: both agree, below the 42.08 that marks $3\sigma$ (A12.7, A12.8).

Miller and Kusch measured the speeds of thallium atoms leaving an oven through a narrow aperture, behind a selector of helical slots, and found "very good" agreement with a Maxwellian oven (R. C. Miller and P. Kusch, *Phys. Rev.* 99, 1314 (1955)). The atoms through the aperture carry the flux, weighted by v, and those through the selector a further factor v, so in space their density goes as $v^4 e^{(-m v^2/2\mathrm{kT})}$, with its peak at $\sqrt{4\mathrm{kT}/m}$. [Atoms leaving an oven through a hole](preset:MILLER_KUSCH_BEAM) runs 400 thallium atoms between walls at 870 K with an opening 8 nm square, narrower than the 40 nm free path: by 2 ns the 283 atoms that left agree with the flux, $v^3 e^{(-m v^2/2\mathrm{kT})}$ (χ² = 9.96 at 10 degrees), and disagree with the spread inside $(\chi^2 = 52.09)$. The next section sets the beam beside Miller and Kusch's measured points.

### Miller and Kusch's beam, 1955

The figure of 1955 shows the intensity of a thallium beam against speed behind the selector, two runs, 97 and 99, against a reduced velocity V whose maximum sits at 1.0, read here as the speed in units of the speed of the intensity maximum (the paper's definition is unread), and the intensity scaled to 20 at $V = 1$. The paper (R. C. Miller and P. Kusch, *Phys. Rev.* 99, 1314 (1955)) could not be read; the points are digitised from a scan of its figure in a secondary source (P. J. Llanos, J. K. Miller and G. R. Hintz, arXiv:1312.0166, Figure 6, top): 24 circles for run 99 and 27 triangles for run 97, read at the pixels of the scan with the axes calibrated on the printed grid. The reading error is a stated maximum, 0.010 in V and 0.10 in intensity (3 pixels), so $\sigma = a$/$\sqrt{3}$. The copy read has no error bars; the sigma of each point is the scatter of the 51 about a smooth curve (a polynomial of degree 6 in V − 1, $s = 0.198$ with 44 degrees of freedom) with the reading error added in quadrature, from 0.21 to 0.32. A sigma found from scatter tests no model fitted to the same points; the smooth curve is no theory of the beam, so the beam's curves can be tested against it (docs/guides/data.md, rule 3). The oven temperatures, the slit and rotor dimensions and the paper's own error bars are unread and left out (docs/sources/TO_READ.md); the figures of 870 K and 944 K the plan carried are unverified.

The selector passes a window of speeds that widens as the speed it selects, a constant fractional resolution (A12.39). The atoms through a slit narrower than the free path carry the flux, $v^3 e^{(-m v^2/2\mathrm{kT})}$; the selector adds a factor of v. In units of the maximum the temperature leaves the formula, and the curve behind the selector is


$$
I(V) = 20 V^4 e^{(2(1 - V^2))},
$$


against 20 $V^3 e^{(3(1 - V^2)/2)}$ for the flux alone (A12.40). The two scales are read from the figure: putting each curve's peak at $V = 1$ fixes its oven temperature from the data, so the comparison tests the shape alone and the oven's temperature is untested. `distributions.effusion_density` is the density of speeds, the derivative of `effusion`'s cumulative, with the selector's factor as an option, and `distributions.knudsen` refuses a slit as wide as the free path. [Thallium atoms through a slit, beside Miller and Kusch](preset:MILLER_KUSCH_1955) runs 400 thallium atoms at 870 K (chosen) with a slit 4 nm wide in a free path of 38.1 nm: by 2 ns the 271 atoms that left agree with the flux (χ² = 21.29 at 10 degrees of freedom) and disagree with the spread inside $(\chi^2 = 76.09)$. Set beside seven points of run 99, the v⁴ curve lies within 2.03 standard uncertainties of each, at $V = 0.484$ to 1.781; the v³ curve is beyond $5\sigma$ at five of them, $8.38\sigma$ at $V = 0.484$. Over all 51 points none lies beyond $3\sigma$ of the v⁴ curve (rms difference 0.30, 1.5% of the maximum); 35 lie beyond $3\sigma$ of v³ (rms 1.52).

The agreement is close and not exact. Averaged over the 20 points below $V = 0.9$ the data lie 0.26 under the v⁴ curve, and over the 21 above $V = 1.2$, 0.27 over it. Miller and Kusch say as much of their own figure, in the words the secondary source quotes: "the largest discrepancies occur on the high velocity side of the maximum, where there is a small excess of atoms in the experimental distribution. It should be noted that the experimental points could be plotted with the high velocity side matched to the theoretical curve. The intensities at the maximum velocity would no longer coincide and the experimental distribution would then appear to be deficient of atoms on the low velocity side." The abstract adds that the agreement with a Maxwellian oven and an ideal aperture is "very good". No source read attributes a deviation to collisions near the slit, and the paper's own account of the cause of the departure is unread (docs/sources/TO_READ.md); the run here has an ideal slit and none of it. The selector's factor of v is the assumption the data test: with it the shape holds to 1.5% of the maximum, without it the shape fails at $5\sigma$.

## Engines

### The question

A steam engine burns coal, and some of the coal's heat leaves as work on a piston. In 1824 Sadi Carnot asked how much. His answer did not mention steam, coal, pistons or any mechanism: an engine between a source at $T_h$ and a sink at $T_c$ turns at most a share 1 − $T_c/T_h$ of the heat it takes in into work. A coal plant whose steam reaches 565 °C and whose cooling water stands at 25 °C can convert at most 64 percent of its heat. West Thurrock, such a plant, converted 36 percent (Curzon and Ahlborn, 1975). Where do the other 28 percent go, and why can no engine pass 64?

### The first law along a leg

A gas of N molecules, each with f quadratic terms in its energy (f = 1 for a molecule moving along one axis, 3 for an atom in space, 5 for a molecule of air), holds $U = (f/2) N k T$ and obeys $P V = N k T$. Here $k = 1.380649 \times 10^{-23}$ J/K is Boltzmann's constant, exact since 2019, and V is a length, an area or a volume as the gas has 1, 2 or 3 axes. A leg of a cycle is quasi-static when it passes through equilibrium states, so that P and T are defined at every moment. Along such a leg the first law reads


$$
\mathrm{dU} = \mathrm{dQ} - P \mathrm{dV},
$$


with dQ the heat taken in and P dV the work the gas does. Four legs follow from it (A12.71):

| Leg | Kept | Work done by the gas | Heat taken in | dS |
|---|---|---|---|---|
| isothermal | T | $N k T \ln(V_2/V_1)$ | the same | $N k \ln(V_2/V_1)$ |
| adiabatic | T $V^{(2/f)}$ | (f/2) N k ($T_1$ − $T_2$) | 0 | 0 |
| isochoric | V | 0 | (f/2) N k ($T_2$ − $T_1$) | $(f/2) N k \ln(T_2/T_1)$ |
| isobaric | P | N k ($T_2$ − $T_1$) | (f/2 + 1) N k ($T_2$ − $T_1$) | $(f/2 + 1) N k \ln(T_2/T_1)$ |

The adiabat's rule comes from setting dQ = 0: (f/2) N k dT = −(N k T/V) dV, so (f/2) dT/T = −dV/V, and T $V^{(2/f)}$ is constant. With $\gamma = 1 + 2/f$, the ratio of the heat capacities at fixed pressure and fixed volume, $P V^{\gamma}$ is constant. A gas in one axis has $\gamma = 3$, argon in space 5/3, air 7/5.

The engine's functions `cycles.isothermal`, `adiabatic`, `isochoric` and `isobaric` return each leg's work, heat, dU and dS with proven ranges, and `Cycle` sums them (A12.72). The test `test_the_area_inside_each_cycle_is_its_net_work` integrates P dV around each cycle's path by the trapezoid rule over 16 000 points and finds the net work within a part in a million.

### Why Carnot's bound must be so

Suppose an engine E between the same two baths had an efficiency $\eta_E$ above a reversible engine R'$s \eta_R$. Run R backwards as a refrigerator: it takes work W from outside and delivers heat $W/\eta_R$ to the hot bath. Let E take exactly that heat from the hot bath. E delivers $\eta_E W/\eta_R$ > W of work, which pays for R and leaves $\eta_E W/\eta_R - W$ over. The hot bath is unchanged; the cold bath has lost that much heat, all of it turned into work. Kelvin's statement of the second law forbids this: no cycle turns heat from one bath wholly into work. So no engine beats a reversible one, every reversible engine between two baths has the same efficiency, and it depends on the two temperatures alone.

The ideal gas finds its value. In Carnot's cycle the gas takes $Q_h = N k T_h \ln(V_2/V_1)$ on the hot isotherm and gives out $Q_c = N k T_c \ln(V_3/V_4)$ on the cold one. The two adiabats keep T $V^{(2/f)}$, so

$$
V_3/V_2 = V_4/V_1 = (T_h/T_c)^{(f/2)},
$$

hence $V_3/V_4 = V_2/V_1$, and


$$
\eta = 1 - Q_c/Q_h = 1 - T_c/T_h.
$$


The legs' entropy changes, $N k \ln(V_2/V_1)$ and $-N k \ln(V_3/V_4)$, cancel: Clausius's integral of dQ/T around a reversible cycle is zero. `Cycle.entropy_change()` proves it within its range for every f (the test `test_every_cycle_closes_and_its_efficiency_equals_its_closed_form`).

### An engine made of molecules

A quasi-static cycle is an idealization: its piston moves infinitely slowly. The scene's heat engine is a cylinder of argon atoms with a piston that moves at a finite speed (A12.73, A12.75). The atoms move along the cylinder's axis. At the piston, moving at u, an atom rebounds as from a moving mirror, $v' = 2u - v$, and does work ½ m (v² − v'²) on it. At the end wall it rebounds, or, if the wall is a bath, leaves with a velocity drawn at the bath's temperature. Each rebound's energy is booked as work or heat, so the first law is kept rebound by rebound: in [An engine made of molecules](preset:CARNOT_ENGINE) dU and Q − W both read $1.116090336 \times 10^{-19}$ J after four turns and some $10^6$ rebounds, within a rounding bound of $1.1 \times 10^{-29}$ J.

Two equal atoms that meet on a line exchange velocities. The set of velocities after the meeting is the set before it, so a gas of point atoms on a line is the same with collisions and without, labels aside: the ideal gas with $f = 1$ (A12.74). On a slow stroke each atom keeps v L, an adiabatic invariant of a ball between two walls, so T L² is kept: the adiabat of $\gamma = 3$, from the molecules' own motion. The test `test_a_slow_stroke_keeps_t_l_squared_in_one_axis` halves the length at a thousandth of the thermal speed and reads the temperature multiplied by 4.00.

Between 600 K and 300 K, with the piston at 1.75 m/s, 0.7 percent of the atoms' thermal speed $\sqrt{\mathrm{kT}_c/m} = 250$ m/s, the four turns average an efficiency of $0.477 \pm 0.009$, which agrees with Carnot's 0.5 at 2.55 standard errors. The atoms lag the bath: on the hot isotherm each atom loses 2mu v at every rebound from the receding piston, and the gas expands a little below 600 K; on the cold isotherm it is compressed a little above 300 K.

### Slow and fast

The lag grows with the piston's speed. [Slow is efficient, fast is powerful](preset:CARNOT_SLOW_AND_FAST) runs three engines of 400 atoms:

| Piston | Share of $\sqrt{\mathrm{kT}_c/m}$ | Turns | Efficiency | Power |
|---|---|---|---|---|
| 35 m/s | 14 percent | 75 | $0.276 \pm 0.012$ | $3.3 \times 10^{-12}$ W |
| 7 m/s | 2.8 percent | 15 | $0.437 \pm 0.011$ | $1.6 \times 10^{-12}$ W |
| 1.4 m/s | 0.56 percent | 3 | $0.497 \pm 0.043$ | $4.1 \times 10^{-13}$ W |

Carnot's efficiency is reached in the limit of zero power. An engine that is paid for its power runs fast and wastes heat. Curzon and Ahlborn (1975) modelled an engine whose heat crosses finite conductances and found its efficiency at greatest power, $1 - \sqrt{T_c/T_h}$, 0.293 here.

### Engines against measured plants

[Three power stations and Carnot's bound](preset:POWER_STATIONS) sets Curzon and Ahlborn's Table I beside both formulas. The table prints no uncertainties; each efficiency'$s \sigma$ is estimated from the scatter about $1 - \sqrt{T_c/T_h}$, about 10 percent of the value, and labelled so (DATA.md, rule 3).

| Plant | $T_c$, $T_h$ | Carnot | Observed | Separation from Carnot | Curzon–Ahlborn |
|---|---|---|---|---|---|
| West Thurrock, coal | 25 °C, 565 °C | 0.644 | $0.36 \pm 0.036$ | $7.86 \sigma$, disagrees | 0.404 |
| CANDU, heavy-water reactor | 25 °C, 300 °C | 0.480 | $0.30 \pm 0.030$ | $5.97 \sigma$, disagrees | 0.279 |
| Larderello, geothermal | 80 °C, 250 °C | 0.325 | $0.16 \pm 0.016$ | $10.26 \sigma$, disagrees | 0.178 |

Carnot's figure is a ceiling: every plant lies below it, as the second law requires, and far below. The efficiency at greatest power describes all three within their scatter, with no parameter fitted; its $\sigma$ is the scatter about it, so it cannot be tested by this table, and its residuals of −11, +8 and −10 percent show no trend with temperature.

### Stirling's regenerator and Otto's ratio

Carnot's argument says more: an engine reaches 1 − $T_c/T_h$ only if every heat it takes in crosses at $T_h$ and every heat it gives out crosses at $T_c$. [Stirling's engine without a regenerator](preset:STIRLING_ENGINE) joins its isotherms by heating and cooling at fixed volume. Its heating takes heat from the 600 K bath into gas at 300 K, and


$$
\eta = (T_h - T_c) \ln r / (T_h \ln r + (f/2)(T_h - T_c)) = 0.367
$$


for $r = 2$ and $f = 1$. The molecules give $0.3665 \pm 0.0049$. Stirling's regenerator, a mesh that stores the heat of the cooling and gives it back in the heating, restores Carnot's 0.5: `cycles.stirling(..., regenerator=True)` counts that heat neither in nor out (A12.72).

[Otto's engine and its compression ratio](preset:OTTO_ENGINE) has no isotherm. Both adiabats multiply the temperatures by $r^{(\gamma-1)}$, so $\eta = 1 - r^{(1-\gamma)}$, whatever the temperatures. At $r = 2$ and $\gamma = 3$ that is 0.75, and the molecules give $0.74998 \pm 0.0001$, every turn within 0.0003 of it, although the heat each turn takes in varies by 13 percent: on a slow stroke every atom's energy is multiplied by r² and divided by r² again, whatever energy it carries. With air'$s \gamma = 1.4$ the same ratio gives 0.24.

### A universe where molecules never meet

Collisions do more than scatter: they share energy among the axes. [A universe where molecules never meet](preset:ENGINE_WITHOUT_COLLISIONS) runs Carnot's cycle cut for argon in space, $\gamma = 5/3$, with atoms that pass through one another. The piston changes only the motion along its axis, so the adiabatic expansion by 2.83 cools that motion by a factor 8, to 75 K, and leaves the motion across the axis at 600 K. The baths then meet a gas far from their own temperatures. After its first turn the engine takes in about $8 \times 10^{-18}$ J of work a turn and warms both baths: it has become a heater. In our universe a gas compressed along one axis shares the energy with the other axes within a few collision times; equipartition, and with it $\gamma = 5/3$ for argon and the closing of Carnot's cycle, is the collisions' work.

## Entropy counted

### The question

Carnot's bound rests on the second law, and the second law was first a statement about engines: heat does not flow by itself from cold to hot. Boltzmann read it as a statement about counting. A macrostate, such as "60 of the 100 quanta in the first solid", is made of many microstates, the arrangements that look the same from outside. The entropy is


$$
S = k \ln W,
$$


W the number of microstates. Why a logarithm, and why should W grow?

### Why entropy is a logarithm

Two independent systems with $W_1$ and $W_2$ arrangements have $W_1 W_2$ together. Entropy is meant to add, like energy, for two systems side by side; the logarithm is the function that turns the product into a sum, $\ln(W_1W_2) = \ln W_1 + \ln$ $W_2$. The factor k turns the count into joules per kelvin.

### Two solids that share their energy

Einstein's solid is N oscillators, each holding a whole number of quanta $\epsilon$. The q quanta can be shared among them in $\Omega(N, q) = C(q + N - 1, q)$ ways (A12.77): the ways to place q dots and N − 1 bars in a row. Two solids of 300 and 200 oscillators sharing 100 quanta have C(599, 100) = 9.26 × 10¹¹⁵ arrangements. Suppose each is equally likely, which a run of random hops ensures: a hop and its reverse are offered with the same chance. Then the share of the time the first solid holds $q_A$ quanta is $\Omega_A(q_A) \Omega_B(100 - q_A)$ over the total.

[Two solids share their energy](preset:TWO_EINSTEIN_SOLIDS) starts with all 100 quanta in the first solid, $\ln W = 221.57$. By tick 50 the first solid holds 63 and $\ln W = 264.28$, within 0.14 of the peak 264.42 at $q_A = 60$; over the second half of the run $q_A$ averages $60.96 \pm 1.0$. The peak has $4 \times 10^{18}$ times the arrangements of the start. No rule pushes the quanta toward the second solid. The macrostate wanders, and spends its time where the arrangements are.

Temperature comes from the same count. Two solids exchanging energy settle where $W_A W_B$ is largest, $d \ln W_A/\mathrm{dU}_A = d \ln$ $W_B/\mathrm{dU}_B$; the quantity that becomes equal is 1/kT:


$$
1/T = \mathrm{dS}/\mathrm{dU}.
$$


For the Einstein solid one more quantum multiplies $\Omega$ by (q + N)/(q + 1), so kT/

$$
\epsilon = 1/\ln((q + N)/(q + 1)).
$$

At the start the full solid reads 0.727 and the empty one 0.189; at the peak both read 0.56 to 0.57. Heat flows from hot to cold because that direction raises W.

[Every arrangement counted](preset:SMALL_SOLIDS_COUNTED) shrinks the solids to three oscillators each and six quanta, 462 arrangements in all, small enough to list. A run of 20 000 ticks gives $q_A = 2.987 \pm 0.12$ against the exact 3, and the start, 28 of the 462 arrangements, recurs one tick in 17. With six quanta the second law is a weak tendency.

### Ehrenfest's urns: the tendency and its spread

[Ehrenfest's urns empty one into the other](preset:EHRENFEST_URNS): 100 numbered balls in urn A, each tick one drawn at random changes urn. The mean count obeys $\langle n(t)\rangle = 50 + 50$ (1 − 2/N)^t, since a ball is drawn from the fuller urn more often; the run reads 81 at tick 25 beside the curve's 80.2, and settles about 50 with a spread of 4.60, beside the binomial's $\sqrt{N}/2 = 5$. Its entropy $\ln$ C(100, n) rises from 0 toward 66.78.

[Fluctuations shrink as one over root N](preset:FLUCTUATIONS_SHRINK) sets urns of 10, 100 and 1000 balls side by side. The share in urn A wanders by 1/(2$\sqrt{N}$): measured 15.6, 4.9 and 1.7 percent, beside 15.8, 5.0 and 1.6. For a mole, $6 \times 10^{-13}$: thermodynamics is the limit in which the fluctuations are too small to see.

## The arrow of time

### Zermelo's objection: every state returns

Poincaré proved (1890) that a bounded mechanical system returns arbitrarily close to its start. Zermelo (1896) concluded that entropy must fall again. Kac (1947) found the time for Ehrenfest's urns exactly: a state recurs on average after the inverse of its share of the long run. All N balls in one urn is one placement in $2^N$, so it recurs every $2^N$ ticks. [Every state returns](preset:EHRENFEST_RECURRENCE) runs 10 balls: in 20 000 ticks all ten were back 25 times, beside the 19.5 expected. With 100 balls the wait is $1.27 \times 10^{30}$ ticks; at a tick a nanosecond, the age of the universe sees a return with a chance of $3 \times 10^{-4}$. Both Zermelo and Boltzmann were right: the state returns, and the second law holds for almost all of the time.

### Loschmidt's objection: run it backwards

Loschmidt (1876) pointed out that the laws of motion run backwards: reverse every velocity of a gas that has spread, and it gathers again, its entropy falling. Kac's ring (1956) makes the objection exact. 2000 balls on a ring of 2000 sites, all white; 200 of the edges marked; each tick every ball moves one site, and a ball that crosses a mark changes colour (A12.78). Boltzmann's way of counting takes a ball's chance of crossing a mark as $\mu = 0.1$ whatever its colour, and gives a difference (black − white)/N of −$0.8^t$, falling to zero for ever.

[Kac's ring: an arrow, and its return](preset:KAC_RING) reads −0.800 at $t = 1$, as the count gives, −0.550 at $t = 3$ beside −0.512, and wanders within a few hundredths of zero from $t = 20$. At $t = 2000$ every ball has crossed each of the 200 marks once, an even number of changes: every ball is white again. [Kac's ring run backwards](preset:KAC_RING_BACKWARDS) turns every ball round at $t = 100$, its entropy within 0.2 of its largest value 1382.27; at $t = 200$ every ball is white, exactly.

The count fails because it forgets. After a few ticks a ball's colour depends on the marks it has crossed, and the marks it will cross next are the same marks the balls ahead of it crossed: colour and mark are correlated. Boltzmann's count throws the correlations away and gives the arrow; the exact motion keeps them and returns. For times short beside the recurrence the two agree, and the arrow is what we see. Its source is the start: all white is one arrangement in $2^{2000}$.

A ring of whole numbers can be reversed exactly. A gas of discs cannot. Each meeting multiplies the error of a disc's direction by about $2\lambda/\sigma = 28$ in the core's dilute gas, and the error of the whole gas by 1081 for each collision per disc. [Loschmidt's gas run backwards](preset:REVERSED_GAS) turns six copies of one gas of 100 discs round, in proven ranges, after 0.58 to 4.82 collisions per disc. Turned after 0.58, 93 discs are proven back at their start and the rest miss by $8 \times 10^{-13}$ of a diameter; after 2.34, 21 are proven back and the miss is $4 \times 10^{-7}$; after 4.82, one is proven back and the miss is 2.78 diameters. Every disc still proven holds its start inside its range: in exact arithmetic the gas returns. Boltzmann's reply (1877) was that a start which gathers the gas is one of very few: the reversed state is specially arranged to sixteen digits, and each collision per disc spends three of them. The arrow of a real gas is the arrow of a special start, guarded by the impossibility of reversing every molecule to every digit.

## Liquid and vapour

### The question

The ideal gas of discs has a pressure at every volume and is one phase at every volume. Water boils, steam condenses, and in 1869 Thomas Andrews found that carbon dioxide above 30.92 °C cannot be liquefied by any pressure. What must a model of molecules hold to boil, and to have a temperature above which it cannot?

### Size and attraction

Van der Waals (1873) gave the molecules two properties. Each has a size, so N of them leave a volume V − N b to move in. Each attracts its neighbours weakly; a molecule about to strike the wall is pulled back by the others, and the pressure falls short of the ideal one by a term proportional to the density of the molecules pulling and of those pulled, a $N^2/V^2$. Then (P + $a N^2/V^2$)(V − N b) = N k T. The attraction is a mean field: each molecule feels the average pull of all the others (A12.80).

The critical point is where an isotherm's slope and curvature vanish together. Solving dP/dV = 0 and $d^2P$/dV² = 0 gives $V_c = 3$Nb, kT_$c = 8a/27b$, $P_c = a/27b^2$, and in units of these every van der Waals fluid obeys


$$
p = 8t/(3v - 1) - 3/v^2.
$$


A single equation for every substance is the law of corresponding states, and every fluid has $P_c V_c/(N k T_c) = 3/8$.

### Maxwell's equal areas

Below $t = 1$ the isotherm has a loop. Between the spinodal points, where 4tv³ = $(3v - 1)^2$, the slope dp/dv is positive: squeezed, the fluid would push back less, and it is unstable. Maxwell (1875) drew a level line across the loop at the pressure that makes the areas above and below equal. The area is the integral of (p − p_line) dv, the difference in free energy between the two ends; equal areas give liquid and vapour the same free energy, so they coexist (A12.81). `van_der_waals.coexistence` finds the line by bisection on brackets whose ends are shown of opposite signs; at $t = 0.9$ it gives $p = 0.64699835$, $v_l = 0.6034019$ and $v_g = 2.3488424$, and a numerical integral of the loop between them vanishes to $10^{-9}$.

[A gas condensed on an isotherm](preset:VAN_DER_WAALS_ISOTHERM) compresses the fluid at $t = 0.9$ from 4 to 0.5 critical volumes. At 2.349 the first droplet forms; the pressure stays at 0.647 while the liquid share grows by the lever rule, ($v_g$ − v)/($v_g$ − $v_l$), 0.057 at $v = 2.25$, 0.558 at 1.375; at 0.603 all is liquid, and the pressure climbs to 2.40 by $v = 0.5$.

[Andrews's continuity: gas to liquid without boiling](preset:CONTINUITY_OF_STATES) takes a second fluid round the critical point, heating it to 1.1 $T_c$, compressing it and cooling it again: it arrives at the same liquid state, $p = 1.15957$, with no boiling on the way. Liquid and vapour are one fluid, divided by a line of transitions that ends at the critical point. [The critical isotherm](preset:CRITICAL_ISOTHERM) passes through that end with a level inflection, $p - 1 \approx -(3/2)(v - 1)^3$: there the compressibility is infinite.

### Against carbon dioxide

[Carbon dioxide and van der Waals's equation](preset:ANDREWS_CARBON_DIOXIDE) fits a and b to Span and Wagner'$s T_c = 304.1282 \pm 0.015$ K and $P_c = 7.3773 \pm 0.0030$ MPa (1996), and predicts the rest.

| Quantity | Van der Waals | Dieterici | Measured | Verdict |
|---|---|---|---|---|
| $\rho_c$ | 342.4 kg/m³ | 474.4 kg/m³ | $467.6 \pm 0.6$ kg/m³ | $208.7 \sigma$ and $11.3 \sigma$: both disagree |
| $Z_c = P_c V_c/(R T_c)$ | $3/8 = 0.375$ | $2/e^2 = 0.2707$ | 0.2746 | |
| vapour pressure at 0 °C | 4.731 MPa | | 3.4851 MPa | undecided: no uncertainty printed |
| at 10 °C | 5.508 MPa | | 4.5022 MPa | undecided |
| at 20 °C | 6.358 MPa | | 5.7291 MPa | undecided |

Van der Waals's equation has the right shape and the wrong numbers, and its errors are those of every mean field. Near the critical point the molecules' correlations reach across the fluid; the mean field ignores them, and gives the coexistence curve's exponent $\beta = 1/2$ where fluids show about 0.33, as it gives the Ising model $\beta = 1/2$ where magnets in a plane show 1/8. Andrews's own 30.92 °C lies 0.06 K below the modern value.

## Maxwell's demon and the price of a bit

### The question

In 1867 Maxwell imagined a being at a door between two boxes of gas who lets only fast molecules pass one way and slow ones the other. One box heats, the other cools, and the demon spends no work. The second law, Maxwell concluded, is a statistical truth about beings who cannot see molecules. Can a demon that can see them beat it?

### Szilard's engine

Szilard (1929) reduced the demon to one molecule and one bit. A molecule at T is in a cylinder of length L; the demon slides a partition into the middle and looks which half the molecule is in. The partition then serves as a piston on the empty side, and the molecule, kept at T by the bath at the end wall, pushes it out to L. For one molecule $\langle P\rangle L = k T$, so a slow stroke yields $W = k T \ln$ 2, taken as heat from the bath. Turn after turn the engine turns the heat of one bath into work.

[Szilard's engine and the price of a bit](preset:SZILARD_ENGINE) runs it with an argon atom at 300 K, $k T \ln 2 = 2.871 \times 10^{-21}$ J, the partition at 0.5 m/s, each stroke the piston gas's, booked rebound by rebound (A12.73, A12.83). Over 1000 turns the work averages $0.987 \pm 0.006 k T \ln$ 2 (one seeded draw; tier12_audit.md, sprint 24).

### Landauer's cost of forgetting

The demon must record which side it saw before it acts, and its memory is finite; to look again it must reset the record. Landauer (1961) showed that erasing a bit, making a record that could be 0 or 1 into one that is 0, gives at least $k T \ln$ 2 of heat to the surroundings. The engine's memory is a second one-molecule cylinder: to erase it, its partition is lifted and the molecule squeezed into the left half against the bath, which costs $k T \ln$ 2 on a slow stroke. The scene's erasures average $1.013 \pm 0.005 k T \ln$ 2, and the net work of a turn, $-0.019 \pm 0.007 k T \ln$ 2, agrees with zero. Bennett (1982) completed the argument: measurement can be done without cost, and the price of the demon is the erasure. Bérut and colleagues (2012) measured the heat of erasing one bit in a colloidal bead held in a double-well trap and found it approach $k T \ln$ 2 for slow erasures.

### A universe with free memory

[A demon who never forgets](preset:DEMON_WHO_NEVER_FORGETS) skips the erasure. Its 1000 turns draw $0.993 \pm 0.005 k T \ln$ 2 each from a single bath: the second law broken, on the books of heat and work. The entropy has not vanished. The bath lost $1000 k \ln$ 2 of entropy, and the memory gained a record with $2^{1000}$ possible contents, an entropy of $1000 k \ln$ 2. A universe in which records cost nothing to erase has no second law; ours has one because a finite memory must forget.

[Szilard's engine in a hurry](preset:SZILARD_IN_A_HURRY) moves the partitions at 2.5 and 25 m/s. The work falls to 0.788 and $0.459 k T \ln$ 2 and the erasure rises to 1.045 and 1.326: $k T \ln$ 2 is a bound reached slowly, as Carnot's efficiency is.

## The random walk that counted molecules

### The question

In 1827 Robert Brown watched grains from pollen jitter in water under his microscope, and dead matter jitter just as well. For eighty years the motion had no accepted cause. In 1905 Einstein proposed one: the grain is struck by the water's molecules, a few too many on one side and then on another, and the size of its wandering counts the molecules. Perrin measured it, grain by grain, from 1908. A gamboge grain 0.367 µm in radius, marked every 30 seconds, moves about 8 µm between marks. What does a displacement of 8 µm say about the number of atoms in a mole?

### Why the kicks and the drag are one

Newton's second law for a grain of mass m moving at v through a liquid at rest reads


$$
m \mathrm{dv}/\mathrm{dt} = -\zeta v + F(t).
$$


The first term is the liquid's mean pull. For a sphere of radius a moving slowly through a liquid of viscosity $\eta$ it is Stokes's drag, $\zeta = 6\pi \eta a$, valid while the grain's Reynolds number $\rho_f v a/\eta$ stays below 0.01; for Perrin's grains at their thermal speed it is below $10^{-5}$ (A12.85). The second is everything else the molecules do: kicks with zero mean, each lasting a molecular time. Both come from the same molecules, and equilibrium ties them together. Einstein's argument puts the grains in a field, a force f on each from a potential U. The field drives a drift, $n f/\zeta$ grains through a unit area each second; the grains' spreading drives a diffusion back, −D dn/dx. In equilibrium the two cancel:


$$
-D \mathrm{dn}/\mathrm{dx} + n f/\zeta = 0, \text{with} f = -\mathrm{dU}/\mathrm{dx}.
$$


Boltzmann's factor says what the equilibrium is:

$$
n \propto e^{(-U/\mathrm{kT})},
$$

so

$$
\mathrm{dn}/\mathrm{dx} = -n f/(\mathrm{kT}).
$$

.. with the sign of f,

$$
\mathrm{dn}/\mathrm{dx} = n f/(\mathrm{kT}).
$$

Put in, D n f/(kT) = n f/ζ, and


$$
D = k T / \zeta = k T / (6\pi \eta a) (\text{Einstein}, 1905) (A12.86).
$$


The diffusion constant, set by the size of the kicks, is fixed by the drag, set by the liquid's friction. The fluctuation and the dissipation are one quantity seen twice.

How far does the grain go? Solved, the equation of motion gives (Ornstein, 1917) a mean square displacement along one axis of


$$
\langle x^2\rangle = 2 D [t - \tau (1 - e^{(-t/\tau)})], \tau = m/\zeta.
$$


For $t \ll \tau$ the grain flies straight,

$$
\langle x^2\rangle = (\mathrm{kT}/m) t^2;
$$

for $t \gg \tau$ it walks, $\langle x^2\rangle = 2$ D t, the relative difference at most $\tau/t$. For Perrin's grains $\tau = 3.6 \times 10^{-8}$ s, so at 30 s the walk is the law to a part in $10^9$. The liquid's own memory, its backflow round the grain, adds at most $2 \sqrt{\tau_f/(\pi t)}$, $\tau_f = \rho_f a^2/\eta = 1.35 \times 10^{-7}$ s, a part in $10^4$ (A12.87). The scene refuses an interval whose departure exceeds $10^{-3}$. Above it, each interval is one Gaussian step of spread $\sqrt{2 D t}$ an axis, drawn from the seeded stream by Box and Muller's transformation (A12.18), and nothing remains of the molecules but the number they leave behind.

Read backwards, $\langle x^2\rangle = k T t/(3\pi \eta a)$ counts the atoms. With $R = N_A k$,


$$
N_A = R T t / (3\pi \eta a \langle x^2\rangle).
$$


::: figure walk
{{svg:tier12.walk_crossover}}
Ornstein's solution of Newton's law for a kicked, dragged grain (blue), in units of the grain's memory $\tau = m/\zeta$: below $\tau$ the grain flies straight, $\langle x^2\rangle = (\mathrm{kT}/m) t^2$ (pink); above it the grain walks, $\langle x^2\rangle = 2$ D t (green). Perrin marked his grains $8 \times 10^8$ memories apart, far up the green line.
:::

### On a line, in a plane and in space

Each axis walks on its own, so a displacement in d axes has $\langle r^2\rangle = 2$ d D t. Its length r has the distribution of a Maxwellian speed in d axes: the share within R is P(d/2, $R^2/(2\sigma^2)$), $\sigma^2 = 2$ D t, the regularized incomplete gamma function. In a plane that is $1 - e^{(-R^2/\langle r^2\rangle)}$, and the mean length is $\sqrt{\pi}/2 = 0.8862$ of the root mean square; on a line, $\sqrt{2/\pi} = 0.7979$; in space, $\sqrt{8/3\pi} = 0.9213$. More axes push the lengths away from zero: the room within a sphere of radius R grows as $R^d$.

[Perrin's grains, marked every 30 s](preset:PERRINS_RINGS) holds 500 grains of 0.367 µm in water of 1.0 mPa s at 293.15 K, chosen. By hand: $\zeta = 6.918 \times 10^{-9}$ kg/s, $D = 5.851 \times 10^{-13}$ $m^2/s$, $\langle x^2\rangle = 35.10$ µm² an axis at 30 s. After one interval, 500 displacements as Perrin had, the run reads $\langle x^2\rangle = 37.76 \pm 1.7$ µm², 1.55 standard errors away, and its rings agree with Gauss's law (χ² = 7.80 on 8 degrees). After ten intervals, 5000 displacements: $35.63 \pm 0.52$ µm², and $N_A = 5.93 \pm 0.086 \times 10^{23}$ against the SI'$s 6.02214076 \times 10^{23}$, agreeing at 1.03 standard errors. [Chaudesaigues's grains on one axis](preset:CHAUDESAIGUES_ON_A_LINE) follows 2000 grains for two minutes: the mean square grows through 54.7, 109.4, 164.0 and 218.7 µm², in proportion to t, and reads $53.90 \pm 0.88$ µ$m^2 a$ step against 54.68. [The same grains in space](preset:BROWNIAN_GRAINS_IN_SPACE) reads $35.20 \pm 0.29$ µm² an axis from 10 000 displacements; its first ring holds 2 percent of them, where a plane's holds 6.

### Against Perrin

Perrin's measurements are traced to his pages (`simulation/datasets/brownian.py`, read from the page images of the English translations of 1910 and 1916). Three tests stand against them.

The shape. His 500 displacements of Atoms's Fig. 10, set from one origin and counted in rings e/4 wide, $e = 7.84$ µm, read 34, 78, 106, 103, 75, 49, 30, 17, 9; Gauss's law with his e gives 30.3, 80.3, 104.5, 101.0, 79.1, 52.1, 29.3, 14.2, 9.2. $\chi^2 = 1.54$ on 7 degrees, one fitted: agrees, and agrees better than chance would usually allow (the tail 0.98). His 365 displacements of 1909 have a mean of $0.8939 \pm 0.0071$ of their root mean square; Gauss's $\sqrt{\pi}/2 = 0.8862$ lies 1.08 standard errors away. The sigma is the spread of the ratio over 365 independent displacements, by the delta method (`brownian.ratio_error`).

::: figure rings
{{svg:tier12.perrin_rings}}
Perrin's 500 displacements of 30 s (Atoms, 1916, p. 119), counted in rings a quarter of $e = 7.84$ µm wide, each count with its counting error $\sqrt{n}$ (blue), beside Gauss's law with his e (pink dots).
:::

The size. Chaudesaigues's grains of 0.212 µm in water at 17 °C, $\eta = 0.011$ poise, gave $\xi^2 = 50.2$ µm² at 30 s (Perrin 1909, p. 60). Einstein'$s \langle x^2\rangle = k T t/(3\pi \eta a) = 54.68$ µm². Perrin printed no uncertainty; 221 projections stand behind the figure (p. 65), and the mean square of n Gaussian projections has a relative spread of $\sqrt{2/n}$, 9.5 percent, 4.8 µm². Einstein's figure lies 0.93 of it away: agrees.

The count. Perrin's own N from 1500 displacements of his most uniform grains, series VII, was $6.88 \times 10^{23}$. Perrin states no uncertainty; counting alone sets a floor, our estimate, of $\pm0.18 \times 10^{23}$ (N/$\sqrt{1500}$, a plane's displacements; were they projections on one axis, $N \sqrt{2/1500} = 0.25 \times 10^{23}$). Beside the SI's exact $6.02214076 \times 10^{23}$ it lies 4.8 standard errors away, or 3.4 on one axis: in tension either way, and a floor, so the true separation is smaller. The mean of his seven series, $6.97 \pm 0.32 \times 10^{23}$, the sigma from their scatter, lies 2.95 away: agrees. His radii came from the grains' fall through water by Stokes's law, and his viscosities from tables; each carries an error his counts do not show, and N goes as $1/(\eta a)$. The run, whose radius, viscosity and temperature are exact, counts $6.02 \times 10^{23}$ within its counting error.

### A universe whose liquid does not kick

[Grains no molecule kicks](preset:GRAINS_NO_MOLECULE_KICKS) bends A12.90: the liquid's molecules pass through each grain, so no kick and no drag. Each grain keeps the velocity it was drawn with at 293.15 K, $\sqrt{\mathrm{kT}/m} = 4.04$ mm/s an axis for $m = 2.485 \times 10^{-16}$ kg, and flies 12 cm an axis in 30 s; the mean square grows as t², nine times over in three intervals. Read by Einstein's relation, the run'$s \langle x^2$⟩ of $1.58 \times 10^{10}$ µm² counts $1.3 \times 10^{15}$ atoms in a mole. Perrin's slow wandering of a few micrometres is the signature of a liquid made of molecules.

### Einstein's relation in the gas

Perrin's grains walk in the scene by a drawn Gaussian step, with $D = k T/(6\pi \eta a)$ put in. That tests the walk, and Perrin's numbers test the formula, but nothing in those runs measures the wandering and the drag apart. The hard-disc gas can. A heavy disc among light ones is kicked by every light disc that meets it, and the same meetings drag it when it moves. Einstein's relation says the two are one:


$$
D = \mu k T,
$$


with D the diffusion constant of the disc's wandering and $\mu = v$_drift/F its mobility, the steady drift a small force F gives it. In the language above, $\mu = 1/\zeta$.

Einstein's argument, put above for a grain in a liquid, holds for any body in any medium in equilibrium: a field's drift $\mu F n$ must cancel the diffusion −D dn/dx where

$$
n \propto e^{(F x/\mathrm{kT})},
$$

so $D = \mu k T$. A stronger form follows from Newton's laws for the whole gas, without a field. Write v(t) for the heavy disc's velocity along one axis and $C(s) = \langle v(t) v(t + s)$⟩ for its correlation in equilibrium. The displacement $\Delta x(t) = \int_0^t$ v dt′ has


$$
\langle\Delta x^2(t)\rangle = \int_0^t\int_0^t C(t_2 - t_1) \mathrm{dt}_1 \mathrm{dt}_2 = 2 \int_0^t (t - s) C(s) \mathrm{ds}.
$$


Switch on a small force F along x at $t = 0$. To first order in F the change in any average is set by the correlation of the quantity with the work $F \Delta x$ the force does (Kubo's linear response): the mean velocity is $\langle v(t)\rangle_F = (F/\mathrm{kT}) \int_0^t$ C(s) ds, and once more integrated,


$$
\langle\Delta x(t)\rangle_F = (F/\mathrm{kT}) \int_0^t (t - s) C(s) \mathrm{ds} = F \langle\Delta x^2(t)\rangle/(2 k T).
$$


The mean drift under the force is the mean squared wandering without it, times F/(2kT), at every moment, in a box with walls as well as in an open gas. Once t is long beside the disc's memory, C has died away, $\langle\Delta x^2$⟩ grows as 2 D t with $D = \int_0$^$\infty$ C(s) ds, and $\langle\Delta x\rangle_F$ as $\mu F t$ with $\mu = D$/kT. The run reads both as slopes over one window, so their ratio is k T over any window; the window from 20 ps to 60 ps lies past the disc's memory, so the slopes are D and $\mu$ themselves (A12.102). The relation is exact for a small force; the force's own share is of second order, and the drag's rise below gives its size here.

#### A steady force in an event-driven gas

Between events every disc flies straight; a steady force would bend the heavy disc's path into a parabola, and the meeting times would need a quartic's roots. The scene gives the force instead as an impulse $F \Delta$ at the middle of each step $\Delta$, a velocity change $F \Delta/M$ at once (A12.101). For a free flight from rest the train gives, after k steps, the impulses at $(j - ½) \Delta$ for $j = 1 \ldots$ k,


$$
x(k\Delta) = \Sigma_j (F \Delta/M)(k - j + ½) \Delta = (F \Delta^2/M)(k^2/2) = F t^2/(2M), t = k\Delta,
$$


the steady force's displacement exactly at every whole step (the test checks it to $10^{-12}$, in ranges and in binary64). Among collisions the train is the midpoint rule applied to the response $\int \chi(t - s) F \mathrm{ds}$, whose error is of order $(\Delta/\tau)^2/24$ of the drift, $\tau$ the disc's memory: with $\Delta = 1$ ps and $\tau \approx 7$ ps, below $10^{-3}$.

#### Epstein's drag in a plane

In a dilute gas each light molecule meets the slow heavy disc once and leaves as from a mirror. In the disc's frame the gas streams past at −V, its velocities a Maxwellian of spread $s = \sqrt{\mathrm{kT}/m}$ along each axis. A molecule arriving at the rim, where the outward normal is n̂, with normal speed $w = u\cdot\hat{n}$ < 0, gives the disc 2 m w n̂, and such molecules arrive at n |w| g(w) dw per unit of rim, g the Maxwellian along n̂ shifted by $-V\cdot\hat{n}$. The force on the disc of contact radius $a = R + r$ is


$$
F = -2 m n \oint \hat{n} I(V\cdot\hat{n}) a d\theta, I(c) = \int \text{over} w < 0 \text{of} w^2 g(w; -c) \mathrm{dw}.
$$


With $u = w + c a$ standard Gaussian $(s = 1)$, I(c) = ∫ over u < c of $(u - c)^2 \phi(u)$ du, so $I' = 2\phi(c) + 2c\Phi(c)$, $I'' = 2\Phi(c)$, $I''' = 2\phi(c)$, and at $c = 0$


$$
I(c) = ½ + 2\phi(0) c + ½ c^2 + ⅓ \phi(0) c^3 - (1/60) \phi(0) c^5 + \ldots, \phi(0) = 1/\sqrt{2\pi}.
$$


The even terms give a force even in n̂, which the rim's integral cancels. The linear term, $2\phi(0) s V\cdot\hat{n}$ in units of s, with

$$
\oint \hat{n} (V\cdot\hat{n}) d\theta = \pi V,
$$

gives

$$
F = -2 m n a \cdot 2\phi(0) s \cdot \pi V = -2\sqrt{2\pi} m n a s V,
$$

that is


$$
\zeta = 2 \sqrt{2\pi} n a \sqrt{m k T} (a \text{plane}; A12.104).
$$


In space the same count gives Epstein'$s (4\pi/3) n m \langle v\rangle a^2$ (Epstein 1924). The cubic term, with

$$
\oint \cos^4\theta d\theta = 3\pi/4,
$$

adds a share $V^2/(8 s^2)$ to the drag at speed V, and the next −$V^4/(192 s^4)$: the mobility read at a drift V is low by that share (`kinetic.drag_rise`, checked against the rim's integral by quadrature). The formula assumes each meeting is the molecule's first with the disc, uncorrelated with the gas's other molecules: a free path long beside a (the Knudsen number $\lambda/a$ large), a thin gas, and a disc much heavier than a molecule. None holds exactly here, so Epstein'$s \zeta$ is an estimate, and the run reads how far off it is.

#### In the run

[Einstein's relation: the wandering and the drift](preset:EINSTEINS_RELATION) puts a disc of ten argon masses and radius 0.85 nm among 521 argon-like discs of radius 0.17 nm in a box 24 nm by 19.7 nm (packing 0.100) at 273.15 K, $k T = 3.7712 \times 10^{-21}$ J. By hand, with $a = 1.02$ nm and $n = 1.10195 \times 10^{18}$ m⁻², Epstein'$s \zeta = 8.912 \times 10^{-14}$ kg/s, $D = 4.231 \times 10^{-8}$ $m^2/s$ and a memory $M/\zeta = 7.44$ ps; at 6 pN the drift is 67.3 m/s, and the drag's rise there $V^2/(8s^2) = 0.0099$. In 120 pairs of runs, each sampled every picosecond for 60 ps after 10 ps of settling, the run reads $D = 5.189 \pm 0.39 \times 10^{-8}$ $m^2/s$ and $\mu = 1.2997 \pm 0.078 \times 10^{13}$ s/kg over the window from 20 ps to 60 ps, so


$$
D/(\mu k T) = 1.059 \pm 0.099,
$$


0.59 standard errors from 1: agrees. The sigma is statistical, the jackknife over the pairs. The drag, $1/\mu = 7.69 \pm 0.46 \times 10^{-14}$ kg/s, is 0.863 of Epstein's, 2.6 standard errors below it: the light discs' free path, 0.944 nm, is no longer than a, a light disc that has met the heavy one meets it again, and the heavy disc is ten masses, so the estimate misses by about 14 percent, while the relation holds within its 10 percent. Of the three, the mass ratio alone has a closed form: in the first Chapman–Enskog approximation the reduced mass mM/(m + M) takes the place of m, which lowers $\zeta$ by $\sqrt{M/(M + m)} = 0.953$; the rest, a measured drag 0.905 of that, 1.7 standard errors below it, is left to the recollisions and the gas's density, an open finding (A12.104). The heavy disc started about 3.6 of its 60 ps spreads from every wall, and met none in any run (A12.102). Einstein's own comparison, with Stokes's drag in water, is the subject of the presets above, against Perrin's measurements; here the relation is tested by itself, with nothing put in but Newton's laws and the meetings of hard discs.

## Transport: what molecules carry

### The question

Maxwell derived in 1860 that a gas's viscosity should not depend on its density, and found the result hard to believe: a gas twice as dense has twice the molecules to carry momentum from a moving plate to a still one. In 1865 he swung discs between fixed glass plates in air from half an inch to thirty inches of mercury and found the damping the same. Why should twice the carriers carry no more?

### The free path argument

Picture a gas flowing in layers, its velocity u(y) along x rising with height y. A molecule crossing the plane $y = 0$ from above last collided about a free path $\lambda$ above it, and brings the momentum $m u(\lambda)$ it took there; one from below brings $m u(-\lambda)$. With $n\langle v\rangle/d$ molecules crossing a unit area each second each way, give or take a number of order one, the net flux of momentum down is


$$
\tau \approx (n \langle v\rangle / d) \times m \times 2\lambda \mathrm{du}/\mathrm{dy} \Rightarrow \eta \approx c n m \langle v\rangle \lambda,
$$


c a number near ⅓ in space and ½ in a plane. The free path is $\lambda = 1$/($\sqrt{2}$ n s), $s = 2\sigma$ in a plane and $\pi \sigma^2$ in space (Maxwell's $\sqrt{2}$ counts the targets' own motion). So $n \lambda = 1$/($\sqrt{2}$ s): the density cancels. Twice the carriers, each carrying half as far. The same argument for energy gives

$$
\kappa \approx c n c_v \langle v\rangle \lambda,
$$

free of the density too; for the molecules themselves it gives

$$
D \approx c \langle v\rangle \lambda,
$$

which falls as 1/n (A12.91).

### Chapman and Enskog's numbers

Chapman (1916) and Enskog (1917) solved Boltzmann's equation for a gas slightly out of equilibrium and made the numbers exact. For hard bodies of diameter $\sigma$ and mass m in d axes, the first approximation is


$$
\eta = (d + 2)/8 \cdot \Gamma(d/2)/\pi^{((d-1)/2)} \cdot \sqrt{m k T}/\sigma^{(d-1)},
$$

$$
\kappa = d (d + 2)^2/(16 (d - 1)) \cdot \Gamma(d/2)/\pi^{((d-1)/2)} \cdot k \sqrt{k T/m}/\sigma^{(d-1)},
$$

$$
D = d \Gamma(d/2)/(4 \pi^{((d-1)/2)}) \cdot \sqrt{k T/m}/(n \sigma^{(d-1)}).
$$


In space they are Chapman and Cowling'

$$
s \eta = 5/(16\sigma^2) \sqrt{m k T/\pi},
$$

$$
\kappa = 75k/(64\sigma^2) \sqrt{\mathrm{kT}/\pi m},
$$

$$
D = 3/(8n\sigma^2) \sqrt{\mathrm{kT}/\pi m};
$$

in a plane, Gass'

$$
s \eta = 1/(2\sigma) \sqrt{m k T/\pi}
$$

and

$$
\kappa = (2k/\sigma) \sqrt{\mathrm{kT}/\pi m}.
$$

Both $\eta$ and $\kappa$ go as $\sqrt{T}$ and are free of n. The Prandtl number $c_p \eta/(m \kappa)$ is (d − 1)/d: 2/3 in space, ½ in a plane, a pure number that tests the theory without knowing $\sigma$. Higher approximations raise $\eta$ by 1.6 percent and $\kappa$ by 2.5 percent in space; the engine holds the first approximation to 3 percent, and adds Enskog's crowding, at most 6 times the packing $\eta_p$, refusing a packing above 0.02 (A12.91).

For argon-like discs of $\sigma = 0.34$ nm at 300 K: $\sqrt{\mathrm{kT}/\pi m} = 141.0$ m/s, so $\kappa = (2 \times 1.380649 \times 10^{-23}/0.34 \times 10^{-9}) \times 141.0 = 1.145 \times 10^{-11}$ W/K.

### Fourier's law in the run

A gas between a wall at 450 K and one at 150 K carries heat from one to the other. Each wall's heat is booked hit by hit (A12.92). In the steady state the flux q, the heat per second per unit of wall, is the same at every x, so $q = -\kappa$ dT/dx; since $\kappa = c$ $\sqrt{T}$, T is not straight across the gas. Write $\Theta = ⅔$ $T^{(3/2)}$, so that $d\Theta/\mathrm{dx}$ = $\sqrt{T}$ dT/dx and


$$
q = -c √T \mathrm{dT}/\mathrm{dx} = -c d\Theta/\mathrm{dx}.
$$


$\Theta$ is straight across the gas whatever the drop, and its slope gives c with no linearization. Near each wall the gas does not reach the wall's temperature: a molecule leaving the wall has met it once, and the first free path holds a jump, Knudsen's. The run reads only slabs two free paths from either wall.

[Heat across a gas, at two densities](preset:FOURIERS_LAW) runs 330 and 165 discs, packings 0.010 and 0.005, in boxes 150 nm by 20 nm, for 12 ns. In the denser gas the slab beside the hot wall reads 394.6 K, 55 K below the wall, and the slab beside the cold wall 191.7 K, 42 K above it; between, the interior falls from 362.3 to 247.7 K. The flux is $0.01702 \pm 0.0012$ W/m and $\kappa = 1.098 \pm 0.086 \times 10^{-11}$ W/K at 300 K, 0.55 standard errors from Chapman and Enskog'$s 1.145 \pm 0.10$. The thinner gas gives $0.93 \pm 0.12$, 1.74 standard errors from $1.145 \pm 0.069$. The two agree with each other at 1.2 standard errors: half the molecules, the same conductivity.

### Maxwell's air

Maxwell's Table IV (Phil. Trans. 156, 249 (1866), traced to the page images in `simulation/datasets/transport.py`) gives twelve experiments in four groups by pressure, from 0.50 to 29.90 inches of mercury, each the observed decrement L of the discs' swing beside L' calculated on the hypothesis that the viscosity is free of the density. The twelve residuals (L − L')/L' scatter by 0.86 percent each. From the lowest group to the highest, 54.6 times the density, the residual changes by $-0.0105 \pm 0.0070$; the air carries 0.877 of the decrement (his Table III), so the viscosity changes by $-0.012 \pm 0.008$. Kinetic theory's zero lies 1.50 standard errors away: agrees. A viscosity in proportion to the density would have changed by 53.6, 6700 standard errors away. One row of the table does not check: experiment 80's L − L' is +298 in units of $10^{-5}$, and the page prints +279; the L and L' are kept as printed.

::: figure maxwell
{{svg:tier12.maxwell_viscosity}}
Maxwell's twelve decrements (Table IV), each the observed over the calculated less one, against the pressure on a logarithmic scale (blue dots; the band their scatter, $\pm1\sigma$). Kinetic theory's viscosity, free of the density, draws the dashed zero; a viscosity in proportion to the density would climb the amber line and leave the frame before twice the lowest pressure.
:::

Maxwell also heated his air from 51 °F to 185 °F, a ratio of absolute temperatures of 1.2605, and read a ratio of viscosities of 1.2624, which he took as $\eta \propto T$. Hard bodies give $\eta$ ∝ $\sqrt{T}$, a ratio of 1.1227. Modern measurements of air lie between, near $T^{0.7}$: molecules soften as they hit harder. Maxwell printed no uncertainty for this ratio, so it stands as a statement, undecided (`stated`).

What the scene leaves out: a viscosity measured in a run, which needs walls that move along themselves; and a diffusion constant measured in a run, which needs a box many free paths wide. Both are given by the theory beside the one measured coefficient.

## A piston and the speed of sound

### The question

In 1687 Newton computed the speed of sound from the weight of air and the push of the barometer, and found 979 feet a second. Gunners timing the flash and the boom of a cannon found about 1142. For 129 years the gap of 17 percent stood. A gas of molecules answers it, and the answer runs through a piston: the work a moving wall does on a gas, and how fast the news of the push crosses it.

### A piston in the gas of discs

A disc that meets a wall moving at u along its normal n leaves as from a moving mirror, $v' = v + 2(u - v\cdot n)n$. Its kinetic energy changes by ½m(v'² − v²), and that change is the wall's work on it. Booked rebound by rebound, the gas's energy rises by the work, $\mathrm{dU} = W$, the first law with no heat; in [A piston slow and slammed](preset:PISTON_SLOW_AND_SLAMMED) a dense gas took $W = 6.715517398 \times 10^{-19}$ J and gained the same to a rounding bound of $2.6 \times 10^{-30}$ J (A12.94). The wall moves on a path fixed in advance, inside the box, and packs the gas at most to the fluid's end, a packing of 0.69 for discs (A12.94).

### The adiabat of hard bodies

Hard bodies hold no potential energy: two discs either overlap, which is forbidden, or do not touch. So the energy is all kinetic, $U = (d/2)$NkT, and the partition function splits into the momenta's part, which grows as $T^{(\mathrm{dN}/2)}$, and a configuration integral Q(V) that holds no T. The entropy is then $S = (d/2)$Nk $\ln T + k \ln$ Q(V) + constant (A12.95). A slow compression with no heat keeps S, and since $\mathrm{dU} = -P$ dV with P = NkTZ/V,

$(d/2) d \ln T = -Z d \ln$ V.

For points $Z = 1$, and T $V^{(2/d)}$ is constant: $P V^{\gamma}$ is constant with $\gamma = (d + 2)/d$, 2 in a plane and 5/3 in space, the ratio of the heats $c_p/c_v$ of a monatomic ideal gas. For discs, with the packing $\eta \propto 1/V$, the integral is

$$
\ln(T_1/T_0) = (2/d)[\ln(\eta_1/\eta_0) + F(\eta_1) - F(\eta_0)],
$$

$$
F(\eta) = \int_0^{\eta} (Z - 1)/\eta' d\eta'.
$$

Henderson'$s (Z - 1)/\eta = (2 - 7\eta/8)/(1 - \eta)^2$ splits as $(9/8)/(1 - \eta)^2 + (7/8)/(1 - \eta)$, so

$$
F = 9/(8(1 - \eta)) - (7/8) \ln(1 - \eta) - 9/8;
$$

for Carnahan and Starling's spheres

$$
F = (4\eta - 3\eta^2)/(1 - \eta)^2.
$$

In a box of 100 discs the walls thin the gas beside them (A12.35), and the adiabat is integrated by Simpson's rule with that thinning and without it; the two bound the estimate. A compression that ends at T where the adiabat ends at T_ad has produced the entropy $\Delta S = (d/2)$Nk $\ln(T/T_{\mathrm{ad}})$.

The dense gases of the preset are halved in area from a packing of 0.1082 to 0.2248. Points would end at 567.36 K; discs at 745.88 K with the walls' thinning and 775.26 K without. Four slow compressions, at 6 and 20 m/s, end at 748.64 to 772.46 K, inside that band, and their entropy produced, 0.4 to 3.5 k, is zero within the walls' estimate of $\pm 3.9$ k and a scatter of 1.7 k between seeds. A dense gas ends 32 percent hotter than an ideal one: its discs' own size leaves less room, and it pushes back harder.

### Slammed

The piston at 400 m/s moves at 95 percent of the dense gas's sound speed at the start, 423 m/s by the formula below, and drives a front at 937 m/s, which heats the gas it crosses from 273 K to 804 K (A12.96). The gas ends at 1516.46 K, twice the adiabat's temperature, and has produced $\Delta S = 71.0 \pm 3.9$ k. Each disc the front crosses is thrown from rest to the piston's speed in a few meetings, and the front returns from the far wall to cross the gas again; those crossings are irreversible. The extra $k \times 756$ K a disc holds is the work done on a gas that had no time to arrange itself.

### Sound: Newton's stiffness and Laplace's

A pulse runs at c with $c^2 = \partial P/\partial\rho$, the gas's stiffness against squeezing. Newton took the stiffness at a fixed temperature, $c_T^2 = P/\rho$. Laplace (1816) took it with no heat in or out, because a squeeze passes too fast for its heat to leave: $c^2 = \gamma P/\rho$. For hard discs, differentiating P = nkTZ$(\eta)$ along the adiabat gives

$$
c^2 = (\mathrm{kT}/m) [d(\eta Z)/d\eta + 2Z^2/d],
$$

and

$$
c_T^2 = (\mathrm{kT}/m) d(\eta Z)/d\eta.
$$

For points these are $\gamma$kT/m and kT/m. For the channels of [Newton against Laplace](preset:NEWTON_AGAINST_LAPLACE), 264 discs of argon's mass at a packing of 0.0524 and 273.15 K, $Z = 1.114$, $c = 375.46$ m/s and $c_T = 265.32$ m/s.

A piston at $u = 100$ m/s drives a front faster than c. Across a steady front mass, momentum and energy are kept (Rankine 1870, Hugoniot 1887): $\rho_0s = \rho_1(s - u)$, $P_1 = P_0 + \rho_0$su, and the energy per mass rises by $½(P_0 + P_1)(1/\rho_0 - 1/\rho_1)$. With Henderson's Z the front runs at $s = 467.93$ m/s; with the temperature held in place of the energy, Newton's, at 326.43 m/s. The root is bracketed by [c, c + 4u] and bisected (A12.96). To first order $s = c + \beta u/2$, $\beta = 1 + (\rho/c)\partial c/\partial\rho$ along the adiabat, $(\gamma + 1)/2$ for points.

Twelve channels pushed at once, the far wall's pressure averaged, read the arrival of the step's middle by the impulse balance: a step from $p_0$ to $p_2$ at t* inside a window gives $\int(p - p_0)\mathrm{dt} = (p_2 - p_0)$(t_late − t*). Its standard error comes from leaving out each channel in turn (A12.97). The front ran at $452.7 \pm 16.6$ m/s: $0.9 \sigma$ beyond Laplace's range, agreeing; $7.6 \sigma$ beyond Newton's, disagreeing. Less the push's share, $s - c = 92.4$ m/s, the small pulse's speed is $360 \pm 17$ m/s, against $c = 375.46$ m/s.

### Against the air and the argon of the laboratory

Newton's own figures (air 1/870 of water, quicksilver 13⅔ times water, the barometer at 30 inches) give a uniform air $H = 356$ 700 inches high, and his pendulum of two seconds a swing, 39⅕ inches long, gives $g = \pi^2L/s^2$, so $c_T = \sqrt{\mathrm{gH}} = \pi\sqrt{\mathrm{HL}}/s = 978.96$ feet a second, his 979 (A12.98). The 1142 feet he quotes came to him with no uncertainty, so the comparison is undecided. Run with dry air at 0 °C, $P/\rho = 101$ 325 Pa / 1.2929 kg/m³:

| Theory | Prediction | Moll and van Beek, 1823, $332.05 \pm 0.33$ m/s | Hardy, Telfair and Pielemeier, 1942, $331.44 \pm 0.05$ m/s |
|---|---|---|---|
| Newton, $\gamma = 1$ | 279.95 m/s | $158 \sigma$, disagrees | $1030 \sigma$, disagrees |
| Laplace 1816, $\gamma = 1.4954$ | 342.34 m/s | $31 \sigma$, disagrees | $218 \sigma$, disagrees |
| Laplace, $\gamma = 1.3748$ (Gay-Lussac and Welter) | 328.24 m/s | $11.5 \sigma$, disagrees | $64 \sigma$, disagrees |
| kinetic theory, $\gamma = 7/5$ | $331.24 \pm 0.34$ m/s | $2.5 \sigma$, agrees | agrees |

Moll and van Beek'$s \sigma$ is half the difference of their two nights, one degree of freedom. Laplace's idea was right in 1816 and his heats were wrong; the theory waited for $\gamma = 7/5$, which kinetic theory gives a diatomic molecule with five ways of holding energy (Boltzmann, 1876). The range of 0.1 percent on it is an estimate of what it leaves out: dry air's argon raises $\gamma$ by 0.0015, oxygen's vibration lowers it by some 0.0006, and the gas's departure from ideal moves c² by about $10^{-3}$ (A12.98). In argon, Moldover's resonator measured $307.82491 \pm 0.00023$ m/s at 273.16 K and zero pressure; $\sqrt{5\mathrm{kT}/3m}$ gives 307.8251 m/s, $0.7 \sigma$, and Newton'$s \sqrt{\mathrm{kT}/m}$ misses by $3 \times 10^5 \sigma$. Boltzmann's constant was fixed in 2019 from acoustic resonators of this kind, so the agreement to 1 part per million is partly by construction; $\gamma = 5/3$ against $\gamma = 1$ is decided outright.

### Newton's universe in a narrow tube

Newton's assumption comes true where the heat of a squeeze can leave in time. [Sound in a narrow tube](preset:SOUND_IN_A_NARROW_TUBE) gives the channels long walls held at 273.15 K (A12.17). Within the 130 ps the front takes, a disc crosses the 8 nm width about three times. The walls draw off 79 to 91 percent of the pistons' work, the books now $\mathrm{dU} = W + Q$ within $2.6 \times 10^{-31}$ J, and the gases end at 297 to 331 K, against 510 to 543 K in the adiabatic channels. The front's speed, $401.6 \pm 43.9$ m/s, agrees with both theories at eight seeds: the smaller step leaves the arrival less certain. The heat decides what the speed cannot: the gas behind the push stays within 60 K of its start, the condition of Newton's sound. Kirchhoff (1868) found the same in air: the speed falls toward $\sqrt{P/\rho}$ as a tube narrows to the depth $\sqrt{2D/\omega}$ that heat diffuses in a period, some 0.25 mm at 100 Hz.

### A universe with no meetings has no sound

[Sound where molecules never meet](preset:SOUND_WITHOUT_MEETINGS) bends A12.3. The piston's work still enters the gas, $\mathrm{dU} = W$ within $6 \times 10^{-33}$ J, and the discs it strikes still carry the push to the far wall, each at its own speed. In stretches of 30 ps the far wall's step reads 0.00, 0.00, 0.07, 0.31, 0.64, 0.55, 0.77, 1.13 of its rise; in our universe 0.01, −0.01, −0.03, 0.13, 0.72, 0.81, 1.02, 0.96. Without meetings the push arrives as a ramp spread over the discs' speeds; with them it arrives as a front. Rankine and Hugoniot need local equilibrium, which needs meetings, so they predict nothing for the free gas (A12.97). A speed of sound fixed by P and $\rho$ is a work of the meetings.

## Fluctuations

### The question

A gas in equilibrium is still. Its molecules are not: at any instant one half of a box holds a few more of them than the other. By how much? And why does the answer measure how hard the gas is to compress?

### The count in part of a box

Let N molecules each sit, independently, in a part of the box of share p. The count in the part is binomial: mean N p, variance N p (1 − p). For half a box of 400 discs that is 100, a standard deviation of 10 about 200. Molecules that take room are not independent: a disc in the part excludes others from its neighbourhood, and the count wanders less. In an open part of a large system, the grand canonical ensemble gives


$$
\langle\Delta N^2\rangle = k T \partial\langle N\rangle/\partial\mu = \langle N\rangle \cdot k T (\partial n/\partial P)_T = \langle N\rangle S(0),
$$


where the second step uses Gibbs and Duhem'$s n d\mu$ = dP at fixed T. S(0) is the gas's compressibility in units of the ideal gas's. With $\beta P = n Z(\eta)$ and $\eta$ in proportion to n,


$$
S(0) = 1 / [d(\eta Z)/d\eta].
$$


For Henderson's discs,

$$
d(\eta Z)/d\eta = (1 + 3\eta^2/8)/(1 - \eta)^2 + 2\eta (1 + \eta^2/8)/(1 - \eta)^3:
$$

at $\eta = 0.25$ it is

$$
1.819444 + 1.194444 = 3.013889,
$$

so $S(0) = 0.3318$. For Carnahan and Starling's spheres,

$$
d(\eta Z)/d\eta = (1 + 4\eta + 4\eta^2 - 4\eta^3 + \eta^4)/(1 - \eta)^4,
$$

and $S(0) = 0.4569$ at $\eta = 0.1$. A part of a closed box exchanges with the rest, so its count has N p (1 − p) S(0) of variance, the formula held to 3 percent for a part many molecules wide (A12.93).

::: figure structure
{{svg:tier12.structure_factor}}
The structure factor S(0), the share of the binomial variance a part of a box keeps, against the packing: Henderson's discs (blue) and Carnahan and Starling's spheres (green). The dots are the scenes' three gases.
:::

[Molecules in half a box](preset:COUNTS_IN_HALF_A_BOX) counts the discs in the left half of two boxes of 400, every 20 ps for 3 ns; the variance's error is the jackknife's over 20 blocks, since a count stays correlated while discs cross from half to half. In the dilute box the variance is $92.2 \pm 19$ against $92.20 \pm 2.8$. In the crowded one, at a packing of 0.15, it is $52.5 \pm 8.3$ against $52.24 \pm 2.4$, and independent points' 100 lies 5.7 standard errors away: crowding halves the wandering. [The same in space](preset:COUNTS_IN_SPACE), 400 spheres at a packing of 0.05: $56.1 \pm 4.3$ against $64.66 \pm 4.7$, and 100 lies 10 standard errors away. In boxes this small the bulk's packing is itself uncertain, between the whole box's and that of the box the centres reach (0.050 and 0.061 in the cube), and the predictions span both. The same gap shows in the gas core's pressure on the reachable box: the crowded plane reads $Z = 1.3928 \pm 0.0030$, between Henderson's 1.3880 at the whole box's packing and 1.4107 at the reachable one's. Its cause is the discs that crowd the walls (A12.35): Henderson's Z with the walls' excess taken out to first order is 1.3877, 1.7 standard errors from the run.

### The energy at a temperature

A system held at temperature T by a bath has the canonical distribution,

$$
p(E) \propto g(E) e^{(-E/\mathrm{kT})}.
$$

With

$$
Z = \Sigma e^{(-E/\mathrm{kT})},
$$

$$
\langle E\rangle = -\partial \ln Z/\partial\beta
$$

and

$$
\langle E^2\rangle - \langle E\rangle^2 = \partial^2 \ln Z/\partial\beta^2 = -\partial\langle E\rangle/\partial\beta = k T^2 C.
$$

The Ising lattices read their heat capacity exactly this way, from the energy's wandering: [every state counted](preset:ISING_EVERY_STATE_COUNTED) gives $C = 0.815 \pm 0.010$ k a spin from the fluctuations of $a 4 \times 4$ lattice at kT/$J = 2.5$, against 0.812515 from all 65 536 states.

### The fluctuation and the dissipation

The count's wandering is fixed by the compressibility, the response to a push on the walls; the energy's by the heat capacity, the response to a change of temperature; a Brownian grain's wandering, D, by its drag, the response to a pull $(D = \mathrm{kT}/\zeta)$. Each is an instance of one law: in equilibrium a system's spontaneous fluctuations are its response to a small force, times k T. The relative size of a fluctuation falls as 1/$\sqrt{N}$, so a gas of $10^{23}$ molecules is still to a part in $10^{11}$: [Ehrenfest's urns of 10, 100 and 1000 balls](preset:FLUCTUATIONS_SHRINK) show the fall.

## Order from spins: the Ising model

### The question

Iron heated past a definite temperature stops being a magnet, as Pierre Curie measured in 1895. Each atom's spin prefers to point along its neighbours'; heat jostles them. Can a pull to align and a temperature alone make a sharp change of state? Ising (1925) set the simplest model: spins $s = \pm1$ on a lattice, an energy


$$
E = -J \Sigma s_i s_j - \mu B \Sigma s_i,
$$


the first sum over neighbouring pairs. Temperature and field are reduced, t = kT/J and $h = \mu B/J$, so the lattice has no units of its own (A12.63).

### Sampling Boltzmann's weights

A lattice of $32 \times 32$ spins has $2^{1024}$ states; no count reaches them. Metropolis's rule (1953) walks among them: pick a site, propose to flip it, accept with chance $\min(1, e^{(-\Delta E/\mathrm{kT})})$. The flow from a state to another then equals the flow back when each state is weighted by $e^{(-E/\mathrm{kT})}$: detailed balance, and the chain spends in each state Boltzmann's share (A12.64). Successive states are correlated, so a mean's standard error is √(2 τ var/n), $\tau$ the integrated correlation time (A12.62). On a lattice small enough every state can be counted, and [every state counted](preset:ISING_EVERY_STATE_COUNTED) sets Metropolis beside the count on $a 4 \times 4$ square and $a 2 \times 2 \times 2$ cube: eight averages, each agreeing, the largest separation 1.66 standard errors.

### Below, at and above t_c

Onsager (1944) solved the square lattice exactly: it orders below kT_$c/J = 2/\ln$(1 + $\sqrt{2}$) = 2.269185. Kaufman (1949) solved the finite torus. [Spins below, at and above t_c](preset:ISING_ORDER_AND_DISORDER) runs three $32 \times 32$ lattices at 1.8, 2.269 and 3.2: their energies $-1.8598 \pm 0.0020$, $-1.423 \pm 0.032$ and $-0.7440 \pm 0.0026$ J a spin agree with Kaufman's −1.859304, −1.434001 and −0.745148. Order is a contest: energy favours aligned spins, entropy the many disordered arrangements, and $F = E - T S$ sets the exchange rate.

Yang (1952) proved the spontaneous magnetization,

$$
m = [1 - \sinh^{-4}(2J/\mathrm{kT})]^{(1/8)},
$$

which vanishes at $t_c$ as ($t_c$ − t)^(1/8). [Yang's magnetization](preset:ISING_SPONTANEOUS_MAGNETIZATION) reads $0.9112 \pm 0.0035$ at kT/$J = 2$ against 0.911319, and $0.790 \pm 0.013$ at 2.2 against 0.784755. The exponent 1/8 is measured in real magnets made of layers: $K_2$CoF₄'$s 0.123 \pm 0.008$, Rb₂CoF₄'$s 0.119 \pm 0.008$, and an iron film one atom thick on tungsten, $0.124 \pm 0.001$ (`simulation/datasets/ising.py`). Each agrees with 1/8, and Weiss's mean field, $\beta = 1/2$, is 47 to 376 standard errors away from them. Near a critical point only the number of axes and the symmetry of the order matter: universality.

A finite lattice has no sharp transition, so how does a run find $t_c$? Binder's cumulant,

$$
U = 1 - \langle m^4\rangle/(3\langle m^2\rangle^2),
$$

is 2/3 for an ordered lattice and 0 for a disordered one, and at $t_c$, where the lattice has no length of its own, it takes one value at every size: U* = $0.61067 \pm 0.00024$ on the square torus (Malakis and colleagues, 2014). [Binder's cumulant at Onsager's t_c](preset:ISING_ONSAGERS_TEMPERATURE) runs lattices of 8, 16 and 32 a side at 2.269185: $U = 0.6129 \pm 0.0010$, $0.6096 \pm 0.0013$ and $0.6110 \pm 0.0007$, 2.3, 0.8 and 0.4 standard errors from U*, while the heat capacity grows with size, 1.143, 1.550 and 1.848 k a spin, as $\ln$ L.

[Single flips slow down at t_c](preset:ISING_CRITICAL_SLOWING_DOWN) shows the price of sampling there: on the same lattice at $t_c$, Metropolis's energy error is 6.2 times Wolff's after the same 3800 samples, and its magnetization never turns over. Wolff's clusters (1989) grow with the bond probability 1 − $e^{(-2J/\mathrm{kT})}$, the lattice's own correlated clusters, and turn whole.

### A magnet's memory and its growth

[A magnet remembers its field](preset:ISING_HYSTERESIS) sweeps the field from +0.6 to −0.6 and back. Below $t_c$, at kT/$J = 1.5$, the lattice still holds $m = 0.988$ against $h = -0.08$, and still points down, $m = -0.893$, against $h = +0.43$: two ordered states and a barrier between them, a memory. Above $t_c$ it follows the field. [Domains coarsen after a quench](preset:ISING_QUENCH) drops a random lattice to kT/$J = 1$: its excess energy over equilibrium, about 4J/L for domains L sites across, falls from 0.364 at 10 sweeps to 0.182 at 50 and 0.085 at 200, near $t^{(-1/2)}$: domains grow as the square root of time (Allen and Cahn, 1979).

### One, two, three and four axes

[A chain of spins never orders](preset:ISING_CHAIN_NEVER_ORDERS): one wall between domains costs 2J and can sit at any of N bonds, a free energy 2J − kT $\ln$ N, negative at any T once N is large (Peierls). A ring of 256 at kT/$J = 0.8$ reads an energy $-0.8496 \pm 0.0018$ against the transfer matrix'$s -\tanh(1.25) = -0.848284$, and no magnetization. In two axes a wall is a line whose cost grows with its length, and the square orders. [Spins in three axes](preset:ISING_IN_SPACE): no exact solution exists in space; Ferrenberg, Xu and Landau's clusters on cubes up to $1024^3$ place the cube's $t_c$ at kT/$J = 4.511523$, 25 percent below Weiss's 6. Three cubes of $16^3$ read Binder'$s U = 0.6655 \pm 0.0001$ at kT/$J = 4$, ordered, $0.442 \pm 0.022$ at $t_c$, 1.1 standard errors from the cube's own U* = 0.4655 (Hasenbusch, 2010), and $-0.15 \pm 0.12$ at 5, disordered. [Spins in four axes](preset:ISING_FOUR_AXES): the four-axis lattice orders below kT_$c/J = 6.680$ (Lundow and Markström's computed $K_c = 0.1496947$), 16.5 percent below Weiss's 8. Weiss's error falls from 43 percent in a plane to 25 in space to 16.5 in four axes: the more neighbours, the better their average stands for each.

## Universes bent

Three of Tier 12's assumptions are switches on the Scene (Scene.bend), each checked in the code that enforces it, on the line of the check (A0.43).

[A gas whose molecules never meet](preset:MOLECULES_NEVER_MEET) bends A12.3: 400 argon discs started at one speed, 337.2 m/s, pass through one another. After a nanosecond and 4052 events, none of them a meeting, every disc still moves at 337.2 m/s; the speeds set against Maxwell and Boltzmann give $\chi^2 = 144$ 000 on 20 degrees. Yet the pressure reads $Z = 1.0018 \pm 0.0160$ and the temperature is 273.15 K: pressure and temperature are means over motion and need no collisions; the spread of speeds is the collisions' work. In our universe the same discs reach Maxwell's spread within a few collision times ([one speed becomes a spread](preset:MAXWELL_BOLTZMANN_FROM_ONE_SPEED)).

[A demon paid nothing](preset:DEMON_PAID_NOTHING) bends A12.83: the demon's memory is wiped with no stroke, no work and no heat. Szilard's engine then draws $0.992 \pm 0.005 k T \ln$ 2 of work a turn from one bath, and the net, the same 0.992, lies 184 standard errors from the second law's zero. Every stroke still keeps energy; entropy falls, by $k \ln$ 2 a turn. A universe with costless forgetting has perpetual motion of the second kind.

[Grains no molecule kicks](preset:GRAINS_NO_MOLECULE_KICKS) bends A12.90, above.

## Two and three axes

Every law of the tier is written for d axes, and the scene runs each in a plane and in space, the walks on a line as well.

| Law | In a plane | In space |
|---|---|---|
| equipartition | $T = E/(N k)$ | $T = 2E/(3 N k)$ |
| ideal gas | $P L^2 = N k T$, a force per length | $P V = N k T$, a force per area |
| free path | 1/(2$\sqrt{2} n \sigma$) | 1/($\sqrt{2} n \pi \sigma^2$) |
| hard bodies' Z | Henderson'$s (1 + \eta^2/8)/(1 - \eta)^2$ | Carnahan and Starling'$s (1 + \eta + \eta^2 - \eta^3)/(1 - \eta)^3$ |
| Brownian mean length / r.m.s. | $\sqrt{\pi}/2 = 0.8862$ | $\sqrt{8/3\pi} = 0.9213$ |
| $\eta$, $\kappa$ (Chapman and Enskog) | $\sqrt{m k T/\pi}/(2\sigma)$, $(2k/\sigma) \sqrt{\mathrm{kT}/\pi m}$ | $5\sqrt{m k T/\pi}/(16\sigma^2)$, $75k \sqrt{\mathrm{kT}/\pi m}/(64\sigma^2)$ |
| Prandtl number | 1/2 | 2/3 |
| Ising $t_c$ | 2.269185 (Onsager) | 4.5115 (Ferrenberg, Xu and Landau) |

A chain has no Ising order; four axes have the mean field's exponents. Our universe's three axes sit where the mean field gets the shape of a transition right and its numbers wrong.

## The trigger to leave: electrons faster than light

Maxwell and Boltzmann's distribution is Newton's mechanics read statistically, and Newton's mechanics has no speed limit. In a plane the share of molecules faster than a speed V is $e^{(-\mathrm{mV}^2/2\mathrm{kT})}$. For electrons at $10^9$ K, $m c^2/k = 9.1093837 \times 10^{-31} \times (299 792 458)^2 / 1.380649 \times 10^{-23} = 5.9299 \times 10^9$ K, and the share above c is $e^{(-2.96495)} = 5.157$ percent. [Electrons faster than light](preset:HOT_ELECTRON_GAS) draws 10 000 electrons at $10^9$ K: 520 move faster than light, beside $515.6 \pm 22.1$ expected, the fastest at 1.73 c. Bertozzi (1964) timed electrons from 0.5 to 15 MeV over 8.4 m at MIT and found every one slower than light, approaching c as the energy grew; at 15 MeV, $½ m v^2 = K$ would give 7.7 c. `tests/test_tier12_hot_electron_gas.py::test_no_electron_in_a_hot_gas_moves_faster_than_light` asks that no electron move faster than c, and fails (a strict expected failure). Nothing in Tier 12 knows that c is a limit. Tier 13b's relativity does, and its Maxwell and Jüttner distribution is the one whose $k T \ll m c^2$ limit is Maxwell and Boltzmann's.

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
| A12.71 | Quasi-static processes of an ideal gas: $P V = N k T$, $U = (f/2) N k T$, the first law along each leg |
| A12.72 | A cycle closes; its efficiency is its net work over the heat taken in; a regenerator's heat is counted neither in nor out |
| A12.73 | Molecules, a moving piston and a bath: $v' = 2u - v$ at the piston, a velocity drawn at the bath, the books kept rebound by rebound |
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
| A12.85 | Stokes's drag on a slow sphere, $\zeta = 6\pi \eta a$, the grain's Reynolds number below 0.01 |
| A12.86 | Einstein's relation, $D = k T / \zeta$; $N_A$ read from $\langle x^2$⟩ |
| A12.87 | The walk is the limit of Newton's law for the grain: an interval departing by more than $10^{-3}$ is refused |
| A12.88 | Perrin's atmosphere: the count falls by e over k T / (m' g) |
| A12.89 | Brownian grains on the scene's clock, read against 2 D t, Gauss's rings and $N_A$ |
| A12.90 | The liquid kicks its grains (bendable) |
| A12.91 | Transport in a dilute gas of hard bodies, Chapman and Enskog's first approximation within 3 percent plus 6 times the packing |
| A12.92 | Fourier's law read between a hot wall and a cold one, interior slabs only, $\Theta = ⅔$ $T^{(3/2)}$ fitted |
| A12.93 | The count in part of a box wanders by the compressibility, N p (1 − p) S(0) |
| A12.94 | A piston: a wall moving on a path fixed in advance, $v' = v + 2(u - v\cdot n)n$, $\mathrm{dU} = W$ booked rebound by rebound |
| A12.95 | The adiabat of hard bodies: $(d/2) d \ln T = -Z d \ln$ V, T $V^{(2/d)}$ fixed for points, the entropy produced (d/2)Nk $\ln(T/T_{\mathrm{ad}})$ |
| A12.96 | A front driven by a piston crosses by Rankine and Hugoniot; Newton's front holds T |
| A12.97 | A piston's readings: $\mathrm{dU} = W + Q$, the adiabat read at rest, a front's arrival by the impulse balance and its profile |
| A12.98 | Newton's and Laplace's sound run from the figures of their time and of ours |

### Concept to code

| Concept | Code |
|---|---|
| a gas of hard discs or spheres, stepped event by event | `engine/tier12_thermodynamics/gas.py`: `Disc`, `HardDiscGas`; `meeting.py`, `heap.py`, `cells.py`, `walls.py` |
| temperature and pressure | `engine/tier12_thermodynamics/diagnostics.py`: `temperature`, `pressure`, `virial_pressure`; `HardDiscGas.pressure`, `volume` |
| the spread of speeds and the chi-squared test | `distributions.py`: `maxwell_boltzmann`, `shell_marginal`, `effusion`, `effusion_density`, `knudsen`, `speed_test`; `statistics.py` |
| a gas in the scene, its readings | `simulation/gases.py`: `Scene.add_gas`, `set_gas_hole`, `reverse_gas`; `simulation/gas_readings.py` |
| Boyle's table | `simulation/datasets/thermal.py`: `THERMAL` |
| a quasi-static leg | `engine/tier12_thermodynamics/cycles.py`: `isothermal`, `adiabatic`, `isochoric`, `isobaric` |
| a cycle, its efficiency | `cycles.Cycle`, `carnot`, `otto`, `stirling`, `diesel`, `carnot_efficiency`, `curzon_ahlborn` |
| molecules and a piston | `engine/tier12_thermodynamics/piston.py`: `PistonGas` |
| an engine in the scene | `simulation/engines.py`: `Scene.add_heat_engine` |
| its readings | `simulation/system_readings.py`: `heat_engine`, `velocity_histogram` |
| the plants | `simulation/datasets/engines.py`: `ENGINES` |
| $\Omega(N, q)$, $S = k \ln$ W, 1/T = dS/dU | `engine/tier12_thermodynamics/counting.py`: `einstein_multiplicity`, `pair_table`, `solid_temperature` |
| hops, urns, a ring | `counting.EinsteinPair`, `Urns`, `KacRing`, `mean_recurrence`, `kac_prediction` |
| counted systems in the scene | `simulation/counted.py`: `add_einstein_solids`, `add_urns`, `add_kac_ring`, `reverse_ring` |
| van der Waals, Maxwell's line | `engine/tier12_thermodynamics/van_der_waals.py`: `pressure`, `spinodal`, `coexistence`, `liquid_share`, `constants` |
| a fluid in the scene | `simulation/fluids.py`: `add_van_der_waals`; `system_readings.fluid` |
| carbon dioxide | `simulation/datasets/carbon_dioxide.py`: `CARBON_DIOXIDE` |
| Szilard's engine, Landauer's erasure | `simulation/demon.py`: `add_szilard_engine`; `system_readings.szilard` |
| Brownian grains: drag, Einstein's relation, the walk, the rings | `engine/tier12_thermodynamics/brownian.py`: `drag_coefficient`, `diffusion_constant`, `check_walk`, `normal_pair`, `ring_shares`, `shape_test`, `avogadro` |
| grains in the scene, their readings | `simulation/brownian.py`: `Scene.add_brownian_grains`; `system_readings.grains` |
| Perrin's measurements | `simulation/datasets/brownian.py`: `BROWNIAN` |
| $\eta$, $\kappa$, D of hard bodies | `engine/tier12_thermodynamics/transport.py`: `viscosity`, `conductivity`, `self_diffusion`, `model_error`, `line_fit` |
| a hot wall and a cold one, the flux and the gradient | `Scene.set_gas_wall`; `HardDiscGas.wall_heat`; `simulation/transport_readings.py`: `conduction` |
| Maxwell's viscosity of air | `simulation/datasets/transport.py`: `TRANSPORT` |
| S(0), the count in part of a box | `engine/tier12_thermodynamics/fluctuations.py`: `structure_factor`, `part_variance`; `gas_readings.half_count` |
| universes bent: molecules that never meet, free erasure, grains unkicked | `simulation/thermal_bends.py`: A12.3, A12.83, A12.90 |
| a piston, its work and the adiabat of hard bodies | `engine/tier12_thermodynamics/moving_wall.py`: `MovingWall`; `equations_of_state.py`: `adiabat_temperature`, `adiabat_in_box`, `hard_body_entropy_change`; `Scene.set_gas_piston` |
| sound and a front driven by a piston | `equations_of_state.py`: `sound_speed`, `shock_speed`, `piston_front`; `simulation/piston_readings.py`: `piston`, `sound` |
| Newton's and Laplace's sound against measurement | `simulation/datasets/sound_history.py`: `SOUND_HISTORY`; `simulation/datasets/sound.py`: `ARGON_SOUND`; `simulation/presets/tier12_piston.py` |
| electrons faster than light, the trigger | `gas_readings.faster_than_light`; `tests/test_tier12_hot_electron_gas.py` |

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
- A. Einstein, *Annalen der Physik* 17, 549 (1905); L. S. Ornstein, *Proc. Amsterdam* 21, 96 (1919); J. Perrin, *Annales de chimie et de physique* (8) 18, 5 (1909), translated by F. Soddy as *Brownian Movement and Molecular Reality* (1910), and *Atoms*, translated by D. Ll. Hammick (1916). Feynman, *Lectures on Physics* I, ch. 41 (the Brownian movement).
- J. C. Maxwell, *Philosophical Magazine* 19, 19 (1860), and *Philosophical Transactions* 156, 249 (1866); S. Chapman and T. G. Cowling, *The Mathematical Theory of Non-uniform Gases* (1970), ch. 10; D. M. Gass, *Journal of Chemical Physics* 54, 1898 (1971). Feynman, *Lectures on Physics* I, ch. 43 (diffusion).
- L. S. Ornstein and F. Zernike, *Proc. Amsterdam* 17, 793 (1914): the count's fluctuation and the compressibility.
- E. Ising, *Zeitschrift für Physik* 31, 253 (1925); L. Onsager, *Physical Review* 65, 117 (1944); B. Kaufman, *Physical Review* 76, 1232 (1949); C. N. Yang, *Physical Review* 85, 808 (1952); N. Metropolis et al., *Journal of Chemical Physics* 21, 1087 (1953); U. Wolff, *Physical Review Letters* 62, 361 (1989); M. Kardar, *Statistical Physics of Fields* (2007), ch. 1 to 4 and 7 (MIT 8.334).
- W. Bertozzi, *American Journal of Physics* 32, 551 (1964); F. Jüttner, *Annalen der Physik* 34, 856 (1911): the trigger to Tier 13b.
- A. Bellemans, Physica 28, 617 (1962): the density near a wall as a cluster expansion; D. Henderson, L. Blum and J. L. Lebowitz, J. Electroanal. Chem. 102, 315 (1979): the contact theorem; N. Clisby and B. M. McCoy, J. Stat. Phys. 122, 15 (2006); J. Kolafa and M. Rottner, Mol. Phys. 104, 3435 (2006); J. Tian, Y. Gui and A. Mulero, arXiv:1606.07180 (2016), their Tables 1 and 2.
- I. Newton, Principia, 3rd ed. (1726), Book II, Proposition 50, Scholium; P.-S. Laplace, Annales de chimie et de physique 3, 238 (1816); G. Moll and A. van Beek, Phil. Trans. R. Soc. 114 (1824); H. C. Hardy, D. Telfair and W. H. Pielemeier, J. Acoust. Soc. Am. 13, 226 (1942); M. R. Moldover et al., J. Res. NBS 93, 85 (1988); B. S. Finn, Isis 55, 7 (1964): sound from Newton to Laplace. W. J. M. Rankine, Phil. Trans. 160, 277 (1870); H. Hugoniot, J. de l'École polytechnique 57, 3 (1887); G. Kirchhoff, Ann. Phys. 210, 177 (1868); D. Henderson, Mol. Phys. 30, 971 (1975). Feynman, Lectures on Physics I, ch. 47 (sound) and 39 (the kinetic theory of gases).
- R. C. Miller and P. Kusch, *Phys. Rev.* 99, 1314 (1955), through its figure as reproduced in P. J. Llanos, J. K. Miller and G. R. Hintz, arXiv:1312.0166 (2013), Figure 6 (a secondary source, digitised); MIT 8.333 (Kardar), Lec. 7: the flux through an opening.
