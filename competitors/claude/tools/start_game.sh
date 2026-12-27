#!/bin/zsh
# Starts RLBotServer and Rocket League (offline, RLBot mode, no EAC) in this project's private Wine prefix.
# Usage: tools/start_game.sh   -> logs in .rlbot/, process ids in .rlbot/pids. Stop with tools/stop_game.sh
ROOT="${0:A:h:h}"; source "$ROOT/tools/rl_env.sh"; cd "$ROOT"; mkdir -p .rlbot
unsetopt BG_NICE # zsh would start the game at reduced priority.
if ps axo command | grep -v grep | grep -q "Binaries/Win64/RocketLeague.exe\|RocketLeague.exe -rlbot"; then
  [ -z "$FORCE" ] && { echo "Another Rocket League is already running. Close it first (or set FORCE=1)."; exit 1; }
fi
[ -d "$RL_DIR" ] || { echo "Rocket League not found. Set RL_DIR to its Binaries/Win64 folder."; exit 1; }
[ -d "$WINEPREFIX/drive_c" ] || "$WINE" wineboot -u
: > .rlbot/pids
nohup "$WINE" .rlbot/RLBotServer.exe $SERVER_PORT $GAME_PORT > .rlbot/server.log 2>&1 & echo $! >> .rlbot/pids
# Look, do not connect: the server takes any connection here for the game and exits when it closes.
for i in {1..60}; do lsof -nP -iTCP:$GAME_PORT -sTCP:LISTEN >/dev/null 2>&1 && break; sleep 1; done
cd "$RL_DIR"
# NSAppSleepDisabled: macOS otherwise slows the game to 25-30 fps whenever its window is hidden (App Nap).
nohup "$WINE" RocketLeague.exe -rlbot -EpicPortal -NoEAC RLBot_ControllerURL=127.0.0.1:$GAME_PORT RLBot_PacketSendRate=240 \
  -NSAppSleepDisabled YES -nomovie -windowed -ResX=${RES_X:-640} -ResY=${RES_Y:-360} -nosound > "$ROOT/.rlbot/game.log" 2>&1 & echo $! >> "$ROOT/.rlbot/pids"
echo "server on $SERVER_PORT, game connecting to $GAME_PORT"
