# Pilot Pack 3: Deterministic AI & RL Physics Verification Gym

Deterministic pure-Python physics benchmark world exposing verified reward/state bounds via `physics_engine` SDK and `world verify`:

```bash
world verify worlds/pilots/ai_rl_gym/CART_POLE_GYM_ENV.scene --conservation --json
world uq worlds/pilots/ai_rl_gym/CART_POLE_GYM_ENV.scene --uncertain k_rail=2:0.2 --samples 16 --json
```
