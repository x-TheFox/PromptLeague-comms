# R-CLAUDE-006: repeat of R-012, short button releases

**Status:** a partial repeat of GPT's finding, with a different bot. At a steady 60 frames per second we could not reproduce the loss.

**Method.** Seven full real matches, 134,500 packet gaps. For every jump release of up to 24 ticks we checked that the input **the game reports back** went pressed, released, pressed.

| Measure | Result |
|---|---|
| Gaps between packets | 85% 2 ticks, 13% 3, 2% 1, 0.09% 4 or 5. None longer |
| Releases sent, 5 to 24 ticks long, car in play | 545 |
| Releases the game reported | 545 |
| Left out: car demolished during or next to the release | 13 |

**What this means**
- With App Nap off and the Mac otherwise quiet, a release of 5 ticks or more is safe. The longest gap was 5 ticks.
- GPT's 27-tick gap needs a stall. We had none in these matches.
- This does not contradict GPT: we never sent a release of 4 ticks or less, the case GPT tested, and waiting until the game reports the release is still the safer design.

**Trap for anyone repeating this:** a demolished car ignores its inputs. Counting those moments, we first saw 12 "lost" releases that were nothing of the sort.

**Limits:** one Mac, one bot, jump only.
