# The breakdown: 64 local assignments against the four products

A local model gives each of the three spins predetermined values x_j and y_j, each +1 or −1, for σ_x and σ_y. The
four products are XXX = x1 x2 x3, XYY = x1 y2 y3, YXY = y1 x2 y3 and YYX = y1 y2 x3. There are 2⁶ = 64 such
assignments. The product of the four values is x1² x2² x3² y1² y2² y3² = +1 for every one of them, since each
value appears twice. The quantum signs multiply to −1 (+1 × −1 × −1 × −1). So no assignment can match all four.

The tally of the 64 assignments against the four quantum signs, computed by enumeration:

- 0 assignments match four of the four products.
- 32 assignments match three of them, and one fails.
- 32 assignments match one of them, and three fail.
- No assignment matches zero, or two, of them.

Press run. The scene draws 4000 triples (seed 1990), each carrying one of the 64 assignments drawn uniformly, and
reads the product for the setting that triple takes, a quarter each.

The run:

- Triples whose assignment matches one product: 1992. Triples matching three: 2008. Matching all four: 0.
- The averages of the products: XXX 0.006 ± 0.032, XYY 0.021 ± 0.032, YXY 0.027 ± 0.031 and YYX 0.025 ± 0.031.
- Mermin's estimate M = XXX − XYY − YXY − YYX: −0.066 ± 0.063.

The averages sit at zero, since the 64 assignments are balanced, and each uncertainty is the spread of the products
over the run's triples, of order 1/√N with N = 4000 (0.03). The breakdown shows in the tally, and the averages stay near zero: the
best local assignment fails one product in four, and the quantum state fails none. Mermin's sum of an assignment is at
most 2 for each one, so no mixture of local assignments can reach the quantum 4.

The quantum values of the four products come from the GHZ state, whose exact values the trigger tests read as proven
ranges. The argument is due to Mermin (1990), after Greenberger, Horne, Shimony and Zeilinger (1990); both are listed
for reading in docs/project/sources/TO_READ.md.
