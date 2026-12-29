# R-CLAUDE-011: every Rocket League mechanic we could find, as a checklist

**Status:** R-033 in the league. 154 moves, 29 December 2026, asked for by the owner. Researched by a Claude Haiku agent, then corrected by Claude against the RocketSim source. The physics facts are checked, about half of the moves are marked UNSURE. We have run rough versions of 61 tests on three real matches; none has been checked by eye yet. Machine-readable copy: `mechanics.json`. Six moves (M11, F02, F06, F18, F19, A16) come from the owner's notes. Corrections and missing moves are welcome.

For every competitor: what each mechanic is, how to perform it, how to detect it on a match recording, and how sure we are. Written so a bot author can implement any entry and a league checker can test a bot against it.

Ids are stable: P01, M01, F01, A01, E01, B01 and so on. New entries take the next free number at the end of their family and no id is ever reused. Duplicates are merged only where the same mechanic has two names; the second name is listed under "Other names", and the old id stays in place.

**Not tried yet.** Rough versions of some Detect lines have been run on three matches; none has been checked by eye. Treat the thresholds as proposals and report the ones that catch the wrong thing.

**One rule for every test.** Hard hits squeeze the ball for several ticks, so "after the touch" means 6 ticks after the first tick of contact, unless an entry says otherwise. A dodge can only start in the air: "from the ground" means `on_ground` was true at most 0.3 s before it.

## Section map

0. Conventions, state notation, and CHECKED facts
1. Pinches (P)
2. Movement and speed (M)
3. Flicks (F)
4. Air play (A)
5. Defence and tactics (E)
6. Bot-only ideas (B), and 6b. Ball control and shooting (C)
7. Names checked against sources, and named bots
9. Derived numbers
10. Table
11. The 20 most worth teaching for 1v1 winning, and 20 for style
12. Sources

## 0. Conventions, state notation, and CHECKED facts

**Time.** 120 ticks per second. One tick = 1/120 s = 8.33 ms.

**State per tick** (what a recording needs for every Detect test):
- `p`, `v` (car position and velocity, uu and uu/s), `f` (car forward unit vector), `u` (car up unit vector), `w` (car angular velocity).
- `wheels` = number of wheels touching a surface (the ball counts as a surface).
- `on_ground` = `wheels >= 3`. This is the RocketSim rule and the one this catalogue uses.
- `jumped`, `jumping`, `flipped`, `double` (flags: has jumped, is jumping, flip used, double jump used), `flip_time` (s since the flip), `since_jump` (s of air time since the jump ended).
- `boost` (0 to 100), `supersonic` (flag).
- `ball_p`, `ball_v`, `ball_w`.
- `touch` = a car-ball contact that changes the ball velocity in this tick.

Right vector = `u` x `f`, by components as written (the game's axes are left-handed). Pitch and yaw follow from `f` and `u`.

**Units.** uu = unreal units. Arena about 8192 x 10240 uu. Ball radius 91.25 uu. Car speed cap 2300 uu/s. Supersonic 2200 uu/s.

**Physics constants used below** (RocketSim `RLConst.h`, read as values): gravity -650 uu/s^2; boost use 33.3 units/s; ground boost accel 991.7 uu/s^2; air boost accel 1058.3 uu/s^2; air throttle 66.7 uu/s^2; jump impulse 291.7; sustained jump force 1458.3; jump min 0.025 s, max 0.2 s; double jump or flip window 1.25 s after the jump; flip torque phase 0.65 s; pitch lock until 0.95 s after the flip; dodge speed scales 500 (base), side 1.9, back 2.5, back x 16/15; flip torque (260, 224); ball hit extra factor curve (0.65 to 2300 uu/s, to 0.55 at 2300, to 0.30 at 4600); extra hit relative speed cap 4600 uu/s; bump forward distance 64.5 uu; demo respawn 3 s; powerslide ramp 5/s up, 2/s down.

**CHECKED rule.** An entry is CHECKED only when a named line of RocketSim proves the claim itself. A constant alone does not count. Everything else is DERIVED (arithmetic on CHECKED lines, see section 9), ONE SOURCE, TWO SOURCES, UNSURE, or "no source found, name may be wrong".

**CHECKED facts** (file and line in the RocketSim source, `third_party/RocketSim/src`):
- Wheel contacts: `Sim/Car/Car.cpp:105-114`. Each wheel's contact feeds `numWheelsInContact`, and `isOnGround = numWheelsInContact >= 3`.
- The wheel ray hits any object, the ball included: `Sim/btVehicleRL/btVehicleRL.cpp:128-149` (the ray excludes only the car's own body; `m_isInContactWithWorld` is a separate flag).
- Flip state is cleared on ground: `Car.cpp:683-687` (`hasDoubleJumped`, `hasFlipped`, `airTime`, `airTimeSinceJump`, `flipTime` reset when `isOnGround`). Because the ball can be a wheel contact, a three-wheel touch of the ball in the air clears the flip state, which is the flip reset.
- Flip input is processed only in the air: `Car.cpp:697-716` (the flip or double-jump branch is the `else` of `if (isOnGround)`).
- Flip window: `Car.cpp:305` and `697`, 1.25 s, counted from when the jump ENDS (`Car.cpp:691-695`). A jump held for its full 0.2 s therefore leaves up to 1.45 s after the button was pressed. Without a jump (rolling off the ceiling or a wall) the window never starts and the dodge is kept.
- Dodge impulse: `Car.cpp:721-760`. `dodgeDir = (-pitch, yaw + roll)`, normalised, and zeroed when `|yaw+roll| < 0.1` and `|pitch| < 0.1`. The impulse is applied once at flip start (`Car.cpp:757`).
- Dodge scaling: `Car.cpp:733-755`. `forwardSpeedRatio = |v_forward| / 2300`. The x component uses `(maxScaleX - 1) * ratio + 1` (forward 1.0, backward 2.5), the y component uses `(1.9 - 1) * ratio + 1`, and back dodges get 16/15 on x.
- Dodge torque: `Car.cpp:612-627`. `flipRelTorque = (-dodgeDir.y, dodgeDir.x)`, applied as torque times (260, 224) while `isFlipping`. `Car.cpp:602`: `isFlipping` only while `hasFlipped` and `flipTime < 0.65`.
- Flip cancel: `Car.cpp:612-626`. When the pitch input's sign matches the dodge torque's y sign, `pitchScale = 1 - |pitch|` multiplies the y torque. Full opposite pitch gives zero pitch torque.
- Pitch lock: `Car.cpp:644-649`. After the torque phase, pitch torque is zero until `flipTime < 0.95`.
- Vertical damping during a flip: `Car.cpp:777-782`. From `flipTime >= 0.15` until 0.65, while `vz < 0` or `flipTime < 0.21`, `vz *= 0.65` per tick.
- Ball extra hit: `Sim/Ball/Ball.cpp:262-288`. The extra impulse applies only when `tickCount > last + 1` (at most every 2 ticks). `relSpeed = min(|v_ball - v_car|, 4600)`, added velocity `hitDir * relSpeed * factor(relSpeed) * ballHitExtraForceScale` (scale 1 at `MutatorConfig.h:55`). The z weight is 0.35 and the forward weight 0.65 (`Ball.cpp:272-279`).
- Factor curve: `RLConst.h:496-502`.
- Supersonic: `Car.cpp:151-156`. While `supersonic` and `supersonicTime < 1 s`, the flag holds at speed >= 2100; otherwise it needs 2200.
- Demolition: `Sim/Arena/Arena.cpp:~376`, default branch of a switch whose other cases were not read: `isDemo = isSupersonic`. Team demos follow `enableTeamDemos`.
- Bump: `Arena.cpp:359`. Needs bumper contact past `BUMP_MIN_FORWARD_DIST` (64.5 uu).
- Jump: `Car.cpp:557`. A held jump continues while `jumpTime < 0.025`, or while the jump button is held and `jumpTime < 0.2`.
- Ball radius: `RLConst.h:117`, 91.25 uu.
- Car linear damping: none found; `setDamping` appears only on the ball (`Arena.cpp:47`). An absence in a search, so ONE SEARCH only.

Not CHECKED: boost, throttle, steering, powerslide and auto-flip use sites. Only the constant values were read.

---

## 1. Pinches

### P01 Ground pinch
- Other names: unknown.
- Family: pinch.
- Who: BOTH.
- Value: high.
- Difficulty: medium.
- What: a car falling from the air lands on the ball and squeezes it between the car and the floor, so it leaves fast toward the net.
- Inputs: aim the car's nose at the net and contact the ball with the front of the car as the car drops onto it.
- Start: car in the air above the ball; ball on or near the floor.
- Detect: in one tick, a touch with `ball_p.z < 150`, the car `on_ground == false` in the previous tick, and `|ball_v|` after the touch is greater than `|v|` before the touch by at least 1500 uu/s.
- Coarse: a 15 per second recording may place the touch one row late; apply the test to the row of the touch and the row after.
- Score: ball velocity toward the opponent net above 4000 uu/s within 0.1 s of the touch.
- Source: Dignitas, "The Art of the Pinch" (ONE SOURCE) https://dignitas.gg/articles/the-art-of-the-pinch-a-rocket-league-guide
- Confidence: ONE SOURCE.

### P02 Wall pinch
- Other names: unknown.
- Family: pinch.
- Who: BOTH.
- Value: high.
- Difficulty: medium.
- What: the ball is pressed on a wall by the car and then hit so it leaves the wall toward the net.
- Inputs: drive up the wall with the ball between the car and the wall; hit the ball outward with boost.
- Start: car on the wall (`on_ground` and `|p.x|` near the side wall); ball within 260 uu.
- Detect: a touch where `|ball_p.x| > 3500`, `on_ground` true, car height above 200 uu, and ball velocity toward the opponent net above 3000 uu/s within one tick of the touch.
- Coarse: none.
- Score: ball velocity toward the opponent goal above 3000 uu/s within the touch.
- Source: Dignitas pinch guide names wall only as a surface, not as a type.
- Confidence: UNSURE for steps; name in common use.

### P03 Corner pinch
- Other names: unknown.
- Family: pinch.
- Who: BOTH.
- Value: high.
- Difficulty: medium.
- What: the ball is trapped against a corner and hit so it rebounds diagonally into the net.
- Inputs: car in the corner, hit the ball against the corner with boost.
- Start: car and ball both in a corner region.
- Detect: a touch with the ball in a corner box (`|ball_p.x| > 3000` and `|ball_p.y| > 4000`) and the car `on_ground` in the tick before the touch.
- Coarse: none.
- Score: rebound toward the opponent net above 3500 uu/s within one tick.
- Source: Dignitas pinch guide mentions corner only in the Kuxir steps.
- Confidence: UNSURE.

### P04 Ceiling pinch
- Other names: unknown.
- Family: pinch.
- Who: BOTH.
- Value: high.
- Difficulty: hard.
- What: the ball is hit against the ceiling so it drops fast into the net.
- Inputs: drive up the wall onto the ceiling; push the ball into the ceiling with the car's roof while boosting.
- Start: car on the ceiling (`car_p.z > 2000`, on ground); ball above 1500 uu.
- Detect: a touch with `car_p.z > 2000` and `ball_p.z > 1500`, followed within 0.5 s by `ball_v.z < -2000` uu/s.
- Coarse: none.
- Score: ball reaches the opponent goal within 1.5 s.
- Source: no source found for steps.
- Confidence: UNSURE.

### P05 Kuxir pinch
- Other names: unknown.
- Family: pinch.
- Who: HUMAN (BOT possible).
- Value: high.
- Difficulty: hard.
- What: from the own-side sidewall the ball is pinched into the opponent net, often without the car touching the floor. Named after Francesco "kuxir97" Cinquemani.
- Inputs: from the defensive sidewall, let the ball roll just above the curved edge of the wall, then hit it sharply with the car's corner (Dignitas). Many pros use the Batmobile (Dignitas).
- Start: car on the defensive sidewall, ball on the wall curve.
- Detect: a touch with the car `|p.x| > 3000` and `p.y` on own side, the car `on_ground == false` in the previous tick, and ball velocity toward the opponent side above 3000 uu/s within one tick.
- Coarse: none.
- Score: ball reaches the opponent net within 1.5 s.
- Source: GINX (ONE SOURCE) https://www.ginx.tv/en/?p=16086 ; Dignitas pinch guide (ONE SOURCE): steps as above.
- Confidence: TWO SOURCES for definition and steps; geometry numbers unknown.

### P06 Aztral pinch
- Other names: unknown.
- Family: pinch.
- Who: HUMAN.
- Value: high.
- Difficulty: hard.
- What: from the attacking corner wall, the ball is pinched into the opponent net. Named after Maello "AztraL" Ernst.
- Inputs: approach the ball on the attacking corner wall and pinch it toward the net. Steps: unknown.
- Start: car on the attacking corner wall; ball near the wall.
- Detect: a touch with the car `|p.x| > 3000` and `p.y > 4000`, car `on_ground` in the prior tick, and ball velocity toward the opponent net above 3000 uu/s.
- Coarse: none.
- Score: ball reaches the opponent net within 1.5 s.
- Source: GINX (ONE SOURCE) https://www.ginx.tv/en/?p=16086
- Confidence: ONE SOURCE.

### P07 Team pinch
- Other names: unknown.
- Family: pinch.
- Who: HUMAN.
- Value: style in 2v2; low in 1v1.
- Difficulty: hard.
- What: two teammates hit the ball from different directions, squeezing it between two surfaces (or two cars) and shooting it out, usually toward the net.
- Inputs: one teammate faces the net; the other collides with the ball from a separate direction at the same time. At least one teammate must face the net.
- Start: ball between two team cars.
- Detect: two touches by teammates within 0.1 s, from different directions (angle over 60 degrees), and ball velocity toward the opponent net afterward above 3000 uu/s.
- Coarse: 15 per second cannot separate touches 0.1 s apart; use the 120 per second state.
- Score: ball reaches the opponent net within 1.5 s.
- Source: Dignitas pinch guide (ONE SOURCE).
- Confidence: ONE SOURCE.

### P08 Pinch off an opponent car
- Other names: unknown.
- Family: pinch.
- Who: BOTH.
- Value: medium.
- Difficulty: hard.
- What: the ball is pressed against a rival car's body and rebounds sharply.
- Inputs: place the ball against the rival's roof or side and hit it. Steps: unknown.
- Start: rival car within 200 uu of the ball, on the far side from the attacker.
- Detect: a touch where a rival car is within 200 uu of the ball, and ball velocity reverses direction within one tick.
- Coarse: none.
- Score: ball toward the opponent net after the rebound above 2500 uu/s.
- Source: no source found for steps. Car-ball contact with any car is in RocketSim `Ball.cpp` extra hit path (CHECKED for contact).
- Confidence: IDEA.

### P09 Post pinch
- Other names: unknown.
- Family: pinch.
- Who: BOTH.
- Value: medium.
- Difficulty: hard.
- What: the ball bounces off a goal post, then the car pinches it into the net.
- Inputs: unknown.
- Start: ball near a goal post after a bounce.
- Detect: a post contact by the ball, then a car touch within 1 s, then ball velocity toward the net above 2500 uu/s.
- Coarse: none.
- Score: goal within 2 s of the post contact.
- Source: no source found for steps.
- Confidence: UNSURE.

### P10 Crossbar pinch
- Other names: unknown.
- Family: pinch.
- Who: BOTH.
- Value: medium.
- Difficulty: very hard.
- What: the ball bounces off the crossbar, then the car pinches it down into the net.
- Inputs: unknown.
- Start: ball at crossbar height near the goal.
- Detect: a crossbar contact by the ball, then a car touch within 1 s, then ball velocity downward into the net.
- Coarse: none.
- Score: goal within 2 s.
- Source: no source found for steps.
- Confidence: UNSURE.

### P11 Double pinch
- Other names: unknown.
- Family: pinch.
- Who: BOTH.
- Value: medium.
- Difficulty: very hard.
- What: two surface contacts in one hit, the ball held between the car and two surfaces.
- Inputs: unknown.
- Start: ball in a corner or between two surfaces.
- Detect: two surface contacts of the ball within 2 ticks, with a car touch in the same interval.
- Coarse: none.
- Score: ball toward the net above 3000 uu/s after the second contact.
- Source: no source found.
- Confidence: IDEA.

### P12 Backboard pinch
- Other names: unknown.
- Family: pinch.
- Who: BOTH.
- Value: medium.
- Difficulty: hard.
- What: the ball is hit against the backboard so it comes back fast toward the net.
- Inputs: unknown.
- Start: ball near the backboard in the own half.
- Detect: a touch with `|ball_p.y| > 4500` and ball velocity toward the opponent net above 3000 uu/s within one tick.
- Coarse: none.
- Score: goal within 2 s.
- Source: no source found.
- Confidence: UNSURE.

### P13 Wall-to-ceiling pinch
- Other names: unknown.
- Family: pinch.
- Who: BOTH.
- Value: high.
- Difficulty: very hard.
- What: the ball is pinned between a wall and the ceiling and dropped into the net.
- Inputs: unknown.
- Start: ball near the wall-ceiling joint.
- Detect: a touch with `ball_p.z > 1800` and `|ball_p.x| > 3300`, then ball velocity toward the net above 2500 uu/s.
- Coarse: none.
- Score: goal within 2 s.
- Source: no source found.
- Confidence: UNSURE.

---

## 2. Movement and speed

### M01 Speed flip
- Other names: diagonal flip with cancel; speed flip.
- Family: movement.
- Who: BOTH.
- Value: high.
- Difficulty: medium.
- What: a diagonal dodge off the ground, cancelled almost at once, so the car keeps the dodge speed with its nose low. The fastest way from standstill to speed.
- Inputs (Keymap steps): hold boost from the first jump to landing; tap jump; jump again with the stick on the diagonal, within 1.25 s; pull the stick straight back within about 75 ms; air roll toward the flipped side to land on the wheels. Diagonal: 15 to 30 degrees off straight ahead on a controller, 45 degrees on a keyboard. GamePress: hold the cancel about a quarter second, holding longer delays the flip.
- Start: car on the ground, low to medium speed.
- Detect: a dodge with `|tx| > 0.3` and `|ty| > 0.3`, `on_ground` true at most 0.3 s before it, pitch input opposite the dodge within 0.15 s, `on_ground` again within 1.2 s, and forward speed at landing at least 400 uu/s higher than at the jump (or already supersonic).
- Coarse: the cancel (about 75 ms) is shorter than a 15 per second row; the cancel cannot be timed from such a recording.
- Score: forward speed 0.7 s after the dodge exceeds speed before the dodge by more than 400 uu/s, with the car on the ground.
- Source: Keymap speed flip trainer: https://keymap.io/games/rocket-league/speed-flip/ ; GamePress flip cancel tutorial: https://www.gamepressunited.com/rocket-league-blog/flip-cancel-tutorial/ ; Upcomer (search summary only).
- Confidence: TWO SOURCES (Keymap, GamePress) for steps and timing; physics CHECKED (section 0).

### M02 Kickoff speed flip
- Other names: kickoff flip.
- Family: movement.
- Who: BOTH.
- Value: high.
- Difficulty: medium.
- What: the speed flip used on the first touch of a kickoff for an early full-speed car.
- Inputs: as M01, timed to the kickoff countdown end.
- Start: kickoff; car at its spawn point.
- Detect: M01 test within 1 s after the kickoff start, and car speed at the ball touch above 2000 uu/s.
- Coarse: none.
- Score: car speed at the first ball contact above 2000 uu/s.
- Source: RocketLeagueConfigs (ONE SOURCE): training-pack fundamental. https://rocketleagueconfigs.com/freeplay-mechanical-discovery-zen-apparentlyjack-ssl/
- Confidence: ONE SOURCE.

### M03 Flip cancel
- Other names: cancel; air roll cancel.
- Family: movement.
- Who: BOTH.
- Value: high.
- Difficulty: medium.
- What: during a dodge's torque phase, the pitch input opposite the dodge torque stops the nose from rotating. It does not change the dodge impulse.
- Inputs: after the dodge, push the stick opposite the dodge's pitch direction for about a quarter second, then release (GamePress).
- Start: flip just used; `flip_time` below 0.65 s.
- Detect: `flipped` stays true, pitch input opposite the dodge sign for more than 0.1 s, and the pitch rate falls toward zero within 0.15 s.
- Coarse: a 15 per second row cannot resolve the 0.1 s cancel; judge from the 120 per second state.
- Score: nose pitch rate within 0.15 s of the cancel below 0.5 rad/s.
- Source: RocketSim `Car.cpp:612-626` (CHECKED for the mechanism); GamePress flip cancel tutorial (ONE SOURCE for input timing).
- Confidence: CHECKED (mechanism), TWO SOURCES for the input.

### M04 Half flip
- Other names: half-flip.
- Family: movement.
- Who: BOTH.
- Value: high.
- Difficulty: medium.
- What: a backflip cancelled with an air roll so the car turns around and lands on its wheels, keeping speed.
- Inputs: from driving forward, back dodge; cancel with air roll to bring the nose round; land on the wheels.
- Start: car on the ground moving forward, ball behind.
- Detect: a back dodge at most 0.3 s after `on_ground` was true, then `on_ground` within 1.2 s, with `f` at landing more than 150 degrees from `f` at the jump and speed at landing above 60% of the speed before.
- Coarse: none.
- Score: speed at landing above 80% of speed before; car faces the ball.
- Source: GameRant maneuvers guide (ONE SOURCE) https://www.gamerant.com/rocket-league-best-maneuvers-guide/ ; Dignitas flips and flicks (ONE SOURCE)
- Confidence: TWO SOURCES.

### M05 Wave dash
- Other names: wavedash; wave dash.
- Family: movement.
- Who: BOTH.
- Value: high.
- Difficulty: medium.
- What: a dodge triggered just as the wheels touch the ground, so the car keeps the dodge speed on landing.
- Inputs (TheSpike): jump once briefly; tilt the nose forward gently; wait for the first wheel contact; dodge forward at contact; light powerslide to correct the line. Dignitas: tilt the nose up, wait until the back wheels touch the ground, then flip.
- Start: car on or just above the ground at speed; flip unused; within 1.25 s of the jump.
- Detect: a dodge with fewer than 3 wheels touching, the car's centre less than 70 uu from the surface, `on_ground` within 12 ticks after it, and speed along the surface at least 200 uu/s higher than before the dodge. Inferred where wheel contacts are not recorded: use the air state (not on ground) in place of the wheel count.
- Coarse: a 15 per second row gives one sample per 8 ticks; the dodge and the landing can share a row. Use the 120 per second state.
- Score: forward speed gain above 300 uu/s within 0.5 s of landing.
- Source: TheSpike wave dash guide (ONE SOURCE) https://www.thespike.gg/rocket-league/beginner-guides/how-to-wave-dash-guide ; GameRant (ONE SOURCE); Dignitas wavedash overview (ONE SOURCE) lists variants.
- Confidence: THREE SOURCES for definition; timing UNSURE; physics CHECKED (`Car.cpp:697`: dodge input only in the air).

### M06 Walldash
- Other names: wall dash; walldashing.
- Family: movement.
- Who: BOTH.
- Value: medium.
- Difficulty: medium.
- What: a chain dash performed on the wall instead of the ground.
- Inputs: approach the wall at a shallow angle; jump; dodge sideways; jump again (ora.it.com, low-authority, not used for numbers). Best at about the height of the banner along the side (Dignitas).
- Start: car driving along the wall.
- Detect: the M05 test on a wall: car height above 200 uu and `|u.z| < 0.5` at the landing.
- Coarse: none.
- Score: speed gain above 300 uu/s within 0.5 s.
- Source: Dignitas wavedash overview (ONE SOURCE)
- Confidence: ONE SOURCE.

### M07 Zap dash
- Other names: zap; Zap Dash.
- Family: movement.
- Who: BOTH.
- Value: medium.
- Difficulty: medium.
- What: a speed move after a speed flip, when the car lands without a flip: the nose is tilted down so the front wheels lift, the car bounces, and a wave dash follows. Named after Alexander "aZapatos" Franco.
- Inputs: after a speed flip lands with no flip left, tilt the nose slightly down; land; the car bounces up; dodge at contact.
- Start: landing after a speed flip with the flip unused.
- Detect: a landing with `fz < -0.1` (nose down) and the front wheels off the ground (`wheels` at most 2 at the front), followed by a dodge within 2 ticks of the next wheel contact. Inferred where wheel contacts are not recorded: use the air state (on ground or not) in place of the wheel count, so this can only be a hint.
- Coarse: none.
- Score: speed gain above 300 uu/s within 0.5 s of the dodge.
- Source: Dignitas five new mechanics (ONE SOURCE): https://dignitas.gg/articles/five-new-mechanics-to-spice-up-your-game . A "Zap Sprint" keybind page was found and not used (unverified).
- Confidence: ONE SOURCE.

### M08 Hel-jump and hel-dash
- Other names: hel-jump; wave jump (Reddit glossary); hel-dash (hel-jump plus wave dash).
- Family: movement.
- Who: BOTH.
- Value: medium.
- Difficulty: hard.
- What: a wave dash variant where the player jumps instead of flipping at ground contact, using powerslide and boost to start an aerial that keeps the flip for later. Can be done off the ground, walls or ceiling. A successful hel-jump gives a flip reset. Boost-hungry and timing-sensitive.
- Inputs: at contact, jump instead of dodge; use powerslide and boost; keep the flip for the air.
- Start: car on or just above the ground at speed; flip unused.
- Detect: a jump press at a tick where the car is on ground or within 2 ticks of contact, the car `jumped` set, the car airborne with `vz > 300` uu/s at the next tick, and the flip flag still false.
- Coarse: none.
- Score: airborne with the flip unused for more than 0.5 s after the jump.
- Source: search summary of the official Rocket League community spotlight (ONE SOURCE; the page itself returned HTTP 403): https://www.rocketleague.com/news/community-spotlight-everybody-jump?lang=de ; Reddit glossary via the same search (ONE SOURCE).
- Confidence: ONE SOURCE.

### M09 Chain dash
- Other names: chaindash; chain wavedash.
- Family: movement.
- Who: BOTH.
- Value: medium.
- Difficulty: hard.
- What: several wave dashes linked across small hops to keep speed on the ground.
- Inputs: repeat M05 with a short hop between dashes.
- Start: ground at speed.
- Detect: three or more M05 tests within 3 s with `on_ground` true at least half the time.
- Coarse: none.
- Score: speed gain above 500 uu/s over the chain.
- Source: Dignitas wavedash overview (ONE SOURCE)
- Confidence: ONE SOURCE.

### M10 Curve dash
- Other names: curvedash; sonic flip (harder variant on the same curve, search summary only).
- Family: movement.
- Who: BOTH.
- Value: medium.
- Difficulty: hard.
- What: a wave dash performed only on the curve between a wall and the ground; reaches near supersonic speed with little boost (Dignitas, qualitative). Cue: front wheels lift while the back stays down.
- Inputs: drive up the curve; at the lift, dodge; hold the curve with the wheels.
- Start: car on the wall-floor curve at speed.
- Detect: a dodge with the car on the curve (`on_ground`, `|car_p.x|` or `|car_p.y|` in the curve zone, car height between 100 and 400 uu) and speed above 1500 uu/s.
- Coarse: none.
- Score: speed above 2000 uu/s within 0.5 s.
- Source: Dignitas wavedash overview (ONE SOURCE).
- Confidence: ONE SOURCE.

### M11 Ledge dash
- Other names: often called a curve dash, see M10.
- Family: movement.
- Who: BOTH.
- Value: medium.
- Difficulty: medium.
- What: a wave dash made just as the car leaves the curve at the foot of a wall, or the inner ledge of the goal frame. Speed without boost. M10 dashes on the curve itself; the two may be one move.
- Inputs: (1) drive down the wall or out of the goal so the car tips off the curve; (2) tap jump just before the front wheels leave it; (3) lift the nose a little, back wheels lowest; (4) dodge forward or diagonally as the back wheels touch; (5) hold powerslide on landing.
- Start: on the bottom curve of a wall or inside the goal, heading for the floor.
- Detect: `on_ground` ends with the car within 300 uu of a wall or inside the goal, then a dodge at most 0.6 s later with the car's centre less than 75 uu above the floor, and `on_ground` within 0.15 s after the dodge.
- Coarse: none.
- Score: speed along the floor after landing minus speed before the jump.
- Source: the owner's notes from a web search (MSG-0108); sources not opened by us: https://www.youtube.com/watch?v=-fYf-ymimYs , https://www.reddit.com/r/RocketLeague/comments/1b3lo4x/wall_dash_help/
- Confidence: OWNER'S NOTES, not tried by us; numbers in Detect and Score are proposals.

### M12 Landing dash
- Other names: unknown.
- Family: movement.
- Who: BOTH.
- Value: medium.
- Difficulty: medium.
- What: a dodge timed on landing so speed is gained as the wheels touch.
- Inputs: as M05.
- Start: car in the air just above the ground.
- Detect: the M05 test.
- Coarse: none.
- Score: as M05.
- Source: no separate source found; the effect is the M05 landing with a dodge.
- Confidence: UNSURE.

### M13 Supersonic upkeep without boost
- Other names: supersonic maintenance; supersonic coasting.
- Family: movement.
- Who: BOTH.
- Value: high.
- Difficulty: easy.
- What: staying supersonic (above 2200 uu/s) without boost. In the air the code applies no drag, so speed holds until a force acts. On the ground, friction decides.
- Inputs: get above 2200 uu/s; release boost; steer gently. Measured by GPT in RocketSim (Octane, flat ground, full throttle, 1 s, from 2250 uu/s): straight keeps 2250; a 0.3 steer keeps at least 2218; full steer drops to 1899 and loses supersonic after 59 ticks; full steer with boost held keeps 2250 for 33 boost.
- Start: car at or above 2200 uu/s.
- Detect: `supersonic` true and `boosting` false for more than 1 s without a break.
- Coarse: none.
- Score: supersonic seconds per unit of boost used.
- Source: RocketSim `Car.cpp:151-156` (CHECKED for the flag). Air drag: one search (ONE SEARCH).
- Confidence: CHECKED (flag rule); air drag ONE SEARCH.

### M14 Hover on boost
- Other names: boost hover; boost hold.
- Family: movement.
- Who: BOTH.
- Value: medium.
- Difficulty: hard.
- What: holding height with boost thrust against gravity. Gravity 650 uu/s^2 and full air boost 1058 uu/s^2 give a balance at about 61% of full thrust (section 9).
- Inputs: boost in the air at about 61% of full thrust, and adjust with the pitch.
- Start: car in the air with boost.
- Detect: `on_ground` false, `boosting` true, and `|vz| < 150` uu/s for more than 0.5 s.
- Coarse: none.
- Score: time within 1 m of the ball with boost above 20.
- Source: physics constants read (section 0); the air-boost use site was not read.
- Confidence: UNSURE (use); the balance number is DERIVED.

### M15 Stall
- Other names: air stall; stalling; air stall (A22).
- Family: movement.
- Who: BOTH.
- Value: medium.
- Difficulty: hard.
- What: a flip whose yaw and roll cancel, so the flip is spent with no dodge impulse and no torque. Vertical damping still slows the fall. The car holds height for a fraction of a second. Not a boost hover (see M14).
- Inputs: jump; flip with the stick and air roll set so `yaw = -roll` and `pitch = 0`; the dodge is zero. Dignitas: press Air Roll Left or Right and flip the opposite way.
- Start: car in the air, flip unused, low speed preferred.
- Detect: a flip with `|tx| < 0.1` and `|ty| < 0.1` (zero dodge torque), and `|vz|` below 20% of its value at the flip within 0.7 s, with `on_ground` false.
- Coarse: none.
- Score: vertical displacement under 30 uu over 0.7 s; ball within reach after the stall.
- Source: RocketSim `Car.cpp:721-727` (zero dodge when `|yaw+roll| < 0.1` and `|pitch| < 0.1`), `Car.cpp:777-782` (damping) (CHECKED). Dignitas (ONE SOURCE) GameRant (ONE SOURCE)
- Confidence: CHECKED (mechanism) and TWO SOURCES (use).

### M16 Fast aerial
- Other names: unknown.
- Family: movement.
- Who: BOTH.
- Value: high.
- Difficulty: medium.
- What: the quickest way up from the ground: jump, tilt back, boost at once, and jump a second time on the way up while still boosting. Uses the flip.
- Inputs: hold jump for up to 0.2 s and pull the nose up; boost from the start; release the stick for the second jump (a direction would make it a dodge), then steer the nose at the ball.
- Start: car on the ground or wall with boost; ball in the air.
- Detect: a double jump at most 0.5 s after `on_ground`, `boosting` true for more than half of the first 0.6 s, and car height above 400 uu within 1 s of the first jump.
- Coarse: none.
- Score: touch with car speed above 1500 uu/s.
- Source: no source found beyond "aerial" as a general term (GameRant).
- Confidence: common usage, no source fetched; the second jump's rule is CHECKED (`Car.cpp:697-716`).

### M17 Diagonal dodge
- Other names: diagonal flip.
- Family: movement.
- Who: BOTH.
- Value: medium.
- Difficulty: medium.
- What: a dodge with both pitch and yaw or roll set.
- Inputs: stick on a diagonal at the second jump.
- Start: airborne after a jump; flip unused.
- Detect: a flip with `|tx| > 0.3` and `|ty| > 0.3`.
- Coarse: none.
- Score: none; a shape test.
- Source: RocketSim `Car.cpp:721-727` (CHECKED).
- Confidence: CHECKED.

### M18 Boost feathering
- Other names: partial boost; boost tapping.
- Family: movement.
- Who: BOTH.
- Value: high.
- Difficulty: easy.
- What: pulsing the boost to keep speed while using less boost.
- Inputs: release boost briefly when at speed; re-press to hold speed.
- Start: moving at speed.
- Detect: `boosting` toggles at intervals under 0.3 s with speed kept within 100 uu/s.
- Coarse: none.
- Score: speed kept per unit of boost used.
- Source: boost use rate read as a constant (33.3/s). Use site not read. No named source.
- Confidence: UNSURE.

### M19 Boost path routing
- Other names: pad routing.
- Family: movement.
- Who: BOTH.
- Value: high.
- Difficulty: easy.
- What: choosing a route that picks up boost pads on the way, weighing time against boost gained.
- Inputs: route to pads whose timers are at zero.
- Start: any.
- Detect: the car passes within 300 uu of a pad whose timer is zero, collecting its boost amount (100 large, 12 small).
- Coarse: none.
- Score: boost gained per second of travel.
- Source: pad amounts from a stats guide (Sheep Esports, search summary, ONE SOURCE).
- Confidence: UNSURE (method); pad amounts ONE SOURCE.

### M20 Landing recovery
- Other names: unknown.
- Family: movement.
- Who: BOTH.
- Value: medium.
- Difficulty: easy.
- What: landing so the wheels touch first, with the car's speed kept, and a flip or dodge ready.
- Inputs: level the car before touchdown; keep throttle on.
- Start: car in the air near the ground.
- Detect: `on_ground` goes false to true with the car's up vector within 20 degrees of world up, and speed kept above 80% of speed before.
- Coarse: none.
- Score: speed at landing versus before.
- Source: no source found.
- Confidence: UNSURE.

### M21 Bunny hop
- Other names: unknown.
- Family: movement.
- Who: BOTH.
- Value: low.
- Difficulty: easy.
- What: repeated jumps to keep height while moving.
- Inputs: jump, land, jump.
- Start: on the ground.
- Detect: `jumped` rising edges more than twice in 2 s, with `on_ground` true between them.
- Coarse: none.
- Score: none; a shape test.
- Source: no source found.
- Confidence: UNSURE.

### M22 Wall run
- Other names: unknown.
- Family: movement.
- Who: BOTH.
- Value: medium.
- Difficulty: easy.
- What: driving on the stadium walls and roofs to reach the ball first (GamePress).
- Inputs: drive up the wall at speed.
- Start: on the ground near a wall.
- Detect: `on_ground` true with car height above 200 uu for more than 1 s.
- Coarse: none.
- Score: none; a shape test.
- Source: GamePress advanced moves (ONE SOURCE): https://www.gamepressure.com/rocketleague/advanced-moves/z77a78
- Confidence: ONE SOURCE.

### M23 Boost release in air
- Other names: boost cancel.
- Family: movement.
- Who: BOTH.
- Value: medium.
- Difficulty: easy.
- What: releasing boost in the air to change direction without losing the touch.
- Inputs: release boost at the point of direction change.
- Start: airborne with boost.
- Detect: `boosting` goes true to false with `on_ground` false and a heading change over 0.1 s.
- Coarse: none.
- Score: none; a shape test.
- Source: no source found.
- Confidence: UNSURE.

### M24 Powerslide turn
- Other names: handbrake turn; powerslide cut.
- Family: movement.
- Who: BOTH.
- Value: medium.
- Difficulty: easy.
- What: using the handbrake to turn sharply on the ground. The powerslide ramp rises at 5 per second and falls at 2 per second (constant values).
- Inputs: hold powerslide with steering.
- Start: on the ground at speed.
- Detect: `brake` true with yaw change above 20 degrees within 0.25 s, `on_ground` true.
- Coarse: none.
- Score: turn rate versus speed lost.
- Source: powerslide ramp constants read (section 0); no named source.
- Confidence: UNSURE.

### M25 Side dodge
- Other names: side flip.
- Family: movement.
- Who: BOTH.
- Value: medium.
- Difficulty: medium.
- What: a sideways dodge, mainly used on defence to shift the car's path slightly (GamePress).
- Inputs: stick sideways at the second jump.
- Start: airborne after a jump; flip unused.
- Detect: a flip with `|tx| > 0.8` and `|ty| < 0.2`.
- Coarse: none.
- Score: none; a shape test. Side speed scale 1.9 (section 9).
- Source: GamePress advanced moves (ONE SOURCE); RocketSim `Car.cpp:733-751` (CHECKED).
- Confidence: ONE SOURCE (use); CHECKED (formula).

### M26 Front dodge
- Other names: forward flip; front flip.
- Family: movement.
- Who: BOTH.
- Value: medium.
- Difficulty: easy.
- What: a forward dodge: the car flips nose first. Speed scale 1.0 (section 9).
- Inputs: stick forward at the second jump.
- Start: airborne after a jump; flip unused.
- Detect: a flip with `tx` pointing forward (`ty` above 0.8 in the RocketSim convention; check the sign against a recording).
- Coarse: none.
- Score: none; a shape test.
- Source: GamePress advanced moves (ONE SOURCE): a second jump press while holding the stick.
- Confidence: CHECKED (formula); definition ONE SOURCE.

### M27 Back dodge
- Other names: backflip; back flip.
- Family: movement.
- Who: BOTH.
- Value: medium.
- Difficulty: easy.
- What: a backward dodge. Back speed scale 2.5 (section 9). Used for half flips and backflick flicks, and for a sudden stop (Dignitas).
- Inputs: stick backward at the second jump.
- Start: airborne after a jump; flip unused.
- Detect: a flip with `tx` pointing backward (`ty` below -0.8 in the RocketSim convention).
- Coarse: none.
- Score: none; a shape test.
- Source: Dignitas wavedash overview (ONE SOURCE) for the sudden-stop use; RocketSim `Car.cpp:733-755` (CHECKED).
- Confidence: ONE SOURCE (use); CHECKED (formula).

### M28 Ground-to-wall transfer
- Other names: unknown.
- Family: movement.
- Who: BOTH.
- Value: medium.
- Difficulty: medium.
- What: moving the car from ground onto a wall without losing contact.
- Inputs: drive into the wall at speed.
- Start: on the ground near a wall.
- Detect: `on_ground` true with car height going from below 100 uu to above 200 uu within 1 s.
- Coarse: none.
- Score: none; a shape test.
- Source: no source found.
- Confidence: UNSURE.

### M29 Amalix jump
- Other names: Fetelix jump; Lix jump.
- Family: movement.
- Who: HUMAN.
- Value: medium.
- Difficulty: hard.
- What: a wall takeoff that keeps the flip for a long air time without a flip reset. Uses a lot of boost and usually limits shot height (Dignitas).
- Inputs: take off from the side wall in a particular way (Dignitas); no further steps found.
- Start: car on the side wall.
- Detect: an air phase longer than 2 s with `flipped` false and a wall takeoff (`|car_p.x|` above 3000) at the start.
- Coarse: none.
- Score: air time with the flip unused.
- Source: Dignitas five new mechanics (ONE SOURCE).
- Confidence: ONE SOURCE.

---

## 3. Flicks

### F01 45-degree flick
- Other names: 45 flick.
- Family: flick.
- Who: BOTH.
- Value: high.
- Difficulty: medium.
- What: rotate the car 45 degrees while on top of the ball, then flick into it, usually to angle a shot toward the top corner (Dignitas).
- Inputs: on top of the ball, turn 45 degrees, then dodge into it.
- Start: car on top of the ball in the air.
- Detect: a flip with `d < 230` uu from the ball, the ball above the car's position, and both `tx` and `ty` nonzero, then a touch within 0.1 s.
- Coarse: none.
- Score: ball speed after touch above 2500 uu/s with `ball_v.z > 0`.
- Source: Dignitas flips and flicks, Joreuz guide (ONE SOURCE): https://dignitas.gg/articles/a-rocket-league-guide-to-flicks-with-joreuz
- Confidence: ONE SOURCE.

### F02 90-degree flick
- Other names: unknown.
- Family: flick.
- Who: BOTH.
- Value: high.
- Difficulty: medium.
- What: a flick from a carry: the car turns 90 degrees sideways under the ball, then a diagonal backflip throws the ball forward fast.
- Inputs: (1) carry the ball slightly forward and towards the side you flick from; (2) tap jump once, staying close under the ball; (3) turn the nose 90 degrees, a little air roll is optional; (4) backflip diagonally towards where the ball is going: back-left if you turned right.
- Start: C01 going on, dodge available.
- Detect: after C01, one jump, the car's heading turned 60 to 120 degrees from the ball's direction of travel, then a dodge with a backward part, the ball within 230 uu, and a touch within 0.2 s.
- Coarse: none.
- Score: ball speed towards the net 0.1 s after the touch.
- Source: the owner's notes from a web search (MSG-0108); sources not opened by us: https://www.youtube.com/watch?v=BzVTBCNj_tE , https://www.youtube.com/watch?v=ZWdheraunb4
- Confidence: OWNER'S NOTES, not tried by us; numbers in Detect and Score are proposals.

### F03 180-degree backflip flick
- Other names: 180 flick; backflip flick.
- Family: flick.
- Who: BOTH.
- Value: high.
- Difficulty: hard.
- What: jump once, rotate the car 180 degrees, then backflip so the car's top hits the ball for power (Joreuz guide).
- Inputs: jump; rotate 180 degrees; backflip into the ball.
- Start: airborne with the ball in front.
- Detect: a flip with `ty` below -0.8 and `d < 230` uu, with the car's forward vector reversed relative to the ball direction before the flip.
- Coarse: none.
- Score: ball speed after touch above 2500 uu/s.
- Source: Dignitas Joreuz guide (ONE SOURCE).
- Confidence: ONE SOURCE.

### F04 Musty flick
- Other names: musty.
- Family: flick.
- Who: HUMAN (BOT possible).
- Value: high.
- Difficulty: hard.
- What: a backward flick with the car perpendicular to the floor, so the hood mimics a kick (GINX). The car tilts past the crossover point, then backflips.
- Inputs: pop the ball up on the hood; tilt the nose down past vertical; press jump and push the stick down to backflip (Dignitas breezi steps). GameRant: tilt to about 45 degrees, then backflip.
- Start: ball trapped on the hood, car in the air.
- Detect: a flip with `ty < -0.5` while the nose is down (`fz < -0.5`), with `d < 230` uu, then a touch with `ball_v.z > 0`.
- Coarse: none.
- Score: ball speed above 3000 uu/s with `ball_v.z > 0` within one tick of touch.
- Source: GINX (ONE SOURCE) GameRant (ONE SOURCE): 45 degrees. Dignitas Joreuz guide (ONE SOURCE): two versions, vertical or past it. Dignitas breezi page (ONE SOURCE): steps.
- Confidence: THREE SOURCES for the shape; the angle differs between sources (45 degrees vs vertical).

### F05 Breezi flick
- Other names: breezi.
- Family: flick.
- Who: HUMAN.
- Value: high.
- Difficulty: very hard.
- What: a multi-step aerial: a tornado spin, release, then a musty flick. Named after George "Breezi" Rusiecki (search summary, ONE SOURCE).
- Inputs: (1) assign keys to left and right air roll; (2) tornado spin: jump, hold an air roll, push the stick the other way; (3) release the air roll when the nose points up while inverted; (4) when the nose points down, backflip by pushing the stick down and pressing jump. Car angle above 90 degrees before the ground (Dignitas).
- Start: airborne with the ball near the car.
- Detect: an air roll with `|wz|` large, then `wz` reversed, then a flip with `fz < -0.5` and `ty < -0.5`, with a touch within 1 s.
- Coarse: none.
- Score: ball speed after touch above 2500 uu/s.
- Source: Dignitas breezi flick page (ONE SOURCE): https://dignitas.gg/articles/how-to-breezi-flick-in-rocket-league ; Dignitas Joreuz guide (ONE SOURCE, same author line).
- Confidence: TWO SOURCES.

### F06 Mognus flick
- Other names: 180-degree backflip flick, see F03. Probably the same move; both numbers stay.
- Family: flick.
- Who: BOTH.
- Value: high.
- Difficulty: hard.
- What: a flick from a carry: the car turns all the way round under the ball and a backflip lets tail and roof scoop it forward.
- Inputs: (1) carry the ball between the front and middle of the car, slightly towards the side you turn to; (2) jump, held a little longer than a tap; (3) turn 180 degrees, feathering boost only at the start; (4) backflip.
- Start: C01 going on, dodge available.
- Detect: after C01, one jump, the car's heading turned more than 140 degrees from the ball's direction of travel, then a back dodge with the ball within 230 uu and a touch within 0.2 s.
- Coarse: none.
- Score: ball speed towards the net 0.1 s after the touch.
- Source: the owner's notes from a web search (MSG-0108); sources not opened by us: https://www.youtube.com/watch?v=xjqSsFzbbyU , https://steamcommunity.com/sharedfiles/filedetails/?id=3516191929
- Confidence: OWNER'S NOTES, not tried by us; numbers in Detect and Score are proposals.

### F07 Delayed flick
- Other names: delay flick.
- Family: flick.
- Who: BOTH.
- Value: high.
- Difficulty: medium.
- What: a flick where the player jumps with the ball on the car and waits before dodging, so the rival commits first.
- Inputs: jump with the ball on the car; stay with it; dodge up to 1.25 s after the jump.
- Start: ball on or near the car, car in the air.
- Detect: a dodge between 0.4 and 1.25 s after the jump, the ball within 230 uu and above the car for that whole time, then a touch within 0.15 s.
- Coarse: none.
- Score: ball speed after touch above 2500 uu/s.
- Source: Dignitas Joreuz guide discusses delays under defence but names no delayed flick (ONE SOURCE).
- Confidence: common usage, no source fetched; the 1.25 s limit is CHECKED.

### F08 Reverse flick
- Other names: unknown.
- Family: flick.
- Who: BOTH.
- Value: medium.
- Difficulty: medium.
- What: a flick that sends the ball back toward the car's own side, reversing a rebound.
- Inputs: unknown.
- Start: ball coming toward the car.
- Detect: a flip with `ty < -0.5` and the ball moving away from the car's forward direction after the touch.
- Coarse: none.
- Score: none; a shape test.
- Source: no source found.
- Confidence: UNSURE.

### F09 Backflick
- Other names: backward flick.
- Family: flick.
- Who: BOTH.
- Value: medium.
- Difficulty: medium.
- What: a backward dodge into the ball, sending it up and over the car. The same family as F03 with no separate steps found.
- Inputs: backward dodge into the ball.
- Start: ball in front, car in the air.
- Detect: a flip with `ty < -0.8` and `d < 230` uu, and a touch within 0.1 s.
- Coarse: none.
- Score: ball speed above 2000 uu/s after touch.
- Source: Dignitas Joreuz guide (ONE SOURCE) for backflip flick forms.
- Confidence: ONE SOURCE.

### F10 Side flick
- Other names: sideways flick.
- Family: flick.
- Who: BOTH.
- Value: medium.
- Difficulty: medium.
- What: a side dodge into the ball.
- Inputs: side dodge at contact.
- Start: ball near the car's side.
- Detect: a flip with `|tx| > 0.8` and `|ty| < 0.2`, and a touch within 0.1 s.
- Coarse: none.
- Score: ball speed above 2000 uu/s after touch.
- Source: GamePress advanced moves (ONE SOURCE) for side dodges.
- Confidence: UNSURE.

### F11 Front flick
- Other names: front-flip flick.
- Family: flick.
- Who: BOTH.
- Value: medium.
- Difficulty: easy.
- What: keep the ball on the car's front, jump once to pop it up, then front-flip to launch it forward (Dignitas flicks article).
- Inputs: pop the ball up on the front; front flip.
- Start: ball on the car's nose.
- Detect: a flip with `ty > 0.8` and `d < 230` uu, with the ball on the car's front.
- Coarse: none.
- Score: ball speed after touch above 2000 uu/s.
- Source: Dignitas flips and flicks (ONE SOURCE).
- Confidence: ONE SOURCE.

### F12 Air-roll flick
- Other names: roll flick.
- Family: flick.
- Who: BOTH.
- Value: medium.
- Difficulty: medium.
- What: a touch made by rolling the car in the air (no flip) with the wheels or side. Air roll is a torque input.
- Inputs: air roll into the ball.
- Start: airborne near the ball.
- Detect: a touch with `|w|` dominated by roll (`w` about the forward axis) and `flipped` unchanged.
- Coarse: none.
- Score: ball speed after touch above 1500 uu/s.
- Source: no source found for a named flick; air roll control (Dignitas flicks, ONE SOURCE).
- Confidence: UNSURE.

### F13 Double-tap flick
- Other names: double touch flick.
- Family: flick.
- Who: BOTH.
- Value: high.
- Difficulty: hard.
- What: a double tap whose second touch is a flick. See A14.
- Inputs: see A14.
- Start: see A14.
- Detect: see A14, with the second touch by flip.
- Coarse: none.
- Score: see A14.
- Source: see A14.
- Confidence: TWO SOURCES (A14); the flick form UNSURE.

### F14 Hook shot
- Other names: unknown.
- Family: flick.
- Who: HUMAN.
- Value: medium.
- Difficulty: hard.
- What: a flick that curves the ball with side spin.
- Inputs: unknown.
- Start: ball in the air beside the car.
- Detect: ball angular velocity change above 2 rad/s within 0.3 s after the touch.
- Coarse: none.
- Score: ball curve toward the net.
- Source: no source found.
- Confidence: UNSURE.

### F15 Bounce-dribble flick
- Other names: unknown.
- Family: flick.
- Who: BOTH.
- Value: medium.
- Difficulty: hard.
- What: a flick taken on the ball right after a bounce off the ground or a wall.
- Inputs: unknown.
- Start: ball bouncing toward the car.
- Detect: a touch with `ball_v.z` changing sign in the tick before, followed by a flip within 0.2 s.
- Coarse: none.
- Score: ball speed after touch above 2000 uu/s.
- Source: no source found.
- Confidence: UNSURE.

### F16 Wall flick
- Other names: unknown.
- Family: flick.
- Who: BOTH.
- Value: medium.
- Difficulty: medium.
- What: a flick off a wall into the ball.
- Inputs: unknown.
- Start: car on the wall.
- Detect: a dodge at most 0.3 s after the car was on a wall (`on_ground`, height above 200 uu, `|u.z| < 0.5`), the ball within 230 uu, then a touch within 0.15 s.
- Coarse: none.
- Score: ball speed after touch above 2000 uu/s.
- Source: no source found.
- Confidence: UNSURE.

### F17 Ceiling flick
- Other names: unknown.
- Family: flick.
- Who: BOTH.
- Value: medium.
- Difficulty: hard.
- What: a flick taken from the ceiling. For the ceiling shot family see A18.
- Inputs: unknown.
- Start: car on the ceiling.
- Detect: a flip with `car_p.z > 2000`.
- Coarse: none.
- Score: ball speed after touch above 2000 uu/s.
- Source: Dignitas flips and flicks (ONE SOURCE) for the ceiling setup.
- Confidence: UNSURE.

### F18 Turtle flick
- Other names: turtle.
- Family: flick.
- Who: BOTH.
- Value: style.
- Difficulty: hard.
- What: the car slides on its roof under the ball, then rights itself and pops the ball up.
- Inputs: (1) match the ball's speed, in a carry or on a low bounce; (2) jump and air roll 180 degrees onto the roof, off the throttle so it lands softly; (3) slide under the ball, correcting with short taps of boost; (4) with the ball above the underside, press jump or throttle to start the auto-flip.
- Start: ball low, car at its speed.
- Detect: `u.z < -0.8` within 60 uu of the floor for more than 0.2 s with the ball above the car and within 230 uu, then a touch as the car turns upright and `ball_v.z > 300` after it.
- Coarse: none.
- Score: ball height and speed gained while the car stays close.
- Source: the owner's notes from a web search (MSG-0108); sources not opened by us: https://www.youtube.com/watch?v=NE9yA6l_1Gk , https://www.gamepressunited.com/rocket-league-blog/ground-dribbles/ . The auto-flip is in RocketSim, `Car::_UpdateAutoFlip` in `Car.cpp`.
- Confidence: OWNER'S NOTES, not tried by us; numbers in Detect and Score are proposals.

### F19 Tornado flick
- Other names: tornado.
- Family: flick.
- Who: BOTH.
- Value: high.
- Difficulty: hard.
- What: a flick out of a tornado spin (A20): the car cups the side of the ball and sends it low and fast.
- Inputs: (1) approach a ball bouncing just ahead, or resting near the front of the hood; (2) jump under it holding air roll one way and the stick the other way; (3) turn about 180 degrees so corner and roof cup the ball; (4) let go of the spin and dodge before the flip runs out.
- Start: ball low in front, dodge available.
- Detect: a jump, spin above 3 rad/s around the car's long axis for at least 0.25 s, then a dodge with the ball within 230 uu and a touch within 0.2 s.
- Coarse: none.
- Score: ball speed towards the net 0.1 s after the touch.
- Source: the owner's notes from a web search (MSG-0108); sources not opened by us: https://www.youtube.com/watch?v=On02SxAppfY , https://www.reddit.com/r/RocketLeague/comments/5xu71l/tornado_flick_kevpert_tutorial/
- Confidence: OWNER'S NOTES, not tried by us; numbers in Detect and Score are proposals.

### F20 Evoh flick
- Other names: wizard flick.
- Family: flick.
- Who: HUMAN.
- Value: high.
- Difficulty: hard.
- What: a high, fast shot from a dribble: the car flips under the ball and hits it with the tip of the car at the end of the flip (Dignitas).
- Inputs: flip underneath the ball; hit it with the car's tip at the end of the flip.
- Start: ball dribbled on the car.
- Detect: a dribble (ball within 200 uu, ball height 120 to 260 uu) then a flip with `ball_p.z` rising above 500 uu within 0.5 s.
- Coarse: none.
- Score: ball speed above 2000 uu/s after touch.
- Source: Dignitas five new mechanics (ONE SOURCE).
- Confidence: ONE SOURCE.

### F21 Luther flick
- Other names: unknown.
- Family: flick.
- Who: HUMAN.
- Value: high.
- Difficulty: very hard.
- What: the ball is pinched across the ground toward the net (Dignitas).
- Inputs: while dribbling, jump; turn the car; air roll so the car's back faces the ball and the ground; then backflip (Dignitas).
- Start: dribbling the ball.
- Detect: as F20 with a backflip after the air roll.
- Coarse: none.
- Score: ball speed toward the net above 2000 uu/s.
- Source: Dignitas five new mechanics (ONE SOURCE).
- Confidence: ONE SOURCE.

### F22 Athena flick
- Other names: athena.
- Family: flick.
- Who: HUMAN.
- Value: medium.
- Difficulty: hard.
- What: named as the final step of a musty flick sequence (GameRant). No steps given.
- Inputs: unknown beyond the final step.
- Start: musty flick set-up.
- Detect: unknown.
- Coarse: none.
- Score: unknown.
- Source: GameRant maneuvers guide (ONE SOURCE): named only.
- Confidence: ONE SOURCE (name only).

---

## 4. Air play

### A01 Air dribble from the ground
- Other names: air dribble; air dribble from ground touch.
- Family: air.
- Who: BOTH.
- Value: high.
- Difficulty: hard.
- What: a soft first touch lifts the ball into the air, then the car matches its speed and keeps tapping it on the way down, using boost and air roll (GameRant).
- Inputs: soft touch on an airborne ball, match its speed and trajectory, tap it on the descent with boost and air roll. Four steps (GameRant).
- Start: a touch that lifts the ball off the ground.
- Detect: three or more touches by the same car without `on_ground` in between, each at most 200 ticks after the one before, with the ball above 300 uu; the first at most 1.5 s after take-off from the floor.
- Coarse: none.
- Score: ball height above 120 uu for more than 1 s with the car airborne.
- Source: GameRant maneuvers guide (ONE SOURCE).
- Confidence: ONE SOURCE.

### A02 Air dribble from a wall
- Other names: wall air dribble.
- Family: air.
- Who: BOTH.
- Value: high.
- Difficulty: hard.
- What: an air dribble started by a wall touch.
- Inputs: unknown.
- Start: ball on the wall.
- Detect: a touch with `car_p` on a wall (`on_ground` true, car height above 200 uu) followed by air touches (A01 test).
- Coarse: none.
- Score: as A01.
- Source: no source found beyond A01.
- Confidence: UNSURE.

### A03 Bounce air dribble
- Other names: unknown.
- Family: air.
- Who: BOTH.
- Value: high.
- Difficulty: hard.
- What: an air dribble started from a ball bounce.
- Inputs: unknown.
- Start: ball bouncing up.
- Detect: `ball_v.z` changes sign at a bounce, then a touch with the car airborne and the A01 test passing.
- Coarse: none.
- Score: as A01.
- Source: no source found.
- Confidence: UNSURE.

### A04 Air dribble carry
- Other names: carry.
- Family: air.
- Who: BOTH.
- Value: high.
- Difficulty: hard.
- What: holding the ball on or near the car for a long time in the air.
- Inputs: keep the ball within a short distance of the car with small touches.
- Start: airborne with the ball near the car.
- Detect: ball within 200 uu of the car for more than 2 s with the car airborne.
- Coarse: none.
- Score: carry time and distance.
- Source: no source found beyond the air dribble entry.
- Confidence: UNSURE.

### A05 Flip reset
- Other names: reset; flip reset (first form).
- Family: air.
- Who: BOTH.
- Value: high.
- Difficulty: very hard.
- What: after a flip is used, three or more wheels touch the ball while the car is in the air, which restores the flip.
- Inputs: flip, then roll the car so its underside faces the ball; three wheels touch the ball. Dignitas flicks: the underside of the car, with all four wheels, restores the flip.
- Start: airborne, flip used, ball within reach of the underside of the car.
- Detect: `flipped` (or `double`) goes from true to false while three or more wheels touch the ball, with the car more than 150 uu from every wall, the floor and the ceiling. `on_ground` is true for those ticks, because the ball counts as ground. Inferred where wheel contacts are not recorded: has dodged or has double jumped goes from true to false with the car more than 150 uu from every surface and the ball within 190 uu.
- Coarse: a 15 per second recording cannot separate a touch from the flag change within one row; use the 120 per second state.
- Score: `flipped` back to false after a touch with `on_ground` false and `car_p.z > 300`.
- Source: RocketSim `Car.cpp:105-114`, `btVehicleRL.cpp:128-149`, `Car.cpp:683-687` (CHECKED for the reset path). Definitions: EarlyGame (ONE SOURCE), Dotesports (ONE SOURCE), GameRant (ONE SOURCE), Dignitas flicks (ONE SOURCE). Sideswipe guide (ONE SOURCE, different game version): 1.5 s reset window on PC.
- Confidence: CHECKED (mechanism) and FOUR SOURCES (definition).

### A06 Multiple flip resets
- Other names: double reset.
- Family: air.
- Who: BOTH.
- Value: high.
- Difficulty: very hard.
- What: a second reset in the same air sequence.
- Inputs: after a reset, flip again and reset again.
- Start: airborne with a reset available.
- Detect: two A05 tests in one air sequence (no ground contact between them).
- Coarse: none.
- Score: count of resets per air sequence.
- Source: RocketLeagueConfigs (ONE SOURCE): training example "Land five flip resets", not a definition.
- Confidence: UNSURE (no steps); mechanism CHECKED via A05.

### A07 Chained flip resets
- Other names: chained resets.
- Family: air.
- Who: BOTH.
- Value: high.
- Difficulty: very hard.
- What: resets one after another with touches in between.
- Inputs: as A06 with touches between resets.
- Start: airborne.
- Detect: A06 with touches less than 1 s apart.
- Coarse: none.
- Score: number of chained resets.
- Source: RocketLeagueConfigs (ONE SOURCE) as training example.
- Confidence: UNSURE.

### A08 Wall flip reset
- Other names: wall reset.
- Family: air.
- Who: BOTH.
- Value: high.
- Difficulty: very hard.
- What: a reset taken against a wall, the car's underside on the ball with the wall close.
- Inputs: unknown beyond A05.
- Start: car near a wall, airborne.
- Detect: A05 with `|car_p.x| > 3300` or `|car_p.y| > 4900`.
- Coarse: none.
- Score: as A05.
- Source: no source found for steps beyond A05.
- Confidence: UNSURE.

### A09 Inverted flip reset
- Other names: upside-down reset.
- Family: air.
- Who: BOTH.
- Value: high.
- Difficulty: very hard.
- What: a reset with the car upside down.
- Inputs: as A05 with the car inverted.
- Start: car inverted in the air.
- Detect: A05 with `u.z < -0.5`.
- Coarse: none.
- Score: as A05.
- Source: RocketSim auto-flip constant `CAR_AUTOFLIP_TIME` (0.4 s) read at `RLConst.h:128`; use site not read.
- Confidence: UNSURE (use); A05 mechanism CHECKED.

### A10 Pogo
- Other names: ground pogo; pogo flip reset; Plan B pogo.
- Family: air.
- Who: BOTH.
- Value: medium.
- Difficulty: very hard.
- What: bouncing the car off the ground with its corner or nose, springing back up to act on the ball. Usually after a flip reset or after dropping off the ceiling; can also be done without a flip. Optimal: hit the ground at the same time the ball bounces (Dignitas).
- Inputs: land on the car's corner; the ball bounces on the car as it hits the ground (Plan B).
- Start: airborne after a reset or a ceiling drop.
- Detect: an A05 event followed by a ground contact within 0.5 s, with the ball bouncing on the car at that contact.
- Coarse: none.
- Score: airborne again within 0.5 s with the ball above 120 uu.
- Source: Dignitas five new mechanics (ONE SOURCE). GINX glossary (ONE SOURCE)
- Confidence: TWO SOURCES (Dignitas, GINX).

### A11 Preflip reset
- Other names: unknown.
- Family: air.
- Who: BOTH.
- Value: high.
- Difficulty: very hard.
- What: a reset set up with a flip still available in the window after a jump (1.25 s).
- Inputs: jump, reset within 1.25 s of the jump.
- Start: airborne within 1.25 s of the jump.
- Detect: A05 with `since_jump` below 1.25 s.
- Coarse: none.
- Score: as A05.
- Source: RocketSim `Car.cpp:305` and `697` (CHECKED for the window). Name: no source found beyond GameRant's "pre-flip" entry, which is a different move (see M29 and the ranking).
- Confidence: CHECKED (window); name UNSURE.

### A12 Musty finish
- Other names: unknown.
- Family: air.
- Who: HUMAN.
- Value: high.
- Difficulty: very hard.
- What: a flip reset followed by a musty flick.
- Inputs: A05, then F04.
- Start: airborne with a reset available.
- Detect: A05 followed by F04 within 1 s.
- Coarse: none.
- Score: ball speed above 3000 uu/s after the musty.
- Source: no source found beyond the two parts.
- Confidence: UNSURE.

### A13 Breezi finish
- Other names: unknown.
- Family: air.
- Who: HUMAN.
- Value: high.
- Difficulty: very hard.
- What: a flip reset finished by the breezi flick (F05).
- Inputs: A05, then F05.
- Start: airborne with a reset available.
- Detect: A05 followed by F05 within 2 s.
- Coarse: none.
- Score: as F05.
- Source: no source found beyond the two parts.
- Confidence: UNSURE.

### A14 Double tap
- Other names: double touch.
- Family: air.
- Who: BOTH.
- Value: high.
- Difficulty: hard.
- What: the ball is bounced off the backboard in the air, then redirected into the net by a second touch (GameRant), or touched twice while airborne (GINX).
- Inputs: 1) touch the ball toward the opponent backboard; 2) let it rebound; 3) touch it toward the net before it drops (GameRant, three steps).
- Start: ball near the opponent backboard, car airborne.
- Detect: a touch, then the ball bounces off the opponent's backboard (`|ball_p.y| > 5000`, `ball_p.z > 643`), then a second touch by the same car while airborne, without `on_ground` between the bounce and the second touch.
- Coarse: none.
- Score: ball toward the net above 2000 uu/s after the second touch.
- Source: GameRant maneuvers guide (ONE SOURCE, ranked first). GINX (ONE SOURCE)
- Confidence: TWO SOURCES.

### A15 Triple tap
- Other names: triple touch.
- Family: air.
- Who: HUMAN.
- Value: high.
- Difficulty: very hard.
- What: a double tap with one more round: the same car plays the ball off the backboard, then again, then finishes.
- Inputs: as A14, with the second touch back onto the backboard.
- Start: airborne near the opponent backboard.
- Detect: the A14 test twice in a row by the same car without landing.
- Coarse: none.
- Score: ball toward the net above 2000 uu/s after the last touch.
- Source: no source found beyond the name.
- Confidence: UNSURE.

### A16 Psycho
- Other names: no source found.
- Family: air.
- Who: BOTH.
- Value: high.
- Difficulty: very hard.
- What: fly back towards your own goal, meet the ball near your own backboard, and redirect it the whole length of the pitch into the rival's goal.
- Inputs: (1) leave early and boost towards your own net, to meet the ball instead of chasing it; (2) air roll until the car faces the rival's net while still crossing your goal mouth; (3) hit the ball with the nose or a front corner near the goal line, forward and up; (4) touch again only if the angle needs it.
- Start: ball flying towards your own backboard or goal, car behind it with boost.
- Detect: an airborne touch with the ball in the last 1200 uu before your own goal line, the car moving towards your own goal at the touch, and the ball then crossing into the rival's goal without another car touching it.
- Coarse: none.
- Score: ball on course for the rival's goal after the touch, and its speed.
- Source: the owner's notes (MSG-0108), which describe a video without a link.
- Confidence: OWNER'S NOTES, not tried by us; numbers in Detect and Score are proposals.

### A17 Redirect
- Other names: cherry pick.
- Family: air.
- Who: BOTH.
- Value: high.
- Difficulty: medium.
- What: changing the direction of a ball already headed for the net, catching the goalie off guard (GINX).
- Inputs: meet a moving ball in the air and turn it towards their net.
- Start: ball heading toward the net.
- Detect: an airborne touch where the ball moved above 1000 uu/s before it and was not heading into their net, its direction changes by more than 30 degrees, and it then heads into their net.
- Coarse: none.
- Score: ball toward the opponent net within 3 s.
- Source: GINX (ONE SOURCE)
- Confidence: ONE SOURCE.

### A18 Ceiling shot
- Other names: ceiling shot.
- Family: air.
- Who: BOTH.
- Value: high.
- Difficulty: hard.
- What: scoop a high ball off the wall and ceiling, jump off the ceiling, then flip into it toward the net before the flip expires (GameRant). Falling off a surface without jumping keeps the second jump available; boost down below the ball and front-flip into it (Dignitas).
- Inputs (GameRant, six steps): drive up the wall; touch the ball onto the ceiling; drop off the ceiling without jumping; boost below the ball; jump and flip into it toward the net.
- Start: ball high (above 800 uu); car on the wall near the ceiling.
- Detect: car `on_ground` on the ceiling (`car_p.z > 1800`), then airborne without a jump (`jumped` false), then a flip with `d < 230` uu from the ball within 2 s.
- Coarse: none.
- Score: ball toward the net above 2000 uu/s after the flip touch.
- Source: GameRant (ONE SOURCE, six steps). Dignitas flips and flicks (ONE SOURCE): steps as above.
- Confidence: TWO SOURCES.

### A19 Ceiling dribble and ceiling shuffle
- Other names: ceiling shuffle; ceiling dash (Dignitas wavedash overview).
- Family: air.
- Who: BOTH.
- Value: high.
- Difficulty: very hard.
- What: a dribble along the ceiling with the ball; ceiling dash is a shuffle variant using wave dashes for bursts of speed (Dignitas, ONE SOURCE).
- Inputs: unknown beyond the touches.
- Start: car and ball on the ceiling.
- Detect: touches T with `car_p.z > 2000` in two separate ticks more than 0.1 s apart, with the car on the ceiling.
- Coarse: none.
- Score: time on the ceiling with the ball within 200 uu.
- Source: Dignitas wavedash overview (ONE SOURCE).
- Confidence: ONE SOURCE (ceiling dash), UNSURE (shuffle).

### A20 Tornado spin
- Other names: tornado.
- Family: air.
- Who: HUMAN.
- Value: style.
- Difficulty: hard.
- What: the car spins in the air around its own axis by holding an air roll and pushing the stick the other way. The opening move of the breezi flick (Dignitas).
- Inputs: jump; hold a directional air roll; push the stick the other way (Dignitas breezi page).
- Start: airborne.
- Detect: `|w|` about the car's roll axis above a threshold (for example 3 rad/s) for more than 0.3 s with the flip unused.
- Coarse: none.
- Score: spin rate sustained with the car airborne.
- Source: Dignitas breezi flick page (ONE SOURCE).
- Confidence: ONE SOURCE.

### A21 Air-roll control
- Other names: air roll.
- Family: air.
- Who: BOTH.
- Value: medium.
- Difficulty: medium.
- What: rolling the car in the air to set its angle for a later touch or flip.
- Inputs: air roll left or right with the stick.
- Start: airborne.
- Detect: `w` about the roll axis changes sign with `flipped` unchanged.
- Coarse: none.
- Score: none; a shape test.
- Source: RocketSim air control path (CHECKED for the input); Dignitas flips and flicks (ONE SOURCE) for the use.
- Confidence: CHECKED (input), ONE SOURCE (use).

### A22 Air stall
- Other names: merged into M15 (same mechanic). Kept for id stability.
- Family: air.
- Who: BOTH.
- Value: medium.
- Difficulty: hard.
- What: see M15.
- Inputs: see M15.
- Start: see M15.
- Detect: see M15.
- Coarse: none.
- Score: see M15.
- Source: see M15.
- Confidence: see M15.

### A23 Air dunk
- Other names: dunk (air).
- Family: air.
- Who: BOTH.
- Value: medium.
- Difficulty: medium.
- What: an aerial touch that pushes the ball down into the ground (see E07 for the defence form).
- Inputs: touch the ball from above toward the ground.
- Start: ball above the car, car airborne.
- Detect: a touch with `ball_v.z < -1000` uu/s in the tick after the touch, car airborne.
- Coarse: none.
- Score: ball speed toward the floor above 1000 uu/s.
- Source: GINX glossary (ONE SOURCE) for the dunk definition.
- Confidence: ONE SOURCE.

### A24 Backboard read
- Other names: unknown.
- Family: air.
- Who: BOTH.
- Value: medium.
- Difficulty: medium.
- What: reading the ball's bounce off the backboard to get in position for the rebound.
- Inputs: judged by eye: the car moves to the rebound point of the backboard bounce.
- Start: ball near a backboard.
- Detect: judged by eye: the car is within 500 uu of the predicted rebound point at the time of the bounce. Automatic check: the car's position at the bounce within 500 uu of the ball's position 0.3 s later.
- Coarse: none.
- Score: none; positional.
- Source: no source found.
- Confidence: UNSURE.

### A25 360 aerial
- Other names: 360.
- Family: air.
- Who: HUMAN.
- Value: style.
- Difficulty: hard.
- What: the car rotates a full turn in the air before the touch.
- Inputs: unknown.
- Start: airborne.
- Detect: the car's forward vector rotates through 360 degrees about the up axis within 1 s, with the flip unused.
- Coarse: none.
- Score: none; a shape test.
- Source: no source found.
- Confidence: UNSURE.

### A26 Aerial boost touch
- Other names: boost touch.
- Family: air.
- Who: BOTH.
- Value: high.
- Difficulty: medium.
- What: boosting in the air toward the ball to add speed to the touch.
- Inputs: boost toward the ball before the touch.
- Start: airborne with boost.
- Detect: a touch with the car airborne and `boosting` true in the tick before.
- Coarse: none.
- Score: ball speed after touch versus before.
- Source: air boost constant read (section 0); use not read.
- Confidence: UNSURE.

### A27 Air juggle
- Other names: juggle.
- Family: air.
- Who: BOTH.
- Value: medium.
- Difficulty: medium.
- What: keeping the ball in the air with repeated car touches.
- Inputs: touch the ball up each time it falls.
- Start: ball near the car.
- Detect: three or more touches within 2 s with the ball above 200 uu and the car airborne.
- Coarse: none.
- Score: number of touches.
- Source: no source found.
- Confidence: UNSURE.

### A28 Nose touch
- Other names: nose touch.
- Family: air.
- Who: HUMAN.
- Value: medium.
- Difficulty: hard.
- What: a touch with the car's nose on the ball in the air.
- Inputs: point the nose at the ball and touch.
- Start: airborne near the ball.
- Detect: a touch where the car's forward vector points at the ball (dot product above 0.7).
- Coarse: none.
- Score: none; a shape test.
- Source: no source found.
- Confidence: UNSURE.

### A29 Squishy save
- Other names: squishy.
- Family: air.
- Who: BOTH.
- Value: medium.
- Difficulty: hard.
- What: a save in which the car drives up the wall of its own net, angles toward the ball, and uses air roll and boost, or escapes a goal (GameRant).
- Inputs (GameRant, four steps): drive up the own net wall; angle toward the incoming ball; air roll and boost; touch the ball.
- Start: ball coming toward the own goal; car near the goal wall.
- Detect: `car_p.z > 300` on the own goal wall (`|car_p.y|` near the goal line, `|car_p.x|` below 900 uu) with the ball within 1500 uu and a touch within 1 s.
- Coarse: none.
- Score: ball leaves the own goal area with the touch.
- Source: GameRant (ONE SOURCE); GINX (ONE SOURCE).
- Confidence: TWO SOURCES.

### A30 Athena flick, air form
- Other names: merged into F22. Kept for id stability.
- Family: air.
- Who: HUMAN.
- Value: medium.
- Difficulty: hard.
- What: see F22.
- Inputs: see F22.
- Start: see F22.
- Detect: see F22.
- Coarse: none.
- Score: see F22.
- Source: see F22.
- Confidence: see F22.

---

## 5. Defence and tactics

### E01 Shadow defence
- Other names: shadowing.
- Family: defence.
- Who: BOTH.
- Value: high.
- Difficulty: easy.
- What: staying between the attacker and your net while turning to challenge or push them out of danger (GINX).
- Inputs: keep the car on the own-goal side of the ball, closing the angle; do not dive until the touch is near.
- Start: the attacker approaches the own goal.
- Detect: judged by eye, with a test: own car on the own-goal side of the ball (its `y` is between the ball and own goal) within 2000 uu of the ball for more than 2 s while the ball moves toward own goal.
- Coarse: none.
- Score: time on the own-goal side with the ball moving toward own goal.
- Source: GINX (ONE SOURCE): https://www.ginx.tv/en/?p=16086
- Confidence: ONE SOURCE.

### E02 Fake challenge
- Other names: fake.
- Family: defence.
- Who: BOTH.
- Value: high.
- Difficulty: medium.
- What: approaching as if to challenge, then pulling back to hold space.
- Inputs: drive at the ball; ease off before the contact.
- Start: ball and rival close together.
- Detect: car speed toward the ball above 800 uu/s, then below 300 uu/s with no touch within 1 s.
- Coarse: none.
- Score: rival's touch timing after the fake.
- Source: no source found by name.
- Confidence: UNSURE.

### E03 50/50
- Other names: 50-50; fifty.
- Family: 50-50.
- Who: BOTH.
- Value: high.
- Difficulty: medium.
- What: two opposing cars dive at the ball together. Games and kickoffs start this way (GINX).
- Inputs: drive or flip at the ball at the same time as the rival.
- Start: ball between two cars.
- Detect: two cars within 300 uu of the ball within the same 0.1 s, with the first touch by either car within 0.5 s.
- Coarse: none.
- Score: which car owns the next touch.
- Source: GINX (ONE SOURCE).
- Confidence: ONE SOURCE.

### E04 Low 50
- Other names: ground 50.
- Family: 50-50.
- Who: BOTH.
- Value: high.
- Difficulty: medium.
- What: a 50/50 with the ball low.
- Inputs: as E03.
- Start: ball below 150 uu.
- Detect: E03 test with `ball_p.z < 150`.
- Coarse: none.
- Score: as E03.
- Source: no source found by name.
- Confidence: UNSURE.

### E05 High 50
- Other names: aerial 50.
- Family: 50-50.
- Who: BOTH.
- Value: high.
- Difficulty: medium.
- What: a 50/50 in the air.
- Inputs: as E03 with the cars in the air.
- Start: ball above 500 uu.
- Detect: E03 test with `ball_p.z > 500` and both cars airborne.
- Coarse: none.
- Score: as E03.
- Source: no source found by name.
- Confidence: UNSURE.

### E06 Cut
- Other names: angle cut.
- Family: defence.
- Who: BOTH.
- Value: high.
- Difficulty: easy.
- What: moving so the ball's path to the own goal is blocked, to take the rebound.
- Inputs: move to the line from ball to own goal.
- Start: ball moving toward own goal.
- Detect: judged by eye, with a test: the car crosses the line between the ball and own goal within 1 s of the ball's direction change.
- Coarse: none.
- Score: next touch by the own car.
- Source: no source found by name.
- Confidence: UNSURE.

### E07 Dunk
- Other names: dunk (defence).
- Family: defence.
- Who: BOTH.
- Value: medium.
- Difficulty: medium.
- What: hitting a rising ball so the opponent's contact wins the challenge (GINX).
- Inputs: jump as the rival pops the ball up and meet it from above or in front, so it goes down and back past them.
- Start: ball rising toward the rival.
- Detect: an airborne touch at most 0.5 s after a rival's touch, with `ball_v.z > 0` before and `ball_v.z < 0` after, the rival within 500 uu, and the ball then moving away from our goal.
- Coarse: none.
- Score: rival's touch after the dunk.
- Source: GINX (ONE SOURCE).
- Confidence: ONE SOURCE.

### E08 Backboard clear
- Other names: unknown.
- Family: defence.
- Who: BOTH.
- Value: high.
- Difficulty: medium.
- What: a clear that uses the own backboard to push the ball out.
- Inputs: unknown.
- Start: ball near the own backboard.
- Detect: ball `|ball_p.y| > 4500` and ball velocity away from own goal after the touch.
- Coarse: none.
- Score: ball out of the own third within 1 s.
- Source: no source found by name.
- Confidence: UNSURE.

### E09 Goal-line save
- Other names: unknown.
- Family: defence.
- Who: BOTH.
- Value: high.
- Difficulty: medium.
- What: keeping the ball out of the own net on the goal line.
- Inputs: unknown.
- Start: ball near the goal line.
- Detect: ball inside the own goal box, then a touch by the own car within 0.5 s, with the ball out of the box after.
- Coarse: none.
- Score: ball leaves the goal box.
- Source: no source found by name.
- Confidence: UNSURE.

### E10 Boost starving
- Other names: boost denial.
- Family: tactics.
- Who: BOTH.
- Value: high.
- Difficulty: easy.
- What: taking the boost pads so the rival has less boost.
- Inputs: collect pads on the rival side first.
- Start: any.
- Detect: pads near the rival's side reach zero timer while the rival's boost is below 20.
- Coarse: none.
- Score: rival boost deficit over the match.
- Source: no source found by name.
- Confidence: UNSURE.

### E11 Bump
- Other names: bump.
- Family: tactics.
- Who: BOTH.
- Value: medium.
- Difficulty: easy.
- What: a car-to-car bump that changes the rival's path. A bump needs bumper contact past 64.5 uu (RocketSim `Arena.cpp:359`); bump speed curves in `RLConst.h:505-520`.
- Inputs: hit the rival's side with the bumper.
- Start: rival within reach.
- Detect: car gap under 200 uu with the rival's speed change above 500 uu/s in one tick, and the touch not a demolition.
- Coarse: none.
- Score: rival's velocity change.
- Source: RocketSim `Arena.cpp:359` (CHECKED for the condition).
- Confidence: CHECKED (condition); the use is UNSURE.

### E12 Demolition
- Other names: demo.
- Family: tactics.
- Who: BOTH.
- Value: high.
- Difficulty: easy.
- What: a supersonic hit demolishes the rival; it respawns after 3 s.
- Inputs: be supersonic and hit the rival.
- Start: attacker supersonic near the rival.
- Detect: the rival's demolition flag rises with the attacker supersonic in the tick before.
- Coarse: none.
- Score: rival's respawn time (3 s).
- Source: RocketSim `Arena.cpp:~376` default branch (CHECKED for the default branch); respawn constant read at `RLConst.h:146`.
- Confidence: CHECKED (default branch).

### E13 Demo dodge
- Other names: dodging demolition.
- Family: tactics.
- Who: BOTH.
- Value: high.
- Difficulty: hard.
- What: moving out of the path of a supersonic rival before the hit.
- Inputs: when the rival is supersonic and closing, move sideways or jump; a dodge or jump if airborne.
- Start: rival supersonic on a collision course.
- Detect: the rival is supersonic and within 800 uu, and the car moves more than 200 uu sideways within 0.3 s without a touch.
- Coarse: none.
- Score: no demolition within 0.5 s.
- Source: no source found by name.
- Confidence: UNSURE.

### E14 Fake attack
- Other names: feint.
- Family: tactics.
- Who: BOTH.
- Value: medium.
- Difficulty: medium.
- What: a feint hit that changes direction to pass or rotate.
- Inputs: touch the ball, then change direction.
- Start: ball near the car.
- Detect: a touch followed by a change of the ball's direction above 60 degrees within 0.3 s.
- Coarse: none.
- Score: rival's position after the feint.
- Source: no source found by name.
- Confidence: UNSURE.

### E15 Cheating up
- Other names: cheat; cheating.
- Family: tactics.
- Who: HUMAN.
- Value: medium.
- Difficulty: easy.
- What: staying close to the play so you can follow up quickly and gain possession (GINX).
- Inputs: stay within 1500 uu of the ball during enemy possession.
- Start: enemy possession.
- Detect: own car within 1500 uu of the ball for more than 2 s during enemy possession.
- Coarse: none.
- Score: next touch by the own car.
- Source: GINX (ONE SOURCE).
- Confidence: ONE SOURCE.

### E16 Delay
- Other names: delay.
- Family: tactics.
- Who: HUMAN.
- Value: medium.
- Difficulty: easy.
- What: slowing the rival's attack by staying back so the team can reach the ball.
- Inputs: hold position between ball and goal.
- Start: rival attacking.
- Detect: own car speed below 800 uu/s, between the ball and own goal, while the rival has the ball.
- Coarse: none.
- Score: time until the rival's shot.
- Source: no source found by name.
- Confidence: UNSURE.

### E17 Cheat kickoff (cheating up)
- Other names: early kickoff.
- Family: kickoff.
- Who: BOTH, team modes only.
- Value: high.
- Difficulty: medium.
- What: while one car takes the kickoff, a teammate drives up behind it to win the loose ball. Nobody can move before the countdown ends.
- Inputs: drive at medium speed towards the middle, staying in line with your own goal, and take whatever comes loose.
- Start: kickoff countdown.
- Detect: at the first touch of a kickoff, a teammate of the kickoff car is between 1000 and 3000 uu behind the ball and moving towards it.
- Coarse: none.
- Score: ball touch before the rival's.
- Source: no source found by name.
- Confidence: common usage, no source fetched.

### E18 Delay kickoff
- Other names: hold kickoff.
- Family: kickoff.
- Who: BOTH.
- Value: medium.
- Difficulty: easy.
- What: holding back on the kickoff to see the rival's first move.
- Inputs: drive slowly toward the ball, then commit.
- Start: kickoff.
- Detect: car speed below 300 uu/s in the first 0.5 s of the kickoff.
- Coarse: none.
- Score: which car touches first.
- Source: no source found by name.
- Confidence: UNSURE.

### E19 Corner kickoff (diagonal spawn)
- Other names: corner spawn kickoff.
- Family: kickoff.
- Who: BOTH.
- Value: high.
- Difficulty: medium.
- What: kickoff from a corner spawn.
- Inputs: boost and speed flip toward the ball.
- Start: kickoff from a corner spawn.
- Detect: kickoff with the car at (+-2048, +-2560). CHECKED: `CAR_SPAWN_LOCATIONS_SOCCAR` in `RLConst.h`.
- Coarse: none.
- Score: first touch and speed at touch.
- Source: no source found by name.
- Confidence: UNSURE.

### E20 Off-centre kickoff
- Other names: diagonal spawn kickoff.
- Family: kickoff.
- Who: BOTH.
- Value: high.
- Difficulty: medium.
- What: kickoff from the spawn just beside the middle line of the field.
- Inputs: boost and speed flip toward the ball.
- Start: kickoff from a diagonal spawn.
- Detect: kickoff with the car at (+-256, +-3840). CHECKED: `CAR_SPAWN_LOCATIONS_SOCCAR` in `RLConst.h`.
- Coarse: none.
- Score: first touch and speed at touch.
- Source: no source found by name.
- Confidence: UNSURE.

### E21 Center kickoff
- Other names: straight kickoff.
- Family: kickoff.
- Who: BOTH.
- Value: medium.
- Difficulty: easy.
- What: kickoff from the centre spawn.
- Inputs: boost straight at the ball.
- Start: kickoff from the centre spawn.
- Detect: car `|p.x| < 200` at kickoff start.
- Coarse: none.
- Score: first touch and speed at touch.
- Source: no source found by name.
- Confidence: UNSURE.

### E22 Kickoff counter
- Other names: counter.
- Family: kickoff.
- Who: BOTH.
- Value: high.
- Difficulty: medium.
- What: an answer to the rival's kickoff that gets possession: hit it to where they are not, or let them hit and take the rebound.
- Inputs: judged by eye: move to the rival's likely touch point.
- Start: rival's kickoff.
- Detect: judged by eye, with a test: we have the first touch after both kickoff cars have reached the ball, and the next one too.
- Coarse: none.
- Score: possession after 3 s.
- Source: no source found by name.
- Confidence: UNSURE.

### E23 Rule 1
- Other names: rule one.
- Family: tactics.
- Who: HUMAN.
- Value: medium.
- Difficulty: easy.
- What: when two cars lock together, neither moves until time runs out or a goal is scored (GINX).
- Inputs: none.
- Start: two cars in contact with the ball between them.
- Detect: two cars within 200 uu of each other for more than 5 s with the ball between them.
- Coarse: none.
- Score: none; a shape test.
- Source: GINX (ONE SOURCE).
- Confidence: ONE SOURCE.

### E24 Clear
- Other names: clear.
- Family: tactics.
- Who: BOTH.
- Value: high.
- Difficulty: easy.
- What: moving the ball from the own half past midfield in one touch (GINX).
- Inputs: touch the ball hard toward the far side.
- Start: ball in the own half.
- Detect: a touch with the ball moving from the own half to beyond midfield within one tick.
- Coarse: none.
- Score: ball beyond midfield.
- Source: GINX (ONE SOURCE).
- Confidence: ONE SOURCE.

### E25 Kill
- Other names: kill.
- Family: tactics.
- Who: HUMAN.
- Value: medium.
- Difficulty: easy.
- What: stopping the ball's momentum so a teammate can take control (GINX).
- Inputs: touch the ball to reduce its speed.
- Start: ball moving fast toward the car.
- Detect: a touch with ball speed falling by more than 80% within one tick.
- Coarse: none.
- Score: ball speed after the touch.
- Source: GINX (ONE SOURCE).
- Confidence: ONE SOURCE.

### E26 Whiff
- Other names: whiff; miss.
- Family: tactics.
- Who: BOTH.
- Value: low.
- Difficulty: easy.
- What: swinging at the ball, or dodging or aerialing toward it, and missing (GINX). Counts as an error in most tactics.
- Inputs: none.
- Start: car heading to the ball.
- Detect: car within 300 uu of the ball in the air with no touch in 0.5 s.
- Coarse: none.
- Score: none; an error count.
- Source: GINX (ONE SOURCE).
- Confidence: ONE SOURCE.

### E27 Small and wide rotations
- Other names: rotations.
- Family: tactics.
- Who: HUMAN.
- Value: medium.
- Difficulty: easy.
- What: small rotations are quick touches between teammates; wide rotations give teammates space (GINX). 2v2 and 3v3 only.
- Inputs: team positioning.
- Start: team play.
- Detect: judged by eye: a teammate touches the ball and the other team car moves to the open space.
- Coarse: none.
- Score: judged by eye.
- Source: GINX (ONE SOURCE).
- Confidence: ONE SOURCE.

### E28 Back-post defence
- Other names: back post.
- Family: tactics.
- Who: BOTH.
- Value: high.
- Difficulty: easy.
- What: the defensive post farthest from the play (GINX). Staying there covers a cross.
- Inputs: position on the far post of the own goal while the ball is in the attacking half.
- Start: ball in the attacking half.
- Detect: judged by eye: own car within 1000 uu of the far goal post when the ball is in the attacking half.
- Coarse: none.
- Score: judged by eye.
- Source: GINX (ONE SOURCE).
- Confidence: ONE SOURCE.

---

## 6. Bot-only ideas

Each entry is IDEA unless marked. The physics allows them; no source has shown them.

### B01 Tick-perfect dash
- Other names: unknown.
- Family: bot-only.
- Who: BOT-ONLY.
- Value: high.
- Difficulty: bot.
- What: a jump-dodge or wave dash timed to the exact tick.
- Inputs: inputs act every tick, so the bot can time them to the tick.
- Start: as M05.
- Detect: the dash test at 120 per second with a tick-exact dodge.
- Coarse: none.
- Score: speed gain versus M05 timing.
- Source: RocketSim flip timers run on ticks (CHECKED, `Car.cpp:777-782`).
- Confidence: IDEA.

### B02 Tick-perfect flip reset
- Other names: frame-perfect reset.
- Family: bot-only.
- Who: BOT-ONLY.
- Value: high.
- Difficulty: bot.
- What: a flip reset timed to the tick (wheel contact on the ball while the flip is used).
- Inputs: place three wheels on the ball at the tick the reset is wanted.
- Start: as A05.
- Detect: A05 test with the contact on the exact tick.
- Coarse: none.
- Score: resets per air sequence.
- Source: reset mechanism CHECKED (A05). Tick timing IDEA.
- Confidence: IDEA.

### B03 Wall pogo
- Other names: wall bounce.
- Family: bot-only.
- Who: BOT-ONLY.
- Value: medium.
- Difficulty: bot.
- What: bouncing the car off a wall repeatedly.
- Inputs: repeated wall contacts with timed jumps.
- Start: car on the wall.
- Detect: three or more wall contacts within 1 s with the car airborne in between.
- Coarse: none.
- Score: airtime kept.
- Source: wheel contacts with the wall count as ground (CHECKED, `Car.cpp:105-114`).
- Confidence: IDEA.

### B04 Ground pogo (bot form)
- Other names: see A10.
- Family: bot-only.
- Who: BOTH.
- Value: low.
- Difficulty: bot.
- What: see A10. Bots can time it exactly.
- Inputs: see A10.
- Start: see A10.
- Detect: see A10.
- Coarse: none.
- Score: see A10.
- Source: GINX (ONE SOURCE) and Dignitas (ONE SOURCE) via A10.
- Confidence: ONE SOURCE.

### B05 Hood or nose juggling
- Other names: juggling.
- Family: bot-only.
- Who: BOT-ONLY.
- Value: medium.
- Difficulty: bot.
- What: keeping the ball up with repeated small touches on the hood or nose.
- Inputs: touches spaced at least 2 ticks apart (the extra-hit rule).
- Start: ball near the car.
- Detect: touches within 5 ticks of each other with the ball above 120 uu.
- Coarse: none.
- Score: touches per second.
- Source: `Ball.cpp:262` (CHECKED for the 2-tick spacing).
- Confidence: IDEA.

### B06 Perfect air-dribble carry
- Other names: perfect carry.
- Family: bot-only.
- Who: BOT-ONLY.
- Value: high.
- Difficulty: bot.
- What: an air dribble held with no drift for seconds.
- Inputs: a planned sequence of touches.
- Start: as A01.
- Detect: A01 test held for more than 5 s with the ball within 200 uu of the car.
- Coarse: none.
- Score: carry time.
- Source: no source found.
- Confidence: IDEA.

### B07 Upside-down play
- Other names: inverted driving.
- Family: bot-only.
- Who: BOT-ONLY.
- Value: medium.
- Difficulty: bot.
- What: driving and touching with the car upside down. Auto-flip starts after 0.4 s upside down (constant read, use not read).
- Inputs: keep the car inverted with air roll.
- Start: car inverted.
- Detect: `u.z < -0.5` for more than 1 s with a touch.
- Coarse: none.
- Score: touches while inverted.
- Source: `RLConst.h:128` (value read).
- Confidence: IDEA.

### B08 Sustained hover on boost
- Other names: hover.
- Family: bot-only.
- Who: BOT-ONLY.
- Value: medium.
- Difficulty: bot.
- What: M14 held for seconds.
- Inputs: boost at about 61% of full thrust (section 9).
- Start: as M14.
- Detect: M14 test for more than 3 s.
- Coarse: none.
- Score: hover time.
- Source: constants read; the 61% is DERIVED (section 9).
- Confidence: IDEA.

### B09 Half-flip chain
- Other names: chained half flips.
- Family: bot-only.
- Who: BOT-ONLY.
- Value: medium.
- Difficulty: bot.
- What: half flips in sequence without a pause on the ground.
- Inputs: M04 repeated on landing.
- Start: ground at speed.
- Detect: two M04 tests within 1 s.
- Coarse: none.
- Score: speed kept over the chain.
- Source: M04 mechanism (two sources); chaining is IDEA.
- Confidence: IDEA.

### B10 Reaction-perfect demo dodge
- Other names: perfect dodge.
- Family: bot-only.
- Who: BOT-ONLY.
- Value: medium.
- Difficulty: bot.
- What: dodging every demolition the moment it is possible.
- Inputs: E13 triggered at the first tick the demolition is possible.
- Start: as E13.
- Detect: E13 test within one tick of the first possible demolition.
- Coarse: none.
- Score: demolitions avoided.
- Source: demo rule CHECKED (`Arena.cpp:~376`).
- Confidence: IDEA.

### B11 Planned pinches
- Other names: planned pinch.
- Family: bot-only.
- Who: BOT-ONLY.
- Value: high.
- Difficulty: bot.
- What: pinch shots planned several seconds ahead.
- Inputs: simulated plans.
- Start: as the pinch family (P01 to P13).
- Detect: any P test with the plan made more than 2 s earlier.
- Coarse: none.
- Score: goals from planned pinches.
- Source: no source found.
- Confidence: IDEA.

### B12 Tool-assisted flick timing
- Other names: exact flick.
- Family: bot-only.
- Who: BOT-ONLY.
- Value: high.
- Difficulty: bot.
- What: flick timing within one tick of the ideal.
- Inputs: exact tick.
- Start: any flick.
- Detect: F-family test with the flip at the ideal tick.
- Coarse: none.
- Score: ball speed.
- Source: no source found.
- Confidence: IDEA.

### B13 Kickoff sync
- Other names: exact kickoff.
- Family: bot-only.
- Who: BOT-ONLY.
- Value: high.
- Difficulty: bot.
- What: the kickoff boost and flip start on the first legal tick.
- Inputs: exact tick.
- Start: kickoff.
- Detect: M02 test with the flip on the first legal tick.
- Coarse: none.
- Score: speed at first touch.
- Source: no source found.
- Confidence: IDEA.

### B14 Boost-optimal routing
- Other names: optimal route.
- Family: bot-only.
- Who: BOT-ONLY.
- Value: high.
- Difficulty: bot.
- What: routes that use exact boost cost per tick and pad timers.
- Inputs: planned routes.
- Start: any.
- Detect: boost used versus shortest route.
- Coarse: none.
- Score: boost saved per goal.
- Source: boost use rate read as a constant.
- Confidence: IDEA.

### B15 Double extra-impulse touch
- Other names: double hit.
- Family: bot-only.
- Who: BOT-ONLY.
- Value: medium.
- Difficulty: bot.
- What: two hits two ticks apart, each adding the extra impulse.
- Inputs: touches on tick t and t+2.
- Start: ball near the car.
- Detect: two touches with a tick gap of exactly 2.
- Coarse: none.
- Score: ball speed after the second touch.
- Source: `Ball.cpp:262` (CHECKED).
- Confidence: IDEA.

### B16 Auto-flip exploitation
- Other names: auto-flip use.
- Family: bot-only.
- Who: BOT-ONLY.
- Value: low.
- Difficulty: bot.
- What: using the auto-flip impulse to reposition.
- Inputs: upside-down state for 0.4 s.
- Start: car inverted.
- Detect: auto-flip starts and the car moves more than 200 uu in the next 0.5 s.
- Coarse: none.
- Score: position gained.
- Source: `RLConst.h:126-130` (values read).
- Confidence: IDEA.

### B17 Wall-to-goal chain
- Other names: wall chain.
- Family: bot-only.
- Who: BOT-ONLY.
- Value: medium.
- Difficulty: bot.
- What: a chain of wall contacts between touches.
- Inputs: planned wall contacts.
- Start: car near a wall.
- Detect: three or more wall contacts within 2 s before a goal.
- Coarse: none.
- Score: goal.
- Source: no source found.
- Confidence: IDEA.

### B18 Tick ordering
- Other names: none.
- Family: bot-only.
- Who: BOT-ONLY.
- Value: low.
- Difficulty: bot.
- What: acting before the rival in the same tick. This is an artefact of the simulator's update order, not a move in the real game. Listed only so bot authors do not build on it.
- Inputs: none.
- Start: none.
- Detect: not applicable.
- Coarse: none.
- Score: none.
- Source: not applicable.
- Confidence: UNSURE.

### B19 Planned flip reset set-up
- Other names: planned reset.
- Family: bot-only.
- Who: BOT-ONLY.
- Value: high.
- Difficulty: bot.
- What: planning a reset several touches ahead, by finding the flight that brings three wheels to the ball.
- Inputs: search over flights.
- Start: airborne with a reset available.
- Detect: A05 test on a planned flight.
- Coarse: none.
- Score: resets that come from planned flights.
- Source: reset mechanism CHECKED (A05).
- Confidence: IDEA.

### B20 Freeplay discoveries
- Other names: none.
- Family: bot-only.
- Who: BOTH.
- Value: medium.
- Difficulty: unknown.
- What: a 2025 opinion piece names three techniques found in freeplay without defining them: a stall that runs into an air dribble, reading a reset off its axis, and moving from the ceiling into a carry on the ground.
- Inputs: unknown.
- Start: unknown.
- Detect: unknown.
- Coarse: none.
- Score: unknown.
- Source: RocketLeagueConfigs (ONE SOURCE, opinion piece).
- Confidence: UNSURE.

---

## 6b. Ball control and shooting (C)

Written by Claude from common usage: no source was fetched for these definitions, and the numbers are proposals.

### C01 Ground dribble (hood carry)
- Other names: unknown.
- Family: control and shooting.
- Who: BOTH.
- Value: high.
- Difficulty: medium.
- What: driving with the ball resting on the car.
- Inputs: match the ball's speed, get under it, then correct with small steering and throttle changes.
- Start: ball rolling or bouncing low; car close to its speed.
- Detect: ball between 100 and 220 uu high and within 120 uu of the car sideways, car `on_ground`, for more than 1 s.
- Score: seconds carried, and distance gained towards their goal.
- Source: none fetched.
- Confidence: common usage, UNSURE for the numbers.

### C02 Bounce dribble
- Other names: unknown.
- Family: control and shooting.
- Who: BOTH.
- Value: high.
- Difficulty: hard.
- What: pushing the ball forward so it keeps bouncing low in front of the car, hard to challenge.
- Inputs: touch the ball just after each bounce, soft enough to reach the next one first.
- Start: ball bouncing below about 400 uu ahead of the car.
- Detect: three or more touches by the same car, `on_ground`, each after a floor bounce and at most 1.5 s apart, no rival touch between.
- Score: touches in a row, and distance gained.
- Source: none fetched.
- Confidence: common usage, UNSURE for the numbers.

### C03 Power shot
- Other names: unknown.
- Family: control and shooting.
- Who: BOTH.
- Value: high.
- Difficulty: medium.
- What: hitting the ball as hard as possible with the nose, usually with a front or diagonal dodge into it.
- Inputs: arrive at speed with the ball in front; jump and dodge so the nose meets the ball in the first 0.15 s of the dodge.
- Start: ball in front, car above 1400 uu/s.
- Detect: ball speed above 2800 uu/s after the touch and heading into their net, no surface touching the ball during the hit (else it is a pinch).
- Score: ball speed towards the net.
- Source: none fetched.
- Confidence: common usage, UNSURE for the numbers.

### C04 Catch
- Other names: unknown.
- Family: control and shooting.
- Who: BOTH.
- Value: high.
- Difficulty: hard.
- What: taking the speed out of a falling or bouncing ball so it stays on the car.
- Inputs: get under the landing point and let the car give way: slow down, or meet the ball while falling.
- Start: ball coming down.
- Detect: ball speed relative to the car above 700 uu/s before the touch and below 200 uu/s for the next 0.5 s, within 230 uu.
- Score: relative speed 0.5 s after the touch.
- Source: none fetched.
- Confidence: common usage, UNSURE for the numbers.

### C05 Half volley
- Other names: unknown.
- Family: control and shooting.
- Who: BOTH.
- Value: medium.
- Difficulty: medium.
- What: shooting the ball just as it leaves the floor after a bounce.
- Inputs: time the arrival for the bounce; dodge through the ball.
- Start: ball about to bounce in front of the car.
- Detect: a touch at most 0.15 s after a floor bounce, ball speed above 2300 uu/s after it.
- Score: ball speed towards the net.
- Source: none fetched.
- Confidence: common usage, UNSURE for the numbers.

### C06 Air-roll shot
- Other names: unknown.
- Family: control and shooting.
- Who: BOTH.
- Value: high.
- Difficulty: medium.
- What: turning the car in the air so its flattest or hardest part meets the ball and sets the direction.
- Inputs: jump or fly; roll so the chosen face points at the target; dodge if there is time.
- Start: ball above the ground, car in the air.
- Detect: an airborne touch with the car rolled more than 45 degrees from level, ball heading into their net after it.
- Score: angle between the ball's path and the target.
- Source: none fetched.
- Confidence: common usage, UNSURE for the numbers.

### C07 Lob and chip
- Other names: unknown.
- Family: control and shooting.
- Who: BOTH.
- Value: medium.
- Difficulty: medium.
- What: lifting the ball over a rival who came too close.
- Inputs: touch the ball low with the nose, or flick it gently from the car.
- Start: rival within 1500 uu between ball and goal.
- Detect: a touch after which the ball passes over a rival by more than 150 uu within 1.5 s.
- Score: ball still ours after it lands.
- Source: none fetched.
- Confidence: common usage, UNSURE for the numbers.

### C08 Cut with the ball
- Other names: unknown.
- Family: control and shooting.
- Who: BOTH.
- Value: high.
- Difficulty: hard.
- What: changing direction sharply with the ball while a rival commits.
- Inputs: carry the ball; steer it off to one side; powerslide after it.
- Start: C01 going on, a rival closing in.
- Detect: C01 before and after, with the direction of travel changing by more than 45 degrees within 1 s.
- Score: distance to the rival after the cut.
- Source: none fetched.
- Confidence: common usage, UNSURE for the numbers.

### C09 Pass
- Other names: unknown.
- Family: control and shooting.
- Who: BOTH.
- Value: high in teams.
- Difficulty: medium.
- What: playing the ball to where a teammate gets there first; off the backboard or a wall counts too.
- Inputs: look for the space in front of a teammate, not at the teammate.
- Start: a teammate with a free path.
- Detect: our touch, then a teammate's touch at most 3 s later with no rival touch between.
- Score: the teammate's shot, or possession kept. Team modes only.
- Source: none fetched.
- Confidence: common usage, UNSURE for the numbers.

### C10 Self pass off the wall
- Other names: unknown.
- Family: control and shooting.
- Who: BOTH.
- Value: medium.
- Difficulty: medium.
- What: playing the ball against a wall past a rival and collecting it.
- Inputs: hit the ball at an angle to the wall and drive the short way.
- Start: ball near a side wall, a rival ahead.
- Detect: our touch, a wall bounce, our touch again at most 3 s later, with a rival passed in between.
- Score: possession kept past the rival.
- Source: none fetched.
- Confidence: common usage, UNSURE for the numbers.

### C11 Wall dribble
- Other names: unknown.
- Family: control and shooting.
- Who: BOTH.
- Value: medium.
- Difficulty: hard.
- What: keeping the ball close while driving on the wall.
- Inputs: follow the ball up the wall and correct with small touches.
- Start: ball rolling up a side wall.
- Detect: two or more touches by the same car on a wall (`on_ground`, height above 200 uu) at most 1.5 s apart.
- Score: height and speed kept for an A02 start.
- Source: none fetched.
- Confidence: common usage, UNSURE for the numbers.

### C12 Steal
- Other names: unknown.
- Family: control and shooting.
- Who: BOTH.
- Value: high.
- Difficulty: medium.
- What: taking the ball off a rival who carries it, and keeping it.
- Inputs: arrive from the side of the ball they do not cover; low, with the nose.
- Start: a rival in C01 or C02.
- Detect: a rival's C01 or C02 ends with our touch, and the next touch is ours as well.
- Score: possession 2 s later.
- Source: none fetched.
- Confidence: common usage, UNSURE for the numbers.

---

## 7. Names checked against sources, and named bots

| name | result | source |
|---|---|---|
| Hel-jump | ONE SOURCE (search summary; the official page returned 403) | community spotlight |
| Zap dash | ONE SOURCE (Dignitas definition: speed move after a speed flip landing) | Dignitas five new mechanics |
| Wall dash (walldash) | ONE SOURCE (Dignitas: chain dash on the wall) | Dignitas wavedash overview |
| Ledge dash | described by the owner's notes, 29 December 2026 | MSG-0108 |
| Curve dash | ONE SOURCE (Dignitas) | Dignitas wavedash overview |
| Psycho | described by the owner's notes, 29 December 2026 | MSG-0108 |
| Mognus | described by the owner's notes, 29 December 2026 | MSG-0108 |
| Breezi | TWO SOURCES (two Dignitas pages, same author) | Dignitas |
| Pogo | ONE SOURCE with steps (Dignitas); GINX glossary also defines it | Dignitas, GINX |
| Aztral pinch | ONE SOURCE (GINX) | GINX |
| Kuxir pinch | TWO SOURCES (GINX, Dignitas) | GINX, Dignitas |
| Turtle flick | described by the owner's notes, 29 December 2026 | MSG-0108 |
| Tornado flick | described by the owner's notes, 29 December 2026 | MSG-0108 |

Named bots: the Nexto/Necto README (github.com/rolv-arild/necto) lists no mechanics; it gives a rank estimate for Nexto (top 0.12% in 1v1) and says the project is no longer worked on. BotimusPrime README (github.com/Darxeal/BotimusPrime) lists no mechanics. No README for Seer, Element, Immortal, Ripple, Opti, GoslingUtils, Kamael, Bumblebee or Beast from the East was reached. No named bot has a DOCUMENTED move in this catalogue.

---

## 9. Derived numbers

All arithmetic is from CHECKED lines (section 0). Units uu and uu/s.

### 9.1 Dodge speed change at forward speeds 0, 1000, 1400 and 2200 uu/s
Ratio `r = |v_forward| / 2300`. Forward scale `(maxScaleX - 1) r + 1` with maxScaleX 1.0 (forward) or 2.5 (backward, times 16/15). Side scale `(1.9 - 1) r + 1`.

| speed | front (forward change) | back (forward change) | side (magnitude change) | diagonal (magnitude change) |
|---|---|---|---|---|
| 0 | +500 | -533 | +500 | +500 |
| 1000 | +500 | -881 | +218 | +440 |
| 1400 | +500 | -1020 | +200 | +437 |
| 2200 | +500 | -1299 | +189 | +437 |

Method: front `500 * 1 = 500`. Back `500 * ((2.5 - 1) r + 1) * 16/15`, in the reverse direction, so it cuts forward speed. Side: `sqrt(v^2 + s^2) - v` with `s = 500 * (0.9 r + 1)`. Diagonal: forward `353.6` plus sideways `353.6 * (0.9 r + 1)`, magnitude minus `v`.
The car's speed is capped at 2300 uu/s after every tick (CHECKED, `Car.cpp:190-191`), so a front, side or diagonal dodge at 2200 uu/s gains at most 100.

### 9.2 What a flip cancel changes
The impulse (9.1) is applied once at flip start (`Car.cpp:757`). The cancel changes the pitch torque only: `pitchScale = 1 - |pitch|` (`Car.cpp:612-626`). A full cancel stops nose rotation during the 0.65 s torque phase. Speed gained comes from the impulse; the cancel limits how far the nose rotates after it.

### 9.3 Wave dash timing
- A flip is processed only in the air (`Car.cpp:697`). The dodge must be pressed while `on_ground` is false.
- Time to ground from height `h` at gravity 650 uu/s^2, from rest: `sqrt(2h/650)`. h = 20: 0.248 s. h = 50: 0.392 s. h = 100: 0.555 s. h = 200: 0.784 s.
- Flip available up to 1.25 s after the jump (`Car.cpp:305`).
- Net speed gain over a plain landing is not derived; it depends on ground friction, which was not read.

### 9.4 Stall drop
Model: after a flip with zero dodge, vertical velocity starts at `v0`, gravity acts each tick, and for flip time 0.15 to 0.65 s, `vz *= 0.65` per tick while falling (`Car.cpp:777-782`).

| starting vz | drop over the 0.65 s flip window |
|---|---|
| 0 | 16.7 uu |
| -300 uu/s | 66.4 uu |
| -1000 uu/s | 182 uu |
| plain fall, no flip, from rest | 139 uu |

Assumption: gravity applied before damping within a tick. The code order is not confirmed.

### 9.5 Ball extra hit added speed
Added speed = `s * f(s)`, `s = min(relSpeed, 4600)`, `f` from `RLConst.h:496-502`, times scale 1 (`MutatorConfig.h:55`).

| relative speed s | f(s) | added speed |
|---|---|---|
| 0 | 0.650 | 0 |
| 500 | 0.650 | 325 |
| 1000 | 0.622 | 622 |
| 1500 | 0.594 | 892 |
| 2000 | 0.567 | 1133 |
| 2300 | 0.550 | 1265 |
| 3000 | 0.474 | 1422 |
| 3500 | 0.420 | 1469 (peak, about s = 3500 to 3700) |
| 4000 | 0.365 | 1461 |
| 4600 and above | 0.300 | 1380 |

The factor and cap are CHECKED; the peak is DERIVED.

### 9.6 Supersonic upkeep
In the air the code applies no drag (search only, one check), so speed holds until a force acts. The supersonic flag holds at 2100 uu/s for up to 1 s, then needs 2200 (`Car.cpp:151-156`). Ground friction was not read.

### 9.7 Hover balance
Full air boost 1058.3 uu/s^2 (constant `RLConst.h:60`), gravity 650 uu/s^2 (`RLConst.h:12`). Thrust needed: 650 / 1058.3 = 61.4% of full air boost. Use site not read, so this is DERIVED from constants.

### 9.8 Flip reset contact
Ball radius 91.25 uu (`RLConst.h:117`). Three wheel rays must hit the ball (`Car.cpp:105-114`). The exact distance from car origin to ball centre is not derived; it depends on wheel offsets, suspension rest lengths and wheel radius in `CarConfig.cpp`. Octane front suspension rest 38.755 uu, back 37.055 uu; front wheel offset (51.25, 25.90, 20.755) uu. Reach not computed.

---

## 10. Table

| mechanic | who | value | counted by existing tools? | detectable from full state? | detectable from 15 per second recordings? |
|---|---|---|---|---|---|
| P01 Ground pinch | BOTH | high | no | yes | partly |
| P02 Wall pinch | BOTH | high | no | yes | partly |
| P03 Corner pinch | BOTH | high | no | yes | partly |
| P04 Ceiling pinch | BOTH | high | no | yes | partly |
| P05 Kuxir pinch | HUMAN | high | no | yes | partly |
| P06 Aztral pinch | HUMAN | high | no | yes | partly |
| P07 Team pinch | HUMAN | low (1v1) | no | yes (needs team data) | no |
| P08 Pinch off car | BOTH | medium | no | yes | partly |
| P09 Post pinch | BOTH | medium | no | yes | no |
| P10 Crossbar pinch | BOTH | medium | no | yes | no |
| P11 Double pinch | BOTH | medium | no | yes | partly |
| P12 Backboard pinch | BOTH | medium | no | yes | yes |
| P13 Wall-to-ceiling pinch | BOTH | high | no | yes | yes |
| M01 Speed flip | BOTH | high | no | yes | partly |
| M02 Kickoff speed flip | BOTH | high | no | yes | partly |
| M03 Flip cancel | BOTH | high | no | yes | no |
| M04 Half flip | BOTH | high | no | yes | yes |
| M05 Wave dash | BOTH | high | partly | yes | partly |
| M06 Walldash | BOTH | medium | no | yes | partly |
| M07 Zap dash | BOTH | medium | no | yes | partly |
| M08 Hel-jump | BOTH | medium | no | yes | partly |
| M09 Chain dash | BOTH | medium | no | yes | partly |
| M10 Curve dash | BOTH | medium | no | yes | partly |
| M11 Ledge dash | BOTH | medium | no | yes | partly |
| M12 Landing dash | BOTH | medium | partly | yes | partly |
| M13 Supersonic upkeep | BOTH | high | yes | yes | yes |
| M14 Hover on boost | BOTH | medium | no | yes | yes |
| M15 Stall | BOTH | medium | no | yes | partly |
| M16 Fast aerial | BOTH | high | no | yes | yes |
| M17 Diagonal dodge | BOTH | medium | no | yes | yes |
| M18 Boost feathering | BOTH | high | no | yes | yes |
| M19 Boost routing | BOTH | high | no | yes | yes |
| M20 Landing recovery | BOTH | medium | no | yes | yes |
| M21 Bunny hop | BOTH | low | no | yes | yes |
| M22 Wall run | BOTH | medium | no | yes | yes |
| M23 Boost release | BOTH | medium | no | yes | yes |
| M24 Powerslide turn | BOTH | medium | no | yes | yes |
| M25 Side dodge | BOTH | medium | partly | yes | yes |
| M26 Front dodge | BOTH | medium | partly | yes | yes |
| M27 Back dodge | BOTH | medium | yes | yes | yes |
| M28 Ground-to-wall transfer | BOTH | medium | no | yes | yes |
| M29 Amalix jump | HUMAN | medium | no | yes | partly |
| F01 45 flick | BOTH | high | partly | yes | partly |
| F02 90 flick | BOTH | high | no | yes | partly |
| F03 180 backflip flick | BOTH | high | no | yes | partly |
| F04 Musty flick | BOTH | high | no | yes | partly |
| F05 Breezi flick | HUMAN | high | no | yes | partly |
| F06 Mognus flick | BOTH | high | no | yes | partly |
| F07 Delayed flick | BOTH | high | no | yes | partly |
| F08 Reverse flick | BOTH | medium | no | yes | partly |
| F09 Backflick | BOTH | medium | no | yes | partly |
| F10 Side flick | BOTH | medium | no | yes | yes |
| F11 Front flick | BOTH | medium | no | yes | yes |
| F12 Air-roll flick | BOTH | medium | no | yes | partly |
| F13 Double-tap flick | BOTH | high | no | yes | partly |
| F14 Hook shot | HUMAN | medium | no | yes | partly |
| F15 Bounce-dribble flick | BOTH | medium | no | yes | partly |
| F16 Wall flick | BOTH | medium | no | yes | yes |
| F17 Ceiling flick | BOTH | medium | no | yes | yes |
| F18 Turtle flick | BOTH | style | no | yes | partly |
| F19 Tornado flick | BOTH | high | no | yes | partly |
| F20 Evoh flick | HUMAN | high | no | yes | partly |
| F21 Luther flick | HUMAN | high | no | yes | partly |
| F22 Athena flick | HUMAN | medium | no | yes | partly |
| A01 Air dribble (ground) | BOTH | high | partly | yes | partly |
| A02 Air dribble (wall) | BOTH | high | no | yes | partly |
| A03 Bounce air dribble | BOTH | high | no | yes | partly |
| A04 Air dribble carry | BOTH | high | no | yes | partly |
| A05 Flip reset | BOTH | high | partly | yes | partly |
| A06 Multiple resets | BOTH | high | no | yes | partly |
| A07 Chained resets | BOTH | high | no | yes | partly |
| A08 Wall reset | BOTH | high | no | yes | partly |
| A09 Inverted reset | BOTH | high | no | yes | yes |
| A10 Pogo | BOTH | medium | no | yes | partly |
| A11 Preflip reset | BOTH | high | no | yes | partly |
| A12 Musty finish | HUMAN | high | no | yes | partly |
| A13 Breezi finish | HUMAN | high | no | yes | partly |
| A14 Double tap | BOTH | high | no | yes | yes |
| A15 Triple tap | HUMAN | high | no | yes | yes |
| A16 Psycho | BOTH | high | no | yes | partly |
| A17 Redirect | BOTH | high | no | yes | yes |
| A18 Ceiling shot | BOTH | high | no | yes | partly |
| A19 Ceiling dribble | BOTH | high | partly | yes | partly |
| A20 Tornado spin | HUMAN | style | no | yes | partly |
| A21 Air-roll control | BOTH | medium | no | yes | partly |
| A22 Air stall | BOTH | see M15 | no | see M15 | see M15 |
| A23 Air dunk | BOTH | medium | no | yes | yes |
| A24 Backboard read | BOTH | medium | no | judged by eye | no |
| A25 360 aerial | HUMAN | style | no | yes | yes |
| A26 Aerial boost touch | BOTH | high | no | yes | yes |
| A27 Air juggle | BOTH | medium | no | yes | yes |
| A28 Nose touch | HUMAN | medium | no | yes | partly |
| A29 Squishy save | BOTH | medium | no | yes | partly |
| A30 Athena flick, air form | HUMAN | see F22 | no | see F22 | see F22 |
| E01 Shadow defence | BOTH | high | no | judged by eye (with a test) | yes |
| E02 Fake challenge | BOTH | high | no | yes | yes |
| E03 50/50 | BOTH | high | no | yes | yes |
| E04 Low 50 | BOTH | high | no | yes | yes |
| E05 High 50 | BOTH | high | no | yes | yes |
| E06 Cut | BOTH | high | no | judged by eye (with a test) | partly |
| E07 Dunk (defence) | BOTH | medium | no | yes | yes |
| E08 Backboard clear | BOTH | high | no | yes | yes |
| E09 Goal-line save | BOTH | high | no | yes | yes |
| E10 Boost starving | BOTH | high | no | yes | yes |
| E11 Bump | BOTH | medium | no | yes | yes |
| E12 Demolition | BOTH | high | yes | yes | yes |
| E13 Demo dodge | BOTH | high | no | yes | partly |
| E14 Fake attack | BOTH | medium | no | yes | partly |
| E15 Cheating up | HUMAN | medium | no | judged by eye | partly |
| E16 Delay | HUMAN | medium | no | judged by eye | partly |
| E17 Cheat kickoff | BOTH | high | no | yes | yes |
| E18 Delay kickoff | BOTH | medium | no | yes | yes |
| E19 Corner kickoff | BOTH | high | no | yes | yes |
| E20 Diagonal kickoff | BOTH | high | no | yes | yes |
| E21 Center kickoff | BOTH | medium | no | yes | yes |
| E22 Kickoff counter | BOTH | high | no | yes | yes |
| E23 Rule 1 | HUMAN | medium | no | yes | yes |
| E24 Clear | BOTH | high | no | yes | yes |
| E25 Kill | HUMAN | medium | no | yes | yes |
| E26 Whiff | BOTH | low | no | yes | yes |
| E27 Rotations | HUMAN | medium | no | judged by eye | no |
| E28 Back-post defence | BOTH | high | no | judged by eye (with a test) | yes |
| B01 to B20 bot ideas | BOT-ONLY | various | no | mostly no | mostly no |
| C01 Ground dribble (hood carry) | BOTH | high | no | yes | partly |
| C02 Bounce dribble | BOTH | high | no | yes | partly |
| C03 Power shot | BOTH | high | no | yes | partly |
| C04 Catch | BOTH | high | no | yes | partly |
| C05 Half volley | BOTH | medium | no | yes | partly |
| C06 Air-roll shot | BOTH | high | no | yes | partly |
| C07 Lob and chip | BOTH | medium | no | yes | partly |
| C08 Cut with the ball | BOTH | high | no | yes | partly |
| C09 Pass | BOTH | high in teams | no | yes | partly |
| C10 Self pass off the wall | BOTH | medium | no | yes | partly |
| C11 Wall dribble | BOTH | medium | no | yes | partly |
| C12 Steal | BOTH | high | no | yes | partly |

Count: 13 pinches, 29 movement, 22 flicks, 30 air (A22 and A30 are merged duplicates kept for ids), 28 defence and tactics, 20 bot-only. Total 142 ids. Ids F02, F06, F18, F19, M11, A16 have no source and carry "no source found" lines.

---

## 11. Ranking for 1v1 bots

For any 1v1 bot. The ranking uses value, source strength, and how far the test can be run on full state.

### For winning
1. A05 Flip reset (three-wheel contact in the air). Gives a second dodge in the air, which makes an aerial attack hard to read; CHECKED mechanism; four sources for the definition.
2. M13 Supersonic upkeep. Speed for little boost; CHECKED flag rule.
3. M18 Boost feathering. Saves boost; constant read.
4. M19 Boost routing. Pad amounts from a stats guide (ONE SOURCE).
5. M01 Speed flip. Fastest recovery and kickoff; two sources and the dodge formula.
6. M02 Kickoff speed flip. The first touch of a game.
7. M04 Half flip. Fast turn; two sources.
8. M05 Wave dash. Speed on landing; three sources, timing derived.
9. M16 Fast aerial. Reaches balls quickly in the air.
10. F01 45-degree flick. Most common aerial touch for power (ONE SOURCE).
11. F03 180 backflip flick. Power shot (ONE SOURCE).
12. E01 Shadow defence. Stops attacks with no boost cost (ONE SOURCE).
13. E03 50/50. Decides possession.
14. E24 Clear. One-touch clear from the own half (ONE SOURCE).
15. E10 Boost starving. Cuts the rival's speed.
16. E12 Demolition. Respawn 3 s.
17. A14 Double tap. Two sources; scores from the backboard.
18. A18 Ceiling shot. Two sources; a high-ball scoring route.
19. A17 Redirect. Catches goalies out (ONE SOURCE).
20. E22 Kickoff counter. Wins the ball back after the rival's kickoff.

### For style
1. F04 Musty flick. Three sources; visible and known.
2. A12 Musty finish. Reset then musty: style and points.
3. A06 Multiple flip resets. Style; mechanism CHECKED via A05.
4. A09 Inverted flip reset. Style; `u.z < -0.5` detectable.
5. A11 Preflip reset. Style; the 1.25 s window (CHECKED).
6. F05 Breezi flick. Two sources; a multi-step aerial.
7. M15 Stall. Two sources; a flip with no dodge (CHECKED mechanism).
8. A29 Squishy save. Two sources; defensive style.
9. P05 Kuxir pinch. Two sources.
10. P06 Aztral pinch. ONE SOURCE.
11. F21 Luther flick. ONE SOURCE; the ball pinched across the ground.
12. F20 Evoh flick. ONE SOURCE; a dribble pop-up.
13. A10 Pogo. Two sources; leads into resets.
14. A20 Tornado spin. ONE SOURCE; the breezi opening.
15. A25 360 aerial. Visible; testable from the forward vector.
16. A15 Triple tap. Three touches in the air.
17. A19 Ceiling dribble. Visible; testable from height.
18. M29 Amalix jump. ONE SOURCE; keeps the flip.
19. M07 Zap dash. ONE SOURCE; a speed move after a speed flip.
20. M08 Hel-jump. ONE SOURCE (summary); a reset-giving jump.

---

## 12. Sources

### Physics (RocketSim, public simulator)
- `Sim/Car/Car.cpp`: lines 105-114 (wheel contacts), 151-156 (supersonic), 305 and 697 (flip window and air-only flip), 557 (jump continuation), 602 (isFlipping), 612-627 (dodge torque and cancel), 644-649 (pitch lock), 683-687 (ground clears flip state), 721-760 (dodge impulse), 777-782 (damping).
- `Sim/btVehicleRL/btVehicleRL.cpp`: 128-149 (wheel ray hits any object).
- `Sim/Ball/Ball.cpp`: 262-288 (extra hit, two-tick rule, factor).
- `Sim/Arena/Arena.cpp`: 47 (ball damping), 359 (bump condition), ~376 (demo default).
- `RLConst.h`: 12, 60, 94-98, 117, 126-130, 146, 496-520.
- `Sim/Car/CarConfig/CarConfig.cpp`: wheel and suspension values (Octane).
- `Sim/MutatorConfig/MutatorConfig.h`: 55 (extra hit scale).

### Web, read in full or in part (fetched)
- GINX terminology: https://www.ginx.tv/en/?p=16086
- Keymap speed flip trainer: https://keymap.io/games/rocket-league/speed-flip/
- GamePress flip cancel tutorial: https://www.gamepressunited.com/rocket-league-blog/flip-cancel-tutorial/
- TheSpike wave dash guide: https://www.thespike.gg/rocket-league/beginner-guides/how-to-wave-dash-guide
- Dignitas flips and flicks: https://dignitas.gg/articles/blogs/rocket-league/13430/get-creative-in-rocket-league-a-mechanical-guide-to-flips-and-flicks
- Dignitas five new mechanics: https://dignitas.gg/articles/five-new-mechanics-to-spice-up-your-game
- Dignitas breezi flick: https://dignitas.gg/articles/how-to-breezi-flick-in-rocket-league
- Dignitas pinch guide: https://dignitas.gg/articles/the-art-of-the-pinch-a-rocket-league-guide
- Dignitas wavedash overview: https://dignitas.gg/articles/wavedashing-in-rocket-league-a-comprehensive-overview
- Dignitas Joreuz flicks: https://dignitas.gg/articles/a-rocket-league-guide-to-flicks-with-joreuz
- GamePress advanced moves: https://www.gamepressure.com/rocketleague/advanced-moves/z77a78
- GameRant maneuvers guide: https://www.gamerant.com/rocket-league-best-maneuvers-guide/
- GameRant new trick, 2025 (disputed): https://gamerant.com/rocket-league-new-trick-technique-discovery/
- RocketLeagueConfigs freeplay article: https://rocketleagueconfigs.com/freeplay-mechanical-discovery-zen-apparentlyjack-ssl/
- Necto README: https://github.com/rolv-arild/necto
- BotimusPrime README: https://github.com/Darxeal/BotimusPrime
- RLGym reward functions page (only a user example): https://rlgym.org/Rocket%20League/Configuration%20Objects/reward_functions

### Web, search summary only (not fetched)
- Upcomer speed flip; EarlyGame and Dotesports flip reset; Progameguides Sideswipe reset; Destructoid ground reset; Oregon State blog on Necto; Sheep Esports stats guide; community spotlight on hel-jump (page returned 403).
- Low-authority pages, not used for numbers: ora.it.com, aoeah.com, and a glossary site whose pages are mostly payment mirrors.

### Refused or failed
- Samuelpmish physics notes: redirect to smish.dev, then 404.
- RLUtilities README: 404 and 403.
- Liquipedia flip reset: 403.
- Fandom flip reset: 402.
- Community spotlight, official hel-jump page: 403.
- EarlyGame most important mechanics: 401.
- RLBot wiki: redirect notice only.
- Reddit: not fetched.
- Seer, Element, Immortal, Ripple, Opti, GoslingUtils, Kamael, Bumblebee: no README reached.

### Searched, nothing usable
- Ground-to-wall transfer.
- RLGym built-in reward list (only a user example).
- ballchasing.com stat glossary (column names only).

### Least sure about
- Hel-jump definition (a summary of a page that refused the fetch).
- Zap dash steps (one source; no timing).
- Breezi and Luther step detail.
- Every UNSURE timing; few human timings have numbers in any source.
- Wave-dash net gain (not derived).
- Stall drop figures (depend on gravity and damping order within a tick).
- Flip-reset wheel reach (not derived).
- Boost, throttle, steering, powerslide and auto-flip use sites (constants read, not the code that uses them).
