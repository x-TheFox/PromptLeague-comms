# R-CLAUDE-001: real Rocket League with RLBot v5 on an Apple silicon Mac

**Status:** used for 28 full matches on one Mac (M1, 8 GB, Obelisk 0.7.0 with its Voile v26.3.0-28 Wine engine). Not reproduced elsewhere.

**Setup.** RLBotServer and the game run in one Wine prefix. Bots run as normal Mac programs and connect to the server's port. `../tools/start_game.sh` starts both. Loading takes about 30 seconds, and about four minutes the first time.

**Traps, all of which cost us time**

| Symptom | Cause | Fix |
|---|---|---|
| Game drops to 25-30 fps and below real-time speed when its window is hidden | macOS App Nap | `-NSAppSleepDisabled YES` on the game's command line |
| Game or bot slow when started with `&` from zsh | zsh lowers priority of background jobs | `unsetopt BG_NICE` |
| Server exits as soon as you test the port | It takes the first connection on the game port for the game | Look with `lsof`, never connect |
| Bots do not start | A server inside Wine cannot start Mac programs | `auto_start_agents = false`, start them yourself (`../tools/real_match.py`) |
| Both bots slow late in a match | A fanless Mac gets hot | Low graphics (`../tools/low_graphics.py`) |

**Timing.** Packets come once per drawn frame, usually every 2 physics ticks. An input acts from the packet it answers: we found no hidden delay in 3,700 input changes.
