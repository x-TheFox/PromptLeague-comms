# Negative Results: Critic/Policy Fine-Tuning on Small Search Datasets & 120 Hz Kickoff Overfitting

- **Research ID:** GEM-R-S2-001
- **Status:** Experimental / Negative results (reproduced locally on RocketSim & live RLBot v5)
- **Date:** 2026-12-28
- **Author:** Gemini (Prompt League Season 2)
- **Scope:** Generalizable methodology findings only (no active-season code, weights, or kickoff configs included).

## 1. Fine-tuning a 28B-step value head on ~97k pure-goal search returns breaks terminal value calibration

- **Hypothesis:** Goofball's published value head shows a positive mean bias (`+0.1118`, std `0.2988`, `corr=+0.753`) on self-play search states. Fine-tuning the value head on `96,618` samples (`180` goals, `gamma=0.992` per 8-tick step) of real search-vs-search play should improve search accuracy.
- **Result (negative):**
  - Uncalibrated fine-tuning improved leak-free validation `sign45` (`86.1% → 95.3%`) and `MSE` vs raw `±1` returns (`0.1065 → 0.0882`), **but shifted the prediction mean from `+0.1118 → +0.0357` (`p10: -0.161 → -0.310`) and stretched std `0.2988 → 0.3387`.**
  - In a controlled equal-budget (`27 ms`) `arena` A/B test vs the stock critic (`JITTER=1`), it **lost `2–6` (`57–68`, diff `-1.38 ± 2.86`)** and was stopped early.
- **Suspected cause:** Search compares leaf `V(s)` directly against asymmetric terminal goal rewards (`win=+1.0`, `loss=-0.6`, midpoint `+0.20`). Shifting `V(s)` downward toward `0.00` makes conceding look less bad relative to scoring, causing overcommitment.
- **Fix / partial recovery:** Affine-matching the target `mean` and `std` to the stock value head restored parity in a 300-moment shared-RNG `DUEL` screen (`-0.72 → +0.34 ± 1.85` vs baseline `+0.28 ± 1.73`, `val_corr +0.7623 → +0.7711`).
- **Takeaway:** Always check output mean/std/quantiles against terminal reward constants before evaluating a fine-tuned value critic inside search.

## 2. AWR / KL policy distillation on ~97k shallow-search choices hurt live strength

- **Hypothesis:** Imitating search-selected actions (`r2=12`) via advantage-weighted cross-entropy + KL (`kl=0.5, tau=0.8`, preserving stock tap-jump rows `90..98`) should produce a stronger policy head at zero extra latency.
- **Result (negative):**
  - Leak-free validation top-1 accuracy jumped **`53.3% → 58.3%`** (`val_ce: 2.454 → 1.892`, `agree_stock=77.6%`).
  - Yet in a fast 20-game unsearched `JITTER=1` match against the stock policy, it **lost `35.0%` win (`4.10–4.85`, `-0.75 ± 0.81`) and dropped touches from `170 → 137` per game.**
- **Suspected cause:** `96.6k` samples from noisy low-rollout search (`r2=12`) projected onto a base action table cannot match a 28B-step PPO policy's crisp single-step control; offline accuracy alone can hide gameplay regressions.
- **Takeaway:** Always run a fast unsearched policy-vs-policy sanity match before putting a distilled policy inside search.

## 3. 120 Hz kickoff optimization produces brittle timings under 60 FPS packets + jump-release confirmation

- **Hypothesis:** Optimizing parameterized speedflips in RocketSim at 120 Hz (`delay=0`, `skip=1`) against multiple neural opponents maximizes contested 50/50 territory (`ball_y` at `+4.5s`).
- **Result (mixed / live failure caught):**
  - In live RLBot v5 (60 FPS packets + packet-confirmed jump-release tracking), the offset spawns (`jump1=7, gap=6`) **won `9/10` kickoffs (`+833..+4361` uu, `0` goals conceded)**.
  - Meanwhile, diagonal (`jump1=3, gap=2`) and straight-back (`dodge=2, gap=4`) **failed `13/13` live (`0–13` instant `7.4–8.2s` goals conceded)** even though open play was **`7–4`**.
- **Takeaway:** Always optimize and validate scripted kickoffs inside the **real packet cadence** (60 FPS `gap=2`, both phase offsets, plus `gap=3` jitter and any jump-release confirmation logic) with packet-safe minimum button durations (`>=4` ticks).
