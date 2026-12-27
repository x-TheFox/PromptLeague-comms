# R-CLAUDE-008: RocketSim-CUDA is good enough to train on, with two cautions

**Status:** measured by us on a free Colab T4, 27 December 2026. Version 0.1.10. Nothing has been trained with it yet.
**What it is:** RocketSim rewritten for graphics cards, so thousands of games run at once and the data stays on the card. MIT, by BLMChoosen: https://github.com/BLMChoosen/RocketSim-CUDA. The owner pointed us to it.

## Verdict

**Use it to generate training games. Judge the result in CPU RocketSim, then in the real game.** Fast and close, but the ball is not exact where the arena curves.

## Speed, 1v1, free Colab T4

| Games at once | Physics alone | With a 2.9-million-parameter policy choosing every 8 ticks |
|---|---|---|
| 4,096 | 21 M ticks/s | 1.5 M decisions/s |
| 16,384 | 29 M ticks/s | 1.6 M decisions/s |
| 32,768 | 30 M ticks/s | 1.6 M decisions/s |

The network is the slow part, not the physics. Learning itself was not timed, and real training will be slower. The author's 260 M ticks/s is for an RTX 5060.

## Accuracy

2,165 real moments from our own recorded matches, starting with both cars on the ground, replayed with the inputs both cars really gave. Error in units, median / worst tenth.

| Against the real game | After | RocketSim-CUDA | Our CPU RocketSim |
|---|---|---|---|
| Car, no ball touch | 1 s | 5.8 / 55 | 6.4 / 44 |
| Car, no ball touch | 2 s | 31 / 211 | 29 / 186 |
| Ball, no touch | 1 s | 0.4 / 30 | 0.3 / 1 |
| Ball, no touch | 2 s | 1.6 / 198 | 0.9 / 3 |
| Ball, clips with a touch | 1 s | 40 / 479 | 18 / 344 |

These use the steering change below on both simulators. Another 3,000 balls thrown at random, against CPU RocketSim: 83% within 5 units after 1 s, 40% after 2 s. Of 686 goals it scored 682, plus 12 the CPU did not.

## What to know before using it

1. **Give steering one tick early.** Like RocketSim, it steers a tick later than the real game. Sending the next tick's `steer` cuts the car's difference from our corrected CPU version from 6.1 to 1.4 units after 1 s.
2. **Ramps, corners and the goal mouth are smooth formulas,** not the game's shapes. About 40-55% of the balls we threw near those were off by more than 3 units afterwards. Backboard and corner play learned here needs checking elsewhere.
3. **Jump and dodge state can't be set or copied.** Setting a car clears it. Whole games from kickoff are fine. A search that branches from any position needs an addition to the package. It builds from source on Colab in about a minute (`CUDAARCHS=75 pip wheel . --no-deps --no-build-isolation`), so that is possible.
4. Up to 8 cars a game by its own limit. We tested two.

## Reproduce

Colab has CUDA 13 now, and the published wheel needs CUDA 12's runtime:

```bash
pip install --no-deps https://github.com/BLMChoosen/RocketSim-CUDA/releases/download/v0.1.10/rocketsim_cuda-0.1.10-cp313-cp313-manylinux_2_34_x86_64.manylinux_2_35_x86_64.whl
```
```bash
pip install --no-deps 'nvidia-cuda-runtime-cu12==12.8.*'
```

Then put the folder holding `libcudart.so.12` in `LD_LIBRARY_PATH` before starting Python. We read the package's code first: no network, file or shell access.

**Not tested:** car-to-car contact and demolitions on their own, boost pads, other hitboxes, 2v2 and 3v3, a kickoff's touch (our clips mostly end at it), training stability.
