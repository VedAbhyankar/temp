# Tier 11d: optics, light in matter and where rays come from

A plane wave of light falls straight onto a slab of glass of index 1.5. Four parts in a hundred come back. The rest go
on, slower, and bend if the wave came in aslant. Tier 11c's grid carries Maxwell's waves through empty space at c, cell
by cell, and its plan's last test sends it at that slab. The grid holds vacuum alone,
`grid.set_permittivity(region, 2.25)` raises an AttributeError. The wave passes the slab's place untouched
(`docs/project/plans/archive/tier11d.md`, the trigger).

Glass consists of charges, and Tier 11a and 11b know how a charge answers a field. What they cannot say  is how billions
of shaken electrons add up to a wave. That wave runs slower, turns at a surface and sends back a few percent.

The question is old. In the second century Ptolemy set a disc marked in degrees upright in a basin, half under water. He
read where a sight line through the water met the rim for incidences of 10° to 80°. His table (D11d.1) is the first
measurement of refraction that survives. 

This tier sets it beside the law that took fifteen centuries to find. The
modern figure for the slab is N-BK7, the commonest optical glass. Its catalogue index $n_d = 1.51680$ at 587.6 nm
(D11d.6) gives a reflection of 4.2165% at normal incidence, computed below, and
`tests/test_tier11d_light_at_a_boundary.py::test_a_plane_wave_meets_glass_and_four_percent_reflects` passes on it.

This tier adds light in matter. Every law is a closed form in complex arithmetic with proven ranges. Rays are the
short-wavelength limit of the wave: traced exactly through glass, water and air whose indices come from measured
formulas. The measurements of its history, from Ptolemy to Foucault and Michelson, stand beside the predictions, each
with its source and its uncertainty.

## Why light slows in glass

### Shaken electrons and a late wave

A light wave passing through glass shakes each electron in it. Model an electron as a charge q of mass m bound by a
spring of natural angular frequency $\omega_0$. Drive it with the wave's field $E_0 e^{(i\omega t)}$, in Feynman's sign
convention for this section. Its steady displacement is


$$
x = (q E_0 / m) / (\omega_0^2 - \omega^2) e^{(i\omega t)}.
$$


Take a thin sheet of such electrons, N per cubic metre, thickness $\Delta z$, across the wave's path. Each electron
radiates. Summed over the sheet, their waves add, far from it, to a plane wave proportional to the electrons' velocity
$i\omega x$ (Feynman, Vol. I, §30-7):


$$
E_{\text{sheet}} = -q N \Delta z (i\omega x) / (2 \epsilon_0 c).
$$


Below the resonance, $\omega$ < $\omega_0$, x is in step with the passing field. The factor −i puts the sheet's wave a
quarter cycle late against it (Feynman, Vol. I, ch. 31). The wave beyond the sheet is the passing wave plus the sheet's:


$$
E_0 (1 - i \omega (N q^2 / (2 \epsilon_0 m (\omega_0^2 - \omega^2))) \Delta z / c) \approx E_0 e^{(-i \omega (n - 1) \Delta z / c)},
$$


with

$$
n - 1 = N q^2/(2 \epsilon_0 m (\omega_0^2 - \omega^2)).
$$

A delay of $(n - 1) \Delta z/c$ per sheet is the delay of a wave that crosses the sheet at c/n. Through many sheets the
delays add: light in the glass runs at c/n. Where the field each electron feels is the wave's mean field, the sum
through a thick medium gives


$$
n^2 = 1 + N q^2 / (\epsilon_0 m (\omega_0^2 - \omega^2)),
$$


and its first-order term, for n close to 1, is the thin-sheet result: $\sqrt{1 + x}$ and 1 + x/2 differ by at most
$x^2/8$. So the simplified formula agrees with the general one within (n − 1)²/2, $3.7 \times 10^{-8}$ for air at
$n - 1 = 2.7 \times 10^{-4}$. In a dense medium the neighbours' near fields add Lorentz's correction, and the law
becomes

$$
(n^2 - 1)/(n^2 + 2) = N \alpha/(3 \epsilon_0),
$$

$\alpha$ the polarizability of one molecule (Feynman, Vol. II, ch. 32): the Lorentz–Lorenz form, which IAPWS fits for
water.

The response stays in proportion to the field while the light's field is small beside the atoms' own, about $10^{11}$
V/m. Past that is nonlinear optics, left out. Glass and water are not magnetic in light's fields, $\mu_r = 1$, and n =
$\sqrt{\epsilon_r}$.

### Sellmeier's formula, earned

Write the frequencies as vacuum wavelengths, $\omega = 2\pi c/\lambda$ and $\omega_0 = 2\pi c/\lambda_0$. Then

$$
\omega_0^2 - \omega^2 = (2\pi c)^2 (\lambda^2 - \lambda_0^2)/(\lambda^2 \lambda_0^2),
$$

and each kind j of bound electron adds


$$
n^2 - 1 = \Sigma_j B_j \lambda^2 / (\lambda^2 - C_j), B_j = N_j q^2 \lambda_j^2 / (4\pi^2 \epsilon_0 m c^2), C_j = \lambda_j^2.
$$


This is Sellmeier's formula (A11.62), with its constants fitted to a glass's measured indices. SCHOTT's N-BK7 has three
terms (D11d.6): $B = 1.039612120$, 0.231792344, 1.010469450 and $C = 0.006000699$, 0.0200179144, $103.56065300 \mu m^2$.
The resonances lie at $\sqrt{C}$: 77.46 nm and 141.5 nm in the ultraviolet, $10.18 \mu m$ in the infrared. Visible light
lies between them, so n falls as $\lambda$ rises. Its values are 1.53085 at 400 nm, 1.51673 at 589.3 nm, 1.51306 at 700
nm, each with a range of $7 \times 10^{-16}$ from the arithmetic. The formula reproduces all twenty indices SCHOTT
prints, from 312.6 nm to 2325.4 nm, within $1.5 \times 10^{-5}$ (`tests/test_tier11d_data.py`).

The engine refuses a wavelength outside that span (A11.62). The datasheet states no tolerance for a melt. So the
catalogue's digits carry no uncertainty here and the engine draws no comparison from them. Nor does it say whether its
indices refer to air or to vacuum. The engine reads them against vacuum.

Read against air, every N-BK7 index would rise by n (n_air − 1) = 4.1 × 10⁻⁴. The critical angle in air would fall by
0.014° and the 64° prism's least deviation would rise by 0.042°. These shifts are larger than the ranges quoted for them
below, which are ranges on the reading against vacuum.

Far from every resonance, $\lambda^2 \gg C$ for the ultraviolet terms,

$$
\lambda^2/(\lambda^2 - C) = 1 + C/\lambda^2 + C^2/\lambda^4 + \ldots,
$$

and n falls to Cauchy's two-term formula $n = A + B/\lambda^2$, a labelled fit that `indices.cauchy_through` puts
exactly through two measured lines.

Water's index comes from the IAPWS formulation of 1997 (D11d.7), a Lorentz–Lorenz form in density, temperature and
wavelength. At 20 °C and 589.3 nm it gives 1.333349 against vacuum and, divided by air's index, 1.33299 against air, the
tabulated 1.3330. The release states $1.5 \times 10^{-5}$ as the largest departure of the validated data from 400 to 700
nm. The engine carries it as the range of every water index.

Air's index comes from the modified Edlén equation
(D11d.9). It is 1.000272 at 20 °C, 101 325 Pa and 589.3 nm, with a range of $1.9 \times 10^{-7}$, Edlén against Ciddor
$(1.6 \times 10^{-7})$ plus Birch and Downs'$s 3 \times 10^{-8}$. Each figure keeps the uncertainty its source gives.

### Two speeds

A crest runs at the phase speed c/n. A pulse is a sum of waves of nearby colours. Its envelope runs where their phases
agree, at the group speed $d\omega/\mathrm{dk}$. With $k = n \omega/c$,


$$
\mathrm{dk}/d\omega = (n + \omega \mathrm{dn}/d\omega)/c, \text{and} \text{since} d\lambda/d\omega = -\lambda/\omega, n_g = n - \lambda \mathrm{dn}/d\lambda.
$$


For N-BK7 at 589.3 nm, `indices.group_index` gives

$$
n_g = 1.54116 \pm 3.7 \times 10^{-6}:
$$

a pulse runs 1.6% slower than a crest. The derivative is a central difference whose error the same difference at half
the step estimates, and that estimate is the range.

### Light slower in water: Foucault, 1850

The two theories of light disagreed on one plain fact. Newton's corpuscles feel a pull into the denser medium at its
surface. Their speed along the surface stays constant, and their speed across it grows, so

$$
v_1 \sin \theta_1 = v_2 \sin \theta_2,
$$

and Snell's law $\sin \theta_1/\sin \theta_2 = n$ then needs $v_2 = n v_1$: light faster in water. The wave theory
(below) needs $v_2 = v_1/n$: slower.

Foucault sent light from a turning mirror along two paths, one through a tube of water at most 3 m long. He compared the
deviations of the two returned images (D11d.10, Comptes rendus 30, 551). The image whose light had crossed the water
deviated more: the water's light took longer. He states the deviations "nearly in proportion to the indices" and that a
deviation over his 4 m path was observable to a thirtieth of its size. The deviation grows with the light's time on the
path.

If the water filled 3 m of a 4 m path (an estimate of the arrangement; the memoir gives the two lengths
separately). The wave theory puts the water image's deviation at $(3 n + 1)/4 = 1.25$ times the air image's and the
corpuscles at $(3/n + 1)/4 = 0.81$ times. On opposite sides, each more than five times his resolution of a thirtieth
from equality.

The engine decides the sign. The size he gives in words alone, with no figure and no uncertainty. So a comparison of
sizes is undecided.

[Foucault's water: light slower than in air](preset:LIGHT_SLOWER_IN_WATER) sends two rays 3 m: one through water, one
through air beside it. Their fronts stand where each path's optical length $\Sigma n L$ reaches c t (A11.77). At the
stop, 15 ns, the air ray's path has optical length 3.898788 m and the water ray's 4.898018 m. The water's front falls
behind by $(1.333349 - 1.000272) \times 3 m / c = 3.333$ ns, the readings' 16.338 ns against 13.005 ns. Newton's
corpuscles would have put it about 2.50 ns ahead.

### Light's speed in space: Foucault, 1862

Twelve years later Foucault turned the same mirror on light's speed itself, "la vitesse absolue de la lumière dans
l'espace" (C. R. 55, 501, 1862; the LIGHT_SPEED dataset). He folded his line to 20 m. The returned image's displacement
gave the time of the round trip. He gave "en nombre rond, 298 millions" of metres a second, against the 308 million
"suivant les données reçues", and bounded the corrections it might need at 500 000 m/s.

Read as a maximum, that bound gives $\sigma = 500$ 000/$\sqrt{3} = 288$ 675 m/s (DATA.md). His figure is a speed in
vacuum. So the prediction beside it is the exact c that defines the metre, 299 792 458 m/s: the gap is 1 792 458 m/s,
0.598% of c, and $6.21\sigma$: it disagrees. His figure lay 4.6 times nearer c than the 308 million it replaced, and his
bound was too small.

[Foucault's turning mirror: the speed of light in space](preset:FOUCAULT_SPEED_OF_LIGHT_1862) runs a ray of 589.3 nm out
20 m of air to a mirror and back. Its front stands at $x = 11.988$ m at 40 ns. It has turned at the mirror by 80 ns and
stands at 16.023 m, and at 130 ns is 1.038 m short of home. The round trip takes $40 m \times 1.000272/c = 133.46$ ns,
0.04 ns more than in space. At Foucault's speed the same trip would take 134.23 ns. The evidence row sets c beside his
$2.98 \times 10^8 \pm 2.89 \times 10^5$ m/s: $6.21\sigma$, disagrees.

## Angles from sines

Optics asks for angles: $\asin$ for Snell's law, $\atan$ for Brewster's angle, $\acos$ for the bow. Tier 1 holds sine
and cosine as series with proven ranges (A1.8). The inverse functions come from them without a series of their own
(A11.67). Where $\sin$ rises on an interval, the angle whose sine is y lies between two angles a and b whose proven
sines satisfy $\sin a \le y \le \sin$ b. `functions._bracket` starts from the float estimate and widens until both
checks pass. Beyond $|y| = ½$ the sine is flat near the top and a bracket is wide, so the half angle is used:


$$
\asin(y) = \pi/2 - 2 \asin(\sqrt{(1 - y)/2}).
$$


The engine holds an argument whose range reaches past 1 at the end, since every sine lies within [−1, 1]. The engine
refuses one wholly past 1, and Snell's law turns that refusal into total reflection (below). The engine sums the
exponential after halving its argument k times to $|x/2^k| \le ½$ and squared back; $\sinh$ and $\cosh$ follow. The
engine sums Bessel's $J_0$ and $J_1$ from their alternating series. The first term left out bounds the rest, for the
round aperture and the fibre.

### Phasors

A steady wave of one colour is a phasor: its field at a point is the real part of $a e^{(-i\omega t)}$. A carries the
amplitude and the phase in one complex number. Two waves meeting at a point add as phasors. Reflection multiplies by a
complex coefficient. A `Complex` is a pair of quantities of one dimension, each with its own range (A11.58), and
$e^{(i\theta)} = \cos \theta + i \sin \theta$ comes from Tier 1's series.

The check is Euler's: the engine'$s e^{(i\pi)}$ is
$(-1 \pm 2.2 \times 10^{-15}) + i (2.3 \times 10^{-16} \pm 1.1 \times 10^{-15})$, which holds −1. A square root whose
range reaches across the negative real axis, the cut where the root jumps sign, is undecided and refused.

## Crests that keep in step

### The boundary conditions

Maxwell's laws in integral form. Applied to a thin loop and a thin box that straddle a boundary between two media, fix
what passes across it. Shrink the loop until its short sides vanish. The circulation of E equals minus the rate of
change of the flux through a loop of no area, zero. 

So the tangential E is the same on both sides. The same loop for H
gives the tangential H continuous where no surface current flows. The box gives the normal $D = \epsilon E$ and the
normal B continuous. Every law of reflection and refraction below follows from these four.

### Snell's law

A plane wave meets a flat boundary. Along the boundary, the incident, the reflected and the transmitted waves must rise
and fall together at every point and moment. Otherwise the tangential E would match at one point and fail at the next.
Each wave varies along the surface as $e^{(i k_x x)}$. So their wavenumbers along the surface agree:


$$
k_1 \sin \theta_1 = k_1 \sin \theta_r = k_2 \sin \theta_2, k = 2\pi n / \lambda,
$$


with $\lambda$ the vacuum wavelength and each angle measured from the normal. The first equality gives the law of
reflection, $\theta_r = \theta_1$. The second gives Snell's law,


$$
n_1 \sin \theta_1 = n_2 \sin \theta_2.
$$


A plane wave at 30° into N-BK$7 (n_d = 1.51680)$ turns to

$$
\asin(\sin 30^\circ/1.51680) = 19.247^\circ,
$$

and at $n = 1.5$ to 19.471° (`fresnel.snell`, its range $1.4 \times 10^{-13}$ degrees).

### Ptolemy's table against the sine law

Ptolemy's pairs for air into water (D11d.1, A. M. Smith's translation of the Optics, Book V, Table V.1). They stand
below beside Snell's law with water's index against air, $1.33299 \pm 1.5 \times 10^{-5}$ at 20 °C and 589.3 nm
(D11d.7). Smith states the table's accuracy as "to within around half a degree". Read as a bound a on a rectangular
distribution, it gives $\sigma = a$/$\sqrt{3} = 0.289^\circ$ (DATA.md). The engine reads the predictions from
[Ptolemy's table of refraction](preset:PTOLEMY_AGAINST_SNELL), whose eight rays enter water at Ptolemy's incidences:

| Incidence | Ptolemy | Snell, $n = 1.33299$ | Ptolemy − Snell | Separation | Verdict | Each pair's own index |
|---|---|---|---|---|---|---|
| 10° | 8° | 7.4852° | +0.51° | $1.78\sigma$ | agrees | 1.2477 |
| 20° | 15½° | 14.8673° | +0.63° | $2.19\sigma$ | agrees | 1.2798 |
| 30° | 22½° | 22.0304° | +0.47° | $1.63\sigma$ | agrees | 1.3066 |
| 40° | 29° | 28.8303° | +0.17° | $0.59\sigma$ | agrees | 1.3259 |
| 50° | 35° | 35.0774° | −0.08° | $0.27\sigma$ | agrees | 1.3356 |
| 60° | 40½° | 40.5181° | −0.02° | $0.06\sigma$ | agrees | 1.3335 |
| 70° | 45½° | 44.8258° | +0.67° | $2.34\sigma$ | agrees | 1.3175 |
| 80° | 50° | 47.6291° | +2.37° | $8.21\sigma$ | disagrees | 1.2856 |

The sine law agrees with every entry to 70° and disagrees at 80°, where Ptolemy's 50° lies 2.37° above it, $8.21\sigma$.
The scan of Table V.1 is unclear at 40°; the text reads 29°, used here.

The table hides a second finding. Its first differences are 7½°, 7°, 6½°, 6°, 5½°, 5°, 4½°. The second differences are
−½° at every step, exactly, a property no set of independent readings has (`tests/test_tier11d_data.py`). Solve
$r = a i + b i^2$ through the first two pairs: $10a + 100b = 8$ and $20a + 400b = 15½$ give $b = -0.0025$ and
$a = 0.825$, and


$$
r = 0.825 i - 0.0025 i^2
$$


reproduces all eight entries. His glass table (Table V.2) follows $r = 0.725$ i − 0.0025 i², with the same second
difference. Ptolemy read some angles and filled the rest by an arithmetic rule, as Smith's notes 8 and 9 observe. The
residuals against the sine law show it. They form an S, positive at small angles, near zero at 50° and 60°, then rising,
a systematic curve far from random scatter. Each pair's own index, $\sin i/\sin$ r, runs from 1.248 up to 1.336 and back
to 1.286, where a law of sines would give one number.

The index fitted to the whole table, least squares in $\ln$(table/Snell), is 1.3057 (`ptolemy_fitted_index`). Its
residuals keep the S: +0.36° at 10°, −1.05° at 60°, +1.04° at 80°. $A \sigma$ estimated from that scatter would be
circular. So no verdict comes from it (DATA.md, rule 3). The verdicts above use Smith's stated half degree.

The sine law had to wait. Ibn Sahl drew it for burning lenses in Baghdad around 984. Thomas Harriot found it in 1602 and
Willebrord Snell around 1621, neither publishing. Descartes printed it in 1637, and Fermat derived it from least time in
1662 (below).

### Fresnel's coefficients

Take s-light, its E across the plane of incidence along y, . Let $E_i$, $E_r$ and $E_t$ be the incident, reflected and
transmitted amplitudes at the surface. In a medium of index n a plane wave's H is $(n/Z_0) \hat{k} \times E$, $Z_0$ the
impedance of vacuum. Tangential E continuous:


$$
E_i + E_r = E_t.
$$


Tangential H continuous, its component along the surface carrying $\cos \theta$:


$$
n_1 \cos \theta_1 (E_i - E_r) = n_2 \cos \theta_2 E_t.
$$


Put the first into the second and solve. With $c_1 = \cos \theta_1$ and $c_2 = \cos \theta_2$,


$$
r_s = E_r/E_i = (n_1 c_1 - n_2 c_2)/(n_1 c_1 + n_2 c_2), t_s = 1 + r_s = 2 n_1 c_1/(n_1 c_1 + n_2 c_2).
$$


For p-light, E in the plane of incidence, H lies along y and is wholly tangential: $n_1 (E_i + E_r) = n_2 E_t$, and the
tangential E gives $c_1 (E_i - E_r) = c_2 E_t$. Eliminate $E_t$:


$$
r_p = (n_2 c_1 - n_1 c_2)/(n_2 c_1 + n_1 c_2), t_p = 2 n_1 c_1/(n_2 c_1 + n_1 c_2).
$$


`fresnel.Coefficients` holds the general form with the permeabilities $\mu_1$ and $\mu_2$, which reduces to these at
$\mu = 1$ (A11.57). The power reflected is $R = |r|^2$. The power transmitted per unit area of surface carries the
second medium's impedance and the beam's change of width: $T = (n_2 c_2/(n_1 c_1))$ |t|². For s, with $a = n_1c_1$ and
$b = n_2c_2$,

$$
R + T = ((a - b)^2 + 4\mathrm{ab})/(a + b)^2 = 1:
$$

no power goes missing at a boundary between two lossless media. The engine computes T as 1 − R, refuses it for an
absorbing medium, and checks R + T against 1 within $10^{-14}$ at five angles for both polarizations.

At normal incidence $c_1 = c_2 = 1$, $r_s$ becomes ($n_1$ − $n_2$)/$(n_1$ + $n_2$) and $r_p$ its negative. The sign
follows the convention that takes p-light's E in the plane of incidence; both give


$$
r = (n_1 - n_2)/(n_1 + n_2), R = ((n_1 - n_2)/(n_1 + n_2))^2:
$$


0.04 exactly for $n = 1.5$, and $(0.51680/2.51680)^2 = 4.21646$% for N-BK7 at $n_d$, the trigger's figure, its range
$4 \times 10^{-17}$. The simplified formula agrees with the general one near normal incidence, and the engine measures
how near. Unpolarized light's reflection, the mean of $R_s$ and $R_p$, departs from 4.21646% by $9.4 \times 10^{-7}$ at
5°, $1.58 \times 10^{-5}$ at 10°, $2.7 \times 10^{-4}$ at 20° and $1.56 \times 10^{-3}$ at 30°. Doubling the angle from
5° to 10° multiplies the departure by 16.9. The mean departs as $\theta^4$, since $R_s$ rises and $R_p$ falls by equal
amounts at order $\theta^2$. Within 10° of the normal, the normal formula holds to $4 \times 10^{-4}$ of itself.

| Incidence on N-BK7, $n = 1.51680$ | $R_s$ | $R_p$ | Unpolarized |
|---|---|---|---|
| 0° | 4.2165% | 4.2165% | 4.2165% |
| 30° | 6.0661% | 2.6783% | 4.3722% |
| 45° | 9.5978% | 0.9212% | 5.2595% |
| 56.6038°, Brewster's angle | 15.5287% | $1.1 \times 10^{-27}$ % | 7.7644% |
| 60° | 18.2347% | 0.1570% | 9.1959% |
| 80° | 54.5142% | 23.5751% | 39.0447% |

Each figure carries a range below $10^{-14}$ from the arithmetic. N-BK7's catalogue index carries no stated tolerance.
So the table is the law's, for that index.

Going from a lower index to a higher, r is negative at normal incidence. The reflected wave flips by half a wave. From
glass to air it is positive. That flip makes the thinnest part of a soap film black and the centre of Newton's rings
dark (below).

## Where rays come from

### Fermat's principle from waves

Huygens drew every point of a wavefront as a source of wavelets. Fresnel gave each wavelet its phase, $2\pi L/\lambda$
along an optical path of length $L = \int n \mathrm{ds}$. Light arriving at a point is the sum of the wavelets over
every path from the source. Along most paths a small change of route changes L by many wavelengths, and neighbouring
paths arrive with every phase and cancel. Near a path where L is stationary, its first variation zero, neighbours arrive
within a fraction of a wavelength of one another and add.

The ray is that path (Feynman, Vol. I, ch. 26; his QED (1985) draws the same sum as arrows). Fermat's principle is the
rule that survives as $\lambda \to 0$:


$$
\delta \int n \mathrm{ds} = 0.
$$


The paths that add lie within a band where L differs from the stationary path's by less than about $\lambda/2$. At a
distance L from an aperture that band has a half-width near $\sqrt{\lambda L}$, Fresnel's first zone. A ray describes
the light where the aperture's half-width a is many zones across: where the Fresnel number $a^2/(\lambda L)$ is large
(A11.60). Each ray then carries a lateral blur $\lambda L/a$, the first dark fringe of the aperture's far-field pattern:
an estimate, its bound unproven (`rays.blur`).

### Snell's law from least time

A ray runs from A, a height a above a flat boundary, to B, a depth b below it and a horizontal distance d further. It
crosses the boundary at x. Its optical length is


$$
L(x) = n_1 \sqrt{a^2 + x^2} + n_2 \sqrt{b^2 + (d - x)^2},
$$

$$
\mathrm{dL}/\mathrm{dx} = n_1 x/\sqrt{a^2 + x^2} - n_2 (d - x)/\sqrt{b^2 + (d - x)^2} = n_1 \sin \theta_1 - n_2 \sin \theta_2.
$$


The derivative is zero at Snell's law, and since
$d^2L/\mathrm{dx}^2 = n_1 a^2/(a^2 + x^2)^{(3/2)} + n_2 b^2/(b^2 + (d - x)^2)^{(3/2)}$ > 0, the path is the least.
`rays.fermat_crossing` finds the crossing by bisection on the sign of dL/dx, its range proven, with no use of Snell's
law. Speeds work as well as indices, with 1/v in place of n. A lifeguard 20 m up the beach runs at 7 m/s on sand and
swims at 2 m/s to a swimmer 10 m out and 30 m along. The quickest path bends at the waterline with

$$
\sin \theta_1/\sin \theta_2 = 7/2 = 3.5,
$$

and the engine's crossing gives 3.5 within its range (`tests/test_tier11d_rays.py`).

[The lifeguard's quickest path: Snell's law from least time](preset:LIFEGUARD_FERMAT) lays the beach out on an optical
table. The path of least time crosses the waterline at 27.6212 m along and takes 10.0112 s; the straight line takes
11.1117 s, 1.1005 s longer. On the sand $\sin \theta_1 = 0.809964$ and in the water $\sin \theta_2 = 0.231418$, and
their ratio reads $3.5 \pm 9 \times 10^{-15}$, the ratio of the speeds. By hand:
$\sqrt{20^2 + 27.6212^2}/7 + \sqrt{10^2 + 2.3788^2}/2 = 4.8717 + 5.1395 = 10.0112$ s.

### A ray traced exactly

A ray is a point and a unit direction, each with proven ranges. It runs straight in a uniform medium. Its next surface
is the nearest proven hit among flat pieces (segments in a plane, discs in space) . Round ones are circles and spheres,
or a lens's cap.

For a sphere of radius R the hits lie at $t = b \mp \sqrt{b^2 - q}$, with b = (centre − start) · d and
q = |start − centre|² − R². At the hit, with N the unit normal facing the ray, $\cos i = -d \cdot N$ and
$\eta = n_1/n_2$. Snell's law in vector form follows from the two parts of the direction.

The part along the surface scales by $\eta$, since $n_1 \sin i = n_2 \sin$ t. The part along the normal becomes $\cos$
t:


$$
\hat{t} = \eta d + (\eta \cos i - \cos t) N, \cos t = \sqrt{1 - \eta^2 (1 - \cos^2 i)},
$$


and the reflected direction is $d + (2 \cos i) N$. Where $1 - \eta^2(1 - \cos^2 i)$ is surely negative the ray reflects
wholly. Where its range holds zero the ray is at the critical angle within its ranges, and the engine refuses the trace
(A11.59). So is a hit within the ranges of an edge, a graze along a surface, two surfaces met at one place within their
ranges. A ray whose medium does not match the side of the surface it meets.

At each partial reflection the ray's power splits by Fresnel's unpolarized share ($R_s$ + $R_p$)/2. With split on, the
engine traces every reflected share above a thousandth of the starting power as its own path. The same code traces in
space, through discs and spheres, since the vectors' axis count is their own.

The optical length $\Sigma n L$ of each piece stays with the path. The scene places each ray's front where that length
reaches c t (A11.77): light leaves its sources at time zero and runs at c/n.

The engine traces the paths once through the elements as they are. The user moves an element by hand, and the engine
re-traces it at once. That is the idealization of a steady state: it holds while the elements move slowly beside light,
which crosses a metre of air in 3.336 ns. The elements are rigid, as Tier 6's bodies are, and their shapes are exact.

## Polarization and Malus's law

### Brewster's angle, why it must be so

The electrons of the glass, shaken by the transmitted wave along its E, radiate the reflected wave. A dipole
radiates nothing along its own axis. For p-light the transmitted E lies in the plane of incidence, across the
transmitted ray. When the reflected ray is at right angles to the transmitted one, the electrons swing along the
reflected direction itself. No p-light can leave that way.

Fresnel's $r_p$ says the same. It vanishes where $n_2 c_1 = n_1 c_2$. With Snell's law $n_1 s_1 = n_2 s_2$ (s for the
sines), multiply the two:

$$
n_1 n_2 s_1 c_1 = n_1 n_2 s_2 c_2,
$$

so

$$
\sin 2\theta_1 = \sin 2\theta_2.
$$

The two angles differ, so $2\theta_1 = \pi - 2\theta_2$:


$$
\theta_1 + \theta_2 = 90^\circ, \text{and} \text{then} s_2 = c_1, \text{so} \tan \theta_B = n_2/n_1.
$$


For N-BK7 at $n_d$, $\theta_B = 56.6038^\circ$, where $R_p$ falls below $10^{-27}$ within its range and $R_s$ is 15.53%;
for water against air at 589.3 nm, $53.1229^\circ \pm 0.0003^\circ$. The s-light reflects at every angle. Unpolarized
light reflected at $\theta_B$ is wholly s-polarized: a sheet of glass at that angle is a polarizer.

[Brewster's angle at water](preset:BREWSTERS_ANGLE) sends unpolarized light into a pool at 40°, 53.12° and 70°, each ray
split by Fresnel's weights. At 53.12° the refracted ray runs at 36.8754° from the normal, and

$$
53.12^\circ + 36.8754^\circ = 89.995^\circ:
$$

reflected and refracted stand at right angles, within the 0.003° by which 53.12° falls short of 53.1229°. The reflected
share is 3.913% of the power, half of
$R_s = \sin^2(\theta_1 - \theta_2)/\sin^2(\theta_1 + \theta_2) = \sin^2 16.245^\circ = 7.83$%, since half the
unpolarized light is p and none of that reflects. At 40° the reflection is 2.450% and at 70°, 13.35%.

### Brewster's table, 1815

Brewster measured the polarizing angle of eighteen bodies and stated the law in his own words: "the index of refraction
is the tangent of the angle of polarisation" (D11d.8, Phil. Trans. 105, 125). His table sets an angle calculated from
each body's index beside the angle he observed (air, observed "45 or 47", stays out):

| Body | Calculated by $\tan \theta = n$ | Observed | Observed − calculated |
|---|---|---|---|
| water | 53°11′ | 52°45′ | −26′ |
| fluor spar | 55°9′ | 54°50′ | −19′ |
| obsidian | 56°6′ | 56°3′ | −3′ |
| rock crystal | 56°58′ | 57°22′ | +24′ |
| Iceland spar | 58°51′ | 58°23′ | −28′ |
| zircon | 63°0′ | 63°8′ | +8′ |
| diamond | 68°1′ | 68°2′ | +1′ |
| chromate of lead | 68°3′ | 67°42′ | −21′ |

Over all seventeen bodies the observed angles fall below the calculated by 174′ in sum and rise above by 85′
(`tests/test_tier11d_data.py`). Brewster prints no uncertainty. The scatter of his observed angles about his calculated
ones, in logarithmic residuals over seventeen bodies, is 0.51%: 16.2′ at water's 52°45′. That $\sigma$ comes from
scatter, labelled so, and measures his instrument and his indices together. It cannot test the tangent law with his own
indices, the ones it draws on (DATA.md, rule 3).

Set beside a different prediction, the tangent law with water's modern index against air (IAPWS,
$1.33299 \pm 1.5 \times 10^{-5}$), it gives a verdict. The prediction is 53.1229°, 3187.38′, and his observation
$52^\circ45' = 3165' \pm 16.2'$: $1.38\sigma$, agrees (the preset's evidence row). His own calculated 53°11′ is the
tangent of his index for water, $\tan 53^\circ11' = 1.3359$.

### Malus's law, by Jones's vectors

A steady beam's polarization is the pair of phasors ($E_x$, $E_y$) across it, Jones's vector (A11.75). An ideal
polarizer with its axis at angle $\alpha$ keeps the part along the axis: the projection


$$
P(\alpha) = [[\cos^2 \alpha, \cos \alpha \sin \alpha], [\cos \alpha \sin \alpha, \sin^2 \alpha]].
$$


On light polarized along x, $P(\theta)$ leaves $(\cos^2 \theta, \cos \theta \sin \theta)$, of intensity

$$
\cos^4 \theta + \cos^2 \theta \sin^2 \theta = \cos^2 \theta.
$$

That is Malus's law, $I = I_0 \cos^2 \theta$, which he found in 1808 looking through a crystal at sunlight reflected
from the Luxembourg palace's windows. Unpolarized light is an even, incoherent mix of two crossed states, each passing
on its own, so one polarizer passes half. Two crossed polarizers pass nothing. Put a third between them at 45°:

$$
½ \times \cos^2 45^\circ \times \cos^2 45^\circ = 1/8,
$$

and the engine's product of matrices gives 0.125 within its range (`tests/test_tier11d_polarized_and_guided.py`). A
plate that delays one axis by a quarter wave, set at 45° to linear light, gives (1, −i)/$\sqrt{2}$ up to a phase. The
result is circular light, of which every polarizer passes half.

## Light where no ray can go

### Total reflection

From glass into air, $\sin \theta_2 = n_1 \sin \theta_1/n_2$ reaches 1 at the critical angle
$\theta_c = \asin(n_2/n_1)$: 41.2452° for N-BK7 at $n_d$ against vacuum, and $41.2613^\circ \pm 2 \times 10^{-5}^\circ$
against air at 589.3 nm. Past it no transmitted wave can keep in step along the surface: its wavenumber along the
surface would exceed its whole wavenumber. Snell's law raises TotalReflection, and a ray reflects wholly (A11.57,
A11.59). In complex arithmetic the law keeps going. $\cos \theta_2 = \sqrt{1 - \sin^2 \theta_2}$ becomes i q with

$$
q = \sqrt{\sin^2 \theta_2 - 1},
$$

the root whose wave dies away from the surface. Then


$$
r_s = (n_1 c_1 - i n_2 q)/(n_1 c_1 + i n_2 q),
$$


a complex number over its conjugate: $|r_s| = 1$ exactly, and so for $r_p$. Every bit reflects. The phases differ: for
$n = 1.5$ at 45°, the engine gives −36.870° for s and −73.740° for p, that is $-2 \atan(1/3)$ and $-2 \atan(¾)$. Two
reflections inside a glass block, at the angle where each shifts s against p by an eighth of a wave, make a quarter-wave
difference. Fresnel's rhomb, which turns linear light circular.

### The evanescent wave

Past the critical angle the field beyond the surface varies as

$$
e^{(i k_2 z \cos \theta_2)} = e^{(-\kappa z)},
$$

with


$$
\kappa = (2\pi/\lambda) \sqrt{n_1^2 \sin^2 \theta_1 - n_2^2}.
$$


For $n_1 = 1.5$ at 45° into air at 500 nm, $n_1^2 \sin^2 \theta_1 = 1.125$ and the field falls e-fold in
$1/\kappa = 500$ nm/$(2\pi \times 0.35355) = 225.08$ nm. It carries no power across on average: a wave that only dies
away has a real admittance of zero.

### Light that tunnels

Bring a second block within that distance and the dying field reaches it and starts a wave again. Light crosses a gap
where no ray can. For s-light through a gap d of index $n_2$ between blocks of index $n_1$. The closed form is the
barrier transmission of a particle that tunnels,


$$
T = 1 / (1 + ((k_1^2 + \kappa^2)/(2 k_1 \kappa))^2 \sinh^2(\kappa d)), k_1 = (2\pi/\lambda) n_1 \cos \theta_1.
$$


The engine reaches the same light by a second road, the gap as a layer of the stack below. The two agree within their
ranges:

| Gap, at 45° and 500 nm, $n = 1.5$ | T, closed form | T, the layer's matrix |
|---|---|---|
| 100 nm | 0.630775 | 0.630775 |
| 200 nm | 0.260770 | 0.260770 |
| 500 nm | 0.0170472 | 0.0170472 |

The gap of 500 nm is 2.2 decay lengths, and T falls as $e^{(-2\kappa d)}$ once $\kappa d \gg 1$. This is the frustrated
total reflection that Newton saw (Opticks, Book II, Part I, Observation 1). He saw it as light passing between two
prisms pressed nearly together, over a spot wider than where they touched.

[Light across a gap where no ray can go](preset:LIGHT_TUNNELS) sets two blocks of N-BK7 apart by an air gap. It sends
s-light of 500 nm at 45° inside the glass, past the critical angle of 41.1067° at that wavelength. The field in the gap
falls e-fold in 200.96 nm, $1/\kappa$ with

$$
\kappa = (2\pi/\lambda) \sqrt{n^2 \sin^2 45^\circ - 1},
$$

n the glass's index against the air. The closed form and the stack of layers agree to their last digit. Of the light,
0.6100 crosses a gap of 100 nm, 0.2356 one of 200 nm and 0.01163 one of 500 nm. The ray model gives 0 for each.

### Light trapped in a glass rod

[Light trapped in a glass rod](preset:OPTICAL_FIBRE) sends rays into the end of an N-BK7 rod 4 mm thick at 20° and 45°.
It does this once in air and once in water. In air the 20° ray refracts to 13.036° and meets each wall at 76.96°, the
45° ray to 27.797° and meets the walls at 62.20°. Both exceed the critical angle 41.26°, and the readings show 7 and 16
total reflections before each leaves the far end at its starting angle. 

In water the glass's index against the water is
$1.137532 \pm 10^{-5}$ and the critical angle $61.534^\circ \pm 0.002^\circ$. The 20° ray, refracted to 17.498°, meets
the walls at 72.50° and stays, after 10 reflections. The 45° ray refracts to 38.434°, meets its first wall at 51.57°,
short of 61.53°, and leaves into the water at 63.0° from the wall's normal.

A fibre's core of index $n_1$ clad in $n_2$ keeps every ray entering from a medium $n_0$ within $\asin(\mathrm{NA}/n_0)$
of the axis. NA = $\sqrt{n_1^2 - n_2^2}$ (A11.76): for a core of 1.4475 in a cladding of 1.4440, NA = 0.1006 and the
half-angle is 5.774°. Bent, a guide 2a wide keeps every ray along it while its middle's radius R satisfies $R \ge a$
($n_1$ + $n_2$)/$(n_1$ − $n_2$). The ray hugging the inner wall meets the outer at $\sin i = (R - a)/(R + a)$, least of
all, so five half-widths for glass of 1.5 in air. 

The engine counts the waves a round core holds by
$V = (2\pi a/\lambda)$ NA. Below 2.405, the first zero of $J_0$, it holds one. A core of radius $4.1 \mu m$ at
$1.55 \mu m$ has $V = 1.67$: one mode.

## Thin films

### Airy's sum

A film of index $n_2$ and thickness d lies between media $n_1$ and $n_3$. Light reflects at its top with $r_{12}$, and
what enters bounces between its faces, gathering a phase $\delta = (2\pi/\lambda) n_2 d \cos \theta_2$ each way across.
Each bounce adds a wave, and the reflected field is the sum of a geometric series:


$$
r = r_{12} + t_{12} t_{21} r_{23} e^{(2i\delta)} \Sigma_k (r_{21} r_{23} e^{(2i\delta)})^k = r_{12} + t_{12} t_{21} r_{23} e^{(2i\delta)}/(1 - r_{21} r_{23} e^{(2i\delta)}).
$$


Stokes's relations from reversing the rays, $r_{21} = -r_{12}$ and $t_{12} t_{21} = 1 - r_{12}^2$, put it over one
denominator:


$$
r = (r_{12} + r_{23} e^{(2i\delta)}) / (1 + r_{12} r_{23} e^{(2i\delta)}),
$$


exact for one layer (A11.68). For many layers the engine multiplies each layer's characteristic matrix,
$[[\cos \beta, -i \sin \beta/Y], [-i Y \sin \beta, \cos \beta]]$ with $\beta = \delta$ and $Y = n \cos \theta$ for
s-light. It carries the tangential E and H across the layer exactly for one plane wave. For a film of index 1.33 and 300
nm in air at 550 nm, Airy's sum and the matrix give one reflection within their ranges
(`tests/test_tier11d_light_at_a_boundary.py`).

### A soap film's black top

A soap film, $n = 1.33$ in air: the top face flips the reflection (air to water, $r_{12}$ < 0) and the bottom face does
not ($r_{23}$ > 0). A film far thinner than a wavelength reflects its two waves nearly opposite. They cancel: at 550 nm
a film 5 nm thick reflects 0.048%, the black film at the top of a draining soap bubble. At a quarter wave,
$d = \lambda/(4n) = 103$ nm, the path difference 2nd = $\lambda/2$ and the flip together put the two in step: 7.71%. At
a half wave, 206 nm, they cancel again: 0.0011%. Without the half-wave flip the thinnest film would reflect most and the
top of the film would shine.

[A soap film: bands by thickness, a black top](preset:SOAP_FILM_COLOURS) reads the film of water in air at three
colours. A quarter wave, $\lambda/4n$, is 83.98 nm thick for 450 nm, 103.02 nm for 550 nm and 122.03 nm for 650 nm.
There each colour reflects most, 0.0807, 0.0788 and 0.0776: by hand, at 550 nm, ((1 − n²)/(1 + n²))² with $n = 1.3343$
against the air gives 0.0788. A tenth of a quarter wave reflects 0.0021, and zero thickness
$1.8 \times 10^{-14} \pm 2 \times 10^{-14}$, zero within its range: the black top. Its what-if, the half-wave flip
removed, makes the top reflect 0.0788.

### A coating that cancels the reflection

A layer of index $n_c$ and thickness $\lambda/(4 n_c)$ on glass $n_s$ in air: at its wavelength $\delta = \pi/2$,
$e^{(2i\delta)} = -1$, and


$$
r = (r_{12} - r_{23})/(1 - r_{12} r_{23}), R = ((n_0 n_s - n_c^2)/(n_0 n_s + n_c^2))^2.
$$


It is zero when $n_c = \sqrt{n_0 n_s}$: 1.2316 on N-BK7, where the engine's stack gives $7 \times 10^{-31}$ at 550 nm,
against 4.2165% for the bare glass. Magnesium fluoride, the usual coating, has an index near 1.38 whose source this tier
has not traced (D11d.11, left out). At 1.38, a chosen index, a quarter-wave layer leaves 1.284%.

[A quarter-wave coating on glass](preset:ANTI_REFLECTION_COATING) coats N-BK7 with two layers a quarter wave thick at
589.3 nm. The ideal one, of the chosen index 1.2316, 119.62 nm thick, reflects $9.9 \times 10^{-9}$ against the bare
glass's 0.042102. It is not quite zero because √(n_air n_glass) is 1.231723 at that wavelength. Away from its wavelength
it reflects 0.0206 at 400 nm and 0.0026 at 700 nm. The second layer takes magnesium fluoride's index from its formula,
1.377712, an index whose source this tier has not traced (D11d.11), and leaves 0.01244 at 589.3 nm.

## Two slits

### Waves that add

Light that interferes comes from one source and is coherent: its parts keep a fixed phase to one another. The field at a
point is the sum of their phasors (A11.69). Two slits a distance d apart, lit by one plane wave, send waves of equal
amplitude to a point at distances $r_1$ and $r_2$. Their sum is e^(ikr₁) + e^(ikr₂), of squared size


$$
|e^{(\text{ikr}_1)} + e^{(\text{ikr}_2)}|^2 = 2 + 2 \cos(k \Delta) = 4 \cos^2(k \Delta/2), \Delta = r_2 - r_1,
$$


four times one slit's intensity where $\Delta$ is a whole number of wavelengths, zero where it is a half number. Far
away, $\Delta = d \sin \theta$ and


$$
I/I_0 = \cos^2(\pi d \sin \theta/\lambda), \text{bright} \text{at} d \sin \theta = m \lambda.
$$


The far-field form agrees with the exact path difference within a bound found in two lines. For slits at (0, $\pm d/2$)
and a point at distance $\rho$ from their midpoint, $r_2^2 - r_1^2 = 2$ y d, so $\Delta = 2$ y d/($r_1$ + $r_2$). A
triangle's median is at most half the sum of its two sides, and the sides' squares sum to $2\rho^2 + d^2/2$, so

$$
2\rho \le r_1 + r_2 \le \sqrt{4\rho^2 + d^2}.
$$

With $\sin \theta = y/\rho$,


$$
d \sin \theta / \sqrt{1 + d^2/(4\rho^2)} \le \Delta \le d \sin \theta:
$$


the far-field $\Delta$ is high by at most $d^2/(8\rho^2)$ of itself, $5 \times 10^{-9}$ for slits 0.2 mm apart seen from
1 m.

Slits $1.5 \lambda$ apart give bright fringes at 0° and $\asin(1/1.5) = 41.8103^\circ$, and dark ones at
$\asin(1/3) = 19.4712^\circ$ and at 90°. The engine's phasor sum of two sources $10^6$ wavelengths away agrees with the
closed form within $10^{-5}$ at five angles (`tests/test_tier11d_waves_that_add.py`). Slits of width a multiply the
pattern by one slit's sinc²$(\pi a \sin \theta/\lambda)$, the sum of Huygens's wavelets across the opening. N slits give


$$
I/I_0 = (\sin(N \psi)/(N \sin \psi))^2 \text{sinc}^2(\pi a \sin \theta/\lambda), \psi = \pi d \sin \theta/\lambda,
$$


the sum of N phasors in a geometric series. The bright orders stay at $d \sin \theta = m \lambda$ and sharpen as N
grows, with N − 1 zeros between them. So a grating separates two wavelengths whose difference is $\lambda/(m N)$
(Rayleigh's criterion).

[Young's two slits: a wavelength from a screen](preset:YOUNGS_DOUBLE_SLIT) puts Young's yellow, 576.58 nm, through two
slits $10 \mu m$ wide and 0.2 mm apart onto a screen 1 m away. The closed form's spacing $\lambda L/d$ is 2.8829 mm. The
bright fringes stand at 2.8805, 5.7611, 8.6417 and 11.5225 mm. Read back from the fourth, $d \sin \theta/4$ gives 576.09
nm, 0.49 nm short. The slits' own width does it. Each slit's pattern sinc²$(\pi a \sin \theta/\lambda)$ falls across the
fringe and pulls its peak toward the centre by $(a/d)(\lambda/(\pi d))(\cot \beta - 1/\beta)$ in $\sin \theta$, with

$$
\beta = \pi a \sin \theta/\lambda = 0.628,
$$

a shift of $8.6 \times 10^{-4}$ of itself, the read-back's.

### Young's wavelengths, 1802

Young passed sunlight through two slits and saw the fringes. In his Bakerian Lecture he gave the first table of the
length of an undulation (D11d.3, Phil. Trans. 92, 12), drawn from Newton's rings. Converted at the exact 25.4 mm to the
inch:

| Young's colour | Inch, as printed | nm |
|---|---|---|
| extreme red | 0.0000266 | 675.6 |
| red | 0.0000256 | 650.2 |
| yellow | 0.0000227 | 576.6 |
| green | 0.0000211 | 535.9 |
| blue | 0.0000196 | 497.8 |
| violet | 0.0000174 | 442.0 |
| extreme violet | 0.0000167 | 424.2 |

Fifteen entries in all. His yellow lies 1.0% above four times the air's thickness at the brightest part of Newton's
first ring, 570.8 nm (below), the source he drew it from. Colour names have no defined wavelengths and Young prints no
uncertainty. So a comparison with a modern figure is undecided: the table stands as the first measurement of a
wavelength. Turned around, it predicts a fringe spacing.

With his yellow through slits 0.2 mm apart onto a screen 1 m away, $y_m = L \tan(\asin(m \lambda/d))$ puts the first
bright fringe 2.883 mm from the centre. The small-angle form $m \lambda L/d$ agrees within $4 \times 10^{-6}$ of itself,
since

$$
\tan(\asin x) = x (1 + x^2/2 + \ldots)
$$

and $x = 2.9 \times 10^{-3}$.

### Michelson's interferometer, and the moving Earth

A half-silvered mirror splits a beam into two arms at right angles; mirrors return each, and the halves meet again. With
equal beams whose round trips differ by $\delta$, the light toward the detector is


$$
I/I_{\max} = (1 + \cos(2\pi \delta/\lambda))/2 = \cos^2(\pi \delta/\lambda).
$$


Moving one mirror by a quarter wave turns bright to dark; each fringe that passes is half a wavelength of mirror travel.

In 1887 light was a wave, and every wave known moved through something: the ether. If the ether stood still while the
Earth ran through it at v. Light along an arm of length L would go out at c − v and back at c + v:


$$
T_{\text{along}} = L/(c - v) + L/(c + v) = (2L/c) / (1 - \beta^2), \beta = v/c.
$$


Across the motion, light must aim upstream, and its speed across is $c\sqrt{1 - \beta^2}$:


$$
T_{\text{across}} = (2L/c) / \sqrt{1 - \beta^2}.
$$


Turning the instrument through a right angle swaps the arms, so the fringes move by twice c (T_along − T_across)/λ:


$$
\Delta N = (4L/\lambda) (1/(1 - \beta^2) - 1/\sqrt{1 - \beta^2}) \approx (4L/\lambda)(\beta^2/2) = 2 L \beta^2/\lambda,
$$


the next term of order $\beta^4$, smaller by a factor near $\beta^2$, $10^{-8}$. Michelson and Morley folded their arms
to a light path of about 11 m, $2 \times 10^7$ wavelengths of yellow light. The Earth's orbital speed gives
$\beta = 10^{-4}$: $\Delta N = 0.400$ fringe, their own figure (`interference.ether_fringe_shift`, its range
$3 \times 10^{-8}$ fringe).

They found "the actual displacement was certainly less than the twentieth part of this, and probably less than the
fortieth part" (Am. J. Sci. 34, 333 (1887), the RELATIVITY dataset). Each is an upper limit with its confidence in the
source's words: below 0.02 fringe "certainly", below 0.01 "probably". An upper limit is no standard uncertainty. The
comparison follows DATA.md's rule for bounds: the still ether's 0.400 fringe lies 20 times above the certain bound,
every value it allows above it: excluded.

[Michelson's arms on a moving Earth](preset:MICHELSON_ON_A_MOVING_EARTH) sets two arms of 11 m in air on a still table,
a mirror at the end of each. A ray of 550 nm along each. At 80 ns each has returned: optical length 33.50915 m and
111.77 ns for both, equal to the last digit. On the table light runs at c/n in every direction, and turning it changes
nothing. The evidence row reads the still ether's 0.4 fringe beside the bound of 0.02, excluded.

The same team measured Fresnel's drag in moving water as 0.434 "with a possible error of $\pm.02$" (1886), beside
Fresnel'$s (n^2 - 1)/n^2 = 0.437$. The kind of error a "possible error" is, the paper leaves unstated, so that
comparison is undecided.

## Newton's rings

A convex lens of radius of curvature R rests on a flat glass. At a distance r from the point of contact the air between
them is


$$
t = R - \sqrt{R^2 - r^2} = r^2/(2R) + r^4/(8R^3) + \ldots,
$$


and the first term holds within t/(2R) of itself, $7 \times 10^{-8}$ for the first ring under a lens of $R = 1$ m. Light
reflects from the bottom of the lens  (glass to air, no flip). It reflects also from the top of the flat (air to glass,
a half-wave flip). The two waves meet with a path difference 2t. The flip adds half a wave:


$$
\text{bright} \text{where} 2t = (m - ½) \lambda, \text{dark} \text{where} 2t = m \lambda, m = 1, 2, 3, \ldots ;
$$


and the centre, $t = 0$, is dark. The brightest parts sit where the air is 1, 3, 5, 7, $\ldots$ quarter wavelengths
thick, at radii

$$
r_m = \sqrt{(m - ½) \lambda R}.
$$

Newton measured them in the Opticks (D11d.2). He found the brightest parts of the first six rings where the air was 1,
3, 5, 7, 9 and 11 parts of 1/178 000 of an inch thick. The first dark ring at 1/88 739 and 1/88 850 of an inch with two
object glasses. The rays were about 4° from the perpendicular, which he reduced to 1/89 000 for perpendicular rays. The
odd sequence is the flip's. The first bright thickness is a quarter wave, so


$$
\lambda = 4 \times (1/178 000) \text{inch} = 570.8 \mathrm{nm},
$$


and the dark ring's 1/89 000 inch is half a wave, the same 570.8 nm: a yellow near where white light's rings look
brightest. Newton prints his figures without an uncertainty, so the engine draws no verdict. The engine finds the gap
under each bright ring at 1, 3, 5, 7, 9 and 11 of his units within $10^{-4}$ (`tests/test_tier11d_waves_that_add.py`).
Newton explained the same sequence by "fits of easy reflection and of easy transmission" that his corpuscles took on and
lost as they went, a periodicity of the light itself. Young read the period as a wavelength and the dark centre as the
flip.

[Newton's rings: a dark centre](preset:NEWTONS_RINGS) lays a lens of 1 m radius on a flat of N-BK7 in light of 570.95
nm. Where the glasses touch the reflection reads $2 \times 10^{-31}$, dark. The bright rings stand at radii 0.534226,
0.925306, 1.194565, 1.413428, 1.602677 and 1.771826 mm, where the air's gap is 1.00001, 3.00004, 5.00007, 7.0001,
9.00012 and 11.0002 of Newton's 1/178 000 inch. The first ring by the closed form $\sqrt{\lambda R/2}$, $\lambda$ the
wavelength in air, is 0.5342258 mm. Each evidence row reads undecided, Newton's figures having no uncertainty. Its
what-if without the half-wave flip makes the centre bright.

## The spot that should not be there

### Wavelets behind an obstacle

Every point of a wavefront is a source of wavelets (Huygens). The field beyond an aperture is the sum of the wavelets
from its open parts with their phases (Fresnel). The engine treats light as one scalar wave, its polarization set aside
(A11.70). In 1818 Fresnel sent the theory to the Academy's prize competition. Poisson, a judge, drew from it a
consequence he took for an absurdity. In the shadow of an opaque disc, at its very centre, the theory gives a bright
spot.

Arago looked, with a disc 2 mm across stuck to a glass plate with soft wax. He saw it (D11d.4; Fresnel, Mémoire
couronné, Note I §7, Œuvres vol. 1, p. 369). The figure is an observation with no number beyond the disc's size. So it
enters as a statement. The comparison it makes is between a bright spot and darkness.

### The disc's axis, exactly

On the axis a distance z behind a disc of radius a lit by a plane wave of amplitude $U_0$. The Rayleigh–Sommerfeld
integral sums the wavelets from the open plane outside the disc:


$$
U = -(U_0/2\pi) \int \partial/\partial z (e^{(\text{ikR})}/R) \mathrm{dA}, R = \sqrt{z^2 + \rho^2}.
$$


Take the plane in rings, dA = $2\pi \rho d\rho$, and since $\rho d\rho = R \mathrm{dR}$ and
$\partial R/\partial z = z/R$,


$$
U = -U_0 z \int \text{from} R_a \text{to} \infty \text{of} d/\mathrm{dR} (e^{(\text{ikR})}/R) \mathrm{dR} = U_0 z e^{(\text{ikR}_a)}/R_a,
$$


the term at infinity removed by the usual convergence factor. Against the open wave $U_0 e$^(ikz),


$$
I/I_0 = z^2/(z^2 + a^2),
$$


bright at every distance, and independent of the wavelength (`diffraction.disc_on_axis`). Behind Arago's disc, $a = 1$
mm, at 1 m it is 0.999999. At 5 mm it is 0.9615. The full pattern off the axis comes from Fresnel's integral summed by
Gauss–Legendre panels. 

Its error comes from a run with twice the panels and the gap of Fresnel's approximation to
the exact integral bounded term by term. On the axis at 1 m and 500 nm it gives $1 \pm 3.3 \times 10^{-5}$, which holds
the closed form. A round hole is the disc's complement: on its axis

$$
U/U_0 = 1 - (z/R_a) e^{(\mathrm{ik}(R_a - z))},
$$

swinging between nearly 0 and nearly 4 as the hole holds an even or odd number of Fresnel zones. A hole of 1 mm radius
seen from 1 m at 500 nm holds two zones, $a^2/(\lambda z) = 2$, and its centre is dark: $2.7 \times 10^{-12}$.

Ray optics puts the disc's shadow wholly dark. The Fresnel number of Arago's disc at 1 m in yellow light,
$a^2/(\lambda L) = 1.8$, is far from the large values where rays hold. The ray model's failure there is the wave
theory's first spectacular success.

[Poisson's refutation: the bright spot in a shadow](preset:POISSONS_SPOT) sets Arago's disc, 1 mm in radius, in light of
589.3 nm, the screen 1 m behind. Fresnel's integral on the axis reads $1 \pm 3 \times 10^{-5}$ of the open wave's
intensity, the closed form $z^2/(z^2 + a^2)$ 0.999999, the ray model 0. At the shadow's edge the integral gives 0.298.
The Fresnel number is 1.6969.

[A slit narrowed to a few wavelengths](preset:SLIT_NARROWED) reads a slit of 60, 20 and 3 wavelengths of 500 nm, 100
wavelengths behind it, where the Fresnel number $(a/2)^2/(\lambda z)$ is 9, 1 and 0.0225. The share of the slit's power
inside its geometric image is $0.94 \pm 0.01$, $0.87 \pm 0.05$ and $0.090 \pm 0.0003$, each error an estimate. Widened
by the blur the rays declare, $\lambda z/a$ (0.83, 2.5 and $16.7 \mu m$), the image holds 0.95, 0.94 and 0.90. The ray
model holds where the Fresnel number is large and says how far one may trust it where it is not (A11.60).

### An edge, and a round lens

Beside a straight edge the intensity is ((C(v) + ½)² + (S(v) + ½)²)/2. C and S are Fresnel's integrals and
$v = x \sqrt{2/(\lambda z)}$ the distance from the geometric shadow in Fresnel's units. On the shadow's line $v = 0$ and
$C = S = 0$: a quarter of the open intensity reaches it. Deep in the shadow the light falls as $1/(2\pi^2 v^2)$, and on
the lit side it rings with fringes. A round lens of diameter D in the far field gives Airy's pattern (2 $J_1(x)/x$)².
Here $x = k a \sin \theta$, whose first dark ring sits where $J_1$ has its first zero, 3.8317:


$$
\sin \theta_1 = 3.8317 \lambda/(\pi D) = 1.2197 \lambda/D,
$$


Rayleigh's limit of a lens's resolution. The engine finds $J_1$'s zero by bisection on the series's proven signs,
3.8317. At 550 nm a lens 0.1 m across resolves $6.71 \times 10^{-6}$ rad, 1.38 seconds of arc.

## Newton's prism

A ray crosses a prism of apex angle A in its principal section. It refracts at the first face from incidence $i_1$ to
$r_1$, crosses, meets the second face at $r_2 = A - r_1$ and leaves at $i_2$. Its turning is


$$
D = i_1 + i_2 - A, i_2 = \asin(n \sin(A - \asin(\sin i_1/n))),
$$


refused where $n \sin$ $r_2$ reaches 1 and the ray reflects wholly at the second face (A11.73). D has one least value.
If it were least on an unsymmetric path, the reversed path, equally possible, would be a second least. So the least lies
where the ray crosses symmetrically, $r_1 = r_2 = A/2$ and $i_1 = i_2 = (A + D)/2$:


$$
D_{\min} = 2 \asin(n \sin(A/2)) - A, n = \sin((A + D_{\min})/2) / \sin(A/2).
$$


The second form is Fraunhofer's way of measuring an index: set the prism at least deviation, read $D_{\min}$. The index
follows with no other measurement. The engine inverts its own $D_{\min} = 42.93596^\circ$ for a 64° prism of
$n = 1.516315$ back to 1.51631.

In 1666 Newton let sunlight through a hole into a dark room and through a prism of refracting angle 64°. He turned it
until the image stood still, the posture in which "the Refractions of the Light at the two Sides of the refracting
Angle, that is, at the Entrance of the Rays into the Prism, and at their going out of it, were equal to one another". He
cast the image on paper 18½ feet away (D11d.2, Opticks, Book I, Part I, Experiment 3). The image was about 2⅛ inches
broad and 10¼ inches long, its sides straight for about 8 inches. The breadth less the hole's quarter inch subtends
$1.875/222 = 0.0084$ rad, 0.48°, which Newton reads as the Sun's own disc, half a degree.

The round Sun drawn out into a spectrum. The length less the breadth spreads the colours over 8.125/222 rad = 2.10°.
Near least deviation dD/

$$
\mathrm{dn} = 2 \sin(A/2)/\cos((A + D)/2),
$$

1.80 at $A = 64^\circ$ and $D = 44^\circ$, so Newton's glass spread its index by about
$2.10^\circ \times (\pi/180)/1.80 = 0.020$ between his red and his violet ends. N-BK7 spreads by 0.0178 from 700 to 400
nm. Newton's glass is unknown and his figures are "about", with no uncertainty, so the comparison is undecided.

[Newton's prism](preset:NEWTONS_PRISM) sends sunlight of seven wavelengths into a 64° prism of N-BK7. The engine aims it
at 21.47° so that yellow, 589.3 nm, crosses symmetrically: its path inside runs at 0.0009° to the base. It leaves turned
42.9360°, the closed form's least deviation for its index 1.516315 against air. Each colour turns by its own index, from
SCHOTT's Sellmeier formula:

| Wavelength | n against air | Least deviation | Turned in the run |
|---|---|---|---|
| 400 nm | 1.530423 | 44.38764° | 44.3979° |
| 500 nm | 1.520997 | 43.41501° | 43.4161° |
| 589.3 nm | 1.516315 | 42.93596° | 42.9360° |
| 700 nm | 1.512654 | 42.56335° | 42.5640° |

Violet turns 1.82° more than red at least deviation, 1.83° in the run. Every turning in the run lies at or above its
colour's least deviation. By at most 0.010° for violet, which meets the prism a little off its own symmetric path. The
deviation's ranges, $6 \times 10^{-5}^\circ$, come from the air's index, the glass's catalogue figures carrying none. A
glass's spread sums up in its Abbe number $\nu_d = (n_d - 1)/(n_F - n_C)$, 64.17 for N-BK7 by the formula and the
catalogue alike. A thin lens's focus moves by $f/\nu_d$ from the red C line to the blue F line, 7.81 mm for the
telescope's objective below (A11.72).

## The bow in the drop

### The least deviation

A ray enters a spherical drop of index n at incidence i, refracts to r with $\sin i = n \sin$ r, reflects k times
inside, and leaves. Each refraction turns it by i − r and each reflection by $\pi - 2r$:


$$
D(i) = 2(i - r) + k(\pi - 2r).
$$


Rays fall on the drop at every incidence, and they leave bunched where D changes least with i: at the least deviation,
where dD/di = 0. Since dr/di = $\cos i/(n \cos r)$,


$$
\mathrm{dD}/\mathrm{di} = 2 - 2(k + 1) \cos i/(n \cos r) = 0 \Longrightarrow (k + 1) \cos i = n \cos r.
$$


Square, and write $n^2 \cos^2 r = n^2 - \sin^2 i = n^2 - 1 + \cos^2$ i:


$$
(k + 1)^2 \cos^2 i = n^2 - 1 + \cos^2 i, \cos^2 i = (n^2 - 1)/(k (k + 2)).
$$


The bow's radius about the point opposite the Sun is $|D_{\min} - \pi|$ (A11.73).
`deviation.least_incidence_by_bisection` finds the same incidence again by bisecting on the proven sign of dD/di. A
second road with no use of the closed form, and the two agree: 59.4113° for water.

With water's index against air at 589.3 nm, $1.33299 \pm 1.5 \times 10^{-5}$ (IAPWS), the primary bow $(k = 1)$ lies at
$42.0801^\circ \pm 0.039^\circ$ and the secondary $(k = 2)$ at $50.8871^\circ \pm 0.023^\circ$. Between them, no ray
reflected once or twice inside can leave: the sky between the bows is darker, Alexander's dark band (Alexander of
Aphrodisias, around 200).

### Descartes's bow, 1637

Descartes took water's refraction "as 187 to 250", $n = 250/187 = 1.33690$, and computed by hand the turning of rays
entering a drop at many heights (D11d.5, Les Météores, Discourse VIII). He found the greatest angle of the primary
41°30′ and the least of the secondary 51°54′. The engine's closed form with his own index gives 41°30.87′ and 51°54.44′.
His figures are computations from his index. They agree with the formula to a minute: a check of his arithmetic.

Adding 17′ for the Sun's half-width, he gave 41°47′ and 51°37′ for the bows' edges. He prints no uncertainty, so the
evidence rows read undecided. With water's modern index the bow moves to $42^\circ04.8' \pm 2.3'$.

### The colours, and a universe without them

[The rainbow's 42 degrees](preset:RAINBOW_FROM_A_DROP) sends three rays of sunlight at 400, 589.3 and 700 nm. They enter
a water drop of 1 mm radius at heights 0.80, 0.86 and 0.92 of its radius, each split by Fresnel's weights. Each ray's
once-reflected path leaves turned back. Its angle from the antisolar point is 180° less its turning:

| Height of entry | Turned, 589.3 nm | Angle from the antisolar point | Share of the power |
|---|---|---|---|
| 0.80 R | 138.7358° | 41.264° | 3.614% |
| 0.86 R | 137.9201° | 42.080° | 5.063% |
| 0.92 R | 139.2748° | 40.725° | 8.235% |

The ray at 0.86 R enters at $\sin i = 0.86$, the least incidence's sine 0.8608, and leaves at the bow's 42.080°. Its
neighbours either side leave inside it. That bunching is the bow. Each colour has its own index: 1.343187 at 400 nm,
1.330159 at 700 nm, so the primary bow lies at 40.620° for violet and 42.493° for red, red outside. The secondary at
53.525° for violet and 50.143° for red, red inside, the order reversed.

Most of the power passes straight through, 92.3% for the ray at 0.80 R. A few percent reflects from the front.

[A universe where light has no colours](preset:COLOURLESS_RAINBOW) runs the same drop with every index held at its value
for 589.3 nm (A11.78. It is a flagged what-if). Every wavelength turns alike, and the readings give 42.0801° for the
primary and 50.8871° for the secondary at 400, 589.3 and 700 nm alike. A white ring, and a prism with no spectrum. Our
rainbow has colour because a bound electron's response depends on how near the light's frequency lies to its resonance.

The ray model also predicts a sharp outer edge to the bow, its intensity infinite at the least deviation. Nature adds
faint supernumerary bows inside the primary. Waves alone explain them. Two rays on either side of the least deviation
leave in one direction with different paths, and they interfere (G. B. Airy, 1838). No ray in this tier can make them.

## A road that looks wet

### The ray equation

Where n varies smoothly, Fermat's principle $\delta \int n$ |dr/$\mathrm{ds}| \mathrm{ds} = 0$ has Euler and Lagrange's
equation (Tier 10) in the arc length s:


$$
d/\mathrm{ds} (n \mathrm{dr}/\mathrm{ds}) = \nabla n.
$$


A ray bends toward the higher index (A11.61). Where n depends on the height y alone, the x-component reads

$$
d/\mathrm{ds}(n \mathrm{dx}/\mathrm{ds}) = 0,
$$

so $n \cos \theta = \beta$ stays constant along the ray, $\theta$ its angle to the horizontal: the symmetry along x
gives a conserved quantity, as Noether's link promises. Take the parameter $\tau$ with $\mathrm{ds} = n d\tau$. Then
dr/$d\tau = n$ dr/ds and


$$
d^2r/d\tau^2 = n d/\mathrm{ds} (n \mathrm{dr}/\mathrm{ds}) = n \nabla n = \nabla(n^2)/2,
$$


the motion of a body in a force field. Where $n^2 = n_0^2 + \alpha y$ the force is constant,
$\mathrm{dx}/d\tau = \beta$, $d^2y/d\tau^2 = \alpha/2$, and the ray is a parabola, exactly:


$$
y(x) = y_0 + \tan \theta_0 x + \alpha x^2/(4 \beta^2).
$$


Where n² is linear in height the engine traces this parabola in closed form. The engine steps any other profile by
Störmer–Verlet in $\tau$. Its error comes from a run at half the step. For n² linear the Verlet ray and the parabola
agree within $10^{-12}$ m over 40 m, since Verlet integrates a constant force exactly
(`tests/test_tier11d_bent_and_spread.py`). A downward ray turns flat where $n^2 \cos^2 \theta = \beta^2$, and its lowest
point is


$$
y_{\text{low}} = y_0 - n_0^2 \sin^2 \theta_0/\alpha.
$$


### The mirage

Air over a sunlit road is hottest, thinnest and of lowest index at the ground.
[A road that looks wet](preset:MIRAGE_ON_A_HOT_ROAD) holds air at 50 °C at the road rising linearly to 30 °C at 10 cm
and uniform above. It has eight strata, each with n² linear in height between the modified Edlén equation's indices at
its edges. The air is dry, at 101 325 Pa and 589.3 nm (A11.80). The equation gives 1.000247 at the road and 1.000263
above: a rise of $1.63503 \times 10^{-5}$ across the layer.

The equation's own error, $1.9 \times 10^{-7}$, is common to the
two temperatures and scales their difference by at most $7 \times 10^{-4}$ of itself. So the rise carries a range of
$10^{-16}$ from the arithmetic and that scale beside it. A ray grazing the layer curves with radius
$n/(\mathrm{dn}/\mathrm{dy}) = 6117.7$ m.

A ray from the uniform air heading down at $\theta_0$ turns back if its turning point n_top $\cos \theta_0$ lies above
the road's index. The steepest ray turned back has $\cos \theta_0 = n$_road/n_top, $\theta_0 = \sqrt{2 \Delta n/n}$ to
first order: 0.3276°. From an eye 1.5 m up, a ray at that angle would meet the road $1.5 m/\tan 0.3276^\circ = 262.3$ m
ahead. The run sends four rays from the eye:

| Slope | Angle down | What the run shows | Lowest point, closed form for n² linear across the layer |
|---|---|---|---|
| −0.0050 | 0.2865° | turned back; at 400 m it is 0.682 m up, rising at 0.849° | 2.35 cm |
| −0.0054 | 0.3094° | turned back; at 400 m 0.945 m up, rising at 1.004° | 1.08 cm |
| −0.0058 | 0.3323° | meets the road at 271.35 m | the road |
| −0.0060 | 0.3438° | meets the road at 259.20 m | the road |

The two shallow rays cross no stratum boundary below 2.5 cm and 1.25 cm, the lowest the readings name, which brackets
the closed form's 2.35 cm and 1.08 cm. Run backwards, each turned ray is light from the sky reaching the eye from the
direction of the road beyond about 260 m. The sky lies on the road there. A car beyond stands in it upside down. 

The steeper rays reach the road itself. The temperature profile is a chosen one, labelled so. Air's index at each
temperature is the dataset's.

## Lenses, mirrors and instruments

### The paraxial limit

Near the axis $\sin \theta = \theta$ within $\theta^3/6$, a relative error of $\theta^2/6$: 0.13% at 5°, 0.0013% at
0.5°. In that limit every surface acts on a ray's height h and slope u linearly (A11.72). At a spherical surface of
radius R between indices $n_1$ and $n_2$, Snell's law $n_1 (u + h/R) = n_2$ (u' + h/R). The angles, measured from the
surface's normal at height h, give


$$
n_2 u' = n_1 u - (n_2 - n_1) h/R,
$$


and for an object at distance s imaged at s', with $u = h/s$ and $u' = -h/s'$,


$$
n_1/s + n_2/s' = (n_2 - n_1)/R.
$$


Two surfaces with no gap between them, glass of index n in air, add their powers: the thin lens, $1/s + 1/s' = 1/f$ with


$$
1/f = (n - 1)(1/R_1 - 1/R_2),
$$


R positive for a surface whose centre lies behind it. A thickness d between the surfaces adds a term:

$$
1/f = (n - 1)(1/R_1 - 1/R_2 + (n - 1) d/(n R_1 R_2)),
$$

the lensmaker's formula `paraxial.lensmaker` computes. In matrix form a gap of length d is [[1, d], [0, 1]] and a thin
lens [[1, 0], [−1/f, 1]]. A system is their product, and its focal length is −1/C, refused where C may be zero, an
afocal system (A11.72). A spherical mirror focuses at R/2. The engine's traced rays near the axis of a concave mirror of
$R = 1$ m cross it at 0.5 m within $10^{-6}$ m (`tests/test_tier11d_rays.py`).

### Kepler's telescope

[Kepler's telescope](preset:KEPLERS_TELESCOPE) holds two biconvex lenses of N-BK7. The objective has radii 0.5168 m,
thickness 4 mm and aperture 30 mm: the lensmaker's formula gives 0.50113 m, beside 0.50047 m for the same lens taken
thin. The eyepiece, radii 51.68 mm and 6 mm thick, gives 0.0510562 m. They stand 0.5522 m apart, the sum of the focal
lengths. So the system is afocal: parallel light in, parallel light out, its angles magnified by the matrix's


$$
D = -f_o/f_e = -9.8153.
$$


Five rays of starlight 30 mm wide at 0.5° to the axis cross the four surfaces, traced exactly. They leave between
4.9431° and 4.9697° on the other side of the axis, turned over, within 0.027° of one another: the system is afocal to
that width. Their magnification, $\tan \theta$_out/$\tan \theta$_in, runs from 9.911 to 9.964: the exact trace exceeds
the paraxial matrix's 9.815 by 1.0% to 1.5%. That gap is the paraxial limit's error, made visible. 

The third-order terms (Seidel's aberrations) the limit leaves out, chiefly the eyepiece's, where the rays cross at near
5°. The paraxial formula holds within the gap the trace measures, an estimate for this system. Each ray keeps 84.19% of
its power through four surfaces, Fresnel's losses at near-normal incidence, $(1 - 0.042)^4 = 0.842$.

### The compound microscope

[The compound microscope](preset:COMPOUND_MICROSCOPE) holds an objective of radii 10.336 mm and 4 mm thick, 10.715 mm
focal length by the lensmaker's formula. An eyepiece of radii 25.84 mm, 26.053 mm focal length, 101.1 mm apart. A
specimen 12.5 mm before the objective images at 1/(1/10.715 − 1/12.5) mm = 75.0 mm, enlarged 6.00 times and inverted, at
the eyepiece's focus. The eyepiece adds $N/f_e = 250/26.053 = 9.60$ for an eye whose nearest distinct vision is
$N = 0.25$ m (a convention), and the magnification is $M = -57.6$. Four rays leave one point of the specimen, 0.2 mm
above the axis, at −2°, −1°, 1° and 2°.

They leave the eyepiece between 2.339° and 2.874°, within 0.53° of one another: nearly parallel, an image at infinity
for a relaxed eye. Their spread is the system's aberrations, which the paraxial matrix leaves out, for rays leaving the
specimen at up to 2°.

## Metal, cages and guides

### Plates that cut a wave off

Between two flat perfect conductors a distance a apart, a wave whose E lies along the plates must vanish at both
(A11.76). Across the gap it is a standing wave $\sin(m \pi y/a)$, so its wavenumber across is $m \pi/a$, and along the
guide


$$
k_z^2 = (\omega/c)^2 - (m \pi/a)^2.
$$


$k_z$ is real only above the cutoff $f_m = m c/(2a)$: 1.49896 GHz for plates 10 cm apart, $m = 1$. Above it the wave's
envelope runs at $c \sqrt{1 - (f_c/f)^2}$, 0.866 c at twice the cutoff. Below it $k_z$ is imaginary and the wave dies
along the guide, falling e-fold in $c/(2\pi \sqrt{f_c^2 - f^2})$: 3.68 cm at half the cutoff. The perfect conductor is
the limit of a metal whose conductivity grows without end. A real metal lets the field into a skin of depth
$\sqrt{2/(\mu_0 \sigma \omega)}$, which this tier leaves out with the grid.

[Two metal plates: waves above a cutoff travel, below it they die](preset:WAVEGUIDE_CUTOFF) reads plates 10 cm apart:
cutoffs at 1.498962 and 2.997925 GHz. At 1 GHz the wave dies e-fold in 4.2729 cm, $c/(2\pi \sqrt{f_c^2 - f^2})$; at 2
GHz its envelope runs at 0.66203 c, $\sqrt{1 - (1.498962/2)^2}$, and at 2.5 GHz at 0.80031 c.

### Cherenkov's cone

A charge moving through a medium faster than light there, v > c/n, leaves light behind it on a cone. In a time t it runs
v t. The wavelet it left at the start has spread c t/n. The wavelets from every point of its path add in phase on their
common tangent, Huygens's construction, at an angle to the path with


$$
\cos \theta = (c t/n)/(v t) = 1/(n \beta):
$$


51.32° for $\beta = 0.8$ in a medium of $n = 2$ (`interference.cherenkov_angle`), refused where $n \beta \le 1$, below
the medium's speed of light. It is the optical twin of a supersonic boom.

[The optical sonic boom: a charge faster than light in its medium](preset:CHERENKOV_CONE) runs a charge at 0.8 c through
a medium of index 2. $n \beta = 1.6$, the light leaves the path at $\acos(1/1.6) = 51.31781^\circ$, the cone's half
angle at the charge is 38.68219°. Every wavelet touches the cone, the largest gap between a wavelet's radius and its
distance to the cone $0 \pm 4 \times 10^{-15}$ m. At 0.4 c, $n \beta = 0.8$ and no cone forms.

## The blue sky and the red Sun

A molecule of air is far smaller than the wavelength. The passing field shakes it as a dipole whose acceleration is
$-\omega^2$ times its displacement. A dipole radiates in proportion to the square of its acceleration. So the scattered
power rises as $\omega^4$, as $1/\lambda^4$ (Rayleigh, 1871). Blue at 450 nm scatters $(650/450)^4 = 4.353$ times as
strongly as red at 650 nm, and the sky is blue. The cross-section of one molecule follows from the gas's index measured
at a number density N (A11.74):


$$
\sigma = (24 \pi^3/(\lambda^4 N^2)) ((n^2 - 1)/(n^2 + 2))^2 F,
$$


F King's factor for molecules that are not spheres. Unpolarized sunlight scattered at $\theta$ from its beam has
intensity in proportion to $(1 + \cos^2 \theta)/2$ . Its polarized share is $\sin^2 \theta/(1 + \cos^2 \theta)$: wholly
at 90°, the band of sky a polarizer darkens.

Sunlight crossing an air mass m keeps $e^{(-\tau m)}$ of each colour. For a uniform shell of thickness H on a sphere of
radius $R$. A ray at zenith angle z travels s through it, with $(R + H)^2 = R^2 + s^2 + 2 R s \cos$ z:


$$
m = s/H = \sqrt{(R \cos z/H)^2 + 2R/H + 1} - R \cos z/H,
$$


1 overhead and, for $H = 8$ km and $R = 6371$ km, 39.92 at the horizon. At sunset the scattering has removed the blue
from the beam forty times over, and the Sun is red. This tier's datasets trace no measurement of the sky, so these
figures stand without a comparison.

## A universe of negative index

Every natural medium has n > 0 (A11.71). In 1968 Veselago asked what a medium with $\epsilon$ and $\mu$ both negative
would do. Its index is $-\sqrt{\epsilon\mu}$. Snell's law $n_1 \sin \theta_1 = n_2 \sin \theta_2$ with $n_2 = -1$
sends the refracted ray to the same side of the normal as the incident one, $\theta_2 = -\theta_1$. Its impedance
$\sqrt{\mu/\epsilon}$ equals vacuum's, so nothing reflects.

[A universe of negative index](preset:NEGATIVE_INDEX_UNIVERSE) sets two slabs 2 m thick in vacuum, one of N-BK7 and one
of index −1. It is a flagged what-if that the surface itself must allow (A11.71, A11.78). Rays leave a point 1 m before
each at 10°, 25° and 40°. Through N-BK7 they bend toward the normal, to 6.574° and 16.179°, and spread on. 

The 40° ray refracts to 25.075°, meets the slab's top at 64.9°, past the critical angle, and reflects wholly. Through
the what-if slab each ray bends back across the normal, crosses the axis at the slab's middle and again 1 m beyond it.
The readings put every crossing at $x = 2$ m.

Every ray keeps all its power. The optical length inside is negative, n L with $n = -1$. It cancels the path outside:
every ray reaches the image with the same phase, a perfect image of a point. No natural matter does this. Its absence is
a fact about matter, whose electrons respond with a positive $\epsilon$ below their resonances and whose magnetism at
light's frequencies is negligible. $\mu = 1$.

## What breaks without each law

- Light made of rays alone: no fringes, no bright spot behind a disc, no light across a gap, no supernumerary bows. A
  slit's shadow sharp at any width. Poisson's spot and the tunnelling table are the measure of what rays miss.
- An index the same for every colour: a white rainbow and a prism with no spectrum
  ([A universe where light has no colours](preset:COLOURLESS_RAINBOW)).
- No half-wave flip at a denser medium: a soap film's top bright, and Newton's centre bright.
- A negative index: perfect lenses from flat slabs, and refraction to the wrong side
  ([A universe of negative index](preset:NEGATIVE_INDEX_UNIVERSE)).
- Galileo's addition of velocities for light: a fringe shift of 0.4 that Michelson and Morley did not see
  ([Michelson's arms on a moving Earth](preset:MICHELSON_ON_A_MOVING_EARTH)).

## The trigger to leave

Michelson and Morley's arms carry the question this tier cannot answer. A still ether and Galileo's rule for adding
speeds predict 0.400 fringe. The experiment bounds the shift below 0.02, "certainly". Maxwell's equations fix the speed
of light at c with no reference to any frame. Galileo's change of frame gives c − v and c + v. 

One of them must give way. `simulation/presets/tier11d.py`'s evidence row reads "excluded". Tier 13b takes it up:
Einstein's two postulates, the Lorentz transformation, and clocks and rods that depend on the frame. Beyond the planned
tiers, the light this tier holds is a classical wave. The photoelectric effect and the spectrum of a hot body wait for
the quantum tiers.

## The simulation

A wave bench is the other system, for the wave experiments a ray cannot show (`add_wave_bench`). `add_double_slit`,
`add_slit`, `add_disc`, `add_newtons_rings`, `add_film_wedge`, `add_coating`, `add_gap`, `add_plates` and `add_charge`.
The engine reads each in its closed form, and, where it has one, a second computation beside it. `add_fermat_path` sets
a path of least time on an optical table. An optical table is a system the Scene holds by name, in a plane of two axes,
in air, water or vacuum (`simulation/optics.py`). Its elements are shapes of a medium: `add_slab`, `add_prism`,
`add_drop`, `add_lens`, `add_mirror`, `add_screen` and `add_hot_road`.

A medium is "air",
"water" or "N-BK7" from the OPTICS dataset with its range, "vacuum", or a typed index labelled chosen (A11.78). The user
adds rays with `add_ray` (one or several wavelengths, split by Fresnel's weights on request) and `add_beam` (parallel
rays across a width). `move_element`, `set_element_medium`, `move_ray`, `set_ray_direction` and `set_ray_wavelengths`
change a table at any moment, and the engine traces its paths again.
`set_optics_what_if(table, "negative index" | "colourless")` bends a law, flagged in every reading.

The engine refuses two elements whose circles may meet, since the medium where they overlap would be ambiguous (A11.79).
The readings (`simulation/optics_readings.py`) give each element's closed forms (critical and Brewster angles, a drop's
bows, a prism's least deviation, a lens's focal length). Each ray's events, power, headings, optical length, travel
time and front.

### Every scenario, and the preset that shows it

| Preset | What it shows |
|---|---|
| [Newton's prism](preset:NEWTONS_PRISM) | dispersion: violet turned 1.82° more than red by a 64° prism of N-BK7 at least deviation |
| [The rainbow's 42 degrees](preset:RAINBOW_FROM_A_DROP) | the least deviation in a drop: 42.08° and 50.89°, colours reversed between them; Descartes's index beside |
| [A universe where light has no colours](preset:COLOURLESS_RAINBOW) | the same drop with one index for every colour: a white bow |
| [A road that looks wet](preset:MIRAGE_ON_A_HOT_ROAD) | the ray equation in hot air: rays shallower than 0.3276° turned back, the sky on the road from about 260 m |
| [Kepler's telescope](preset:KEPLERS_TELESCOPE) | an afocal pair, magnifying angles 9.9 times; the exact trace against the paraxial matrix |
| [The compound microscope](preset:COMPOUND_MICROSCOPE) | a real image six times larger, looked at through an eyepiece: $M = -57.6$ |
| [Light trapped in a glass rod](preset:OPTICAL_FIBRE) | total reflection in air; in water the critical angle rises to 61.53° and the steeper ray leaks |
| [Brewster's angle at water](preset:BREWSTERS_ANGLE) | reflected and refracted at right angles at 53.12°, p-light not reflected; Brewster's 52°45′ beside |
| [Ptolemy's table of refraction](preset:PTOLEMY_AGAINST_SNELL) | the sine law against Ptolemy's eight pairs: agrees to 70°, disagrees at 80° |
| [A universe of negative index](preset:NEGATIVE_INDEX_UNIVERSE) | a slab of index −1 images a point perfectly; N-BK7 beside it spreads the rays |
| [Foucault's water: light slower than in air](preset:LIGHT_SLOWER_IN_WATER) | the water's front 3.333 ns behind the air's after 3 m |
| [Foucault's turning mirror: the speed of light in space](preset:FOUCAULT_SPEED_OF_LIGHT_1862) | a round trip of 40 m in 133.46 ns; Foucault's 298 million $m/s 6.21\sigma$ below the exact c |
| [The lifeguard's quickest path: Snell's law from least time](preset:LIFEGUARD_FERMAT) | the quickest path crosses at 27.62 m; $\sin \theta_1/\sin \theta_2 = 3.5$, the ratio of the speeds |
| [Light across a gap where no ray can go](preset:LIGHT_TUNNELS) | 0.610, 0.236 and 0.0116 of s-light across gaps of 100, 200 and 500 nm; the rays give 0 |
| [A soap film: bands by thickness, a black top](preset:SOAP_FILM_COLOURS) | each colour brightest at its quarter wave; zero thickness reflects nothing |
| [A quarter-wave coating on glass](preset:ANTI_REFLECTION_COATING) | $9.9 \times 10^{-9}$ reflected by the ideal layer against 0.0421 bare |
| [Young's two slits: a wavelength from a screen](preset:YOUNGS_DOUBLE_SLIT) | fringes 2.883 mm apart; the wavelength read back 576.09 nm, the slits' width pulling the peaks in |
| [Newton's rings: a dark centre](preset:NEWTONS_RINGS) | the bright rings' gaps at 1, 3, 5, $\ldots$ of Newton's 1/178 000 inch |
| [Poisson's refutation: the bright spot in a shadow](preset:POISSONS_SPOT) | the open wave's intensity on the axis behind a disc; the rays give 0 |
| [A slit narrowed to a few wavelengths](preset:SLIT_NARROWED) | the rays' share of the light 0.94, 0.87, 0.090 as the Fresnel number falls from 9 to 0.0225 |
| [Two metal plates: waves above a cutoff travel, below it they die](preset:WAVEGUIDE_CUTOFF) | cutoff 1.499 GHz; 4.27 cm decay at 1 GHz, 0.662 c at 2 GHz |
| [The optical sonic boom: a charge faster than light in its medium](preset:CHERENKOV_CONE) | the cone at 51.32° for 0.8 c in $n = 2$; none at 0.4 c |
| [Michelson's arms on a moving Earth](preset:MICHELSON_ON_A_MOVING_EARTH) | the still ether's 0.4 fringe excluded by the bound of 0.02: Tier 13b's trigger |

### Read from the runs

Every figure comes from `python tools/run_preset.py KEY --at …`, which prints what the sandbox shows.

| Preset | At | Reading | The closed form |
|---|---|---|---|
| LIGHT_SLOWER_IN_WATER | 5 ns | air front at $x = -0.20145$ m, water front at −0.52583 m | 1.49896 m/1.000272 from −1.7 m; 0.2 m of air, then (1.49896 − 0.20005) m/1.333349 |
| LIGHT_SLOWER_IN_WATER | 15 ns | travel times 13.005 ns and 16.338 ns | $3 m \times (1.333349 - 1.000272)/c = 3.333$ ns apart |
| FOUCAULT_SPEED_OF_LIGHT_1862 | 40, 80, 130 ns | front at $x = 11.988$ m, 16.023 m (returning), 1.0376 m | $40 m \times 1.000272/c = 133.46$ ns for the round trip |
| PTOLEMY_AGAINST_SNELL | 0.5 ns | refracted at $7.4852^\circ \ldots$ 47.6291° | $\asin(\sin i/1.33299)$ |
| BREWSTERS_ANGLE | 0.6 ns | at 53.12°: refracted 36.8754°, reflected 3.913% | $\theta_1 + \theta_2 = 90^\circ$; $\sin^2(16.245^\circ)/2 = 3.91$% |
| OPTICAL_FIBRE | 1.4 ns | in water the 45° ray refracts out at its first wall | wall at 51.57°, critical angle 61.53° |
| NEWTONS_PRISM | 0.6 ns | 589.3 nm turned 42.9360° | $D_{\min} = 2 \asin(1.516315 \sin 32^\circ) - 64^\circ = 42.93596^\circ$ |
| RAINBOW_FROM_A_DROP | 30 ps | the ray at 0.86 R leaves at 42.080° | bow radius $42.0801^\circ \pm 0.039^\circ$ |
| COLOURLESS_RAINBOW | 30 ps | primary 42.0801° at 400, 589.3 and 700 nm | one index, one bow |
| MIRAGE_ON_A_HOT_ROAD | $1.4 \mu s$ | slopes −0.0058 and −0.0060 meet the road at 271.35 m and 259.20 m | steeper than 0.3276° |
| KEPLERS_TELESCOPE | 2.6 ns | out at 4.9431° to 4.9697° for 0.5° in | $-f_o/f_e = -9.8153$, paraxial |
| COMPOUND_MICROSCOPE | 1 ns | out at 2.339° to 2.874° | an image at infinity, paraxial |
| NEGATIVE_INDEX_UNIVERSE | 16 ns | each what-if ray crosses the axis at $x = 2$ m, power 1 | $\theta_2 = -\theta_1$, matched impedance |
| MICHELSON_ON_A_MOVING_EARTH | 80 ns | both arms 33.50915 m of optical length, 111.77 ns | 33.5 m of path each, at air's 1.000273 for 550 nm: equal |

## Assumptions

The engine's (`physics/assumptions/tier11d.py`) and the simulation's (`simulation/optics_assumptions.py`). The code
enforces each, and it cites its id on the line of the check and named with the tests that check it:

| Id | Assumption | Its limit |
|---|---|---|
| A11.57 | Light at a flat boundary is a closed form: Snell, Fresnel, the critical and Brewster angles, the evanescent depth, the frustrated transmission | a flat, sharp boundary between lossless media; a surface rough on the scale of $\lambda$ scatters |
| A11.58 | Complex numbers carry a range on each part | a square root across the cut is refused |
| A11.59 | Rays run straight, refract by Snell's law and split by Fresnel's weights | hits at an edge, a graze or the critical angle within the ranges are refused |
| A11.60 | The ray model holds where the Fresnel number is large; each ray carries the blur $\lambda L/a$ | the blur is an estimate; near $a^2/(\lambda L) = 1$ the rays fail (Arago's disc at 1 m: 1.8) |
| A11.61 | Rays in graded air follow d/ds(n dr/ds) = ∇n | exact for n² linear in height; stepped elsewhere, its error estimated at half the step |
| A11.62 | An index follows its material's dispersion formula within its fitted range | N-BK7 from 312.6 to 2325.4 nm; water from 400 to 700 nm; air from 300 to 1700 nm |
| A11.67 | Inverse functions are enclosed through the forward ones | $J_0$ and $J_1$ summed for arguments up to 25 |
| A11.68 | A stack of layers is exact for one plane wave | parallel faces, one wavelength, coherent bounces |
| A11.69 | Light that interferes is coherent and monochromatic | fringes last over a path difference near $\lambda^2/\Delta\lambda$, about $1 \mu m$ for white sunlight (an estimate) |
| A11.70 | Diffraction is computed by the scalar theory | polarization set aside; apertures many wavelengths across |
| A11.71 | Matter's index is positive; a negative index is a what-if | a surface must allow it |
| A11.72 | Lenses and mirrors in the paraxial limit | $\sin \theta = \theta$ within $\theta^3/6$; the telescope's trace departs by 1.0% to 1.5% |
| A11.73 | A drop and a prism turn rays by Snell's law at each face | a sphere exactly; a real drop flattens as it falls |
| A11.74 | Air scatters as independent dipoles far smaller than the wavelength | molecules, far below $\lambda$; dust and droplets scatter otherwise |
| A11.75 | Polarization is Jones's vector | ideal elements; partial polarization as an incoherent mix |
| A11.76 | Guides keep light by total reflection or by conducting walls | perfect conductors; a real metal has a skin depth |
| A11.77 | Light leaves at time zero; its paths stand and its front moves at c/n | a steady state; an element moved by hand is re-traced at once, 3.336 ns per metre of air |
| A11.78 | A medium is a dataset's or a typed index labelled chosen | two what-ifs flagged in every reading |
| A11.79 | Elements on a table do not overlap | overlapping media are ambiguous |
| A11.80 | Air over a hot road is layered, linear in temperature, dry | dry air at 101 325 Pa; the Edlén error common to the strata |

The idealizations under them, each with its limit:

- Forces act at a distance at once (spec A5). In this tier light itself is the signal. Its front moves at c/n (A11.77).
  What stands at once is each path, the steady state of a table whose elements move slowly beside 3.336 ns per metre.
- A rigid element: a lens or a prism keeps its shape exactly, an infinite speed of sound in the glass, as for Tier 6's
  bodies.
- A linear medium: n is independent of the light's strength while its field is small beside the atoms' own, about
  $10^{11}$ V/m.
- A medium the same in every direction: birefringent crystals such as Iceland spar, in Brewster's table, get one index
  in the engine.
- Rays carry power and no phase: the bow's sharp edge and a lens's perfect focus are the ray model's, and waves soften
  both.

The plan's A11.54 to A11.56 and A11.63. The grid's materials and its reading of a reflected fraction wait for materials
in Tier 11c's grid and stand unregistered (below).

## Measured results and their verdicts

| Measurement, with its source | Its uncertainty | Prediction | Verdict |
|---|---|---|---|
| Ptolemy's refraction into water, 10° to 70° (Smith 1996, D11d.1) | "to within around half a degree", read as a bound: $\sigma = 0.289^\circ$ | Snell, $n = 1.33299 \pm 1.5 \times 10^{-5}$ | agrees, $0.06\sigma$ to $2.34\sigma$ |
| Ptolemy's refraction into water at 80° | the same | 47.6291° | disagrees, $8.21\sigma$ |
| Brewster's polarizing angle of water, 52°45′ (Phil. Trans. 105, 125, 1815; D11d.8) | 16.2′, estimated from his table's scatter (0.51%), labelled | 53°7.38′ | agrees, $1.38\sigma$, on an estimated $\sigma$ |
| Michelson and Morley's fringe shift (Am. J. Sci. 34, 333, 1887) | an upper limit, 0.02 "certainly", 0.01 "probably" | a still ether: 0.400 | excluded, 20 times the bound |
| Fresnel's drag in water, 0.434 (Michelson and Morley 1886) | $\pm 0.02$, "possible error", its kind unstated | $(n^2 - 1)/n^2 = 0.437$ | undecided |
| Descartes's bows, 41°30′ and 51°54′ (Les Météores 1637; D11d.5) | none printed | 41°30.87′ and 51°54.44′ with his index 250/187 | undecided; a computation from his index |
| Newton's rings, 1, 3, 5, $\ldots \times 1/178$ 000 inch (Opticks; D11d.2) | none printed | odd quarter waves; $\lambda = 570.8$ nm | undecided |
| Newton's spectrum, 10¼ by 2⅛ inches at 18½ feet (Opticks; D11d.2) | "about"; none printed | the spread of an unknown glass | undecided |
| Young's undulations, 15 colours (Phil. Trans. 92, 12, 1802; D11d.3) | none printed | colour names have no defined wavelength | undecided; the table stands as history |
| Arago's spot behind a 2 mm disc (Fresnel's Œuvres, vol. 1, p. 369; D11d.4) | an observation | bright, $I/I_0 = 0.999999$ at 1 m; rays: dark | the wave theory's sign; no figure to compare |
| Foucault's speed of light in space, $298 \times 10^6$ m/s (C. R. 55, 501, 1862; LIGHT_SPEED) | his bound on the corrections, 500 000 m/s, read as a maximum: $\sigma = 288$ 675 m/s | the exact c, 299 792 458 m/s | disagrees, $6.21\sigma$ |
| Foucault's water (C. R. 30, 551, 1850; D11d.10) | a thirtieth of a deviation, his resolution | waves: slower by c/n; corpuscles: faster | the sign decided for the wave theory; the size undecided |
| N-BK7's catalogue indices (SCHOTT 2022; D11d.6) | a melt's tolerance unstated | Sellmeier's formula reproduces all twenty within $1.5 \times 10^{-5}$ | no verdict: the formula is fitted to them |
| Water's index (IAPWS R9-97; D11d.7), air's (modified Edlén; D11d.9) | $1.5 \times 10^{-5}$ and $1.9 \times 10^{-7}$, carried as ranges | used as inputs | none: they are the inputs |

## Left out

- The grid's optics: materials painted into Tier 11c's grid. A plane wave injected across a line, the reflected fraction
  read from the scattered field, the skin depth and a lossy cell, the Faraday cage. Tier 11c's grid reached main after
  the team built this tier, and it holds vacuum alone.
- Presets the plan names and this tier has not built: GLASS_SLAB_REFLECTS, SNELL_AT_30_DEGREES, DOUBLE_SLIT_FRINGES,
  RAYS_AGREE_WITH_WAVES and FARADAY_CAGE. Their physics is in the engine and checked by the tests quoted above.
- Magnesium fluoride's index (D11d.11), untraced; a measured rainbow radius and any measurement of the sky's colour,
  untraced.
- Supernumerary bows, birefringence, nonlinear optics, dispersive media on a grid, partial coherence and the photon.

## Departures from the plan

1. The plan built 11d on Tier 11c's grid. Tier 11c was not on main when the team built this tier. Its grid still has no
   materials. So the closed form meets the trigger (`fresnel.reflectance`). The grid's assumptions A11.54 to A11.56 and
   A11.63 stand unregistered.

   The plan's simulation ids A11.64 to A11.66 are used by the engine's later additions. The Scene's optical tables use
   A11.77 to A11.80.
2. The tier holds more than the plan named. It holds polarization by Jones's vectors, guides, scattering, paraxial
   instruments, the prism and the negative index (A11.67 to A11.76). Its presets are optical tables of rays.
3. The index fitted to Ptolemy's water table, least squares in the logarithmic residuals DATA.md uses, is 1.3057. The
   plan's 1.3116 came from another fit. The gaps against Snell's law here use 1.33299 from the IAPWS formula. The plan
   used the rounded 1.3330, and the gaps differ from the plan's by at most 0.01°.
4. Two presets' descriptions disagreed with their builds, and the review set them to the builds. NEWTONS_PRISM's gave
   violet 39.85° and red 38.28° for an equilateral prism. Those are the least deviations of a 60° prism (39.8516° at 400
   nm by the closed form). The build uses Newton's 64°, which turns violet 44.40° and red 42.56° in the run.
   OPTICAL_FIBRE's named rays at 20° and 50°. The build sends 20° and 45°.
5. The review set two readings right. Newton's breadth of 2⅛ inches is the Sun's half degree only once the hole's
   quarter inch comes off. As his text does, it gives 0.48°, where the old text gave 0.55°. And SCHOTT's datasheet does
   not say whether its indices are against air or vacuum. The engine's reading against vacuum is now named, with the
   shifts the other reading would bring, under Sellmeier's formula above. Settling it belongs to a re-opening of the
   dataset, with SCHOTT's own statement of its convention read and traced.

## Concept to code

| Concept | Code |
|---|---|
| inverse functions, $\exp$, Bessel's $J_0$ and $J_1$ | `mathematics/trigonometric.py` |
| the angle between two vectors, $\arccos\,(u\cdot w/\lvert u\rvert\lvert w\rvert)$, cosine cut to $[-1, 1]$ | `trigonometric.angle` (re-opened here: `mathematics/vector.py` is Tier 1 and may not import Tier 11d's `acos`; language spec 12.5, B15b) |
| phasors | `complex_numbers.Complex`, `expi`, `sqrt` |
| Snell, Fresnel, Brewster, the critical angle, the evanescent depth, tunnelling | `fresnel.snell`, `Coefficients`, `reflectance`, `brewster_angle`, `critical_angle`, `evanescent_depth`, `frustrated_transmission` |
| thin films and stacks | `layers.stack`, `layers.airy_sum`, `layers.quarter_wave` |
| two slits, gratings, Michelson, Newton's rings, Cherenkov | `interference.double_slit`, `grating`, `orders`, `fringe_positions`, `michelson`, `ether_fringe_shift`, `newtons_ring`, `cherenkov_angle` |
| scalar diffraction | `diffraction.disc_on_axis`, `hole_on_axis`, `round_obstacle`, `edge`, `slit`, `airy_pattern`, `first_dark_ring`, `fresnel_number` |
| rays | `rays.trace`, `Flat`, `Round`, `Surface`, `reflected_share`, `fermat_crossing`, `blur` |
| graded media | `graded.trace_strata`, `parabola`, `lowest_point`, `verlet_ray` |
| the drop and the prism | `deviation.deviation`, `least_incidence`, `bow_radius`, `least_incidence_by_bisection`, `prism_least_deviation`, `index_from_prism` |
| dispersion | `indices.Dispersion`, `sellmeier`, `cauchy`, `abbe_number`, `group_index` |
| paraxial optics | `paraxial.thin_lens_image`, `lensmaker`, `System`, `telescope`, `microscope_magnification`, `chromatic_spread` |
| polarization | `polarization.Jones`, `polarizer`, `wave_plate`, `through`, `malus` |
| guides | `guides.numerical_aperture`, `acceptance_angle`, `v_number`, `single_mode`, `least_bend_radius`, `plate_cutoff`, `guided_speed`, `decay_length` |
| scattering | `scattering.cross_section`, `colour_ratio`, `air_mass`, `scattered_pattern` |
| the measured data | `simulation/datasets/optics.py` (OPTICS, `water`, `air`, `n_bk7`); the RELATIVITY dataset for Michelson and Morley |
| optical tables in the Scene | `simulation/optics.py`, `simulation/optics_readings.py`, `simulation/presets/tier11d.py` |

## Literature

The spec names no sub-tier 11d. Its Tier 11 section gives MIT 8.02 Spring 2002 (W. Lewin) as the primary reference. Its
Literature Map lists Susskind's Theoretical Minimum (Special Relativity and EM, Classical Field Theory) for Tiers 10 to
13. For this tier:

- MIT 8.02, Electricity and Magnetism, Walter Lewin, Spring 2002: Lecture 28 (the index of refraction and the Poynting
  vector). Lecture 29 (Snell's law, refraction and total internal reflection), Lecture 30 (polarizers and Malus's law),
  Lecture 31 (rainbows), Lecture 33 (double-slit interference and interferometers), Lecture 34 (gratings and resolving
  power). The Tier 11d plan confirmed each when the team wrote it.
- MIT 8.03, Vibrations and Waves, Walter Lewin, Fall 2004: Lectures 18 (boundary conditions, Snell, Fresnel, Brewster).
  Lectures 20 (Huygens, interference, thin films), 21 (diffraction) and 22 (rainbows), as the Tier 11 plan's overview
  lists them; unconfirmed here.
- L. Susskind and A. Friedman, The Theoretical Minimum: Special Relativity and Classical Field Theory (Stanford
  lectures). For Maxwell's waves and the frame question Michelson's null opens.
- R. P. Feynman, R. B. Leighton and M.

  Sands, The Feynman Lectures on Physics, Vol. I: ch. 26 (the principle of least time). Ch. 27 (geometrical optics). Ch.
  29 (interference). Ch. 30 (diffraction). Ch. 31 (the origin of the refractive index).

Ch. 32 (light scattering). Ch. 33 (polarization). Vol. II: Ch. 24 (waveguides). Ch. 32 (the refractive index of dense
materials). Ch. 33 (reflection from surfaces). R. P.

  Feynman, QED (1985), ch. 2.
- D. J. Griffiths, Introduction to Electrodynamics, 4th ed. (2017), ch. 9. J.

  D. Jackson, Classical Electrodynamics, 3rd ed. (1999), ch. 7 (Fresnel's equations), 8 (waveguides), 10 (scattering and
  diffraction). M. Born and E.

  Wolf, Principles of Optics, 7th ed. (1999), ch. 1 (the characteristic matrix), 3 (geometrical optics), 8
  (diffraction). NIST DLMF, §7.12 (Fresnel's integrals).
- The history and its data: Ptolemy, Optics, Book V, tr. A. M. Smith, Trans. Am.

  Phil. Soc. 86(2) (1996); R. Descartes, Les Météores (1637), Discourse VIII, Adam and Tannery vol. 6; I. Newton,
  Opticks, 4th ed. (1730); T.

  Young, Phil. Trans. 92, 12 (1802); D. Brewster, Phil. Trans. 105, 125 (1815); A. Fresnel, Mémoire couronné (1819),
  Œuvres vol. 1 (1866), with Arago's report, Ann. chim. phys. 11, 5 (1819); G.

  B. Airy, Trans. Camb. Phil. Soc. 6, 379 (1838); L.

  Foucault, C. R. 30, 551 (1850) and C. R. 55, 501 and 792 (1862); A. A. Michelson and E.

  W. Morley, Am. J. Sci. 31, 377 (1886) and 34, 333 (1887); V. G.

  Veselago, Sov. Phys. Usp. 10, 509 (1968); SCHOTT, Optical Glass Datasheet Collection (2022); IAPWS R9-97 (1997); J. A.
  Stone and J.

  H. Zimmerman, NIST, the modified Edlén equation.
