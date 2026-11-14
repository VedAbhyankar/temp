# Balmer's formula, 1885: one constant fits the lines once the 1868 scale is allowed for

### The question

In 1885 Balmer found that the visible hydrogen lines fit one formula, lambda = b n² / (n² - 4), with a single constant b. Does his constant, with the systematic error of the wavelengths it was fitted to, predict H-alpha as the measured line in air?

### The calculator's answer

With b = 364.56 nm, the constant printed as 3645.6 in units of 10⁻⁷ mm (Balmer 1885), the formula gives 656.208 nm for n = 3, 486.080 nm for n = 4 and 434.000 nm for n = 5. The constant was read in a transcription of Balmer's own text, Carmen Giunta's translation, which quotes "h = 3645.6 (mm / 10⁷)"; the original Annalen scan was not read. Against that transcription it is VERIFIED.

The constant carries three uncertainties. Its printed last place, 0.1 Angstrom, gives 0.005 nm as a maximum. Balmer's own statement that his formula deviates from Angstrom's lines "not more than 1/40000 of a wavelength" gives 1.44 × 10⁻⁵ as a relative standard uncertainty. And Angstrom's 1868 scale carries a systematic of 1.30 × 10⁻⁴: the ratio 999.94 / 999.81 of the lengths the sources give for the Uppsala metre standard. The sources disagree on which length is true, so the systematic is taken as a standard uncertainty centred at zero. Together they give a relative uncertainty of 1.31 × 10⁻⁴, so H-alpha's prediction is 656.208 ± 0.086 nm.

### In the scene

The scene holds one body at rest, Hydrogen, Balmer's constant, and stops after one second. The formula is the calculator's, and the lines are not drawn.

### Look

Against NIST's observed air wavelength, 656.279 ± 0.003 nm, the nominal separation of Balmer's H-alpha is 23.7 standard uncertainties of NIST's line alone. That number is not the verdict. With the prediction's own 0.086 nm, the combined separation is 0.07 nm over 0.086 nm: 0.83 standard uncertainties. It agrees.

The sign of the scale systematic is read from Balmer's table, since the sources disagree on which metre length is true and so give no sign. He gives Angstrom's H-alpha as 6562.10 in units of 10⁻⁷ mm, that is 656.210 nm; NIST's air line is 1.05 × 10⁻⁴ above it. Angstrom's scale read low, which is the sign the systematic needs to move Balmer's constant towards the modern value.

### Air or vacuum

Balmer does not state the medium of Angstrom's wavelengths in the transcription. The engine's Edlen index converts the Rydberg constant to air: b in air is 364.605 nm, and b in vacuum is 364.705 nm. The printed 364.56 nm lies 1.22 × 10⁻⁴ below the air value and 3.98 × 10⁻⁴ below the vacuum value. The air-vacuum difference at this line is 2.76 × 10⁻⁴, about twice the scale's magnitude, so the medium cannot be settled by the data alone. The air assumption fits within the scale's magnitude; the vacuum one does not.

In air, the Rydberg constant alone predicts H-alpha at 656.288 nm. The Schrödinger run of BALMER_LINES leaves out the fine structure, and its bound of 0.5 cm⁻¹ is 0.021 nm on this line, so the prediction is 656.288 ± 0.021 nm. Against NIST that separation is 0.43 standard uncertainties.

### What it shows

Balmer's formula and his constant predict the H-alpha line once the systematic error of the wavelengths they were fitted to is included. The 23.7 standard uncertainties of NIST's line alone came from the scale's error, which lies in the constant's inputs. The formula's form is exact, since a Rydberg constant gives lambda = (4 / R) n² / (n² - 4), with b = 4 / R: 364.605 nm in air, and the printed constant is that value within the scale's magnitude.

The transcription does not settle the table's medium, and the sign of Angstrom's systematic comes from the table, since the sources disagree on it. Both are open points of the record; the formula stands.

### Build it yourself

    scene.set_step_size(decimal("1", SECOND))
    scene.add_object("Hydrogen, Balmer's constant", decimal("0", METRE), decimal("0", METRE_PER_SECOND),
                     decimal("0", METRE_PER_SECOND / SECOND))
    scene.stop_at_time(decimal("1", SECOND))
