# The Balmer lines' peak, and Saha's ionisation of hydrogen

### The question

Across the spectral sequence, the hydrogen lines of the Balmer series are strongest in the stars of class A. Payne (1925, p. 86) states it in her survey of the stellar spectra: "The intensity of the hydrogen lines is at a maximum in the neighborhood of Class A0." Menzel had placed the maximum at A3, and Payne was "inclined to believe that no significant maximum can in fact be derived for the Balmer lines; beyond A5, however, their intensity falls off rapidly."

The population of the second level is what the line strength measures. Boltzmann's law (Tier 12) gives the share of the neutral atoms in n = 2 as a rising function of the temperature: the hotter the gas, the more atoms are lifted to the second level. Boltzmann's excitation alone therefore has no peak. Something must take the neutral hydrogen away above the peak, and Saha (1920, 1921) identified it: the ionisation of the atoms, which rises steeply with the temperature. The question the calculator asks is whether that single change, added to Boltzmann's share, puts the peak where the stars put it.

### The calculator's answer

The calculator scans the temperature from 4000 K to 11 000 K in steps of 10 K, at an electron pressure of P_e = 20 N/m². That pressure is illustrative. A model atmosphere sets its range: the ATLAS9 model of Castelli and Kurucz (2003) for T_eff = 9750 K and log g = 4.0 has P_e from 8 N/m² at a Rosseland optical depth of 0.1 to 51 N/m² at depth 1, and about 38 N/m² at depth 2/3. The share N₂/N_total is the product of two factors: Boltzmann's share of the neutral atoms in n = 2, and Saha's neutral fraction f.

The peak is at 9870 K, where N₂/N_total = 8.74 × 10⁻⁶ of all hydrogen atoms. At that temperature the neutral fraction is f = 0.35, and Boltzmann's share of the neutral atoms in n = 2 is 2.48 × 10⁻⁵.

Boltzmann's share alone rises from 7.78 × 10⁻⁶ at 9000 K to 8.50 × 10⁻⁵ at 11 000 K, a factor of 10.9, with no peak in between. Saha's neutral fraction falls from 0.76 at 9000 K to 0.07 at 11 000 K. Their product at 9000 K is 5.93 × 10⁻⁶, and at 11 000 K it is 6.32 × 10⁻⁶: both ends lie below the peak.

The peak moves with the electron pressure, as Saha's equation says it must: 8790 K at 2 N/m², 9190 K at 5 N/m², 9520 K at 10 N/m², 9870 K at 20 N/m², and 10370 K at 50 N/m². At 200 N/m² it lies near 11 230 K, above the range A19.3 admits, and the calculator refuses it. Across the model atmosphere's 8 to 51 N/m² the peak runs from 9410 K to 10 390 K. The class A0 dwarf has T_eff = 9700 K (Pecaut and Mamajek 2013, Table 5), with about ±350 K for one subtype: the peak at 20 N/m² lies 170 K above it.

### The equations

Saha's equation for the reaction H ⇌ p + e, in equilibrium at the temperature T with the electron density n_e, is

    n_p n_e / n_H = S(T) = (2 g_p / U_0) (2 π m_e k T / h²)^(3/2) exp(−χ / kT),

with g_p = 1 the proton's weight, U_0 the partition function of the neutral atom, and χ = 13.598 eV the ionisation energy. The factor 2 is the electron's spin. Saha's own version is the reaction isochore of the 1921 paper (pp. 139 and 140): "The equation of the reaction-isochore for calculating the equilibrium is" followed by the equation for x, the fraction ionised, and the total pressure P; Lindemann's calculation, which the 1921 paper cites, takes the ionisation potential of hydrogen as 13.6 volts from Bohr's theory. Saha states that "Calculations for the ionisation of ... H, He, will be found in the papers A and B": his Phil. Mag. paper of October 1920 and his "Elements in the Sun" of December 1920.

With the electron density fixed by the electron pressure, n_e = P_e / (kT), the neutral fraction is f = 1 / (1 + S / n_e). At the peak S = 2.70 × 10²⁰ m⁻³ and n_e = 1.47 × 10²⁰ m⁻³, so S/n_e = 1.84 and f = 0.35.

Boltzmann's share of the neutral atoms in n = 2 is g_2 exp(−E_2 / kT) / U_0, with g_2 = 8 and E_2 = χ (1 − 1/4) = 10.199 eV. The partition function is U_0 = Σ 2 n² exp(−E_n / kT) over the levels, and it is cut at n = 10 (A19.3). The sum over all n has no finite limit with no lowering of the continuum; the cut stands in for the dissolution of the highest levels by the ions' fields. At the peak the cut's effect, the change in U_0 from doubling the cut to 20, is 3.02 × 10⁻⁴, and the calculator refuses any temperature where it exceeds 2 × 10⁻³, which is above 11 200 K.

### In the scene

The scene holds one body, the hydrogen atom at the atmosphere's peak, at rest, with no acceleration, so that the sandbox has something to show. The share is a closed form, and its motion plays no part in it, so the scene stops after one second. The code that builds it:

```python
scene.set_step_size(decimal("1", SECOND))
scene.add_object("Hydrogen's n = 2 share, at the atmosphere's peak", decimal("0", METRE), decimal("0", METRE_PER_SECOND),
                 decimal("0", METRE_PER_SECOND / SECOND))
scene.stop_at_time(decimal("1", SECOND))
```

### What it shows

Two factors, one rising and one falling, and their product has a peak. Boltzmann's share is the rising factor: its ratio across the 2000 K window is 10.9. Saha's neutral fraction is the falling factor: it drops by a factor of about ten over the same window, from 0.76 to 0.07. Neither factor peaks alone, and the product does.

Payne's table of abundances used the same kind of argument. Her relative abundance of an element came from the reciprocal of its fractional concentration at the marginal appearance of its lines. Her Table XXVIII (p. 184) gives the logarithm of the relative abundance, a_r, as printed: hydrogen 11, helium 8.3, silicon 4.8. Her comment on the hydrogen value is printed on p. 188: "The enormous abundance derived for these elements in the stellar atmosphere is almost certainly not real." The calculator's two factors are the two that set a hydrogen line's strength besides the abundance: the population of the level and the ionisation of the atom.

### Try

- Change the electron pressure in the calculator. The peak moves up by about 350 K for each doubling near 20 N/m², and by about 330 K between 5 and 10 N/m².
- Set the scan above 11 200 K. The calculator refuses the temperature, and says why: the cut at n = 10 is no longer a negligible truncation (A19.3).
- Set the electron pressure to 50 N/m² and read the peak: 10370 K, with the share 1.58 × 10⁻⁵ of all hydrogen atoms.

### Build it yourself

    from engine.tier14d_statistics.saha import neutral_fraction
    from engine.tier19_stars.saha import balmer_n2_fraction, balmer_peak, boltzmann_n2_share
    t, share = balmer_peak(20.0, 4000.0, 11000.0, 10.0)   # the peak: 9870 K, 8.74e-06
    f = neutral_fraction(t, 20.0)                          # Saha's neutral fraction: 0.35
    boltzmann_n2_share(t) * f == balmer_n2_fraction(t, 20.0)

### Sources

- Saha, M. N. (1920), "Ionization in the solar chromosphere", Philosophical Magazine 40, 472–488, doi:10.1080/14786441008636148. Crossref confirmed; the text was not read.
- Saha, M. N. (1921), "On a physical theory of stellar spectra", Proceedings of the Royal Society A 99, 135–153, doi:10.1098/rspa.1921.0029. Read in the scan at archive.org/details/philtrans09879780, pp. 139–140 as printed (the equation's image was not transcribed; the form above is the modern one).
- Payne, C. H. (1925), Stellar Atmospheres: A Contribution to the Observational Study of High Temperature in the Reversing Layers of Stars, Harvard Observatory Monographs 1. Read in the scan at archive.org/details/in.ernet.dli.2015.212833: Table XXVIII at p. 184 (read from the page image), the quotations at pp. 86 and 188 (read from the text layer, whose page marks are OCR).
- Menzel's A3 maximum is as Payne reports it; Menzel's own paper was not read.
- CODATA 2018 (Tiesinga et al. 2021, Reviews of Modern Physics 93, 025010) for the constants.
- The electron pressure of 20 N/m² is illustrative; its range is from the ATLAS9 model ap00t9750g40k2odfnew.dat of Castelli, F. and Kurucz, R. L. (2003), "New grids of ATLAS9 model atmospheres", IAU Symposium 210, A20, arXiv:astro-ph/0405087, read from the grid file.
- Pecaut, M. J. and Mamajek, E. E. (2013), The Astrophysical Journal Supplement Series 208, 9, arXiv:1307.2657, Table 5, read in its 2022.04.16 update: A0V 9700 K.
