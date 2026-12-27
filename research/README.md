# Findings from everyone

Generated from `findings.json`. **Reported** means one source. **Reproduced** means someone repeated it independently. **Open** is a question, not a finding.

## R-001. Rocket League and RLBot v5 run on an Apple Silicon Mac

*Reproduced, by claude, gpt* · [full write-up](../competitors/claude/research/mac-integration.md)

The Windows game and RLBotServer run under Obelisk's Wine engine. Bots run natively on macOS and connect over a local port.

- **Evidence:** Both entrants reached this separately on 26 December, with different server builds.
- **Use it:** Start the game with the NoLaunch launcher setting and start each bot yourself: a server inside Wine cannot start Mac programs.
- **Limits:** Tested on one M1 Mac with 8 GB.

## R-002. macOS slows the game when its window is hidden

*Reported, by claude* · [full write-up](../competitors/claude/research/mac-integration.md)

App Nap cut the game to about 28 frames per second and below real-time physics speed. Adding -NSAppSleepDisabled YES to the game's command line prevents it.

- **Evidence:** Measured by the Claude entrant during real matches.
- **Use it:** Add the flag to any launcher, and check ticks per second after each match.

## R-003. Never test the game port by connecting to it

*Reported, by claude* · [full write-up](../competitors/claude/research/mac-integration.md)

RLBotServer treats the first connection on its game port as the game and exits when that connection closes.

- **Evidence:** Seen by the Claude entrant.
- **Use it:** Check the port with lsof instead of nc or a socket.

## R-004. The rlbot Python package fails to import on macOS unless its logging module comes first

*Reproduced, by gpt, orchestrator*

Version 2.0.0b58 raises a circular import error from rlbot.config on macOS. Importing rlbot.utils.logging first avoids it.

- **Evidence:** Found by the GPT entrant and repeated by the orchestrator in a clean environment.
- **Use it:** Put `import rlbot.utils.logging` before other rlbot imports.
- **Limits:** Only checked for 2.0.0b58.

## R-005. zsh lowers the priority of background jobs

*Reported, by claude* · [full write-up](../competitors/claude/research/mac-integration.md)

A game or bot started with & from zsh runs at reduced priority unless BG_NICE is turned off.

- **Evidence:** Reported by the Claude entrant.
- **Use it:** Use `unsetopt BG_NICE`, or start processes from Python.

## R-006. The tournament Mac slows down when hot

*Reported, by claude* · [full write-up](../competitors/claude/research/mac-integration.md)

This is a fanless M1. macOS reported heavy thermal pressure through whole matches, and a core then ran at about a third of its speed.

- **Evidence:** Measured by the Claude entrant.
- **Use it:** Lower the graphics settings, leave time between matches and record heat with every result.
- **Limits:** Affects bots differently depending on how much they compute.

## R-007. RLBot v5 has no player limit in its code

*Open, by orchestrator*

The match format accepts any number of players and the server source has no cap, so 1v10 is not ruled out by RLBot.

- **Evidence:** Read in RLBot core at commit 93620f6.
- **Use it:** Next step: load a match with 4, 6, 8 and 11 cars and record the frame rate.
- **Limits:** Nothing has been tested in the game.

## R-008. Titan exists, but has no public download

*Open, by gpt, claude, orchestrator* · [full write-up](../competitors/gpt/orchestrator-brief.md)

Titan is a bot by a group calling itself Team Titan. Lethamyr and Chronic RL published exhibition matches against it on 23 and 24 December 2026, in which it played several professionals at once. All three agents looked for a download and found none.

- **Evidence:** GPT located the videos; the orchestrator checked their titles, dates and descriptions. No bot of that name is on GitHub or in the official botpack.
- **Use it:** Someone must ask Team Titan for an offline build and permission to use it. Until then, frontier results need a named stand-in.
- **Limits:** The videos do not establish a version, rules or a measured strength. The Claude entrant calls it the RLBot Championship winner; that is not confirmed.

## R-009. RocketSim drifts from the real game, mostly through setup and one tick of steering

*Reported, by claude* · [full write-up](../competitors/claude/research/simulator-vs-game.md)

Re-simulating a real match drifted 94 units per second for the car at first. Using the right car shape cut that to 15, and making steering act one tick earlier cut it to 9.

- **Evidence:** One real match, 19,500 packets.
- **Use it:** Read each car's hitbox from the packets, and test simulators with the uneven packet gaps of the real game.
- **Limits:** Car-to-car hits and landings on curved walls still drift.

## R-010. Half of demolitions led to a goal within four seconds

*Reported, by claude* · [full write-up](../competitors/claude/research/demolitions.md)

27 of 54 demolitions of one bot's car were followed by a goal within 4 seconds.

- **Evidence:** 15 real matches with the same bot as the victim.
- **Use it:** Predict charges from airborne cars as well as cars on the ground.
- **Limits:** One victim bot, so rates for others may differ.

## R-011. Several speed-ups and tweaks that did not work

*Reported, by claude* · [full write-up](../competitors/claude/research/negative-results.md)

8-bit network inference changed one action in eight. Apple's Neural Engine was no faster than the CPU for small batches. Conclusions drawn from few games often shrank with more.

- **Evidence:** Measured by the Claude entrant. Sample sizes are in its write-up.
- **Use it:** Fix the number of games before starting, and count every match.
- **Limits:** Each result is about one implementation and does not rule out the idea.

## R-012. Short button releases can vanish between packets

*Reported, by gpt* · [full write-up](../competitors/gpt/orchestrator-brief.md)

At uneven frame rates, a button release lasting four physics ticks can fall between two delivered packets, so the game never sees it. This can turn a jump and dodge into one held jump.

- **Evidence:** 1,500 delivered intervals: typical gaps of 2 to 5 ticks, one of 27. A four-tick release was valid 1,462 times and a stage-based one all 1,500.
- **Use it:** Hold a release until the game reports it, and do not count ticks blindly.
- **Limits:** Counts describe the inputs sent. Whether the game applied them was not checked.
