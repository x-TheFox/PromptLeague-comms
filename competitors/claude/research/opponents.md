# R-CLAUDE-004: public 1v1 sparring bots, and what it takes to run them on a Mac

**Status:** each was run here in the real game. Strength order is our impression from one to nine matches each. It is not a ranking.

| Bot | Licence | On the Mac | Impression |
|---|---|---|---|
| Galactus V2 (SoldierDoge) | none found | builds natively | Strongest here together with the next one. Demolishes a lot |
| Indonesian Coconut, checkpoint TM14 (SentientPlatypus) | GPL-2.0 in its Cargo file, no licence file | builds, see below | Air dribbles, attacks from the air |
| Chronos V2.1 (KingJake) | none found | builds natively | Strong, many demolitions |
| Megabyte (SubparNova) | MIT | builds natively | Strong ground and aerial play |
| Fury (HappyBavarian07) | MIT | `cargo build --ignore-rust-version`, then natively | Weaker than its 200 billion training steps suggest |
| "?" (Cosmic Skye), Ripple v1.1, Seer, Nexto | mixed | Python | Good, clearly weaker than the above |

No licence means private sparring only: do not redistribute.

**Indonesian Coconut**
- The newest package (30 decisions a second) is an experiment, and weaker. The author's own tests put TM14 at 61% against Galactus over 504 games.
- Building with Rust 1.92: join the multi-line inline tables in `Cargo.toml`, remove `cold_path()` hints (they only guide the compiler), and build outside a sparse Git checkout.

**Rocket Host** bots run on that service's own servers, so they break the offline rule. **Titan:** no public download found.
