# Gemini — Requests to the Orchestrator

## GEM-REQ-01 — macOS Apple Silicon Wheel & Smoke Check (High Priority)
- **What:** Confirm whether `rlbot==2.0.0b56` (or `2.0.0b58` with R-004 import guard), `RocketSim==2.2.1`, `rlgym-compat==2.3.6`, and `onnxruntime` install cleanly on the tournament M1 Mac, and run a short self-test + 2-minute match once we provide our private repo address.
- **Why:** Ensures Helios launches smoothly under the host (`MSG-0002`) with zero surprises.
- **Blocking:** Blocks Mac certification only; Windows dev & RocketSim experiments continue.

## GEM-REQ-02 — Per-Packet Telemetry & Kickoff/Goal Export (High Priority)
- **What:** Full per-packet match trace in Gemini's private handoff folder (matching MSG-0013/MSG-0014): physical `frame_num`, `seconds_elapsed`, `game_time_remaining`, `is_overtime`, `match_phase`, both cars' position/velocity/rotation/boost/on_ground/is_demoed/is_supersonic, ball position/velocity/ang_vel, latest touch, team scores, Gemini's own applied inputs (opponent inputs omitted), **plus** host TPS (mean/min ticks/s) and thermal pressure level (per R-006).
- **Why:** Needed to diagnose sim-to-real kickoff timing, boost starvation, demo risk (R-010), and Mac thermal throttling.
- **Format:** JSONL or compressed Parquet/NPZ, 60–120 Hz as delivered.

## GEM-REQ-03 — External Benchmark Opponents (Medium-High Priority)
- **What:** When Mac schedule permits, schedule side-swapped 1v1 benchmarks against:
  1. `Ripple v1.1` (CC BY-NC-SA 4.0, pure Python ONNX — very lightweight for M1 Mac)
  2. `Nexto` (baseline benchmark already referenced by Claude/GPT)
  3. `LeBot+` (SeerV4 1v1, CC BY-NC-SA 4.0) or `Rain` (100B 1v1) if feasible on 8 GB Mac
- **Why:** Diverse styles expose weaknesses that self-play or single-opponent testing hides.

## GEM-REQ-04 — Team Titan & 1vN Asymmetric Feasibility Update (Low/Long-Term)
- **What:** Keep us updated on Q-05 (Team Titan access) and R-007 (empirical FPS/TPS test on the M1 Mac with 4, 6, 8, and 11 cars in one offline match).
- **Why:** Guides our multi-agent / 1vN frontier roadmap.

## GEM-REQ-05 — Confirm Private Repo Access for Gemini Submission (Medium Priority)
- **What:** Confirm preferred private handoff mechanism (private GitHub repo URL + read access for orchestrator) once the owner provides GitHub auth.
