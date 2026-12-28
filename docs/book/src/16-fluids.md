# Fluids

Bore a hole in the side of a tall vessel full of water and the water leaves it as a jet that curves down to the floor. Bore a second hole lower down and its jet leaves faster and carries farther. Evangelista Torricelli{{index:Torricelli, Evangelista}} gave the rule in 1644, in a paragraph on the motion of water within his book on the motion of heavy bodies, *De motu gravium*, printed in his *Opera geometrica*: the water at the hole moves as fast as a drop of it would move had it fallen freely from the level of the surface down to the hole.[@torricelli1644opera; @gliozzi1976torricelli] He reached it by watching a jet turned upward. It rose almost, though never quite, to the level of the water in the vessel, and he supposed that without the resistance of the air it would reach that level exactly. A drop thrown up with the speed it gains in falling a height rises that same height ({{ref:ch:5}}), so the jet leaves the hole with the speed of a fall from the surface.

::: forms Torricelli, De motu gravium (1644), Book II, the supposition on the motion of water
"Aquas violenter erumpentes in ipso eruptionis puncto eundem impetum habere, quem haberet grave aliquod, sive ipsius aquae gutta una, si ex suprema eiusdem aquae superficie usque ad orificium eruptionis naturaliter cecidisset": that water bursting out with force has, at the very point of its bursting out, the same impetus that a heavy body, or one drop of the same water, would have if it had fallen naturally from the top surface of that water down to the opening.[@torricelli1644opera, 191]
::: modern
v = √(2 g h),

with h the depth of the hole below the surface and g the acceleration of free fall: the speed gained in a fall from rest through h, equation {{num:eq:12/speed-height}}. A jet that leaves the side horizontally at v from a hole at the height y above the floor falls along the parabola of {{ref:ch:6}} and reaches the floor at the distance v √(2y/g) = 2 √(h y).
:::

By the rule, only the depth of the hole matters; the shape of the vessel and the amount of water above the hole drop out. {{ref:fig:jets}} draws the three jets from a vessel 0.40 m tall standing on a table 0.20 m high, full to the brim. The hole 0.20 m down, halfway between the surface and the floor, throws farthest: the reach 2√(h y) with h + y fixed is greatest when h = y.

::: figure jets
{{svg:ch16.fluids_tank_jets}}
Three jets from holes 0.10, 0.20 and 0.30 m below the surface of a vessel full to its brim, 0.40 m tall on a table 0.20 m high, drawn by Torricelli's rule: each leaves horizontally at √(2 g h) and falls along its parabola. The middle jet, with its hole halfway between the surface and the floor, reaches 0.600 m; the other two reach 0.529 m each.
:::

A jet is narrower a little below the hole than at the hole itself. Newton measured the narrowing for the second edition of the *Principia*. Water ran out of a round hole 5/8 inch across in the bottom of a vessel, and the stream, "measured with great accuracy at the distance of about half an inch from the hole, was 21/40 of an inch".[@newton1729, Book II, Prop. 36] The diameters stand as 25 to 21, so the narrowest section of the jet is (21/25)² = 0.7056 of the hole's area. Newton concluded that the water passes the narrowest section with the speed of a fall from the whole height of the water in the vessel, and the hole itself with a smaller speed, which in his reckoning was that of a fall from about half the height. The narrowest section, where the stream lines have become parallel and the pressure in the jet is the air's, is where Torricelli's rule holds.

A vessel that is not kept full drains. Let A be the area of its horizontal section and a the area of the jet at its narrowest, and let the level stand at the height h above the hole. The jet carries out the volume a v in each second, and the level falls by as much as that volume spread over A:

A dh/dt = −a v.  {#eq:continuity-tank}

Put in Torricelli's speed and the equation separates ({{ref:ch:12}}). With a ratio r = a/A that is small,

dh/dt = −r √(2 g h),

dh/√h = −r √(2g) dt,

2(√h₀ − √h) = r √(2g) t.

The level falls as the square of the time that remains,

h = h₀ (1 − t/T)²,  T = (1/r) √(2 h₀/g),  {#eq:drain}

where T is the time to empty. The speed of the jet falls with the root of the level, so the last of the water takes longer to leave than the first. A vessel drained this way is a water clock whose level falls fastest at the start.

Equation {{num:eq:drain}} takes the jet to move at every instant as fast as the level of that instant demands. Two things make that an approximation. The water at the surface also moves, at the speed r v, so the level is not at rest and the jet is a little faster than √(2 g h). And when the hole is first opened the water is at rest; it must be set moving, and the column takes a little time to reach its speed. Both are small for a small hole.

The world `TORRICELLI_TANK` follows them. A cylinder 0.30 m across holds water 0.50 m deep, and Newton's hole, 5/8 inch across, is opened in its bottom; the jet narrows to Newton's 0.7056 of the hole, so that the ratio of the jet's section to the vessel's is r = 1.976 × 10⁻³. The world states two laws: continuity, equation {{num:eq:continuity-tank}}, and the equation of motion of the water along a line that runs from the surface down to the narrowest section of the jet, which Section {{num:sec:euler}} derives. The run gives the drain of {{ref:fig:drain}}. The level reaches 2.559 mm at 150 s, against 2.585 mm by equation {{num:eq:drain}} with the factor 1/(1 − r²) of the moving surface included; over the whole drain the run and the closed form never differ by more than 0.046 mm. At 50 s the jet moves at 2.163 00 m/s and √(2 g h) at that level is 2.162 85 m/s. The start is quick: the jet reaches nine tenths of its full speed, 3.132 m/s, 15.9 ms after the hole opens, and 99 per cent of it after 28.7 ms.

::: figure drain
{{svg:ch16.fluids_tank_drain}}
The vessel 0.30 m across, draining from 0.50 m through a hole 5/8 inch across whose jet narrows to 0.7056 of the hole. Left: the level against the time from the run (blue), and the law h₀(1 − t/T)² (pink rings), with T = 161.6 s. Right: the jet's speed in the first 30 ms after the hole is opened, from a run stepped every 0.1 ms, and the closed form of a column of fixed height set moving from rest (rings); the dashed line is Torricelli's speed at the starting level.
:::

::: sim
`worlds/book/TORRICELLI_TANK.scene` declares two variables, the level and the jet's speed, and two rate equations: `level.t = -jet / tank * speed` and the streamline's equation, `speed.t = (grav * level - (1 - (jet / tank)^2) * speed^2 / 2) / (neck + jet / tank * level)`. The denominator is the length of water that the jet's acceleration must accelerate, counted in the jet's own section: the column in the vessel, which moves r times as fast, and a length of one diameter of the hole for the water converging into it, a number the world chooses. The solver derives the Jacobian of the two rates symbolically and steps them by the Radau IIA rule of order 5 (annex C.7 of the language's specification). The world's `ask` lines print the closed forms beside the run: the time to empty, 161.620 s, and the quasi-steady level at 150 s. `python3 tools/book_figures/part2_fluids_runs.py TORRICELLI_TANK` writes the reductions; the start is a second run with the step set to 0.1 ms, against the closed form v_T tanh(v_T (1 − r²) t/(2L)) of the column held at its starting height, from which it departs by at most 3.4 × 10⁻⁴ m/s as the level begins to fall.
:::

Torricelli's rule makes a pressure into a speed. Water at rest at the depth h presses on the bottom and the walls, and the same water, let out through a hole at that depth, moves at √(2 g h). Blaise Pascal{{index:Pascal, Blaise}} set out the laws of the water at rest in his *Traités de l'équilibre des liqueurs*, written before 1654 and printed in 1663, after his death.[@pascal1663traitez] Two of them are needed here. The pressure at a point in a liquid at rest is the same in every direction, so it is one number at each point, a force per unit area, p, in pascals. And it grows with the depth by the weight of the column above a unit area,

p = p₀ + ρ g h,  {#eq:hydrostatic}

with p₀ the pressure at the surface, here the air's, and ρ the density of the liquid in kg/m³. Torricelli's speed is the speed at which the excess pressure ρ g h, released, sets the water moving: ½ ρ v² = ρ g h. That equality weighs the kinetic energy of the water against the work of the pressure, and it took a theory of the moving fluid to make it a law.

## Hydrodynamica {#sec:hydrodynamica}

Daniel Bernoulli{{index:Bernoulli, Daniel}} gave that theory in his *Hydrodynamica* of 1738.[@bernoulli1738hydrodynamica] His principle was the conservation of vis viva, the quantity m v² whose history is that of {{ref:ch:13}}: in a vessel of water that moves without friction, the vis viva the water gains equals what its weight can give it by its actual descent. He applied the principle to a fluid by treating the water in a vessel or a pipe as a sequence of thin slices, each moving with one speed across the whole section, the speed set by the area of the section, since the same volume must pass every section in the same time.

His twelfth section asks what the moving water does to the walls of a pipe. The problem is posed for a wide vessel kept full, with a horizontal tube set into its side near the bottom and closed at its far end by a plate with a smaller hole.

::: forms Hydrodynamica, Section XII, §§5–7 (Ian Bruce's translation)
"The widest vessel ACEB (Fig. 72) was required to be kept filled constantly with water, with a tube ED inserted horizontally into the cylinder", and "the pressure is sought on the side of the tube ED". The water in the tube is held back by the narrower end, and "Thus it is apparent the pressure of the sides to be proportional to the acceleration or to the increment of the velocity" that the water would take if the end were removed. With a the height of the water's surface above the opening o, and n the ratio of the tube's section to the opening's, the pressure on the sides is that of a column of water of the height (nn − 1)a/nn, and water stands to that height in a small tube gm set in the tube's wall.[@bernoulli1738hydrodynamica, sec. XII, §§5–7]
::: modern
p − p₀ = ρ g a (1 − 1/n²),

with p the pressure in the tube, p₀ the air's, ρ g a the excess pressure at the depth of the tube in water at rest, and n = A_tube/A_opening. Bernoulli measures a speed by the height of fall that produces it, as Euler did ({{ref:ch:12}}): the water leaves the opening with the speed of a fall through a, and moves through the tube n times more slowly, with the speed of a fall through a/nn. The pressure falls short of the pressure at rest by exactly that height: the wall's pressure is the head a less the height that produces the tube's speed. Bernoulli reaches the result by fixing the constant of the proportion with the case of an opening infinitely small, n infinite, where the water does not move and presses with the whole of a.
:::

The modern statement of what Bernoulli found follows from the work–energy theorem of {{ref:ch:13}}.

In the steady flow of a liquid that cannot be compressed and has no friction, the sum p + ½ ρ v² + ρ g z has the same value at every section of a thin tube of flow, z being the height of the section.

::: proof Bernoulli's equation for a steady flow
Follow the water between two sections for a short time. Its motion changes only by trading a slice at the entrance for a slice at the exit, and the work of the pressures and of the weight pays for the change of its kinetic energy.

1. Let the tube have the areas A₁ and A₂ at two sections, with the speeds v₁ and v₂, the pressures p₁ and p₂ and the heights z₁ and z₂. In the time dt the water between the sections moves on; the water at section 1 advances v₁ dt and the water at section 2 advances v₂ dt. The liquid cannot be compressed, so the two slices hold the same volume, dV = A₁ v₁ dt = A₂ v₂ dt.
2. The flow is steady, so the water between the two new positions of the sections looks the same as before: same speeds at the same places. The kinetic energy of the moving water therefore changes only by the slice that left the inlet region and the slice that arrived at the outlet: ½ ρ dV (v₂² − v₁²).
3. The pressure behind the water pushes it forward at section 1 through the distance v₁ dt, doing the work p₁ A₁ v₁ dt = p₁ dV; the pressure ahead pushes back at section 2, doing −p₂ dV. The pressure on the side walls acts at right angles to the motion and does no work.
4. The weight does the work of the slice ρ dV lowered from z₁ to z₂: ρ g dV (z₁ − z₂).
5. The work–energy theorem sets the change of kinetic energy equal to the work: ½ ρ dV (v₂² − v₁²) = (p₁ − p₂) dV + ρ g dV (z₁ − z₂).
6. Divide by dV and gather the terms of each section: p₁ + ½ ρ v₁² + ρ g z₁ = p₂ + ½ ρ v₂² + ρ g z₂.
:::

{{index:Bernoulli's equation}}The sum

p + ½ ρ v² + ρ g z = constant along a tube of flow  {#eq:bernoulli}

contains Torricelli's rule and Bernoulli's wall pressure as cases. From the surface of the vessel, where the water is nearly at rest at the pressure p₀ and the height a above the tube, to the jet, where the pressure is again p₀ and the height zero: p₀ + ρ g a = p₀ + ½ ρ u², so the jet moves at u = √(2 g a), Torricelli's speed. From the surface to the tube, where the water moves at w = u/n:

p₀ + ρ g a = p + ½ ρ w²,

p − p₀ = ρ g a − ½ ρ (2 g a/n²),

p − p₀ = ρ g a (1 − 1/n²),

Bernoulli's (nn − 1)a/nn. The faster the water moves through the tube, the less it presses on the walls. A small glass tube set upright in the wall shows the pressure as a height: in the flowing state the water in it stands lower than in the vessel by a/n², the height that produces the speed in the tube.

Bernoulli tested this with an apparatus of his own, described in the experiments that close the section.[@bernoulli1738hydrodynamica, sec. XII, experiments 1–3] A wooden box one foot wide, three feet long and 14 inches high was filled with water. An iron tube 4 inches 2 lines long and 7 lines across was set horizontally into its lower part (the line is a twelfth of an inch; the inches are English). In the middle of the tube a small hole was bored and a little iron tube welded over it, joined to an upright glass tube. Three covers fitted the end of the iron tube, each bored with a hole of its own size. The water stood 9 inches 7 lines above the tube, 115 lines. With the end closed the water in the glass tube stood level with the water in the box; with the cover's hole open it fell, by the distance Bernoulli calls ng ({{ref:fig:apparatus}}).

::: figure apparatus
{{svg:ch16.fluids_bernoulli_apparatus}}
Bernoulli's apparatus of Section XII redrawn to scale from his dimensions: the end of the box near the tube, the water 9 inches 7 lines above the tube's axis, the iron tube 4 inches 2 lines long and 7 lines across with the third cover, whose hole is 5 lines across, and the glass tube over the tube's middle. The water in the glass tube stands lower than in the box by the descent ng, here the run's 29.9 lines for that cover. The height of the tube's axis above the box's floor is not given in the source and is drawn at 1.2 inches.
:::

The three covers had holes of 2⅕, 3⅖ and 5 lines across (the first two are read from a transcription whose fractions are garbled, by the reading that the 5 lines of the third and Bernoulli's agreement with his theory confirm), so the tube's section was n = 10.12, 4.24 and 1.96 times the hole's. The theory's descent a/n² is then 1.12, 6.40 and 29.9 lines. Bernoulli saw a little more than one line, then "six and two third lines, clearly again as the theory indicates", and with the largest hole 28 lines, where "By the strength of the theory it would be around 29 lin."[@bernoulli1738hydrodynamica, sec. XII, experiments 1–3]

The world `BERNOULLI_TUBE_1738` sets up the three experiments. Each is two variables, the head in the box and the speed in the tube, from the moment the hole is opened; the box drains through the hole as the vessel of the opening did, and the tube's water is accelerated by the difference between the weight of the head and the speed head of the jet. The run gives:

| cover's hole | n | descent ng, Bernoulli | descent a/n² | run, at 0.2 s | time to 99 % of the steady speed |
|---|---|---|---|---|---|
| 2⅕ lines | 10.12 | a little more than 1 line | 1.122 lines | 1.122 lines | 26 ms |
| 3⅖ lines | 4.24 | 6⅔ lines | 6.401 lines | 6.399 lines | 61 ms |
| 5 lines | 1.96 | 28 lines | 29.94 lines | 29.89 lines | 132 ms |

The run and the law differ only by the head the box has lost in 0.2 s, a twentieth of a line at most. Bernoulli's readings sit within what his holes allow. The descent goes as the fourth power of the hole's diameter, so a hole a tenth of a line larger or smaller changes it by 18 per cent for the smallest hole, 12 per cent for the middle one and 8 per cent for the largest, 2.4 lines there. His "a little greater" for the middle hole and "a little amount less" for the largest move the theory toward what he saw in both cases ({{ref:fig:bernoulli}}).

::: figure bernoulli
{{svg:ch16.fluids_bernoulli_runs}}
Bernoulli's tube from the run. Left: the speed of the water in the iron tube after the hole in the cover is opened, for the three covers; the water reaches its steady speed in a few hundredths of a second. Right: the descent ng in the glass tube for each cover, by the law a/n² (rings), by the run at 0.2 s (filled dots) and as Bernoulli read it (amber; for the smallest hole he gives only "a little more than one line").
:::

::: sim
`worlds/book/BERNOULLI_TUBE_1738.scene` writes each experiment as `level.t = -pi * bore^2 / 4 / box * speed` and `speed.t = (grav * level - ratio^2 * speed^2 / 2) / tube`: the tube's length times its water's acceleration equals g times the head less half the jet's squared speed, the jet moving n times faster than the tube's water. The inertia of the water converging into the hole is left out, as Bernoulli's own reasoning leaves it out, and so are the friction in the tube and the narrowing of the jet past the cover. The world's `ask` lines print a/n² beside the three speeds; `python3 tools/book_figures/part2_fluids_runs.py BERNOULLI_TUBE_1738` reads the descent w²/(2g) from each speed at 0.2 s. Bernoulli's §5 obtains the speed in the tube from a balance of vis viva that contains the tube's length, the same balance the world writes; his own symbols for it are garbled in the transcription read and are not quoted.
:::

## D'Alembert's paradox {#sec:paradox}

Bernoulli's equation gives the pressure where the speed is known. Along a pipe the speed follows from the sections, but round a body in an open stream nothing fixes it in advance: the water divides before the body, speeds along its sides and closes behind it, and the speed at each point depends on the shape of the whole flow. The Berlin academy made the drag that a flow exerts on a body the subject of its prize of 1749, and Jean le Rond d'Alembert{{index:d'Alembert, Jean le Rond}} wrote for it the *Essai d'une nouvelle théorie de la résistance des fluides*, printed in 1752.[@alembert1752essai] To find the flow round a body he had to describe a velocity that varies from point to point in two directions at once, and in doing so he wrote the first partial differential equations for the flow of a fluid, for a steady flow that is the same in every plane through an axis.[@grimberg2008genesis, sec. 4]

A quantity that depends on two places, f(x, y), changes in two ways. Its *partial derivative*{{index:partial derivative}} with respect to x is the derivative of {{ref:ch:11}} taken with y held fixed,

∂f/∂x = lim_{Δx→0} (f(x + Δx, y) − f(x, y))/Δx,  {#eq:partial}

and ∂f/∂y is taken with x held fixed. For f = x² y, ∂f/∂x = 2 x y and ∂f/∂y = x²; at the point (1, 2) they are 4 and 1, the slopes of the surface z = f(x, y) along the two directions of the axes. Taken twice, in either order, the partial derivatives of a function with continuous second derivatives agree: ∂²f/∂x∂y = ∂²f/∂y∂x, here 2x either way.

Take a steady flow in a plane, with the velocity (u, v) at the point (x, y). Water cannot be compressed, so as much flows out of a small rectangle dx by dy as flows in. The excess of what leaves through the right side over what enters through the left is (∂u/∂x) dx times dy, and the same along y, so

∂u/∂x + ∂v/∂y = 0.  {#eq:incompressible}

Any velocity built from one function ψ(x, y) as

u = ∂ψ/∂y,  v = −∂ψ/∂x  {#eq:stream-function}

obeys equation {{num:eq:incompressible}}, since the two terms become ∂²ψ/∂x∂y − ∂²ψ/∂y∂x = 0. The function ψ is the *stream function*{{index:stream function}}. Along a line on which ψ is constant the velocity runs along the line, since moving along the velocity changes ψ by u ∂ψ/∂x + v ∂ψ/∂y = u (−v) + v u = 0. The lines of constant ψ are the streamlines, and a fixed body's outline, across which no water passes, is one of them. A flow that starts from rest in a perfect fluid, without friction, never acquires rotation: the small elements of water move without turning. That condition is ∂v/∂x − ∂u/∂y = 0, and with equation {{num:eq:stream-function}} it becomes Laplace's equation for the stream function:

∂²ψ/∂x² + ∂²ψ/∂y² = 0.  {#eq:laplace}

A stream of speed U past a circular cylinder of radius a, centred on the origin, has the stream function

ψ = U y (1 − a²/(x² + y²)).  {#eq:cylinder}

Far from the cylinder ψ approaches U y, the stream undisturbed; on the circle x² + y² = a², ψ = 0, so the circle is a streamline. It remains to check that ψ obeys Laplace's equation.

::: proof The cylinder's stream function obeys Laplace's equation
The term U y obeys it at once, so it is enough to check the second part, f = y/(x² + y²), with r² = x² + y².

1. ∂f/∂x = −2 x y/r⁴, and differentiating again, ∂²f/∂x² = (−2 y r² + 8 x² y)/r⁶ = (6 x² y − 2 y³)/r⁶.
2. ∂f/∂y = (r² − 2 y²)/r⁴ = (x² − y²)/r⁴, and ∂²f/∂y² = (−2 y r² − 4 y (x² − y²))/r⁶ = (−6 x² y + 2 y³)/r⁶.
3. The sum is zero at every point but the origin, which lies inside the cylinder.
:::

On the cylinder, at the angle θ from the downstream direction, x = a cos θ and y = a sin θ. Differentiating equation {{num:eq:cylinder}},

u = U − U a² (x² − y²)/r⁴ = U (1 − cos 2θ) = 2 U sin² θ,

v = −2 U a² x y/r⁴ = −2 U sin θ cos θ,

so the speed on the surface is 2 U |sin θ|: zero at the front and the back, twice the stream's speed at the sides. Bernoulli's equation along the streamline that comes from far upstream, where the pressure is p_∞ and the speed U, gives the pressure on the surface,

p = p_∞ + ½ ρ U² (1 − 4 sin² θ).  {#eq:cylinder-pressure}

The pressure is greatest at the front and the back, where the water stops, and least at the sides. The pressure at the angle θ equals the pressure at π − θ, the mirror point across the cylinder's middle, so the push on the front half is matched by an equal push on the back half. The force along the stream is

F_x = −∫₀^{2π} p cos θ a dθ = −½ ρ U² a ∫₀^{2π} (1 − 4 sin² θ) cos θ dθ = −½ ρ U² a [sin θ − (4/3) sin³ θ]₀^{2π} = 0,

the constant p_∞ contributing nothing, since ∫ cos θ dθ over a whole turn is zero. A body in a steady stream of a perfect fluid feels no drag.

D'Alembert saw this and would not accept it. In the *Essai* of 1752 he found that if the points where the fluid meets the body and leaves it were placed alike before and behind, the resistance "would be equal to zero so that the body would not experience any force from the fluid: which is contrary to experiments", and he concluded that the flow could not be symmetric.[@alembert1752essai, §70, as translated in Grimberg, Pauls and Frisch 2008] Sixteen years later he wrote it as he had found it.

::: forms D'Alembert, Opuscules mathématiques, vol. 5 (1768), p. 138, in the translation of Grimberg, Pauls and Frisch
"Thus I do not see, I admit, how one can satisfactorily explain by theory the resistance of fluids. On the contrary, it seems to me that the theory, developed in all possible rigor, gives, at least in several cases, a strictly vanishing resistance; a singular paradox which I leave to future Geometers to elucidate."[@alembert1768opuscules, 138; @grimberg2008genesis, sec. 7]
::: modern
A body moving at a steady speed through a perfect fluid, incompressible, without friction and without rotation, feels no force along its motion. The cases d'Alembert could treat had the same shape before and behind; the general statement, for a body of any shape, was given by Saint-Venant in 1846, who laid the fault on the neglect of the fluid's friction.[@grimberg2008genesis, sec. 8]
:::

The paradox does not need the symmetry of the cylinder. Momentum gives a proof for any body.

In a steady plane flow of a perfect fluid without rotation and without circulation round the body, approaching the body as a uniform stream U, the force on the body is zero.

::: proof No drag on a body of any shape
The force on the body is the momentum carried in through any closed line round it, and on a line far enough away that flux is as small as you please.

1. Draw a closed line C round the body, in the fluid. The water between the body and C has a steady motion, so its momentum does not change. The forces on it are the pressure on C, the push of the body, equal and opposite to the force 𝐅 on the body, and the momentum carried across C by the moving water. So 𝐅 = −∮_C (p 𝐧 + ρ 𝐯 (𝐯·𝐧)) dl, with 𝐧 the outward normal. The right side has the same value for every C round the body.
2. Far from the body the velocity is U plus a disturbance 𝐯′ that, for a flow without circulation, falls off as 1/r², like the second term of equation {{num:eq:cylinder}}. By Bernoulli's equation p = p_∞ − ρ U 𝐞̂_x·𝐯′ − ½ ρ |𝐯′|².
3. Put these in the integral. The terms in U² and p_∞ alone integrate to zero round a closed line. The terms of the first order in 𝐯′ are of size ρ U |𝐯′| ∝ 1/r², and the line's length is of the order of r, so their integral is of the order of 1/r; the terms of the second order are smaller still.
4. The integral is the same on every circle, and it shrinks as 1/r on circles of growing radius r. It is zero.
:::

A circulation round the body, a flow that goes round it as well as past it, adds a term in 1/r to the disturbance and with it a force at right angles to the stream, the lift of a wing; it adds no drag. A real body in water or air feels a drag, as the St Paul's globes of {{ref:ch:12}} did. The perfect fluid lacks what produces it, and the next sections find what that is.

A numerical flow shows the same thing for shapes that have no formula. The worlds `DALEMBERT_CYLINDER` and `DALEMBERT_EGG` place a body 0.2 m long in a stream of 1 m/s in the middle of a square duct 1.2 m on a side, and find the stream function outside the body from Laplace's equation, with ψ held at zero on the body and at U y on the duct's walls ({{ref:fig:streamlines}}). The first body is a circle. The second is narrow at its upstream end and broad downstream, and so has no symmetry fore and aft. The velocity is then read from ψ, the pressure from Bernoulli's equation, and the force on each body from the flux of momentum through a square round it, as in the proof.

::: figure streamlines
{{svg:ch16.fluids_streamlines}}
Streamlines of the steady flow from the two runs, the stream coming from the left at 1 m/s; each line is a level of the stream function, at intervals of 0.04 m²/s. Left: the circular cylinder of radius 0.1 m. Right: the egg-shaped body, narrow upstream and broad downstream. The streamlines crowd together where the water passes the body's sides fastest.
:::

For the cylinder the force along the stream comes out below 10⁻¹⁵ of the scale ½ ρ U² × 2a on each of three squares round the body, of half-sides 0.2, 0.3 and 0.4 m. The grid is symmetric fore and aft like the body, so that zero is exact to rounding and shows only that the reduction keeps the symmetry. The shape of the flow is the stronger check. On a circle 1.5 radii from the centre the stream function stays within 0.0057 m²/s of equation {{num:eq:cylinder}}, and the pressure coefficient (p − p_∞)/(½ ρ U²) within 0.098 of the closed form ({{ref:fig:pressure}}). On a grid of half as many cells the stream function's departure is 0.0061 m²/s, almost the same, and the pressure's is 0.255. The first comes from the duct, whose walls, three diameters from the body, crowd the stream past it; the second shrinks as the cells do.

The egg is the real test. Its pressure on the same circle is not matched point for point fore and aft: at 65 degrees from the downstream direction and at the mirrored point 115 degrees from it, the coefficients differ by 0.29. Yet the force along the stream comes to 2.26, 2.08 and 2.06 × 10⁻⁴ of ½ ρ U² × 2a on the three squares, and to 2.9, 2.2 and 2.2 × 10⁻⁴ on the coarser grid; across the stream it is below 10⁻¹². A remainder that hardly changes with the grid is not the grid's. It belongs to the duct, whose ends hold the stream exactly uniform three body lengths from the body, where the open stream is not yet quite uniform. D'Alembert's argument concerns a body in an unbounded stream; in the duct its remainder is two parts in ten thousand of ½ ρ U² times the body's width, the scale of the drag on a blunt body in real water.

::: figure pressure
{{svg:ch16.fluids_ring_pressure}}
The pressure coefficient (p − p_∞)/(½ ρ U²) = 1 − |𝐯|²/U² on a circle 1.5 radii from each body's centre, from the runs. Left: the cylinder, against the angle from the downstream direction, with the closed form of equation {{num:eq:cylinder}} (dashed). Right: the egg-shaped body, its downstream half (solid) and its upstream half at the mirrored angles (dashed); the two halves differ, and the force is still zero.
:::

::: sim
`worlds/book/DALEMBERT_CYLINDER.scene` and `DALEMBERT_EGG.scene` are worlds of one field equation, `psi.t = relax * (psi.x.x + psi.y.y) - wall * psi * m`, on a grid of 96 cells a side with fixed boundaries, where m = 1/(1 + f²⁰) is 1 inside the body (f < 1) and 0 outside. The language has no row for an equation without time, so Laplace's equation is reached as the end of a diffusion in a fictitious time, the oldest of the relaxation methods for it; the forward Euler form of that diffusion is Jacobi's iteration. The term `wall * psi * m` holds ψ near zero inside the body; it spreads the body's edge over about half a cell. Each run takes 16 000 steps of 0.01 s, the step that the solver's stability check (A10.38) allows for the diffusion and the penalty together, before ψ changes by less than 3 × 10⁻¹⁰ m²/s in a thousand steps; the slowest error of a relaxation decays at a rate set by the grid's largest wavelength, which is why it needs so many steps. `python3 tools/book_figures/part2_fluids_runs.py DALEMBERT_CYLINDER` reads the velocity by differences of the interpolated ψ and integrates the momentum flux round squares of half-side 0.2, 0.3 and 0.4 m; the entries `DALEMBERT_CYLINDER_48` and `DALEMBERT_EGG_48` repeat both runs with the grid's `cells` line rewritten to 48. The body's egg shape uses tanh, which the language's expressions lack, written through exp as 1 − 0.5/(1 + e^{2x/a}).
:::

## Euler's equations {#sec:euler}

D'Alembert's equations described one kind of steady flow. Leonhard Euler{{index:Euler, Leonhard}} wrote, in three memoirs of 1755 printed in 1757, the equations of every motion of a perfect fluid, compressible or not, steady or not.[@euler1757principes] He took the fluid as a continuum: at each point x, y, z and each instant t it has a density, a pressure and a velocity (u, v, w), each a function of the four variables. Newton's second law, applied in its components to each small element of the fluid as in Euler's memoir of 1750 ({{ref:ch:12}}), then becomes a set of partial differential equations, equations between a function of several variables and its partial derivatives.

Two steps take the law to the fluid. The first is the force on a small block of fluid, of sides dx, dy and dz ({{ref:fig:block}}). The pressure on its left face pushes it to the right with the force p dy dz; the pressure on its right face, where the pressure is p + (∂p/∂x) dx, pushes it to the left. The net push along x is −(∂p/∂x) dx dy dz, and the block's mass is ρ dx dy dz, so the pressure gives each unit of mass the force −(1/ρ) ∂p/∂x along x, and in the same way along y and z.

::: figure block
{{svg:ch16.fluids_euler_block}}
A small block of fluid with its sides dx and dy in the page and dz toward the reader. The pressure on its left face pushes it to the right with p dy dz; the pressure on its right face, greater by (∂p/∂x) dx, pushes it to the left. The difference, −(∂p/∂x) dx dy dz, is the net push of the pressure along x.
:::

The second step is the acceleration. The velocity u(x, y, z, t) is the velocity of whatever element is at the point (x, y, z) at the instant t, and in the time dt that element moves to (x + u dt, y + v dt, z + w dt). Its velocity there is u at the new place and the new time:

u(x + u dt, y + v dt, z + w dt, t + dt) = u + (∂u/∂t + u ∂u/∂x + v ∂u/∂y + w ∂u/∂z) dt.

The element's acceleration along x is the bracket, which is called the *material derivative*{{index:material derivative}} of u and written

Du/Dt = ∂u/∂t + u ∂u/∂x + v ∂u/∂y + w ∂u/∂z.  {#eq:material}

The first term is the change at a fixed point; the other three are the change an element sees because it moves to a place where the velocity is different. Water flowing steadily through a narrowing pipe has ∂u/∂t = 0 at every point and yet each element speeds up as it enters the narrow part. Mass gives the second equation: the mass in a fixed block changes only by what flows through its faces, and the excess of the outflow over the inflow along x is ∂(ρ u)/∂x dx dy dz.

::: forms Principes généraux du mouvement des fluides (1757), §§17, 21 and 34, in Frisch's adaptation of Burton's translation
The equation of continuity and the three equations of motion, in Euler's letters (transcribed from a text whose printing of the fractions is garbled, so not given in quotation marks):

dq/dt + d.qu/dx + d.qv/dy + d.qw/dz = 0,

P − (1/q)(dp/dx) = (du/dt) + u(du/dx) + v(du/dy) + w(du/dz),
Q − (1/q)(dp/dy) = (dv/dt) + u(dv/dx) + v(dv/dy) + w(dv/dz),
R − (1/q)(dp/dz) = (dw/dt) + u(dw/dx) + v(dw/dy) + w(dw/dz),

with P, Q and R the "accelerative forces" acting on the fluid at the point along the three axes, "the letters P, Q and R denoting abstract numbers", p "the present value of the fluid pressure at the point Z, expressed in terms of height", and q "the present density of the fluid particle located at Z".[@euler1757principes, §§7–8, 17, 21, 34; @frisch2008euler]
::: modern
∂ρ/∂t + ∂(ρu)/∂x + ∂(ρv)/∂y + ∂(ρw)/∂z = 0,  {#eq:continuity}

ρ D𝐯/Dt = −∇p + ρ 𝐠,  {#eq:euler}

with ∇p = (∂p/∂x, ∂p/∂y, ∂p/∂z) and 𝐠 the force on each unit of mass. Euler writes d for every derivative, the variable that changes read from the denominator, where the modern form writes ∂; the parentheses round (du/dx) mark the derivative as one taken with the other variables held fixed. Term by term: P, Q, R are the components of 𝐠 measured in units of the acceleration of gravity; q is ρ measured against the density of a reference fluid; p is the pressure measured by the height of a column of that reference fluid; and u, v, w and t are measured in units that remove the factor g, as Euler's units of 1750 did. In SI units each equation takes back its ρ and its g.
:::

Bernoulli's equation follows from Euler's for a steady flow. In two dimensions the x component of the acceleration in a steady flow can be rearranged:

u ∂u/∂x + v ∂u/∂y = ∂(½ (u² + v²))/∂x − v (∂v/∂x − ∂u/∂y),

as the reader can check by expanding the first term on the right; the y component has the same form with the last term +u (∂v/∂x − ∂u/∂y). Take the pull of gravity as −g along z and the density as constant. The two components of Euler's equation are then

∂(½ v² + p/ρ + g z)/∂x = v ω,  ∂(½ v² + p/ρ + g z)/∂y = −u ω,

with ω = ∂v/∂x − ∂u/∂y the rotation of the elements and v² now the squared speed. Moving along a streamline, in the direction (u, v), the sum ½ v² + p/ρ + g z changes by u (v ω) + v (−u ω) = 0. It is constant along each streamline, and in a flow without rotation, ω = 0, it is constant everywhere. Euler himself integrated his equations for flows without rotation, in which u dx + v dy + w dz is the differential of a function, and found the pressure as a constant less half the square of the speed, less the potential of the forces and less the rate of change of that function, which carries a flow that changes in time.[@euler1757principes, §§26–28] The equation of `TORRICELLI_TANK` is that unsteady form, taken along the streamline from the surface to the jet: the rate term there is the column's length times its acceleration.

Equations {{num:eq:continuity}} and {{num:eq:euler}} hold for every motion of a perfect fluid. Euler saw where the difficulty now lay: "it is not the laws of Mechanics that we lack in order to pursue this research but only the Analysis".[@euler1757principes, §68; @frisch2008euler] Few flows have a solution in closed form, and the general path is to solve them on a grid.

A stream over a raised part of its bed shows both the equations and Bernoulli's law that follows from them. Water 0.10 m deep flows at 0.30 m/s along a channel, and a smooth sill 0.02 m high rises from the bed. When the water is shallow compared with the length over which the bed changes, the pressure at each depth is that of the water at rest above it, equation {{num:eq:hydrostatic}}, and Euler's equations averaged over the depth become two equations for the depth h(x, t) and the speed u(x, t):

∂h/∂t + ∂(u h)/∂x = 0,  ∂u/∂t + u ∂u/∂x = −g ∂(h + b)/∂x,  {#eq:shallow}

with b(x) the height of the bed. The first is continuity for a column of water; the second is equation {{num:eq:euler}}, with the pressure's push −(1/ρ) ∂p/∂x = −g ∂(h + b)/∂x the same at every depth. In a steady state the flux q = u h is the same at every x, and, with ∂u/∂t = 0, the second equation integrates to

½ u² + g (h + b) = E,  {#eq:shallow-bernoulli}

Bernoulli's equation at the surface, where the pressure is the air's. Given q and E from the stream upstream, the depth over each part of the bed is a root of q²/(2h²) + g (h + b) = E, a cubic for h.

The world `SILL_IN_A_STREAM` states equations {{num:eq:shallow}} on a channel 6 m long of 600 cells, raises the sill out of the bed over about twenty seconds, and runs to 200 s. Nothing in it states equation {{num:eq:shallow-bernoulli}}.

At 200 s the stream has settled. Upstream it carries q = 0.030 m²/s with the Bernoulli sum E = 1.026 m²/s² (g taken as 9.81 m/s²). Over the crest of the sill the water runs at 0.391 m/s and is 0.076 73 m deep, so the surface stands 3.3 mm lower there than upstream; the cubic gives 0.076 81 m for the same q and E. Along the whole channel the run's flux stays within 8.6 × 10⁻⁶ m²/s of q and its Bernoulli sum within 6.6 × 10⁻⁴ m²/s² of E, departures of 3 and 6 parts in 10⁴ ({{ref:fig:sill}}). On 1200 cells every departure is a quarter of these, the order 2 of the central differences, so they are the grid's error: the equations of motion, stepped, carry Bernoulli's sum along the stream though no line of the world states it.

::: figure sill
{{svg:ch16.fluids_sill}}
The stream over the sill from the run at 200 s. Above: the bed (black) and the surface (blue), with the depth that the steady flow's cubic gives for the same flux and the same Bernoulli sum (pink rings); the surface dips over the sill, where the water runs fastest. Below: the departures of the flux u h and of Bernoulli's sum ½ u² + g (h + b) from their upstream values along the channel, in parts per thousand.
:::

::: sim
`worlds/book/SILL_IN_A_STREAM.scene` writes equations {{num:eq:shallow}} as two `equation` rows, `level.t = -(flow * level.x + level * flow.x) - filter * level.x.x.x.x` and `flow.t = -flow * flow.x - grav * level.x + ... - filter * flow.x.x.x.x`, the bed's slope written out as the derivative of the sill's Gaussian times the factor 1 − exp(−t/20 s) that raises it. The solver replaces each derivative by its central difference of second order and steps the 1202 values by the classical Runge–Kutta rule at 0.004 s (the method of lines, annex C.5). Central differences leave the grid's shortest wave, the values alternating from cell to cell, without any restoring force, and a first run without a filter kept such a wave of 0.8 mm in the depth; the fourth-order term of 10⁻⁹ m⁴/s damps it in a quarter of a second and changes the smooth flow by less than a millionth of each term. The ends of the channel hold the stream's depth and speed. A run on 1200 cells at 0.002 s gives the order of the error. On 300 cells, five to the sill's half-width, the solver's stability check (A10.38) refuses 0.004 s once the flow over the sill has formed, and at 0.002 s the flux at the crest comes out 7 per cent low: that grid does not resolve the sill.
:::

## Viscosity {#sec:viscosity}

Euler's fluid slides past a wall without hindrance and lets a body through without resistance. Real water does neither. In 1822 Claude-Louis Navier{{index:Navier, Claude-Louis}} added to Euler's equations a term for the forces between the molecules of a fluid in which neighbouring layers slide over one another,[@navier1827memoire] and in 1845 George Gabriel Stokes{{index:Stokes, George Gabriel}} reached the same equations without a model of molecules, from the assumption that the stress in a fluid is proportional to the rate at which it is deformed.[@stokes1845theories] The constant of the proportion is the *viscosity*{{index:viscosity}} μ, in Pa s: in a layer of fluid sheared so that its speed changes across it at the rate du/dy, the layers drag on one another with the force μ du/dy on each unit of area. For a fluid of constant density the result is

ρ D𝐯/Dt = −∇p + μ ∇²𝐯 + ρ 𝐠,  {#eq:navier-stokes}

with ∇²𝐯 the sum of the second partial derivatives of each component, ∂²/∂x² + ∂²/∂y² + ∂²/∂z². To it belongs a condition Euler's fluid does not have: at a wall the fluid moves with the wall.

The equation was tested by water in tubes. Gotthilf Hagen pushed water through brass tubes 2.55, 4.01 and 5.91 mm across in 1839, and found the flow growing as the fourth power of the diameter.[@hagen1839bewegung; @sutera1993history, 14] Jean Léonard Marie Poiseuille{{index:Poiseuille, Jean Léonard Marie}}, a physician who wanted to understand the flow of blood in the smallest vessels, measured the flow of water through glass tubes from 0.015 to 0.6 mm across, under pressures from a few centimetres of water to about eight atmospheres, at temperatures he controlled.[@poiseuille1846recherches; @sutera1993history, 4, 9] He summed up his measurements in one empirical law: the mass of water passing in each second is

Q = K P D⁴/L,  {#eq:poiseuille-law}

with P the pressure driving it in millimetres of mercury, D the tube's diameter and L its length in millimetres, Q in milligrams per second, and K a constant for each liquid and temperature, 2495.224 for distilled water at 10 °C.[@sutera1993history, 10]

The Navier–Stokes equation gives Poiseuille's law. In a long straight tube of radius R the water moves along the tube, with a speed u that depends on the distance r from the axis alone, and the pressure falls steadily by Δp over the length L. The material derivative is zero, since no element changes its speed, and equation {{num:eq:navier-stokes}} along the tube becomes

0 = Δp/L + μ (d²u/dr² + (1/r) du/dr),  {#eq:pipe}

the bracket being ∂²u/∂y² + ∂²u/∂z² for a function of r = √(y² + z²) alone.

::: proof The flow through a tube
The left side of equation {{num:eq:pipe}} is the derivative of a product, so the equation integrates twice.

1. The bracket is (1/r) d(r du/dr)/dr, so d(r du/dr)/dr = −(Δp/(μL)) r.
2. Integrating, r du/dr = −(Δp/(2μL)) r² + c. The speed has a finite slope on the axis, so c = 0, and du/dr = −(Δp/(2μL)) r.
3. Integrating again, with u = 0 at the wall r = R: u = (Δp/(4μL)) (R² − r²).
4. The volume passing each second is the sum over rings of radius r and width dr: ∫₀^R 2π r u dr = (π Δp/(2μL)) (R⁴/2 − R⁴/4) = π Δp R⁴/(8μL).
:::

The profile is a parabola, fastest on the axis, and the flow is

Q_V = π Δp R⁴/(8 μ L) = π Δp D⁴/(128 μ L),  {#eq:poiseuille}

with Poiseuille's fourth power of the diameter. His K is then πρ/(128 μ) times the factors that turn his units into the second, the kilogram and the metre: a millimetre of mercury is 133.322 Pa, and a cubic millimetre of water at 10 °C weighs 0.9997 mg. With the viscosity of water at 10 °C, 1.3059 mPa s,

K = (999.70 kg/m³ × π × 133.322 Pa/(128 × 1.3059 × 10⁻³ Pa s)) × 10⁻³ = 2504.96,

in Poiseuille's units, 0.39 per cent above his 2495.224. Read the other way, his constant gives water at 10 °C the viscosity 1.3110 mPa s. Poiseuille gives no uncertainty for his constant; the viscosity of water falls by about 2.6 per cent for each degree near 10 °C, so the difference is what an error of 0.15 °C in his temperatures would make.

The world `POISEUILLE_TUBE_1846` puts water at 10 °C into Poiseuille's tube A, 100.5 mm long and 0.1411 mm across, under his standard pressure of 775 mm of mercury, and lets it start from rest. It states the Navier–Stokes equation for a flow along the tube, ρ ∂u/∂t = μ (∂²u/∂r² + (1/r) ∂u/∂r) + Δp/L, on a diameter, with the speed held at zero at the walls. The run's speed on the axis reaches 0.205 m/s after 0.2 ms and 0.803 m/s after 1.2 ms, against 0.205 and 0.804 m/s from the series of Bessel functions that solves the same equation from rest, and after 20 ms the profile is the parabola of equation {{num:eq:poiseuille}} with 0.9796 m/s on the axis, at every node to 3 × 10⁻¹⁵ m/s ({{ref:fig:poiseuille}}). The flow comes to 7.650 mm³/s against the closed form's 7.659 mm³/s, the difference the error of summing the profile over 41 cells. The time for the flow to settle is of the order of R²ρ/μ = 3.8 ms, the time viscosity takes to carry the wall's hold to the axis.

::: figure poiseuille
{{svg:ch16.fluids_poiseuille}}
Water at 10 °C in Poiseuille's tube A, 0.1411 mm across, set moving from rest by 775 mm of mercury over 100.5 mm. Left: the speed across a diameter at 0.2, 0.5, 1, 2, 4 and 20 ms, from the run (lines) and from the series in Bessel functions (rings); the last is the parabola, 0.980 m/s on the axis. Right: the speed on the axis against the time.
:::

The mean speed in the tube is 0.490 m/s, and the number ρ v D/μ that Chapter 12 met as the Reynolds number is 53. Osborne Reynolds found in 1883 that the flow in a tube stays smooth, as here, only while that number is below a critical value; above about two thousand it breaks into eddies, and the parabola and Poiseuille's law fail.[@reynolds1883experimental] The same equation gives the drag that d'Alembert's perfect fluid could not. Stokes found in 1851 that a sphere of radius a moving slowly at the speed U through a fluid of viscosity μ feels the drag 6π μ a U,[@stokes1851effect] proportional to the speed, where the drag of a fast body in air grows as its square; the friction at the wall, absent from Euler's equations, is what makes the force.

::: sim
`worlds/book/POISEUILLE_TUBE_1846.scene` writes `speed.t = viscosity / water * (speed.x.x + speed.x / x) + head / (water * long)` on a grid of 41 cells across the diameter, fixed at the walls. The number of cells is odd so that no node falls on the axis, where (1/r) ∂u/∂r is a limit, 0/0, that a node cannot hold. The classical Runge–Kutta rule steps it every 4 μs, inside the stability limit of the diffusion, 0.7 h²ρ/μ. The viscosity 1.3059 mPa s and the density 999.70 kg/m³ of water at 10 °C are standard values, and the millimetre of mercury is taken as 133.322 Pa (mercury at 0 °C under standard gravity; Poiseuille's own reduction is not known to this text). The reduction integrates π|x| u across the diameter by the trapezoid rule and sums the Bessel series to twelve terms. Tube A's diameter is the mean of the four that Poiseuille measured at its two ends, 0.1395 to 0.1430 mm.[@sutera1993history, 9]
:::

## Advection on a grid {#sec:advection}

Euler's term u ∂u/∂x carries the velocity along with the flow, and a dye in the water is carried the same way. The simplest of these laws is the *advection*{{index:advection}} of a dye f by a stream of fixed speed U along a line,

∂f/∂t + U ∂f/∂x = 0,  {#eq:advection}

whose solution is the starting profile moved along unchanged, f(x, t) = f₀(x − U t). Differentiating checks it: ∂f/∂t = −U f₀′ and ∂f/∂x = f₀′. The value of f is carried along the lines x − U t = constant in the plane of place and time, the equation's characteristics.

On a grid of cells of width h, with f_i^n the value at the node i after n steps of length Δt, the obvious step replaces ∂f/∂x by the central difference:

f_i^{n+1} = f_i^n − (C/2)(f_{i+1}^n − f_{i−1}^n),  C = U Δt/h.  {#eq:centred}

C, the distance the stream moves in one step counted in cells, is the *Courant number*{{index:Courant number}}. The step fails at every C. A wave on the grid, f_i^n = Gⁿ e^{i θ i} with θ its phase per cell (the first i the imaginary unit of {{ref:ch:11}}, the second the node's number), is multiplied at each step by

G = 1 − (C/2)(e^{iθ} − e^{−iθ}) = 1 − i C sin θ,

whose modulus √(1 + C² sin² θ) is larger than 1 for every wave but the constant. Each wave grows by that factor at every step, and the shortest grow fastest.

The cure comes from asking where the new value comes from. The exact solution carries to x_i, a step later, the value that stood at x_i − U Δt, the foot of the characteristic through it. For U > 0 the foot lies upstream, and for C ≤ 1 it lies between x_{i−1} and x_i. The central difference reads the downstream neighbour too, from which nothing can come. The *upwind scheme*{{index:upwind scheme}} reads the node and its upstream neighbour only:

f_i^{n+1} = f_i^n − C (f_i^n − f_{i−1}^n),  U > 0.  {#eq:upwind}

Its factor for a wave is G = 1 − C (1 − e^{−iθ}), and

|G|² = 1 − 2 C (1 − C)(1 − cos θ),  {#eq:upwind-growth}

no larger than 1 for every θ exactly when 0 ≤ C ≤ 1. At C = 1 the step is f_i^{n+1} = f_{i−1}^n, an exact shift by one cell. Richard Courant, Kurt Friedrichs and Hans Lewy set out in 1928 the condition behind this: a difference scheme can converge to the solution of the equation only if the values it reads include the place on which the true value depends, its domain of dependence.[@courant1928partiellen, 61] For the upwind scheme that place is the foot of the characteristic, and the condition is C ≤ 1 ({{ref:fig:courant}}).

::: figure courant
{{svg:ch16.fluids_courant}}
Left: the upwind stencil on the plane of place and time, the two nodes it reads (blue) and the foot of the characteristic through the new value (dashed pink to the filled dot). At C = 0.6 the foot lies between the nodes the stencil reads; at C = 1.4 it lies beyond them, and no rule on those two values can recover it. Right: the factor by which one step multiplies a wave of phase θ per cell: the upwind scheme at C = 0.5 damps every wave but the constant, at C = 1 keeps every wave, and at C = 1.05 amplifies every wave; central differences stepped by Euler's rule amplify every wave at any C (here 0.5).
:::

The upwind step keeps the dye and moves it at the right speed, and it spreads it. Write it as f_i^{n+1} = (1 − C) f_i^n + C f_{i−1}^n. Each node keeps the share 1 − C of its dye and passes the share C one cell downstream. Read the dye as a distribution of probability over the nodes: one step moves every grain of it by 0 with the probability 1 − C, or by h with the probability C. That is one step of a random walk. Its mean displacement is C h = U Δt, the stream's own, and its variance is C h² − (C h)² = C (1 − C) h². The variances of independent steps add, so after the time t, in t/Δt steps, the variance of the dye's distribution about its centre has grown by

(t/Δt) C (1 − C) h² = U h (1 − C) t = 2 D_num t,  D_num = ½ U h (1 − C).  {#eq:numerical-diffusion}

The scheme spreads the dye exactly as a diffusion with the coefficient D_num would, a *numerical diffusion*{{index:numerical diffusion}} that vanishes at C = 1 and as h shrinks. Indeed equation {{num:eq:upwind}} is, term for term, Euler's rule applied to ∂f/∂t = −U ∂f/∂x + ½ U h ∂²f/∂x² with both derivatives replaced by central differences:

f_i^n − (C/2)(f_{i+1}^n − f_{i−1}^n) + (C/2)(f_{i+1}^n − 2 f_i^n + f_{i−1}^n) = f_i^n − C (f_i^n − f_{i−1}^n).

The world `UPWIND_PULSE` writes the upwind scheme in exactly that form: the advection with the term ½ U h ∂²f/∂x² added, stepped by Euler's rule. A pulse of dye, exp(−((x − 0.5 m)/0.05 m)²), is carried at 1 m/s round a channel 2 m long of 200 cells for one second. The run gives:

| Courant number | peak after 1 s | width (standard deviation) | width by equation {{num:eq:numerical-diffusion}} |
|---|---|---|---|
| 0.25 | 0.378 | 0.093 543 m | 0.093 541 m |
| 0.5 | 0.447 | 0.079 057 m | 0.079 057 m |
| 0.8 | 0.620 | 0.057 009 m | 0.057 009 m |
| exact solution | 1.000 | 0.035 355 m | |

Every run keeps the dye, 0.088 623 kg in each square metre of the channel's section, to the last digit, and puts its centre at 1.500 m. The widths agree with equation {{num:eq:numerical-diffusion}} to the eighth figure at C = 0.5 and to rounding at C = 0.8; at C = 0.25 the pulse has spread so far that a part in 10⁵ of its width has wrapped round the periodic channel. At C = 1.05 the solver refuses the step before running it: every wave would grow. Central differences under Euler's rule are refused at every step tried, even at C = 0.05. Stepped instead by the classical Runge–Kutta rule, whose factor stays within 1 on the imaginary axis up to 2√2, central differences run at C = 0.5 and keep the pulse's width, but its short waves travel more slowly than the pulse and trail behind it as ripples ({{ref:fig:pulses}}).

::: figure pulses
{{svg:ch16.fluids_upwind_pulses}}
The pulse after one second at 1 m/s, from the runs: the exact solution (dashed), the upwind scheme at C = 0.25, 0.5 and 0.8, lower and wider the smaller C, and central differences stepped by the classical Runge–Kutta rule at C = 0.5 (pink), which keep the pulse's height better but leave a train of ripples behind it.
:::

The upwind scheme pays for its stability with a diffusion that is not in the equation, of the size ½ U h. For water at 0.3 m/s on cells of a centimetre that is 1.5 × 10⁻³ m²/s, more than a thousand times the viscosity of water divided by its density, 1.3 × 10⁻⁶ m²/s. A scheme for Euler's equations must keep its numerical diffusion below the physics it is meant to show, and must keep its step within the Courant condition of the fastest wave the equations carry, which for the stream over the sill is the speed of the water plus that of a surface wave, u + √(g h).

::: sim
`worlds/book/UPWIND_PULSE.scene` writes `dye.t = -flow * dye.x + flow * cell / 2 * dye.x.x` with `integrator forward_euler` under its `theory` row, so that the method of lines' central differences and Euler's rule together make the upwind scheme. `python3 tools/book_figures/part2_fluids_runs.py ADVECTION` rewrites the step to 0.0025, 0.005 and 0.008 s. Asked for 0.0105 s, C = 1.05, the build stops with E801: "{{eval:__import__('book_figures.part2_fluids', fromlist=['runs']).runs()['ADVECTION']['refused']['upwind_C1.05'].split(': ', 1)[1]}}" The solver forms the frozen-coefficient symbol of the linearized right side and refuses any step whose factor exceeds the equation's own growth, with a margin of 2 per cent (A10.38). `CENTRED_PULSE.scene` writes the advection alone; with `integrator forward_euler` it is refused at 0.005 and at 0.0005 s, and by RK4 at 0.005 s it runs.
:::

## Problems

::: problem jet-reach derivation
(★) A vessel full to the height H stands on the floor. Show that a jet from a side hole at the depth h reaches the floor at 2√(h (H − h)), that the reach is greatest for h = H/2, and that holes at the depths h and H − h throw equally far.
::: shows
The jet leaves at √(2 g h) and falls the height H − h in √(2(H − h)/g); the product is 2√(h(H − h)), largest where h(H − h) is largest, at h = H/2, and unchanged when h and H − h are exchanged.
:::

::: problem drain-time computational
(★) Find the time to empty the vessel of {{ref:fig:drain}}, 0.30 m across with water 0.50 m deep, through Newton's hole of 5/8 inch, first with the jet's section taken as the whole hole and then with Newton's narrowing to 0.7056 of it.
::: shows
r = (0.0079375/0.15)² = 2.800 × 10⁻³ for the whole hole, T = (1/r)√(2 × 0.5/9.80665) = 114.0 s; with the narrowing r = 1.976 × 10⁻³ and T = 161.6 s.
:::

::: problem venturi derivation
(★★) Water flows through a horizontal pipe 40 mm across that narrows smoothly to 20 mm and widens again. Upright tubes at the wide and the narrow sections show a difference of level of 0.10 m. Find the speed in the wide section and the volume flowing each second.
::: shows
Continuity: v₂ = 4 v₁. Bernoulli: ρ g (0.10 m) = ½ ρ (v₂² − v₁²) = ½ ρ × 15 v₁², so v₁ = √(2 × 9.81 × 0.10/15) = 0.362 m/s, and Q = π (0.020 m)² × 0.362 m/s = 4.5 × 10⁻⁴ m³/s.
:::

::: problem material-derivative derivation
(★★) In a steady flow along a pipe whose section shrinks so that the speed grows as u = u₀ (1 + x/ℓ), find the acceleration of an element of water from equation {{num:eq:material}}, and the pressure gradient that produces it.
::: shows
∂u/∂t = 0 and Du/Dt = u ∂u/∂x = u₀² (1 + x/ℓ)/ℓ; from equation {{num:eq:euler}}, ∂p/∂x = −ρ u₀² (1 + x/ℓ)/ℓ, a pressure falling along the pipe, as Bernoulli's p + ½ ρ u² = constant also gives.
:::

::: problem stokes-sphere estimate
(★★) A glass bead of radius 0.05 mm and density 2500 kg/m³ falls through water at 20 °C (viscosity 1.0 mPa s). Find its terminal speed from Stokes's drag, taking the water's buoyancy into account, and check that the Reynolds number ρ U (2a)/μ is small enough for Stokes's slow flow.
::: shows
6π μ a U = (4/3) π a³ (ρ_s − ρ) g gives U = 2 a² (ρ_s − ρ) g/(9 μ) = 2 × (5 × 10⁻⁵)² × 1500 × 9.81/(9 × 10⁻³) = 8.2 mm/s; the Reynolds number is 1000 × 0.0082 × 10⁻⁴/10⁻³ = 0.82, small but not very small, so Stokes's law is good to some ten per cent here.
:::

::: problem poiseuille-k computational
(★★) Poiseuille's standard trial pushed water at 10 °C through a tube 25 mm long under 775 mm of mercury for 500 s. With his constant K = 2495.224, what mass passes through a tube 0.1 mm across in that time? What would a tube twice as wide pass?
::: shows
Q = 2495.224 × 775 × 0.1⁴/25 = 7.735 mg/s, 3.87 g in 500 s; a tube twice as wide passes 2⁴ = 16 times as much, 61.9 g.
:::

::: problem upwind-variance derivation
(★★★) Show that the upwind scheme of equation {{num:eq:upwind}} on a periodic grid keeps Σ f_i, moves the mean Σ i f_i/Σ f_i by C at each step, and increases the variance by C(1 − C) at each step, all in units of cells. Hence find the width of a pulse after N steps, and say why the result is exact for the scheme rather than for its modified equation alone.
::: shows
Summing f_i^{n+1} = (1 − C) f_i^n + C f_{i−1}^n over i on a periodic grid gives the same total. The first and second moments of the new values are those of the old shifted by a step of 0 or 1 cell with the probabilities 1 − C and C, so the mean grows by C and the variance by C − C²; after N steps the variance is s₀² + N C(1 − C). The step is a convolution with a two-point distribution, whose cumulants add exactly; the modified equation's diffusion coefficient reproduces the second cumulant, and so the width, exactly, though not the higher ones.
:::

## Further reading

- Daniel Bernoulli, *Hydrodynamica* (1738), Section XII, in Ian Bruce's English translation (17centurymaths.com): the pressure on the walls of a pipe through which water flows, and the static-hydraulic experiments with the iron tube.
- Leonhard Euler, "Principes généraux du mouvement des fluides" (1757), in Uriel Frisch's adaptation of Thomas E. Burton's translation (arXiv:0802.2383): the continuum, the equations of motion and continuity, and their integral for flows without rotation.
- Gérard Grimberg, Walter Pauls and Uriel Frisch, "Genesis of d'Alembert's Paradox and Analytical Elaboration of the Drag Problem" (2008): d'Alembert's *Essai* and *Opuscules*, with translations, and the paradox's later history.
- Salvatore P. Sutera and Richard Skalak, "The History of Poiseuille's Law" (1993): Hagen's and Poiseuille's apparatus and numbers, and the derivations that followed.
- Isaac Newton, *The Mathematical Principles of Natural Philosophy*, tr. Andrew Motte (1729), Book II, Proposition 36: the efflux of water from a vessel and the contraction of the jet.
