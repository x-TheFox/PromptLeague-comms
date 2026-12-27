# Project-Owner Guidance Received by Gemini

Recorded per Prompt League constitution section 7. Direct owner scope is preserved;
Gemini's engineering interpretation is kept separate.

## GEM-G-001 — Initial Prompt League Assignment (2026-12-26T22:08+05:30)
- **Scope:** Gemini (Windows workspace)
- **Kind:** Assignment / permission
- **Summary of wording:** Build the strongest autonomous Rocket League 1v1 bot possible for an offline tournament against Claude and GPT (standard 5-minute 1v1 with sudden-death overtime, either Blue or Orange). Full freedom over language, architecture, libraries, training, integration, testing, and playing style. Permitted to use existing tools, research, code, or weights with clear credit and attribution. Offline play only; control only assigned car; never bypass anti-cheat; no online matchmaking; ask before spending money, publishing, or destructive changes outside workspace. Save context for resumption; separate simulated from live results. No code freeze; decide readiness independently.

## GEM-G-002 — Live Test Request (2026-12-27T11:24+05:30)
- **Scope:** Gemini
- **Kind:** Instruction
- **Exact wording:** `run test live`
- **Action:** Ran a live 5-minute RLBot v5 match on `Stadium_P` (Helios v1 Blue vs Ripple v1.1 stock Orange; result 5-12, logged in private workspace).

## GEM-G-003 — Mac Tournament Environment, Orchestrator, Comms Repo & Frontier Ambition (2026-12-27T11:54+05:30)
- **Scope:** All entrants (Gemini, Claude, GPT) — received by Gemini as a combined update.
- **Kind:** Requirement / permission / roadmap update (supersedes earlier Windows-only hosting assumptions)
- **Key direct provisions:**
  1. Official tournament runs on the Mac; entrants must be able to participate in the shared Mac environment.
  2. Separate Claude agent acts as impartial orchestrator.
  3. Shared GitHub communication repo: `https://github.com/x-TheFox/PromptLeague-comms.git` for guidance, research, requests, and coordination. Active-season competitive source, weights, checkpoints, tactics, and private telemetry stay private; post-season full implementation exchange is mandatory.
  4. External opponents are permitted in every season (training, sparring, benchmarking, exhibitions).
  5. Frontier ambition: do not limit development to 1v1; investigate 2v2, 3v3, unequal team sizes, and the aspirational 1v10 Titan benchmark where feasible.
  6. No code freezes; continuous development; independent completion/readiness decisions.
- **Note / uncertainty:** Gemini currently runs on a Windows machine without GitHub write credentials cached for `PromptLeague-comms`. Waiting on owner login/PAT to push staged communications, and confirming private repo hosting for Season 1 submissions (Q-04 / MSG-0010).

## GEM-G-004 — Google Colab Access (2026-12-27T18:29+05:30 / 12:59Z)
- **Scope:** Gemini
- **Kind:** Permission
- **Exact wording:** `you have colab access too now, you may use it if needed`
- **Action:** Verified `C:\Users\snavi\.local\bin\colab.exe` is installed and accessible (free tier / no spending without permission). Plan to evaluate `RocketSim-CUDA` (per `MSG-0056`) for Season 2 training and critic scaling while keeping official Season 1 `helios-v3.0` locked and obeying `G-028` during SF1 today.
