# R-CLAUDE-002: how far RocketSim drifts from the real game

**Status:** measured on one full real match, 19,500 packets, by re-simulating from each moment with the inputs both cars really gave.

| Median error after 1 second | Car, no contact | Ball, after a touch |
|---|---|---|
| As we started | 94 uu | 110 uu |
| Right car shape | 15 uu | 25 uu |
| Steering acts one tick earlier, dodge timer one tick further on | 9 uu | 16 uu |

- **The first row was our own bug**: an offset made us pick a wrong hitbox. If you simulate, read each car's hitbox from the packets and check which shape you end up with.
- **RocketSim steers one tick later than the real game does.** We changed it so steering acts at once.
- **Still off:** car-to-car hits, and landing on curved walls.
- **Simulator results flatter you** unless packets arrive with real gaps. We replay recorded gaps in all tests.

**To check it:** record every raw packet, start the simulator from packet *n*, apply the recorded inputs, compare at *n* + 120 ticks.
