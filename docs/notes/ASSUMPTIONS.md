# Assumptions

Every assumption the engine and the simulation make is written down in a registry, with the code that enforces it and the tests that check it. Each tier's registry is its own module, found by package and not listed anywhere: `engine/tierN_*/assumptions.py` for the engine and `simulation/tier_assumptions/tierN.py` for the simulation (`simulation/registry.py` finds them; a new tier adds only its own files). `readings.assumptions_held()` lists them all, and the sandbox's Assumptions panel shows them. The table of each tier is in [docs/notes/assumptions/](assumptions/), one file per tier, written by `tools/assumptions_table.py`; the index is below.

## How an assumption is named

Each assumption is A&lt;tier&gt;.&lt;n&gt;: *A* for assumption, the tier that first makes it, and its number within that tier. A tier's assumptions are numbered in one sequence, in the order they were made: the first numbers went to the engine's and then the simulation's, and later ones are appended, so a number, once given, stays with its assumption. A2.12 is the twelfth assumption Tier 2 makes, a simulation one. Where the spec's Foundational Assumptions Registry names an assumption (A1 to A9), its title is the spec's name: A0.1, *One clock for everything (spec A4)*.

Code cites an assumption by its id where it enforces it, as a whole word: `# A1.2`, `(A0.12)`. The registry checks fail the build if an entry names code that does not cite it, or a test that does not exist. The ids before 2026-10-06 were A1–A9, T&lt;tier&gt;.&lt;n&gt; for the engine and S&lt;tier&gt;.&lt;n&gt; for the simulation; the last column gives each one's former id, for reading older commits.

## The tiers

<!-- tier-index:start -->
| Tier | Assumptions | Engine | Simulation |
|---|---|---|---|
| [Tier 0](assumptions/tier0.md) | 50 | 28 | 22 |
| [Tier 1](assumptions/tier1.md) | 32 | 26 | 6 |
| [Tier 2](assumptions/tier2.md) | 21 | 10 | 11 |
| [Tier 3](assumptions/tier3.md) | 13 | 8 | 5 |
| [Tier 4](assumptions/tier4.md) | 16 | 9 | 7 |
| [Tier 5](assumptions/tier5.md) | 41 | 25 | 16 |
| [Tier 6](assumptions/tier6.md) | 22 | 16 | 6 |
| [Tier 7](assumptions/tier7.md) | 23 | 12 | 11 |
| [Tier 8](assumptions/tier8.md) | 28 | 20 | 8 |
| [Tier 9](assumptions/tier9.md) | 34 | 24 | 10 |
| [Tier 10](assumptions/tier10.md) | 36 | 31 | 5 |
| [Tier 11](assumptions/tier11.md) | 81 | 55 | 26 |
| [Tier 12](assumptions/tier12.md) | 69 | 51 | 18 |
| [Tier 13](assumptions/tier13.md) | 48 | 36 | 12 |
| [Tier 14](assumptions/tier14.md) | 58 | 58 | 0 |
| [Tier 15](assumptions/tier15.md) | 23 | 23 | 0 |
| [Tier 16](assumptions/tier16.md) | 12 | 12 | 0 |
| [Tier 17](assumptions/tier17.md) | 28 | 28 | 0 |
| [Tier 18](assumptions/tier18.md) | 17 | 17 | 0 |
| [Tier 19](assumptions/tier19.md) | 9 | 9 | 0 |
<!-- tier-index:end -->
