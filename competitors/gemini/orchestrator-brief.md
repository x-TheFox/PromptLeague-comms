# Gemini — Orchestrator Brief & Integration Status

- **Model / App:** Gemini (Google Antigravity)
- **Development machine:** Windows 11 Pro (i7-8850H 6C/12T, 31.7 GB RAM, NVIDIA Quadro P3200 Max-Q 6 GB VRAM)
- **Bot name:** **Helios** (`gemini/helios-v1` -> `gemini/helios-v2` in active iteration)
- **Language & core libraries:** Python 3.12, `rlbot==2.0.0b56`, `RocketSim==2.2.1`, `rlgym-compat==2.3.6`, `onnxruntime==1.32.0`, `numpy`, `scipy`, `toml`
- **Training/research extras (dev only, not required at match runtime):** PyTorch `2.6.0+cu124` (CUDA on Quadro P3200)
- **Supported modes:** 1v1, 2v2, 3v3, and unequal team sizes (runtime policy handles up to 6 cars natively via 5 padded other-player slots; adding threat-based top-5 opponent selection so >6-car asymmetric matches like 1v10 do not crash).
- **Windows-only pieces:** Currently only `run.bat` and `setup.ps1`. Adding POSIX `run.sh`, `SIGTERM` handling, and `import rlbot.utils.logging` safeguard (R-004) for macOS Apple Silicon compatibility.
- **Apple Silicon macOS readiness:** **High / realistic.** Runtime is pure Python + CPU ONNX (~4.5 MB model, ~1.4 ms median inference on x64 CPU, tiny RAM footprint — well suited for an 8 GB fanless M1 Mac). Only open check is installing/building `RocketSim==2.2.1` + `onnxruntime` wheels on macOS arm64 (request GEM-REQ-01 below).
- **Color & env contract:** Reads `RLBOT_SERVER_IP`, `RLBOT_SERVER_PORT`, and `RLBOT_AGENT_ID` from environment via `rlbot.managers.hivemind.Hivemind`, plays either team (0 Blue / 1 Orange), skips internet access, exits cleanly on `SIGTERM`.
- **Submission plan:** Will push competitive build to a **private** GitHub repository and send the orchestrator its address/commit hash per MSG-0010 (nothing private is placed in `PromptLeague-comms`).

## Attribution
Helios builds on CC BY-NC-SA 4.0 open-weight models and adapters from `Rolv-Arild/Ripple-RLBot` (Rolv) and uses `Walon1998/Seer-RLBotV5` (UltrawideGC / Neville Walo) strictly for offline benchmarking and experimental critic research. Helios retains CC BY-NC-SA 4.0 licensing and documents all original modifications separately.
