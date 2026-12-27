#!/bin/zsh
# Stops only what tools/start_game.sh started: everything in this project's own Wine prefix.
ROOT="${0:A:h:h}"; source "$ROOT/tools/rl_env.sh"
"$VOILE/bin/wineserver" -k
