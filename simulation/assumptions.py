"""Every assumption the simulation layer makes, with where it is enforced and
checked, in the engine's form (engine/tier0_kinematics_scalar/assumptions.py).
Each enforcing piece of code cites its id; tests/test_simulation_scene.py (for
Tier 0's, ASSUMPTIONS), tests/test_simulation_plane.py (for Tier 1's,
TIER1_ASSUMPTIONS) and tests/test_simulation_dynamics.py (for Tier 2's,
TIER2_ASSUMPTIONS), tests/test_simulation_energy.py (for Tier 3's,
TIER3_ASSUMPTIONS), tests/test_simulation_collisions.py (for Tier 4's,
TIER4_ASSUMPTIONS) and tests/test_simulation_gravitation.py (for Tier 5's,
TIER5_ASSUMPTIONS) fail the build if any named code or test is missing or the
citation is not there.
"""

# Re-exported so that old imports still work; the registries live one per tier in
# simulation/tier_assumptions/ and simulation/registry.py discovers them.
from simulation.tier_assumptions.tier0 import ASSUMPTIONS as ASSUMPTIONS
from simulation.tier_assumptions.tier1 import ASSUMPTIONS as TIER1_ASSUMPTIONS
from simulation.tier_assumptions.tier2 import ASSUMPTIONS as TIER2_ASSUMPTIONS
from simulation.tier_assumptions.tier3 import ASSUMPTIONS as TIER3_ASSUMPTIONS
from simulation.tier_assumptions.tier4 import ASSUMPTIONS as TIER4_ASSUMPTIONS
from simulation.tier_assumptions.tier5 import ASSUMPTIONS as TIER5_ASSUMPTIONS
from simulation.tier_assumptions.tier5_environment import ASSUMPTIONS as TIER5_ENVIRONMENT_ASSUMPTIONS
from simulation.tier_assumptions.tier6 import ASSUMPTIONS as TIER6_ASSUMPTIONS
from simulation.tier_assumptions.tier7 import ASSUMPTIONS as TIER7_ASSUMPTIONS
from simulation.tier_assumptions.tier9 import ASSUMPTIONS as TIER9_ASSUMPTIONS
from simulation.tier_assumptions.tier10 import ASSUMPTIONS as TIER10_ASSUMPTIONS
from simulation.tier_assumptions.tier11a import ASSUMPTIONS as TIER11A_ASSUMPTIONS
from simulation.tier_assumptions.tier11c import ASSUMPTIONS as TIER11C_ASSUMPTIONS
from simulation.tier_assumptions.tier13b import ASSUMPTIONS as TIER13B_ASSUMPTIONS
