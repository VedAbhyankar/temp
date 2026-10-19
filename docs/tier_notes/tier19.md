# Tier 19: stars

The lesson's figures from the engine's closed forms are binary64 estimates unless a range is stated; the Sun's figures are the records of `simulation/datasets/sun.py`.

## The question

The Sun shines at $3.83 \times 10^{26}$ W. What holds the Sun up, and how hot must its centre be for a gas of ions and electrons to push outward as hard as gravity pulls inward? Could the Sun be brighter? [The Sun as a polytrope](preset:SUN_AS_A_POLYTROPE) answers the first two with a ball of ideal gas of the Sun's mass and radius, and [Eddington's limit](preset:EDDINGTON_LIMIT) answers the third.

Lane (1870) asked the first question of a gas ball held up by its own heat. Emden (1907) wrote the equation for the general index, and Eddington (1926) took the index 3 as the standard model of a star's interior. The central temperature that results, $1.203 \times 10^7$ K for the zero-age composition, is 23 per cent below the standard solar model of Bahcall et al. (2001), $1.5696 \times 10^7$ K. This tier shows the model, derives each of its steps, and says what it leaves out.

## Hydrostatic equilibrium

Take a thin spherical shell of radius $r$ and thickness $dr$ in a star of total mass $M$ and density $\rho(r)$. The shell has weight $\rho\,dV\,g$, with $g = Gm(r)/r^2$ and $m(r)$ the mass inside $r$. The pressure difference across the shell balances it:

$$
\frac{dP}{dr} = -\frac{\rho\,G\,m(r)}{r^2}, \tag{1}
$$

$$
\frac{dm}{dr} = 4\pi r^2\rho. \tag{2}
$$

These are the two equations of structure. Gravity is Tier 5's $G$ (A5.2); the star's gravity at each radius is the gravity of the mass inside it, which is Tier 5's shell theorem, so no uniform $g$ is assumed. At the Sun's surface the same law gives $g = GM_\odot/R_\odot^2 = 274$ m/s².

Eliminating $m$, by multiplying (1) by $r^2/\rho$, differentiating in $r$ and using (2):

$$
\frac{1}{r^2}\frac{d}{dr}\left(\frac{r^2}{\rho}\frac{dP}{dr}\right) = -4\pi G\rho. \tag{3}
$$

Equation (3) is a second-order equation in $P$ and $\rho$. A second relation closes it: the equation of state.

## The uniform sphere and its central pressure

For a uniform ball of density $\bar\rho = 3M/(4\pi R^3)$, equation (1) with $m(r) = (4\pi/3)\bar\rho r^3$ gives $dP/dr = -(4\pi/3)G\bar\rho^2 r$. Integrating from the surface, where $P = 0$, to the centre:

$$
P_c = \frac{2\pi}{3}G\bar\rho^2 R^2 = \frac{3GM^2}{8\pi R^4}.
$$

For the Sun, with $M = GM_\odot/G = 1.988 \times 10^{30}$ kg and $R = 6.957 \times 10^8$ m, this is $1.34 \times 10^{14}$ Pa. The closed form is a test of the tier (`test_the_uniform_sun_central_pressure_is_three_g_m_squared_over_eight_pi_r_to_the_fourth`). The uniform ball is the simplest hydrostatic model, but its density is not a polytrope's: it is the incompressible limit, $n \to 0$ (below).

## The polytrope and the Lane–Emden equation

A polytrope has an equation of state $P = K\rho^{1 + 1/n}$, where the index $n$ sets the exponent. Let

$$
\rho = \rho_c\,\theta^n, \qquad P = K\rho_c^{1+1/n}\,\theta^{n+1}, \qquad r = \alpha\xi, \qquad \alpha^2 = \frac{(n+1)\,K\rho_c^{1/n - 1}}{4\pi G}.
$$

Substituting into (3) gives Lane's equation (Lane 1870; Emden 1907; Chandrasekhar 1939, ch. IV):

$$
\frac{1}{\xi^2}\frac{d}{d\xi}\left(\xi^2\frac{d\theta}{d\xi}\right) = -\theta^n, \qquad \theta(0) = 1,\quad \theta'(0) = 0. \tag{4}
$$

Equation (4) has a first zero $\xi_1$ where the density, and so the pressure, vanish: the surface. Tier 14d's solver (`engine/tier14d_statistics/lane_emden.py`) integrates (4) with a Richardson-extrapolated step, and returns $\xi_1$ and $\omega_n = -\xi_1^2\,\theta'(\xi_1)$. From these:

- the mass $M = 4\pi\alpha^3\rho_c\,\omega_n$ and the radius $R = \alpha\xi_1$, so the density ratio is $\rho_c/\bar\rho = \xi_1^3/(3\omega_n)$;
- the central pressure $P_c = K\rho_c^{1+1/n} = 4\pi G\alpha^2\rho_c^2/(n+1)$, the value that the equilibrium fixes;
- the central temperature from the ideal gas, below.

The index $n = 0$ is the limit $P \propto \rho^\infty$, the incompressible ball with $\rho = \rho_c$ constant. Equation (4) then reads $\theta'' + (2/\xi)\theta' = -1$, with solution $\theta = 1 - \xi^2/6$: $\xi_1 = \sqrt6$ and $\omega_0 = 2\sqrt6$, so $\rho_c/\bar\rho = 1$, which is the uniform ball of the previous section, with $P_c = 3GM^2/(8\pi R^4)$ reproduced from the general formula. This is the closed form the code uses for $n = 0$.

### The index 3 (Eddington 1926)

For $n = 3$, $\xi_1 = 6.896849$ and $\omega_3 = 2.018236$, so $\rho_c/\bar\rho = 54.18$. The central density of the Sun in this model is $7.64 \times 10^4$ kg/m³, and the central pressure is $1.24 \times 10^{16}$ Pa.

Eddington (1926, The Internal Constitution of the Stars, ch. VI) reached the index 3 from radiative equilibrium: if the share $\beta$ of the pressure carried by the gas is the same at every radius (which holds when the opacity times $L(r)/m(r)$ is constant), then $P_{\mathrm{gas}} = \beta P$ and $P_{\mathrm{rad}} = (1 - \beta)P = aT^4/3$ together give $P = K\rho^{4/3}$ with $K$ fixed by $\beta$ and $\mu$.

The index 3 is therefore not an adiabat: the star's temperature gradient is radiative, and $P \propto \rho^{4/3}$ is the stratification that a constant $\beta$ imposes. The index-3 polytrope is a star whose pressure is set by its density alone, $P = K\rho^{4/3}$. The Sun's core is not a polytrope in detail; the model is kept as the standard first model because its mass, radius and central pressure follow in closed form from the Lane–Emden solution.

The index 1.5 ($\gamma = 5/3$, a monatomic ideal gas) has $\xi_1 = 3.6538$ and $\omega = 2.7141$; its density ratio is 5.99 and its central temperature $7.58 \times 10^6$ K. The index 3 model's central pressure is 92.6 times the uniform ball's, its density ratio 54.18 times the mean: the star is far more concentrated than a uniform ball.

## The ideal gas and the mean molecular weight

The gas is ideal, $P = \rho k T/(\mu m_u)$, with $k$ Boltzmann's constant (Tier 12), $m_u$ the atomic mass unit, and $\mu$ the mean molecular weight: the mass per particle in units of $m_u$. With the central pressure and density of the last section,

$$
T_c = \frac{\mu m_u P_c}{k\rho_c}.
$$

The composition sets $\mu$. A fully ionised gas of hydrogen mass fraction $X$, helium $Y$ and metals $Z$ has, per unit mass, $2X/m_u$ nuclei of hydrogen (one proton and one electron each, two particles), $3Y/(4m_u)$ helium particles (one nucleus and two electrons, three particles per $4m_u$), and $Z/(2m_u)$ metal particles, the standard approximation taking the metals as nuclei of mass number near 2 (one particle per two nucleons). Summing the particles,

$$
\frac{1}{\mu} = 2X + \frac{3Y}{4} + \frac{Z}{2}. \tag{5}
$$

One composition serves the whole tier, $\mu$ here and the opacity $\kappa$ below: the standard solar model's (Bahcall et al. 2001, Table 5, row "Standard"). Its zero-age model has $Y = 0.2735$ and $Z = 0.0188$, so $X = 0.7077$, and (5) gives $\mu = 0.6135$.

Its present centre has $Y_c = 0.6405$ and $Z_c = 0.0198$, so $X_c = 0.3397$: burning has turned half the central hydrogen into helium, and there $\mu_c = 0.8549$. The envelope keeps nearly the zero-age mixture, so the Sun's $\mu$ rises from 0.61 outside the core to 0.85 at the centre. A polytrope has one $\mu$ throughout: it is a chemically uniform star, the zero-age Sun, and the calculator takes $\mu = 0.6135$ for it. The present centre's $\mu_c$ is shown beside it as the other end of the range a single $\mu$ can take.

With $\mu = 0.6135$ and the Sun's uniform-ball pressure, $T_c = 7.04 \times 10^6$ K. With the index 1.5 it is $7.58 \times 10^6$ K, and with the index 3, $1.203 \times 10^7$ K, with the range from G of ±811 K. That range is small beside the choice of $\mu$, to which $T_c$ is proportional: at $\mu_c = 0.8549$ the index 3 gives $1.676 \times 10^7$ K. The density ratio carries the Richardson error of $\omega_n$ from Tier 14d.

The standard model's centre (Table 5) is $T_c = 15.696 \times 10^6$ K, $\rho_c = 152.7$ g cm⁻³ $= 1.527 \times 10^5$ kg/m³ and $P_c = 2.342 \times 10^{17}$ erg cm⁻³ $= 2.342 \times 10^{16}$ Pa, printed to five, four and four digits with no uncertainty: model values, set beside the polytrope as statements.

The caption prints $T_c$ in $10^7$ K and $\rho_c$ in $10^2$ g cm⁻³; the ideal gas at the centre's own $\mu_c$ gives $P = \rho_c kT_c/(\mu_c m_u) = 2.331 \times 10^{16}$ Pa with $10^6$ K and g cm⁻³, 0.5 per cent from the printed $P_c$, and a pressure a thousand times off with the caption's units, so the caption's powers of ten are misprints.

The index 3 at the zero-age $\mu$ gives 0.766 of the standard $T_c$, 0.50 of its $\rho_c$ ($7.64 \times 10^4$ kg/m³) and 0.53 of its $P_c$ ($1.24 \times 10^{16}$ Pa); at today's central $\mu_c$ its $T_c$ is 1.068 of the standard value. The Sun lies between the two ends.

The radiation pressure at the centre is $aT^4/3$, and the check A19.1 states it as a share of the gas pressure: $4.6 \times 10^{-3}$ for the uniform ball, $9.6 \times 10^{-4}$ for the index 1.5, and $4.2 \times 10^{-4}$ for the index 3. The gas is ideal to a few parts in a thousand, so the model holds without radiation pressure entering the equation of state.

## The virial estimate as a cross-check

The virial theorem for a star in equilibrium, $2K + \Omega = 0$, with the gravitational energy $\Omega = -3GM^2/((5 - n)R)$ for a polytrope and $K$ the kinetic energy, gives the volume integral of the pressure:

$$
3\int P\,dV = -\Omega = \frac{3GM^2}{(5 - n)R}, \qquad \langle P\rangle = \frac{3GM^2}{4\pi(5 - n)R^4}.
$$

For the index 0 this is $0.4\,P_c$, the uniform ball's ratio of $2/5$. For the index 3 it is $3GM^2/(8\pi R^4)$, the uniform ball's central pressure: $1.34 \times 10^{14}$ Pa.

Since $\int P\,dV = (k/(\mu m_u))\int\rho T\,dV$, the mass-weighted mean temperature is $\bar T = \mu m_u\langle P\rangle/(k\bar\rho) = 7.04 \times 10^6$ K, which needs no Lane–Emden solution. The index-3 centre is $P_c\bar\rho/(\langle P\rangle\rho_c) = 92.6/54.18 = 1.71$ times hotter than this mean. The virial theorem fixes the size, $7 \times 10^6$ K for the Sun at $\mu = 0.6135$, and the structure sets how much hotter the centre is.

## Eddington's luminosity

Radiation leaving the star at luminosity $L$ passes through a sphere of radius $r$ with flux $F = L/(4\pi r^2)$. Electrons absorb and scatter it, and each unit mass of gas with opacity $\kappa$ (area per unit mass) takes a force $\kappa F/c$. Gravity pulls it with $GM/r^2$ per unit mass. The two balance at every radius when

$$
\frac{\kappa L}{4\pi r^2 c} = \frac{GM}{r^2}, \qquad\text{so}\qquad L_{\mathrm{Edd}} = \frac{4\pi GMc}{\kappa}, \tag{6}
$$

which does not depend on $r$ (Eddington 1926). A star brighter than $L_{\mathrm{Edd}}$ would blow off its outer layers, and a star of mass $M$ and opacity $\kappa$ cannot be brighter than (6) in steady state with this opacity alone.

### The opacity of electron scattering

Thomson scattering by a free electron has cross-section $\sigma_T = 6.6525 \times 10^{-29}$ m². A fully ionised gas has one electron per proton in hydrogen and one per two nucleons in helium (two electrons for four nucleons). Per unit mass the electron count is $(X + Y/2 + Z/2)/m_u$, which is $(1 + X)/(2m_u)$ when the metals are counted as helium is, each contributing one electron per two nucleons. The mass per electron is then $2m_u/(1 + X)$, and the scattering coefficient is

$$
\kappa = \frac{\sigma_T}{\mu_e m_u} = \frac{\sigma_T(1 + X)}{2m_u} = 0.04006\ \mathrm{m^2/kg} \times \frac{1 + X}{2} = 0.020031\,(1 + X)\ \mathrm{m^2/kg},
$$

with $\mu_e = 2/(1 + X)$ the mass per electron in units of $m_u$. The standard rounding is 0.2 cm²/g, that is 0.02 m²/kg, giving $\kappa = 0.02\,(1 + X)$ m²/kg (A19.2). The rounding is 0.16 per cent; counting hydrogen at its atomic mass 1.00794 u and metals at their own $Z/A$ moves $\kappa$ by up to 0.8 per cent more, so the form is within 0.7 per cent of the full count for any $X$ with $Z \le 0.05$, and the code carries a bound of 1 per cent in $L_{\mathrm{Edd}}$'s range.

Free-free and bound-free absorption (by electrons passing ions, and by the inner electrons of the metals) add to $\kappa$: in the Sun's core they exceed electron scattering. Electron scattering alone is the smallest opacity a fully ionised gas has, so (6) with it is the largest luminosity, an upper bound; A19.2 names the choice.

### The numbers

With $\kappa = 0.0342$ m²/kg at the zero-age $X = 0.7077$, the composition of $\mu$ above:

- Sun: $L_{\mathrm{Edd}} = 4\pi GMc/\kappa = 1.464 \times 10^{31}$ W $= 3.82 \times 10^4\,L_\odot$, to 1 per cent. The Sun's luminosity is $2.61 \times 10^{-5}$ of this limit.
- 100 solar masses: $L_{\mathrm{Edd}} = 3.82 \times 10^6\,L_\odot = 1.46 \times 10^{33}$ W. A star of this mass has a luminosity of order $10^6\,L_\odot$, an illustrative figure and not a source-checked one, which is 0.26 of the limit.

The uncertainty of $L_{\mathrm{Edd}}$ is $G$'s relative range, carried in the `Quantity`, and the rounding of $\kappa$ above.

## What the polytrope leaves out

The polytrope with $n = 3$ and the Lane–Emden equation (4) describe hydrostatic equilibrium and the gas law, and nothing more. Two physical processes are missing, and the calculator's numbers carry their effects:

- Energy transport. Equilibrium does not fix how the luminosity leaves the star: the energy equation $dL/dr = 4\pi r^2\rho\,\varepsilon$ (nuclear generation $\varepsilon$), and the temperature gradient, which is radiative (set by $\kappa$ and $L$) or convective (set by the adiabat). A polytrope fixes $P(\rho)$ and so fixes the temperature gradient implicitly, with no link to $L$. The index 3 has $P \propto \rho^{4/3}$ throughout, Eddington's constant-$\beta$ stratification, which is not the adiabat of the gas ($\gamma = 5/3$).
- Composition gradients. $\mu$ in (5) is constant here. In the Sun the hydrogen fraction falls towards the centre as helium is made, so $\mu$ rises there from 0.61 to 0.85, and the temperature for a given pressure and density rises with it. The standard model includes this; the two ends computed above, $1.203 \times 10^7$ K and $1.676 \times 10^7$ K, bracket its $1.5696 \times 10^7$ K.

The polytrope is therefore a model of the equilibrium of a self-gravitating gas, and a check of the sizes of the quantities; the Sun's interior is not a polytrope in detail.

## Saha's ionisation and the Balmer lines

The Balmer lines are strongest in the stars of class A. Payne (1925, p. 86) reports the maximum "in the neighborhood of Class A0"; Menzel had placed it at A3, and Payne thought no significant maximum could be derived, the intensity falling off rapidly beyond A5. Boltzmann's law (Tier 12) has the share of neutral atoms in the second level, $g_2\exp(-E_2/kT)/U_0$, rising with $T$ through the whole range, so excitation alone gives no peak. Saha (1920, 1921) supplied the factor that falls: the ionisation of the neutral atoms, which rises steeply with $T$.

For $\mathrm{H} \rightleftharpoons \mathrm{p} + \mathrm{e}$ in equilibrium, with the electron density $n_e$,

$$
\frac{n_p n_e}{n_H} = S(T) = \frac{2g_p}{U_0}\left(\frac{2\pi m_e kT}{h^2}\right)^{3/2}\exp\left(-\frac{\chi}{kT}\right), \tag{7}
$$

with $g_p = 1$, $\chi = 13.598$ eV (the Rydberg energy with the reduced mass, CODATA 2018), and the factor 2 the electron's spin (its free-particle phase space). The neutral atom's partition function $U_0 = \sum 2n^2\exp(-E_n/kT)$ takes the ground state's weight 2 and the excited levels.

Equation (7) is Boltzmann's law applied to a state whose electron is free. Set an atom in its ground state, of weight $g_1 = 2$, beside the same atom ionised, the proton of weight $g_p = 1$ and the electron with momentum in $d^3p$ and position in $d^3x$. The ionised state lies higher by $\chi + p^2/(2m_e)$, and its number of states is $2\,d^3x\,d^3p/h^3$: one per cell $h^3$ of phase space, times 2 for the spin. Boltzmann's law gives the ratio of the two populations as

$$
\frac{n_p(p)}{n_1} = \frac{2g_p}{g_1}\exp\left(-\frac{\chi + p^2/(2m_e)}{kT}\right)\frac{d^3x\,d^3p}{h^3}.
$$

Each free electron has the volume $1/n_e$ to itself, so $\int d^3x = 1/n_e$, and the momenta integrate to $\int\exp(-p^2/(2m_e kT))\,4\pi p^2\,dp = (2\pi m_e kT)^{3/2}$. Then $n_p n_e/n_1 = (2g_p/g_1)(2\pi m_e kT/h^2)^{3/2}\exp(-\chi/kT)$, and the ground state's population $n_1 = n_H g_1/U_0$ turns $n_1$ into the whole neutral atom, giving (7). The proton's nuclear spin is in both the atom and the ion, and cancels.

With the electrons' density fixed by the electron pressure, $n_e = P_e/(kT)$, the neutral fraction is

$$
f = \frac{1}{1 + S/n_e}, \tag{8}
$$

and the share of all hydrogen atoms in $n = 2$ is

$$
\frac{N_2}{N_{\mathrm{total}}} = f\cdot\frac{8}{U_0}\exp\left(-\frac{E_2}{kT}\right), \qquad E_2 = \chi\left(1 - \tfrac14\right) = 10.199\ \mathrm{eV}. \tag{9}
$$

Equation (9) is the product that the trigger asks for: the Boltzmann share times Saha's neutral fraction. It rises from zero, falls once $f$ does, and has a maximum. At $P_e = 20$ N/m² the maximum is at 9870 K with $N_2/N_{\mathrm{total}} = 8.74 \times 10^{-6}$.

The value 20 N/m² is illustrative, and a model atmosphere sets its range: in the ATLAS9 model of Castelli and Kurucz (2003) for $T_{\mathrm{eff}} = 9750$ K, $\log g = 4.0$ (cgs) and solar composition, $P_e = n_e kT$ runs from 8 N/m² at a Rosseland optical depth of 0.1 to 51 N/m² at depth 1, and is about 38 N/m² at depth 2/3 (computed here from the grid file's $n_e$ and $T$, the depth integrated from its opacity column).

The peak moves with $P_e$: 8790 K at 2 N/m², 9190 K at 5, 9520 K at 10, 9870 K at 20, 10 370 K at 50, and near 11 230 K at 200 N/m², above the range A19.3 admits (the scan refuses it). Across the model's photospheric range, 8 to 51 N/m², the peak lies between 9410 K and 10 390 K, and at 38 N/m² (depth 2/3) it is at 10 220 K.

The class A0 dwarf has $T_{\mathrm{eff}} = 9700$ K in Pecaut and Mamajek's sequence (2013, Table 5; the 2022 version of the table, B9.5V 10 400 K and A1V 9300 K beside it, so about ±350 K for one subtype), and the model's peak at 20 N/m² lies 170 K above it, within one subtype. Boltzmann alone rises by a factor of 10.9 from 9000 K to 11 000 K, and $f$ falls from 0.76 to 0.07 across the same window.

### The partition function's cut (A19.3)

$U_0$ diverges as the levels are summed without limit: each term tends to $2n^2\exp(-\chi/kT)$. The model cuts the sum at $n = 10$ (HYDROGEN_LEVEL_CUT), which stands for the dissolution of the highest levels by the fields of the ions.

The check doubles the cut: at 9870 K the change in $U_0$ from $n = 10$ to $n = 20$ is $3.0 \times 10^{-4}$, and the calculator refuses any temperature where it exceeds $2 \times 10^{-3}$, above 11 200 K. The cut is a model's choice, since the full sum has no limit, and its effect is shown: below 11 200 K a cut at 20 in place of 10 moves $U_0$ by less than $2 \times 10^{-3}$, and moves the peak at 20 N/m² by less than 5 K (9870 K with either cut).

The continuum lowering that sets the physical cut is not computed here. Its size is that of the Inglis and Teller estimate, $\log_{10} n_e = 23.26 - 7.5\log_{10} n_{\max}$ with $n_e$ in cm⁻³: at $n_e = 1.5 \times 10^{14}$ cm⁻³, the electron density at the peak, the last discrete level is near $n = 16$.

### Saha, Fowler and Milne, and Payne

Saha (1920, 1921) wrote the ionisation of an atom in a stellar atmosphere as a chemical equilibrium, the reaction isochore with the electron as one of the reacting gases, and read the spectral sequence as a sequence of temperature: a line appears or vanishes as its atom's stage of ionisation is filled or emptied. He fixed the temperatures by the marginal appearance of the lines and took the atmosphere's pressure as an assumed value.

Fowler and Milne (1923) turned the argument round: the temperature at which a line is strongest depends on the electron pressure and not on the element's abundance, so the maxima of the lines fix the temperature scale and the pressures of the reversing layer, which came out far lower than Saha had taken. Payne (1925) measured the lines across the sequence, set the temperature scale from the maxima on Fowler and Milne's theory, and read the abundances from the marginal appearances. The ionisation equation is Saha's; the maximum method, and the pressures, are Fowler and Milne's; the survey and the abundances are Payne's. (Fowler and Milne 1923 is cited from its record; its text was not read.)

### Payne's abundances

Payne's relative abundances are the reciprocals of the fractional concentrations at which an element's lines first appear, the marginal appearance (p. 184). Her Table XXVIII prints the logarithm of the relative abundance, $a_r$: hydrogen 11, helium 8.3, silicon 4.8, calcium 4.8 (the H value from the page image, the others from the text).

Her comment on the two elements whose lines are the most persistent is on p. 188: "The enormous abundance derived for these elements in the stellar atmosphere is almost certainly not real." The scale is her own, and $a_r$ is not a mass fraction; the modern hydrogen mass fraction is $X_{\mathrm{init}} = 0.7077$ (Bahcall et al. 2001, Table 5), the value the Sun's polytrope uses.

## In the simulation

Both presets are calculator presets: one body at rest, stopped after one second, with the explainer's numbers read from the engine.

- [The Sun as a polytrope](preset:SUN_AS_A_POLYTROPE): the uniform ball, $n = 1.5$ and $n = 3$, central density, pressure and temperature, against the standard model.
- [Eddington's limit](preset:EDDINGTON_LIMIT): $L_{\mathrm{Edd}}$ for the Sun and for 100 solar masses, beside the Sun's luminosity.
- [The Balmer lines' peak](preset:BALMER_PEAK): the $n = 2$ share of hydrogen against the temperature, Boltzmann's share alone beside it, and the peak at 9870 K with Saha's neutral fraction.

## Re-openings (owner ruling note 125)

1. Saha's equation moved to Tier 14d (its first step). The module `engine/tier19_stars/saha.py` was at first a re-export shim:
   every name its callers import is read from `engine.tier14d_statistics.saha`, and no figure changes (BALMER_PEAK
   and the Tier 19 tests give the same values to the last digit, checked before and after).
2. The stellar functions (Boltzmann's n = 2 share, the Balmer share N_2 / N_total and its peak, and Payne's abundances)
   return to this module from the shim, which is replaced: the module imports the law from Tier 14d and keeps only what
   is a star's. The callers import each name from the module it lives in (note 125); no figure changes.

## Assumptions

- A19.1: the polytrope's index lies in $[0, 3]$ (`engine/tier19_stars/structure.py`); the radiation pressure at the centre is below $10^{-2}$ of the gas pressure.
- A19.2: the opacity is electron scattering alone, $\kappa = 0.02\,(1 + X)$ m²/kg, with $X$ in $[0, 1]$ (`engine/tier19_stars/eddington.py`).
- A19.3: the hydrogen partition function is cut at $n = 10$, and refused above a $2 \times 10^{-3}$ effect of doubling the cut (`engine/tier19_stars/saha.py`).

## Sources

- Lane, J. H. (1870), "On the theoretical temperature of the Sun ...", American Journal of Science, second series 50, 57. Not in Crossref; cited from the work; open text was not read.
- Emden, R. (1907), Gaskugeln: Anwendungen der mechanischen Wärmetheorie auf kosmologische und meteorologische Probleme, Teubner, Leipzig. Not in Crossref; open text was not read.
- Chandrasekhar, S. (1939), An Introduction to the Study of Stellar Structure, University of Chicago Press. Crossref returns a reissue record for this title, which is unconfirmed as the 1939 book; the book was not read.
- Eddington, A. S. (1926), The Internal Constitution of the Stars, Cambridge University Press. Confirmed in Crossref: doi:10.1017/cbo9780511600005 (Cambridge Library Collection reissue, 1988).
- Bahcall, J. N., Pinsonneault, M. H. and Basu, S. (2001), "Solar Models: Current Epoch and Time Dependences, Neutrinos, and Helioseismological Properties", The Astrophysical Journal 555, 990. Confirmed in Crossref: doi:10.1086/321493; [arXiv:astro-ph/0010346](https://arxiv.org/abs/astro-ph/0010346), Table 5, row "Standard", read for $T_c$, $\rho_c$, $P_c$, $Y_{\mathrm{init}}$, $Z_{\mathrm{init}}$, $Y_c$ and $Z_c$ (`simulation/datasets/sun.py`).
- Prsa, A. et al. (2016), "Nominal values for selected solar and planetary quantities", The Astronomical Journal 152, 41, for the IAU 2015 solar constants (`engine/tier19_stars/units.py`).
- Saha, M. N. (1920), "Ionization in the solar chromosphere", Philosophical Magazine 40, 472–488, doi:10.1080/14786441008636148. Confirmed in Crossref; the text was not read.
- Saha, M. N. (1921), "On a physical theory of stellar spectra", Proceedings of the Royal Society A 99, 135–153, doi:10.1098/rspa.1921.0029; read in the scan at <https://archive.org/details/philtrans09879780>, pp. 139–140 as printed.
- Payne, C. H. (1925), Stellar Atmospheres, Harvard Observatory Monographs 1; read in the scan at <https://archive.org/details/in.ernet.dli.2015.212833>: Table XXVIII at p. 184 (the page image), the quotations at pp. 86 and 188 (the text layer, whose page marks are OCR).
- Inglis, D. R. and Teller, E. (1939), "Ionic depression of series limits in one-electron spectra", The Astrophysical Journal 90, 439, doi:10.1086/144118, for the estimate of the last discrete level. Confirmed in Crossref; the text was not read.
- Fowler, R. H. and Milne, E. A. (1923), "The intensities of absorption lines in stellar spectra, and the temperatures and pressures in the reversing layers of stars", Monthly Notices of the Royal Astronomical Society 83, 403–424, doi:10.1093/mnras/83.7.403. Confirmed in Crossref; the text was not read.
- Castelli, F. and Kurucz, R. L. (2003), "New grids of ATLAS9 model atmospheres", IAU Symposium 210, A20, arXiv:astro-ph/0405087; the model ap00t9750g40k2odfnew.dat read from the grid at <https://wwwuser.oats.inaf.it/fiorella.castelli/grids/gridp00k2odfnew/> for $P_e$ against depth.
- Pecaut, M. J. and Mamajek, E. E. (2013), "Intrinsic colors, temperatures, and bolometric corrections of pre-main sequence stars", The Astrophysical Journal Supplement Series 208, 9, arXiv:1307.2657, Table 5; read in its updated form, version 2022.04.16, archived on 2026-10-17 as `simulation/datasets/files/EEM_dwarf_UBVIJHK_colors_Teff_2026-10-17.txt` (from <https://www.pas.rochester.edu/~emamajek/EEM_dwarf_UBVIJHK_colors_Teff.txt>); the record STELLAR_TYPES reads A0V 9700 K from it.
- Tiesinga, E. et al. (2021), "CODATA recommended values of the fundamental physical constants: 2018", Reviews of Modern Physics 93, 025010, for $\chi$ and the electron and proton masses (`engine/tier19_stars/saha.py`).
- The Sun's luminosity, $3.828 \times 10^{26}$ W, and the 100 solar-mass luminosity of $10^6 L_\odot$ are as stated in `engine/tier19_stars/units.py` and the preset explainer; the latter is illustrative and unsourced.

## 19.2 The main sequence's lifetime and mass scaling (slice 6)

The polytrope of 19.1 has no source of energy. Two things are added on the pp chain of Tier 14e.3 and on Eddington's standard model. The lifetime is $t = f \varepsilon M c^2 / L$, with $\varepsilon$ = `NET_MEV` / ($4 m_p c^2$) = $0.0071224$ from the pp chain's net energy (A14e.7) and the burnt fraction $f$ in $[0.07, 0.12]$, the burnt hydrogen's share of the star's mass (A19.4, a labelled estimate; Kippenhahn, Weigert and Weiss 2012, the main-sequence chapter, to read). For the Sun this gives 7.4 to 12.6 Gyr at the present luminosity.

The mass scaling is $a(\beta) = (4 - \beta)/(4 - 3\beta)$, derived in `engine/tier19_stars/main_sequence.py` from $L = (1 - \beta) L_{\mathrm{Edd}}$ and Eddington's quartic $(1 - \beta)/\beta^4 \propto \mu^4 M^2$ (A19.5). The exponent runs from 1 in the radiation limit to 3 in the gas limit; for the Sun $1 - \beta$ is $2.6e-5$ and $a = 2.9998$, so a solar-type star's luminosity goes as $M$ cubed in this model.

Not in this slice: the Kramers opacity's exponent (the radiative homology's radius dependence is not closed here); the comparison with the binaries of Torres, Andersen and Gimenez (2010), whose masses and luminosities are to read; the Sun's past luminosity in the lifetime.

Literature: Eddington, The Internal Constitution of the Stars (1926), the standard model; Kippenhahn, Weigert and Weiss, Stellar Structure and Evolution (2012), the main-sequence lifetime (to read); Torres, Andersen and Giménez, Astronomy and Astrophysics Review 18, 67 (2010), the mass–luminosity data (to read).

### 19.2, second sprint: the Kramers exponent and the solar-mass estimate

With Kramers's free-free opacity $\kappa = \kappa_0 \rho T^{-3.5}$, the radiative transport in homology gives $L = T^4 R/(\kappa \rho) = T^{7.5} R/(\kappa_0 \rho^2)$. The homology of an ideal gas in hydrostatic equilibrium has $T \propto \mu M/R$ and $\rho \propto M/R^3$, so $L \propto \mu^{7.5} M^{5.5} R^{-0.5}/\kappa_0$ at a fixed composition (`kramers_luminosity_scaling`). A mass–radius law $R \propto M^\nu$ (A19.6, $\nu = 0.8$ as a labelled estimate, to read) makes the exponent $5.5 - \nu/2 = 5.1$.

The two opacity laws give two exponents at a solar mass: electron scattering gives 3.0 (A19.5), Kramers gives 5.1 (`solar_mass_exponent_bracket`). A real star's radiative zone has a mixed opacity, and its exponent is labelled as lying in the bracket $[3.0, 5.1]$, a heuristic and no proof. No point inside the bracket is preferred: an average of the two laws' exponents is no model of a mixed opacity, so none is quoted. The bracket is no measurement, and the comparison with the binaries of Torres, Andersen and Giménez (2010) waits for their Table 1, which is to read.
