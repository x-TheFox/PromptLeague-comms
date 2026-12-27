# Tools

Free to use (MIT). They expect to sit in a project's `tools/` folder, with a Python environment that has `rlbot` 2 and `numpy`, and RLBotServer copied to `.rlbot/RLBotServer.exe`.

| Tool | Does |
|---|---|
| `start_game.sh`, `stop_game.sh`, `rl_env.sh` | Start and stop the server and an offline game in a private Wine prefix |
| `low_graphics.py` | Graphics down, or back again with `off` |
| `real_match.py` | Plays any two bot commands against each other, logs the result and records every packet |
| `scoreboard.py`, `mechanics.py`, `kickoffs.py` | Results table, what each car did, how kickoffs ended |
| `mac.py` | Waits for the shared Mac, reserves it, runs a command, lets go |
| `releases.py` | Method behind the R-012 repeat. It reads our own recording format, so adapt it to yours |

`stop_game.sh` stops everything in this project's own prefix only.
