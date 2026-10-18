# Kusch and Foley, 1948: the anomaly found by the atomic beam

### The question

In 1947 and 1948 Kusch and Foley measured the electron's g factor in an atomic beam, by the splitting of the atomic levels in a magnetic field. Did they find that the electron's magnetic moment differs from Dirac's value of 2 by the anomaly Schwinger had calculated?

### The calculator's answer

Schwinger's first term of the anomaly is alpha / 2 pi = 0.00116141 (A17b.1), with its standard uncertainty of 2.7 × 10⁻¹⁰ from alpha's. Its first omitted term, A_2 (alpha / pi)², is 1.77 × 10⁻⁶.

### In the scene

The scene holds one body at rest, Electron beam, Kusch and Foley, and stops after one second. The measurement and the term are records and closed forms; the body's motion plays no part in them.

### Look

Kusch and Foley's abstract, Phys. Rev. 74, 250 (1948), states g_S = 2 (1.00119 ± 0.00005), so the anomaly is 0.00119 ± 0.00005. This record is READ FROM THE ABSTRACT ONLY (on 2026-10-19, through the publisher's page); the paper's body was not read. Its uncertainty, ±0.00005, is the abstract's as printed, and the convention of the ± was not read. It is taken as a standard uncertainty, and that is stated in the record.

Against Schwinger's 0.00116141, the difference is 0.00002859, which is 0.6 standard uncertainties. The measurement agrees with the first term. Its own uncertainty, 0.00005, is some 30 times the first omitted term, so the 1948 measurement could not test the second term: so the 1948 result tests the first term alone.

### What it shows

The anomaly was the first quantum correction to a magnetic moment to be seen, and the value of order alpha / 2 pi was enough to fix the sign and the size of the effect. A measurement near 0.001 with a few per cent of uncertainty is a measurement of the first term alone; the series' later terms enter only where the uncertainty falls below the second term's size, which is 10⁻⁶ of the moment.

### Build it yourself

    scene.set_step_size(decimal("1", SECOND))
    scene.add_object("Electron beam, Kusch and Foley", decimal("0", METRE), decimal("0", METRE_PER_SECOND),
                     decimal("0", METRE_PER_SECOND / SECOND))
    scene.stop_at_time(decimal("1", SECOND))
