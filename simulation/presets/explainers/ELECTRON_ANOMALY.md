# The electron's g - 2: the QED series to order 3 beside Fan's 2023 measurement

### The question

The electron's anomaly a_e = (g - 2) / 2 is the difference of its magnetic moment from Dirac's value of 2. QED gives it as a series in alpha / pi. Do its first three terms, with the first omitted term as the error each truncation carries, agree with the measured value?

### The calculator's answer

Schwinger's first term is A_1 (alpha / pi) = alpha / 2 pi (Schwinger 1948). The second and third, A_2 = -0.328479 and A_3 = 1.181241 (Petermann 1958; Sommerfield 1957; Laporta and Remiddi 1996), are computed by the engine (anomaly.py). With alpha = 1 / 137.035999177 (CODATA 2022), x = alpha / pi = 0.00232282, and the series to order n is the sum of A_k x^k.

The three truncations are a_e to order 1 = 0.00116141, to order 2 = 0.00115964 and to order 3 = 0.00115965223. Each is given its own standard uncertainty from alpha's, 1.8 × 10⁻¹³ at order 1 and below.

### In the scene

The scene holds one body at rest, Electron, g - 2 from the series, and stops after one second. The series is the calculator's; the body's motion plays no part in it.

### Look

The measured value is Fan et al.'s 2023 figure, a_e = 0.00115965218059 with a standard uncertainty of 1.3 × 10⁻¹³.

Order 1 is 1.76 × 10⁻⁶ too large. Its first omitted term, A_2 x², is -1.77 × 10⁻⁶: the residual is minus that term, as the series requires.

Order 2 is 1.48 × 10⁻⁸ too small, and its omitted term, A_3 x³, is +1.48 × 10⁻⁸: again the residual is minus the term.

Order 3 is 5.07 × 10⁻¹¹ too large, and its omitted term, A_4 x⁴ = -5.57 × 10⁻¹¹, accounts for it with the sign carried. Against the first omitted term as model error, the order-3 series agrees with the measurement at 0.9 standard uncertainties.

The muon and tau loops (2.7 × 10⁻¹²), the hadronic terms (1.7 × 10⁻¹²) and the weak terms lie beyond order 3 in the same table; they account for what the omitted term does not.

### What it shows

The series is a truncated theory, and its error is known: the first term the series leaves out. At each order the residual is that term, so the theory and the measurement agree once the error is set beside them. The test reaches the fourth term: the third truncation's residual is the size of the fourth term.

### Build it yourself

    scene.set_step_size(decimal("1", SECOND))
    scene.add_object("Electron, g - 2 from the series", decimal("0", METRE), decimal("0", METRE_PER_SECOND),
                     decimal("0", METRE_PER_SECOND / SECOND))
    scene.stop_at_time(decimal("1", SECOND))
