"""Plays 1v1 matches in the real Rocket League through RLBotServer and records the results.

python tools/real_match.py --blue "<command>" --orange "<command>" [--matches 1] [--port 26234] [--log results/real.jsonl]
A command of "psyonix" uses the built-in All-Star bot. RLBotServer and the game must be running (tools/start_game.sh).
"""
import argparse, json, os, shlex, signal, subprocess, time
from pathlib import Path
import numpy as np
from rlbot import flat
from rlbot.managers import MatchManager
from rlbot.config import load_player_loadout

a = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
a.add_argument("--blue", required=True); a.add_argument("--orange", required=True)
a.add_argument("--blue-name", default="Blue"); a.add_argument("--orange-name", default="Orange")
a.add_argument("--blue-loadout"); a.add_argument("--orange-loadout")  # Default: our Octane, for either side.
a.add_argument("--blue-agent"); a.add_argument("--orange-agent")  # For bots that announce a fixed id.
a.add_argument("--matches", type=int, default=1); a.add_argument("--port", type=int, default=26234)
a.add_argument("--map", default="Stadium_P"); a.add_argument("--log", default="results/real.jsonl")
a.add_argument("--limit", type=float, default=0, help="stop after this many wall seconds (0 = play to the end)")
a = a.parse_args()
P = flat.MatchPhase
REC = Path(__file__).resolve().parent.parent / 'results' / 'recordings'
LOADOUT = Path(__file__).resolve().parent.parent / 'tools' / 'example-loadout.toml'


def agent(team):
    return (a.orange_agent if team else a.blue_agent) or f"real/{'orange' if team else 'blue'}"


# One row per physics frame seen, for tools/mechanics.py: frame, clock, phase, scores, ball, then both cars.
def row(p):
    i, b = p.match_info, p.balls[0].physics
    r = [i.frame_num, i.game_time_remaining, int(i.match_phase), p.teams[0].score, p.teams[1].score, i.seconds_elapsed,
         b.location.x, b.location.y, b.location.z, b.velocity.x, b.velocity.y, b.velocity.z]
    for c in sorted(p.players, key=lambda c: c.team):
        h, t = c.physics, c.latest_touch
        r += [h.location.x, h.location.y, h.location.z, h.velocity.x, h.velocity.y, h.velocity.z, h.rotation.pitch, h.rotation.yaw, h.rotation.roll,
              c.boost, int(c.air_state), c.has_jumped, c.has_double_jumped, c.has_dodged, c.dodge_timeout, c.demolished_timeout,
              t.game_seconds if t else -1]
    return r


def player(team, name, cmd):
    if cmd == "psyonix":
        return flat.PlayerConfiguration(flat.PsyonixBot(name, None, flat.PsyonixSkill.AllStar), team, 0)
    return flat.PlayerConfiguration(flat.CustomBot(name, loadout=load_player_loadout((a.orange_loadout if team else a.blue_loadout) or LOADOUT, team), agent_id=agent(team)), team, 0)


sides = [(0, a.blue_name, a.blue), (1, a.orange_name, a.orange)]
cfg = flat.MatchConfiguration(
    launcher=flat.Launcher.NoLaunch, auto_start_agents=False, wait_for_agents=True, game_map_upk=a.map,
    player_configurations=[player(*s) for s in sides], game_mode=flat.GameMode.Soccar, skip_replays=True,
    existing_match_behavior=flat.ExistingMatchBehavior.Restart, enable_state_setting=False,
    mutators=flat.MutatorSettings(match_length=flat.MatchLengthMutator.FiveMinutes))

mm = MatchManager()
mm.connect_and_run(wants_match_communications=False, wants_ball_predictions=False, close_between_matches=False,
                   rlbot_server_port=a.port, background_thread=True)
for m in range(a.matches):
    mm.packet = None
    mm.start_match(cfg, wait_for_start=False, ensure_server_started=False)
    procs = [subprocess.Popen(shlex.split(c), start_new_session=True, env=dict(os.environ, RLBOT_AGENT_ID=agent(t),
             RLBOT_SERVER_PORT=str(a.port), RLBOT_SERVER_IP="127.0.0.1")) for t, _, c in sides if c != "psyonix"]
    t0, score, goals, frames, phase, clock, started = time.time(), None, [], [], None, 0, False
    rows = []
    try:
        while True:
            time.sleep(0.004)
            p = mm.packet
            if a.limit and time.time() - t0 > a.limit: break
            if p is None or not p.teams: continue
            i = p.match_info
            if i.match_phase != phase:
                phase = i.match_phase; print(f"[real] {time.time()-t0:.0f}s phase {phase} clock {i.game_time_remaining:.0f}", flush=True)
            s = [t.score for t in p.teams]
            started = started or phase == P.Active
            if s != score and started:
                score = s; goals.append((s, round(i.game_time_remaining, 1), i.is_overtime)); print(f"[real] {s} at {i.game_time_remaining:.0f}s", flush=True)
            if frames and frames[-1][1] == i.frame_num and phase != P.Ended: continue
            if len(p.balls) and len(p.players) == 2: rows.append(row(p))
            frames.append((time.time(), i.frame_num, i.seconds_elapsed)); clock = i.game_time_remaining
            if phase == P.Ended and started: break
    finally:
        fps = (frames[-1][1] - frames[0][1]) / max(1e-3, frames[-1][0] - frames[0][0]) if len(frames) > 1 else 0
        res = dict(kind="REAL GAME", blue=a.blue_name, orange=a.orange_name, score=score, overtime=bool(goals and goals[-1][2]), goals=goals,
                   finished=phase == P.Ended, clock=round(clock, 1), ticks_per_second=round(fps, 1), wall=round(time.time() - t0), when=time.strftime("%F %T"),
                   blue_cmd=a.blue, orange_cmd=a.orange, spec=os.environ.get("BOT_SPEC", ""))
        print("[real]", json.dumps(res), flush=True)
        with open(a.log, "a") as f: f.write(json.dumps(res) + "\n")
        REC.mkdir(parents=True, exist_ok=True)
        np.savez_compressed(REC / f"{time.strftime('%m%d-%H%M')}-{a.blue_name}-{a.orange_name}.npz".replace(" ", "_"), rows=np.array(rows, np.float64), blue=a.blue_name, orange=a.orange_name)
        for pr in procs:
            if pr.poll() is None: os.killpg(pr.pid, signal.SIGTERM)
        time.sleep(2)
mm.stop_match(); time.sleep(1); mm.disconnect()
