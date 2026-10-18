# Balmer's formula, 1885: one constant fits the lines to a tenth of a nanometre

### The question

In 1885 Balmer found that the visible hydrogen lines fit one formula, lambda = b n² / (n² - 4), with a single constant b. How well does that formula with his constant predict H-alpha, against the measured line in air?

### The calculator's answer

With b = 364.56 nm, Balmer's formula gives 656.208 nm for n = 3, 486.080 nm for n = 4 and 434.000 nm for n = 5.

The constant is printed in Angstrom as 3645.6, with its last place at 0.1 Angstrom. That figure is UNVERIFIED: the paper's text was not read for this record, and the value is the one the secondary literature quotes. Read as a maximum of half its last place, it carries a standard uncertainty of 2.9 × 10⁻¹² m, and H-alpha's uncertainty from it is 5.2 × 10⁻¹² m.

### In the scene

The scene holds one body at rest, Hydrogen, Balmer's constant, and stops after one second. The formula is the calculator's, and the lines are not drawn.

### Look

Against NIST's observed air wavelengths, Balmer's H-alpha is 0.071 nm short: 656.208 nm against 656.279 ± 0.003 nm. The H-beta and H-gamma lines fall short by 0.055 nm and 0.047 nm. The separation of H-alpha is 23.7 standard uncertainties of NIST's line, the engine's verdict, and still 11.8 when the constant's own 5.2 pm is added in quadrature. At modern precision the formula with his constant disagrees with the measured lines.

The formula's own form is exact. A Rydberg constant gives lambda = (4 / R) n² / (n² - 4), so Balmer's b is 4 / R: 364.506 nm with the infinite-nucleus Rydberg constant, 364.705 nm with the electron's reduced mass in vacuum, and 364.605 nm in air. Balmer's 364.56 nm lies within 0.02 per cent of the Rydberg value in air, so the disagreement lies in the constant's last digits, and the form stands.

### What it shows

One constant fitted a series of four lines, and the fit was good to a tenth of a nanometre: a precision the spectroscopes of 1885 could read, though his own reading precision is not read here. The series is a law of the lines before it is a law of the atom. Bohr's theory of 1913 gave the constant its meaning, and the Schrodinger run of the preset BALMER_LINES reproduces the three lines to within 0.01 nm. The formula is the same in both; the constant changes from a fit to a physical quantity.

### Build it yourself

    scene.set_step_size(decimal("1", SECOND))
    scene.add_object("Hydrogen, Balmer's constant", decimal("0", METRE), decimal("0", METRE_PER_SECOND),
                     decimal("0", METRE_PER_SECOND / SECOND))
    scene.stop_at_time(decimal("1", SECOND))
