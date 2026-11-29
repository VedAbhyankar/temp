# Tier 11a in the sandbox: charge, static fields and the Lorentz force

Tier 10 has no charge. Two pith balls given 50 nC each hang apart, and two particles leaving one place with opposite velocities curve to opposite sides in a magnetic field, where every Lagrangian L = T − U(q) of Tier 10 bends them to the same side. Tier 11a gives a body a charge, a field a source, and a moving charge a force that turns it; and it steps a charge by Boris's rotation, whose orbit in a uniform magnetic field is known in closed form, so that its error is proven.

## Terms

The walkthroughs' fixed terms are defined in `docs/lab/walkthrough/tier0.md` and used here as there. Tier 11a adds these. *A charge* is a body's property in coulombs, set with `set_charge` at any moment; a charged body is stepped by Boris, apart from the World of Tier 5 (A11.12). *A source* is a fixed origin of E or B: a point charge, a shell, a wire, a loop, a magnet, or a uniform field. *The Lorentz force* is q (E + v × B) (A11.6). *The Charges page* is the Readings page offered in a scene of two or three axes that holds a body with a mass; *Charges and currents* in the Show menu draws the lines of E, the equipotentials and the lines of B over the view. *Boris's step* is the half kick of E, the turn of v about B, and the half kick again.

## Where the charges are shown

The Readings drawer's Charges page lists each charged body with its charge, its electric and magnetic forces, the magnetic part's power and its speed over c; above the table are the layers (lines of E, equipotentials, lines of B), the half-width of the box drawn and the lines drawn from each source, a field to set a body's charge, two switches (Coulomb's push between charges, the magnetism between moving charges), and a row to add a source of fields by kind, named, with its numbers typed in a row in SI units, and to remove one. A scene in space is drawn in the solid view; across a flat scene B is a number, shown as a dot where it points at the viewer and a cross where it points away, z being out of the page (A1.10). Every number below in code is read with `python tools/run_preset.py KEY`, or from the page at the moment named; a number outside code is worked by hand.

## The path

1. Coulomb's law: [Like charges push apart](preset:LIKE_AND_UNLIKE)
2. Lines that leave and end: [Lines that leave + and end on −](preset:DIPOLE_FIELD_LINES)
3. Nothing inside a shell: [No field inside a charged shell](preset:CAVENDISHS_SHELL), [A universe where the force falls as 1/r^2.02](preset:COULOMB_EXPONENT_BENT), [A universe where like charges attract](preset:LIKE_CHARGES_ATTRACT)
4. No trap for a charge: [No stable trap of charges](preset:EARNSHAWS_SADDLE)
5. A force that does no work: [A proton turned by one tesla](preset:CYCLOTRON_ORBIT), [Tier 10's trigger: opposite curves](preset:OPPOSITE_CURVES), [A twisted field](preset:MAGNETIC_FORCE_DOES_NO_WORK), [A magnetic force with a part along v](preset:MAGNETIC_FORCE_DOES_WORK)
6. Two fields at once: [E across B](preset:DRIFT_IN_CROSSED_FIELDS), [Thomson's balance](preset:THOMSONS_TUBE), [Millikan's drop](preset:MILLIKANS_DROP), [Neon's isotopes](preset:MASS_SPECTROMETER)
7. A current: [Ørsted's needle](preset:OERSTEDS_NEEDLE), [Biot and Savart's 1/d](preset:WIRE_FIELD_FALLS_AS_ONE_OVER_R), [Ampère's parallel currents](preset:PARALLEL_CURRENTS_ATTRACT)
8. A field that grows holds a charge: [A magnetic bottle](preset:MAGNETIC_BOTTLE), [A proton in a dipole's field](preset:AURORA), [A universe with a magnetic pole](preset:MONOPOLE_CONE)
9. Two moving charges: [Two moving charges and Newton's third law](preset:THIRD_LAW_FAILS)
10. A scene built by hand
11. The limit

## 1. Coulomb's law: [Like charges push apart](preset:LIKE_AND_UNLIKE)

Load Like charges push apart and open the Charges page. Two bodies of 1 kg and +1 μC stand 1 m apart in a flat scene. By hand F = k q²/r² = 8.98755 × 10⁹ × (10⁻⁶)²/1² = 8.98755 × 10⁻³ N.

At t = 0 s, the page's two rows read (8.98755 ± 4.1 × 10⁻¹²) mN along +x for the right body and the same along −x for the left: the pair is equal and opposite along the line (A11.3, A2.18). The energy reads 8.98755 mJ, all Coulomb.

At t = 10 s, the bodies are at ±0.864246 m and move at 6.1546 cm/s each. By hand the Coulomb energy at 1.728492 m is 8.98755 mJ/1.728492 = 5.1997 mJ and the kinetic 2 × ½ × 1 × 0.061546² = 3.7879 mJ: the sum is 8.98755 mJ, and the Laws table reads energy and momentum kept.

### Try

Reset. In the Charges page choose `Right, +1 μC`, type `-1e-6` and press Set charge: the force on each body is the same size, 8.98755 mN, now toward the other. A blank field takes the charge away, and the page's row goes.

## 2. Lines that leave and end: [Lines that leave + and end on −](preset:DIPOLE_FIELD_LINES)

Load it. Charges of +1 nC and −1 nC stand 0.2 m apart. The sandbox draws twelve lines of E from the + charge, each ending on the − charge or running off the box, and the equipotentials as grey curves that cross them at right angles. By hand E at the midpoint is 2 k q/(0.1 m)² = 2 × 8.98755 × 10⁹ × 10⁻⁹/0.01 = 1797.51 V/m along +x, where the potential is zero.

At t = 0 s, each body reads 2.24689 × 10⁻⁷ N toward the other, k q²/(0.2 m)². The system's energy reads −4.49378 × 10⁻⁸ J, −k q²/r. Switch the Show menu's *Charges and currents* off and on to see the layer go; untick *Equipotentials* and only the lines remain.

### Try

Drag the + body in the plane view: the lines follow it within half a second, since every field is that of its sources where they are now (A11.8).

## 3. Nothing inside a shell

Load [No field inside a charged shell](preset:CAVENDISHS_SHELL). A test charge of +1 nC sits at R/2 inside a shell of +1 μC and R = 0.1 m. Under 1/r² the field inside is zero by Gauss's law.

At t = 0 s, the force reads (0, 0) N, and the energy q k Q/R = 8.98755 × 10⁻⁵ J. The Evidence tab sets the bound |δ| < 1/50 of 1773, 1/21600 of 1877 and 2 × 10⁻⁹ of 1936 beside δ = 0: each allows it.

Load [A universe where the force falls as 1/r^2.02](preset:COULOMB_EXPONENT_BENT), the same shell with δ = 1/50, a bend of A11.3 (the Universe panel shows it, purple). The bent law is k q (r₀/r)^δ/r² with r₀ = 1 m (A11.18). By hand the field at R/2 is 3.956 × 10⁻³ k Q/R² times (r₀/R)^δ = 10^0.02 = 1.04713: 3.956 × 10⁻³ × 8.98755 × 10⁵ V/m × 1.04713 = 3722.9 V/m, a force of 3.72295 μN on 1 nC, toward the centre.

At t = 0 s, the page reads (−3.72295 μN, 0) N and the flag "Coulomb's exponent is 2 + 0.02". The Evidence tab marks Cavendish's bound allowed and both later bounds excluded.

Load [A universe where like charges attract](preset:LIKE_CHARGES_ATTRACT): the same pair as in 1 under a bent sign (A11.81). At t = 6 the bodies are 0.629278 m apart, moving inward at 7.2765 cm/s, the calculator's √(8.98755 × 10⁻³ × (1.589128 − 1)).

## 4. No trap for a charge: [No stable trap of charges](preset:EARNSHAWS_SADDLE)

Four fixed +1 μC charges stand at the corners of a square 0.2 m on a side, in space, and two probes of 1 nC start 1 mm from the centre: one along x, the other along z.

At t = 0 s, the first probe is pushed 6.35413 μN toward the centre, the second 12.7094 μN away from the plane: twice as hard, as Laplace's equation requires (the curvatures along x, y and z sum to zero).

At t = 0.6 s, the first has swung back to 0.0583 mm: by hand 1 mm × cos(2.5207 × 0.6) = 0.0584 mm. The second has left, to 4.304 mm: 1 mm × cosh(3.5650 × 0.6) = 4.304 mm. The charges panel's energy row reads kept.

## 5. A force that does no work

Load [A proton turned by one tesla](preset:CYCLOTRON_ORBIT). A proton at 10⁶ m/s crosses 1 T. By hand r = m v/(q B) = 1.67262 × 10⁻²⁷ × 10⁶/(1.602177 × 10⁻¹⁹ × 1) = 1.04397 cm, Ω = q B/m = 9.57883 × 10⁷ rad/s, the period 65.5945 ns. The page's v/c column reads 0.00334 and its flag is empty, under the Newtonian limit.

At t = 0 s, the magnetic force reads (0, −1.60218 × 10⁻¹³) N, q v B toward the centre of the circle at (0, −1.04397 cm); its power 0 W within its range.

At t = 6.56657e-8 s, the proton is near the origin again, at (70.69, −0.24) μm. Boris has turned its velocity by 629 × 2 atan(0.005) = 6.289947 rad, 6.7646 × 10⁻³ rad past a turn; the exact circle's 6.29 rad would be 6.8147 × 10⁻³ rad. Their difference, 5.0 × 10⁻⁵ rad, is the declared phase error of Boris's step (guide page *Turning a velocity without changing its size*).

Load [Tier 10's trigger: opposite curves](preset:OPPOSITE_CURVES): two protons leave the origin at ±10⁶ m/s. t = 0: the magnetic forces read (0, −1.60218 × 10⁻¹³) N and (0, +1.60218 × 10⁻¹³) N. *t = 3.28851e-8:* the protons are at (∓87.5 μm, ∓2.08793 cm), mirror images, each on a circle of 1.04397 cm. No L = T − U(q) does this; L = ½ m v² + q v · A does, and Tier 10's Euler–Lagrange machinery returns the same paths.

Load [A twisted field turns a proton and keeps its speed](preset:MAGNETIC_FORCE_DOES_NO_WORK) in the solid view: a wire of 2000 A along z and a uniform 10 mT along x, a proton at (0.1, 0, 0) with (0, 2 × 10⁴, 3 × 10⁴) m/s. By hand B = (0.01, 0.004, 0) T at the start (the wire's μ₀ I/(2π d) = 4 mT along y), v × B = (−120, 300, −200) m T/s and the force q v × B = (−1.92261, 4.80653, −3.20435) × 10⁻¹⁷ N; the power is 2 × 10⁴ × 300 − 3 × 10⁴ × 200 = 0, and the speed is √(2² + 3²) × 10⁴ = 36055.5128 m/s. t = 0: the page reads those three components, and the power 0 ± 5 × 10⁻²⁸ W. *t = 5e-5:* the proton is at (0.28036, 0.10655, −0.03892) m, moving at (−1041, 20032, −29961) m/s: it has turned through every direction, the Laws table reads energy kept, and the speed reads 36055.5 ± 600 m/s, its range grown to 1.7%, the nominal value unchanged to 10⁻¹⁵.

Load [A magnetic force with a part along v](preset:MAGNETIC_FORCE_DOES_WORK): 1% of the force along v, a bend of A11.6. The Laws table reads energy not promised. At t = 1.31331e-7 the speed is 1.13404 × 10⁶ m/s: by hand e^(0.01 Ω t) = e^0.125799 = 1.13405.

## 6. Two fields at once

[E across B](preset:DRIFT_IN_CROSSED_FIELDS): E = 1000 V/m across B = 0.01 T. By hand the drift is E/B = 10⁵ m/s and the cycloid's height 2 m E/(|q| B²) = 2 × 9.10938 × 10⁻³¹ × 1000/(1.602177 × 10⁻¹⁹ × 10⁻⁴) = 0.1137 mm. At t = 1.07174e-8 the electron has drifted 1.07194 mm, by hand 10⁵ × 10.7174 ns = 1.07174 mm, the 0.2 μm over being Boris's phase lag over three turns.

[Thomson's balance](preset:THOMSONS_TUBE): E = 10⁴ V/m, B = 1 mT, v = E/B = 10⁷ m/s. At t = 0 the two forces read 1.60218 × 10⁻¹⁵ N each way; at 5 ns the electron is at (5 cm, 0 ± 5 × 10⁻¹⁸ m). The page flags β = 0.0334, past the Newtonian limit, with the bound 1 − 1/γ = 5.56 × 10⁻⁴ printed.

[Millikan's drop](preset:MILLIKANS_DROP): by hand E = m g/(3 e) = 3.7699 × 10⁻¹⁵ × 9.82022/(3 × 1.602177 × 10⁻¹⁹) = 7.70226 × 10⁴ V/m holds it; the force reads 3.70213 × 10⁻¹⁴ N and the drop stays at the origin. The Evidence tab sets the SI's exact e beside Millikan's (1.592435 ± 0.003002) × 10⁻¹⁹ C: 3.245σ, in tension.

[Neon's isotopes](preset:MASS_SPECTROMETER): by hand r = m v/(q B) = 22 × 1.66054 × 10⁻²⁷ × 10⁵/(1.602177 × 10⁻¹⁹ × 0.1) = 22.80 cm for ²²Ne and 20.73 cm for ²⁰Ne. At t = 7.17223e-6 ²²Ne is at (45.6031 cm, −0.09 cm), a diameter from the start.

## 7. A current

Load [Ørsted's needle](preset:OERSTEDS_NEEDLE) in the solid view. A wire of 1.619 A runs along y, 0.01905 m above the first of three marked needle places, in a horizontal field of 17 μT. By hand B_w = μ₀ I/(2π d) = 2 × 10⁻⁷ × 1.619/0.01905 = 1.69974 × 10⁻⁵ T, tan δ = B_w/B_h = 0.99985, δ = 44.996°. The page's layer draws the lines of B as circles round the wire, bent by the Earth's field.

At t = 0 s, the sandbox reads B at the three needles: (−1.69974 × 10⁻⁵, 1.7 × 10⁻⁵, 0) T, (−8.49869 × 10⁻⁶, …) T and (−4.24934 × 10⁻⁶, …) T; by hand tan δ = 1, 1/2 and 1/4 for d, 2d, 4d, δ = 45°, 26.56°, 14.03°. Ørsted reports about 45° within three quarters of an inch, with no uncertainty printed, so there is no verdict beside it.

Load [Biot and Savart's 1/d](preset:WIRE_FIELD_FALLS_AS_ONE_OVER_R): seven probes from 1 cm to 0.64 m from a 200 m wire of 10 A. By hand B d = μ₀ I/(2π) = 2.00000 × 10⁻⁶ T m. t = 0: B d at 0.01 m reads 1.99999999 × 10⁻⁶ and at 0.64 m 1.99995904 × 10⁻⁶ T m: constant to 2.0 × 10⁻⁵, the wire's finite length (d/100 m)²/2.

Load [Ampère's parallel currents](preset:PARALLEL_CURRENTS_ATTRACT): a proton at 0.1 m from a 1000 A wire, moving at 1000 m/s with the current. By hand B = 2 × 10⁻⁷ × 1000/0.1 = 2 mT, q v B = 1.602177 × 10⁻¹⁹ × 1000 × 2 × 10⁻³ = 3.20435 × 10⁻¹⁹ N. t = 0: both protons' magnetic forces read (−3.20435 × 10⁻¹⁹, 0, 0) N: the one at +0.1 m pulled toward the wire, the one at −0.1 m, moving against the current, pushed away.

## 8. A field that grows holds a charge

Load [A magnetic bottle](preset:MAGNETIC_BOTTLE) in the solid view. Two coils of 0.5 m and 150 kA stand 2 × 0.8577 m apart. By hand B₀ = μ₀ I a² (a² + d²)^(−3/2) = 1.25664 × 10⁻⁶ × 1.5 × 10⁵ × 0.25 × (0.25 + 0.73566)^(−1.5) = 0.0481568 T, the field in a coil's plane 0.192626 T and the axis's greatest, 3 mm inside that plane, 0.192636 T, a mirror ratio of 4.00018 and a loss cone of 29.9993°. The run is 1900 steps, about a minute.

At t = 0 s, both protons read 10⁵ m/s; μ = m v⊥²/(2B) reads 8.68745 × 10⁻¹⁷ J/T for the one at 45° and 3.10229 × 10⁻¹⁷ J/T for the one at 25°. t = 1e-5. The trapped proton has turned, at z = 0.44923 m with v∥ = −3994 m/s; by hand it turns where B = B₀/sin² 45° = 2 B₀, z = 0.44992 m. Its μ is within 2.3 × 10⁻⁴ of its start. *t = 1.9e-5.* It is back at z = 0.0254 m moving the other way; the proton at 25° is at z = 1.369 m, out through the neck.

Load [A proton in a dipole's field](preset:AURORA) in the solid view. A dipole of 2.2 × 10⁵ A m² along z; by hand B₀ = 10⁻⁷ × 2.2 × 10⁵/1³ = 0.022 T on the equator at 1 m, pointing along −z. A proton of 5 × 10⁴ m/s at 40° gyrates on a circle of m v⊥/(q B₀) = 1.67262 × 10⁻²⁷ × 32139.4/(1.602177 × 10⁻¹⁹ × 0.022) = 1.5251 cm, in 2π/Ω = 2.9816 μs. It turns where B = B₀/sin² 40° = 2.4203 B₀: by hand B/B₀ = √(1 + 3 sin² λ)/cos⁶ λ gives λ = 26.249°, z = cos² λ sin λ = 0.35576 m. *t = 1.8e-5:* the proton is at (0.68077, 0.02565, 0.3613) m with v∥ = −3982 m/s, at the northern mirror; its z reaches 0.3760 m, 0.0202 m above the calculator's: 0.0115 m is the guiding centre's higher mirror, and 8.3 mm the circle's own reach above its centre. t = 5.67e-5: at the southern mirror, (0.67782, 0.05306, −0.36333) m. z crosses the equator moving south at 37.845 μs, the half bounce, 2.72% above the calculator's 36.842 μs: the proton starts at the outermost point of its circle, moving with the curvature drift of 2088.5 m/s, so its guiding centre's pitch angle is 36.94°, and that gives 37.746 μs. t = 7.7e-5: z has crossed north at 75.664 μs, the bounce, against 73.683 μs for 40°; the gyration-averaged longitude has risen 3.1° each half bounce. Run 77 μs, 2567 steps, about half a minute.

Load [A universe with a magnetic pole](preset:MONOPOLE_CONE): by hand B = (μ₀/4π) g/r² = 10⁻⁷ × 1000/(0.01 m)² = 1 T at 1 cm. At t = 1.04397e-7 the proton is 1.4456 cm from the pole, the cone's √(1 + 1.04397²) cm, its speed 10⁵ ± 1.6 m/s. The lines of B drawn in blue leave the pole, and no vector potential exists.

## 9. Two moving charges: [Two moving charges and Newton's third law](preset:THIRD_LAW_FAILS)

Load it. q₁ = 1 μC moves along +x toward q₂ = 1 μC, which moves along +y, both at 10⁶ m/s and 10⁶ kg, so that no force shown changes their motion. By hand B at q₁ from q₂ is 10⁻⁷ × 10⁻⁶ × 10⁶/1² = 10⁻⁷ T along +z, and q₁ feels q v B = 10⁻⁷ N along −y; q₁'s velocity is along the line to q₂, so q₂ feels nothing.

At t = 0 s, the page's rows: electric forces ∓8.98755 mN along x, an equal and opposite pair; magnetic force (0, −1 × 10⁻⁷ ± 4.5 × 10⁻¹⁷, 0) N on q₁ and (0, 0, 0) N on q₂. The Laws table reads energy kept and momentum, angular momentum *not promised*, naming the magnetic forces between moving charges (A11.13, A2.18).

At t = 1e-7 s, the magnetic forces read (0, −1.21205 × 10⁻⁷, 0) N and (1.34673 × 10⁻⁸, 0, 0) N: neither equal, nor opposite, nor along the line between the bodies. Tier 11c finds the missing momentum in the field.

### Try

Switch off *Moving charges act on one another by B* in the page: the forces are Coulomb's pair alone, and the Laws table promises momentum again.

## 10. A scene built by hand

File > New scene > `A plane, 2 axes`. In the Objects panel add a body: name `Proton`, mass 1.67262e-27, position (0, 0), velocity (1e6, 0); type a step of 1.04397e-10 s in the time bar. The Charges page is offered, with no row. In its Body field choose `Proton`, type `1.602176634e-19` and press Set charge: the row `Proton` appears, and its v/c reads 0.00334. Choose the kind `uniform B`: the numbers field names what it takes, `Bz`. Type `1` and press Add source: the scene holds the field of 1 T, the page's Sources line names it, and the view draws a grid of dots, B toward the viewer. Choose `shell` and type `1 2`: the status line refuses, `a shell takes 4 numbers, x y radius q; 2 were typed`, and nothing changes. Run to 65.6657 ns, 629 steps: the proton is back near the origin, as in section 5. Choose `uniform B 1` in the remove field and press Remove source: the dots go, and the proton runs straight on.

## 11. The limit

Two tests record where Tier 11a stops, each a strict expected failure. `tests/test_tier11a_triggers.py::test_a_magnet_pushed_into_a_copper_ring_drives_a_current`: a 1 A m² magnet moving at 1 m/s toward a copper ring of 5 cm links 1.12397 μWb, and a loop's current here is the one set by hand, where a changing flux would drive it: Tier 11b. `test_a_charged_gas_in_a_box_has_a_temperature_and_a_pressure`: charged discs have kinetic and Coulomb energy, and nothing here turns either into a temperature or a push on a wall: Tier 12.

Next: Tier 11b, induction.
