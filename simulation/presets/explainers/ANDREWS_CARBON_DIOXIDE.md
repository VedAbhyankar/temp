**The question.** Thomas Andrews compressed carbonic acid in glass tubes at fixed temperatures in the 1860s and found that above 30.92 °C it would not liquefy at any pressure (1869). Van der Waals's equation, four years later, explained that temperature. How well does it describe carbon dioxide once fitted to its critical point?

**The calculator's answer.** Fit a and b to Span and Wagner's critical temperature and pressure, T_c = 304.1282 K and P_c = 7.3773 MPa: for a mole, b = R T_c/(8 P_c) = 4.285 × 10⁻⁵ m³ and a = 27 R² T_c²/(64 P_c) = 0.366 Pa m⁶. Everything else is predicted.

The critical volume is V_c = 3b, so the critical density is ρ_c = M/(3b) = 8 P_c M/(3 R T_c) with M = 44.0095 g: **342.4 kg/m³**. Equivalently, every van der Waals fluid has Z_c = P_c V_c/(R T_c) = 3/8. Measured, ρ_c = 467.6 ± 0.6 kg/m³, and Z_c = 0.2746. Dieterici's equation of 1899, P = (R T/(V − b)) e^(−a/(R T V)), has Z_c = 2/e² = 0.2707, and gives 474.4 kg/m³.

At 0 °C, t = 273.15/304.1282 = 0.89814, and Maxwell's construction gives p = 0.64131, a vapour pressure of **4.731 MPa**. Span and Wagner's equation gives 3.4851 MPa.

**In the scene.** Carbon dioxide at 0 °C, its volume taken from 4 to 0.5 critical volumes in 100 s, read every 0.5 s in kelvin and pascal.

**Look.**

*t = 25.* v = 3.125, P = 4.063 MPa: a gas.

*t = 50.* v = 2.25: condensing, the liquid share 0.070, at P = 4.7311 MPa.

*t = 100.* All liquid at v = 0.5, P = 17.49 MPa.

*The evidence.* Van der Waals's critical density, 342.4 kg/m³, lies **208.7 σ** from Span and Wagner's 467.6 ± 0.6: it disagrees. Dieterici's 474.4 lies 11.3 σ away: closer, and still disagrees. The vapour pressures, printed without uncertainties, give no verdict; van der Waals's 4.731, 5.508 and 6.358 MPa at 0, 10 and 20 °C stand beside the measured 3.485, 4.502 and 5.729 MPa, 36, 22 and 11 percent high.

**What it shows.** Van der Waals's equation gets the shape right: a critical point, a loop, coexisting liquid and vapour, and one equation for all fluids in reduced units, the law of corresponding states. It gets the numbers wrong. Its mean field ignores the correlations between neighbouring molecules, which near the critical point reach across the whole fluid; the real Z_c of simple fluids lies near 0.27 to 0.30, and the real coexistence curve is flatter at its top, (ρ_l − ρ_g) growing as (T_c − T)^β with β near 0.33, against van der Waals's 1/2. The same mean field gives the Ising model's 1/2, beside the measured 1/8 of magnets in a plane. Andrews's 30.92 °C lies 0.06 K below Span and Wagner's 304.1282 K.

**Try.** Raise the temperature to 30 °C, t = 0.99678: the line rises to within 2 percent of P_c, and the liquid and vapour volumes close in on V_c.

**Build it yourself.**

```python
scene.set_step_size(decimal("0.5", SECOND))
scene.add_van_der_waals("Carbon dioxide at 0 C", 273.15 / 304.1282, 4.0,
                        [(100.0, 273.15 / 304.1282, 0.5)], critical=(304.1282, 7.3773e6))
scene.stop_at_time(decimal("100", SECOND))
```

**Sources.** T. Andrews, *Philosophical Transactions of the Royal Society* 159, 575 (1869). R. Span and W. Wagner, *Journal of Physical and Chemical Reference Data* 25, 1509 (1996), section 3.1. C. Dieterici, *Annalen der Physik* 69, 685 (1899). MIT 8.333 Statistical Mechanics I (Kardar), Lec. 4.
