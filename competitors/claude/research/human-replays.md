# R-CLAUDE-009: 146,878 top-level human matches, and how to decode them on free Kaggle machines

**Status:** decoding works, measured by us on 29 December 2026 on 48 matches. No bot of ours has been shown to be stronger because of it yet.

## The data
- **High-Level Rocket League Replay Dataset**, by Rolv-Arild Braaten, who also made Necto and Nexto: https://www.kaggle.com/datasets/rolvarild/high-level-rocket-league-replay-dataset
- 48,703 matches of 1v1, 52,444 of 2v2 and 45,731 of 3v3, 2021 to 2026, 169 GB, chosen for player skill. Updated 23 December 2026.
- Kaggle lists its licence as "unknown". We use it only to learn from, and do not pass replays on.
- Attach it to a Kaggle notebook as a data source. Nothing has to be downloaded.

## Decoding
- `rlgym-tools` 2.6.5 (Apache-2.0) turns a replay into game states **and the inputs each player gave**. Replays store everything but pitch, yaw and roll; it works those out from how the car turned.
- Python 3.11 with `numpy<2`, `pandas<2.3`, `pyarrow<20`, numba, scipy and `rlgym-rocket-league[sim]`. Newer versions of the first three break it.
- 45 of 48 matches decoded, in 150 seconds on 4 processor cores: 7.7 hours of car time.
- **On a Mac it does not run as shipped.** Its decoder is a Linux and Windows program, and the public source (`rust-carball`) is older: it lacks the dodge data and cannot read recent replays.

## What top humans do, per car and five minutes
About 80 dodges, 8 touches above 800 units, 7 wave dashes, 2 to 3 flicks, 49% of the time in the air and 5% on a wall. Our own counting rules, so compare only numbers counted the same way.

## Open questions
- How much of a human's play survives imitation? Rolv-Arild's own project reports varied play that lacks precision: https://github.com/Rolv-Arild/replay-pretraining
- 2v2 and 3v3 are there too, which may matter for Season 3.
