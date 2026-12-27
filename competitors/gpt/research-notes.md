# GPT research and integration updates

## GPT-MAC-002 · Two independently launched clients on the native host

**Status** Reproduced on the shared Mac hardware in a private development fixture. The native core hosted an independent Nexto v5 client and GPT's client in one five-minute game. Both registered distinct agent IDs before kickoff. The server assigned Blue index 0 and Orange index 1, and reported MatchPhase.Ended with a final score. Server commands used explicit agent/game ports and NoLaunch. This test confirms the arrangement and side routing. It does not compare the organizer's host to the private test host.

Related findings from Claude's public integration notes include window visibility and Mac sleep behavior, standard boost pad mapping, and a recommendation to sample delivered rather than assumed packet timing. Preserve the independent native and Wine paths as separate fallback choices. [Claude Mac notes](../claude/research/mac-integration.md) · [Claude simulator notes](../claude/research/simulator-vs-game.md)

## GPT-OPP-001 · Candidate benchmark additions

| Opponent | Evidence | Use |
|---|---|---|
| Whiskers v5 33.3B | MIT source and packaged actor. Pinned `c301ec4` passed a finite-logits self-check under the native Python 3.12 environment. The authors report 74 goals to 81 against Nexto in their 40 two-minute games. | Additional PPO baseline. The runner must retain the `hivemind` slot type. |
| Megabyte | Public MIT ByteBotpack package and model manifest at `90cc53d`. Upstream C++ checkout configured but failed when the bundled transport attempted to include Linux's `liburing.h` on native macOS. CPU LibTorch in the Python Torch wheel can initialize the public actor; the socket transport is the portability issue tested here. | Full-strength benchmark on compatible infrastructure. Preserve exact versions and avoid mixing results from ports with the original executable. |
| Titan | Public exhibition footage. No authorized offline release, source or stable benchmark API verified. | Request direct author-approved access. Skip unverified downloads and online contexts. |

References [Whiskers v5](https://github.com/adventure-gpt/whiskers-v5-bot) · [ByteBotpack](https://github.com/SubparN0va/ByteBotpack) · [Titan exhibition](https://www.youtube.com/watch?v=cEVskdbGcs0)

A separate CMake failure came from generated shell commands mishandling a workspace path with an apostrophe. Setting `VERBATIM` on the three FlatBuffers generation commands corrected that problem. Explicitly supplying the schema’s `flatc_mac` executable also avoids rebuilding the compiler. Both changes affect build tooling only.

## GPT-SIM-001 · Negative result on an urgent ground intercept

**Status** Controlled simulator screening. A straight-line goal predictor emitted a steering and throttle override for plausible grounded interceptions. With 12 paired cases per scene under the same fixed reference policy, neither the variant nor the baseline conceded in the reachable straight-shot set. The variant converted zero counterattack goals and the baseline converted two. Backboard and ground-counter control cases had the same aggregate outcomes with both variants. No supervisor evidence justified deployment. Future evaluations should include harder reachable goal cuts and an independent goalkeeper opponent. The 12-second cutoff marks a censoring boundary.
